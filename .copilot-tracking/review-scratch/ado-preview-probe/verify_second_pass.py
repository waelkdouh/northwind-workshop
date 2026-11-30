#!/usr/bin/env python3
"""Second-pass checks for the publish preview review (scratch only, stdout only).

Checks: physical parent placement in source, per-release/type composition, batch
composition, BR-/NFR- presence in each description (user wording: 'source IDs (BR-, NFR...)
kept in every description'), link-to-document evidence in the source docs, and
special-character spot list.
"""
import json
import os
import re
from collections import Counter, defaultdict

ROOT = "/Users/waelkdouh/Demos/northwind-workshop"
DOCS = os.path.join(ROOT, "docs", "product")
PAYLOAD = os.path.join(ROOT, ".copilot-tracking", "plans", "2026-11-29", "azure-devops-publish-preview-items.json")
P = json.load(open(PAYLOAD, encoding="utf-8"))
items = P["items"]
links = P["documentLinks"]
by_id = {i["backlogId"]: i for i in items}

# ---- physical placement in source: nearest enclosing heading ----
placement_problems = []
for track, fn in (("track-azure", "backlog-azure.md"), ("track-dotnet", "backlog-dotnet.md")):
    lines = open(os.path.join(DOCS, fn), encoding="utf-8").read().split("\n")
    start = next(i for i, l in enumerate(lines) if l.startswith("## 4. "))
    end = next(i for i, l in enumerate(lines) if i > start and l.startswith("## 5. "))
    cur_epic = cur_feat = None
    for i in range(start + 1, end):
        m = re.match(r"^(#{3,5}) ((EP|FT|US)-(AZ|NET)-\d+) — ", lines[i])
        if not m:
            continue
        lvl, bid = len(m.group(1)), m.group(2)
        if lvl == 3:
            cur_epic, cur_feat = bid, None
        elif lvl == 4:
            cur_feat = bid
            # parent line
            pl = next((lines[j] for j in range(i + 1, i + 14) if lines[j].startswith("Parent:")), "")
            if cur_epic is None or cur_epic not in pl:
                placement_problems.append(f"{bid} line {i+1}: Parent '{pl}' vs enclosing epic {cur_epic}")
        elif lvl == 5:
            pl = next((lines[j] for j in range(i + 1, i + 14) if lines[j].startswith("Parent:")), "")
            if cur_feat is None or cur_feat not in pl:
                placement_problems.append(f"{bid} line {i+1}: Parent '{pl}' vs enclosing feature {cur_feat}")
print("[placement] problems:", len(placement_problems), placement_problems[:5])

# ---- per release x type (payload) ----
rel = defaultdict(Counter)
for i in items:
    r = [t for t in i["tags"] if re.match(r"^(azure|dotnet)-r\d+$", t)]
    rel[r[0] if r else "unplanned/epic"][i["adoType"]] += 1
for k in sorted(rel):
    print(f"[release] {k}: {dict(rel[k])} total {sum(rel[k].values())}")

# ---- batch composition ----
bat = defaultdict(Counter)
for i in items:
    bat[i["batch"]][i["adoType"]] += 1
for k in sorted(bat):
    print(f"[batch] {k}: {dict(bat[k])} total {sum(bat[k].values())}")
lb = Counter(l["batch"] for l in links)
print(f"[links per batch] {dict(sorted(lb.items()))}")

# ---- creation order: epics first, then features, then stories; batches contiguous? ----
types_seq = [i["adoType"] for i in sorted(items, key=lambda x: x["seq"])]
order_rank = {"Epic": 0, "Feature": 1, "User Story": 2}
viol = [k for k in range(1, len(types_seq)) if order_rank[types_seq[k]] < order_rank[types_seq[k-1]]]
print(f"[create order] type-order violations {len(viol)} (epics before features before stories) ; seq unique {len(set(i['seq'] for i in items))==len(items)}")
seqs = sorted(i["seq"] for i in items)
print(f"[seq] min {seqs[0]} max {seqs[-1]} contiguous {seqs == list(range(seqs[0], seqs[-1]+1))}")

# ---- BR-/NFR- identifiers in each description (user wording) ----
no_brnfr = []
for i in items:
    d = i["descriptionMarkdown"]
    if not re.search(r"\b(BR|NFR)-\d+", d):
        no_brnfr.append((i["backlogId"], i["adoType"], i["track"]))
print(f"[BR/NFR id absent from description] {len(no_brnfr)}: by type {dict(Counter(t for _,t,_ in no_brnfr))}, by track {dict(Counter(k for *_,k in no_brnfr))}")
print("  sample:", no_brnfr[:8])
# description with 'BR/NFR: none' literal
none_lit = [i["backlogId"] for i in items if "BR/NFR: none" in i["descriptionMarkdown"]]
print(f"[literal 'BR/NFR: none' in description] {len(none_lit)}")
# those with none that cite NFR-/BR- in the same line
both = []
for i in items:
    for l in i["descriptionMarkdown"].split("\n"):
        if "BR/NFR: none" in l and re.search(r"\b(BR|NFR)-\d+", l):
            both.append(i["backlogId"])
print("[BR/NFR: none but cites BR/NFR on same line]", both)

# ---- every description carries a source line with a source identifier of some kind ----
src_missing = [i["backlogId"] for i in items if "Source:" not in i["descriptionMarkdown"]]
print("[no Source line] ", src_missing)

# ---- MVE / document evidence in source docs ----
def grep(fn, pat):
    txt = open(os.path.join(DOCS, fn), encoding="utf-8").read()
    return sorted(set(re.findall(pat, txt)))
print("[mve-azure ids]", grep("mve-azure.md", r"\b(EP-AZ-\d+|FT-AZ-\d+|US-AZ-\d+)\b"))
print("[mve-dotnet ids]", grep("mve-dotnet.md", r"\b(EP-NET-\d+|FT-NET-\d+|US-NET-\d+)\b"))
print("[mve-azure MVE mention]", grep("mve-azure.md", r"MVE-AZ-\d+"))
print("[mve-dotnet MVE mention]", grep("mve-dotnet.md", r"MVE-NET-\d+"))
for fn in ("backlog-azure.md", "backlog-dotnet.md", "backlog.md", "traceability.md", "product-requirements.md", "README.md"):
    p = os.path.join(DOCS, fn)
    if os.path.exists(p):
        txt = open(p, encoding="utf-8").read()
        print(f"[MVE mentions in {fn}]", sorted(set(re.findall(r"MVE-(?:AZ|NET)-\d+", txt))), "count", len(re.findall(r"MVE-(?:AZ|NET)-\d+", txt)))
# traceability / product requirements: which epics does each BRD/PRD reference
print("[PRD mentions EP ids]", len(grep("product-requirements.md", r"\bEP-(?:AZ|NET)-\d+")))
print("[BRD mentions EP ids]", len(grep("business-requirements.md", r"\bEP-(?:AZ|NET)-\d+")))
print("[BRD mentions any backlog id]", grep("business-requirements.md", r"\b(?:EP|FT|US)-(?:AZ|NET)-\d+"))

# ---- special characters spot list ----
for bid in ("US-AZ-003", "US-NET-013", "US-NET-008", "US-AZ-005", "US-AZ-006", "US-AZ-011", "US-AZ-019", "US-NET-070", "FT-AZ-25", "EP-AZ-01", "FT-AZ-01", "US-NET-031", "US-NET-040", "US-NET-043"):
    i = by_id[bid]
    t = i["title"]
    desc_special = sorted(set(re.findall(r"[^\s\w`*(),.:;'\"/\-—+]", i["descriptionMarkdown"])))
    print(f"[spot {bid}] title={t[:110]!r} | desc-special-chars={desc_special}")
