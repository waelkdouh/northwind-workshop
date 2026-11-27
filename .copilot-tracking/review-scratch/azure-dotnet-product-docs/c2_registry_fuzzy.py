#!/usr/bin/env python3
"""Cycle-2 wording check: best-matching cell per citing row vs README register text (difflib ratio),
owner check by normalised substring over all cells of the row. Read-only on docs/product."""
import re, json, difflib
from pathlib import Path
import importlib.util
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("c2r", HERE / "c2_registry.py")
# reuse parsing without re-running its prints
src = (HERE / "c2_registry.py").read_text(encoding="utf-8").split("out = {\"readme_register\"")[0]
ns = {"__file__": str(HERE / "c2_registry.py")}
exec(src, ns)
reg, row_hits, norm = ns["reg"], ns["row_hits"], ns["norm"]
res = {"exact": 0, "minor": 0, "major": [], "owner_missing": [], "rows": 0}
for i, lst in sorted(row_hits.items()):
    if i not in reg:
        continue
    rt = norm(reg[i]["text"])
    ro = norm(reg[i]["owner"])
    for rel, cells in lst:
        if rel == "README.md":
            continue
        res["rows"] += 1
        best = max(cells, key=lambda c: difflib.SequenceMatcher(None, norm(c), rt).ratio()) if cells else ""
        r = difflib.SequenceMatcher(None, norm(best), rt).ratio()
        if norm(best) == rt:
            res["exact"] += 1
        elif r >= 0.97:
            res["minor"] += 1
            res.setdefault("minor_list", []).append((i, rel, round(r, 3)))
        else:
            res["major"].append((i, rel, round(r, 2), reg[i]["text"][:70], best[:70]))
        joined = norm(" ".join(cells))
        # owner: each name in register owner must appear in the row
        names = re.split(r",| and |;|\(|\)", reg[i]["owner"])
        names = [norm(n).strip() for n in names if norm(n).strip() and norm(n).strip() not in ("oq-01", "oq-02", "oq-03", "oq-01; ", "")]
        names = [n for n in names if not n.startswith("oq-") and n not in ("", "with")]
        missing = [n for n in names if n not in joined]
        if missing:
            res["owner_missing"].append((i, rel, reg[i]["owner"][:60], missing))
res["major_count"] = len(res["major"])
res["owner_missing_count"] = len(res["owner_missing"])
print({k: v for k, v in res.items() if k in ("rows", "exact", "minor", "major_count", "owner_missing_count")})
print("MINOR (ratio>=0.97):", res.get("minor_list", []))
print("MAJOR (wording differs):")
for m in res["major"]:
    print("  ", m)
print("OWNER names not found in row:")
for m in res["owner_missing"]:
    print("  ", m)
