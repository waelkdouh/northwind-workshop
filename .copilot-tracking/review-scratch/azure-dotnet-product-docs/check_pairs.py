import re, json
from pathlib import Path
import importlib.util
spec = importlib.util.spec_from_file_location("ci", Path(__file__).parent / "check_items.py")
ci = importlib.util.module_from_spec(spec); spec.loader.exec_module(ci)
P = ci.ROOT
items = {}
for pre, path in ci.BACKLOGS.items():
    for it in ci.parse_backlog(path):
        items[it["id"]] = it
pair_rows = {}  # from backlog.md section 7 and backlog-azure section 2
for name in ["backlog.md"]:
    txt = (P / name).read_text(encoding="utf-8").splitlines()
    for ln in txt:
        m = re.match(r"^\|\s*(PAIR-\d{2})\s*\|(.*)$", ln)
        if m:
            cells = [c.strip() for c in m.group(2).strip().strip("|").split("|")]
            pair_rows.setdefault(m.group(1), {})["index"] = cells
for name in ["backlog-azure.md", "backlog-dotnet.md"]:
    for ln in (P / name).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(PAIR-\d{2})\s*\|(.*)$", ln)
        if m:
            cells = [c.strip() for c in m.group(2).strip().strip("|").split("|")]
            pair_rows.setdefault(m.group(1), {})[name] = cells
# stories that name a pair in their body
named = {}
for iid, it in items.items():
    if it["kind"] != "US":
        continue
    txt = "\n".join(l for _, l in it["body"])
    m = re.search(r"Paired story \(other track\):\s*(.*)", txt)
    if m:
        for k in re.findall(r"PAIR-\d{2}", m.group(1)):
            named.setdefault(k, set()).add(iid)
    # Source/body mention of pair key
out = {}
for k in sorted(set(list(pair_rows) + list(named))):
    ids_az = set(re.findall(r"US-AZ-\d{3}", " ".join(pair_rows.get(k, {}).get("backlog-azure.md", []))))
    ids_net = set(re.findall(r"US-NET-\d{3}", " ".join(pair_rows.get(k, {}).get("backlog-azure.md", []))))
    # use the index table for both sides
    idx = pair_rows.get(k, {}).get("index", [])
    az_cell = idx[1] if len(idx) > 1 else ""
    net_cell = idx[2] if len(idx) > 2 else ""
    az_ids = set(re.findall(r"US-AZ-\d{3}", az_cell))
    net_ids = set(re.findall(r"US-NET-\d{3}", net_cell))
    named_ids = named.get(k, set())
    out[k] = {"az_in_index": sorted(az_ids), "net_in_index": sorted(net_ids), "named_by_story": sorted(named_ids),
              "named_not_in_index": sorted(named_ids - az_ids - net_ids),
              "index_not_named": sorted((az_ids | net_ids) - named_ids)}
    # existence and track
    bad = [x for x in (az_ids | net_ids) if x not in items]
    if bad: out[k]["missing"] = bad
    for x in az_ids:
        if x in items and "track-azure" not in " ".join(ci.tags_of(items[x])): out[k].setdefault("wrongtrack", []).append(x)
    for x in net_ids:
        if x in items and "track-dotnet" not in " ".join(ci.tags_of(items[x])): out[k].setdefault("wrongtrack", []).append(x)
for k, v in out.items():
    print(k, json.dumps(v))
Path(__file__).with_name("check_pairs.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
