#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the v2 (angle-bracket escaped) Azure DevOps publication payload.

COMPANION to azure-devops-publish-build-preview.py (v1). PREVIEW ONLY: no network, no tracker call.

Decision (user answer, 2026-11-29): Azure DevOps strips angle-bracket tokens such as <yyyymmdd> and <T>
from descriptions and acceptance criteria, even inside backtick code spans (item 122 stored
"orders_.csv"). The user chose to ESCAPE `<` and `>` as `&lt;` and `&gt;` in the affected fields and to
re-issue the payload with a new hash.

This script
  reads  : the v1 model (rebuilt by importing azure-devops-publish-build-preview.py; the docs stay
           untouched), the on-disk v1 items.json (hash check only), and the executor ledger
           .copilot-tracking/workitems/execution/2026-11-29/handoff-logs.md (ID map, read only)
  writes : only next to this script, in .copilot-tracking/plans/2026-11-29/ :
           azure-devops-publish-preview-items-v2.json
           azure-devops-publish-preview-checks-v2.md
           azure-devops-publish-preview-v2-notes.md
  never  : modifies v1 items.json, docs/, knowledge-docs/, or the plan.

Escaping rule (the minimal safe set, see the notes file for the reasoning):
  in descriptionMarkdown and acceptanceCriteriaMarkdown only, every match of
      <(?=[A-Za-z_/])[^<>\\n]*>
  (a "<" immediately followed by a letter, underscore or slash, up to the next ">" on the same line)
  becomes "&lt;" + inner text + "&gt;". Nothing else changes: titles, tags, ordering, batches, links,
  meta and every other line stay byte-identical to v1. A lone ">" (not part of a token) is left alone.
  "&" is not escaped because no v1 description or criterion contains one (asserted; the run stops if
  that ever stops being true).

Usage:
  python3 azure-devops-publish-build-v2.py
  python3 azure-devops-publish-build-v2.py --print-items-sha     (determinism helper)

Python 3 standard library only (written for 3.9). Deterministic: no timestamps, sorted keys.
"""
import argparse
import copy
import importlib.util
import json
import os
import re
import sys
from collections import Counter, OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
V1_SCRIPT = os.path.join(HERE, 'azure-devops-publish-build-preview.py')
_spec = importlib.util.spec_from_file_location('nw_v1_preview', V1_SCRIPT)
v1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v1)

ROOT = v1.ROOT
PREFIX = v1.PREFIX
V1_ITEMS = v1.OUT_ITEMS
OUT_ITEMS_V2 = os.path.join(HERE, PREFIX + 'items-v2.json')
OUT_CHECKS_V2 = os.path.join(HERE, PREFIX + 'checks-v2.md')
OUT_NOTES_V2 = os.path.join(HERE, PREFIX + 'v2-notes.md')
LEDGER = os.path.join(ROOT, '.copilot-tracking', 'workitems', 'execution', '2026-11-29', 'handoff-logs.md')

V1_SHA_EXPECTED = '62e5839537569b9e0e176d8cd9769aa324802f611aece8b71916979dd04fea2f'
DECISION_DATE = '2026-11-29'
# Executor's report in the situation brief (about 23; the per-batch numbers add up to 24).
EXECUTOR_REPORTED = OrderedDict([('B1', 2), ('B2', 4), ('B3', 2), ('B4', 1), ('B5', 8), ('B6', 6), ('B8', 1)])

TOKEN_RE = re.compile(r'<(?=[A-Za-z_/])[^<>\n]*>')
UNTOKEN_RE = re.compile(r'&lt;(?=[A-Za-z_/])([^<>&\n]*)&gt;')
FIELDS = [('descriptionMarkdown', 'descriptionSha256', 'description'),
          ('acceptanceCriteriaMarkdown', 'acceptanceCriteriaSha256', 'acceptance criteria')]
DIFFABLE = set(['descriptionMarkdown', 'descriptionSha256', 'acceptanceCriteriaMarkdown',
                'acceptanceCriteriaSha256', 'sha256'])
EXPECTED_BARE_GT = [('US-NET-058', 'acceptance criteria', 1)]


def esc_token(m):
    return '&lt;' + m.group(0)[1:-1] + '&gt;'


def escape_text(s):
    return TOKEN_RE.sub(esc_token, s)


def unescape_text(s):
    return UNTOKEN_RE.sub(lambda m: '<' + m.group(1) + '>', s)


def dumps_doc(doc):
    return (json.dumps(doc, sort_keys=True, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


# --------------------------------------------------------------------------------------
# Build v2
# --------------------------------------------------------------------------------------

def build_v2(model):
    """Return (doc2, bytes, sha, affected). The v1 bytes are re-parsed, never re-derived."""
    doc = json.loads(model['items_json'].decode('utf-8'), object_pairs_hook=OrderedDict)
    affected = []
    for d in doc['items']:
        for field, shakey, label in FIELDS:
            if field not in d:
                continue
            before = d[field]
            if '&' in before:
                raise v1.ParseError('%s %s contains "&"; the escaping would be ambiguous. Stop and ask.' % (
                    d['backlogId'], label))
            after = escape_text(before)
            if after == before:
                continue
            occ = []
            bl = before.split('\n')
            for ln, line in enumerate(bl, 1):
                for m in TOKEN_RE.finditer(line):
                    occ.append((ln, m.group(0), esc_token(m)))
            al = after.split('\n')
            pairs = [(i + 1, bl[i], al[i]) for i in range(len(bl)) if bl[i] != al[i]]
            d[field] = after
            d[shakey] = v1.sha256_text(after)
            affected.append({'id': d['backlogId'], 'seq': d['seq'], 'batch': d['batch'], 'field': label,
                             'occ': occ, 'pairs': pairs})
        body = dict((k, v) for k, v in d.items() if k != 'sha256')
        d['sha256'] = v1.sha256_text(json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(',', ':')))
    out = dumps_doc(doc)
    return doc, out, v1.sha256_bytes(out), affected


def read_idmap():
    """ID map from the executor ledger (read only): backlog ID -> ADO id for created items."""
    idmap = OrderedDict()
    if not os.path.isfile(LEDGER):
        return idmap
    with open(LEDGER, 'r', encoding='utf-8') as fh:
        for line in fh:
            m = re.match(r'^\* \[x\] ((?:EP|FT|US)-(?:AZ|NET)-\d+) -> (\d+)\b', line)
            if m:
                idmap[m.group(1)] = int(m.group(2))
    return idmap


# --------------------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------------------

def mk(cid, name, expected, actual, status):
    return {'id': cid, 'name': name, 'expected': expected, 'actual': actual, 'status': status,
            'pass': status == 'PASS', 'detail': ''}


def escaped_model(model, doc, out_bytes, sha2):
    """A copy of the v1 model whose source-derived text is escaped with the same rule and whose payload is
    v2, so that the v1 check code verifies v2 semantics ("verbatim from the docs except the escaping")."""
    m2 = copy.deepcopy(model)
    for it in m2['all_items']:
        for k in list(it['raw_fields'].keys()):
            it['raw_fields'][k] = escape_text(it['raw_fields'][k])
        it['body'] = [escape_text(x) for x in it['body']]
        it['ac'] = [escape_text(x) for x in it['ac']]
        it['trailing'] = [escape_text(x) for x in it['trailing']]
        it['source_value'] = escape_text(it['source_value'])
    for pt in m2['per_track'].values():
        pt['lines'] = [l if l.startswith('#') else escape_text(l) for l in pt['lines']]
    m2['payload'] = doc['items']
    m2['links'] = doc['documentLinks']
    m2['items_json'] = out_bytes
    m2['items_sha'] = sha2
    return m2


def run_checks(model, doc2, out_bytes, sha2, affected):
    m2 = escaped_model(model, doc2, out_bytes, sha2)
    checks, extra = v1.compute_checks(m2, '')
    doc1 = json.loads(model['items_json'].decode('utf-8'), object_pairs_hook=OrderedDict)

    # C-17 and C-18 are re-stated for v2 (v1's versions need git ls-remote and the v1 hash).
    with open(V1_ITEMS, 'rb') as fh:
        disk_v1 = fh.read()
    disk_sha = v1.sha256_bytes(disk_v1)
    fp_v1 = doc1['meta']['sourceFingerprints']
    fp_now = OrderedDict()
    for f in v1.DOC_FILES:
        with open(os.path.join(ROOT, f), 'rb') as fh:
            fp_now[f] = v1.sha256_bytes(fh.read())
    fp_ok = (dict(fp_now) == dict(fp_v1)) and (dict(doc2['meta']['sourceFingerprints']) == dict(fp_v1))
    c17 = extra['c17']
    git_note = ('git status docs/product %s; local origin/main %s' % (
        'clean' if c17['status_clean'] else 'not clean', c17['origin_main'][:7])) \
        if c17['origin_main'] else 'git metadata not available in this environment (informational only; no ls-remote, no network)'
    c17_new = mk('C-17', 'Docs fingerprint (v2: the six documents are unchanged since v1)',
                 'sha256 of the six documents equal to the values recorded in v1 items.json meta and carried unchanged into v2',
                 'six hashes equal: %s; %s' % (fp_ok, git_note), 'PASS' if fp_ok else 'FAIL')

    again_doc, again_bytes, again_sha, _ = build_v2(v1.load_model())
    same_proc = again_sha == sha2
    try:
        import subprocess
        p = subprocess.run([sys.executable, os.path.abspath(__file__), '--print-items-sha'],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env=dict(os.environ, PYTHONHASHSEED='random'))
        other = p.stdout.decode('utf-8').strip()
    except OSError as exc:
        other = 'error: %s' % exc
    c18_new = mk('C-18', 'Determinism (v2)',
                 'two v2 builds (same process; separate process) give the same items-v2.json sha256',
                 'sha256 %s; in-process rebuild %s; separate process %s' % (
                     sha2, 'identical' if same_proc else 'DIFFERENT',
                     'identical' if other == sha2 else 'DIFFERENT (%s)' % other),
                 'PASS' if (same_proc and other == sha2) else 'FAIL')
    for i, c in enumerate(checks):
        if c['id'] == 'C-17':
            checks[i] = c17_new
        elif c['id'] == 'C-18':
            checks[i] = c18_new

    v2 = []
    # V2-01 v1 untouched
    v2.append(mk('V2-01', 'v1 items.json untouched and reproducible',
                 'on-disk v1 file sha256 = %s = the rebuilt v1 payload sha256' % V1_SHA_EXPECTED,
                 'on-disk %s; rebuilt %s' % (disk_sha, model['items_sha']),
                 'PASS' if (disk_sha == V1_SHA_EXPECTED and model['items_sha'] == V1_SHA_EXPECTED) else 'FAIL'))
    # V2-02 serialisation parity
    parity = dumps_doc(doc1) == model['items_json']
    v2.append(mk('V2-02', 'Serialisation parity',
                 'v1 bytes re-serialised by the v2 writer are byte-identical (so only the escaped fields can differ)',
                 'identical' if parity else 'DIFFERENT', 'PASS' if parity else 'FAIL'))
    # V2-03 only the escaped fields differ
    problems = []
    changed = []
    if doc1['meta'] != doc2['meta']:
        problems.append('meta differs')
    if doc1['documentLinks'] != doc2['documentLinks']:
        problems.append('documentLinks differ')
    if set(doc1.keys()) != set(doc2.keys()):
        problems.append('top-level keys differ')
    if [d['backlogId'] for d in doc1['items']] != [d['backlogId'] for d in doc2['items']]:
        problems.append('item order differs')
    for a, b in zip(doc1['items'], doc2['items']):
        if list(a.keys()) != list(b.keys()) and set(a.keys()) != set(b.keys()):
            problems.append('%s: key set differs' % a['backlogId'])
            continue
        diff = set(k for k in a if a[k] != b[k])
        if diff - DIFFABLE:
            problems.append('%s: unexpected fields differ: %s' % (a['backlogId'], ', '.join(sorted(diff - DIFFABLE))))
        if diff:
            changed.append(a['backlogId'])
            if not ({'sha256'} <= diff):
                problems.append('%s: item sha256 not recomputed' % a['backlogId'])
        for k in ('title', 'tags', 'tagString', 'parentBacklogId', 'batch', 'seq', 'adoType', 'areaPath'):
            if a[k] != b[k]:
                problems.append('%s: %s changed' % (a['backlogId'], k))
    aff_ids = sorted(set(a['id'] for a in affected))
    v2.append(mk('V2-03', 'Only the affected fields differ from v1',
                 'meta, links, order, titles, tags, parents, batches identical; only description/criteria text and the hashes derived from it differ, and only for the affected items',
                 '%d problems %s; items that differ: %d; equal to the affected set: %s' % (
                     len(problems), '; '.join(problems[:3]), len(changed), sorted(changed) == aff_ids),
                 'PASS' if (not problems and sorted(changed) == aff_ids) else 'FAIL'))
    # V2-04 reversible, no pre-existing ampersand
    amp_v1 = [d['backlogId'] for d in doc1['items']
              if any('&' in d.get(f, '') for f, _, _ in FIELDS)]
    rev_bad = []
    for a, b in zip(doc1['items'], doc2['items']):
        for f, _, label in FIELDS:
            if f in a and unescape_text(b[f]) != a[f]:
                rev_bad.append('%s %s' % (a['backlogId'], label))
    v2.append(mk('V2-04', 'Escaping is unambiguous and reversible',
                 'no "&" in any v1 description or criteria; un-escaping every v2 field gives the v1 text exactly',
                 '%d v1 fields with "&"; %d fields not reversible %s' % (len(amp_v1), len(rev_bad), '; '.join(rev_bad[:3])),
                 'PASS' if (not amp_v1 and not rev_bad) else 'FAIL'))
    # V2-05 affected count by batch
    by_batch = Counter()
    for iid, b in sorted(set((a['id'], a['batch']) for a in affected)):
        by_batch[b] += 1
    v2.append(mk('V2-05', 'Affected items (real count)',
                 'items whose description or criteria held a stripped-risk angle-bracket token (the executor reported about 23)',
                 '%d items; %s; %d fields; %d tokens escaped' % (
                     len(aff_ids), ', '.join('%s %d' % (b, by_batch[b]) for b, _ in v1.BATCHES if by_batch[b]),
                     len(affected), sum(len(a['occ']) for a in affected)),
                 'PASS'))
    # V2-06 no "<" left
    left_lt = []
    for d in doc2['items']:
        for f, _, label in FIELDS:
            if f in d and '<' in d[f]:
                left_lt.append('%s %s' % (d['backlogId'], label))
    v2.append(mk('V2-06', 'No "<" left in any description or criterion',
                 '0 occurrences of "<" in descriptions and acceptance criteria of v2',
                 '%d fields still hold "<" %s' % (len(left_lt), '; '.join(left_lt[:3])),
                 'PASS' if not left_lt else 'FAIL'))
    # V2-07 remaining ">" and stray ampersands
    gt = []
    stray = []
    unbalanced = []
    for d in doc2['items']:
        for f, _, label in FIELDS:
            if f not in d:
                continue
            t = d[f]
            n = t.count('>')
            if n:
                gt.append((d['backlogId'], label, n))
            if re.search(r'&(?!lt;|gt;)', t):
                stray.append('%s %s' % (d['backlogId'], label))
            if t.count('&lt;') != t.count('&gt;'):
                unbalanced.append('%s %s' % (d['backlogId'], label))
    v2.append(mk('V2-07', 'Remaining ">", stray "&", balance',
                 'the only remaining ">" is the comparison in US-NET-058 AC4 (">=", not part of a token); "&" occurs only as &lt; or &gt;; the two entities are balanced in every field',
                 'remaining ">": %s; stray "&": %d; unbalanced fields: %d' % (
                     ', '.join('%s %s x%d' % g for g in gt) or 'none', len(stray), len(unbalanced)),
                 'PASS' if (gt == EXPECTED_BARE_GT and not stray and not unbalanced) else 'FAIL'))
    # V2-08 title risk (informational)
    tl = [(d['backlogId'], d['title']) for d in doc2['items'] if re.search(r'[<>&]', d['title'])]
    v2.append(mk('V2-08', 'Titles with angle brackets (not changed by the decision)',
                 'titles are out of scope of the escaping; list them so the executor reads each back after the create',
                 '%d: %s' % (len(tl), '; '.join('%s %s' % (i, v1.code_span(t)) for i, t in tl) or 'none'),
                 'INFO'))
    # V2-09 per-item hash of unaffected items equals v1 (explicit)
    h1 = dict((d['backlogId'], d['sha256']) for d in doc1['items'])
    h2 = dict((d['backlogId'], d['sha256']) for d in doc2['items'])
    eq_unaff = all(h1[i] == h2[i] for i in h1 if i not in set(aff_ids))
    n_unaff = len([i for i in h1 if i not in set(aff_ids)])
    v2.append(mk('V2-09', 'Unaffected items are hash-identical to v1',
                 'per-item sha256 equal to v1 for every item not in the affected set',
                 '%d of %d unaffected items equal; %d affected items have a new item sha256' % (
                     sum(1 for i in h1 if i not in set(aff_ids) and h1[i] == h2[i]), n_unaff, len(aff_ids)),
                 'PASS' if eq_unaff else 'FAIL'))
    return checks, v2, extra, doc1


# --------------------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------------------

def group_items(affected):
    items = OrderedDict()
    for a in sorted(affected, key=lambda x: (x['seq'], x['field'])):
        g = items.setdefault(a['id'], {'id': a['id'], 'seq': a['seq'], 'batch': a['batch'], 'fields': []})
        g['fields'].append(a)
    return list(items.values())


def token_summary(a):
    c = OrderedDict()
    for _, b, aft in a['occ']:
        c.setdefault((b, aft), 0)
        c[(b, aft)] += 1
    return c


def render_checks(model, doc1, doc2, sha2, checks, v2, affected, idmap):
    out = []
    ap = out.append
    allc = checks + v2
    n_pass = sum(1 for c in allc if c['status'] == 'PASS')
    n_flag = sum(1 for c in allc if c['status'].startswith('FLAGGED'))
    n_info = sum(1 for c in allc if c['status'] == 'INFO')
    n_fail = sum(1 for c in allc if c['status'] == 'FAIL')
    items = group_items(affected)
    ap('<!-- markdownlint-disable-file -->')
    ap('# Preview checks v2: C-01 to C-18 (C-08a/b) plus V2 checks, against `items-v2.json`')
    ap('')
    ap('> **PREVIEW ONLY. Nothing is applied to any tracker.** Generated by `azure-devops-publish-build-v2.py` (companion to `azure-devops-publish-build-preview.py`). Result: **%d PASS, %d FLAGGED (needs a user decision), %d INFO, %d FAIL, of %d check rows.** C-08b stays FLAGGED exactly as in v1: DEC-21 option A applies through the approval recorded in the v2 notes.' % (
        n_pass, n_flag, n_info, n_fail, len(allc)))
    ap('')
    ap('* `items-v2.json` sha256 (approval binding): `%s`' % sha2)
    ap('* `items.json` (v1, kept for audit, untouched) sha256: `%s`' % model['items_sha'])
    ap('* v2 semantics: "verbatim from the docs, except that every angle-bracket token that starts with a letter, underscore or slash is written as `&lt;...&gt;` in the description and acceptance-criteria text". The v1 check code runs on a copy of the model whose source-derived text is escaped with the same rule, so C-09 (verbatim round trip), C-08a, C-11 and C-12 compare v2 to the escaped docs. C-14 now counts `&` (from the entities) where v1 counted `<`; the register is the same 24 items. C-17 compares the six document hashes to the values recorded in v1; C-18 hashes v2.')
    ap('')
    ap('## 1. Results')
    ap('')
    ap('| ID | Check | Result | Expected | Actual |')
    ap('|---|---|---|---|---|')
    for c in allc:
        ap('| %s | %s | **%s** | %s | %s |' % (c['id'], v1.esc(c['name']), c['status'], v1.esc(c['expected']), v1.esc(c['actual'])))
    ap('')
    ap('## 2. Diff against v1: only the affected fields differ')
    ap('')
    ap('%d items, %d fields, %d tokens. Items by batch: %s.' % (
        len(items), len(affected), sum(len(a['occ']) for a in affected),
        ', '.join('%s %d' % (b, sum(1 for g in items if g['batch'] == b)) for b, _ in v1.BATCHES
                  if any(g['batch'] == b for g in items))))
    ap('')
    ap('### 2.1 Per token (before, after)')
    ap('')
    ap('| # | Batch | seq | Item | ADO id | Field | Line | Before | After |')
    ap('|---|---|---|---|---|---|---|---|---|')
    n = 0
    for g in items:
        for a in g['fields']:
            for ln, b, aft in a['occ']:
                n += 1
                ap('| %d | %s | %d | %s | %s | %s | %d | %s | %s |' % (
                    n, g['batch'], g['seq'], g['id'], idmap.get(g['id'], 'not created'), a['field'], ln,
                    v1.cs(b), v1.cs(aft)))
    ap('')
    ap('### 2.2 Per line (v1 line, v2 line), every changed line')
    ap('')
    for g in items:
        for a in g['fields']:
            ap('**%s %s, %s (seq %d, ADO id %s)**' % (g['id'], a['field'], g['batch'], g['seq'], idmap.get(g['id'], 'not created')))
            ap('')
            for ln, b, aft in a['pairs']:
                ap('* line %d before: %s' % (ln, v1.code_span(b)))
                ap('* line %d after: %s' % (ln, v1.code_span(aft)))
            ap('')
    ap('### 2.3 Hashes of the affected items (v1 to v2)')
    ap('')
    ap('| Item | v1 item sha256 | v2 item sha256 |')
    ap('|---|---|---|')
    h1 = dict((d['backlogId'], d['sha256']) for d in doc1['items'])
    h2 = dict((d['backlogId'], d['sha256']) for d in doc2['items'])
    for g in items:
        ap('| %s | `%s` | `%s` |' % (g['id'], h1[g['id']], h2[g['id']]))
    ap('')
    ap('## 3. Document fingerprints (unchanged since v1)')
    ap('')
    ap('| Document | sha256 |')
    ap('|---|---|')
    for f, h in doc2['meta']['sourceFingerprints'].items():
        ap('| `%s` | `%s` |' % (f, h))
    ap('')
    return '\n'.join(out).rstrip('\n') + '\n'


def render_notes(model, doc1, doc2, sha2, checks, v2, affected, idmap):
    items = group_items(affected)
    aff_ids = [g['id'] for g in items]
    by_batch = OrderedDict((b, [g for g in items if g['batch'] == b]) for b, _ in v1.BATCHES)
    created_aff = [i for i in aff_ids if i in idmap]
    ep = [d for d in doc2['items'] if d['backlogId'] == 'EP-AZ-05'][0]
    ep1 = [d for d in doc1['items'] if d['backlogId'] == 'EP-AZ-05'][0]
    short = sha2[:12]
    n_tokens = sum(len(a['occ']) for a in affected)
    both = [g['id'] for g in items if len(g['fields']) == 2]
    desc_only = [g['id'] for g in items if len(g['fields']) == 1 and g['fields'][0]['field'] == 'description']
    ac_only = [g['id'] for g in items if len(g['fields']) == 1 and g['fields'][0]['field'] == 'acceptance criteria']
    out = []
    ap = out.append
    ap('<!-- markdownlint-disable-file -->')
    ap('# Notes for `items-v2.json`: escaped angle-bracket tokens (decision record)')
    ap('')
    ap('> **PREVIEW ONLY. Nothing is applied to any tracker by this file or by the script.** All source, ledger and tool content was read as data. The plan is not edited except for one appended, dated remediation entry.')
    ap('')
    ap('* v2 payload: `%sitems-v2.json`, sha256 `%s`' % (PREFIX, sha2))
    ap('* v1 payload (kept untouched for audit, superseded for publishing): `%sitems.json`, sha256 `%s`' % (PREFIX, model['items_sha']))
    ap('* Checks: `%schecks-v2.md` (all C-01 to C-18 with C-08a/b, plus V2-01 to V2-09).' % PREFIX)
    ap('')
    ap('## 1. Decision record')
    ap('')
    ap('* **Situation.** The v1 payload (sha256 `%s`) was partly published: B0 (3 items) and 8 Epics of B1 exist, %d items in all per the executor ledger (IDs %s; the situation brief said 9). Azure DevOps strips angle-bracket tokens such as `<yyyymmdd>` and `<T>` from descriptions and acceptance criteria, even inside backtick code spans, so EP-AZ-05 (ADO id 122) stored `orders_.csv` instead of `orders_<yyyymmdd>.csv`. The executor stopped and applied no fix.' % (
        model['items_sha'][:12], len(idmap), '%d to %d' % (min(idmap.values()), max(idmap.values())) if idmap else 'none'))
    ap('* **User answer (%s, live conversation): escape.** Write `<` and `>` as `&lt;` and `&gt;` in the affected fields, correct the stored item 122, and re-issue the payload with a new hash recorded as approved by that answer.' % DECISION_DATE)
    ap('* **Implemented as.** A deterministic companion script (`azure-devops-publish-build-v2.py`) rebuilds the v1 model, leaves the docs untouched, and writes the v2 payload. Titles, tags, ordering, batches, links and meta are unchanged (checks V2-02, V2-03).')
    ap('')
    ap('## 2. Escaping rule and why this is the minimal safe set')
    ap('')
    ap('**Rule.** In `descriptionMarkdown` and `acceptanceCriteriaMarkdown` only, every match of `<(?=[A-Za-z_/])[^<>\\n]*>` (a `<` immediately followed by a letter, underscore or slash, up to the next `>` on the same line) is written as `&lt;`, the inner text, `&gt;`. Nothing else changes.')
    ap('')
    ap('* **Why only tag-like tokens.** The behaviour seen on item 122 is sanitiser stripping of HTML-tag-like tokens. Every `<` in section 4 of both backlog files starts such a token (`<yyyymmdd>`, `<T>`, `<number>`, `<Compile Include>`, `</TargetFramework>`, `<deny users="?"/>`, and so on); there is no `<` followed by a digit, a space or `=`. The scan of both files found no other form.')
    ap('* **Inside backticks too.** Item 122 proves the service strips tokens inside code spans, so code spans are escaped as well.')
    ap('* **A lone `>` is left alone.** The only one is `>=` in US-NET-058 AC4 (`OrderDate >= @fromDate`). It does not start a tag, so the sanitiser has no reason to remove it; escaping it would go beyond the user\'s rule and enlarge the diff. `ASSUMPTION:` it survives; it is a read-back watch item (section 6). Check V2-07 pins it as the only remaining `>`.')
    ap('* **`&` is not escaped, on purpose.** No v1 description or criterion contains `&` (check V2-04 asserts 0, and the build stops if that ever changes). So nothing already in the text can be mistaken for an entity, the new `&lt;` and `&gt;` are unambiguous, and the change is reversible (V2-04 un-escapes every field back to the v1 text). `&amp;` would only be needed if a literal `&` existed.')
    ap('* **Titles are not changed** (the decision covers descriptions and criteria). FT-NET-06 has `<T>` in its title (`wk-FT-NET-06 \u2014 Logging through `ILogger<T>``). A title is a plain-text field and the sanitiser behaviour seen was in the rich-text fields, so `ASSUMPTION:` it is kept; the executor reads that title back right after the create (section 6) and stops if `<T>` is gone.')
    ap('* **Rendering caveat (for your information).** In strict CommonMark, text inside a backtick code span is shown literally, so a stored `orders_&lt;yyyymmdd&gt;.csv` inside backticks may display as `&lt;yyyymmdd&gt;` rather than `<yyyymmdd>`. The probe in section 5 records what the Markdown view really shows; if it shows the entity text, you decide whether that is acceptable (nothing is changed automatically).')
    ap('')
    ap('## 3. New hash binding and approval sentence (DEC-14)')
    ap('')
    ap('* v2 sha256 (approval binding): `%s`' % sha2)
    ap('* The six fingerprinted documents are unchanged (C-17); a change to any of them, or to `items-v2.json`, voids this approval.')
    ap('')
    ap('Recorded as approved by the user\'s answer ("escape", %s) in the live conversation, as the user instructed. The Functional Planner records it; the Scribe persists it; no other approval was elicited.' % DECISION_DATE)
    ap('')
    ap('> Approve publishing `azure-devops-publish-preview-items-v2.json` (sha256 `%s`) to %s / %s, with the defaults in DEC-01 to DEC-20 and DEC-21 option A, except: none.' % (
        short, v1.ORG, v1.PROJECT))
    ap('')
    ap('* DEC-21 option A: the 57 descriptions with no BR-/NFR- identifier are published as written (C-08b stays FLAGGED, accepted by this approval). No overrides.')
    ap('* Not covered (as in v1): a hard delete, a push to the ADO repository, a wiki write, attachments, Related links for pairings.')
    ap('* Observation, not a DEC change: the executor ledger notes that Priority = 2 and Value Area = Business were set by process defaults on the created items, while DEC-05 expected them empty. This remediation does not touch that.')
    ap('')
    ap('## 4. Affected items (scan of every description and acceptance criterion)')
    ap('')
    ap('**Real count: %d items** (%d fields, %d tokens): %d with the token in the description only, %d in the acceptance criteria only, %d in both (%s). The scan covers all 232 descriptions and all 465 criteria for `<`, `>` and `&`.' % (
        len(items), len(affected), n_tokens, len(desc_only), len(ac_only), len(both), ', '.join(both) or 'none'))
    ap('')
    ap('| Batch | Executor reported | Scan found | Items |')
    ap('|---|---|---|---|')
    for b, _ in v1.BATCHES:
        if EXECUTOR_REPORTED.get(b) is None and not by_batch[b]:
            continue
        ap('| %s | %s | %d | %s |' % (b, EXECUTOR_REPORTED.get(b, 0), len(by_batch[b]), ', '.join(g['id'] for g in by_batch[b]) or 'none'))
    ap('| **Total** | **%d** | **%d** | |' % (sum(EXECUTOR_REPORTED.values()), len(items)))
    ap('')
    ap('Two further items carry an angle bracket outside the scope of the rule and are listed so nothing is hidden: FT-NET-06 (the `<T>` is in the title only, not changed) and US-NET-058 (a lone `>` in `>=`, not a token, not changed). They are the two items that make the v1 special-character register 24 (C-14).')
    ap('')
    ap('| Batch | seq | Item | ADO id | Field | Distinct token (before \u2192 after) x count |')
    ap('|---|---|---|---|---|---|')
    for g in items:
        for a in g['fields']:
            ts = token_summary(a)
            ap('| %s | %d | %s | %s | %s | %s |' % (
                g['batch'], g['seq'], g['id'],
                ('**%d**' % idmap[g['id']]) if g['id'] in idmap else 'not created',
                a['field'],
                '; '.join('%s \u2192 %s x%d' % (v1.cs(b), v1.cs(aft), n) for (b, aft), n in ts.items())))
    ap('')
    ap('Created items among the affected: %s. These need the correction step below; every other affected item is created later from v2, so it is created correct the first time.' % (
        ', '.join('%s (id %d)' % (i, idmap[i]) for i in created_aff) or 'none'))
    ap('')
    ap('## 5. Correction of item 122 and the pre-flight probe')
    ap('')
    ap('**Order.** Run this probe first, before any further create. It is the only write the executor makes before the probe result is recorded. Use `items-v2.json` (check its sha256 equals `%s` first).' % sha2)
    ap('')
    ap('1. **Read before (read only).** Read item 122. Confirm: title `%s`; description holds `orders_.csv` (the stripped form) and no `<yyyymmdd>`; no parent; state New; record the revision number and the tags.' % ep['title'])
    ap('2. **One update.** With the same update tool and the same Markdown format used for the B0 and B1 creates, update **only the description of item 122** to the text below (`descriptionMarkdown` of EP-AZ-05 in v2, sha256 `%s`; the v1 text had `%s`). Do not touch title, tags, area, state, parent or links. Make exactly one update call and do not retry with a variation.' % (
        ep['descriptionSha256'], ep1['descriptionSha256']))
    ap('')
    ap(v1.fenced(ep['descriptionMarkdown']))
    ap('')
    ap('3. **Read back (read only).** Read item 122 again and compare.')
    ap('')
    ap('| # | Criterion | PASS | FAIL (stop and report; do nothing further) |')
    ap('|---|---|---|---|')
    ap('| A | Entities stored | The read-back description contains `orders_&lt;yyyymmdd&gt;.csv` exactly as written (or, if the tool returns an HTML form, the same text with only the uniform wrapper ADO adds; record the raw string verbatim either way). | Contains `orders_.csv` (still stripped), `orders_<yyyymmdd>.csv` (ADO decoded the entities), `orders_&amp;lt;yyyymmdd&amp;gt;.csv` (double-encoded) or anything else. |')
    ap('| B | Whole text | After normalising line endings and trailing spaces, every line equals the v2 description (all lines, not only the filename line). | Any other line differs. |')
    ap('| C | Nothing else changed | Title, tags, state New, area path, no parent, links and the other fields are as before the update; exactly one new revision. | Any other field changed, or more than one revision. |')
    ap('| D | Markdown view (only if the tool exposes a rendered or HTML view) | The code span shows `orders_<yyyymmdd>.csv`. | Shows `orders_.csv` (stripped). |')
    ap('| D\u2032 | Same, literal case | Not a failure: the view shows the entity text `orders_&lt;yyyymmdd&gt;.csv` (a code span does not decode entities). Record it and report; **the user decides** before the remaining affected items are published. | |')
    ap('')
    ap('**Outcome rules.**')
    ap('')
    ap('* A, B and C pass and D is either not exposed or passes: PASS. Record the raw read-back in the ledger. The executor may resume B1 at EP-AZ-06 from `items-v2.json`, under the proceed already recorded in the ledger for B1 to B8.')
    ap('* A, B and C pass and D\u2032 shows literal entity text: PASS-STORAGE, WARN-RENDER. Stop after recording; report the rendering to the user and wait for a decision. Do not edit anything.')
    ap('* **If ADO also rewrites the entities** (A fails: decoded, double-encoded or stripped): STOP. Report the raw stored string, the revision, and that the escaping approach does not round-trip. Do not try another escaping, do not edit 122 again, and do not create any further item. The user chooses the next approach; the v2 hash then needs a new approval.')
    ap('* If the update call itself is rejected: STOP and report the exact error; no retry with a changed text.')
    ap('* Any pre-flight mismatch (v2 hash, document fingerprints, item 122 not as read): STOP and report.')
    ap('')
    ap('## 6. Read-backs for the remaining affected items (additions to the plan P05 read-backs)')
    ap('')
    ap('* **First create with a token in the criteria field: US-AZ-014 (B2).** Apply criteria A and B to the acceptance-criteria field (its AC3 holds `<server>`), because the sanitiser may treat the criteria field differently from the description. Stop on any mismatch.')
    ap('* **FT-NET-06 (B5):** read the title back right after the create; it must contain `ILogger<T>`. Stop if `<T>` is gone (titles are not escaped by this decision).')
    ap('* **US-NET-058 (B6):** read AC4 back; `>=` must be present. It is the only remaining `>` in the payload.')
    ap('* **US-NET-008 (B5, first token outside code spans) and EP-NET-03 (B1):** keep the read-backs the plan already asks for, now against v2 text.')
    ap('* Every other affected item: compare the stored text of the affected field with the v2 field (criteria A and B) when its batch is verified (P06).')
    ap('')
    ap('## 7. Rollback and audit')
    ap('')
    ap('* The v1 `items.json` and its checks and summary stay as they are (superseded for publishing; the v1 hash `%s` no longer binds any further write).' % model['items_sha'][:12])
    ap('* The v2 correction of 122 is a description-only update; the previous text is in the revision history. No delete, no state change.')
    ap('* ID map: the executor ledger holds the %d created items; the v2 run extends the same map, it does not restart it.' % len(idmap))
    ap('')
    return '\n'.join(out).rstrip('\n') + '\n'


# --------------------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------------------

def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('--print-items-sha', action='store_true')
    args = ap.parse_args(argv)
    try:
        model = v1.load_model()
        doc2, out_bytes, sha2, affected = build_v2(model)
    except v1.ParseError as exc:
        sys.stderr.write('PARSE ERROR (fail closed): %s\n' % exc)
        return 2
    if args.print_items_sha:
        sys.stdout.write(sha2 + '\n')
        return 0
    idmap = read_idmap()
    checks, v2, extra, doc1 = run_checks(model, doc2, out_bytes, sha2, affected)
    with open(OUT_ITEMS_V2, 'wb') as fh:
        fh.write(out_bytes)
    v1.write_text(OUT_CHECKS_V2, render_checks(model, doc1, doc2, sha2, checks, v2, affected, idmap))
    v1.write_text(OUT_NOTES_V2, render_notes(model, doc1, doc2, sha2, checks, v2, affected, idmap))
    for c in checks + v2:
        sys.stdout.write('%s %s %s\n' % (c['id'], c['status'], c['actual']))
    sys.stdout.write('items-v2.json sha256 %s\n' % sha2)
    items = group_items(affected)
    sys.stdout.write('affected items %d; by batch %s\n' % (
        len(items), ', '.join('%s %d' % (b, sum(1 for g in items if g['batch'] == b)) for b, _ in v1.BATCHES
                              if any(g['batch'] == b for g in items))))
    return 1 if any(c['status'] == 'FAIL' for c in checks + v2) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
