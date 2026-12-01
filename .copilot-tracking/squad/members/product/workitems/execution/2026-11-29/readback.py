"""Read-back check of one batch against the v2 payload under the tolerance rule.

usage: python3 readback.py <batch> <get_batch_output.json> [extra_id_map_json]
Accepted differences only: double quote stored as &quot;, tag order, Priority 2,
Value Area Business, iteration path northwind-workshop.
"""
import json
import re
import sys

PAYLOAD = "/Users/waelkdouh/Demos/northwind-workshop/.copilot-tracking/plans/2026-11-29/azure-devops-publish-preview-items-v2.json"
EPICS = {
    "EP-AZ-01": 112, "EP-AZ-02": 115, "EP-AZ-03": 116, "EP-AZ-07": 117, "EP-AZ-08": 118,
    "EP-AZ-10": 119, "EP-AZ-11": 120, "EP-AZ-04": 121, "EP-AZ-05": 122, "EP-AZ-06": 123,
    "EP-AZ-09": 124, "EP-AZ-12": 125, "EP-NET-01": 126, "EP-NET-05": 127, "EP-NET-02": 128,
    "EP-NET-03": 129, "EP-NET-04": 130, "EP-NET-06": 131, "EP-NET-07": 132, "EP-NET-08": 133,
    "EP-NET-09": 134, "EP-NET-14": 135, "EP-NET-12": 136, "EP-NET-15": 137, "EP-NET-10": 138,
    "EP-NET-11": 139, "EP-NET-13": 140,
}


def q(s):
    return s.replace('"', "&quot;")


def main():
    batch, path = sys.argv[1], sys.argv[2]
    d = json.load(open(PAYLOAD))
    items = [i for i in d["items"] if i["batch"] == batch]
    raw = open(path).read()
    got = json.loads(raw)
    if isinstance(got, dict) and "value" in got:
        got = got["value"]
    by_title = {}
    for w in got:
        t = w["fields"]["System.Title"]
        by_title.setdefault(t, []).append(w)
    dup = {t: [w["id"] for w in ws] for t, ws in by_title.items() if len(ws) > 1}
    idmap = dict(EPICS)
    title_ids = {}
    for it in items:
        ws = by_title.get(it["title"], [])
        if len(ws) == 1:
            idmap[it["backlogId"]] = ws[0]["id"]
            title_ids[it["backlogId"]] = ws[0]["id"]
    diffs = []
    tolerated = {"quote": 0, "ents": 0}
    for it in items:
        bid = it["backlogId"]
        ws = by_title.get(it["title"], [])
        if len(ws) != 1:
            diffs.append((bid, "title", f"found {len(ws)} items for title"))
            continue
        w = ws[0]
        f = w["fields"]
        wid = w["id"]
        if f.get("System.State") != "New":
            diffs.append((bid, wid, "state", f.get("System.State")))
        if f.get("System.AreaPath") != "northwind-workshop":
            diffs.append((bid, wid, "area", f.get("System.AreaPath")))
        if f.get("System.IterationPath") != "northwind-workshop":
            diffs.append((bid, wid, "iteration", f.get("System.IterationPath")))
        if f.get("Microsoft.VSTS.Common.Priority") != 2:
            diffs.append((bid, wid, "priority", f.get("Microsoft.VSTS.Common.Priority")))
        if f.get("Microsoft.VSTS.Common.ValueArea") != "Business":
            diffs.append((bid, wid, "valuearea", f.get("Microsoft.VSTS.Common.ValueArea")))
        wtype = "Feature" if it["adoType"] == "Feature" else "User Story"
        if f.get("System.WorkItemType") != wtype:
            diffs.append((bid, wid, "type", f.get("System.WorkItemType")))
        if it["title"] != f["System.Title"]:
            diffs.append((bid, wid, "title", f["System.Title"]))
        exp_tags = sorted(t.strip() for t in it["tagString"].split(";"))
        got_tags = sorted(t.strip() for t in f.get("System.Tags", "").split(";") if t.strip())
        if exp_tags != got_tags:
            diffs.append((bid, wid, "tags", got_tags))
        exp_desc = q(it["descriptionMarkdown"])
        got_desc = f.get("System.Description", "")
        if exp_desc != got_desc:
            diffs.append((bid, wid, "description", (exp_desc[:80], got_desc[:80])))
        elif exp_desc != it["descriptionMarkdown"]:
            tolerated["quote"] += 1
        ac = f.get("Microsoft.VSTS.Common.AcceptanceCriteria")
        if it["adoType"] == "User Story":
            exp_ac = q(it["acceptanceCriteriaMarkdown"])
            if ac != exp_ac:
                diffs.append((bid, wid, "ac", (exp_ac[:80], (ac or "")[:80])))
            elif exp_ac != it["acceptanceCriteriaMarkdown"]:
                tolerated["quote"] += 1
        else:
            if ac:
                diffs.append((bid, wid, "ac-on-feature", ac[:80]))
        rels = w.get("relations") or []
        parents = [r for r in rels if r["rel"] == "System.LinkTypes.Hierarchy-Reverse"]
        others = [r["rel"] for r in rels if r["rel"] not in ("System.LinkTypes.Hierarchy-Reverse", "System.LinkTypes.Hierarchy-Forward")]
        if others:
            diffs.append((bid, wid, "other-relations", others))
        exp_parent = idmap.get(it["parentBacklogId"])
        got_parent = [int(r["url"].rsplit("/", 1)[1]) for r in parents]
        if got_parent != [exp_parent]:
            diffs.append((bid, wid, "parent", (exp_parent, got_parent)))
        if f.get("System.Parent") != exp_parent:
            diffs.append((bid, wid, "System.Parent", f.get("System.Parent")))
        if "<" in (got_desc + (ac or "")) or ">" in (got_desc + (ac or "")):
            diffs.append((bid, wid, "raw-angle-bracket", "present"))
    print("batch", batch, "payload items", len(items), "fetched", len(got))
    print("duplicate titles:", dup or "none")
    print("title ids:", {k: v for k, v in title_ids.items()})
    print("tolerated quote-field count:", tolerated["quote"])
    print("DIFFS:", len(diffs))
    for x in diffs:
        print(x)


main()
