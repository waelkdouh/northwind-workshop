#!/usr/bin/env python3
"""ASM/OPN registry checks (d) and ID consistency (AC-D9-2/3, XC-6).

For each product file: IDs cited anywhere; IDs with a table row in that file (first cell '| ASM-nn |').
Checks:
  d1  every ASM/OPN cited in a file has a table row in that same file (ASM/OPN defined in-file)
  d2  every ASM/OPN cited anywhere appears in README master register
  d3  same ID carries the same text across files (normalised)
  d4  research-origin IDs (ASM-01..24, OPN-01..19) keep their research meaning (first 60 chars compare to research tables)
"""
import re
import json
from pathlib import Path

PRODUCT = Path("/Users/waelkdouh/Demos/northwind-workshop/docs/product")
RESEARCH = Path("/Users/waelkdouh/Demos/northwind-workshop/.copilot-tracking/research/2026-11-25/azure-dotnet-product-docs-research.md")
HERE = Path(__file__).parent
files = sorted(list(PRODUCT.glob("*.md")) + list((PRODUCT / "releases").glob("*.md")))
ID_RE = re.compile(r"\b(ASM|OPN)-(\d{2,3})\b")
ROW_RE = re.compile(r"^\|\s*((?:ASM|OPN)-\d{2,3})\s*\|(.*)$")

cited = {}
rows = {}
row_text = {}  # id -> list of (file, text)
for f in files:
    rel = str(f.relative_to(PRODUCT))
    cited[rel] = set()
    rows[rel] = set()
    for ln in f.read_text(encoding="utf-8").splitlines():
        for m in ID_RE.finditer(ln):
            cited[rel].add(f"{m.group(1)}-{m.group(2)}")
        m = ROW_RE.match(ln)
        if m:
            rows[rel].add(m.group(1))
            cells = [c.strip() for c in m.group(2).strip().strip("|").split("|")]
            row_text.setdefault(m.group(1), []).append((rel, cells[0] if cells else ""))

findings = []
all_cited = set().union(*cited.values())
readme = "README.md"
register = rows.get(readme, set())
report = {"per_file": {}, "missing_row_in_file": [], "missing_in_register": [], "text_conflicts": [], "research_drift": []}

for rel in cited:
    missing = sorted(i for i in cited[rel] if i not in rows[rel] and rel != readme)
    report["per_file"][rel] = {"cited": len(cited[rel]), "rows": len(rows[rel]), "cited_without_row": missing}
    for i in missing:
        report["missing_row_in_file"].append((rel, i))

for i in sorted(all_cited):
    if i not in register:
        report["missing_in_register"].append(i)

# text conflicts: same ID, different normalised first-column text across files that define a row
def norm(s):
    s = re.sub(r"[`*_]", "", s).lower()
    return re.sub(r"\s+", " ", s).strip()
for i, lst in row_text.items():
    texts = {}
    for rel, t in lst:
        texts.setdefault(norm(t)[:80], []).append(rel)
    if len(texts) > 1:
        report["text_conflicts"].append((i, {k[:70]: v for k, v in texts.items()}))

# research text for IDs 01..24 (ASM) and 01..19 (OPN)
res_text = RESEARCH.read_text(encoding="utf-8")
res_rows = {}
for ln in res_text.splitlines():
    m = re.match(r"^\|\s*((?:ASM|OPN)-\d{2})\s*\|(.*)$", ln)
    if m:
        res_rows[m.group(1)] = m.group(2)
for i, lst in row_text.items():
    if re.match(r"^(ASM|OPN)-\d{2}$", i) and i in res_rows:
        r_t = norm(res_rows[i].split("|")[0])[:50]
        for rel, t in lst:
            if norm(t)[:50] != r_t:
                report["research_drift"].append((i, rel, t[:90], res_rows[i].split("|")[0].strip()[:90]))

report["register_size"] = len(register)
report["all_cited_count"] = len(all_cited)
report["rows_defined_anywhere"] = len(row_text)
(HERE / "check_registry.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")

print("cited-union", len(all_cited), "register rows in README", len(register), "defined anywhere", len(row_text))
print("\n== (d1) cited without row in citing file:", len(report["missing_row_in_file"]))
for x in report["missing_row_in_file"][:80]:
    print("  ", x)
print("\n== (d2) cited but missing from README register:", report["missing_in_register"])
print("\n== (d3) text conflicts:", len(report["text_conflicts"]))
for c in report["text_conflicts"][:20]:
    print("  ", c)
print("\n== (d4) research drift (first 50 chars):", len(report["research_drift"]))
for c in report["research_drift"][:20]:
    print("  ", c)
print("\n== per-file")
for k, v in report["per_file"].items():
    print("  ", k, v["cited"], v["rows"], len(v["cited_without_row"]))
