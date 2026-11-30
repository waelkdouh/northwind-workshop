#!/usr/bin/env python3
"""Independent recount for the azure-devops-publish preview (review probe).

Does NOT import or read the planner's parser. Reads only:
  - docs/product/backlog-azure.md, docs/product/backlog-dotnet.md (sources)
  - docs/product/traceability.md, docs/product/releases/*.md (cross-checks)
  - .copilot-tracking/plans/2026-11-29/azure-devops-publish-preview-items.json (payload under review)
Writes nothing outside this scratch directory (stdout only).
"""
import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = "/Users/waelkdouh/Demos/northwind-workshop"
DOCS = os.path.join(ROOT, "docs", "product")
PAYLOAD = os.path.join(ROOT, ".copilot-tracking", "plans", "2026-11-29",
                       "azure-devops-publish-preview-items.json")
SRC = {
    "track-azure": os.path.join(DOCS, "backlog-azure.md"),
    "track-dotnet": os.path.join(DOCS, "backlog-dotnet.md"),
}
PREFIX_TYPE = {"EP": ("Epic", 3), "FT": ("Feature", 4), "US": ("User Story", 5)}
HEAD_RE = re.compile(r"^(#{1,6}) (.*)$")
ITEM_RE = re.compile(r"^((EP|FT|US)-(AZ|NET)-\d+) — (.+?)\s*$")
FIELD_RE = re.compile(
    r"^(Tags|Type|MoSCoW|Rank|Parent|Source|Release|Paired story \(other track\)|Reason not planned):\s?(.*)$")
AC_RE = re.compile(r"^\* AC\d+\. (.+)$")

problems = []
notes = []


def problem(msg):
    problems.append(msg)


def sha256_text(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha256_file(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def parse_source(track, path):
    lines = open(path, encoding="utf-8").read().split("\n")
    start = next(i for i, l in enumerate(lines) if l.startswith("## 4. "))
    end = next(i for i, l in enumerate(lines) if i > start and l.startswith("## 5. "))
    items = []
    other_headings = []
    cur = None
    for i in range(start + 1, end):
        raw = lines[i]
        hm = HEAD_RE.match(raw)
        if hm:
            hashes, text = hm.group(1), hm.group(2)
            if text[:3] in ("EP-", "FT-", "US-") or re.match(r"^(EP|FT|US)-", text):
                im = ITEM_RE.match(text)
                if not im:
                    problem(f"{track}: line {i+1} item-like heading not matching grammar: {raw!r}")
                    cur = None
                    continue
                bid, pfx, _, title = im.group(1), im.group(2), im.group(3), im.group(4)
                typ, lvl = PREFIX_TYPE[pfx]
                if len(hashes) != lvl:
                    problem(f"{track}: {bid} heading level {len(hashes)} != expected {lvl}")
                cur = {"track": track, "backlogId": bid, "adoType": typ, "title": title,
                       "line": i + 1, "body": [], "heading_level": len(hashes)}
                items.append(cur)
            else:
                other_headings.append((i + 1, raw))
                cur = None
            continue
        if cur is not None:
            cur["body"].append((i + 1, raw))
    return items, other_headings, lines


def split_item(it):
    fields = {}
    field_order = []
    pre_ac, ac_lines, post_ac = [], [], []
    seen_ac_marker = False
    for ln, raw in it["body"]:
        line = raw.rstrip()
        if not seen_ac_marker and line == "Acceptance criteria:":
            seen_ac_marker = True
            continue
        if seen_ac_marker:
            if line == "":
                continue
            m = AC_RE.match(line)
            if m:
                ac_lines.append(line)
            else:
                post_ac.append((ln, line))
            continue
        fm = FIELD_RE.match(line)
        if fm and fm.group(1) not in fields:
            fields[fm.group(1)] = fm.group(2)
            field_order.append(fm.group(1))
        pre_ac.append((ln, line))
    return fields, pre_ac, ac_lines, post_ac


def main():
    src = {}
    for track, path in SRC.items():
        items, other, lines = parse_source(track, path)
        src[track] = (items, other, lines)
        print(f"[source] {track}: {len(items)} item headings; other headings in section 4: {len(other)}")
        for ln, h in other:
            print(f"    other heading line {ln}: {h[:90]}")

    # --- Build reference records from source ---
    ref = {}
    for track, (items, _, _) in src.items():
        for it in items:
            if it["backlogId"] in ref:
                problem(f"duplicate source id {it['backlogId']}")
            fields, pre_ac, ac_lines, post_ac = split_item(it)
            it["fields"], it["pre_ac"], it["ac"], it["post_ac"] = fields, pre_ac, ac_lines, post_ac
            ref[it["backlogId"]] = it
            req = ["Tags", "Type", "MoSCoW", "Rank", "Parent", "Source", "Release"]
            for r in req:
                if r not in fields:
                    problem(f"{it['backlogId']} missing field {r}")
            if post_ac:
                problem(f"{it['backlogId']} text after acceptance criteria: {post_ac[:1]}")
            if it["adoType"] != "User Story" and (ac_lines or "Acceptance criteria:" in [l.rstrip() for _, l in it["body"]]):
                problem(f"{it['backlogId']} non-story carries acceptance criteria")

    # --- Source counts ---
    src_counts = {t: Counter(i["adoType"] for i in v[0]) for t, v in src.items()}
    for t, c in src_counts.items():
        print(f"[source counts] {t}: Epic {c['Epic']} Feature {c['Feature']} User Story {c['User Story']} total {sum(c.values())}")
    all_src = [i for v in src.values() for i in v[0]]
    tot = Counter(i["adoType"] for i in all_src)
    print(f"[source total] Epic {tot['Epic']} Feature {tot['Feature']} User Story {tot['User Story']} total {len(all_src)}")
    ac_total = {t: sum(len(i["ac"]) for i in v[0]) for t, v in src.items()}
    print(f"[source AC] {ac_total} total {sum(ac_total.values())}; stories with AC "
          f"{sum(1 for i in all_src if i['adoType']=='User Story' and i['ac'])} of {tot['User Story']}")
    ac_on_non_story = sum(len(i["ac"]) for i in all_src if i["adoType"] != "User Story")
    print(f"[source AC on non-stories] {ac_on_non_story}")

    # --- Source tag / release / parent recount ---
    release_counts = Counter()
    unplanned = []
    tag_problems = []
    parent_problems = []
    for i in all_src:
        tags = [t.strip() for t in i["fields"].get("Tags", "").split(",")]
        if "nw-workshop" not in tags:
            tag_problems.append(f"{i['backlogId']} no nw-workshop")
        tracks = [t for t in tags if t.startswith("track-")]
        rels = [t for t in tags if re.match(r"^(azure|dotnet)-r\d+$", t)]
        if len(tracks) != 1:
            tag_problems.append(f"{i['backlogId']} track tags {tracks}")
        if tracks and tracks[0] != i["track"]:
            tag_problems.append(f"{i['backlogId']} track tag {tracks[0]} != file track {i['track']}")
        if len(rels) > 1:
            tag_problems.append(f"{i['backlogId']} multiple release tags {rels}")
        if i["adoType"] == "Epic" and rels:
            tag_problems.append(f"{i['backlogId']} epic has release tag")
        rel_field = i["fields"].get("Release", "")
        if rels:
            release_counts[rels[0]] += 1
            if rels[0] not in rel_field:
                tag_problems.append(f"{i['backlogId']} release tag {rels[0]} not in Release field '{rel_field}'")
        elif i["adoType"] != "Epic":
            unplanned.append(i["backlogId"])
        if i["adoType"] in ("Feature", "User Story") and not rels and "Reason not planned" not in i["fields"] and i["adoType"]=="Feature":
            pass
        par = i["fields"].get("Parent", "")
        pm = re.search(r"((EP|FT)-(AZ|NET)-\d+)", par)
        if i["adoType"] == "Epic":
            if par.strip() != "none":
                parent_problems.append(f"{i['backlogId']} epic parent '{par}'")
        else:
            if not pm:
                parent_problems.append(f"{i['backlogId']} no parent id in '{par}'")
            else:
                pid = pm.group(1)
                if i["adoType"] == "Feature" and not pid.startswith("EP-"):
                    parent_problems.append(f"{i['backlogId']} feature parent {pid} not an epic")
                if i["adoType"] == "User Story" and not pid.startswith("FT-"):
                    parent_problems.append(f"{i['backlogId']} story parent {pid} not a feature")
                if pid not in ref:
                    parent_problems.append(f"{i['backlogId']} parent {pid} not in source")
                elif pid[:2] in ("EP", "FT") and ref[pid]["track" if False else "adoType"] == i["adoType"]:
                    parent_problems.append(f"{i['backlogId']} parent same type")
                # heading under which the item sits
                # (checked below through the parent-line-equals-heading rule)
        if i["adoType"] == "User Story":
            # story release must equal its feature's release
            pass
    # story release equals feature release
    for i in all_src:
        if i["adoType"] == "User Story":
            pid = re.search(r"(FT-(AZ|NET)-\d+)", i["fields"].get("Parent", ""))
            if pid and pid.group(1) in ref:
                fr = ref[pid.group(1)]["fields"].get("Release", "")
                if fr.strip() != i["fields"].get("Release", "").strip():
                    parent_problems.append(f"{i['backlogId']} release '{i['fields'].get('Release')}' != feature {pid.group(1)} release '{fr}'")
    print(f"[source releases] {dict(sorted(release_counts.items()))} planned total {sum(release_counts.values())}")
    print(f"[source unplanned] {len(unplanned)}: {unplanned}")
    print(f"[source tag problems] {len(tag_problems)} {tag_problems[:10]}")
    print(f"[source parent/release problems] {len(parent_problems)} {parent_problems[:10]}")
    problems.extend(tag_problems + parent_problems)

    # per-track release counts
    per_track = defaultdict(Counter)
    for i in all_src:
        rels = [t for t in i["fields"].get("Tags", "").replace(",", " ").split() if re.match(r"^(azure|dotnet)-r\d+$", t)]
        if rels:
            per_track[i["track"]][rels[0]] += 1
    print(f"[source per-track release tags] { {k: dict(v) for k, v in per_track.items()} }")

    # planned features/stories by type
    pl = Counter((i["adoType"]) for i in all_src if i["fields"].get("Tags") and re.search(r"azure-r|dotnet-r", i["fields"]["Tags"]))
    print(f"[source planned by type] {dict(pl)}")

    # --- Payload ---
    payload_raw = open(PAYLOAD, "rb").read()
    print(f"[payload] sha256 {hashlib.sha256(payload_raw).hexdigest()}")
    P = json.loads(payload_raw.decode("utf-8"))
    items = P["items"]
    links = P["documentLinks"]
    print(f"[payload] items {len(items)} links {len(links)} meta counts {P['meta']['counts']}")
    pc = Counter(i["adoType"] for i in items)
    print(f"[payload types] {dict(pc)}")
    tc = Counter(i["track"] for i in items)
    print(f"[payload tracks] {dict(tc)}")
    ac_payload = sum(len(i.get("acceptanceCriteriaMarkdown", "").split("\n")) if i.get("acceptanceCriteriaMarkdown") else 0 for i in items)
    print(f"[payload AC lines total] {ac_payload}")
    stories_with_ac = sum(1 for i in items if i["adoType"] == "User Story" and i.get("acceptanceCriteriaMarkdown"))
    print(f"[payload stories with AC] {stories_with_ac}; items with AC key by type "
          f"{dict(Counter(i['adoType'] for i in items if 'acceptanceCriteriaMarkdown' in i))}")
    if pc != Counter({"Epic": 27, "Feature": 58, "User Story": 147}):
        problem(f"payload type counts {dict(pc)}")

    # ID mapping
    pids = [i["backlogId"] for i in items]
    if len(set(pids)) != len(pids):
        problem("payload duplicate backlogIds")
    sids = set(ref)
    if set(pids) != sids:
        problem(f"ID set mismatch: payload-only {set(pids)-sids}, source-only {sids-set(pids)}")
    else:
        print(f"[ids] payload IDs equal source IDs ({len(sids)})")

    # titles
    bad_title = [i["backlogId"] for i in items if not i["title"].startswith("wk-")]
    tts = [i["title"] for i in items]
    print(f"[titles] not starting wk-: {bad_title}; unique {len(set(tts))}; max len {max(len(t) for t in tts)} "
          f"({[i['backlogId'] for i in items if len(i['title'])==max(len(t) for t in tts)]})")
    if bad_title:
        problem(f"titles without wk-: {bad_title}")
    if len(set(tts)) != len(tts):
        problem("duplicate titles")

    # per-item comparison
    seq_index = {}
    for k, i in enumerate(items):
        seq_index[i["backlogId"]] = k
        bid = i["backlogId"]
        s = ref.get(bid)
        if s is None:
            continue
        exp_title = f"wk-{bid} — {s['title']}"
        if i["title"] != exp_title:
            problem(f"{bid} title mismatch: payload '{i['title']}' source '{exp_title}'")
        if i["adoType"] != s["adoType"]:
            problem(f"{bid} type mismatch {i['adoType']} vs {s['adoType']}")
        if i["track"] != s["track"]:
            problem(f"{bid} track mismatch")
        stags = [t.strip() for t in s["fields"]["Tags"].split(",")]
        if i["tags"] != stags:
            problem(f"{bid} tags payload {i['tags']} source {stags}")
        if i["tagString"] != "; ".join(stags):
            problem(f"{bid} tagString '{i['tagString']}'")
        sp = re.search(r"((EP|FT)-(AZ|NET)-\d+)", s["fields"].get("Parent", ""))
        exp_parent = sp.group(1) if sp else None
        if i["parentBacklogId"] != exp_parent:
            problem(f"{bid} parent payload {i['parentBacklogId']} vs source {exp_parent}")
        # description: source lines verbatim
        desc = i["descriptionMarkdown"]
        dlines = [l.rstrip() for l in desc.split("\n") if l.strip()]
        slines = [l.rstrip() for _, l in s["pre_ac"] if l.strip()]
        derived_ok = dlines[0] == f"Backlog ID: {bid}  " or dlines[0] == f"Backlog ID: {bid}"
        if not derived_ok:
            problem(f"{bid} description first line not Backlog ID: {dlines[0]!r}")
        missing = [l for l in slines if l not in dlines and not l.startswith("Tags:")]
        extra = [l for l in dlines if l not in slines and not l.startswith("Backlog ID:") and not l.startswith("Backlog source:")]
        if missing:
            problem(f"{bid} source lines missing from description: {missing[:3]}")
        if extra:
            problem(f"{bid} description lines not in source: {extra[:3]}")
        if any(l.startswith("Tags:") for l in dlines):
            problem(f"{bid} Tags line repeated in description")
        src_line = s["fields"].get("Source", "")
        if f"Source: {src_line}".rstrip() not in [l.rstrip() for l in dlines]:
            problem(f"{bid} Source line not verbatim")
        if f"Backlog ID: {bid}" not in desc:
            problem(f"{bid} backlog id not in description")
        # sha checks
        if sha256_text(desc) != i["descriptionSha256"]:
            problem(f"{bid} descriptionSha256 mismatch")
        if i["adoType"] == "User Story":
            ac_payload_lines = [l for l in i["acceptanceCriteriaMarkdown"].split("\n") if l.strip()]
            if ac_payload_lines != s["ac"]:
                problem(f"{bid} AC payload differs from source ({len(ac_payload_lines)} vs {len(s['ac'])})")
            if sha256_text(i["acceptanceCriteriaMarkdown"]) != i.get("acceptanceCriteriaSha256"):
                problem(f"{bid} acceptanceCriteriaSha256 mismatch")
            if i.get("acceptanceCriteriaCount") != len(s["ac"]):
                problem(f"{bid} acceptanceCriteriaCount mismatch")
        else:
            if "acceptanceCriteriaMarkdown" in i:
                problem(f"{bid} non-story has AC field")
        # source body lines all present
        for ln, l in s["pre_ac"]:
            l2 = l.rstrip()
            if l2 and not l2.startswith("Tags:") and l2 not in [x.rstrip() for x in dlines]:
                problem(f"{bid} source line {ln} lost: {l2[:60]}")
        # No forbidden fields
        for forb in ("priority", "storyPoints", "effort", "businessValue", "valueArea", "Priority", "StoryPoints"):
            if forb in i:
                problem(f"{bid} forbidden key {forb}")
        if i.get("iterationPath") is not None:
            notes.append(f"{bid} iterationPath set")
        if i.get("areaPath") != "northwind-workshop":
            problem(f"{bid} area path {i.get('areaPath')}")

    # parent before child in seq, and parent heading equals Parent line
    for i in items:
        if i["parentBacklogId"]:
            if seq_index.get(i["parentBacklogId"], 10**9) > seq_index[i["backlogId"]]:
                problem(f"{i['backlogId']} precedes its parent in create order")

    # batch consistency
    bc = Counter(i["batch"] for i in items)
    print(f"[batches] {dict(sorted(bc.items()))}")

    # tags totals from payload
    tt = Counter(t for i in items for t in i["tags"])
    print(f"[payload tag totals] {dict(sorted(tt.items()))}")
    # exactly one track tag per item, release tag only planned & matching
    for i in items:
        trk = [t for t in i["tags"] if t.startswith("track-")]
        rel = [t for t in i["tags"] if re.match(r"^(azure|dotnet)-r\d+$", t)]
        if len(trk) != 1 or trk[0] != i["track"]:
            problem(f"{i['backlogId']} payload track tags {trk} vs {i['track']}")
        if "nw-workshop" not in i["tags"]:
            problem(f"{i['backlogId']} no nw-workshop")
        if len(rel) > 1:
            problem(f"{i['backlogId']} multiple releases")
        if rel and not rel[0].startswith(i["track"].replace("track-", "")):
            problem(f"{i['backlogId']} release {rel[0]} does not match track {i['track']}")
        if i["adoType"] == "Epic" and rel:
            problem(f"{i['backlogId']} epic release tag")
        if len(i["tags"]) != len(set(i["tags"])):
            problem(f"{i['backlogId']} duplicate tag")
    # distinct tags
    print(f"[distinct tags] {sorted(tt)}")

    # special chars outside backticks
    special = []
    hashnum = []
    for i in items:
        for fld in ("title", "descriptionMarkdown", "acceptanceCriteriaMarkdown"):
            v = i.get(fld, "")
            if not v:
                continue
            outside = re.sub(r"`[^`]*`", "", v)
            if re.search(r"[<>&]", outside):
                special.append((i["backlogId"], fld))
            if re.search(r"#\d", v):
                hashnum.append((i["backlogId"], fld))
    print(f"[special chars outside backticks] {len(set(b for b,_ in special))} items; sample {sorted(set(b for b,_ in special))[:12]}")
    print(f"[#digits] {hashnum[:5]} count {len(hashnum)}")
    for bid in ("US-AZ-003", "US-NET-008", "US-AZ-005", "US-NET-013"):
        if bid in [b for b, _ in special]:
            print(f"  special: {bid} yes")

    # Document links
    print(f"[links] {len(links)}; by doc {dict(Counter(l['document'] for l in links))}")
    doc_files = {"BRD": "business-requirements.md", "PRD": "product-requirements.md",
                 "MVE-AZ-01": "mve-azure.md", "MVE-NET-01": "mve-dotnet.md"}
    tgt_types = Counter()
    for l in links:
        if l["document"] not in doc_files:
            problem(f"{l['linkId']} unknown doc {l['document']}")
        if not l["url"].endswith("/docs/product/" + doc_files.get(l["document"], "?")):
            problem(f"{l['linkId']} url does not match document: {l['url']}")
        if not l["url"].startswith("https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/"):
            problem(f"{l['linkId']} url base")
        if l["targetBacklogId"] not in ref:
            problem(f"{l['linkId']} target {l['targetBacklogId']} not in source")
        else:
            tgt_types[ref[l["targetBacklogId"]]["adoType"]] += 1
        if not os.path.exists(os.path.join(ROOT, l["docFile"])):
            problem(f"{l['linkId']} doc file missing {l['docFile']}")
    lt = sorted(set((l["document"], l["targetBacklogId"]) for l in links))
    if len(lt) != len(links):
        problem("duplicate doc/target pair in links")
    print(f"[links target types] {dict(tgt_types)}")
    for l in links:
        if l["document"] in ("MVE-AZ-01", "MVE-NET-01"):
            print(f"  {l['linkId']} {l['document']} -> {l['targetBacklogId']} ({l['batch']})")
    brd_prd = Counter((l["document"], ref.get(l["targetBacklogId"], {}).get("adoType")) for l in links)
    print(f"[links doc x target type] {dict(brd_prd)}")
    # all 27 epics have BRD and PRD links
    epics = {i["backlogId"] for i in items if i["adoType"] == "Epic"}
    for d in ("BRD", "PRD"):
        have = {l["targetBacklogId"] for l in links if l["document"] == d}
        if have != epics:
            problem(f"{d} links do not cover exactly the 27 epics: missing {epics-have}, extra {have-epics}")

    # sha256 of the four docs and fingerprints
    fps = P["meta"]["sourceFingerprints"]
    for rel, h in fps.items():
        actual = sha256_file(os.path.join(ROOT, rel))
        if actual != h:
            problem(f"fingerprint mismatch {rel}")
        else:
            print(f"[fingerprint ok] {rel}")

    # stale-ness: payload IDs in source
    # --- Output summary ---
    print()
    print(f"PROBLEMS: {len(problems)}")
    for p in problems[:200]:
        print("  -", p)
    print(f"NOTES: {len(notes)} {notes[:10]}")


if __name__ == "__main__":
    main()
