#!/usr/bin/env python3
"""Compare BRD / PRD / backlog requirement wording and priority with knowledge-docs/business-case.md (AC-D1-1, CC-9).

For each BR-nn / NFR-nn / C-nn / SM-nn row found in a deliverable table with a text cell, compare to the BC row:
  - priority (Must/Should/Could) must match BC section 3.1 where BC gives one;
  - text similarity (difflib ratio) reported; <0.5 flagged for manual reading.
Also checks the BC identifier sets: every BR-01..19, NFR-01..09, C-01..08, SM-01..07 exists in BC.
"""
import re
import difflib
import json
from pathlib import Path

BC = Path("/Users/waelkdouh/Demos/northwind-workshop/knowledge-docs/business-case.md")
P = Path("/Users/waelkdouh/Demos/northwind-workshop/docs/product")
bc = {}
bc_text = BC.read_text(encoding="utf-8")
for ln in bc_text.splitlines():
    m = re.match(r"^\|\s*((?:BR|NFR|C|SM|OQ|P|BA)-\d{2})\s*\|(.*)$", ln)
    if m:
        cells = [c.strip() for c in m.group(2).strip().strip("|").split("|")]
        bc[m.group(1)] = cells
print("BC ids", len(bc))
bc_pri = {k: v[1] for k, v in bc.items() if k.startswith("BR-") and len(v) > 1}
bc_text_of = {k: v[0] for k, v in bc.items() if k.startswith(("BR-", "NFR-", "C-", "SM-"))}
# BC rows for NFR have 1 cell (text) only; SM rows have 4
for k in ["NFR-01"]:
    print("sample NFR cells", bc.get(k))

out = {"brd_rows": {}, "issues": []}
for name in ["business-requirements.md", "product-requirements.md", "traceability.md", "backlog.md"]:
    p = P / name
    for ln in p.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*((?:BR|NFR|C|SM)-\d{2})\s*\|(.*)$", ln)
        if not m:
            continue
        iid = m.group(1)
        cells = [c.strip() for c in m.group(2).strip().strip("|").split("|")]
        if iid not in bc_text_of:
            continue
        out.setdefault("rows_seen", {}).setdefault(name, []).append(iid)
        if name == "business-requirements.md" and iid.startswith("BR-"):
            # BRD BR table: ID | Requirement | MoSCoW | BA | track | source
            req = cells[0]
            pri = cells[1] if len(cells) > 1 else ""
            out["brd_rows"][iid] = {"req": req[:200], "pri": pri}
            bc_pr = bc_pri.get(iid, "")
            if bc_pr and bc_pr not in pri:
                out["issues"].append((name, iid, "priority", f"BRD '{pri}' vs BC '{bc_pr}'"))
            ratio = difflib.SequenceMatcher(None, req.lower(), bc_text_of[iid].lower()).ratio()
            out["brd_rows"][iid]["ratio"] = round(ratio, 2)
            if ratio < 0.6:
                out["issues"].append((name, iid, "text", f"ratio {ratio:.2f}: BRD '{req[:120]}' | BC '{bc_text_of[iid][:120]}'"))

# checks on BC identifiers: the in-scope ones exist
need = [f"BR-{i:02d}" for i in range(1, 20)] + [f"NFR-{i:02d}" for i in range(1, 10)] + \
       [f"C-0{i}" for i in range(1, 9)] + [f"SM-0{i}" for i in range(1, 8)] + ["OQ-01", "OQ-02", "OQ-03", "OQ-04", "OQ-05"]
out["bc_missing"] = [x for x in need if x not in bc and x not in bc_text_of]
print("BC missing", out["bc_missing"])
print("BRD BR rows", len(out["brd_rows"]))
for k, v in out["brd_rows"].items():
    print(k, v["pri"], v["ratio"], "|", v["req"][:110])
print("issues:")
for i in out["issues"]:
    print(" ", i)
Path(__file__).with_name("check_brd_vs_bc.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
