#!/usr/bin/env python3
"""Mechanical review of backlog items and release files (read-only on docs/).

Checks:
  (a) tag rules per item: exactly one track tag, track matches ID prefix, planned items
      exactly one matching release tag equal to the Release: field, unplanned items no
      release tag, epics track tag only, no cross-track tags.
  (a2) release files: story table rows == stories tagged with that release in the track backlog.
  (c) story form: As a / I want / so that sentence, numbered AC1..ACn with Given/When/Then,
      Source line, MoSCoW, Rank, Parent; Must stories >= 2 criteria.
  Structural: parent exists with same track; story rank == parent feature rank;
      feature ranks unique per track and rank order == release order; epic MoSCoW and rank
      derived from features; story MoSCoW not higher than parent feature MoSCoW.
"""
import re
import sys
import json
from pathlib import Path

ROOT = Path("/Users/waelkdouh/Demos/northwind-workshop/docs/product")
BACKLOGS = {"AZ": ROOT / "backlog-azure.md", "NET": ROOT / "backlog-dotnet.md"}
RELEASES = {
    "azure": [ROOT / "releases" / f"azure-r{i}.md" for i in (1, 2, 3)],
    "dotnet": [ROOT / "releases" / f"dotnet-r{i}.md" for i in (1, 2, 3)],
}
TRACK_OF_PREFIX = {"AZ": "track-azure", "NET": "track-dotnet"}
ALL_TRACK_TAGS = {"track-azure", "track-dotnet", "track-power-platform"}
RELEASE_TAG_RE = re.compile(r"^(azure|dotnet)-r[0-9]+$")
MOSCOW_RANK = {"Must": 4, "Should": 3, "Could": 2, "Won't": 1}

HEAD_RE = re.compile(r"^(#{2,6})\s+((?:EP|FT|US)-(?:AZ|NET)-\d+)\s+—\s+(.*?)\s*$")
FIELD_RE = re.compile(r"^(Tags|Type|MoSCoW|Rank|Parent|Source|Release):\s*(.*?)\s*$")

findings = []  # (severity, file, id, check, detail)


def add(sev, f, iid, check, detail):
    findings.append({"sev": sev, "file": str(f.name) if hasattr(f, "name") else str(f),
                     "id": iid, "check": check, "detail": detail})


def parse_backlog(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    items = []
    cur = None
    for idx, line in enumerate(lines, start=1):
        m = HEAD_RE.match(line)
        if m:
            if cur:
                items.append(cur)
            level, iid, title = m.group(1), m.group(2), m.group(3)
            kind = iid.split("-")[0]
            cur = {"id": iid, "kind": kind, "prefix": iid.split("-")[1], "title": title,
                   "line": idx, "level": len(level), "fields": {}, "body": [],
                   "file": path.name}
            continue
        if cur is None:
            continue
        fm = FIELD_RE.match(line.strip())
        if fm and fm.group(1) not in cur["fields"]:
            cur["fields"][fm.group(1)] = fm.group(2)
            continue
        cur["body"].append((idx, line))
    if cur:
        items.append(cur)
    return items


def tags_of(item):
    raw = item["fields"].get("Tags", "")
    return [t.strip() for t in raw.split(",") if t.strip()]


def story_body_checks(item):
    """Return (sentence_ok, acs, ac_problems) for a story body."""
    body_text = "\n".join(l for _, l in item["body"])
    sentence = None
    for _, l in item["body"]:
        if l.startswith("As "):
            sentence = l
            break
    sentence_ok = bool(sentence and " I want " in sentence and " so that " in sentence)
    acs = []
    for idx, l in item["body"]:
        m = re.match(r"^\*\s+AC(\d+)\.\s+(.*)$", l.strip())
        if m:
            acs.append((int(m.group(1)), m.group(2), idx))
    problems = []
    for n, (num, text, idx) in enumerate(acs, start=1):
        if num != n:
            problems.append(f"AC numbering gap at AC{num} (expected AC{n}) line {idx}")
        if not re.search(r"\bGiven\b", text) or not re.search(r"\bwhen\b", text, re.I) or not re.search(r"\bthen\b", text, re.I):
            problems.append(f"AC{num} lacks Given/When/Then (line {idx})")
        if "(source:" not in text:
            problems.append(f"AC{num} lacks (source:) (line {idx})")
    has_ac_heading = "Acceptance criteria" in body_text
    return sentence_ok, acs, problems, has_ac_heading


def main():
    report = {"counts": {}, "items": {}, "release": {}}
    all_items = {}
    per_file = {}
    for prefix, path in BACKLOGS.items():
        items = parse_backlog(path)
        per_file[prefix] = items
        for it in items:
            if it["id"] in all_items:
                add("High", path, it["id"], "unique-id", "duplicate ID")
            all_items[it["id"]] = it

    # ---------- (a) tag rules ----------
    for prefix, items in per_file.items():
        path = BACKLOGS[prefix]
        expected_track = TRACK_OF_PREFIX[prefix]
        for it in items:
            tags = tags_of(it)
            iid = it["id"]
            tracks = [t for t in tags if t in ALL_TRACK_TAGS]
            rels = [t for t in tags if RELEASE_TAG_RE.match(t)]
            if len(tracks) != 1:
                add("Critical", path, iid, "a-one-track-tag", f"track tags={tracks}")
            elif tracks[0] != expected_track:
                add("Critical", path, iid, "a-track-matches-file", f"tag {tracks[0]} in {path.name}")
            other = [t for t in tags if t not in ALL_TRACK_TAGS and not RELEASE_TAG_RE.match(t) and t != "nw-workshop"]
            if other:
                add("Low", path, iid, "a-unexpected-tags", f"{other}")
            if "nw-workshop" not in tags:
                add("Low", path, iid, "a-nw-workshop-prefix-tag", "tag nw-workshop absent")
            rel_field = it["fields"].get("Release", "")
            if it["kind"] == "EP":
                if rels:
                    add("High", path, iid, "a-epic-no-release-tag", f"epic carries {rels}")
                if it["fields"].get("Release") is None:
                    pass
            else:
                planned = rel_field.strip("` ") not in ("unplanned", "")
                if planned:
                    if len(rels) != 1:
                        add("Critical", path, iid, "a-planned-one-release-tag", f"release tags={rels}, Release field={rel_field}")
                    else:
                        if not rels[0].startswith(expected_track.split("track-")[1].split("-")[0] if False else ("azure" if prefix == "AZ" else "dotnet")):
                            add("Critical", path, iid, "a-release-matches-track", f"{rels[0]} on {expected_track}")
                        if rels[0] != rel_field.strip("` ").split(" ")[0].split("(")[0].strip("` "):
                            # Release field may carry extra text; compare first token
                            add("High", path, iid, "a-release-field-equals-tag", f"tag {rels[0]} vs Release field '{rel_field}'")
                else:
                    if rels:
                        add("Critical", path, iid, "a-unplanned-no-release-tag", f"unplanned item carries {rels}")
            if it["kind"] in ("FT", "US") and rel_field == "":
                add("High", path, iid, "a-release-field-present", "no Release: field")

    # ---------- structural ----------
    for prefix, items in per_file.items():
        path = BACKLOGS[prefix]
        by_id = {i["id"]: i for i in items}
        features = [i for i in items if i["kind"] == "FT"]
        stories = [i for i in items if i["kind"] == "US"]
        epics = [i for i in items if i["kind"] == "EP"]
        # feature ranks
        def rank_of(i):
            m = re.match(r"^\s*(\d+)", i["fields"].get("Rank", ""))
            return int(m.group(1)) if m else None
        frank = {}
        for f in features:
            r = rank_of(f)
            if r is None:
                add("High", path, f["id"], "b-rank-present", f"Rank={f['fields'].get('Rank')}")
            frank.setdefault(r, []).append(f["id"])
        for r, ids in frank.items():
            if len(ids) > 1:
                add("High", path, ",".join(ids), "b-feature-rank-unique", f"rank {r} used by {ids}")
        # release order check
        ordered = sorted([f for f in features if rank_of(f) is not None], key=rank_of)
        order_rank = {"azure-r1": 1, "azure-r2": 2, "azure-r3": 3, "dotnet-r1": 1, "dotnet-r2": 2, "dotnet-r3": 3}
        def rel_of(i):
            rels = [t for t in tags_of(i) if RELEASE_TAG_RE.match(t)]
            return rels[0] if rels else "unplanned"
        seq = []
        for f in ordered:
            rl = rel_of(f)
            seq.append((rank_of(f), rl))
        last = 0
        for rk, rl in seq:
            val = 9 if rl == "unplanned" else order_rank[rl]
            if val < last:
                add("High", path, f"rank {rk}", "b-rank-order-equals-release-order", f"{rl} ranked after a later release (seq={seq})")
                break
            last = val
        # parent checks
        for f in features:
            p = f["fields"].get("Parent", "")
            if p.split(" ")[0] not in [e["id"] for e in epics]:
                add("High", path, f["id"], "b-feature-parent-epic", f"Parent={p}")
        for s in stories:
            p = s["fields"].get("Parent", "").split(" ")[0]
            if p not in by_id:
                add("High", path, s["id"], "b-story-parent-exists", f"Parent={s['fields'].get('Parent')}")
                continue
            par = by_id[p]
            if par["kind"] != "FT":
                add("High", path, s["id"], "b-story-parent-is-feature", f"Parent={p} kind={par['kind']}")
            if tags_of(par) and tags_of(s) and [t for t in tags_of(par) if t in ALL_TRACK_TAGS] != [t for t in tags_of(s) if t in ALL_TRACK_TAGS]:
                add("Critical", path, s["id"], "a-story-track-equals-parent", "track differs from feature")
            if rel_of(par) != rel_of(s):
                add("Critical", path, s["id"], "a-story-release-equals-parent", f"story {rel_of(s)} vs feature {rel_of(par)}")
            # rank inheritance
            sr = re.match(r"^\s*(\d+)", s["fields"].get("Rank", ""))
            if not sr or rank_of(par) != int(sr.group(1)):
                add("High", path, s["id"], "b-story-rank-inherits-feature", f"story Rank={s['fields'].get('Rank')} feature rank={rank_of(par)}")
            # MoSCoW not above parent
            sm = s["fields"].get("MoSCoW", "")
            pm = par["fields"].get("MoSCoW", "")
            if MOSCOW_RANK.get(sm, 0) > MOSCOW_RANK.get(pm, 0):
                add("Medium", path, s["id"], "b-story-moscow-not-above-feature", f"story {sm} > feature {pm}")
        # epic derivations
        for e in epics:
            kids = [f for f in features if f["fields"].get("Parent", "").split(" ")[0] == e["id"]]
            if not kids:
                add("High", path, e["id"], "b-epic-has-features", "no features")
                continue
            best_m = max(kids, key=lambda f: MOSCOW_RANK.get(f["fields"].get("MoSCoW", ""), 0))
            exp_m = best_m["fields"].get("MoSCoW", "")
            if e["fields"].get("MoSCoW", "") != exp_m:
                add("High", path, e["id"], "b-epic-moscow-highest-of-features", f"epic {e['fields'].get('MoSCoW')} vs highest feature {exp_m}")
            exp_rank = min(rank_of(f) for f in kids if rank_of(f) is not None)
            er = re.match(r"^\s*(\d+)", e["fields"].get("Rank", ""))
            if not er or int(er.group(1)) != exp_rank:
                add("Medium", path, e["id"], "b-epic-rank-lowest-feature", f"epic Rank={e['fields'].get('Rank')} expected {exp_rank}")

    # ---------- (c) story form ----------
    for prefix, items in per_file.items():
        path = BACKLOGS[prefix]
        for s in [i for i in items if i["kind"] == "US"]:
            for field in ("Type", "MoSCoW", "Rank", "Parent", "Source", "Release"):
                if not s["fields"].get(field):
                    add("High", path, s["id"], "c-field-present", f"missing {field}")
            sentence_ok, acs, problems, has_ac = story_body_checks(s)
            if not sentence_ok:
                add("High", path, s["id"], "c-user-story-sentence", "no 'As ... I want ... so that' sentence")
            if not has_ac:
                add("High", path, s["id"], "c-ac-heading", "no 'Acceptance criteria' label")
            if not acs:
                add("Critical", path, s["id"], "c-ac-present", "no numbered AC lines")
            for p in problems:
                add("Medium", path, s["id"], "c-ac-form", p)
            if s["fields"].get("MoSCoW") == "Must" and len(acs) < 2:
                add("High", path, s["id"], "c-must-two-criteria", f"Must story has {len(acs)} criteria")
            if "(source:" not in "\n".join(l for _, l in s["body"]) and "(source:" not in s["fields"].get("Source", ""):
                add("Medium", path, s["id"], "c-source-cited", "no (source:) text")
        for it in items:
            if it["kind"] in ("EP", "FT"):
                if not it["fields"].get("Source"):
                    add("High", path, it["id"], "c-source-line", "no Source")

    # ---------- release files (a2) ----------
    for track, files in RELEASES.items():
        prefix = "AZ" if track == "azure" else "NET"
        bpath = BACKLOGS[prefix]
        items = per_file[prefix]
        for rf in files:
            tag = rf.stem  # azure-r1
            tagged = sorted(i["id"] for i in items if i["kind"] == "US" and tag in tags_of(i))
            tagged_feats = sorted(i["id"] for i in items if i["kind"] == "FT" and tag in tags_of(i))
            text = rf.read_text(encoding="utf-8")
            rows = []
            for line in text.splitlines():
                m = re.match(r"^\|\s*((?:US|FT)-(?:AZ|NET)-\d+)\s*\|", line)
                if m:
                    rows.append((m.group(1), line))
            row_ids = [r[0] for r in rows if r[0].startswith("US-")]
            feat_rows = [r[0] for r in rows if r[0].startswith("FT-")]
            rec = {"tagged_stories": len(tagged), "table_story_rows": len(row_ids),
                   "tagged_features": tagged_feats, "table_feature_rows": feat_rows,
                   "missing_in_table": sorted(set(tagged) - set(row_ids)),
                   "extra_in_table": sorted(set(row_ids) - set(tagged)),
                   "dupes_in_table": sorted({x for x in row_ids if row_ids.count(x) > 1})}
            report["release"][tag] = rec
            if rec["missing_in_table"] or rec["extra_in_table"] or rec["dupes_in_table"]:
                add("High", rf, tag, "a2-release-table-equals-tagged", json.dumps(rec))
            # release tag on each row's tag column
            for sid, line in rows:
                if sid.startswith("US-") and sid in [i["id"] for i in items]:
                    tagcol = line.split("|")[-2]
                    if tag not in tagcol:
                        add("High", rf, sid, "a2-row-carries-release-tag", tagcol.strip())
            # per-row MoSCoW/Type/Epic match backlog
            byid = {i["id"]: i for i in items}
            for sid, line in rows:
                if sid in byid:
                    cells = [c.strip() for c in line.strip().strip("|").split("|")]
                    if len(cells) >= 5:
                        s = byid[sid]
                        if cells[2] != s["fields"].get("Type", "") and sid.startswith("US-"):
                            add("Medium", rf, sid, "a2-row-type-matches", f"row={cells[2]} backlog={s['fields'].get('Type')}")
                        if cells[3] != s["fields"].get("MoSCoW", ""):
                            add("Medium", rf, sid, "a2-row-moscow-matches", f"row={cells[3]} backlog={s['fields'].get('MoSCoW')}")
                        par = s["fields"].get("Parent", "")
                        if sid.startswith("US-") and not par:
                            pass

    # ---------- cross-track mixing ----------
    for prefix, path in BACKLOGS.items():
        text = path.read_text(encoding="utf-8")
        other = "track-dotnet" if prefix == "AZ" else "track-azure"
        for i, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith("Tags:") and other in line:
                add("Critical", path, f"line {i}", "a-no-cross-track-tag-line", line.strip())

    # ---------- counts ----------
    for prefix, items in per_file.items():
        report["counts"][prefix] = {
            "epics": sum(1 for i in items if i["kind"] == "EP"),
            "features": sum(1 for i in items if i["kind"] == "FT"),
            "stories": sum(1 for i in items if i["kind"] == "US"),
            "stories_enabler": sum(1 for i in items if i["kind"] == "US" and i["fields"].get("Type") == "Enabler"),
            "stories_feature_type": sum(1 for i in items if i["kind"] == "US" and i["fields"].get("Type") == "Feature"),
            "stories_planned": sum(1 for i in items if i["kind"] == "US" and "unplanned" not in i["fields"].get("Release", "")),
            "stories_unplanned": sum(1 for i in items if i["kind"] == "US" and "unplanned" in i["fields"].get("Release", "")),
            "stories_must": sum(1 for i in items if i["kind"] == "US" and i["fields"].get("MoSCoW") == "Must"),
            "stories_should": sum(1 for i in items if i["kind"] == "US" and i["fields"].get("MoSCoW") == "Should"),
            "stories_could": sum(1 for i in items if i["kind"] == "US" and i["fields"].get("MoSCoW") == "Could"),
            "features_planned": sum(1 for i in items if i["kind"] == "FT" and "unplanned" not in i["fields"].get("Release", "")),
            "features_unplanned": sum(1 for i in items if i["kind"] == "FT" and "unplanned" in i["fields"].get("Release", "")),
        }
        for rel in ("azure-r1", "azure-r2", "azure-r3", "dotnet-r1", "dotnet-r2", "dotnet-r3"):
            if (prefix == "AZ" and rel.startswith("azure")) or (prefix == "NET" and rel.startswith("dotnet")):
                report["counts"][prefix][f"stories_{rel}"] = sum(
                    1 for i in items if i["kind"] == "US" and rel in tags_of(i))
                report["counts"][prefix][f"features_{rel}"] = sum(
                    1 for i in items if i["kind"] == "FT" and rel in tags_of(i))

    # story-level dump for downstream scripts
    report["story_ids"] = {p: sorted(i["id"] for i in its if i["kind"] == "US") for p, its in per_file.items()}
    report["feature_ids"] = {p: sorted(i["id"] for i in its if i["kind"] == "FT") for p, its in per_file.items()}
    report["epic_ids"] = {p: sorted(i["id"] for i in its if i["kind"] == "EP") for p, its in per_file.items()}
    report["findings"] = findings
    out = Path(__file__).parent / "check_items.json"
    out.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    sev = {}
    for f in findings:
        sev[f["sev"]] = sev.get(f["sev"], 0) + 1
    print("COUNTS", json.dumps(report["counts"], indent=1))
    print("RELEASE", json.dumps(report["release"], indent=1))
    print("FINDING SEVERITY", sev, "total", len(findings))
    by_check = {}
    for f in findings:
        by_check.setdefault(f["check"], []).append(f)
    for chk, fs in sorted(by_check.items()):
        print(f"\n## {chk}: {len(fs)}")
        for f in fs[:12]:
            print(f"  [{f['sev']}] {f['file']} {f['id']}: {f['detail'][:260]}")
        if len(fs) > 12:
            print(f"  ... {len(fs) - 12} more")
    return 0


if __name__ == "__main__":
    sys.exit(main())
