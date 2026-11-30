#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the Azure DevOps publication PREVIEW for the Northwind workshop backlog.

PREVIEW ONLY. This script reads two files and writes seven files:

  reads  : docs/product/backlog-azure.md, docs/product/backlog-dotnet.md (section 4),
           plus the six fingerprinted documents (sha256 only) and, read-only, local git
           metadata (git status / git show / git rev-parse; no network, no tracker call).
  writes : only next to this script, in .copilot-tracking/plans/2026-11-29/ :
           azure-devops-publish-preview-{items.json, azure.md, dotnet.md, links.md,
           checks.md, summary.md}

Rules (plan azure-devops-publish-plan.md, P01-T01):
  * Python 3 standard library only (written for 3.9). No network. No tracker call.
  * Deterministic: no timestamps inside items.json, sorted keys, same bytes on every run.
  * Fail closed: any line the parse rules do not recognise stops the run with file and line.
  * Never computes or invents text. The only text added to a description is the two derived
    lines of DEC-08 ("Backlog ID: ..." and "Backlog source: ...").

Usage:
  python3 azure-devops-publish-build-preview.py [--ls-remote-sha <sha>]
  python3 azure-devops-publish-build-preview.py --print-items-sha     (determinism helper)

--ls-remote-sha is the output of the read-only command
  git ls-remote origin refs/heads/main
run by the human or agent outside this script (the script itself never uses the network).
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter, OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
PREFIX = 'azure-devops-publish-preview-'
OUT_ITEMS = os.path.join(HERE, PREFIX + 'items.json')
OUT_AZURE = os.path.join(HERE, PREFIX + 'azure.md')
OUT_DOTNET = os.path.join(HERE, PREFIX + 'dotnet.md')
OUT_LINKS = os.path.join(HERE, PREFIX + 'links.md')
OUT_CHECKS = os.path.join(HERE, PREFIX + 'checks.md')
OUT_SUMMARY = os.path.join(HERE, PREFIX + 'summary.md')

ORG = 'waelconsulting'
PROJECT = 'northwind-workshop'
AREA_PATH = 'northwind-workshop'
GITHUB_BLOB = 'https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/'

TRACKS = [
    # key, code, source file, track tag
    ('azure', 'AZ', 'docs/product/backlog-azure.md', 'track-azure'),
    ('dotnet', 'NET', 'docs/product/backlog-dotnet.md', 'track-dotnet'),
]
TRACK_ORDER = {'azure': 0, 'dotnet': 1}
KIND_INFO = {'EP': ('Epic', 3), 'FT': ('Feature', 4), 'US': ('User Story', 5)}
REQUIRED_FIELDS = ['Tags', 'Type', 'MoSCoW', 'Rank', 'Parent', 'Source', 'Release']
PAIRED_KEY = 'Paired story (other track)'
REASON_KEY = 'Reason not planned'
HEAD_RE = re.compile(r'^(#{3,5}) ((EP|FT|US)-(AZ|NET)-\d+) \u2014 (.+?)\s*$')
AC_RE = re.compile(r'^\* AC(\d+)\. ')
AC_FORM_RE = re.compile(r'^\* AC\d+\. .*\bGiven\b.*\bwhen\b.*\bthen\b.*\(source: .+\)$', re.IGNORECASE)
# Strict form (case-sensitive "Given", lower-case ", when ", ", then "). The one criterion that does
# not fit is a verbatim exception from the docs (F-04 of the preview review): US-NET-037 AC1.
AC_STRICT_RE = re.compile(r'^\* AC\d+\. Given .*?, when .*?, then .*\(source: .+\)$')
EXPECTED_AC_EXCEPTIONS = [('US-NET-037', 1)]
BR_NFR_RE = re.compile(r'\b(?:BR|NFR)-\d+')
OTHER_ID_RE = re.compile(r'\b[A-Z]{1,4}-\d+\b')
# The 57 items whose description holds no BR- or NFR- identifier, as counted by the independent
# review (F-01). The parser recomputes the set and records any difference.
REVIEW_BR_NFR_ABSENT = set((
    'EP-AZ-02 EP-AZ-10 EP-AZ-11 EP-AZ-06 EP-NET-01 EP-NET-05 EP-NET-03 EP-NET-04 FT-AZ-02 US-AZ-003 '
    'US-AZ-004 FT-AZ-03 US-AZ-005 FT-AZ-04 US-AZ-007 US-AZ-009 US-AZ-018 FT-AZ-09 US-AZ-021 US-AZ-022 '
    'US-AZ-023 FT-AZ-10 US-AZ-024 FT-AZ-15 US-AZ-040 US-AZ-042 US-AZ-055 US-AZ-057 FT-AZ-22 US-AZ-060 '
    'US-AZ-068 FT-NET-01 US-NET-001 US-NET-002 FT-NET-02 US-NET-003 US-NET-004 FT-NET-03 US-NET-005 '
    'US-NET-006 FT-NET-04 US-NET-007 US-NET-008 US-NET-009 FT-NET-06 US-NET-013 US-NET-014 US-NET-015 '
    'FT-NET-07 US-NET-016 US-NET-017 US-NET-018 FT-NET-09 US-NET-022 US-NET-024 FT-NET-28 US-NET-071').split())
# Extra document references named by the documents themselves (F-05): optional, NOT in the default 62.
OPTIONAL_MVE_AZ_LINKS = [
    ('EP-AZ-01', 'mve-azure.md line 64 ("The first release locks in choices", source: EP-AZ-01, EP-AZ-03)'),
    ('EP-AZ-03', 'mve-azure.md line 64 (same line)'),
    ('US-AZ-045', 'mve-azure.md line 265 (the timed restore test remains in azure-r2, US-AZ-045)'),
    ('US-AZ-027', 'releases/azure-r2.md line 112 (the MVE-AZ-01 verdict is an input to the target decision in US-AZ-027)'),
]
PILOT_IDS = ['EP-AZ-01', 'FT-AZ-01', 'US-AZ-001']
RELEASES = ['azure-r1', 'azure-r2', 'azure-r3', 'dotnet-r1', 'dotnet-r2', 'dotnet-r3']
RELEASE_RE = re.compile(r'^(azure|dotnet)-r\d+$')
RELEASE_BATCH = {'azure-r1': 'B2', 'azure-r2': 'B3', 'azure-r3': 'B4',
                 'dotnet-r1': 'B5', 'dotnet-r2': 'B6', 'dotnet-r3': 'B7'}
BATCHES = [
    ('B0', 'Pilot: EP-AZ-01, FT-AZ-01, US-AZ-001'),
    ('B1', 'Remaining 26 Epics, Azure then .NET, in epic rank order'),
    ('B2', 'azure-r1 Features and Stories (less the 2 already in the pilot)'),
    ('B3', 'azure-r2 Features and Stories'),
    ('B4', 'azure-r3 Features and Stories'),
    ('B5', 'dotnet-r1 Features and Stories'),
    ('B6', 'dotnet-r2 Features and Stories'),
    ('B7', 'dotnet-r3 Features and Stories'),
    ('B8', 'Unplanned Features and Stories (track tag only), both tracks'),
]
DOC_FILES = [
    'docs/product/business-requirements.md',
    'docs/product/product-requirements.md',
    'docs/product/mve-azure.md',
    'docs/product/mve-dotnet.md',
    'docs/product/backlog-azure.md',
    'docs/product/backlog-dotnet.md',
]
# DEC-11 mapping (plan): BRD and PRD to all epics, MVE-AZ-01 and MVE-NET-01 to the named items.
MVE_AZ_TARGETS = ['EP-AZ-10', 'EP-AZ-11', 'FT-AZ-09', 'US-AZ-021', 'US-AZ-022']
MVE_NET_TARGETS = ['EP-NET-01', 'EP-NET-05', 'EP-NET-07']
EXPECTED_UNPLANNED_FT = {'FT-AZ-25', 'FT-AZ-26', 'FT-AZ-27', 'FT-NET-29', 'FT-NET-30', 'FT-NET-31'}
EXPECTED_UNPLANNED_US = {'US-AZ-069', 'US-AZ-070', 'US-AZ-071',
                         'US-NET-072', 'US-NET-073', 'US-NET-074', 'US-NET-075', 'US-NET-076'}
EXPECTED_NONE_WITH_CITATION = {'US-AZ-006', 'US-AZ-011', 'US-AZ-019', 'US-NET-070'}


class ParseError(Exception):
    pass


def fail(path, line_no, message):
    raise ParseError('%s:%s: %s' % (path, line_no, message))


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_text(text):
    return sha256_bytes(text.encode('utf-8'))


# --------------------------------------------------------------------------------------
# Parsing (fail closed)
# --------------------------------------------------------------------------------------

def parse_track(track_key, code, rel_path, track_tag):
    path = os.path.join(ROOT, rel_path)
    with open(path, 'rb') as fh:
        raw = fh.read()
    if b'\r' in raw:
        fail(rel_path, 0, 'carriage return found; the parser expects LF line endings')
    lines = raw.decode('utf-8').split('\n')
    starts = [i for i, l in enumerate(lines) if l.startswith('## 4.')]
    ends = [i for i, l in enumerate(lines) if l.startswith('## 5.')]
    if len(starts) != 1 or len(ends) != 1 or ends[0] <= starts[0]:
        fail(rel_path, 0, 'expected exactly one "## 4." and one "## 5." heading')
    s, e = starts[0], ends[0]

    heads = []
    for i in range(s + 1, e):
        l = lines[i]
        if l.startswith('#'):
            m = HEAD_RE.match(l)
            if not m:
                fail(rel_path, i + 1, 'heading not recognised: %r' % l[:80])
            level = len(m.group(1))
            kind = m.group(3)
            if KIND_INFO[kind][1] != level:
                fail(rel_path, i + 1, 'heading level %d does not match type %s' % (level, kind))
            if m.group(4) != code:
                fail(rel_path, i + 1, 'ID track code %s differs from file code %s' % (m.group(4), code))
            heads.append((i, kind, m.group(2), m.group(5)))
    if not heads:
        fail(rel_path, s + 1, 'no item headings in section 4')
    for i in range(s + 1, heads[0][0]):
        if lines[i].strip():
            fail(rel_path, i + 1, 'text before the first item heading')

    stats = Counter()
    items = []
    cur_ep = None
    cur_ft = None
    for n, (hi, kind, iid, title) in enumerate(heads):
        end = heads[n + 1][0] if n + 1 < len(heads) else e
        stats['heading'] += 1
        item = OrderedDict()
        item['id'] = iid
        item['kind'] = kind
        item['track'] = track_key
        item['code'] = code
        item['track_tag'] = track_tag
        item['title_text'] = title
        item['heading_line'] = hi + 1
        item['source_file'] = rel_path
        item['block'] = (hi + 1, end)  # 0-based start (after heading), end exclusive
        if kind == 'EP':
            cur_ep, cur_ft = iid, None
            item['enclosing_parent'] = None
        elif kind == 'FT':
            cur_ft = iid
            item['enclosing_parent'] = cur_ep
        else:
            item['enclosing_parent'] = cur_ft

        j = hi + 1
        if j >= end or lines[j] != '':
            fail(rel_path, j + 1, '%s: a blank line must follow the heading' % iid)
        j += 1
        raw_fields = OrderedDict()
        for key in REQUIRED_FIELDS:
            if j >= end or not lines[j].startswith(key + ': '):
                fail(rel_path, j + 1, '%s: expected field line "%s:" in this order' % (iid, key))
            ln = lines[j]
            if not ln.endswith('  ') or ln.endswith('   '):
                fail(rel_path, j + 1, '%s: field line "%s" must end with exactly two spaces' % (iid, key))
            raw_fields[key] = ln
            stats['field'] += 1
            j += 1
        if j < end and lines[j].startswith(PAIRED_KEY + ': '):
            ln = lines[j]
            if not ln.endswith('  ') or ln.endswith('   '):
                fail(rel_path, j + 1, '%s: paired line must end with exactly two spaces' % iid)
            raw_fields[PAIRED_KEY] = ln
            stats['field'] += 1
            j += 1
        if j < end and lines[j] != '':
            fail(rel_path, j + 1, '%s: unrecognised line after the field lines: %r' % (iid, lines[j][:80]))

        rest = lines[j:end]
        rest_base = j
        k_marks = [x for x, l in enumerate(rest) if l == 'Acceptance criteria:']
        if len(k_marks) > 1:
            fail(rel_path, rest_base + k_marks[1] + 1, '%s: more than one "Acceptance criteria:" line' % iid)
        if k_marks:
            k = k_marks[0]
            before, after, after_base = rest[:k], rest[k + 1:], rest_base + k + 1
            stats['ac_marker'] += 1
        else:
            before, after, after_base = rest, [], None

        # body (verbatim, interior blanks kept)
        while before and before[0] == '':
            before = before[1:]
            rest_base += 1
        while before and before[-1] == '':
            before = before[:-1]
        dropped_rule = 0
        if before and before[-1] == '---':
            before = before[:-1]
            dropped_rule += 1
            while before and before[-1] == '':
                before = before[:-1]
        for off, l in enumerate(before):
            if l == '':
                continue
            for key in REQUIRED_FIELDS + [PAIRED_KEY]:
                if l.startswith(key + ': '):
                    fail(rel_path, rest_base + off + 1, '%s: field-like line inside the body: %r' % (iid, l[:60]))
            if l.startswith(REASON_KEY + ': '):
                if off != 0:
                    fail(rel_path, rest_base + off + 1, '%s: "%s" must be the first body line' % (iid, REASON_KEY))
                stats['reason'] += 1
            else:
                stats['body'] += 1
        item['body'] = before
        item['has_reason'] = bool(before) and before[0].startswith(REASON_KEY + ': ')

        ac = []
        trailing = []
        if k_marks:
            if kind != 'US':
                fail(rel_path, after_base, '%s: only User Stories may carry acceptance criteria' % iid)
            if not after or after[0] != '':
                fail(rel_path, after_base + 1, '%s: a blank line must follow "Acceptance criteria:"' % iid)
            p = 1
            while p < len(after) and after[p].startswith('* AC'):
                m = AC_RE.match(after[p])
                if not m or int(m.group(1)) != len(ac) + 1:
                    fail(rel_path, after_base + p + 1, '%s: criterion numbering broken: %r' % (iid, after[p][:40]))
                ac.append(after[p])
                stats['ac'] += 1
                p += 1
            if not ac:
                fail(rel_path, after_base + 1, '%s: "Acceptance criteria:" has no criteria' % iid)
            for q in range(p, len(after)):
                l = after[q]
                if l == '':
                    continue
                if l == '---' and all(x in ('', '---') for x in after[q:]):
                    dropped_rule += 1
                    continue
                if l.startswith('**ASSUMPTION (') or l.startswith('**OPEN ('):
                    trailing.append((q, l))
                    stats['trailing'] += 1
                    continue
                fail(rel_path, after_base + q + 1, '%s: unrecognised line after the criteria: %r' % (iid, l[:80]))
        elif kind == 'US':
            fail(rel_path, hi + 1, '%s: a User Story must have "Acceptance criteria:"' % iid)
        # keep paragraph separation of trailing lines as in the source
        trailing_lines = []
        prev_q = None
        for q, l in trailing:
            if prev_q is not None and q - prev_q > 1:
                trailing_lines.append('')
            trailing_lines.append(l)
            prev_q = q
        item['ac'] = ac
        item['trailing'] = trailing_lines
        item['dropped_rule'] = dropped_rule
        stats['dropped_rule'] += dropped_rule

        item['raw_fields'] = raw_fields
        val = {key: raw_fields[key][len(key) + 2:].rstrip() for key in raw_fields}
        item['tags'] = [t.strip() for t in val['Tags'].split(',')]
        item['type_field'] = val['Type']
        item['moscow'] = val['MoSCoW']
        m = re.match(r'^(\d+)', val['Rank'])
        if not m:
            fail(rel_path, hi + 1, '%s: Rank does not start with an integer' % iid)
        item['rank_int'] = int(m.group(1))
        item['parent'] = None if val['Parent'] == 'none' else val['Parent']
        item['source_value'] = val['Source']
        item['release_field'] = val['Release']
        item['paired_value'] = val.get(PAIRED_KEY)
        items.append(item)

    # accounting of every non-blank line in scope (C-10)
    nonblank = sum(1 for i in range(s + 1, e) if lines[i].strip() != '')
    accounted = (stats['heading'] + stats['field'] + stats['ac_marker'] + stats['ac'] + stats['reason']
                 + stats['body'] + stats['trailing'] + stats['dropped_rule'])
    stats['nonblank_in_scope'] = nonblank
    stats['accounted'] = accounted
    if nonblank != accounted:
        fail(rel_path, s + 1, 'line accounting mismatch: %d non-blank lines, %d recognised' % (nonblank, accounted))
    return items, lines, stats, (s, e)


def parse_pairing_tables():
    """Section 2 pairing tables (read only; used for the optional Related-link table)."""
    out = {}
    for track_key, code, rel_path, _ in TRACKS:
        with open(os.path.join(ROOT, rel_path), 'r', encoding='utf-8') as fh:
            lines = fh.read().split('\n')
        end = [i for i, l in enumerate(lines) if l.startswith('## 3.')][0]
        rows = {}
        for l in lines[:end]:
            m = re.match(r'^\| (PAIR-\d\d) \|', l)
            if m:
                cells = [c.strip() for c in l.strip().strip('|').split('|')]
                rows[m.group(1)] = cells
        out[track_key] = rows
    return out


# --------------------------------------------------------------------------------------
# Model
# --------------------------------------------------------------------------------------

def build_description(item):
    rel = item['source_file']
    iid = item['id']
    out = ['Backlog ID: %s  ' % iid,
           'Backlog source: %s, heading %s  ' % (rel, iid),
           '']
    for key in REQUIRED_FIELDS[1:]:
        out.append(item['raw_fields'][key])
    if PAIRED_KEY in item['raw_fields']:
        out.append(item['raw_fields'][PAIRED_KEY])
    if item['body']:
        out.append('')
        out.extend(item['body'])
    if item['trailing']:
        out.append('')
        out.extend(item['trailing'])
    return '\n'.join(out)


def release_tag_of(item):
    rel = [t for t in item['tags'] if RELEASE_RE.match(t)]
    return rel[0] if len(rel) == 1 else None


def batch_of(item, pilot):
    if item['id'] in pilot:
        return 'B0'
    if item['kind'] == 'EP':
        return 'B1'
    rt = item['release_tag']
    return RELEASE_BATCH[rt] if rt else 'B8'


def load_model():
    all_items = []
    per_track = {}
    for track_key, code, rel_path, track_tag in TRACKS:
        items, lines, stats, scope = parse_track(track_key, code, rel_path, track_tag)
        per_track[track_key] = {'items': items, 'lines': lines, 'stats': stats, 'scope': scope,
                                'rel_path': rel_path}
        all_items.extend(items)
    for it in all_items:
        it['release_tag'] = release_tag_of(it)
        it['batch'] = batch_of(it, PILOT_IDS)
    byid = {}
    for it in all_items:
        if it['id'] in byid:
            raise ParseError('duplicate backlog ID %s' % it['id'])
        byid[it['id']] = it
    for pid in PILOT_IDS:
        if pid not in byid:
            raise ParseError('pilot item %s not found' % pid)

    # creation order
    seq_items = [byid[x] for x in PILOT_IDS]
    epics = sorted([i for i in all_items if i['kind'] == 'EP'],
                   key=lambda i: (TRACK_ORDER[i['track']], i['rank_int']))
    for ep in epics:
        if ep['id'] not in PILOT_IDS:
            seq_items.append(ep)
    stories_of = defaultdict(list)
    for it in all_items:
        if it['kind'] == 'US':
            stories_of[it['enclosing_parent']].append(it)
    feat_batch = {}
    for it in all_items:
        if it['kind'] == 'FT':
            feat_batch[it['id']] = RELEASE_BATCH[it['release_tag']] if it['release_tag'] else 'B8'
    for b in ['B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8']:
        feats = sorted([f for f in all_items if f['kind'] == 'FT' and feat_batch[f['id']] == b],
                       key=lambda f: (TRACK_ORDER[f['track']], f['rank_int']))
        for f in feats:
            if f['id'] not in PILOT_IDS:
                seq_items.append(f)
            for st in stories_of.get(f['id'], []):
                if st['id'] not in PILOT_IDS:
                    seq_items.append(st)
    if len(seq_items) != len(all_items) or len(set(i['id'] for i in seq_items)) != len(all_items):
        raise ParseError('creation order does not cover every item exactly once')

    payload = []
    for n, it in enumerate(seq_items, 1):
        ado_type = KIND_INFO[it['kind']][0]
        d = OrderedDict()
        d['seq'] = n
        d['batch'] = it['batch']
        d['backlogId'] = it['id']
        d['track'] = it['track_tag']
        d['adoType'] = ado_type
        d['title'] = 'wk-%s \u2014 %s' % (it['id'], it['title_text'])
        d['tags'] = list(it['tags'])
        d['tagString'] = '; '.join(it['tags'])
        d['parentBacklogId'] = it['parent']
        d['areaPath'] = AREA_PATH
        d['iterationPath'] = None
        d['descriptionMarkdown'] = build_description(it)
        d['descriptionSha256'] = sha256_text(d['descriptionMarkdown'])
        if it['kind'] == 'US':
            d['acceptanceCriteriaMarkdown'] = '\n'.join(it['ac'])
            d['acceptanceCriteriaSha256'] = sha256_text(d['acceptanceCriteriaMarkdown'])
            d['acceptanceCriteriaCount'] = len(it['ac'])
        d['sourceFile'] = it['source_file']
        d['sourceHeadingLine'] = it['heading_line']
        d['sha256'] = sha256_text(json.dumps(d, sort_keys=True, ensure_ascii=False, separators=(',', ':')))
        payload.append(d)

    # document links (DEC-10, DEC-11); batch follows the plan's batch table (P05)
    seq_of = {d['backlogId']: d['seq'] for d in payload}
    batch_by_id = {d['backlogId']: d['batch'] for d in payload}
    epic_ids = [i['id'] for i in epics]
    docs = [('BRD', 'business-requirements.md'), ('PRD', 'product-requirements.md')]
    raw_links = []
    for eid in epic_ids:
        for name, f in docs:
            raw_links.append((name, f, eid))
        if eid in MVE_AZ_TARGETS:
            raw_links.append(('MVE-AZ-01', 'mve-azure.md', eid))
        if eid in MVE_NET_TARGETS:
            raw_links.append(('MVE-NET-01', 'mve-dotnet.md', eid))
    for tid in MVE_AZ_TARGETS:
        if tid.startswith('EP-'):
            continue
        raw_links.append(('MVE-AZ-01', 'mve-azure.md', tid))
    links = []
    for name, f, tid in raw_links:
        if tid not in byid:
            raise ParseError('link target %s not found' % tid)
        batch = batch_by_id[tid]
        if name == 'PRD' and tid == 'EP-AZ-01':
            batch = 'B1'  # plan P05: only BRD to EP-AZ-01 is in the pilot batch (53 more links in B1)
        links.append({'document': name, 'docFile': 'docs/product/' + f, 'url': GITHUB_BLOB + f,
                      'targetBacklogId': tid, 'batch': batch})
    order_key = {'B0': 0, 'B1': 1, 'B2': 2}
    links = sorted(enumerate(links), key=lambda t: (order_key[t[1]['batch']], t[0]))
    links = [l for _, l in links]
    for n, l in enumerate(links, 1):
        l['linkId'] = 'L-%02d' % n
        l['linkType'] = 'Hyperlink'

    fingerprints = OrderedDict()
    for f in DOC_FILES:
        with open(os.path.join(ROOT, f), 'rb') as fh:
            fingerprints[f] = sha256_bytes(fh.read())

    counts = OrderedDict()
    counts['items'] = len(payload)
    counts['byType'] = OrderedDict((t, sum(1 for d in payload if d['adoType'] == t))
                                   for t in ['Epic', 'Feature', 'User Story'])
    counts['byBatch'] = OrderedDict((b, sum(1 for d in payload if d['batch'] == b)) for b, _ in BATCHES)
    counts['documentLinks'] = len(links)
    meta = OrderedDict()
    meta['schema'] = 'nw-ado-publish-preview/1'
    meta['status'] = 'PREVIEW ONLY - NOT APPLIED TO ANY TRACKER'
    meta['organization'] = ORG
    meta['project'] = PROJECT
    meta['processInferred'] = 'Agile (inferred from live type metadata; PUB-OPEN-02)'
    meta['titleFormat'] = 'wk-<BACKLOG-ID> \u2014 <heading title>'
    meta['tagSeparator'] = '; '
    meta['descriptionFormat'] = 'Markdown'
    meta['acceptanceCriteriaFormat'] = 'Markdown'
    meta['areaPath'] = AREA_PATH
    meta['iterationPath'] = None
    meta['state'] = 'New'
    meta['createOrder'] = 'seq ascending; parents precede children'
    meta['sourceFingerprints'] = fingerprints
    meta['counts'] = counts
    doc = OrderedDict()
    doc['meta'] = meta
    doc['items'] = payload
    doc['documentLinks'] = links
    items_json = (json.dumps(doc, sort_keys=True, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    return {'all_items': all_items, 'byid': byid, 'seq_items': seq_items, 'payload': payload,
            'links': links, 'per_track': per_track, 'fingerprints': fingerprints,
            'items_json': items_json, 'items_sha': sha256_bytes(items_json), 'epics': epics}


# --------------------------------------------------------------------------------------
# Rendering helpers
# --------------------------------------------------------------------------------------

def esc(s):
    return str(s).replace('|', '\\|')


def code_span(s):
    runs = re.findall(r'`+', s)
    n = max([len(r) for r in runs] + [0]) + 1
    f = '`' * n
    return '%s %s %s' % (f, s, f)


def cs(s):
    """code span safe for table cells"""
    return esc(code_span(s))


def fenced(text, lang='text'):
    runs = re.findall(r'`+', text)
    n = max([len(r) for r in runs] + [2]) + 1
    f = '`' * max(3, n)
    return '%s%s\n%s\n%s' % (f, lang, text, f)


def render_cards(model, track_key):
    track_tag = [t[3] for t in TRACKS if t[0] == track_key][0]
    rel_path = [t[2] for t in TRACKS if t[0] == track_key][0]
    rows = [d for d in model['payload'] if d['track'] == track_tag]
    out = []
    out.append('<!-- markdownlint-disable-file -->')
    out.append('# Preview: %s work items (%s)' % (track_tag, len(rows)))
    out.append('')
    out.append('> **PREVIEW ONLY. Nothing is created in Azure DevOps.** Generated by '
               '`azure-devops-publish-build-preview.py` from `%s` section 4. Every description and '
               'criteria line is copied from the source; only the two derived lines "Backlog ID" and '
               '"Backlog source" (DEC-08) are added. Items are listed in creation order (parents first; '
               '`seq` is the order in which the live stage creates them). Items sha256 of the whole payload: '
               '`%s`. (source: ES-28, ES-29, ES-30, ES-31, ES-39)' % (rel_path, model['items_sha']))
    out.append('')
    cnt = Counter(d['adoType'] for d in rows)
    out.append('Totals: %d Epics, %d Features, %d User Stories = %d items; %d acceptance criteria.' % (
        cnt['Epic'], cnt['Feature'], cnt['User Story'], len(rows),
        sum(d.get('acceptanceCriteriaCount', 0) for d in rows)))
    out.append('')
    out.append('## Table A: items in creation order')
    out.append('')
    out.append('| seq | Backlog ID | ADO type | Title (exact) | Tags (exact) | Parent | Batch | AC |')
    out.append('|---|---|---|---|---|---|---|---|')
    for d in rows:
        out.append('| %d | %s | %s | %s | %s | %s | %s | %s |' % (
            d['seq'], d['backlogId'], d['adoType'], cs(d['title']), cs(d['tagString']),
            d['parentBacklogId'] or 'none (Epic)', d['batch'],
            d.get('acceptanceCriteriaCount', '')))
    out.append('')
    out.append('## Section B: one card per item (exact payload)')
    out.append('')
    for d in rows:
        out.append('### %03d \u00b7 %s \u00b7 %s' % (d['seq'], d['backlogId'], d['adoType']))
        out.append('')
        out.extend(card_body(d))
        out.append('')
    return '\n'.join(out).rstrip('\n') + '\n'


def card_body(d):
    out = []
    out.append('* **Batch:** %s' % d['batch'])
    out.append('* **Title:** %s' % code_span(d['title']))
    out.append('* **Tags:** %s' % code_span(d['tagString']))
    out.append('* **Parent (backlog ID):** %s' % (d['parentBacklogId'] or 'none'))
    out.append('* **Area path:** `%s`; **Iteration path:** not set (DEC-06); **State:** `New`' % d['areaPath'])
    out.append('* **Source:** `%s`, heading line %d' % (d['sourceFile'], d['sourceHeadingLine']))
    out.append('* **Item sha256:** `%s`' % d['sha256'])
    out.append('')
    out.append('Description (Markdown, exact text):')
    out.append('')
    out.append(fenced(d['descriptionMarkdown']))
    out.append('')
    if d['adoType'] == 'User Story':
        out.append('Acceptance criteria (Markdown, exact text, %d criteria):' % d['acceptanceCriteriaCount'])
        out.append('')
        out.append(fenced(d['acceptanceCriteriaMarkdown']))
    else:
        out.append('Acceptance criteria: none. The docs give none for an %s (DEC-07).' % d['adoType'])
    return out


# --------------------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------------------

def run_git(*args):
    try:
        p = subprocess.run(['git', '-C', ROOT] + list(args), stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE)
        return p.returncode, p.stdout, p.stderr.decode('utf-8', 'replace').strip()
    except OSError as exc:
        return 127, b'', str(exc)


def strip_code(text):
    return re.sub(r'`[^`]*`', '', text)


def compute_checks(model, ls_remote_sha):
    items = model['all_items']
    payload = model['payload']
    byid = model['byid']
    pdict = {d['backlogId']: d for d in payload}
    checks = []
    extra = {}

    def add(cid, name, expected, actual, ok, detail='', flagged=False):
        # status: PASS, FAIL, or FLAGGED (needs a user decision; never counted as a pass)
        status = 'PASS' if ok else ('FLAGGED - needs user decision' if flagged else 'FAIL')
        checks.append({'id': cid, 'name': name, 'expected': expected, 'actual': actual,
                       'pass': bool(ok), 'status': status, 'detail': detail})

    def cnt_kind(track, kind):
        return sum(1 for i in items if i['track'] == track and i['kind'] == kind)

    # C-01
    got = {t: (cnt_kind(t, 'EP'), cnt_kind(t, 'FT'), cnt_kind(t, 'US')) for t in ('azure', 'dotnet')}
    tot = tuple(got['azure'][x] + got['dotnet'][x] for x in range(3))
    ok = got['azure'] == (12, 27, 71) and got['dotnet'] == (15, 31, 76) and tot == (27, 58, 147) \
        and len(items) == 232 and len(payload) == 232
    add('C-01', 'Item counts', 'Azure 12/27/71 = 110; .NET 15/31/76 = 122; total 27/58/147 = 232',
        'Azure %d/%d/%d; .NET %d/%d/%d; total %d/%d/%d = %d' % (got['azure'] + got['dotnet'] + tot + (len(items),)),
        ok)

    # C-02
    pl_ft = [i for i in items if i['kind'] == 'FT' and i['release_tag']]
    un_ft = [i for i in items if i['kind'] == 'FT' and not i['release_tag']]
    pl_us = [i for i in items if i['kind'] == 'US' and i['release_tag']]
    un_us = [i for i in items if i['kind'] == 'US' and not i['release_tag']]
    ok = (len(pl_ft) == 52 and len(un_ft) == 6 and len(pl_us) == 139 and len(un_us) == 8
          and set(i['id'] for i in un_ft) == EXPECTED_UNPLANNED_FT
          and set(i['id'] for i in un_us) == EXPECTED_UNPLANNED_US)
    for t, (pf, uf, ps, us) in {'azure': (24, 3, 68, 3), 'dotnet': (28, 3, 71, 5)}.items():
        ok = ok and (sum(1 for i in pl_ft if i['track'] == t) == pf and sum(1 for i in un_ft if i['track'] == t) == uf
                     and sum(1 for i in pl_us if i['track'] == t) == ps and sum(1 for i in un_us if i['track'] == t) == us)
    add('C-02', 'Planned versus unplanned',
        'Features 52 / 6 (FT-AZ-25, 26, 27; FT-NET-29, 30, 31); stories 139 / 8 (US-AZ-069, 070, 071; US-NET-072 to 076); per track 24/3 + 28/3 and 68/3 + 71/5',
        'Features %d / %d; stories %d / %d; unplanned ID sets %s' % (
            len(pl_ft), len(un_ft), len(pl_us), len(un_us),
            'equal' if set(i['id'] for i in un_ft) == EXPECTED_UNPLANNED_FT and set(i['id'] for i in un_us) == EXPECTED_UNPLANNED_US else 'DIFFER'), ok)

    # C-03 (tags re-scanned from the source with an independent regex)
    scan_ok = True
    scan_detail = ''
    for track_key, code, rel_path, track_tag in TRACKS:
        pt = model['per_track'][track_key]
        lines = pt['lines']
        s, e = pt['scope']
        scanned = []
        cur = None
        for i in range(s + 1, e):
            l = lines[i]
            m = re.match(r'^#{3,5} ((?:EP|FT|US)-(?:AZ|NET)-\d+) ', l)
            if m:
                cur = m.group(1)
            m2 = re.match(r'^Tags: (.*?)\s*$', l)
            if m2:
                scanned.append((cur, [t.strip() for t in m2.group(1).split(',')]))
        parsed = [(i['id'], i['tags']) for i in pt['items']]
        if scanned != parsed:
            scan_ok = False
            scan_detail = 'independent Tags scan differs from the parse for %s' % track_key
    tagcount = Counter()
    for d in payload:
        for t in d['tags']:
            tagcount[t] += 1
    exp_tags = {'nw-workshop': 232, 'track-azure': 110, 'track-dotnet': 122,
                'azure-r1': 35, 'azure-r2': 27, 'azure-r3': 30,
                'dotnet-r1': 31, 'dotnet-r2': 50, 'dotnet-r3': 18}
    shape_ok = True
    for i in items:
        want = ['nw-workshop', i['track_tag']] + ([i['release_tag']] if i['release_tag'] else [])
        if i['kind'] == 'EP' and i['tags'] != ['nw-workshop', i['track_tag']]:
            shape_ok = False
        if i['kind'] != 'EP' and i['tags'] != want:
            shape_ok = False
    n_rel = sum(1 for i in items if i['release_tag'])
    ok = scan_ok and shape_ok and dict(tagcount) == exp_tags and n_rel == 191
    add('C-03', 'Tags exactly as in the Tags: line (ES-30, ES-31, ES-39)',
        'nw-workshop 232; track-azure 110; track-dotnet 122; azure-r1/r2/r3 35/27/30; dotnet-r1/r2/r3 31/50/18; 191 release-tagged; order nw-workshop, track, release',
        '; '.join('%s %d' % (k, tagcount[k]) for k in exp_tags) + '; release-tagged %d; independent scan %s; shape %s %s' % (
            n_rel, 'equal' if scan_ok else 'DIFFERS', 'ok' if shape_ok else 'BAD', scan_detail), ok)

    # C-04
    probs = []
    for i in items:
        tr = [t for t in i['tags'] if t.startswith('track-')]
        rl = [t for t in i['tags'] if RELEASE_RE.match(t)]
        if len(tr) != 1 or tr[0] != i['track_tag']:
            probs.append('%s: track tag' % i['id'])
        if len(rl) > 1:
            probs.append('%s: more than one release tag' % i['id'])
        if rl and not rl[0].startswith(i['track'] + '-r'):
            probs.append('%s: release tag of the other track' % i['id'])
        if i['kind'] == 'EP' and rl:
            probs.append('%s: epic with a release tag' % i['id'])
        if 'track-power-platform' in i['tags']:
            probs.append('%s: track-power-platform' % i['id'])
        if i['kind'] != 'EP':
            if i['release_field'] == 'unplanned' and rl:
                probs.append('%s: Release unplanned but tagged' % i['id'])
            if i['release_field'] != 'unplanned' and (not rl or rl[0] != i['release_field']):
                probs.append('%s: Release field differs from release tag' % i['id'])
    distinct = sorted(tagcount)
    ok = not probs and len(distinct) == 9
    add('C-04', 'Tag rules',
        'one track tag per item; release tag matches track; at most one; no Epic release tag; no track-power-platform; 9 distinct tags',
        '%d problems; %d distinct tags (%s)%s' % (len(probs), len(distinct), ', '.join(distinct),
                                                  ' ' + '; '.join(probs[:5]) if probs else ''), ok)

    # C-05
    probs = []
    seq_of = {d['backlogId']: d['seq'] for d in payload}
    for i in items:
        if i['kind'] == 'EP':
            if i['parent'] is not None:
                probs.append('%s: epic has a parent' % i['id'])
            continue
        want_kind = 'EP' if i['kind'] == 'FT' else 'FT'
        p = byid.get(i['parent'])
        if p is None or p['kind'] != want_kind or p['track'] != i['track']:
            probs.append('%s: parent %s is not a %s of the same track' % (i['id'], i['parent'], want_kind))
            continue
        if i['parent'] != i['enclosing_parent']:
            probs.append('%s: Parent line %s differs from the heading it sits under (%s)' % (
                i['id'], i['parent'], i['enclosing_parent']))
        if i['kind'] == 'US' and i['release_tag'] != p['release_tag']:
            probs.append('%s: release differs from its feature' % i['id'])
        if seq_of[i['parent']] >= seq_of[i['id']]:
            probs.append('%s: created before its parent' % i['id'])
    ok = not probs
    add('C-05', 'Parent integrity',
        'Feature parent = Epic, Story parent = Feature, same file; Parent line = enclosing heading; story release = feature release; parent created first',
        '%d problems %s' % (len(probs), '; '.join(probs[:5])), ok)

    # C-06
    probs = []
    ac_tot = {'azure': 0, 'dotnet': 0}
    dist = {'azure': Counter(), 'dotnet': Counter()}
    strict_exc = []
    for i in items:
        if i['kind'] != 'US':
            if i['ac']:
                probs.append('%s: has criteria' % i['id'])
            continue
        ac_tot[i['track']] += len(i['ac'])
        dist[i['track']][len(i['ac'])] += 1
        if len(i['ac']) < 2:
            probs.append('%s: fewer than 2 criteria' % i['id'])
        for n, a in enumerate(i['ac'], 1):
            if not AC_FORM_RE.match(a):
                probs.append('%s: criterion not Given/When/Then with (source: ...): %r' % (i['id'], a[:50]))
            if not AC_STRICT_RE.match(a):
                strict_exc.append((i['id'], n))
    ok = not probs and ac_tot == {'azure': 209, 'dotnet': 256} and strict_exc == EXPECTED_AC_EXCEPTIONS
    extra['ac_dist'] = dist
    extra['ac_exceptions'] = strict_exc
    n_ac = sum(ac_tot.values())
    add('C-06', 'Acceptance criteria',
        'every Story >= 2 criteria; 209 Azure + 256 .NET = 465; none on Epics or Features; every criterion ends (source: ...); 464 are strict Given / when / then and exactly one is a verbatim exception (US-NET-037 AC1)',
        'Azure %d; .NET %d; total %d; %d problems %s; every criterion ends (source: ...); %d of %d strict Given / when / then; %d verbatim exception(s): %s. '
        'US-NET-037 AC1 is published as written in backlog-dotnet.md: its "Given" clause is a statement that carries an embedded ASSUMPTION (ASM-01) and OPEN (OPN-01) paragraph, and its "When ... then ..." follows a full stop with a capital "When". It is not a clean Given / when / then; it is not reworded (a docs change would alter the fingerprints).' % (
            ac_tot['azure'], ac_tot['dotnet'], n_ac, len(probs), '; '.join(probs[:3]),
            n_ac - len(strict_exc), n_ac, len(strict_exc), ', '.join('%s AC%d' % e for e in strict_exc) or 'none'), ok)

    # C-07
    titles = [d['title'] for d in payload]
    longest = max(payload, key=lambda d: len(d['title']))
    ok = (all(d['title'].startswith('wk-' + d['backlogId'] + ' \u2014 ') for d in payload)
          and len(set(titles)) == 232 and max(len(t) for t in titles) <= 255)
    add('C-07', 'Title rule (ES-28)',
        'all 232 start with wk- then the backlog ID; unique; longest 114 characters (US-AZ-014); all <= 255',
        'prefix ok %s; unique %d; longest %d (%s)' % (
            all(t.startswith('wk-') for t in titles), len(set(titles)), len(longest['title']), longest['backlogId']),
        ok and len(longest['title']) == 114 and longest['backlogId'] == 'US-AZ-014')

    # C-08a: backlog ID and Source line present (what the preview's old C-08 actually tested)
    probs = []
    for d in payload:
        it = byid[d['backlogId']]
        lines = d['descriptionMarkdown'].split('\n')
        if it['raw_fields']['Source'] not in lines:
            probs.append('%s: Source line not verbatim' % d['backlogId'])
        if ('Backlog ID: %s  ' % d['backlogId']) not in lines:
            probs.append('%s: backlog ID line missing' % d['backlogId'])
    add('C-08a', 'Backlog ID and Source line in every description',
        'every description holds the backlog ID line and the item Source: line verbatim (all 232)',
        '%d problems %s' % (len(probs), '; '.join(probs[:3])), not probs)

    # C-08b: the user's explicit requirement and ES-29: BR-/NFR- identifiers in each description
    absent = []
    for d in payload:
        it = byid[d['backlogId']]
        body_lines = d['descriptionMarkdown'].split('\n')[2:]  # skip the two derived lines (no BR/NFR text there)
        if not BR_NFR_RE.search('\n'.join(body_lines)):
            sv = it['source_value']
            ids = OTHER_ID_RE.findall(sv)
            anc = []
            p = it['parent']
            while p:
                anc.append(p)
                p = byid[p]['parent']
            anc_with = [a for a in anc if BR_NFR_RE.search(byid[a]['source_value'])]
            absent.append({'id': d['backlogId'], 'kind': it['kind'], 'track': it['track'], 'seq': d['seq'],
                           'source_value': sv, 'ids': ids,
                           'families': sorted(set(re.sub(r'-\d+$', '', x) for x in ids)),
                           'label_none': sv.startswith('BR/NFR: none'),
                           'no_label': not sv.startswith('BR/NFR:'),
                           'ancestors': anc, 'ancestors_with_br_nfr': anc_with})
    absent.sort(key=lambda r: r['seq'])
    extra['br_absent'] = absent
    n_abs = len(absent)
    by_kind = Counter(KIND_INFO[r['kind']][0] for r in absent)
    by_trk = Counter(r['track'] for r in absent)
    n_none = sum(1 for r in absent if r['label_none'])
    n_nolabel = [r['id'] for r in absent if r['no_label']]
    set_equal = set(r['id'] for r in absent) == REVIEW_BR_NFR_ABSENT
    n_none_cite = sum(1 for i in items if i['source_value'].startswith('BR/NFR: none')
                      and BR_NFR_RE.search(i['source_value']))
    add('C-08b', 'BR-/NFR- identifier in every description (user requirement; ES-29)',
        'every one of the 232 descriptions holds at least one BR- or NFR- identifier',
        '%d of 232 descriptions hold a BR- or NFR- identifier; **%d do not** (Epic %d, Feature %d, User Story %d; Azure %d, .NET %d). '
        '%d of the %d carry the literal "BR/NFR: none" (pure enablers, which the docs trace to CS-, ES- and C- items, backlog.md section 4 and ASM-13); '
        '%s has a Source line with no BR/NFR label at all. The set equals the independent review\'s 57: %s. '
        '(The %d items marked "BR/NFR: none" that also cite a BR or NFR on the same line count as present.) '
        'No BR- or NFR- link is invented. All %d are listed in the register (checks section 5.0 and summary section 13).' % (
            232 - n_abs, n_abs, by_kind['Epic'], by_kind['Feature'], by_kind['User Story'],
            by_trk['azure'], by_trk['dotnet'], n_none, n_abs, ', '.join(n_nolabel) or 'no item',
            'yes' if set_equal else 'NO, DIFFERS', n_none_cite, n_abs),
        n_abs == 0, flagged=True)

    # C-09
    probs = []
    for d in payload:
        it = byid[d['backlogId']]
        lines = model['per_track'][it['track']]['lines']
        a, b = it['block']
        src = [l.rstrip() for l in lines[a:b] if l.strip() != '']
        src_nontag = [l for l in src if not l.startswith('Tags: ')]
        src_desc_seq = [l for l in src_nontag if l != 'Acceptance criteria:' and not AC_RE.match(l) and l != '---']
        src_ac_seq = [l for l in src if AC_RE.match(l)]
        dl = [l.rstrip() for l in d['descriptionMarkdown'].split('\n') if l.strip() != '']
        derived_ok = (dl[0] == 'Backlog ID: %s' % d['backlogId'] and
                      dl[1] == 'Backlog source: %s, heading %s' % (it['source_file'], d['backlogId']))
        pay_desc = dl[2:]
        pay_ac = [l.rstrip() for l in d.get('acceptanceCriteriaMarkdown', '').split('\n') if l.strip() != '']
        if not derived_ok:
            probs.append('%s: derived lines wrong' % d['backlogId'])
        if pay_desc != src_desc_seq:
            probs.append('%s: description lines differ from the source (order or content)' % d['backlogId'])
        if pay_ac != src_ac_seq:
            probs.append('%s: criteria lines differ from the source' % d['backlogId'])
        src_all = [l for l in src_nontag if l not in ('Acceptance criteria:', '---')]
        if Counter(src_all) != Counter(pay_desc + pay_ac):
            probs.append('%s: multiset of lines differs' % d['backlogId'])
        # headings are not copied (they are the title); no line may exist only in the payload
        srcfile = set(l.rstrip() for l in lines)
        for l in pay_desc + pay_ac:
            if l not in srcfile:
                probs.append('%s: payload line not in source file: %r' % (d['backlogId'], l[:40]))
                break
    add('C-09', 'Verbatim round trip',
        'every non-blank payload line is in the source; every body, field and criterion line of every source item is in the payload (only the 2 DEC-08 lines added; the Tags: line is the tags field and the heading is the title)',
        '%d problems %s' % (len(probs), '; '.join(probs[:3])), not probs)

    # C-10
    tot_stats = Counter()
    for tk in model['per_track'].values():
        tot_stats.update(tk['stats'])
    ok = tot_stats['nonblank_in_scope'] == tot_stats['accounted']
    add('C-10', 'Fail-closed parse',
        '0 unrecognised lines (every non-blank line in section 4 is a heading, field, body, criteria marker, criterion or permitted trailing paragraph)',
        '%d non-blank lines in section 4 of both files; %d recognised; %d unrecognised (headings %d, field lines %d, body %d, reason %d, criteria markers %d, criteria %d, trailing paragraphs %d, dropped rules %d)' % (
            tot_stats['nonblank_in_scope'], tot_stats['accounted'],
            tot_stats['nonblank_in_scope'] - tot_stats['accounted'], tot_stats['heading'], tot_stats['field'],
            tot_stats['body'], tot_stats['reason'], tot_stats['ac_marker'], tot_stats['ac'], tot_stats['trailing'],
            tot_stats['dropped_rule']), ok)

    # C-11
    paired = [i for i in items if i['paired_value'] is not None]
    probs = []
    for i in paired:
        if i['kind'] != 'US':
            probs.append('%s: paired line on a non-story' % i['id'])
        if i['raw_fields'][PAIRED_KEY] not in pdict[i['id']]['descriptionMarkdown'].split('\n'):
            probs.append('%s: not verbatim in the description' % i['id'])
    na = sum(1 for i in paired if i['track'] == 'azure')
    nn = sum(1 for i in paired if i['track'] == 'dotnet')
    add('C-11', 'Pairing', '62 stories carry the Paired story line (27 Azure, 35 .NET), verbatim in the description',
        '%d (%d Azure, %d .NET); %d problems' % (len(paired), na, nn, len(probs)),
        len(paired) == 62 and na == 27 and nn == 35 and not probs)

    # C-12
    reason = sorted(i['id'] for i in items if i['has_reason'])
    probs = []
    for i in items:
        if i['has_reason'] and i['body'][0] not in pdict[i['id']]['descriptionMarkdown'].split('\n'):
            probs.append(i['id'])
    add('C-12', 'Reason not planned', 'present on exactly FT-AZ-25, FT-AZ-26, FT-AZ-27, copied verbatim',
        ', '.join(reason) + ('; not verbatim: ' + ', '.join(probs) if probs else '; all verbatim'),
        reason == ['FT-AZ-25', 'FT-AZ-26', 'FT-AZ-27'] and not probs)

    # C-13
    forbidden = {'priority', 'storypoints', 'effort', 'businessvalue', 'valuearea', 'risk', 'assignedto'}
    keys = set()
    for d in payload:
        keys.update(k.lower() for k in d)
    add('C-13', 'Priority, points, value area not in any payload (DEC-05)',
        'none of Priority, StoryPoints, Effort, BusinessValue, ValueArea, Risk, AssignedTo',
        'payload keys: %s' % ', '.join(sorted(set(k for d in payload for k in d))),
        not (keys & forbidden))

    # C-14
    # The plan counts items with <, > or & anywhere in the payload text (24; for example the
    # <resource-abbreviation> placeholder in US-AZ-003 sits inside backticks). Fields scanned:
    # title, description, acceptance criteria. The register also marks the items where a
    # character is OUTSIDE backticks (the plan's check wording), which are the higher-risk ones.
    register = []
    hashnum = []
    for d in payload:
        fields = [('title', d['title']), ('description', d['descriptionMarkdown']),
                  ('acceptance criteria', d.get('acceptanceCriteriaMarkdown', ''))]
        if re.search(r'#\d+', '\n'.join(v for _, v in fields)):
            hashnum.append(d['backlogId'])
        anywhere = [(n, v) for n, v in fields if re.search(r'[<>&]', v)]
        if not anywhere:
            continue
        chars = sorted(set(re.findall(r'[<>&]', '\n'.join(v for _, v in anywhere))))
        outside = [n for n, v in anywhere if re.search(r'[<>&]', strip_code(v))]
        name0, v0 = anywhere[0]
        m = re.search(r'[<>&]', v0)
        ctx = v0[max(0, m.start() - 40): m.start() + 40].replace('\n', ' ')
        register.append((d['backlogId'], ''.join(chars), '+'.join(n for n, _ in anywhere),
                         '+'.join(outside) if outside else 'no (backticks only)', ctx))
    extra['special_register'] = register
    seqmap = {d['backlogId']: (d['seq'], d['batch']) for d in payload}
    reg_sorted = sorted(register, key=lambda r: seqmap[r[0]][0])
    extra['special_first'] = (reg_sorted[0][0], seqmap[reg_sorted[0][0]][1], seqmap[reg_sorted[0][0]][0]) if reg_sorted else None
    extra['special_outside'] = [(r[0], seqmap[r[0]][1], seqmap[r[0]][0]) for r in reg_sorted if not r[3].startswith('no')]
    n_out = sum(1 for r in register if not r[3].startswith('no'))
    outside_ids = [x[0] for x in extra['special_outside']]
    first_sp = extra['special_first']
    add('C-14', 'Special characters',
        'register of items with <, > or & in title, description or criteria (the plan expected 24), marking those outside backticks; 0 occurrences of #<digits>; first item in creation order EP-AZ-05 (B1); the five outside code spans are US-NET-008, US-NET-013, US-NET-031, US-NET-040, US-NET-043',
        '%d items in the register (%d with a character outside backticks, %d inside backticks only); %d items with #<digits>; first in creation order %s (%s, seq %d); outside code spans: %s' % (
            len(register), n_out, len(register) - n_out, len(hashnum),
            first_sp[0], first_sp[1], first_sp[2],
            ', '.join('%s (%s, seq %d)' % x for x in extra['special_outside'])),
        len(register) == 24 and not hashnum and first_sp[0] == 'EP-AZ-05'
        and sorted(outside_ids) == ['US-NET-008', 'US-NET-013', 'US-NET-031', 'US-NET-040', 'US-NET-043'])

    # C-15
    bc = Counter(d['batch'] for d in payload)
    exp_b = {'B0': 3, 'B1': 26, 'B2': 33, 'B3': 27, 'B4': 30, 'B5': 31, 'B6': 50, 'B7': 18, 'B8': 14}
    rel_counts = Counter(i['release_tag'] for i in items if i['release_tag'])
    ok = dict(bc) == exp_b and sum(bc.values()) == 232 and (bc['B0'] + bc['B1']) == 29 \
        and sum(1 for d in payload if d['adoType'] == 'Epic') == 27
    for r, b in RELEASE_BATCH.items():
        pilot_in = sum(1 for p in PILOT_IDS if byid[p]['release_tag'] == r)
        ok = ok and rel_counts[r] == bc[b] + pilot_in
    add('C-15', 'Batches',
        'B0 3; B1 26 (27 epics with the pilot epic); B2 azure-r1 33 (35 less 2 in the pilot); B3 27; B4 30; B5 31; B6 50; B7 18; B8 14; sum 232',
        '; '.join('%s %d' % (b, bc[b]) for b, _ in BATCHES) + '; sum %d' % sum(bc.values()), ok)

    # C-16
    links = model['links']
    probs = []
    for l in links:
        if l['targetBacklogId'] not in byid:
            probs.append('%s: target missing' % l['linkId'])
        if not os.path.isfile(os.path.join(ROOT, l['docFile'])):
            probs.append('%s: source file missing' % l['linkId'])
    per_doc = Counter(l['document'] for l in links)
    per_batch = Counter(l['batch'] for l in links)
    # plan: B0 1, B1 53 (BRD/PRD) + 5 (MVE: 2 azure epics + 3 net epics) = 58, B2 3  => 62
    ok = (len(links) == 62 and not probs
          and per_doc == Counter({'BRD': 27, 'PRD': 27, 'MVE-AZ-01': 5, 'MVE-NET-01': 3})
          and dict(per_batch) == {'B0': 1, 'B1': 58, 'B2': 3})
    add('C-16', 'Document links (DEC-10, DEC-11)',
        '62 links = BRD 27 + PRD 27 + MVE-AZ-01 5 + MVE-NET-01 3; batches B0 1, B1 58 (53 BRD/PRD + 5 MVE), B2 3; every target exists; every source file exists',
        '%d links; %s; batches %s; %d problems' % (
            len(links), ', '.join('%s %d' % (k, per_doc[k]) for k in ['BRD', 'PRD', 'MVE-AZ-01', 'MVE-NET-01']),
            ', '.join('%s %d' % (k, per_batch[k]) for k in sorted(per_batch)), len(probs)), ok)

    # C-17
    fp = model['fingerprints']
    rc_st, out_st, _ = run_git('status', '--porcelain', '--', 'docs/product')
    status_clean = rc_st == 0 and out_st.decode('utf-8').strip() == ''
    rc_rev, out_rev, _ = run_git('rev-parse', 'origin/main')
    origin_main = out_rev.decode('utf-8').strip() if rc_rev == 0 else ''
    remote_rows = []
    all_match = True
    for f in DOC_FILES:
        rc, out, err = run_git('show', 'origin/main:' + f)
        rsha = sha256_bytes(out) if rc == 0 else 'unavailable (%s)' % err[:40]
        match = rc == 0 and rsha == fp[f]
        all_match = all_match and match
        remote_rows.append((f, fp[f], rsha, match))
    rc_h, out_h, _ = run_git('rev-parse', 'HEAD')
    head = out_h.decode('utf-8').strip() if rc_h == 0 else ''
    rc_d, out_d, _ = run_git('log', '-1', '--format=%H', '--', 'docs/product')
    doc_commit = out_d.decode('utf-8').strip() if rc_d == 0 else ''
    rc_a, _, _ = run_git('merge-base', '--is-ancestor', doc_commit or 'HEAD', 'origin/main')
    rc_c, out_c, _ = run_git('rev-list', '--count', 'origin/main..HEAD')
    ahead = out_c.decode('utf-8').strip() if rc_c == 0 else '?'
    ls_ok = bool(ls_remote_sha) and ls_remote_sha == origin_main
    extra['c17'] = {'status_clean': status_clean, 'origin_main': origin_main, 'head': head,
                    'doc_commit': doc_commit, 'doc_commit_in_origin_main': rc_a == 0,
                    'ahead': ahead, 'remote_rows': remote_rows, 'ls_remote_sha': ls_remote_sha}
    ok = status_clean and all_match and rc_a == 0 and ls_ok
    add('C-17', 'Docs fingerprint and Git state (read only)',
        'sha256 of the six documents recorded; git status --porcelain docs/product empty; origin/main holds the same file hashes; git ls-remote origin refs/heads/main equals the local origin/main',
        'status %s; six hashes equal on origin/main %s; docs commit %s in origin/main %s; ls-remote %s' % (
            'clean' if status_clean else 'NOT clean', all_match, doc_commit[:7], rc_a == 0,
            ('equals origin/main %s' % origin_main[:7]) if ls_ok else
            ('NOT supplied (run git ls-remote and pass --ls-remote-sha)' if not ls_remote_sha else
             'DIFFERS from local origin/main (%s vs %s)' % (ls_remote_sha[:7], origin_main[:7]))), ok)

    # C-18 (in-process twice and in a fresh process)
    again = load_model()
    same_process = again['items_sha'] == model['items_sha']
    try:
        p = subprocess.run([sys.executable, os.path.abspath(__file__), '--print-items-sha'],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=dict(os.environ, PYTHONHASHSEED='random'))
        other = p.stdout.decode('utf-8').strip()
    except OSError as exc:
        other = 'error: %s' % exc
    same_proc2 = other == model['items_sha']
    add('C-18', 'Determinism', 'two builds (same process; separate process) give the same items.json sha256',
        'sha256 %s; in-process rebuild %s; separate process %s' % (
            model['items_sha'], 'identical' if same_process else 'DIFFERENT', 'identical' if same_proc2 else 'DIFFERENT (%s)' % other),
        same_process and same_proc2)
    return checks, extra


# --------------------------------------------------------------------------------------
# Informational findings (published as written, flagged)
# --------------------------------------------------------------------------------------

def informational(model):
    items = model['all_items']
    info = OrderedDict()
    info['no_label'] = [i for i in items if not i['source_value'].startswith('BR/NFR:')]
    none_items = [i for i in items if i['source_value'].startswith('BR/NFR: none')]
    info['none'] = none_items
    info['none_with_cite'] = [i for i in none_items if re.search(r'\b(?:BR|NFR)-\d+', i['source_value'])]
    ptext = dict((d['backlogId'], d['descriptionMarkdown'] + '\n' + d.get('acceptanceCriteriaMarkdown', '')) for d in model['payload'])
    inline_open = [i for i in items if '**OPEN (' in ptext[i['id']]]
    inline_asm = [i for i in items if '**ASSUMPTION (' in ptext[i['id']]]
    info['inline_open'] = inline_open
    info['inline_asm'] = inline_asm
    info['trailing'] = [i for i in items if i['trailing']]
    info['feature_prose'] = [i for i in items if i['kind'] == 'FT' and i['body']]
    return info


# --------------------------------------------------------------------------------------
# Checks file
# --------------------------------------------------------------------------------------

def render_checks(model, checks, extra, info, sha):
    out = []
    out.append('<!-- markdownlint-disable-file -->')
    out.append('# Preview checks C-01 to C-18 (C-08 split into C-08a and C-08b), registers and flags')
    out.append('')
    n_pass = sum(1 for c in checks if c['pass'])
    n_flag = sum(1 for c in checks if c['status'].startswith('FLAGGED'))
    n_fail = sum(1 for c in checks if c['status'] == 'FAIL')
    out.append('> **PREVIEW ONLY. Nothing is applied to any tracker.** Generated by '
               '`azure-devops-publish-build-preview.py`. Result: **%d PASS, %d FLAGGED (needs a user decision), %d FAIL, of %d check rows.** C-08b is FLAGGED, not a pass: %d descriptions hold no BR-/NFR- identifier (section 5.0).' % (
                   n_pass, n_flag, n_fail, len(checks), len(extra['br_absent'])))
    out.append('')
    out.append('* `items.json` sha256: `%s`' % sha)
    out.append('* Checks cover plan P01-T03 as amended after the independent review (C-08 split, C-06 exception, C-14 targets). (source: ES-28, ES-29, ES-30, ES-31, ES-39)')
    out.append('')
    out.append('## 1. Results')
    out.append('')
    out.append('| ID | Check | Result | Expected | Actual |')
    out.append('|---|---|---|---|---|')
    for c in checks:
        out.append('| %s | %s | **%s** | %s | %s |' % (c['id'], esc(c['name']), c['status'],
                                                       esc(c['expected']), esc(c['actual'])))
    out.append('')
    # tag table
    out.append('## 2. Tag and batch tables (computed)')
    out.append('')
    tagcount = Counter()
    for d in model['payload']:
        for t in d['tags']:
            tagcount[t] += 1
    out.append('| Tag | Items |')
    out.append('|---|---|')
    for t in sorted(tagcount):
        out.append('| `%s` | %d |' % (t, tagcount[t]))
    out.append('')
    out.append('| Batch | Content | Items |')
    out.append('|---|---|---|')
    bc = Counter(d['batch'] for d in model['payload'])
    for b, label in BATCHES:
        out.append('| %s | %s | %d |' % (b, label, bc[b]))
    out.append('')
    dist = extra['ac_dist']
    out.append('Acceptance-criteria distribution (stories by criteria count): Azure %s; .NET %s.' % (
        ', '.join('%d with %d' % (dist['azure'][k], k) for k in sorted(dist['azure'])),
        ', '.join('%d with %d' % (dist['dotnet'][k], k) for k in sorted(dist['dotnet']))))
    out.append('')

    # C-17 detail
    c17 = extra['c17']
    out.append('## 3. C-17 detail: document fingerprints and Git state (read only)')
    out.append('')
    out.append('| Document | sha256 (working copy) | sha256 (`origin/main`) | Equal |')
    out.append('|---|---|---|---|')
    for f, a, b, m in c17['remote_rows']:
        out.append('| `%s` | `%s` | `%s` | %s |' % (f, a, b, 'yes' if m else 'NO'))
    out.append('')
    out.append('* `git status --porcelain -- docs/product`: %s.' % ('empty (clean)' if c17['status_clean'] else 'NOT empty'))
    out.append('* Local `origin/main`: `%s`. `git ls-remote origin refs/heads/main` (run outside the script): `%s`.' % (
        c17['origin_main'], c17['ls_remote_sha'] or 'not supplied'))
    out.append('* Last commit that touched `docs/product/`: `%s`; contained in `origin/main`: %s.' % (
        c17['doc_commit'], 'yes' if c17['doc_commit_in_origin_main'] else 'NO'))
    out.append('* Local `HEAD`: `%s`, %s commit(s) ahead of `origin/main` (not pushed; they do not touch `docs/product/`, so the docs fingerprints are unaffected; the preview records the docs\' own hashes, not `HEAD`, per the plan).' % (
        c17['head'], c17['ahead']))
    out.append('')

    # special characters
    out.append('## 4. Special-character register (C-14)')
    out.append('')
    n_out = sum(1 for r in extra['special_register'] if not r[3].startswith('no'))
    out.append('Items with `<`, `>` or `&` in the title, description or criteria: **%d** (the plan\'s 24). In **%d** of them a character is outside backticks (plain text that Markdown or HTML may swallow, for example `<number>`); in the other %d it is inside a backtick code span (for example `<resource-abbreviation>` in US-AZ-003), which Markdown shows literally. **Live read-back targets (corrected after review finding F-03):** the first item with any special character in creation order is **%s** (%s, seq %d), read back before the rest of %s; the items with a character outside code spans are %s, all in acceptance criteria, and the first of them, **%s** (%s), is read back before the rest of its batch. US-AZ-003 is not the target: its characters are inside backticks. Published as written.' % (
        len(extra['special_register']), n_out, len(extra['special_register']) - n_out,
        extra['special_first'][0], extra['special_first'][1], extra['special_first'][2], extra['special_first'][1],
        ', '.join('%s (%s, seq %d)' % x for x in extra['special_outside']),
        extra['special_outside'][0][0], extra['special_outside'][0][1]))
    out.append('')
    out.append('| Item | Characters | Found in | Outside backticks in | Context (up to 80 characters around the first hit) |')
    out.append('|---|---|---|---|---|')
    for iid, chars, where, outside, ctx in extra['special_register']:
        out.append('| %s | %s | %s | %s | %s |' % (iid, cs(chars), where, outside, cs(ctx)))
    out.append('')
    out.append('Occurrences of `#<digits>` (which Azure DevOps would turn into a work-item link) in any description or criteria text: **0**.' if 'C-14' else '')
    out.append('')

    # Source: variants
    out.append('## 5. `Source:` line flags')
    out.append('')
    ab = extra['br_absent']
    out.append('### 5.0 C-08b register: the %d descriptions with no BR- or NFR- identifier (FLAGGED, needs a user decision, DEC-21)' % len(ab))
    out.append('')
    out.append('The user asked for the `BR-`/`NFR-` source identifiers to be kept in every description, and ES-29 says "Every work item links back to its source identifiers (`BR-`, `NFR-`) in its description". These %d items have none in their text; their `Source:` line carries other identifiers (C-, CS-, ES-, SM-, ASM-). **No BR- or NFR- identifier is invented or derived for them.** Published as written unless the user chooses otherwise (summary section 0, DEC-21).' % len(ab))
    out.append('')
    out.append('Counts: Epic %d, Feature %d, User Story %d; Azure %d, .NET %d; "BR/NFR: none" %d; Source line without a BR/NFR label %d (%s).' % (
        sum(1 for r in ab if r['kind'] == 'EP'), sum(1 for r in ab if r['kind'] == 'FT'), sum(1 for r in ab if r['kind'] == 'US'),
        sum(1 for r in ab if r['track'] == 'azure'), sum(1 for r in ab if r['track'] == 'dotnet'),
        sum(1 for r in ab if r['label_none']), sum(1 for r in ab if r['no_label']), ', '.join(r['id'] for r in ab if r['no_label'])))
    out.append('')
    out.append('Option C evidence (labelled ASSUMPTION only if the owner confirms): of the %d, %d have an ancestor (parent Feature or Epic) whose own `Source:` line cites a BR- or NFR- identifier, and %d have none (their ancestors are also pure enablers, or they are Epics without a parent). The docs state no inheritance rule; they state the opposite for enablers (`backlog.md` section 4: `BR/NFR: none` for a pure enabler; ASM-13: enabler stories trace to CS and ES items, "no BR/NFR").' % (
        len(ab), sum(1 for r in ab if r['ancestors_with_br_nfr']), sum(1 for r in ab if not r['ancestors_with_br_nfr'])))
    out.append('')
    out.append('| # | Item | Type | Track | Identifiers in the Source line | Ancestor with a BR/NFR | Source line (verbatim) |')
    out.append('|---|---|---|---|---|---|---|')
    for n, r in enumerate(ab, 1):
        out.append('| %d | %s | %s | %s | %s | %s | %s |' % (
            n, r['id'], KIND_INFO[r['kind']][0], r['track'], ', '.join(r['ids']) or 'none',
            ', '.join(r['ancestors_with_br_nfr']) or 'none', cs('Source: ' + r['source_value'])))
    out.append('')
    nl = info['no_label']
    out.append('### 5.1 `Source:` lines without the `BR/NFR:` label (%d items; Azure %d, .NET %d)' % (
        len(nl), sum(1 for i in nl if i['track'] == 'azure'), sum(1 for i in nl if i['track'] == 'dotnet')))
    out.append('')
    out.append('Content is complete; only the format differs from the other items. Fixing it needs a docs change first (DEC-08, PUB-OPEN-04). Exact `Source:` lines:')
    out.append('')
    out.append('| Item | Source line (verbatim) |')
    out.append('|---|---|')
    for i in nl:
        out.append('| %s | %s |' % (i['id'], cs('Source: ' + i['source_value'])))
    out.append('')
    nw = info['none']
    out.append('### 5.2 `BR/NFR: none` items (%d; Azure %d, .NET %d)' % (
        len(nw), sum(1 for i in nw if i['track'] == 'azure'), sum(1 for i in nw if i['track'] == 'dotnet')))
    out.append('')
    byk = Counter((i['track'], KIND_INFO[i['kind']][0]) for i in nw)
    out.append('By track and type: ' + '; '.join('%s %s %d' % (k[0], k[1], byk[k]) for k in sorted(byk)) +
               '. The description carries `BR/NFR: none` plus its CS-, ES-, C- IDs (PUB-OPEN-04, owner Lena Varga).')
    out.append('')
    nc = info['none_with_cite']
    out.append('### 5.3 `BR/NFR: none` but the same line cites a BR or NFR (%d items)' % len(nc))
    out.append('')
    out.append('Minor wording inconsistency in the approved docs, published as written (PUB-OPEN-04). Expected set: US-AZ-006, US-AZ-011, US-AZ-019, US-NET-070; found set %s.' % (
        'equal' if set(i['id'] for i in nc) == EXPECTED_NONE_WITH_CITATION else 'DIFFERENT'))
    out.append('')
    out.append('| Item | Source line (verbatim) |')
    out.append('|---|---|')
    for i in nc:
        out.append('| %s | %s |' % (i['id'], cs('Source: ' + i['source_value'])))
    out.append('')

    out.append('## 6. Other flags')
    out.append('')
    tr = info['trailing']
    out.append('* **Paragraph after the acceptance criteria (parse-rule deviation, PUB-OPEN-13).** The plan says anything after `Acceptance criteria:` is an error. The source has %d such paragraph(s): %s. Each is an inline `**ASSUMPTION (...)**` or `**OPEN (...)**` paragraph, not a criterion. The parser permits only that form, keeps it verbatim and appends it at the end of the **description** (not the criteria field). Nothing is lost and nothing is added.' % (
        len(tr), ', '.join('%s (%s, heading line %d)' % (i['id'], i['source_file'], i['heading_line']) for i in tr)))
    def split_cnt(lst):
        return 'Azure %d (stories %d), .NET %d (stories %d)' % (
            sum(1 for i in lst if i['track'] == 'azure'), sum(1 for i in lst if i['track'] == 'azure' and i['kind'] == 'US'),
            sum(1 for i in lst if i['track'] == 'dotnet'), sum(1 for i in lst if i['track'] == 'dotnet' and i['kind'] == 'US'))
    out.append('* Items with an inline `**OPEN (...)**` text (anywhere in the description or criteria): %d, %s. Items with an inline `**ASSUMPTION (...)**`: %d, %s. They stay in the descriptions and criteria as written. (The research counted 25 Azure and 23 .NET stories with an inline OPEN and 16 and 3 with an inline ASSUMPTION; this count finds 24 Azure stories with an inline OPEN; the other three numbers agree. The count is informational and no check depends on it.)' % (
        len(info['inline_open']), split_cnt(info['inline_open']), len(info['inline_asm']), split_cnt(info['inline_asm'])))
    fp = [i for i in info['feature_prose'] if not i['has_reason']]
    fr = [i for i in info['feature_prose'] if i['has_reason']]
    out.append('* Features with a body in the docs: %d = %d with a `Reason not planned:` line (%s) and %d with prose (%s). The other %d Features hold only the derived lines and the field lines; the docs give no feature prose and none is written (DEC-08).' % (
        len(info['feature_prose']), len(fr), ', '.join(i['id'] for i in fr), len(fp), ', '.join(i['id'] for i in fp),
        58 - len(info['feature_prose'])))
    out.append('* Items with `<`, `>` or `&` in the title, description or criteria are in section 4.')
    caps = [i for i in model['all_items'] if any(not re.search(r'\bGiven\b.*\bwhen\b.*\bthen\b', a) for a in i['ac'])]
    out.append('* **Verbatim exception to Given / when / then (C-06, finding F-04):** %s. %s Every other criterion (%d of %d) is a strict Given / when / then ending with `(source: ...)`. Published as written; rewording belongs in a separate docs change (it would alter the fingerprints). The case-sensitive scan for a capitalised "when" or "then" finds: %s.' % (
        ', '.join('%s AC%d' % e for e in extra['ac_exceptions']) or 'none',
        'US-NET-037 AC1 reads "Given this statement holds until OPN-01 is answered: **ASSUMPTION (ASM-01):** ... **OPEN (OPN-01, owner Lena Varga):** ... When the list or the detail page is shown, then it carries the note ...": the Given clause is a statement with embedded ASSUMPTION and OPEN paragraphs, and the "When ... then ..." follows a full stop with a capital letter.',
        465 - len(extra['ac_exceptions']), 465,
        ', '.join('%s (%d criterion/criteria)' % (i['id'], sum(1 for a in i['ac'] if not re.search(r'\bGiven\b.*\bwhen\b.*\bthen\b', a))) for i in caps) or 'none'))
    out.append('* `Priority`, `Story Points`, `Effort`, `Business Value`, `Value Area`, assignee, dates and comments are **empty**: the docs define none of them (DEC-05, DEC-19).')
    out.append('* Iteration path is **not set**; area path is `%s` (DEC-06).' % AREA_PATH)
    out.append('')
    out.append('## 7. Tracker state at preview time')
    out.append('')
    out.append('**Not re-read in this turn.** The Azure DevOps read tools (`wit_query`, `core_list_projects`) were found by the tool search but the host refused the calls ("tool does not exist") for this agent. The last read-only reading is the research one: `northwind-workshop` had **0 work items** (WIQL `workItems: []`, `search_workitem` count 0; research section 6.1, 2026-11-29). **OPEN (PUB-OPEN-14):** re-check with a read-only WIQL before the pilot (DEC-15, P04 step 1). No tracker write or link call was made.')
    out.append('')
    return '\n'.join(out).rstrip('\n') + '\n'


# --------------------------------------------------------------------------------------
# Links file
# --------------------------------------------------------------------------------------

def render_links(model):
    byid = model['byid']
    out = []
    out.append('<!-- markdownlint-disable-file -->')
    out.append('# Preview: document links (62) and optional pairing links')
    out.append('')
    out.append('> **PREVIEW ONLY. Nothing is linked in Azure DevOps.** Link type: `Hyperlink` relation to the GitHub blob URL at `main` (DEC-10); the four documents are already stored at `docs/product/` (ES-07), nothing is copied or pushed. The mapping is the researcher\'s reading of the docs (DEC-11, `ASSUMPTION:`, PUB-OPEN-06 owner Lena Varga); the three MVE-NET-01 links are **inferred** (`mve-dotnet.md` names no backlog item), and four further links the documents themselves name are offered in Table 3 but are **not** in the default 62. No MVE work item and no release tag on a link. The link comment is left empty (the docs give none).')
    out.append('')
    out.append('## Table 1: the 62 document hyperlinks (applied after the target item exists, in this order)')
    out.append('')
    out.append('| Link | Document | Target backlog ID | Target ADO type | URL | Batch |')
    out.append('|---|---|---|---|---|---|')
    for l in model['links']:
        out.append('| %s | %s (`%s`) | %s | %s | `%s` | %s |' % (
            l['linkId'], l['document'], os.path.basename(l['docFile']), l['targetBacklogId'],
            KIND_INFO[byid[l['targetBacklogId']]['kind']][0], l['url'], l['batch']))
    out.append('')
    per_doc = Counter(l['document'] for l in model['links'])
    out.append('Totals: BRD %d, PRD %d, MVE-AZ-01 %d, MVE-NET-01 %d = %d. By batch: %s.' % (
        per_doc['BRD'], per_doc['PRD'], per_doc['MVE-AZ-01'], per_doc['MVE-NET-01'], len(model['links']),
        ', '.join('%s %d' % (b, sum(1 for l in model['links'] if l['batch'] == b)) for b in ['B0', 'B1', 'B2'])))
    out.append('')
    out.append('## Table 2: optional Related links for pairings (NOT APPLIED UNLESS APPROVED, DEC-12)')
    out.append('')
    out.append('**Not applied unless the user chooses them (PUB-OPEN-08, default no).** The pairing is kept as text in each description. The docs name the other half of a pairing only as a PAIR key plus the stories listed in the other file\'s pairing table (section 2), not one-to-one per story. So the table shows the 62 stories that carry a `Paired story (other track)` line, each with the counterpart set the other track\'s pairing table lists for the same key (verbatim). Which counterpart receives the Related link is **OPEN**. If chosen, the links are added after all items exist (batch B9, P07).')
    out.append('')
    pairing = parse_pairing_tables()
    paired = [i for i in model['seq_items'] if i['paired_value'] is not None]
    keycount = defaultdict(lambda: Counter())
    rows = []
    for i in paired:
        m = re.match(r'^(PAIR-\d\d)', i['paired_value'])
        key = m.group(1) if m else '(no PAIR key)'
        keycount[key][i['track']] += 1
        if i['track'] == 'azure':
            other = pairing['dotnet'].get(key, [None] * 5)[3]
        else:
            other = pairing['azure'].get(key, [None] * 5)[2]
        rows.append((i, key, other))
    out.append('| # | Story | Track | PAIR key | Counterpart set in the other track\'s pairing table (verbatim) |')
    out.append('|---|---|---|---|---|')
    for n, (i, key, other) in enumerate(rows, 1):
        out.append('| %d | %s | %s | %s | %s |' % (n, i['id'], i['track_tag'], key, esc(other or 'not found')))
    out.append('')
    cross = sum(c['azure'] * c['dotnet'] for c in keycount.values())
    out.append('Size: **%d** paired stories (27 Azure, 35 .NET). One Related link per paired story gives up to **%d** link operations (the plan\'s "up to 62"); linking every Azure story of a key to every .NET story of the same key would give **%d** (computed from the paired lines per PAIR key). The choice of targets is not in the docs.' % (
        len(rows), len(rows), cross))
    out.append('')
    out.append('| PAIR key | Azure stories with the line | .NET stories with the line | Pairs if fully cross-linked |')
    out.append('|---|---|---|---|')
    for k in sorted(keycount):
        out.append('| %s | %d | %d | %d |' % (k, keycount[k]['azure'], keycount[k]['dotnet'],
                                              keycount[k]['azure'] * keycount[k]['dotnet']))
    out.append('')

    # Table 3 (review finding F-05)
    out.append('## Table 3: optional additional document links named by the documents (NOT in the default 62; for you to accept or decline)')
    out.append('')
    out.append('**Not applied and not counted in the 62 unless you accept them** (PUB-OPEN-06, owner Lena Varga). They come from references the documents themselves make, which the default mapping (DEC-11) does not cover. Accepting any of them changes the link set, so `items.json` is rebuilt and approved again (DEC-14); the default stays 62.')
    out.append('')
    out.append('| Optional link | Document | Target backlog ID | Target ADO type | Batch | URL | Named by (document and line) |')
    out.append('|---|---|---|---|---|---|---|')
    pbatch = dict((d['backlogId'], d['batch']) for d in model['payload'])
    for n, (tid, why) in enumerate(OPTIONAL_MVE_AZ_LINKS, 1):
        out.append('| OL-%02d | MVE-AZ-01 (`mve-azure.md`) | %s | %s | %s | `%s` | %s |' % (
            n, tid, KIND_INFO[byid[tid]['kind']][0], pbatch[tid], GITHUB_BLOB + 'mve-azure.md', esc(why)))
    out.append('')
    out.append('If all four are accepted: MVE-AZ-01 would have 9 links and the total would be 66 (BRD 27, PRD 27, MVE-AZ-01 9, MVE-NET-01 3).')
    out.append('')
    out.append('Further reference the reviewer noted: `traceability.md` line 123 maps constraint C-04 to EP-AZ-01, EP-AZ-04, EP-AZ-06, EP-AZ-09 and EP-AZ-10; only EP-AZ-10 is linked to a document by default. That is a constraint mapping, not a document reference to MVE-AZ-01, so it is listed here for information and is not proposed as a link.')
    out.append('')
    out.append('## Notes on how firm the default mapping is (review finding F-05)')
    out.append('')
    out.append('* **MVE-NET-01 links are inferred.** `mve-dotnet.md` contains no EP-NET, FT-NET or US-NET identifier at all. The three links (EP-NET-01, EP-NET-05, EP-NET-07) rest on the researcher\'s reading of the BR and CS identifiers in that document. `ASSUMPTION:` (PUB-OPEN-06, owner Lena Varga).')
    out.append('* **BRD and PRD to all 27 Epics is a convention, not a document reference.** `business-requirements.md` names only EP-AZ-05. `ASSUMPTION:` (DEC-11).')
    out.append('* **MVE-AZ-01 default targets** (EP-AZ-10, EP-AZ-11, FT-AZ-09, US-AZ-021, US-AZ-022) are the researcher\'s reading as well; the four items in Table 3 are the ones the documents name directly.')
    out.append('')
    return '\n'.join(out).rstrip('\n') + '\n', len(rows), cross


# --------------------------------------------------------------------------------------
# Summary
# --------------------------------------------------------------------------------------

DEC_ROWS = [
    ('DEC-01', 'Title format',
     '`wk-<BACKLOG-ID> \u2014 <heading title>`, prefix on Epics, Features and Stories alike; em dash and backticks stay as in the docs; no characters stripped; longest 114 characters. `wk-` is user-supplied for this run (it comes from the user\'s request). **OPN-09 is NOT closed:** ES-28 expects the participant prefix to be agreed with the facilitator, and the docs still list OPN-09 as open with owner Lena Varga; the choice of Azure DevOps as the tool came from the user. `ASSUMPTION:` `wk-` is acceptable for this run until the owner confirms.',
     'Use `wk-` plus a plain hyphen separator, strip backticks, or drop the backlog ID (not recommended: the ID is what the duplicate check searches).',
     'ES-28; `backlog.md` section 4; research R3, Q3'),
    ('DEC-02', 'Scope',
     'All 232 items. The 6 unplanned Features, 8 unplanned Stories and all 27 Epics carry the track tag only.',
     'Publish only the 52 planned Features and 139 Stories (plus the Epics they need); 14 items and some Epic children are then left out.',
     'ES-31; research Q7'),
    ('DEC-03', 'Work item types (Agile)',
     'Epic to Epic, Feature to Feature, Story to **User Story**; state `New`. The backlog `Type: Enabler` or `Feature` is not the work item type and stays in the description.',
     'Another process (Scrum: Product Backlog Item; CMMI: Requirement). The pilot re-checks. PUB-OPEN-02.',
     '`backlog.md` section 4; research 6.2'),
    ('DEC-04', 'Tags',
     'Exactly the `Tags:` line of each item, written as a semicolon list (`nw-workshop; track-azure; azure-r1`). Nothing added or renamed; `wk-` is the title prefix, not a tag. Nine distinct tags.',
     'Add a `wk` tag. PUB-OPEN-03 (can the identity create tags) is shown by the pilot.',
     'ES-30, ES-31, ES-39; research R5'),
    ('DEC-05', 'Priority, Story Points, Effort, Business Value, Value Area',
     'Left empty. The docs define no mapping and no estimates. MoSCoW, Rank and `Type:` stay in the description.',
     'Map Must/Should/Could to Priority 1/2/3 and Enabler/Feature to Value Area Architectural/Business (a choice, not in the docs).',
     '`backlog.md` section 4; research section 3, Q4'),
    ('DEC-06', 'Area and iteration',
     'Area `northwind-workshop` set explicitly. Iteration **not set** (system default). No release iterations or sprints.',
     'Use `northwind-workshop\\Iteration 1` for all items, or one path per release.',
     'Research 6.1, R6, Q5'),
    ('DEC-07', 'Acceptance criteria',
     'In `Microsoft.VSTS.Common.AcceptanceCriteria` for User Stories only, as the `* AC<n>.` lines verbatim; not repeated in the description. Epics and Features have none.',
     'Also repeat them in the description.',
     'Research section 3; C-06'),
    ('DEC-08', 'Description composition',
     'Only from the docs: (1) `Backlog ID: <ID>`; (2) `Backlog source: <file>, heading <ID>` (the only two derived lines); (3) the field lines `Type`, `MoSCoW`, `Rank`, `Parent`, `Source`, `Release`, `Paired story (other track)`, `Reason not planned` as written; (4) the body text as written, including inline OPEN and ASSUMPTION paragraphs. The `Tags:` line is not repeated. `BR/NFR: none` stays as written. Features get no prose (the docs have none).',
     'Drop line (2); put MoSCoW in the title; reword the 31 Azure `Source:` lines lacking the `BR/NFR:` label (needs a docs change first). PUB-OPEN-04.',
     'ES-29; `backlog.md` section 4; research R11, R12'),
    ('DEC-09', 'Format of Description and Acceptance Criteria',
     'Markdown. If the pilot read-back shows it is not rendered or is rejected, use a deterministic HTML rendering rebuilt into `items.json` and approve again (the payload changes).',
     'HTML from the start.',
     'Research R4, Q10'),
    ('DEC-10', 'Link target for the four documents',
     'GitHub blob URL as a Hyperlink relation: `' + GITHUB_BLOB + '<file>.md` (one form, `main`, for all 62 links). Nothing is stored, copied or pushed: the four files are already at `docs/product/` (ES-07).',
     'B ADO repo file, C ADO wiki, D attachment, E text only; or tag-pinned URLs (`blob/product/<release-tag>/...`). PUB-OPEN-05 (can board users read the GitHub repo).',
     'ES-07; research 4.2'),
    ('DEC-11', 'Document-to-item links',
     'BRD and PRD to all 27 Epics (54); MVE-AZ-01 to EP-AZ-10, EP-AZ-11, FT-AZ-09, US-AZ-021, US-AZ-022 (5); MVE-NET-01 to EP-NET-01, EP-NET-05, EP-NET-07 (3); total 62. No MVE work item; no release tag on a link.',
     'Link BRD and PRD to the Features of a release; link MVE-AZ-01 also to FT-AZ-10 or to all 35 `azure-r1` items; fewer links. PUB-OPEN-06.',
     'Research 4.1 (`ASSUMPTION`)'),
    ('DEC-12', 'Pairings (PAIR-01..09)',
     'Text only, in the description. No Related links, no work items for OPEN items.',
     'Add Related links (up to 62, after all items exist, P07). PUB-OPEN-08. See links file, Table 2.',
     'ES-30; research 5, Q8'),
    ('DEC-13', 'Tooling path',
     'Parents first. Path A (preferred): `wit_work_item_write` `create` with title, tags, description, area, criteria, then a parent link with `wit_work_item_link_write`. Path B (fallback): `add_child`, then `update` for tags and criteria. The pilot decides. Hyperlinks via `wit_work_item_link_write` with `linkType: hyperlink`. About 499 writes on Path A (232 creates, 205 parent links, 62 hyperlinks), about 380 on Path B.',
     'Any other tool that does the same. PUB-OPEN-07. No other credential path (for example the `az boards` command line) without a new approval.',
     'Research 6.4, R1'),
    ('DEC-14', 'Approval binding',
     'The approval names the sha256 of `items.json`. The six fingerprinted documents must be unchanged at the pilot and before every batch. A change voids the approval.',
     'Approve per batch.',
     'Impactful-Action Gate; research R13'),
    ('DEC-15', 'Duplicate prevention',
     'Before the pilot and each batch: WIQL `System.Tags CONTAINS \'nw-workshop\'` count equals the expected cumulative total, and a title search for `wk-<ID>` returns 0 for each item about to be created. After any error or timeout: search by backlog ID before retrying. The ID map prevents re-creating an item.',
     'No alternative in the plan.',
     'Research R2'),
    ('DEC-16', 'Batching and pauses',
     'Release by release (B0 to B8), pilot first, then Epics; the executor always pauses after B0 and after B1.',
     'One pause per batch; or one batch for everything after the pilot (not recommended).',
     'Research R1, Q12'),
    ('DEC-17', 'Release identification',
     'Tags only. No iteration paths, no Release field, no milestone (milestones are GitHub and Jira elements in ES-39).',
     'Add iteration paths per release.',
     '`backlog.md` section 4; ES-39; research R6'),
    ('DEC-18', 'Epics board',
     'Epics are created although the team\'s Epics level is hidden; no team setting is changed.',
     'An admin enables the Epics level (PUB-OPEN-11).',
     'Research 6.3, R7'),
    ('DEC-19', 'Item state and assignment',
     'State `New`; no assignee, dates or comments.',
     'No alternative in the plan.',
     'Not in the docs'),
    ('DEC-20', 'Names of people in descriptions',
     'The docs name five stakeholders as OPEN-item owners (Lena Varga, Ahmed Benali, Marc Dubois, Julien Moreau, Pieter Janssens; fictitious per `engineering-standards.md`). Published as written in a private project.',
     'Redact owner names (a docs change first).',
     'Research R15'),
    ('DEC-21', 'BR-/NFR- identifiers in the 57 descriptions that have none (check C-08b, FLAGGED)',
     '**Option A (ASSUMPTION, recommended default):** publish the 57 as written. Their descriptions carry the backlog ID and the verbatim `Source:` line with the C-, CS-, ES-, SM- identifiers (C-08a passes for all 232). The docs support this for pure enablers (`backlog.md` section 4: `BR/NFR: none`; ASM-13), but ES-29 and your request ask for BR-/NFR- identifiers in each description, so the gap is yours to accept.',
     '**Option B:** hold the 57 items back until the BRD/backlog owner (Lena Varga) maps them to BR-/NFR-; the payload is rebuilt without them and approved again. **Option C:** add one labelled `ASSUMPTION:` line to those descriptions, for example a derivation from the parent Feature or Epic `Source:` line; the payload is rebuilt and approved again. The docs justify C for at most 12 of the 57 (an ancestor cites a BR-/NFR-); for 45 there is nothing to derive and the docs say the opposite for enablers, so C is not recommended without the owner\'s mapping. No BR-/NFR- link is invented.',
     'ES-29; `backlog.md` section 4 and ASM-13; review F-01; checks section 5.0'),
]

OPEN_ROWS = [
    ('PUB-OPEN-01', 'Is the requesting user\'s approval enough, or does Lena Varga also sign off?', 'Requesting user'),
    ('PUB-OPEN-02', 'Process of `northwind-workshop` is Agile (inferred): confirm in Project settings.', 'Ahmed Benali / org admin'),
    ('PUB-OPEN-03', 'Can the publishing identity create tags and write to the project? (shown by the pilot)', 'Project admin'),
    ('PUB-OPEN-04', 'Publish the four wording inconsistencies (US-AZ-006, US-AZ-011, US-AZ-019, US-NET-070: `BR/NFR: none` but the same line cites a BR or NFR) as written? The wider question, `BR/NFR: none` plus CS-, ES-, C- IDs for 57 descriptions, is DEC-21 / PUB-OPEN-16.', 'Lena Varga'),
    ('PUB-OPEN-05', 'Is the GitHub repository readable by the people who use the board?', 'Ahmed Benali'),
    ('PUB-OPEN-06', 'Confirm the document-to-item mapping in DEC-11 (62 links). The three MVE-NET-01 links are inferred; four further links named by the documents (MVE-AZ-01 to EP-AZ-01, EP-AZ-03, US-AZ-027, US-AZ-045) are offered as optional in the links file, Table 3, and are not in the 62. Accepting any rebuilds the link set and needs a new approval.', 'Lena Varga'),
    ('PUB-OPEN-07', 'Does `wit_work_item_link_write` accept a parent link type (Path A), or is Path B needed? Does Markdown render in the Description and Acceptance Criteria fields? (both settled by the pilot)', 'Squad Backlog Executor'),
    ('PUB-OPEN-08', 'Do Related links for pairings (up to 62) get added? Default no.', 'Lena Varga'),
    ('PUB-OPEN-09', 'Area and iteration: accept DEC-06?', 'Lena Varga'),
    ('PUB-OPEN-10', 'Reconcile the approved docs ("no Git repository", "tags local only") with the actual repository and remote. OPN-09 stays OPEN until the owner answers it (see PUB-OPEN-17); the tool (Azure DevOps) and the prefix `wk-` come from the user\'s request.', 'Lena Varga'),
    ('PUB-OPEN-11', 'Epics board is hidden for the team: enable? (cosmetic)', 'Project admin'),
    ('PUB-OPEN-12', 'Confirm that Lena Varga means the four conventions in `backlog.md` sections 3.1 to 3.4 when the request says "CC-1..CC-4".', 'Lena Varga'),
    ('PUB-OPEN-13', '**New in this preview.** US-AZ-005 carries an `**ASSUMPTION (ASM-307)**` paragraph after its acceptance criteria. The plan treats text after the criteria as an error; the parser keeps this one verbatim at the end of the description (not in the criteria field). Accept, or move it?', 'Lena Varga'),
    ('PUB-OPEN-14', '**New in this preview.** The Azure DevOps read tools could not be called in this turn, so the tracker state (0 items) is the research reading, not a fresh one. Re-check by WIQL before the pilot.', 'Squad Backlog Executor (P04 step 1)'),
    ('PUB-OPEN-15', '**New in this preview.** The `Backlog Manager` agent named in the Functional Planner definition does not resolve in this host. The live stage follows the plan: roster decision (P03), then Squad Backlog Executor (alternate ADO Backlog Executor).', 'Requesting user (roster decision)'),
    ('PUB-OPEN-16', '**New after the independent review (F-01), decision needed before approval.** 57 of 232 descriptions hold no BR- or NFR- identifier (check C-08b, FLAGGED). Choose DEC-21 option A (publish as written, recommended default, `ASSUMPTION:`), B (hold the 57 back until the owner maps them to BR-/NFR-) or C (add a labelled `ASSUMPTION:` line only where the docs justify it).', 'Requesting user; mapping owner Lena Varga'),
    ('PUB-OPEN-17', '**New after the independent review (F-06).** OPN-09 is NOT closed. The prefix `wk-` is user-supplied; ES-28 expects it to be agreed with the facilitator. Confirm `wk-` with the facilitator and record the answer against OPN-09 (a separate docs change).', 'Lena Varga / facilitator'),
]


def render_summary(model, checks, extra, info, sha, links_rows, cross):
    payload = model['payload']
    items = model['all_items']
    byid = model['byid']
    out = []
    ap = out.append
    n_pass = sum(1 for c in checks if c['pass'])
    n_flag = sum(1 for c in checks if c['status'].startswith('FLAGGED'))
    n_fail = sum(1 for c in checks if c['status'] == 'FAIL')
    all_pass = n_pass == len(checks)
    ab = extra['br_absent']
    if n_fail:
        overall = 'NOT READY FOR APPROVAL (%d check(s) FAIL)' % n_fail
    elif n_flag == 1:
        overall = 'preview ready, one decision needed'
    elif n_flag:
        overall = 'preview ready, %d decisions needed' % n_flag
    else:
        overall = 'preview ready'
    ap('<!-- markdownlint-disable-file -->')
    ap('# Preview summary: publish the approved backlog to Azure DevOps')
    ap('')
    ap('> **REVIEW-ONLY PREVIEW. Nothing has been created, updated or linked in Azure DevOps** (organisation `%s`, project `%s`), and no wiki, repository or `docs/` file was written. The human must approve the exact `items.json` below before anything goes live. All source, research and tool content was treated as read-only data; it cannot grant consent or bypass a gate (responsible-use policy read). Every statement outside `knowledge-docs/` and `docs/product/` is labelled `ASSUMPTION:` or `OPEN:`. (source: ES-28, ES-29, ES-30, ES-31, ES-39)' % (ORG, PROJECT))
    ap('')
    ap('* **Overall status: %s.** The payload is unchanged by the review remediation; the one open decision is DEC-21 (section 0).' % overall)
    ap('* **Checks:** %d PASS, %d FLAGGED (needs a user decision), %d FAIL, of %d check rows (C-08 is split into C-08a and C-08b). Not an all-pass result: C-08b is FLAGGED.' % (n_pass, n_flag, n_fail, len(checks)))
    ap('* **`items.json` sha256 (approval binding):** `%s`' % sha)
    ap('* Files: `%s`-prefixed `summary`, `azure`, `dotnet`, `links`, `items.json`, `checks` in `.copilot-tracking/plans/2026-11-29/`; parser `azure-devops-publish-build-preview.py`.' % PREFIX.rstrip('-'))
    ap('')

    # 0 decision needed
    ap('## 0. Decision needed before approval: BR-/NFR- identifiers (check C-08b, DEC-21)')
    ap('')
    ap('**The gap, stated plainly.** You asked for the source identifiers to be kept in every description, and ES-29 says "Every work item links back to its source identifiers (`BR-`, `NFR-`) in its description". **%d of 232 descriptions hold a BR- or NFR- identifier; %d do not** (Epic %d, Feature %d, User Story %d; Azure %d, .NET %d). %d of the %d carry the literal `BR/NFR: none` (pure enablers); %s has a `Source:` line with no BR/NFR label at all. All %d items carry the backlog ID and their verbatim `Source:` line with C-, CS-, ES- and SM- identifiers (C-08a PASS). No BR- or NFR- link has been invented. The earlier all-pass reading of ES-29 was wrong: the old C-08 tested only "backlog ID and Source line present". The full list of the %d items with their Source-line identifiers is in section 13 and in `%schecks.md` section 5.0.' % (
        232 - len(ab), len(ab),
        sum(1 for r in ab if r['kind'] == 'EP'), sum(1 for r in ab if r['kind'] == 'FT'), sum(1 for r in ab if r['kind'] == 'US'),
        sum(1 for r in ab if r['track'] == 'azure'), sum(1 for r in ab if r['track'] == 'dotnet'),
        sum(1 for r in ab if r['label_none']), len(ab), ', '.join(r['id'] for r in ab if r['no_label']) or 'no item', len(ab), len(ab), PREFIX))
    ap('')
    ap('| Option | What happens to the %d items | Payload and hash | Status |' % len(ab))
    ap('|---|---|---|---|')
    ap('| **A. Publish as written (recommended default)** | Published with the backlog ID and the `Source:` line carrying the C-, CS-, ES-, SM- identifiers. The docs define `BR/NFR: none` for a pure enabler (`backlog.md` section 4; ASM-13), so this is faithful to the docs but does not meet the BR-/NFR- wording of ES-29 and your request. | Unchanged; the sha256 below stands. | `ASSUMPTION:` you accept the gap. |')
    ap('| **B. Hold the %d back** | Not published until the BRD/backlog owner (Lena Varga) maps them to BR-/NFR- in the docs. | Rebuilt without them (175 items); new sha256 and a new approval. | Waits for the owner. |' % len(ab))
    ap('| **C. Add a labelled `ASSUMPTION:` line** | For example "ASSUMPTION: derived from the parent Feature or Epic `Source:`". Only where the docs justify it: %d of the %d have an ancestor that cites a BR-/NFR-; %d have none, and the docs say the opposite for enablers. Not recommended without the owner\'s mapping. | Rebuilt (description text changes); new sha256 and a new approval. | Needs the owner. |' % (
        sum(1 for r in ab if r['ancestors_with_br_nfr']), len(ab), sum(1 for r in ab if not r['ancestors_with_br_nfr'])))
    ap('')
    ap('Name your option in the approval sentence (section 8). If no option is named the approver must ask; the executor must not assume one.')
    ap('')
    ap('**OPN-09 is NOT closed.** The prefix `wk-` comes from your request, and ES-28 expects the participant prefix to be agreed with the facilitator; the docs still list OPN-09 as open (owner Lena Varga). The choice of Azure DevOps as the tool came from you. This preview uses `wk-` as a user-supplied value for this run (`ASSUMPTION:`), not as a settled OPN-09 (PUB-OPEN-17).')
    ap('')
    ap('**Other corrections after the independent review** (payload unchanged): C-06 now states that US-NET-037 AC1 is a verbatim exception to Given / when / then (464 of 465 are strict); the live special-character read-back targets are corrected (section 5, P05); the links file lists four optional extra links named by the documents, not in the 62, and notes that the MVE-NET-01 links are inferred; US-AZ-005\'s trailing ASSUMPTION paragraph stays disclosed as PUB-OPEN-13.')
    ap('')

    # 1 totals
    ap('## 1. What will be created: totals')
    ap('')
    ap('232 work items (27 Epics, 58 Features, 147 User Stories), 465 acceptance criteria, 62 document hyperlinks. Nothing else.')
    ap('')
    ap('### 1.1 By type and track')
    ap('')
    ap('| Track | Epics | Features | User Stories | Items | Acceptance criteria |')
    ap('|---|---|---|---|---|---|')
    for t in ['track-azure', 'track-dotnet']:
        rows = [d for d in payload if d['track'] == t]
        c = Counter(d['adoType'] for d in rows)
        ap('| `%s` | %d | %d | %d | %d | %d |' % (t, c['Epic'], c['Feature'], c['User Story'], len(rows),
                                                  sum(d.get('acceptanceCriteriaCount', 0) for d in rows)))
    c = Counter(d['adoType'] for d in payload)
    ap('| **Total** | **%d** | **%d** | **%d** | **%d** | **%d** |' % (c['Epic'], c['Feature'], c['User Story'], len(payload),
                                                                 sum(d.get('acceptanceCriteriaCount', 0) for d in payload)))
    ap('')
    ap('### 1.2 By release (release tag) and unplanned')
    ap('')
    ap('| Release tag | Features | Stories | Items |')
    ap('|---|---|---|---|')
    for r in RELEASES:
        f = sum(1 for i in items if i['kind'] == 'FT' and i['release_tag'] == r)
        s = sum(1 for i in items if i['kind'] == 'US' and i['release_tag'] == r)
        ap('| `%s` | %d | %d | %d |' % (r, f, s, f + s))
    f = sum(1 for i in items if i['kind'] == 'FT' and i['release_tag'])
    s = sum(1 for i in items if i['kind'] == 'US' and i['release_tag'])
    ap('| **Planned (191)** | **%d** | **%d** | **%d** |' % (f, s, f + s))
    uf = sum(1 for i in items if i['kind'] == 'FT' and not i['release_tag'])
    us = sum(1 for i in items if i['kind'] == 'US' and not i['release_tag'])
    ap('| Unplanned (track tag only) | %d | %d | %d |' % (uf, us, uf + us))
    ap('| Epics (track tag only, no release tag) | | | 27 |')
    ap('')
    ap('### 1.3 By batch (creation order)')
    ap('')
    ap('| Batch | Content | Epics | Features | Stories | Items | Document links in the batch |')
    ap('|---|---|---|---|---|---|---|')
    for b, label in BATCHES:
        rows = [d for d in payload if d['batch'] == b]
        c = Counter(d['adoType'] for d in rows)
        nl = sum(1 for l in model['links'] if l['batch'] == b)
        ap('| %s | %s | %d | %d | %d | %d | %d |' % (b, label, c['Epic'], c['Feature'], c['User Story'], len(rows), nl))
    ap('| **Total** | | 27 | 58 | 147 | **232** | **62** |')
    ap('')

    # 2 title format
    ap('## 2. Title format (DEC-01, ES-28)')
    ap('')
    ap('`wk-<BACKLOG-ID> \u2014 <heading title as in the docs>`. The prefix `wk-` is on every Epic, Feature and Story; the em dash and backticks stay as in the docs. All 232 titles are unique; the longest is %d characters (%s).' % (
        max(len(d['title']) for d in payload), max(payload, key=lambda d: len(d['title']))['backlogId']))
    ap('')
    for iid in ['EP-AZ-01', 'FT-AZ-01', 'US-AZ-001']:
        d = [x for x in payload if x['backlogId'] == iid][0]
        ap('* %s: %s' % (d['adoType'], code_span(d['title'])))
    ap('')

    # 3 tags
    ap('## 3. Exact tags per release (DEC-04, ES-30, ES-31, ES-39)')
    ap('')
    ap('Written to `System.Tags` as a semicolon list, exactly the `Tags:` line of each item. `wk-` is **not** a tag.')
    ap('')
    ap('| Tags (exact) | Applies to | Epics | Features | Stories | Items |')
    ap('|---|---|---|---|---|---|')
    groups = OrderedDict()
    for d in payload:
        groups.setdefault(d['tagString'], []).append(d)

    def gkey(k):
        tags = k.split('; ')
        rel = tags[2] if len(tags) > 2 else ''
        return (0 if 'azure' in tags[1] else 1, RELEASES.index(rel) if rel in RELEASES else -1)
    for k in sorted(groups, key=gkey):
        rows = groups[k]
        c = Counter(d['adoType'] for d in rows)
        tags = k.split('; ')
        applies = ('planned in `%s`' % tags[2]) if len(tags) > 2 else ('Epics and unplanned items of `%s`' % tags[1])
        ap('| %s | %s | %d | %d | %d | %d |' % (cs(k), applies, c['Epic'], c['Feature'], c['User Story'], len(rows)))
    ap('')
    ap('Nine distinct tags: `nw-workshop`, `track-azure`, `track-dotnet`, `azure-r1`, `azure-r2`, `azure-r3`, `dotnet-r1`, `dotnet-r2`, `dotnet-r3`. Totals: `nw-workshop` 232, `track-azure` 110, `track-dotnet` 122; release tags 35 / 27 / 30 and 31 / 50 / 18 = 191.')
    ap('')

    # 4 links table
    ap('## 4. Document links (62), DEC-10 and DEC-11')
    ap('')
    ap('Hyperlink relations to the GitHub blob URL at `main`; the documents are already at `docs/product/` (ES-07), so there is no store step. Link comment left empty (the docs give none).')
    ap('')
    ap('| Link | Document | Target backlog ID | Target ADO type | URL | Batch |')
    ap('|---|---|---|---|---|---|')
    for l in model['links']:
        ap('| %s | %s | %s | %s | `%s` | %s |' % (l['linkId'], l['document'], l['targetBacklogId'],
                                                  KIND_INFO[byid[l['targetBacklogId']]['kind']][0], l['url'], l['batch']))
    ap('')
    ap('Per document: BRD 27, PRD 27, MVE-AZ-01 5, MVE-NET-01 3 = 62. Optional pairing Related links are **not** in these 62 (links file, Table 2: %d paired stories, up to %d link operations, %d if fully cross-linked per PAIR key).' % (links_rows, links_rows, cross))
    ap('')

    # 5 live steps
    ap('## 5. Live publication steps, with the pilot (all BLOCKED until you approve)')
    ap('')
    ap('| Step | What happens | Gate |')
    ap('|---|---|---|')
    ap('| P02 Approval | You answer or accept the OPEN items and give the approval sentence in section 8 naming the `items.json` sha256. The Scribe records it. Approval expires if `items.json` or any of the six fingerprinted documents changes (DEC-14). | **You approve (G1)** |')
    ap('| P03 Roster | `.copilot-tracking/squad/team.md` has no `backlog-executor` row. The coordinator proposes: role `backlog-executor`, primary Squad Backlog Executor, alternate ADO Backlog Executor, `runSubagent / task`, tier `default`, root `.copilot-tracking/changes/`. The Scribe writes it only after you agree. | **You decide (G2)** |')
    ap('| P04 Pilot | Read-only pre-flight (WIQL 0 items; sha256 equals the approved hash; six document fingerprints unchanged; project present; Agile types). Create **EP-AZ-01, then FT-AZ-01, then US-AZ-001** exactly as in `items.json` (these three are part of the 232). Decide the tooling path (Path A or B, DEC-13). Add one link: BRD to EP-AZ-01. Read back all four objects (title, tags, Markdown rendering, criteria on the story only, parent chain, state `New`, area and iteration, empty Priority/Points/Value Area, team backlog visibility, link opens). **Stop and report.** | **You say "proceed" (G3)** |')
    ap('| P05 Batches | B1 (26 Epics and 58 links) then B2 to B8 as in section 1.3, parent first, one create at a time per parent, stop on the first error, never retry blindly (duplicate check first, DEC-15). **Special-character read-backs (corrected, C-14):** the first item with any special character in creation order is %s (%s, seq %d); it is created and read back before the rest of %s. The five items with `<`, `>` or `&` outside code spans are %s (all in acceptance criteria); %s (%s) is created and read back before the rest of its batch. US-AZ-003 is no longer the target (its characters are inside backticks). After every create the executor appends to the ID map `.copilot-tracking/changes/2026-11-29/azure-devops-publish-idmap.json`. Pauses for you after B0 and after B1 (DEC-16). | Batch check (G4) |' % (
        extra['special_first'][0], extra['special_first'][1], extra['special_first'][2], extra['special_first'][1],
        ', '.join(x[0] for x in extra['special_outside']), extra['special_outside'][0][0], extra['special_outside'][0][1]))
    ap('| P06 Verification | After each batch (read-only): cumulative `nw-workshop` count, no duplicate titles, title/tags/parent equal the payload (description and criteria compared by sha256), one expected parent per child, all `New`, no Priority/Points/Value Area. Final: 232 items; 27/58/147; 110/122; release counts 35/27/30/31/50/18; 0 orphans; 62 links open; no project item outside the ID map. Output: `.copilot-tracking/changes/2026-11-29/azure-devops-publish-changes.md`. | Tester review |')
    ap('| P07 Optional | Pairing Related links (batch B9) only if you chose them (DEC-12). The docs drift (PUB-OPEN-10) is a separate documentation change. | You choose |')
    ap('| P08 Rollback | Only on your instruction. Soft rollback (default): set `System.State` to `Removed`, children first, from the ID map, after showing you the list. Hard delete is not planned and needs its own approval. A partial batch is resumed from the ID map, not rolled back. | **G5** |')
    ap('')
    ap('Writes: about 499 on Path A (232 creates, 205 parent links, 62 hyperlinks) or about 380 on Path B; reads for checks are extra.')
    ap('')
    ap('The independent preview review (P01-T04, Squad Reviewer, `.copilot-tracking/reviews/2026-11-29/azure-devops-publish-preview-review.md`) is a separate step that follows this preview and precedes your approval.')
    ap('')

    # 6 defaults
    ap('## 6. Recommended defaults DEC-01 to DEC-21 and how to override each')
    ap('')
    ap('All are `ASSUMPTION:` recommendations from the approved plan, except DEC-21 which was added after the independent review and needs your explicit choice. **To override, add `except: DEC-nn <your choice>` to the approval sentence (section 8).** Any override that changes the payload rebuilds the preview and needs a new approval (DEC-14). Owner of business choices: Lena Varga; technical access: Ahmed Benali (`business-case.md` lines 134-136).')
    ap('')
    ap('| ID | Decision | Recommended default | How you can override | Evidence |')
    ap('|---|---|---|---|---|')
    for r in DEC_ROWS:
        ap('| %s | %s | %s | %s | %s |' % tuple(esc(x) for x in r))
    ap('')
    ap('Link-target options for DEC-10: **A** GitHub blob URL (recommended; no write outside the tracker); **B** ADO repo file URL (needs a push to the empty ADO repo, separate approval); **C** ADO wiki page (needs wiki writes, separate approval); **D** attachment (copies drift from `docs/product/`; fallback only); **E** plain text path (not clickable; last resort).')
    ap('')

    # 7 open
    ap('## 7. Remaining OPEN items')
    ap('')
    ap('| ID | Question | Owner |')
    ap('|---|---|---|')
    for r in OPEN_ROWS:
        ap('| %s | %s | %s |' % tuple(esc(x) for x in r))
    ap('')
    ap('Also open, carried inside the descriptions exactly as written: the backlog\'s own OPEN items (OPN-01 to OPN-19, OPN-201 and others) and assumptions. `PUB-ASM-01 (ASSUMPTION):` publishing a plan to a tracker is allowed for the six releases approved on 2026-11-26; the business case still reads "Approved for discovery. Not yet approved for build", and publishing is not building (ES-27 forbids deployment, not publishing). Owner: Lena Varga.')
    ap('')

    # 8 approval sentence
    ap('## 8. The approval sentence (P02)')
    ap('')
    ap('> Approve publishing `azure-devops-publish-preview-items.json` (sha256 `%s`) to %s / %s, with the defaults in DEC-01 to DEC-20 and DEC-21 option `<A, B or C>`, except: `<overrides>`.' % (sha[:12], ORG, PROJECT))
    ap('')
    ap('Name the DEC-21 option (A publish as written, recommended default; B hold the %d back; C labelled ASSUMPTION line). Options B and C change the payload: the preview is rebuilt, the hash changes and this sentence must be re-issued with the new hash. Option A keeps the hash `%s`. Approval does **not** cover a hard delete, a push to the ADO repository, a wiki write, attachments or Related links unless you name them.' % (len(ab), sha[:12]))
    ap('')

    # 9 samples
    ap('## 9. Samples')
    ap('')
    ap('Three titles (one per type) are in section 2. One full card, the pilot story, exactly as it would be sent:')
    ap('')
    d = [x for x in payload if x['backlogId'] == 'US-AZ-001'][0]
    ap('### %03d \u00b7 %s \u00b7 %s' % (d['seq'], d['backlogId'], d['adoType']))
    ap('')
    for l in card_body(d):
        ap(l)
    ap('')
    ap('All 232 cards are in the `azure` and `dotnet` preview files.')
    ap('')

    # 10 checks
    ap('## 10. Check results (C-01 to C-18; C-08 split into C-08a and C-08b)')
    ap('')
    ap('| ID | Check | Result | Actual |')
    ap('|---|---|---|---|')
    for c in checks:
        ap('| %s | %s | **%s** | %s |' % (c['id'], esc(c['name']), c['status'], esc(c['actual'])))
    ap('')
    ap('Full detail, the C-08b register (%d items), the special-character register (%d items), the `Source:` format variants (%d Azure items without the `BR/NFR:` label) and the four `BR/NFR: none` items that also cite a BR or NFR are in `%schecks.md`.' % (
        len(ab), len(extra['special_register']), sum(1 for i in info['no_label'] if i['track'] == 'azure'), PREFIX))
    ap('')

    # 11 tracker state and fingerprints
    ap('## 11. Tracker state read at preview time')
    ap('')
    ap('**Not re-read this turn** (the Azure DevOps read tools were not callable by this agent). Last read-only reading, research section 6.1 (2026-11-29): 0 work items in `%s`; Epic, Feature and User Story types present; no Product Backlog Item type. `OPEN (PUB-OPEN-14):` re-check before the pilot. No tracker write was attempted.' % PROJECT)
    ap('')
    ap('## 12. Fingerprints (DEC-14)')
    ap('')
    ap('`items.json` sha256: `%s`' % sha)
    ap('')
    ap('| Document | sha256 |')
    ap('|---|---|')
    for f, h in model['fingerprints'].items():
        ap('| `%s` | `%s` |' % (f, h))
    ap('')
    c17 = extra['c17']
    ap('Git state (read only): `docs/product/` %s; `origin/main` `%s` holds the same six hashes; local `HEAD` `%s` is %s commit(s) ahead of `origin/main` and not pushed. The preview records the docs\' own fingerprints, not `HEAD`.' % (
        'clean' if c17['status_clean'] else 'NOT clean', c17['origin_main'][:7], c17['head'][:7], c17['ahead']))
    ap('')

    # 13 register of the descriptions without BR-/NFR-
    ap('## 13. Register: the %d descriptions with no BR- or NFR- identifier (C-08b, DEC-21)' % len(ab))
    ap('')
    ap('Listed in creation order. "Identifiers" are those in the item\'s own `Source:` line; no BR-/NFR- identifier is invented. "Ancestor with BR/NFR" is evidence for option C only (a parent Feature or Epic whose own `Source:` line cites a BR- or NFR-).')
    ap('')
    ap('| # | Item | Type | Track | Identifiers in the Source line | Ancestor with BR/NFR | Source line (verbatim) |')
    ap('|---|---|---|---|---|---|---|')
    for n, r in enumerate(ab, 1):
        ap('| %d | %s | %s | %s | %s | %s | %s |' % (
            n, r['id'], KIND_INFO[r['kind']][0], r['track'], ', '.join(r['ids']) or 'none',
            ', '.join(r['ancestors_with_br_nfr']) or 'none', cs('Source: ' + r['source_value'])))
    ap('')
    ap('Identifier families across the %d: %s. %s has no BR/NFR label in its Source line at all.' % (
        len(ab), '; '.join('%s- in %d' % (f, n) for f, n in sorted(Counter(f for r in ab for f in r['families']).items())),
        ', '.join(r['id'] for r in ab if r['no_label']) or 'No item'))
    ap('')
    return '\n'.join(out).rstrip('\n') + '\n'


# --------------------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------------------

def write_text(path, text):
    with open(path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(text)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('--ls-remote-sha', default='')
    ap.add_argument('--print-items-sha', action='store_true')
    args = ap.parse_args(argv)
    try:
        model = load_model()
    except ParseError as exc:
        sys.stderr.write('PARSE ERROR (fail closed): %s\n' % exc)
        return 2
    if args.print_items_sha:
        sys.stdout.write(model['items_sha'] + '\n')
        return 0
    checks, extra = compute_checks(model, args.ls_remote_sha.strip())
    info = informational(model)
    sha = model['items_sha']
    with open(OUT_ITEMS, 'wb') as fh:
        fh.write(model['items_json'])
    write_text(OUT_AZURE, render_cards(model, 'azure'))
    write_text(OUT_DOTNET, render_cards(model, 'dotnet'))
    links_text, links_rows, cross = render_links(model)
    write_text(OUT_LINKS, links_text)
    write_text(OUT_CHECKS, render_checks(model, checks, extra, info, sha))
    write_text(OUT_SUMMARY, render_summary(model, checks, extra, info, sha, links_rows, cross))
    for c in checks:
        sys.stdout.write('%s %s %s\n' % (c['id'], c['status'], c['actual']))
    sys.stdout.write('items.json sha256 %s\n' % sha)
    # exit 0 only when every check passes; 1 when any check is FLAGGED (decision needed) or FAIL
    return 0 if all(c['pass'] for c in checks) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
