import re, json, collections
from pathlib import Path
import importlib.util
spec = importlib.util.spec_from_file_location("ci", Path(__file__).parent / "check_items.py")
ci = importlib.util.module_from_spec(spec); spec.loader.exec_module(ci)
P = ci.ROOT
items = {}
for pre, path in ci.BACKLOGS.items():
    for it in ci.parse_backlog(path):
        items[it["id"]] = it
out = {}
# README register split
reg = []
for ln in (P/"README.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"^\|\s*((?:ASM|OPN)-\d{2,3})\b", ln)
    if m: reg.append(m.group(1))
out["readme_register"] = {"total": len(reg), "ASM": sum(1 for r in reg if r.startswith("ASM")), "OPN": sum(1 for r in reg if r.startswith("OPN"))}
# release files: type/moscow split per release
for rf in ci.RELEASES["azure"] + ci.RELEASES["dotnet"]:
    txt = rf.read_text(encoding="utf-8")
    rows = [l for l in txt.splitlines() if re.match(r"^\|\s*US-(AZ|NET)-\d{3}\s*\|", l)]
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    types = collections.Counter(c[2] for c in cells)
    mos = collections.Counter(c[3] for c in cells)
    feats = set()
    for c in cells:
        sid = c[0]; feats.add(items[sid]["fields"].get("Parent"))
    out[rf.stem] = {"stories": len(rows), "types": dict(types), "moscow": dict(mos), "parent_features": len(feats)}
# enabler/feature stories with BR/NFR none
none_brnfr = []
for iid, it in items.items():
    if it["kind"] != "US": continue
    src = it["fields"].get("Source", "")
    if not re.search(r"\b(BR|NFR|C|SM)-\d", src):
        none_brnfr.append((iid, it["fields"].get("Type")))
out["stories_without_BR_NFR_C_SM_in_source"] = {"count": len(none_brnfr), "by_type": dict(collections.Counter(t for _, t in none_brnfr))}
out["stories_without_BR_NFR_C_SM_ids"] = [i for i, _ in none_brnfr]
# enabler story total
out["enabler_stories_total"] = sum(1 for it in items.values() if it["kind"]=="US" and it["fields"].get("Type")=="Enabler")
out["feature_type_stories_total"] = sum(1 for it in items.values() if it["kind"]=="US" and it["fields"].get("Type")=="Feature")
print(json.dumps(out, indent=1, ensure_ascii=False))
