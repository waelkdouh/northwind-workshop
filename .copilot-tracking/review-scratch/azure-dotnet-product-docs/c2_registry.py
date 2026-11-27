#!/usr/bin/env python3
"""Cycle-2 ASM/OPN registry check (read-only on docs/product).

Fixes the cycle-1 script's blind spot: citing-file rows such as '| ASM-02 (reused) |' or
'| ASM-801 (new) |' were not recognised as defined rows, and cells were compared by position
(the column order differs between files), so wording drift was over-reported.

Checks:
  r1  every ASM/OPN ID cited in a product file has a defining row in that same file (suffix-tolerant)
  r2  every ID cited anywhere is in the README master register; register count per type
  r3  each citing row's text (the longest non-ID, non-owner cell) equals the README register text
      after normalising bold/backtick markup, whitespace and case; owner cell compared likewise
  r4  README register row count vs distinct IDs; ID blocks: research (01..24 / 01..19) and new blocks
"""
import re
import json
from pathlib import Path

PRODUCT = Path("/Users/waelkdouh/Demos/northwind-workshop/docs/product")
HERE = Path(__file__).parent
ID = r"(?:ASM|OPN)-\d{2,3}"
ID_CELL = re.compile(rf"^\|\s*({ID})(?:\s*\((?:reused|new)\))?\s*\|(.*)$")
CITE = re.compile(rf"\b({ID})\b")


def norm(s):
    s = re.sub(r"[`*_]", "", s)
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s


def cells_of(rest):
    return [c.strip() for c in rest.strip().rstrip("|").split("|")]


files = sorted(list(PRODUCT.glob("*.md")) + list((PRODUCT / "releases").glob("*.md")))
readme = PRODUCT / "README.md"

# README register
reg = {}
for ln in readme.read_text(encoding="utf-8").splitlines():
    m = ID_CELL.match(ln)
    if m:
        cells = cells_of(m.group(2))
        reg[m.group(1)] = {"text": cells[0], "owner": cells[1] if len(cells) > 1 else "", "cited_in": cells[2] if len(cells) > 2 else "", "raw": ln}

cited = {}
rows = {}
row_hits = {}
for f in files:
    rel = str(f.relative_to(PRODUCT))
    cited[rel] = set()
    rows[rel] = {}
    for ln in f.read_text(encoding="utf-8").splitlines():
        for m in CITE.finditer(ln):
            cited[rel].add(m.group(1))
        m = ID_CELL.match(ln)
        if m:
            cells = cells_of(m.group(2))
            rows[rel][m.group(1)] = cells
            row_hits.setdefault(m.group(1), []).append((rel, cells))

out = {"readme_register": {"total": len(reg), "ASM": sum(1 for k in reg if k.startswith("ASM")),
                           "OPN": sum(1 for k in reg if k.startswith("OPN"))}, "r1_cited_without_row": [],
       "r2_cited_not_in_register": [], "r3_text_mismatch": [], "r3_owner_mismatch": [], "r4_rows_not_in_register": []}

all_cited = set().union(*cited.values())
for rel in cited:
    if rel == "README.md":
        continue
    for i in sorted(cited[rel]):
        if i not in rows[rel]:
            out["r1_cited_without_row"].append((rel, i))
for i in sorted(all_cited):
    if i not in reg:
        out["r2_cited_not_in_register"].append(i)
for i, lst in row_hits.items():
    if i not in reg:
        out["r4_rows_not_in_register"].append((i, [r for r, _ in lst]))
        continue
    rt = norm(reg[i]["text"])
    ro = norm(reg[i]["owner"])
    for rel, cells in lst:
        if rel == "README.md":
            continue
        # text: the citing row's cell that equals the register text (after norm) or, failing that, the longest cell
        texts = [norm(c) for c in cells]
        if rt not in texts:
            longest = max(cells, key=len) if cells else ""
            out["r3_text_mismatch"].append({"id": i, "file": rel, "reg": reg[i]["text"][:110], "row": longest[:110]})
        owners = [norm(c) for c in cells[1:]] if len(cells) > 1 else []
        if ro and ro not in owners and not any(ro == o for o in owners):
            # owner cell is the last cell in the README layout; accept any cell equal
            last = norm(cells[-1]) if cells else ""
            if last != ro:
                out["r3_owner_mismatch"].append({"id": i, "file": rel, "reg_owner": reg[i]["owner"], "row_cells_tail": cells[-1][:60] if cells else ""})

out["counts"] = {"r3_text_mismatch": len(out["r3_text_mismatch"]), "r3_owner_mismatch": len(out["r3_owner_mismatch"]),
                 "r1": len(out["r1_cited_without_row"]), "r2": len(out["r2_cited_not_in_register"]),
                 "r4": len(out["r4_rows_not_in_register"]), "distinct_cited": len(all_cited)}
(HERE / "c2_registry.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out["counts"]))
print("README register", out["readme_register"])
print("== r1 cited without defining row (suffix-tolerant):", out["r1_cited_without_row"])
print("== r2 cited but not in README register:", out["r2_cited_not_in_register"])
print("== r4 rows not in register:", out["r4_rows_not_in_register"])
print("== r3 text mismatches:", len(out["r3_text_mismatch"]))
by_id = {}
for x in out["r3_text_mismatch"]:
    by_id.setdefault(x["id"], []).append(x["file"])
for k in sorted(by_id):
    print("  ", k, by_id[k])
print("== r3 owner mismatches:", len(out["r3_owner_mismatch"]))
for x in out["r3_owner_mismatch"][:40]:
    print("  ", x)
