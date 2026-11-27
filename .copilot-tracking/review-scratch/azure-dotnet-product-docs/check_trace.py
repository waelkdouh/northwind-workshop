#!/usr/bin/env python3
"""Mechanical traceability checks (read-only on docs/product).

(b) every BR-01..13 and NFR-01..08 (and C/SM in scope) appears in traceability with existing story IDs;
    listed stories == stories whose Source: line cites the identifier (both directions);
    BA-03 identifiers not cited by any story Source line.
(b2) coverage status vs release files' 'BR and NFR covered' tables; section 8 list == rows not Covered.
(e) relative markdown links resolve (all docs/product files).
"""
import re
import json
from pathlib import Path
import importlib.util

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("ci", HERE / "check_items.py")
ci = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ci)

PRODUCT = Path("/Users/waelkdouh/Demos/northwind-workshop/docs/product")
TRACE = PRODUCT / "traceability.md"
FIND = []


def add(sev, f, iid, check, detail):
    FIND.append({"sev": sev, "file": f.name if hasattr(f, "name") else str(f), "id": iid, "check": check, "detail": detail})


def expand_ids(text):
    """Expand explicit IDs and ranges like 'BR-01..06' or 'SM-01..04' or 'C-01 to C-04'."""
    out = set()
    for m in re.finditer(r"\b(BR|NFR|C|SM|OQ|BA|CS|ES|P|ASM|OPN)-(\d+)(?:\s*(?:\.\.|to|–|-)\s*(?:\1-)?(\d+))?", text):
        pre, a, b = m.group(1), int(m.group(2)), m.group(3)
        width = len(m.group(2))
        if b:
            for n in range(a, int(b) + 1):
                out.add(f"{pre}-{n:0{width}d}")
        else:
            out.add(f"{pre}-{m.group(2)}")
    return out


items = {}
for prefix, path in ci.BACKLOGS.items():
    for it in ci.parse_backlog(path):
        items[it["id"]] = it
stories = {k: v for k, v in items.items() if v["kind"] == "US"}

# identifiers each story cites in its Source line (only BR/NFR/C/SM/OQ/P/ES/CS/BA etc. tokens; we keep all)
src_ids = {}
for sid, s in stories.items():
    src = s["fields"].get("Source", "")
    # remove the leading 'BR/NFR:' label
    src_ids[sid] = expand_ids(src)

# ---------- traceability tables ----------
trace_lines = TRACE.read_text(encoding="utf-8").splitlines()
rows = {}
section = None
for ln in trace_lines:
    if ln.startswith("## "):
        section = ln
    m = re.match(r"^\|\s*((?:BR|NFR|C|SM)-\d{2})\s*\|", ln)
    if m and section and ("Table A" in section or "Table B" in section or "Table C" in section):
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        rows[cells[0]] = cells

in_scope = {f"BR-{i:02d}" for i in range(1, 14)} | {f"NFR-{i:02d}" for i in range(1, 9)} | \
           {f"C-0{i}" for i in range(1, 7)} | {"SM-01", "SM-02", "SM-03", "SM-04", "SM-07"}
missing_rows = sorted(in_scope - set(rows))
extra_rows = sorted(set(rows) - in_scope)
if missing_rows:
    add("Critical", TRACE, ",".join(missing_rows), "b-every-in-scope-id-row", "missing rows")
if extra_rows:
    add("High", TRACE, ",".join(extra_rows), "b-no-extra-rows", "rows for ids not in scope")

report = {"rows": {}, "mismatch": []}
for ident in sorted(rows):
    cells = rows[ident]
    if len(cells) < 10:
        add("High", TRACE, ident, "b-row-columns", f"{len(cells)} cells")
        continue
    cov_story_cell = cells[6]
    cov_status = cells[8]
    listed = set(re.findall(r"US-(?:AZ|NET)-\d{3}", cov_story_cell))
    bad_ids = sorted(x for x in listed if x not in stories)
    if bad_ids:
        add("Critical", TRACE, ident, "b-listed-story-exists", f"{bad_ids} not in backlogs")
    # listed stories must cite ident in Source
    not_citing = sorted(x for x in listed if x in stories and ident not in src_ids[x])
    if not_citing:
        add("High", TRACE, ident, "b-listed-story-cites-id", f"{not_citing} Source lacks {ident}")
    # reverse: stories citing ident must be listed
    citing = sorted(x for x, ids in src_ids.items() if ident in ids)
    not_listed = sorted(set(citing) - listed)
    if not_listed:
        add("High", TRACE, ident, "b-citing-stories-listed", f"cited by {not_listed} but not listed in traceability")
    report["rows"][ident] = {"status": cov_status, "listed": sorted(listed), "citing": citing,
                             "release_cell": cells[7]}
    # ID-level sanity: 'Covered' with no planned story
    planned_listed = [x for x in listed if "unplanned" not in cov_story_cell.split(x)[1][:40]]
    if cov_status.startswith("Covered") and not planned_listed:
        add("High", TRACE, ident, "b-covered-has-planned-story", "no planned listed story")

# BA-03 identifiers cited by stories?
ba03 = {"BR-14", "BR-15", "BR-16", "BR-17", "BR-18", "BR-19", "NFR-09", "C-07", "C-08", "SM-05", "SM-06", "OQ-04", "OQ-05", "P-06"}
ba03_cited = {}
for sid, ids in src_ids.items():
    hit = ids & ba03
    if hit:
        ba03_cited[sid] = sorted(hit)
report["ba03_cited_by_stories"] = ba03_cited
if ba03_cited:
    add("High", TRACE, "BA-03", "b-ba03-not-covered", json.dumps(ba03_cited))

# every story listed in some table in traceability?
trace_text = TRACE.read_text(encoding="utf-8")
story_in_trace = set(re.findall(r"US-(?:AZ|NET)-\d{3}", trace_text))
not_in_trace = sorted(set(stories) - story_in_trace)
report["stories_absent_from_traceability"] = not_in_trace
if not_in_trace:
    add("High", TRACE, ",".join(not_in_trace), "b-every-story-in-traceability", "absent")
phantom = sorted(story_in_trace - set(stories))
report["phantom_story_ids_in_traceability"] = phantom
if phantom:
    add("Critical", TRACE, ",".join(phantom), "b-no-phantom-story-ids", "traceability cites story IDs that do not exist")

# ---------- section 8 list ----------
sec8 = []
in8 = False
for ln in trace_lines:
    if ln.startswith("## 8."):
        in8 = True
        continue
    if in8 and ln.startswith("## "):
        break
    if in8:
        m = re.match(r"^\|\s*((?:BR|NFR|C|SM)-\d{2})\s*\|\s*(Partly covered|Not covered[^|]*?)\s*\|", ln)
        if m:
            sec8.append(m.group(1))
not_covered_rows = sorted(k for k, v in rows.items() if not v[8].startswith("Covered"))
report["section8"] = sorted(sec8)
report["rows_not_covered"] = not_covered_rows
if sorted(sec8) != not_covered_rows:
    add("High", TRACE, "section 8", "b-section8-equals-noncovered",
        f"sec8={sorted(sec8)} rows={not_covered_rows}")

# ---------- release coverage tables vs traceability status ----------
REL_ROW = re.compile(r"^\|\s*((?:BR|NFR|C|SM)-\d{2})[^|]*\|\s*(full|partly|Partly|Full)[^|]*\|")
release_cov = {}
for track, files in ci.RELEASES.items():
    for rf in files:
        for ln in rf.read_text(encoding="utf-8").splitlines():
            m = REL_ROW.match(ln)
            if m:
                release_cov.setdefault(m.group(1), []).append((rf.stem, m.group(2).lower()))
report["release_coverage"] = release_cov
for ident, v in rows.items():
    st = v[8]
    rel = release_cov.get(ident, [])
    if st.startswith("Covered"):
        if not any(c == "full" for _, c in rel):
            add("High", TRACE, ident, "b2-covered-has-full-release-row",
                f"traceability Covered but release rows={rel}")
    elif st.startswith("Partly"):
        if not rel:
            add("Medium", TRACE, ident, "b2-partly-has-release-row", "no release coverage row")
    if st.startswith("Not covered") and rel:
        add("High", TRACE, ident, "b2-not-covered-no-release-row", f"release rows={rel}")

# ---------- (e) relative links ----------
LINK = re.compile(r"\]\(([^)\s]+)\)")
broken = []
for p in list(PRODUCT.rglob("*.md")):
    for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        for m in LINK.finditer(ln):
            tgt = m.group(1)
            if tgt.startswith("http") or tgt.startswith("#") or tgt.startswith("mailto"):
                continue
            path_part = tgt.split("#")[0]
            if not path_part:
                continue
            target = (p.parent / path_part).resolve()
            if not target.exists():
                broken.append((str(p.relative_to(PRODUCT)), i, tgt))
            anchor = tgt.split("#")[1] if "#" in tgt else None
            if anchor and target.exists() and target.suffix == ".md":
                heads = target.read_text(encoding="utf-8").splitlines()
                def slug(h):
                    h = h.lstrip("#").strip().lower()
                    h = re.sub(r"[^\w\- ]", "", h)
                    return h.replace(" ", "-")
                slugs = {slug(h) for h in heads if h.startswith("#")}
                if anchor.lower() not in slugs:
                    broken.append((str(p.relative_to(PRODUCT)), i, tgt + " (anchor)"))
report["broken_links"] = broken
if broken:
    for b in broken:
        add("High", PRODUCT / b[0], f"line {b[1]}", "e-relative-links-resolve", f"{b[2]}")
else:
    report["broken_links"] = []

# plan/tracker/Git-claim scans
PLAN_ID = re.compile(r"\b(SD|CC|AC-D\d|XC|D\d+-T\d|P0\d-T\d)[-:]?\d*\b")
plan_hits = []
for p in PRODUCT.rglob("*.md"):
    for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        for m in re.finditer(r"\b(SD-\d{2}|CC-\d{1,2}|AC-D\d-\d|XC-\d{1,2}|D\d{1,2}-T\d{2}|P0\d-T\d{2}|D\d{1,2}\b|D-OPEN-\d|D-[A-D]\b)", ln):
            plan_hits.append((str(p.relative_to(PRODUCT)), i, m.group(0), ln.strip()[:160]))
report["plan_id_hits"] = plan_hits
if plan_hits:
    for h in plan_hits:
        add("High", PRODUCT / h[0], f"line {h[1]}", "f-no-plan-ids", f"{h[2]}: {h[3]}")

ftd = re.compile(r"\b(FT|US)-(?:NET|AZ)-\d+", re.I)
report["ft_us_cited_in_prd"] = []
prd = (PRODUCT / "product-requirements.md").read_text(encoding="utf-8").splitlines()
for i, ln in enumerate(prd, 1):
    for m in re.finditer(r"\b(FT|US)-(?:NET|AZ)-\d{2,3}\b", ln):
        report["ft_us_cited_in_prd"].append((i, m.group(0)))
if report["ft_us_cited_in_prd"]:
    add("Medium", PRODUCT / "product-requirements.md", "various", "ac-d2-5-no-ft-us-in-prd", str(report["ft_us_cited_in_prd"][:10]))

# tracker-publication / Git-state claims (positive claims only; negated phrases are reported separately)
CLAIM = re.compile(r"\b(has been (built|deployed|published|tagged|committed)|was (built|deployed|published|tagged)|is (built|deployed|published|tagged)|tag (has been )?created|created the (tag|repository)|published to (Azure DevOps|GitHub|Jira)|deployed to (Azure|production|tst|prd)|we (built|deployed|tagged|published))\b", re.I)
claims = []
for p in PRODUCT.rglob("*.md"):
    for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        for m in CLAIM.finditer(ln):
            claims.append((str(p.relative_to(PRODUCT)), i, m.group(0), ln.strip()[:220]))
report["claim_hits"] = claims
NEG = re.compile(r"\b(not|nothing|no|never|none|without|pending|nor|isn't|is not|are not|cannot|must not|do not|does not|designed|planned|unplanned|placeholder)\b|Not built|not claimed|no result", re.I)
pos_claims = []
for c in claims:
    if NEG.search(c[3]):
        continue
    pos_claims.append(c)
    add("High", PRODUCT / c[0], f"line {c[1]}", "f-no-completion-claim", c[3])
report["positive_claims"] = pos_claims
report["negated_claim_lines_count"] = len(claims) - len(pos_claims)

out = HERE / "check_trace.json"
report["findings"] = FIND
out.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")

sev = {}
for f in FIND:
    sev[f["sev"]] = sev.get(f["sev"], 0) + 1
print("SEVERITY", sev, "TOTAL", len(FIND))
print("rows", len(rows), "in_scope", len(in_scope))
print("status", {k: v["status"][:14] for k, v in report["rows"].items()})
print("section8", report["section8"])
print("not_covered_rows", report["rows_not_covered"])
print("stories_absent_from_traceability", report["stories_absent_from_traceability"])
print("phantom", report["phantom_story_ids_in_traceability"])
print("ba03_cited", report["ba03_cited_by_stories"])
print("broken_links", report["broken_links"])
print("plan_id_hits", len(plan_hits), plan_hits[:10])
print("claims", len(claims), claims[:10])
print("ft_us_in_prd", report["ft_us_cited_in_prd"][:10])
print("release coverage map", json.dumps(release_cov, indent=0)[:3000])
for f in FIND:
    print(f"[{f['sev']}] {f['file']} {f['id']} {f['check']}: {f['detail'][:300]}")
