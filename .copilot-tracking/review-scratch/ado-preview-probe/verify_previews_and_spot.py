#!/usr/bin/env python3
"""Review probe: do the human-readable preview files show exactly the payload text?
Also a spot-check of 14 named items against the source document lines (verbatim).
Scratch-only; stdout only; reads plan/preview files and docs/product sources."""
import json
import os
import re

ROOT = "/Users/waelkdouh/Demos/northwind-workshop"
PL = os.path.join(ROOT, ".copilot-tracking", "plans", "2026-11-29")
DOCS = os.path.join(ROOT, "docs", "product")
P = json.load(open(os.path.join(PL, "azure-devops-publish-preview-items.json"), encoding="utf-8"))
items = P["items"]
md = {
    "track-azure": open(os.path.join(PL, "azure-devops-publish-preview-azure.md"), encoding="utf-8").read(),
    "track-dotnet": open(os.path.join(PL, "azure-devops-publish-preview-dotnet.md"), encoding="utf-8").read(),
}
links_md = open(os.path.join(PL, "azure-devops-publish-preview-links.md"), encoding="utf-8").read()
checks_md = open(os.path.join(PL, "azure-devops-publish-preview-checks.md"), encoding="utf-8").read()
summary_md = open(os.path.join(PL, "azure-devops-publish-preview-summary.md"), encoding="utf-8").read()

miss_title, miss_desc, miss_ac = [], [], []
for i in items:
    text = md[i["track"]]
    if i["title"] not in text:
        miss_title.append(i["backlogId"])
    if i["descriptionMarkdown"].strip() not in text:
        miss_desc.append(i["backlogId"])
    if i["adoType"] == "User Story" and i["acceptanceCriteriaMarkdown"].strip() not in text:
        miss_ac.append(i["backlogId"])
print("[preview md] titles missing:", miss_title[:5], len(miss_title))
print("[preview md] descriptions not verbatim:", miss_desc[:5], len(miss_desc))
print("[preview md] AC not verbatim:", miss_ac[:5], len(miss_ac))
for t in ("track-azure", "track-dotnet"):
    n_cards = len(re.findall(r"^### \d{3} · ", md[t], flags=re.M))
    n_rows = len(re.findall(r"^\| \d+ \| (EP|FT|US)-", md[t], flags=re.M))
    print(f"[preview md {t}] cards {n_cards} table rows {n_rows} expected {sum(1 for i in items if i['track']==t)}")
    print(f"   fenced blocks {md[t].count('```')//2}")

# links file: 62 rows in table 1
link_rows = []
for m in re.finditer(r"^\| (L-\d+) \| (BRD|PRD|MVE-AZ-01|MVE-NET-01)[^|]*\| ([A-Z]{2,4}-(?:AZ|NET)-\d+) \| ([^|]+) \| `([^`]+)` \| (B\d) \|", links_md, flags=re.M):
    link_rows.append(m.groups())
print("[links md] rows", len(link_rows))
lk = {l["linkId"]: l for l in P["documentLinks"]}
bad = []
for lid, doc, tgt, typ, url, batch in link_rows:
    l = lk.get(lid)
    if not l or l["document"] != doc or l["targetBacklogId"] != tgt or l["url"] != url or l["batch"] != batch:
        bad.append(lid)
print("[links md vs payload] mismatches", bad)
print("[links md] 'not applied unless approved' marker present:", "not applied unless approved" in links_md.lower())
print("[links md] Related-link table rows (PAIR):", len(re.findall(r"^\| PAIR-", links_md, flags=re.M)))

# checks file: C-01 .. C-18 present
cids = sorted(set(re.findall(r"^\| (C-\d\d) \|", checks_md, flags=re.M)))
print("[checks md] check ids", len(cids), cids[0] if cids else None, cids[-1] if cids else None)
print("[checks md] mentions 24 special-char items:", "24" in checks_md)
print("[checks md] PASS/FAIL words:", {w: checks_md.count(w) for w in ("PASS", "FAIL")})

# summary: approval sentence and sha prefix
sha = P and open(os.path.join(PL, "azure-devops-publish-preview-items.json"), "rb").read()
import hashlib
full = hashlib.sha256(open(os.path.join(PL, "azure-devops-publish-preview-items.json"), "rb").read()).hexdigest()
print("[summary] sha full in summary:", full in summary_md, "| first12 in approval sentence:", full[:12] in summary_md)
print("[summary] approval sentence present:", "Approve publishing `azure-devops-publish-preview-items.json`" in summary_md)
print("[summary] 'nothing created' disclaimer:", "Nothing has been created" in summary_md)

# ---- spot checks against source lines ----
SRC = {"track-azure": "backlog-azure.md", "track-dotnet": "backlog-dotnet.md"}
src_lines = {k: open(os.path.join(DOCS, v), encoding="utf-8").read().split("\n") for k, v in SRC.items()}
SPOT = ["EP-AZ-01", "FT-AZ-01", "US-AZ-001", "US-AZ-003", "US-AZ-005", "US-AZ-006", "US-AZ-011",
        "US-AZ-019", "FT-AZ-25", "US-AZ-014", "US-NET-008", "US-NET-013", "US-NET-070", "EP-NET-01", "FT-NET-02", "US-NET-031"]
by = {i["backlogId"]: i for i in items}
print("\n[spot checks] id | heading-line-verbatim | tags-verbatim | source-line-in-desc | AC-verbatim | paired/other")
for sid in SPOT:
    it = by[sid]
    L = src_lines[it["track"]]
    hl = L[it["sourceHeadingLine"] - 1]
    head_ok = hl == ("#" * {"Epic": 3, "Feature": 4, "User Story": 5}[it["adoType"]]) + " " + sid + " — " + it["title"][len("wk-" + sid + " — "):]
    tags_src = next(l for l in L[it["sourceHeadingLine"]: it["sourceHeadingLine"] + 12] if l.startswith("Tags:"))
    tags_ok = tags_src[len("Tags: "):].rstrip() == ", ".join(it["tags"])
    src_line = next(l for l in L[it["sourceHeadingLine"]: it["sourceHeadingLine"] + 14] if l.startswith("Source:"))
    src_ok = ("Source: " + src_line[len("Source: "):].rstrip()) in it["descriptionMarkdown"]
    ac_ok = None
    if it["adoType"] == "User Story":
        j = it["sourceHeadingLine"]
        while j < len(L) and not (j > it["sourceHeadingLine"] and L[j].startswith("#")):
            j += 1
        ac_src = [l.rstrip() for l in L[it["sourceHeadingLine"]: j] if l.startswith("* AC")]
        ac_ok = ac_src == [l for l in it["acceptanceCriteriaMarkdown"].split("\n") if l.strip()]
    other = []
    if "Paired story (other track)" in it["descriptionMarkdown"]:
        other.append("paired")
    if "**OPEN" in it["descriptionMarkdown"]:
        other.append("OPEN-para")
    if "**ASSUMPTION" in it["descriptionMarkdown"]:
        other.append("ASM-para")
    if "BR/NFR: none" in it["descriptionMarkdown"]:
        other.append("BR/NFR:none")
    if "Reason not planned" in it["descriptionMarkdown"]:
        other.append("reason-not-planned")
    print(f"  {sid:10s} | {head_ok} | {tags_ok} | {src_ok} | {ac_ok} | {','.join(other)} | seq {it['seq']} batch {it['batch']} parent {it['parentBacklogId']}")
