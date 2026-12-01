<!-- Transport capture by the Squad Coordinator of the read-only Squad Reviewer return (cycle 2). Content is the reviewer's. The reviewer was implementation/state read-only and wrote only to the scratch directory .copilot-tracking/review-scratch/azure-dotnet-product-docs/. -->

## Cycle-2 closing review: Azure and .NET product documents (BA-01, BA-02)

**Verdict: Pass-with-findings.** No High finding remains. Cycle-1 H-01 and H-03 are fixed. H-02 is partly fixed, and its residual is N-01 (Medium). Each release can be built and verified inside its own track, and cross-track needs are recorded as OPEN with owners. The one gap that matters before approval is that azure-r3 production sign-in depends on the .NET change, and the release does not say so (N-01).

Scope: all six cycle-1 scripts re-run unchanged; current deliverables and the plan read; every cycle-1 finding re-checked. Nothing written outside `.copilot-tracking/review-scratch/azure-dotnet-product-docs/`. No probe was denied.

### 1. Cycle-1 findings: status and evidence

| ID | Sev | Status | Evidence |
|---|---|---|---|
| H-01 | High | Fixed | Release rows say `partly` for BR-01, BR-04, NFR-02 (`dotnet-r2`) and BR-07, BR-08, BR-09 (`dotnet-r3`). `check_trace` release-coverage comparison: 0 conflicts (was 5). |
| H-02 | High | Partly fixed (residual N-01) | Fixed: `dotnet-r2` pilot host options named with owner (OPN-03); `azure-r2` OPN-505 has a proposed carrier (US-NET-022, `dotnet-r1`) and uses the UTC default (ASM-510); `azure-r3` §6 names the conditional (OPN-02, OPN-12). Not fixed: `azure-r3` §6 intro still says "does not wait", and the .NET carrier (US-NET-019 to US-NET-021, `dotnet-r1`) is named nowhere in `azure-r3` §6 or PRD §9.1 and §13. |
| H-03 | High | Fixed | One gate sentence everywhere (README, mve-dotnet, PRD, six release files). Reconcile note gone. |
| M-01 | Med | Fixed | traceability BR-09 covering stories are US-NET-067/068/069 only; US-AZ-070 note in PAIR-05. |
| M-02 | Med | Fixed | BR-07 Partly covered in traceability, backlog-dotnet §8, PRD §9.1, `dotnet-r3`. Totals 20 / 11 / 1. |
| M-03 | Med | Fixed | 465 AC lines, 0 lacking Given / When / Then. |
| M-04 | Med | Fixed | 0 plan-ID tokens. "The delivery plan" remains only in "Sources read" lines (allowed). |
| M-05 | Med | Fixed (residual N-09, Low) | Exact SD-05 sentence in README (2), BRD (4), PRD (4), traceability (4), backlog (2), backlog-dotnet (5), `dotnet-r2` (3). US-NET-031 carries it in story text and AC4. |
| M-06 | Med | Partly fixed (residual N-05, Medium) | Of 609 citing rows, 549 are exact copies of the README register text; 38 add file-specific sentences; 22 are cross-reference tables with no register text. All 149 IDs resolve. |
| M-07 | Med | (a) partly; (b) fixed | (a) M11 is a desk review of the SQL, disclosed as "not run against SQL Server" (OPN-402): residual Low. (b) M9 and M10 are PASS conditions with thresholds. |
| L-01 | Low | Accepted | PRD §7 documents the six unplanned FT IDs as the only exception. |
| L-02 | Low | Fixed | BRD points to "the out-of-scope list in section 5". |
| L-03 | Low | Fixed | 0 `E-nn` IDs in product files. |
| L-04 | Low | Fixed | backlog-azure US-AZ-050 AC2 reworded. |
| L-05 | Low | Fixed | 30-day retention labelled ASSUMPTION (ASM-515). |
| L-06 | Low | Fixed | mve-dotnet "Company scoping" row cites NFR-04 and BR-01. |
| L-07 | Low | Unverified | Acronym first-use heuristic inconclusive (156 candidates, mostly table cells); a human pass is still needed. |

### 2. New findings

| ID | Sev | File and ID or line | Evidence | Smallest fix | Owner |
|---|---|---|---|---|---|
| N-01 | Medium | `releases/azure-r3.md` §6 intro; `product-requirements.md` §9 and §13 | Intro says "does not wait" while the same section says production sign-in depends on OPN-02 and OPN-12. The .NET half (US-NET-019 to US-NET-021, `dotnet-r1`) is not named. | Add one sentence to azure-r3 §6 and PRD §13: "Production sign-in with the real application uses the .NET change in US-NET-019 to US-NET-021 (`dotnet-r1`); it needs that release and the OPN-02 and OPN-12 answers before `azure-r3` is approved." | Ahmed Benali; Lena Varga |
| N-02 | Medium | `backlog-azure.md` US-AZ-044 AC1, US-AZ-029; `mve-azure.md` M9; ASM-309 | US-AZ-044 uses "about 55 GB (derived)"; M9 and ASM-309 use 60 GB (12-month size). US-AZ-029: "end of May 2027 (derived: 48 + 7 × 1)": from late November 2026 to end May 2027 is six months, so 54 GB, not 55. | Use the MVE's 60 GB in US-AZ-044 AC1 and correct the month count in US-AZ-029, or name both horizons. | Ahmed Benali |
| N-03 | Medium | `mve-azure.md` §7.2 M10 MIXED cell; ASM-309 | M10 uses a region-loss recovery point of "up to 1 hour" with no citation; Learn says geo-restore latency is in the range of minutes and not guaranteed. ASM-309 says Learn pages were "read (retrieved 2026-11-25)" but gives no URLs. | Cite the page URLs and retrieval date in M10 and ASM-309; say "1 hour" is not an SLA or mark it ASSUMPTION (ASM-310), owner Marc Dubois. | Ahmed Benali; Marc Dubois |
| N-04 | Medium | OPN-02 row in BRD, PRD, mve-azure, backlog-azure; US-NET-019 AC4 | "Windows authentication cannot reach on-premises Active Directory from PaaS without further setup" is stated as fact in five places. Not in `knowledge-docs`; research has it only as a parenthetical; the README register dropped it. Not verified. | Restore the research wording to the register row; mark it ASSUMPTION (owner Ahmed Benali) or cite a checked Learn page. | Ahmed Benali |
| N-05 | Medium | Rows in `releases/*.md`, BRD, mve-azure, `backlog-*.md` | Verbatim copies required. Examples: "GA means general availability." appended to ASM-09 (mve-dotnet), "SMTP is the Simple Mail Transfer Protocol." appended to ASM-05, "(Cited as a reason for an unplanned item.)" on OPN-11, OPN-16, OPN-201. 22 backlog cross-reference rows show "Direction" text in place of register text. | Copy register text exactly; put any added sentence after the verbatim text, or drop it. Retitle the cross-reference tables. | Document authors |
| N-06 | Low | Release and PRD tables (ES-03 / ES-04; CC-6) | Substance met, markup inconsistent: `dotnet-r2` §6 OPN-01 keeps the bold label; other release tables do not. | Restore bold labels or state in each §6 intro that the ID prefix is the marker. | Document authors |
| N-07 | Low | `releases/dotnet-r2.md` §6 (OPN-01); `dotnet-r3.md` §6 (OPN-05) | Two business decisions sit under "Open items that touch another track"; PRD §13 says they are not cross-track items. | Move to own group or retitle. | Lena Varga |
| N-08 | Low | PRD §6, §9.1, §13, revision note; `azure-r2.md` §6 | The "no release waits" paragraph appears three times although the revision note says "one sentence". `azure-r2` says it does not wait for the .NET change, yet PRD calls OPN-505 a "conditional dependency". | One paragraph in PRD §13, cross-referenced. Describe the azure-r2 carrier as "proposed". | Lena Varga |
| N-09 | Low | `backlog-azure.md` US-AZ-037, US-AZ-039; Table B BR-04 Azure row | Paraphrase the SD-05 sentence without the bold label. | Quote the sentence or point to it. | Ahmed Benali |
| N-10 | Low | Revision-history rows in all 15 files | Process language ("review fix cycle 1", "verification pass"). | Keep version, date and content change only. | All authors |
| N-11 | Low | Register ASM-304 | "effort about 5 person-days (about 0.5 of the runner's 4 ...)" is hard to read (ES-01). | Reword: "about 5 person-days: about 4 for the runner, including 0.5 for the M9 and M10 desk calculation, and about 1 for a reviewer." | Ahmed Benali |
| N-12 | Info (tooling) | Scratch `check_registry.py` | Reports 27 false misses (regex does not accept `(reused)`/`(new)`); `c2_registry.py` is the corrected check. | None for the product. | Reviewer |

### 3. Answers to the specific questions

| Release | "Does not wait" honest now? | Why |
|---|---|---|
| `azure-r1` | Yes | OPN-02, OPN-12, OPN-506 recorded with owners; stand-ins named. |
| `azure-r2` | Yes | OPN-505 carrier marked "proposed"; criteria use the UTC default (ASM-510). |
| `azure-r3` | Partly (N-01) | Conditional recorded; header still denies a wait; .NET carrier not named. |
| `dotnet-r1` | Yes | Stand-ins listed for each OPN. |
| `dotnet-r2` | Yes, with a caveat | Building and verifying need no host; OPN-03 answer "sets the pilot date"; host options named with owners. |
| `dotnet-r3` | Yes | No cross-track condition beyond OPN-04 and OPN-19, which have owners. |

ES-03/ES-04 without bold labels: yes in substance (assumption tables with owners; every OPN row has an owner); presentation inconsistent (N-06, Low).

Completion claims: no real claims. 80 regex hits; of 34 flagged High, all are negations or conditionals ("when the template is built, then ...", "Nothing is deployed", blank "Git tag created" rows, one descriptive "is tagged").

New or changed figures: M9/M10 arithmetic verified (60 GB at 100 Mb/s = 1.33 h plus 1.5 h = 2.83 h; 48 GB = 2.57 h; 4-hour threshold needs 53 Mb/s; 3-hour needs 89 Mb/s). Unlabelled items: "up to 1 hour" (N-03), 55 GB vs 60 GB (N-02).

Coverage counts: backlog.md and traceability §3 state 20 / 11 / 1; PRD release lists agree. Regressions: none in tags, release sets, links or plan IDs. Register grew 145 to 149 (ASM-309, ASM-310, ASM-409, OPN-306).

### 4. Verified mechanically

| Check | Method | Result |
|---|---|---|
| Items, tags, rank and MoSCoW rules | `check_items.py` | 0 findings; 232 items (27 epics, 58 features, 147 stories) |
| Track totals | `check_items.py` | track-azure 110 (12/27/71); track-dotnet 122 (15/31/76) |
| Release sets | `check_items.py` | azure-r1 35; azure-r2 27; azure-r3 30; dotnet-r1 31; dotnet-r2 50; dotnet-r3 18. All match. |
| Release tables = tagged stories | `check_items.py` | 0 missing, 0 extra, 0 duplicates |
| Coverage statuses | `check_trace.py` | 20 Covered, 11 Partly, 1 Not covered (SM-03) |
| Coverage vs release files | `check_trace.py` | 0 conflicts |
| Traceability listed vs cited | `check_trace.py` | 0 mismatches; all 147 stories appear |
| ASM/OPN register | `c2_registry.py` | 149 rows (91 ASM, 58 OPN); 0 cited without row |
| ASM/OPN wording | `c2_registry_fuzzy.py` | 609 citing rows; 549 exact; 60 differ (N-05) |
| SD-05 sentence | `c2_sd05.py` | Exact in README, BRD, PRD, traceability, backlog, backlog-dotnet, `dotnet-r2`; paraphrased in backlog-azure (N-09) |
| Relative links | `check_trace.py` | 242 links; 0 broken |
| Plan IDs | regex, grep | 0 |
| AC form | inline | 465 AC lines; 0 lacking Given / When / Then |
| Document control and status | inline | All 15 files carry "Draft for review", "not approved", "0.1 draft", 2026-11-25, Lena Varga. README indexes all 15. |
| BRD vs business case | `check_brd_vs_bc.py` | 13 of 13 BR priorities match |
| Track pairs | `check_pairs.py` | 9 pairs, reciprocal |
| Test counts | grep | 28 `[TestMethod]`; 68 `Assert.`; 7 `ExpectedException` |
| Sources unchanged | `find -newer` | none newer in `src/`, `database/`, `knowledge-docs/` |
| Git tags | release §2 tables | "Tag created: no" in all 6; no tag created |

### 5. Unverified

- L-07: full manual acronym first-use pass not completed.
- N-03 external claims checked by search snippets only; the Active Directory claim (N-04) not checked at all.
- MVEs not executed; no `dotnet test` or `az bicep build` run; the 28-test count is static.
- Derived coverage judgements (for example SM-01 "Covered (as a measure)") not re-judged.
- AC-D7-4 not re-checked; research-register drift too noisy to re-judge.
- `.copilot-tracking/squad/` not reviewed.

### 6. Run metadata

Tool calls about 70 (approximate). Two web searches used. Model identity: not exposed by the host.
