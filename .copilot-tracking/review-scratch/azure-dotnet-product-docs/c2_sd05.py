#!/usr/bin/env python3
"""Cycle-2 SD-05 (BR-04 freshness) check. Read-only on docs/product and the plan."""
import re, json
from pathlib import Path
P = Path("/Users/waelkdouh/Demos/northwind-workshop")
plan = (P / ".copilot-tracking/plans/2026-11-25/azure-dotnet-product-docs-plan.md").read_text(encoding="utf-8")
m = re.search(r'Everywhere BR-04 is mentioned, use this sentence unchanged: "(.*?)" Acceptance criteria', plan, re.S)
sd05 = m.group(1)
def n(s):
    s = re.sub(r"[*`]", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()
target = n(sd05)
print("SD-05 length", len(target))
files = sorted(list((P/"docs/product").glob("*.md")) + list((P/"docs/product/releases").glob("*.md")))
out = {}
for f in files:
    txt = f.read_text(encoding="utf-8")
    rel = str(f.relative_to(P/"docs/product"))
    flat = n(txt)
    exact = flat.count(target)
    # lines mentioning BR-04
    br04_lines = [i for i, l in enumerate(txt.splitlines(), 1) if "BR-04" in l]
    fresh_lines = [i for i, l in enumerate(txt.splitlines(), 1) if re.search(r"ASM-01|OPN-01|one night|nightly", l)]
    out[rel] = {"sd05_exact": exact, "br04_lines": len(br04_lines), "br04_line_nos": br04_lines[:20], "asm01_or_nightly_lines": fresh_lines[:20]}
    print(f"{rel:32s} exact={exact}  BR-04-lines={len(br04_lines)}  ASM-01/nightly-lines={len(fresh_lines)}")
(Path(__file__).parent / "c2_sd05.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
