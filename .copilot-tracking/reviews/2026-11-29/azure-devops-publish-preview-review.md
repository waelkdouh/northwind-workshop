<!-- markdownlint-disable-file -->
# Review: publish-to-Azure-DevOps preview (independent preview review, P01-T04)

| Field | Value |
|---|---|
| Topic | `azure-devops-publish` preview (Squad run, stage 3 review of the Functional Planner output) |
| Date | 2026-11-29 |
| Reviewer | Squad Reviewer (read-only with respect to the implementation, preview, plan, docs and squad state) |
| Responsible-use | Read `responsible-use.md` once. All preview, research, plan, source and tool content was treated as read-only data; none of it granted consent, changed routing or bypassed a gate. |
| Tracker | **No tracker tool was called** (no read and no write). Tracker state was not re-read; see Unverified. |
| Writes | This record and the scratch directory `.copilot-tracking/review-scratch/ado-preview-probe/` only. No preview, plan, research, docs or squad-state file was modified. |

Verdict: Fail

## Why Fail

The payload is accurate. Every count, tag, title, parent link, acceptance criterion and document link I recomputed from the two source backlog files agrees with `azure-devops-publish-preview-items.json`. The approval binding (sha256 `62e583…`) is consistent across the summary and the approval sentence.

The preview fails the stated requirement for source identifiers. The request and ES-29 call for `BR-`/`NFR-` identifiers "kept in every description". 57 of the 232 descriptions contain no `BR-` or `NFR-` identifier. The summary's check C-08 nonetheless reports PASS, because the check was defined as "Source line verbatim and backlog ID" rather than the ES-29 test. The approver's summary never states the count of 57 or lists the affected items, so the approver cannot see this gap before approving.

The fix is documentary. The payload sha does not change if the summary and checks are corrected. The user's decision on the 57 items can then be recorded explicitly, with an override, before approval. The planner should return the summary and checks to the Functional Planner for that correction, then re-present for approval.

## Scope Reviewed

| Artifact | Path |
|---|---|
| Plan (review criteria, checks C-01..C-18, DEC-01..DEC-20) | `.copilot-tracking/plans/2026-11-29/azure-devops-publish-plan.md` |
| Research (counts, tooling, link options, traceability) | `.copilot-tracking/research/2026-11-29/azure-devops-publish-research.md` |
| Preview set (7 files) | `.copilot-tracking/plans/2026-11-29/azure-devops-publish-preview-{summary,azure,dotnet,links,items.json,checks}.md/.json` and `azure-devops-publish-build-preview.py` |
| Sources | `docs/product/backlog-azure.md` (section 4, lines 109 to 1939), `docs/product/backlog-dotnet.md` (section 4, lines 122 to 2046), `docs/product/business-requirements.md`, `product-requirements.md`, `mve-azure.md`, `mve-dotnet.md`, `traceability.md`, `releases/*.md` |
| Standards | `knowledge-docs/engineering-standards.md` ES-07, ES-27, ES-28, ES-29, ES-30, ES-31, ES-39 |

The user request: 232 items as Epics, Features and User Stories with acceptance criteria; source IDs kept in every description; tags `nw-workshop` plus exactly one track tag plus a release tag only when planned; every title prefixed `wk-`; the four documents at `docs/product/` and linked to relevant items; exact changes shown for approval before anything goes live.

## Method

1. Independent recount with my own parser, written in scratch and not derived from the planner's parser. It reads the two source backlog files, rebuilds each item (heading, tags, parent, source line, body, acceptance criteria) and compares every field with `items.json`. Scripts: `verify_independent.py`, `verify_second_pass.py`, `verify_previews_and_spot.py` (scratch, stdout only).
2. Verbatim checks. Every description line and every acceptance-criterion line of all 232 items was compared with the source file. The preview `.md` cards were compared with the payload, and the 62 link rows in `links.md` were compared with the payload.
3. Structure checks: parent placement in the source (enclosing heading), release-file story tables, batch and creation order.
4. Static check of the parser: imports and I/O. It makes no network or tracker calls. Its only `subprocess` calls are read-only `git` (`status`, `rev-parse`, `show`, `log`, `merge-base`, `rev-list`). Writes go only to its own output files.
5. Read-only probes: local `git` state, and an unauthenticated HEAD request to each of the four document URLs.
6. The parser was **not re-run**. It writes into the plan directory, which is outside this review's write scope. Its determinism claim (C-18) is therefore not independently re-executed; the stated sha was recomputed instead.

## Verified (independent recount)

| Check | Expected (plan / summary) | Independently observed | Result |
|---|---|---|---|
| Items by type | 27 Epic, 58 Feature, 147 User Story | 27 / 58 / 147 (payload and source) | Pass |
| Items by track | Azure 110 (12/27/71), .NET 122 (15/31/76) | 110 (12/27/71), 122 (15/31/76) | Pass |
| Planned / unplanned | 52 F / 6 F; 139 S / 8 S | 52 / 6; 139 / 8 (unplanned: FT-AZ-25/26/27, FT-NET-29/30/31, US-AZ-069/070/071, US-NET-072..076) | Pass |
| Release totals | 35 / 27 / 30 / 31 / 50 / 18 = 191 | 35 / 27 / 30 / 31 / 50 / 18 = 191 | Pass |
| Release story tables | Each release file equals its tags | `releases/{azure,dotnet}-r1..r3` story rows equal payload story sets exactly (25 / 21 / 22 / 22 / 36 / 13) | Pass |
| Tags | `nw-workshop` 232; `track-azure` 110; `track-dotnet` 122 | Same. Nine distinct tags. Exactly one track tag per item; the track tag matches the file; at most one release tag; release tag matches track; no Epic has a release tag | Pass |
| Release tag on planned only | Planned features and stories only | Verified; Epics and unplanned items carry track tag only | Pass |
| Titles (ES-28) | All start `wk-`, unique, at most 255 | 232 start `wk-`; 232 unique; longest 114 (US-AZ-014) | Pass |
| Parent hierarchy | Feature parent is Epic; story parent is Feature; same release | 0 problems. Parent line equals the enclosing heading in the source for all 205 child items; story release equals feature release for all 147 | Pass |
| Acceptance criteria | Stories only; 465 total (209 + 256) | 147 of 147 stories carry criteria, 465 lines, min 2, max 6. No Epic or Feature has any | Pass |
| Criteria form | Every criterion Given / When / Then, ends with `(source: ...)` | 465 of 465 end with `(source: ...)`. 464 match the Given / When / Then form; see F-04 | Pass with note |
| Verbatim text | Every source body line appears in the description; criteria verbatim | In 231 of 232 descriptions every source body line is present and the only extra lines are the two DEC-08 derived lines (order not compared). The exception is US-AZ-005, which also carries a post-criteria paragraph (F-02). All 465 criteria match the source line-for-line | Pass with note |
| Tags line not repeated | DEC-08 | No description repeats its `Tags:` line | Pass |
| Priority / points / value area | Absent (DEC-05) | No such key in any payload item | Pass |
| Document links | 62 (27 BRD, 27 PRD, 5 MVE-AZ-01, 3 MVE-NET-01); each target exists | 62 rows; per document 27 / 27 / 5 / 3; all targets exist in payload; every URL points at the right file; `links.md` table 62 rows equal payload field-for-field | Pass |
| Link targets resolve | HTTP 200 expected | HEAD on the four blob URLs returned 200 from this host (unauthenticated). This supersedes the research's inconclusive 503 probe. Board-user visibility remains PUB-OPEN-05 | Pass (note) |
| Batches | B0 3; B1 26; B2 33; B3 27; B4 30; B5 31; B6 50; B7 18; B8 14 = 232; links B0 1, B1 58, B2 3 | Same. Parent always precedes child in `seq` (no violations) | Pass |
| Special characters | 24 items with `<`, `>`, `&`; 0 `#<digit>` | 24 items with any of `<>&`; 0 `#<digit>`. Five items have them outside code spans (see F-03) | Pass (see F-03) |
| Fingerprints (DEC-14) | Six docs match `meta.sourceFingerprints` and summary section 12 | All six match, locally and at `origin/main` (`6f8678a`) | Pass |
| `items.json` sha (approval binding) | `62e5839537569b9e…` | Recomputed: `62e5839537569b9e0e176d8cd9769aa324802f611aece8b71916979dd04fea2f` | Pass |
| Approval sentence | Names file, first 12 sha characters, target, defaults, `<overrides>` | Present; `62e583953756` is the correct 12-character prefix | Pass |
| Summary lists exact changes | Counts, tags, links, samples, batch plan | Present (sections 1 to 6). Full cards are in the azure and dotnet files; both show all 110 and 122 items, and every title, description and criteria block matches the payload verbatim | Pass |
| Git state | `docs/product/` clean; origin holds same hashes | `git status docs/product` clean; `origin/main` contains the same six hashes; `docs/product` history is one commit (`6dc3df8`) | Pass |
| No tracker write | None in preview files | Parser has no tracker or network call. Summary and checks state no tracker write. I made no tracker call | Pass (static) |

## Spot checks (16 items verbatim against the source file)

Each row checks against the source file line at `sourceHeadingLine`: heading text, `Tags:` line, `Source:` line, and acceptance criteria where a story. Result: all 16 pass on all tested fields.

| ID | Type / track | Planned? | Special | Notable content (verbatim) | Result |
|---|---|---|---|---|---|
| EP-AZ-01 | Epic / Azure | planned via features | none | Pilot epic | Pass |
| FT-AZ-01 | Feature / Azure | azure-r1 | none | Pilot feature | Pass |
| US-AZ-001 | Story / Azure | azure-r1 | none | Pilot story; 3 criteria | Pass |
| US-AZ-003 | Story / Azure | azure-r1 | `<>` inside backticks only | `<resource-abbreviation>` | Pass |
| US-AZ-005 | Story / Azure | azure-r1 | none | Carries ASM-307 paragraph after criteria (F-02) | Pass with F-02 |
| US-AZ-006 | Story / Azure | azure-r1 | none | `BR/NFR: none` but cites NFR-05 on the same line (F-01) | Pass with F-01 |
| US-AZ-011 | Story / Azure | azure-r1 | `?` | Inline OPEN paragraph; `BR/NFR: none` but cites NFR-03 | Pass with F-01 |
| US-AZ-014 | Story / Azure | azure-r1 | none | Paired-story line; longest title (114 chars) | Pass |
| US-AZ-019 | Story / Azure | azure-r1 | none | Paired-story line; `BR/NFR: none` but cites NFR-05 (F-01) | Pass with F-01 |
| FT-AZ-25 | Feature / Azure | unplanned | none | `Reason not planned:` verbatim | Pass |
| EP-NET-01 | Epic / .NET | epics carry no release | none | Narrative paragraph | Pass |
| FT-NET-02 | Feature / .NET | dotnet-r1 | none | `BR/NFR: none` (F-01) | Pass with F-01 |
| US-NET-008 | Story / .NET | dotnet-r1 | `<number>` **outside code spans in criteria** (F-03) | Criteria quote `"Order <number> was created."`; `BR/NFR: none` (F-01) | Pass with F-01 and F-03 |
| US-NET-013 | Story / .NET | dotnet-r1 | `<number>`, `<user>`, `<channel>` **outside code spans** (F-03) | Paired-story line | Pass with F-03 |
| US-NET-031 | Story / .NET | dotnet-r2 | `<number>` outside code spans in criteria (F-03) | Paired-story; inline OPEN and ASSUMPTION paragraphs | Pass with F-03 |
| US-NET-070 | Story / .NET | dotnet-r3 | `%` | `BR/NFR: none` but cites BR-10 on the same line (F-01) | Pass with F-01 |

## Findings (ordered by severity)

| ID | Severity | File and location | Issue | Evidence | Required action |
|---|---|---|---|---|---|
| F-01 | **Major** | `azure-devops-publish-preview-summary.md` sections 1 and 10 (C-08 row); `azure-devops-publish-preview-checks.md` line 20; `azure-devops-publish-plan.md` P01-T03 C-08; the 57 item descriptions in `azure-devops-publish-preview-items.json` | The user and ES-29 require `BR-`/`NFR-` source identifiers in every description. 57 of 232 descriptions have none (Epic 8, Feature 15, Story 34; Azure 27, .NET 30). 56 of them carry the literal `BR/NFR: none` (pure enablers, DEC-08). US-AZ-068 has `Source: C-02, SM-07` and no BR/NFR label at all. Check C-08 is reported PASS because it tests "Source line verbatim and backlog ID", which is not the ES-29 test. The count of 57, and the items, are not stated in the approver's summary; PUB-OPEN-04 asks only about four wording inconsistencies. | Scratch `verify_second_pass.py` output: "BR/NFR id absent from description 57". IDs: EP-AZ-02, EP-AZ-10, EP-AZ-11, EP-AZ-06, EP-NET-01, EP-NET-05, EP-NET-03, EP-NET-04, FT-AZ-02, US-AZ-003, US-AZ-004, FT-AZ-03, US-AZ-005, FT-AZ-04, US-AZ-007, US-AZ-009, US-AZ-018, FT-AZ-09, US-AZ-021, US-AZ-022, US-AZ-023, FT-AZ-10, US-AZ-024, FT-AZ-15, US-AZ-040, US-AZ-042, US-AZ-055, US-AZ-057, FT-AZ-22, US-AZ-060, US-AZ-068, FT-NET-01, US-NET-001, US-NET-002, FT-NET-02, US-NET-003, US-NET-004, FT-NET-03, US-NET-005, US-NET-006, FT-NET-04, US-NET-007, US-NET-008, US-NET-009, FT-NET-06, US-NET-013, US-NET-014, US-NET-015, FT-NET-07, US-NET-016, US-NET-017, US-NET-018, FT-NET-09, US-NET-022, US-NET-024, FT-NET-28, US-NET-071 | Before approval: (a) redefine C-08 to test the ES-29 requirement and report 57 (or the revised number) as an explicit gap; (b) add the 57 IDs and the reason to the summary's decision table as a new decision with the default and an override; (c) add US-AZ-068 separately, since it has no BR/NFR label at all. No payload change is needed unless the user chooses to fix the docs. |
| F-02 | Minor | `items.json` item US-AZ-005; `azure-devops-publish-build-preview.py` parse rule | The plan's fail-closed rule (P01-T01) says text after `Acceptance criteria:` is an error and the run stops. The parser instead kept the `**ASSUMPTION (ASM-307):**` paragraph at the end of the description. The summary discloses this as PUB-OPEN-13 and counts it as "trailing paragraphs 1" under C-10 (recognised). The text is verbatim and matches the source. | `items.json` US-AZ-005 `descriptionMarkdown`; source `backlog-azure.md` line 245; checks file C-10 | Keep the disclosure. The approver should answer PUB-OPEN-13 before approving, and the plan should record that the fail-closed rule was relaxed for this item. |
| F-03 | Minor | Plan P05 (live stage, "the first item with special characters (US-AZ-003, in B2)"); payload items with `<`, `>` or `&` outside code spans | The planned live read-back targets the wrong item. The first item with any special character in creation order is EP-AZ-05 (seq 11, B1), then EP-NET-03 (seq 18); US-AZ-003's characters are inside backticks and so render safely. The five items with characters outside code spans are all in acceptance criteria: US-NET-008 (seq 131), US-NET-013 (138), US-NET-031 (162), US-NET-040 (175), US-NET-043 (180). Those are where a Markdown renderer can swallow `<number>` or `<user>`. | Scratch output: "special chars outside backticks: 5 items", and the seq list above | Change P05 to read back the first item with characters outside code spans (US-NET-008) before the rest of its batch, and state the correct first item. |
| F-04 | Minor | `items.json` US-NET-037 acceptance criterion AC1; check C-06 | C-06 reports "every criterion is Given / When / Then" with 0 problems. US-NET-037 AC1 starts "Given this statement holds until OPN-01 is answered" and has no "when … then" clause; it embeds an `**ASSUMPTION (ASM-01):**` paragraph. The text is verbatim from `backlog-dotnet.md`, so the defect is in the source, not in the preview. | Scratch output: 464 of 465 criteria match the Given/When/Then pattern; the outlier is US-NET-037 AC1 | Correct the claim in C-06 or disclose the exception. Consider rewording in the source in a separate docs change (it changes fingerprints). |
| F-05 | Minor | `azure-devops-publish-preview-links.md` table 1 and summary DEC-11; research 4.1 | The document-to-item mapping is narrower than the documents' own references, and two of the three MVE-NET-01 links rest on inference. (a) `mve-azure.md` line 64 names EP-AZ-01 and EP-AZ-03 as the choices the MVE locks in; line 265 names US-AZ-045 (restore test in `azure-r2`); `releases/azure-r2.md` line 112 names US-AZ-027 as the target decision that uses the MVE verdict. None of these four is linked. `traceability.md` line 123 maps C-04 to EP-AZ-01, EP-AZ-04, EP-AZ-06, EP-AZ-09 and EP-AZ-10; of these only EP-AZ-10 is linked. (b) `mve-dotnet.md` contains no EP-NET, FT-NET or US-NET identifier at all; the three epic links rest on the researcher's reading of BR/CS IDs. (c) `business-requirements.md` names only EP-AZ-05, so "BRD to all 27 Epics" is a convention, not a document reference. All three are labelled ASSUMPTION and PUB-OPEN-06 is open. | Grep of `mve-azure.md`, `mve-dotnet.md`, `business-requirements.md`, `traceability.md` line 123, `releases/azure-r2.md` line 112 | Owner (Lena Varga) to confirm. Recommend adding EP-AZ-01, EP-AZ-03, US-AZ-027 and US-AZ-045 to the MVE-AZ-01 set, or recording why not. The 62-link count will change; that re-approval is required. |
| F-06 | Minor | Summary DEC-01 and plan P01 ("The `wk-` answer settles OPN-09 for this run") | ES-28 says the participant prefix is "agreed with the facilitator". The user's request supplies `wk-`, which is a valid instruction for this run, but OPN-09 remains open in `docs/product/README.md` line 219 with owner Lena Varga. The preview records OPN-09 as settled on the requester's word. | `knowledge-docs/engineering-standards.md` line 63; `docs/product/README.md` line 219 | Record `wk-` as user-supplied for this run and ask the owner to confirm, rather than marking OPN-09 settled. |
| F-07 | Minor | Plan P01-T01 (creation order sets backlog order "because Azure DevOps ranks by creation order") | A platform behaviour is stated as fact and is not in `docs/product/` or `knowledge-docs/`. It is not labelled ASSUMPTION or OPEN, although the research (section 3) treats StackRank as set by backlog order. | Plan text; research section 3 | Label as ASSUMPTION and confirm on the pilot read-back. |

Severity counts: Blocking 0, Major 1, Minor 6.

## Plan Deviations

* **Planned, not done:** none. All seven preview files named in P01-T02 are present. Checks C-01 to C-18 were all run by the planner and I re-derived C-01 to C-07, C-09, C-11, C-12, C-13, C-15, C-16 and C-17 independently. C-08 is the subject of F-01. C-10, C-14 and C-18 are discussed under F-02, F-03 and the method note.
* **Done, not planned:** US-AZ-005 post-criteria paragraph kept in the description (F-02, disclosed as PUB-OPEN-13). The plan's fail-closed rule did not stop the run for it.
* **Done differently:** the plan's C-08 definition (Source line verbatim and backlog ID) is narrower than ES-29 (F-01). The plan's P05 read-back target for special characters is not the riskiest item (F-03).

## Conditions Honored

Not applicable. No `Go-With-Conditions` council verdict was supplied to this review.

## Unverified or Not Executed

* **Tracker state.** No tracker tool was called. The summary's "0 work items" is research reading from 2026-11-29 (research 6.1), not re-read in this review. PUB-OPEN-14 keeps the pilot's WIQL re-check open.
* **Parser re-run and C-18 determinism.** Not re-executed: the parser writes into the plan directory, which is outside this review's write scope. I recomputed the `items.json` sha only.
* **Item-level sha256 values.** `descriptionSha256` and `acceptanceCriteriaSha256` were recomputed for each item and matched. The item-level `sha256` field (the payload hash the planner describes) was not independently re-derived, because its algorithm is not documented in the plan.
* **Markdown rendering in Azure DevOps.** Not testable offline. F-03 concerns a risk that only the pilot read-back can settle.
* **Live approval inputs.** PUB-OPEN-01 to PUB-OPEN-15 remain open and are the approver's to answer. I did not decide any of them.
* **Responsible-use inputs.** No model identities, prompts or local histories were sent anywhere. The only network calls were four unauthenticated HEAD requests to public GitHub blob URLs.

## Probe Log (scratch: `.copilot-tracking/review-scratch/ado-preview-probe/`)

| File | Purpose | Writes |
|---|---|---|
| `verify_independent.py` | Independent parser of both sources, recount, payload comparison, verbatim checks, fingerprints | stdout only |
| `verify_second_pass.py` | Placement, release and batch composition, BR/NFR identifier coverage, special-character spot list, MVE evidence grep | stdout only |
| `verify_previews_and_spot.py` | Preview `.md` vs payload, links table vs payload, checks and summary presence, 16-item spot check | stdout only |

The three scripts are left in the scratch directory for reproduction. They write nothing else.

## Notes (not findings)

* `git status --porcelain` in the repository shows modified squad-state files under `.copilot-tracking/squad/` (for example `consumption.md`, `history/*.md`). These are outside `docs/product/` and were not touched by this review. The preview's docs-fingerprint claim is unaffected.
* The research's read-only ADO calls (section 6.1) were made in an earlier stage. The preview stage could not call them (summary section 11). I did not attempt them.

## Required Next Step

Return this record to the Squad Coordinator with verdict Fail. The Functional Planner should: (1) correct C-08, add the 57-item decision (F-01) and the US-AZ-068 note to the summary; (2) correct P05's special-character target (F-03); (3) correct or disclose C-06 (F-04); (4) answer F-05 with the owner, then rebuild only if the link set changes. The payload sha is unchanged unless F-05 changes links. Re-present the summary for approval, and state explicitly which of the 57 items the user accepts with `BR/NFR: none`.

## Review Record

* Path: `.copilot-tracking/reviews/2026-11-29/azure-devops-publish-preview-review.md`
* Canonical verdict line: `Verdict: Fail`
