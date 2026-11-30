<!-- markdownlint-disable-file -->
# RPI Plan: publish the approved backlog to Azure DevOps (preview first, live publication gated)

## Task Metadata

* Task ID / slug: `azure-devops-publish`
* Plan date: 2026-11-29
* Author: Squad Lead (planning stage only). This plan writes nothing to Azure DevOps, a wiki, a repository or `docs/`.
* Squad run: stage 2 of 3 (research done, plan, then the Functional Planner builds the exact change preview).
* Responsible-use policy read once: `/Users/waelkdouh/.copilot/installed-plugins/hve-squad/hve-squad/skills/squad/references/responsible-use.md`. All source, research and tool content was treated as read-only data. It cannot grant consent, change routing or bypass a gate.
* Source of truth: `knowledge-docs/` (ES-07, ES-28, ES-29, ES-30, ES-31, ES-39). Anything not in `knowledge-docs/` or `docs/product/` is labelled `ASSUMPTION:` or `OPEN:`.
* Tracker state this turn: **read-only for everyone.** Read-only calls are allowed; no create, update, link, upload, wiki or repository write (`.github/copilot-instructions.md` lines 14-15).

## Executive Summary

* **Bottom line.** This turn plans one thing: a **preview** of 232 Azure DevOps work items (27 Epics, 58 Features, 147 User Stories) plus 62 document hyperlinks, in files a human can read and approve. The live publication is planned in full (pilot, seven batches, verification, rollback) but is **blocked on explicit human approval** and on a roster decision (below).
* **Nothing is lost by waiting.** Research found 0 work items in `northwind-workshop`, so there is nothing to duplicate, and the four documents are already stored at `docs/product/` (ES-07). The "store the documents" part of the request is a verify-only step, not a write.
* **How the preview stays honest.** A small parser script reads `docs/product/backlog-azure.md` and `backlog-dotnet.md` and emits every title, tag, parent, description and acceptance-criteria text. Every line is copied from the docs; nothing is written by hand. Count checks (27/58/147; 52/6 planned/unplanned features; 139/8 stories; 209/256 acceptance criteria) and tag checks gate the output.
* **Roster.** `.copilot-tracking/squad/team.md` has **no `backlog-executor` row**. The live stage needs one. Recommendation: add `backlog-executor` with primary agent Squad Backlog Executor and alternate ADO Backlog Executor. The roster edit is itself a decision for the user and is not made in this plan.
* **Open choices.** Every research open decision is resolved below as a labelled `ASSUMPTION:` with a recommended default the user can override. The ones that change the work most: link target for the four documents (GitHub blob URL recommended), the parent-link tooling path (decided by a pilot), and whether pairings stay text-only (recommended).

### What You May Not Know

* **The repository is a Git repository with a GitHub origin**, so the brief's "not a Git repository" no longer holds. `git` shows `origin https://github.com/waelkdouh/northwind-workshop.git`, `docs/product/` committed and clean (checked read-only 2026-11-29). The commit that carries the docs is now older than `HEAD` (`8c024ad`); the preview must record the docs' own fingerprints, not `HEAD`.
* **The create tool cannot set a parent and tags in one call.** `create` takes tags and acceptance criteria but no parent; `add_child` sets the parent but takes no tags and no acceptance criteria (research 6.4). A pilot after approval decides which path is used.
* **Twenty-four items contain `<`, `>` or `&`** (for example `<resource-abbreviation>` in US-AZ-003). Markdown or HTML fields can swallow these. The preview lists them. *Corrected after review F-03:* the live stage reads back the first item with any special character in creation order (EP-AZ-05, B1) and the first of the five items with characters outside code spans (US-NET-008, B5; the five are US-NET-008, 013, 031, 040, 043, all in acceptance criteria) before continuing (DEC-09). US-AZ-003's characters are inside backticks and are not the target.
* **Research said the document-to-item mapping is in "section 3"; it is in section 4.1** of the research artifact (section 3 holds the field mapping). This plan uses 4.1.
* **The business case still reads "Approved for discovery. Not yet approved for build."** All six releases are approved (2026-11-26), and publishing a plan is not building (ES-27 forbids deployment, not publishing). Recorded as PUB-ASM-01.

## Phase Checklist

Legend: `[ ]` not started. **Only P01 and P02 run in this turn's stage 3 and the approval wait.** P03 to P08 are planned and **blocked**.

<!-- rpi:phase id=P01 -->
### [ ] P01: Build the exact change preview (Functional Planner, stage 3 of this run)

Goals:
* A human can see every create, tag, parent link and document link before anything exists in Azure DevOps.

Dependencies:
* Research artifact `.copilot-tracking/research/2026-11-29/azure-devops-publish-research.md`; `docs/product/backlog-azure.md`, `docs/product/backlog-dotnet.md` (read-only).

<!-- rpi:task id=P01-T01 -->
#### [ ] P01-T01: Write and run the preview parser (`product-owner`, Functional Planner)

Requirements:
* Write one Python 3 script, standard library only (the machine has Python 3.9.6, so no 3.10-only syntax), at `.copilot-tracking/plans/2026-11-29/azure-devops-publish-build-preview.py`. No network, no tracker call, no write outside `.copilot-tracking/plans/2026-11-29/`. It must be **deterministic**: two runs give byte-identical output (no timestamps inside `items.json`; sorted keys).
* Parse rules (fail closed; any line the rules do not recognise stops the run with the file and line):
  * Scope: lines between `## 4.` and `## 5.` in each track file.
  * Item heading regex: `^(#{3,5}) ((EP|FT|US)-(AZ|NET)-\d+) — (.+?)\s*$`. Level 3 = Epic, 4 = Feature, 5 = User Story (a read-only prototype confirmed 12/27/71 Azure and 15/31/76 .NET on 2026-11-29).
  * Field lines directly after the heading, in this set only: `Tags`, `Type`, `MoSCoW`, `Rank`, `Parent`, `Source`, `Release`, `Paired story (other track)`, `Reason not planned`. All seven required lines must exist for every item (prototype: 232 of 232). Field lines end with two spaces (a Markdown line break); keep them.
  * Body: every following line up to the next line that starts with `#`. For a story, the body is split at the line `Acceptance criteria:`; the lines `* AC<n>. ...` after it are the acceptance criteria. Each criterion is one line in the docs (prototype: no wrapped lines). A trailing `---` is dropped. Anything else after `Acceptance criteria:` is an error.
  * Body text that precedes `Acceptance criteria:` (or that follows the field lines for Epics and Features) is copied **verbatim**, including inline `**OPEN (OPN-nn, owner ...):**` and `**ASSUMPTION (ASM-nn):**` paragraphs and the `(source: ...)` endings.
* Output per item (JSON): `seq`, `batch`, `backlogId`, `track`, `adoType`, `title`, `tags` (list), `parentBacklogId`, `areaPath`, `iterationPath`, `descriptionMarkdown`, `acceptanceCriteriaMarkdown` (stories only, else absent), `sourceFile`, `sourceHeadingLine`, `sha256` of the item payload.
* Creation order (this sets the backlog order, because Azure DevOps ranks by creation order; `ASSUMPTION:` platform behaviour, not stated in `docs/product/` or `knowledge-docs/`, to be confirmed on the pilot read-back, review F-07): epics by epic rank (the integer at the start of the epic's `Rank:` line, Azure then .NET); inside a release batch, features by feature `Rank:`, each feature's stories in file order (build order). Rank order equals release order in both files (backlog.md section 3.4).
* Never computes or invents text. The only text the script adds to a description is the two derived lines defined in DEC-08.

<!-- rpi:task id=P01-T02 -->
#### [ ] P01-T02: Write the preview file set (`product-owner`, Functional Planner)

All files are written to `.copilot-tracking/plans/2026-11-29/`. A human reads the first three; the rest support checks and the live stage.

| # | File | Content (exact) |
|---|---|---|
| 1 | `azure-devops-publish-preview-summary.md` | One page for the approver. (a) What will be created: 232 items by type, track and release; 62 document links; nothing else. (b) The decisions table DEC-01 to DEC-20 with the recommended default and how to override each. (c) The remaining OPEN list. (d) Three sample titles (one per type) and one full sample card. (e) The batch plan with item counts. (f) The approval sentence the user must give (P02). (g) Check results (pass or fail per C-01 to C-18). (h) The tracker state read at preview time (0 items expected). (i) `items.json` sha256 and the docs fingerprints (DEC-14). |
| 2 | `azure-devops-publish-preview-azure.md` | `track-azure`, 110 items. **Table A**: one row per item in creation order: seq, backlog ID, ADO type, exact title, exact tags, parent backlog ID, batch, acceptance-criteria count. **Section B**: one card per item in the same order with the exact description and, for stories, the exact acceptance-criteria text, each in a fenced block so the rendering of Markdown does not change what the reader sees. |
| 3 | `azure-devops-publish-preview-dotnet.md` | Same layout for `track-dotnet`, 122 items. |
| 4 | `azure-devops-publish-preview-links.md` | Table of the 62 document hyperlinks (DEC-10, DEC-11): document, target backlog ID, URL, batch. A second table, **marked "not applied unless approved"**, listing the optional Related links for pairings (DEC-12) so the user sees their size before choosing. |
| 5 | `azure-devops-publish-preview-items.json` | The canonical payload the live stage reads. Same content as files 2 and 3. Its sha256 is the approval binding. |
| 6 | `azure-devops-publish-preview-checks.md` | Full check output (C-01 to C-18), the special-character register (24 items), the `Source:` format variants (31 Azure items without the `BR/NFR:` label) and the 4 `BR/NFR: none` items that also cite an NFR or BR (US-AZ-006, US-AZ-011, US-AZ-019, US-NET-070), all shown verbatim and flagged "published as written". |
| 7 | `azure-devops-publish-build-preview.py` | The parser (P01-T01). |

Requirements:
* The preview text is **the exact payload**. If the preview says it, the live stage sends it; if the preview does not say it, the live stage does not send it.
* No ADO work item ID appears (none exists yet). Parents are shown by backlog ID.

<!-- rpi:task id=P01-T03 -->
#### [ ] P01-T03: Run the checks C-01 to C-18 and record them (`product-owner`)

Each check passes or the preview is not offered for approval. Results go into the summary and the checks file.

| ID | Check | Expected |
|---|---|---|
| C-01 | Item counts | 27 Epics, 58 Features, 147 Stories = 232. Azure 12/27/71 = 110; .NET 15/31/76 = 122 (research 2.2; `backlog.md` section 5.3) |
| C-02 | Planned versus unplanned | Features 52 planned, 6 unplanned (FT-AZ-25, 26, 27; FT-NET-29, 30, 31); stories 139 planned, 8 unplanned (US-AZ-069, 070, 071; US-NET-072 to 076) |
| C-03 | Tags exactly as in the `Tags:` line | `nw-workshop; track-<x>` for all 27 Epics and all 14 unplanned items; plus one release tag for the 191 planned features and stories. Tag totals: `nw-workshop` 232, `track-azure` 110, `track-dotnet` 122; release tags 35 / 27 / 30 (`azure-r1..3`) and 31 / 50 / 18 (`dotnet-r1..3`) = 191 (ES-30, ES-31, ES-39) |
| C-04 | Tag rules | Exactly one track tag per item; release tag matches the track; at most one release tag; no Epic has a release tag; no `track-power-platform`; 9 distinct tags |
| C-05 | Parent integrity | Every Feature's `Parent:` is an Epic in the same file; every Story's is a Feature; the `Parent:` value equals the heading it sits under; every Story's release equals its Feature's |
| C-06 | Acceptance criteria | Every Story has at least 2 criteria; totals 209 (Azure) and 256 (.NET) = 465; no Epic or Feature has any; every criterion ends with `(source: ...)`; 464 of 465 are strict Given / when / then and exactly one is a verbatim exception, US-NET-037 AC1 (its Given clause embeds an ASSUMPTION and an OPEN paragraph and its "When ... then ..." follows a full stop; published as written, review F-04) |
| C-07 | Title rule (ES-28) | All 232 titles start with `wk-` then the backlog ID; all unique; longest 114 characters (US-AZ-014); all at most 255 |
| C-08a | Backlog ID and Source line in every description | Every description holds the item's `Source:` line verbatim, and the backlog ID (what the original C-08 tested) |
| C-08b | BR-/NFR- identifier in every description (user requirement; ES-29) | Every one of the 232 descriptions holds at least one `BR-` or `NFR-` identifier. Reported with the exact count that pass and the items that do not; if any do not, the status is `FLAGGED - needs user decision`, never PASS (added after review F-01; 175 pass, 57 do not; decision DEC-21) |
| C-09 | Verbatim round trip | Every non-blank line of every description and criteria block exists in the source file; every body line of every source item appears in the payload (no loss, no addition other than the two DEC-08 lines) |
| C-10 | Fail-closed parse | Zero unrecognised lines |
| C-11 | Pairing | 62 stories carry the `Paired story (other track):` line (27 Azure, 35 .NET), verbatim in the description |
| C-12 | `Reason not planned` | Present on exactly FT-AZ-25, 26, 27 and copied verbatim |
| C-13 | Priority, points, value area | Not present in any payload (DEC-05) |
| C-14 | Special characters | Register of items with `<`, `>`, `&` outside backticks; 0 occurrences of `#<digits>` (a prototype found 0, and ADO would turn `#123` into a work-item link) |
| C-15 | Batches | Pilot 3; epics 27 (incl. the pilot epic); `azure-r1` 35; `azure-r2` 27; `azure-r3` 30; `dotnet-r1` 31; `dotnet-r2` 50; `dotnet-r3` 18; unplanned 14; sum 232 |
| C-16 | Document links | 62 links; every target backlog ID exists; every source file exists in `docs/product/` (DEC-10) |
| C-17 | Docs fingerprint and Git state (read-only) | sha256 of `business-requirements.md`, `product-requirements.md`, `mve-azure.md`, `mve-dotnet.md`, `backlog-azure.md`, `backlog-dotnet.md`; `git status --porcelain docs/product` empty; `git ls-remote origin refs/heads/main` returns a commit that contains the same file hashes (or a note that it does not) |
| C-18 | Determinism | Parser run twice gives identical `items.json` (same sha256) |

<!-- rpi:task id=P01-T04 -->
#### [ ] P01-T04: Independent preview review (`tester`, Squad Reviewer)

Requirements:
* Read-only. Output: `.copilot-tracking/reviews/2026-11-29/azure-devops-publish-preview-review.md`.
* Recompute counts without the parser: for example `grep -c '^##### US-'`, `grep -c '^#### FT-'`, `grep -c '^### EP-'` per file, and tag counts. Compare 12 items by eye against the source (the pilot chain EP-AZ-01, FT-AZ-01, US-AZ-001; EP-AZ-05 (first special character in creation order) and US-NET-008 and US-NET-013 (characters outside code spans) for special characters (corrected, review F-03); FT-AZ-25 for `Reason not planned`; one story with a paired line; one with an inline OPEN paragraph; one `BR/NFR: none`).
* Verdict `ready-to-approve` or findings with severity. Critical or High findings go back to the Functional Planner; at most two cycles, then escalate to the user.

<!-- rpi:phase id=P02 -->
### [ ] P02: Human approval gate (the user; recorded by the Scribe) — **WAIT HERE**

Goals:
* The user sees the exact changes and decides. Nothing live happens before this.

Requirements:
* The coordinator presents the summary file and the file paths. The user answers the OPEN items (or accepts the defaults) and gives one explicit approval sentence naming the preview hash, for example: "Approve publishing `azure-devops-publish-preview-items.json` (sha256 `<first 12 characters>`) to waelconsulting / northwind-workshop, with the defaults in DEC-01 to DEC-20 and DEC-21 option `<A, B or C>`, except: `<overrides>`." (DEC-21 added after review F-01; options B and C rebuild the payload and change the hash.)
* The Scribe records the decision and the hash in the decisions log. Approval **expires** if `items.json` or any of the six fingerprinted documents changes (DEC-14); the preview is rebuilt and approved again.
* Approver: the requesting user. `OPEN (PUB-OPEN-01):` does Lena Varga (owns the product backlog, `business-case.md` line 134) also have to sign off, or does the requesting user's approval suffice?

Dependencies: P01 complete with all checks passing and the independent review `ready-to-approve`.

<!-- rpi:phase id=P03 -->
### [ ] P03: Roster decision — add `backlog-executor` (coordinator proposes, user decides) — **BLOCKED on P02**

* The roster in `.copilot-tracking/squad/team.md` has no `backlog-executor` row (rows present: researcher, lead, developer, tester, analyst, designer, product-owner, technical-writer, experimenter, data-scientist, intake-validator, scribe). The `product-owner` row says the live-tracker write belongs to `backlog-executor`, which the coordinator offers to add.
* **Answer: yes, the roster needs it added** before P04. Proposed row: Role `backlog-executor`; primary Squad Backlog Executor; alternate ADO Backlog Executor (applies one dispatched operation set in one confirmed Azure DevOps project); invocation `runSubagent / task`; model tier `default`; Deliverable Root `.copilot-tracking/changes/` (the live-stage change record). Squad Backlog Executor writes only behind the Impactful-Action Gate and defaults to a read-only preview.
* This plan does not edit `team.md`. The Scribe writes the row only after the user agrees.

<!-- rpi:phase id=P04 -->
### [ ] P04: Pilot — three work items and one link — **BLOCKED on P02 and P03**

Owner: `backlog-executor`. Re-read the tool schemas through the tool search first; do not guess arguments (research 6.4).

1. Pre-flight (read-only): WIQL over the project returns 0 items (re-check; state may have changed); `items.json` sha256 equals the approved hash; the six document fingerprints are unchanged; `core_list_projects` shows `northwind-workshop`; the process still shows Agile types.
2. Create the pilot chain exactly as in `items.json`: **EP-AZ-01**, then **FT-AZ-01**, then **US-AZ-001** (no special characters, 3 criteria, Enabler, Must). These three are part of the 232 and are not throwaway; the ID map records them.
3. Decide the tooling path on this chain (DEC-13): **Path A** `create` with all fields, then a parent link with `wit_work_item_link_write`, if that tool accepts a parent link type; otherwise **Path B** `add_child`, then `update` for tags and acceptance criteria. If neither works, stop and report; do not switch to another credential path such as the `az boards` command line without a new approval (`OPEN`, PUB-OPEN-07).
4. Add the one document link BRD to EP-AZ-01 (DEC-10).
5. Read back all four objects and verify: exact title; tags equal to the preview; description renders as Markdown (or use the HTML fallback, DEC-09); acceptance criteria field populated on the story only; parent chain Epic > Feature > Story; state `New`; area and iteration as planned; Priority, Story Points and Value Area empty; the item shows on the team backlog (the Epics level is hidden for the team, research 6.3); the hyperlink opens.
6. **Stop.** Report to the user with the read-back. Continue only on a "proceed" from the user. If anything differs from the preview, stop and propose a rollback (P08) or a preview correction, never an ad hoc fix.

<!-- rpi:phase id=P05 -->
### [ ] P05: Live batches, release by release — **BLOCKED on P04 "proceed"**

Owner: `backlog-executor`. Order of batches, each parent-first, each followed by the batch check (P06) before the next starts. Counts come from C-15.

| Batch | Content | Items | Document links in the batch |
|---|---|---|---|
| B0 | Pilot (P04): EP-AZ-01, FT-AZ-01, US-AZ-001 | 3 | BRD to EP-AZ-01 |
| B1 | Remaining 26 Epics, Azure then .NET, in epic rank order | 26 | BRD and PRD to all 27 Epics (53 more), MVE-AZ-01 to EP-AZ-10 and EP-AZ-11, MVE-NET-01 to EP-NET-01, EP-NET-05, EP-NET-07 |
| B2 | `azure-r1` Features and Stories (35 items, less the 2 already created) | 33 | MVE-AZ-01 to FT-AZ-09, US-AZ-021, US-AZ-022 |
| B3 | `azure-r2` | 27 | none |
| B4 | `azure-r3` | 30 | none |
| B5 | `dotnet-r1` | 31 | none |
| B6 | `dotnet-r2` | 50 | none |
| B7 | `dotnet-r3` | 18 | none |
| B8 | Unplanned items (track tag only), both tracks | 14 | none |

Check: 3 + 26 + 33 + 27 + 30 + 31 + 50 + 18 + 14 = 232; 1 + 53 + 5 + 3 = 62 document links. (The 62 is 27 + 27 + 5 + 3.)

* **Special-character read-backs (corrected, review F-03):** the **first item with any special character in creation order, EP-AZ-05 (B1)**, is created and read back before the rest of B1; the first item with characters outside code spans, **US-NET-008 (B5)**, is created and read back before the rest of B5 (the five such items are US-NET-008, 013, 031, 040, 043, all in acceptance criteria) (DEC-09). US-AZ-003 is not the target: its characters are inside backticks.
* One create at a time per parent in creation order. Stop on the first error. **Never retry a create blindly**: after any timeout or error, run the duplicate check (DEC-15) before the next attempt.
* After every successful create the executor appends to the ID map (`.copilot-tracking/changes/2026-11-29/azure-devops-publish-idmap.json`: backlog ID, ADO ID, rev, batch). The map is the resume point and the rollback list. It lives outside Azure DevOps.
* Pause rule (DEC-16): the approval in P02 covers all batches; the executor continues from batch to batch only while the batch check passes, and **always pauses for the user after B0 and after B1**. The user may ask for a pause after every batch instead.
* Optional pairing links (DEC-12) are **not** created unless the user chose them in P02; if chosen they form batch B9 after B8.

<!-- rpi:phase id=P06 -->
### [ ] P06: Verification after each batch and at the end — **BLOCKED on P05**

Owner: `backlog-executor` (reads) with `tester` for the final read-only review.

* Per batch (read-only WIQL and `wit_work_item` reads): cumulative count of items with tag `nw-workshop` equals the expected total; no title appears twice; every created item's title, tags and parent equal the payload (compare sha256 of the description and criteria text to `items.json`); every child has exactly one parent link and it is the expected one; no item is in a state other than `New`; no `Priority`, `StoryPoints`, `ValueArea` set.
* Final: 232 items; 27 / 58 / 147 by type; Azure 110 and .NET 122 by `track-` tag; release tag counts 35 / 27 / 30 / 31 / 50 / 18; 14 items with a track tag only plus 27 Epics; 0 items without the `wk-` title prefix; 0 orphans (every Feature under an Epic, every Story under a Feature); 62 document hyperlinks present and the targets open; the project has no item that is not in the ID map.
* Output: `.copilot-tracking/changes/2026-11-29/azure-devops-publish-changes.md` (what was created, ID map reference, check results, deviations). Reviewer verdict in `.copilot-tracking/reviews/2026-11-29/azure-devops-publish-live-review.md`.

<!-- rpi:phase id=P07 -->
### [ ] P07: Optional pairing links and document-drift follow-up — **BLOCKED and optional**

* Only if the user chose Related links (DEC-12): add them after B8, one link operation each.
* Separate from this plan: the approved docs still say "no Git repository" and "tags local only" while the repository exists and the tags are on the remote (research 4.2, R10). Fixing that is a documentation change for the product owner (`OPEN`, PUB-OPEN-10); this run does not edit approved documents.

<!-- rpi:phase id=P08 -->
### [ ] P08: Rollback (contingent, only on a user instruction)

* **Soft rollback (default):** set `System.State` to `Removed` for the items in the ID map, children first (Stories, then Features, then Epics). Items stay recoverable. Select by the ID map and by WIQL `System.Tags CONTAINS 'nw-workshop'` and `System.Title CONTAINS 'wk-'`, and show the user the list before acting.
* **Hard delete (permanent):** not planned. It needs its own explicit approval naming the items, because it cannot be undone.
* A partial batch is **not** repaired by rolling the whole thing back. Resume from the ID map, create only what is missing, then re-run the batch check.
* Hyperlinks are removed with the item. No wiki, repository or attachment is touched by this plan, so there is nothing to undo there.

## User Decisions and Requirements

### Confirmed User Direction (from the request)

* Publish the approved releases to org `waelconsulting`, project `northwind-workshop`, as Epics, Features and User Stories with acceptance criteria; keep source identifiers in each description (ES-29).
* Store the business requirements, product requirements and experiment designs at `docs/product/` (ES-07) and link them to the relevant items.
* Tag every item `nw-workshop`, its track tag (ES-30) and, when planned in a release, its release tag (ES-31, ES-39). Every title starts with `wk-` (ES-28).
* Show the exact changes and **wait for approval** before anything is made live.

### Resolved Decisions (each is an `ASSUMPTION:` with a recommended default the user can override)

Owner for business choices: Lena Varga (owns the product backlog) unless stated; technical access: Ahmed Benali (IT Manager); both per `business-case.md` lines 134-136.

| ID | Decision | `ASSUMPTION:` recommended default | What the user can change | Evidence |
|---|---|---|---|---|
| DEC-01 | Title format | `wk-<BACKLOG-ID> — <title>`, for example `wk-US-AZ-001 — Define the subscription and resource-group layout for ` + backtick `tst` + ` and ` + backtick `prd`. The prefix is on **Epics, Features and Stories alike**. The em dash and the backticks stay as in the docs; no characters are stripped. Longest title 114 characters. | Use `wk-` plus a plain hyphen separator, strip backticks, or drop the backlog ID (not recommended: the ID is what the duplicate check searches) | ES-28; `backlog.md` section 4 (ID in title); research R3, Q3. `wk-` is user-supplied for this run (`ASSUMPTION:` acceptable until confirmed). **OPN-09 is NOT closed** (review F-06): ES-28 expects the prefix to be agreed with the facilitator and the docs keep OPN-09 open, owner Lena Varga; the tool choice (Azure DevOps) came from the user. |
| DEC-02 | Scope | **All 232 items.** Unplanned items (6 Features, 8 Stories) and all 27 Epics carry the track tag only. | Publish only the 52 planned Features and 139 Stories (plus Epics that they need). Then 14 items and some Epic children are left out | ES-31 ("items not yet planned carry only the track tag"); user text "if planned in a release"; research Q7 |
| DEC-03 | Work item types (Agile) | Epic to Epic, Feature to Feature, Story to **User Story**. The backlog's `Type: Enabler` or `Type: Feature` is **not** the work item type; it stays in the description. State `New`. | Another process (Scrum uses Product Backlog Item, CMMI Requirement; research 6.2). The pilot re-checks | `backlog.md` section 4 (level mapping `needs_review`); research 6.2 (Agile inferred, PBI type absent). `OPEN (PUB-OPEN-02, owner Ahmed Benali / org admin):` confirm the process name in Project settings |
| DEC-04 | Tags | Exactly the `Tags:` line of each item, written as `nw-workshop; track-azure; azure-r1` (semicolon list). Nothing added, nothing renamed. `wk-` is **not** a tag; it is the title prefix. Nine distinct tags. | Add a `wk` tag | ES-30, ES-31, ES-39; research R5. `OPEN (PUB-OPEN-03, owner project admin):` can the publishing identity create new tags? Pilot shows it |
| DEC-05 | Priority, Story Points, Effort, Business Value, Value Area | **Left empty.** The docs define no mapping to these fields, and no estimates exist. MoSCoW, Rank and `Type:` stay in the description. | Map Must / Should / Could to Priority 1 / 2 / 3 and Enabler / Feature to Value Area Architectural / Business. This is a choice, not in the docs | `backlog.md` section 4 (MoSCoW, Rank, Type go in the description unless a validated native field exists); research section 3, Q4 |
| DEC-06 | Area and iteration | Area `northwind-workshop` set explicitly. Iteration **not set** (system default). No release iterations or sprints are created. | Use `northwind-workshop\Iteration 1` for all items, or one path per release | Research 6.1 (team default area `northwind-workshop`, iteration `Iteration 1`), R6, Q5. The pilot confirms that items appear on the team backlog |
| DEC-07 | Acceptance criteria | Into `Microsoft.VSTS.Common.AcceptanceCriteria` for **User Stories only**, as the `* AC<n>.` lines verbatim. They are **not** repeated in the description. Epics and Features have none in the docs and get none. | Also repeat them in the description | Research section 3 (field exists on User Story only) and C-06 |
| DEC-08 | Description composition | Built only from the docs, in this order: (1) `Backlog ID: <ID>`; (2) `Backlog source: docs/product/backlog-<track>.md, heading <ID>` (these two lines are derived from the heading and file name; the only text the script adds); (3) the field lines `Type`, `MoSCoW`, `Rank`, `Parent`, `Source`, `Release`, `Paired story (other track)`, `Reason not planned`, as written; (4) the body text as written: Epic paragraph, story sentence, inline OPEN and ASSUMPTION paragraphs. The `Tags:` line is not repeated (it is the tag field). `BR/NFR: none` stays as written. Feature descriptions have no prose in the docs (57 of 58) and get none. | Drop line (2); put MoSCoW in the title instead; reword the 31 Azure `Source:` lines that lack the `BR/NFR:` label (needs a docs change first) | ES-29; `backlog.md` section 4 (description list); research section 3, R12, R11. `OPEN (PUB-OPEN-04, owner Lena Varga):` does `BR/NFR: none` plus CS-, ES-, C- IDs satisfy ES-29 for the pure-enabler items (4 Epics, 8 Features, 19 Stories per track)? Publish as written, or fix the docs first |
| DEC-09 | Format of Description and Acceptance Criteria | Markdown (`format: Markdown`). If the pilot read-back shows it is not rendered or is rejected, use a deterministic HTML rendering (paragraphs, bullet list, code spans, bold, HTML-escaped `<`, `>`, `&`), rebuilt into `items.json`, and ask for approval again because the payload changes. | HTML from the start | Research R4, Q10 |
| DEC-10 | Link target for the four documents | **GitHub blob URL as a Hyperlink relation**: `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/<file>.md`. Nothing is stored, copied or pushed: the four files are **already at `docs/product/`** (ES-07), committed, with `docs/product/` clean. One URL form (`main`) for all 62 links, so the link shows the current document. See the option table below. | B ADO repo file, C ADO wiki, D attachment, E text only; or tag-pinned URLs (`blob/product/<release-tag>/...`) to show the approved snapshot | ES-07; research 4.2. `OPEN (PUB-OPEN-05, owner Ahmed Benali for access, Lena Varga for choice):` can the people who use the board read the GitHub repository? Curl returned HTTP 503 (inconclusive). The plan's read-only check uses `github-mcp-server get_file_contents` for the four files at `main`, which proves existence, not visibility for other users |
| DEC-11 | Document-to-item links | Hyperlink relations: **BRD and PRD to all 27 Epics** (54 links); **MVE-AZ-01 to EP-AZ-10, EP-AZ-11, FT-AZ-09, US-AZ-021, US-AZ-022** (5); **MVE-NET-01 to EP-NET-01, EP-NET-05, EP-NET-07** (3). Total **62**. No MVE work item and no release tag on a link (an MVE is not a backlog item). | Link BRD and PRD to Features of a release; link MVE-AZ-01 also to FT-AZ-10 (research text names "EP-AZ-11 / FT-AZ-10") or to all 35 `azure-r1` items; fewer links | Research 4.1 (the researcher's reading, `ASSUMPTION`); `mve-azure.md`, `mve-dotnet.md`. `OPEN (PUB-OPEN-06, owner Lena Varga):` confirm this mapping |
| DEC-12 | Pairings (PAIR-01..09) | **Text only**, in the description (the `Paired story (other track)` line, verbatim). No Related links, no work items for OPEN items. If the user opts in, up to 62 Related links are added after all items exist (P07). | Add Related links | ES-30 (split rule; the link between halves is an OPEN item, not a condition); research 5, Q8 |
| DEC-13 | Tooling path | Parents first: Epics, then Features, then Stories. **Path A (preferred): `wit_work_item_write` `create` with title, tags, description, area, acceptance criteria, then a parent link with `wit_work_item_link_write`** (205 parent links). **Path B (fallback): `add_child` for Features and Stories, then `update` for tags and criteria.** The pilot decides which path works; the choice and the schemas read are recorded in the change record. Document links use `wit_work_item_link_write` `link` with `linkType: hyperlink`. Writes: about 499 on Path A (232 creates, 205 parent links, 62 hyperlinks); about 380 on Path B if `add_child` accepts several children per call (27 + 27 + 58 + 205 + 62). Reads for checks are extra. | Any other tool the executor finds that does the same | Research 6.4 and R1. `OPEN (PUB-OPEN-07, owner Squad Backlog Executor, tested in P04):` does `link` accept a parent link type? The schema says "defaults to related and supports hyperlink" only |
| DEC-14 | Approval binding | The approval names the sha256 of `items.json`. The six fingerprinted documents (four requested documents plus the two backlog files) must be unchanged at P04 and before every batch. A change voids the approval. | Approve per batch | Impactful-Action Gate; research R13 |
| DEC-15 | Duplicate prevention | The project has 0 items today. Before the pilot and before each batch: WIQL `System.Tags CONTAINS 'nw-workshop'` count equals the expected cumulative total, and for each parent about to be created, a title search for `wk-<ID>` returns 0. After any error or timeout: search by the backlog ID in the title before retrying. The ID map prevents re-creating an item it already holds. | None | Research R2 |
| DEC-16 | Batching and pauses | Release by release (table in P05), pilot first, then Epics, with pauses after B0 and B1. | One pause per batch; or one batch for everything after the pilot (not recommended) | Research R1, Q12 |
| DEC-17 | Release identification | Tags only. No iteration paths, no Release field, no milestone (milestones are a GitHub and Jira element in ES-39). | Add iteration paths per release | `backlog.md` section 4; ES-39; research R6 |
| DEC-18 | Epics board | Epics are created even though the team's Epics level is hidden. Making them visible is a team setting for an admin; this plan does not change team settings. | Admin enables it | Research 6.3, R7 |
| DEC-19 | Item state and assignment | State `New`; no assignee; no dates; no comments. | None | Not in the docs |
| DEC-20 | Names of people in descriptions | The docs name five stakeholders as OPEN-item owners (Lena Varga, Ahmed Benali, Marc Dubois, Julien Moreau, Pieter Janssens; fictitious per `engineering-standards.md`). They are published as written in a private project. | Redact owner names (a docs change first) | Research R15 |
| DEC-21 | BR-/NFR- identifiers in the 57 descriptions that have none (added after review F-01; check C-08b, FLAGGED) | **Option A (`ASSUMPTION:`, recommended default):** publish the 57 as written; each carries the backlog ID and the verbatim `Source:` line with C-, CS-, ES-, SM- identifiers (the docs define `BR/NFR: none` for a pure enabler, `backlog.md` section 4, ASM-13). | **B:** hold the 57 back until Lena Varga maps them to BR-/NFR-. **C:** add a labelled `ASSUMPTION:` line (for example derived from the parent Feature or Epic `Source:`) only where the docs justify it (an ancestor cites a BR-/NFR- for 12 of the 57; none for 45). B and C rebuild the payload and need a new approval. No BR-/NFR- link is invented. | ES-29; `backlog.md` section 4; ASM-13; review F-01 |

#### Link-target options (DEC-10), with what each needs

| Option | Result for the user | What it needs | Writes outside the tracker? | Verdict |
|---|---|---|---|---|
| A. GitHub blob URL (hyperlink) | Clickable link to `docs/product/<file>.md` at `main` | The GitHub repo is readable by board users; the files are pushed (read-only check C-17) | No | **Recommended** |
| B. ADO repo file URL | Link inside Azure DevOps | The docs pushed to the ADO repo `northwind-workshop` (currently empty, size 0); a push is a separate write and approval | Yes (push) | Not now |
| C. ADO project wiki page | Page inside the project | Wiki pages created (`wiki_upsert_page`), separate approval; the wiki is empty | Yes (wiki write) | Not now |
| D. Attachment | A copy on each item | `wit_work_item_attachment_upload` and `..._attachment_link`; the copy drifts from `docs/product/` | Yes (attachments) | Fallback only |
| E. Plain text path | Not clickable | Nothing | No | Last resort |

### Planning Decisions and Feedback

| Group | Item | Status | Owner | Planning impact |
|---|---|---|---|---|
| D-A | DEC-01 to DEC-20 above | proposed (all `ASSUMPTION:`) | Lena Varga / requesting user | Locked at P02; any override rebuilds the preview |
| D-B | Parser plus reviewed output instead of hand-authored preview | confirmed (planner) | agent | Guarantees "no invented content" and repeatability |
| D-C | Add `backlog-executor` to the roster | input requested | User, via coordinator | Blocks P04 |
| D-D | Single approval for all batches, pauses after B0 and B1 | proposed | Requesting user | P02, P05 |

## Remaining OPEN Items (carried to the approval)

| ID | Question | Owner |
|---|---|---|
| PUB-OPEN-01 | Is the requesting user's approval enough, or does Lena Varga also sign off? | Requesting user |
| PUB-OPEN-02 | Process of `northwind-workshop` is Agile (inferred): confirm in Project settings | Ahmed Benali / org admin |
| PUB-OPEN-03 | Can the publishing identity create tags and write to the project? (shown by the pilot) | Project admin |
| PUB-OPEN-04 | `BR/NFR: none` plus CS-, ES-, C- IDs: acceptable for ES-29? Publish the four wording inconsistencies (US-AZ-006, US-AZ-011, US-AZ-019, US-NET-070) as written? | Lena Varga |
| PUB-OPEN-05 | Is the GitHub repository readable by the people who use the board? | Ahmed Benali |
| PUB-OPEN-06 | Confirm the document-to-item mapping in DEC-11 (62 links) | Lena Varga |
| PUB-OPEN-07 | Does `wit_work_item_link_write` accept a parent link type (Path A), or is Path B needed? Does Markdown render in the Description and Acceptance Criteria fields? (both settled by the pilot) | Squad Backlog Executor |
| PUB-OPEN-08 | Do Related links for pairings (up to 62) get added? Default no | Lena Varga |
| PUB-OPEN-09 | Area and iteration: accept DEC-06? | Lena Varga |
| PUB-OPEN-10 | Reconcile the approved docs ("no Git repository", "tags local only") with the actual repository and remote; update OPN-09 with the answer (tool Azure DevOps, prefix `wk-`) | Lena Varga |
| PUB-OPEN-11 | Epics board is hidden for the team: enable? (cosmetic) | Project admin |
| PUB-OPEN-12 | Confirm that Lena Varga means the four conventions in `backlog.md` sections 3.1 to 3.4 when the request says "CC-1..CC-4" (research 2.1 note) | Lena Varga |
| PUB-OPEN-16 | Decision before approval (review F-01): 57 of 232 descriptions hold no BR-/NFR- identifier. Choose DEC-21 option A, B or C. | Requesting user; Lena Varga for the mapping |
| PUB-OPEN-17 | OPN-09 is NOT closed (review F-06): confirm the prefix `wk-` with the facilitator (ES-28) and record the answer against OPN-09. | Lena Varga / facilitator |

Existing OPEN items of the backlog (OPN-01 to OPN-19, OPN-201 and others) are not resolved here; they travel inside the descriptions as written.

## Risks and Gates

### Gates

| Gate | Where | Rule |
|---|---|---|
| G1 Impactful-Action (preview approval) | P02 | No write to Azure DevOps before the user's explicit approval of the exact `items.json`. This turn: read-only. |
| G2 Roster | P03 | The live stage needs the `backlog-executor` role in `team.md`; the user decides. |
| G3 Pilot | P04 | Stop after three items and one link; the user says "proceed". |
| G4 Batch | P05, P06 | Continue only while the batch check passes; stop on any difference. |
| G5 Hard delete | P08 | Separate explicit approval. |
| Council | not required | The action is a gated tracker write of documented, approved content. Re-evaluate if cost, security or data scope changes. |

### Risks

| Priority | Risk | Mitigation | Owner |
|---|---|---|---|
| H | A half-built hierarchy after a failure (about 500 writes) | Parent-first, batches, ID map, stop on first error, resume rule (P05, P08) | Squad Backlog Executor |
| H | Duplicates after a retry (no unique key on titles) | DEC-15; never retry blindly | Squad Backlog Executor |
| M | Parent link not available through the tool (Path A) | Path B; stop and ask if neither works (PUB-OPEN-07) | Squad Backlog Executor |
| M | Markdown or HTML characters change the text (24 items with `<`, `>`, `&`) | C-14 register; read back EP-AZ-05 (B1) and US-NET-008 (B5) first (corrected, F-03); HTML fallback with re-approval | Functional Planner / executor |
| M | Docs change after approval | Fingerprints (DEC-14); approval voided | Coordinator |
| M | Link target not readable by board users | Check with Ahmed Benali; fallback B to D (DEC-10) | Ahmed Benali |
| M | Invented or lost text in the preview | Parser, C-09, independent review (P01-T04) | Squad Reviewer |
| L | Stack order differs from rank | Create in rank order; read-back checks the order of the first batch | Squad Backlog Executor |
| L | Epics board hidden; owner names published | DEC-18, DEC-20 | Project admin / Lena Varga |
| L | Business case "not yet approved for build" | PUB-ASM-01: publishing is not building; stated in the summary | Lena Varga |

`PUB-ASM-01 (ASSUMPTION):` publishing the approved releases to a tracker is allowed. The product docs approve the releases (2026-11-26) and `README.md` line 97 says publishing "needs its own approval", which this run asks for. Owner: Lena Varga.

## Traceability: request to plan

| Request part | Plan step | Standard |
|---|---|---|
| Publish approved releases to org `waelconsulting`, project `northwind-workshop` | P01 (preview), P04 to P05 (blocked live stage), DEC-02, DEC-03 | ES-31, ES-39 |
| As Epics, Features and User Stories | DEC-03, C-01, C-05, P05 | ES-30 |
| With acceptance criteria | DEC-07, C-06, P04 step 5 | ES-29 (source IDs), research section 3 |
| Keep source identifiers in each description | DEC-08, C-08a (PASS), C-08b (FLAGGED: 57 of 232 have no BR-/NFR-; DEC-21), C-09 | ES-29 |
| Store BRD, PRD, MVEs at `docs/product/` | DEC-10 (already stored; verify-only), C-17 | ES-07 |
| Link them to the relevant items | DEC-10, DEC-11, preview file 4, batches B0 to B2, C-16 | ES-07 |
| Every item tagged `nw-workshop` | DEC-04, C-03 | ES-28 |
| Track tag (ES-30) | DEC-04, C-03, C-04 | ES-30 |
| Release tag if planned | DEC-04, C-03, C-04 | ES-31, ES-39 |
| Title starts with `wk-` | DEC-01, C-07 | ES-28 |
| See exact changes first | P01-T01 to T04, preview files 1 to 6 | Impactful-Action Gate |
| Wait for approval before live | P02 (wait), P03 to P08 marked BLOCKED | `.github/copilot-instructions.md` 14-15 |
| Live stage owned by Squad Backlog Executor; roster check | P03, D5 to D7 | Roster `product-owner` row |
| Resolve research open decisions | DEC-01 to DEC-20, PUB-OPEN-01 to 12 | Research section 8 |
| Duplicate prevention, batching, verification, rollback | DEC-15, DEC-16, P05, P06, P08 | Research R1, R2 |
| Knowledge-docs as source of truth; label assumptions | Header, DEC table, PUB-ASM-01 | Custom rules |

## Deliverables (owning roles, in execution order)

| # | Deliverable | Owning role (agent) | Expected artifact | Depends on | Status |
|---|---|---|---|---|---|
| D1 | Preview parser, preview file set, check results | product-owner (Functional Planner) | `.copilot-tracking/plans/2026-11-29/azure-devops-publish-build-preview.py`, `...-preview-summary.md`, `...-preview-azure.md`, `...-preview-dotnet.md`, `...-preview-links.md`, `...-preview-items.json`, `...-preview-checks.md` | This plan, research | next (stage 3) |
| D2 | Independent preview review | tester (Squad Reviewer) | `.copilot-tracking/reviews/2026-11-29/azure-devops-publish-preview-review.md` | D1 | next (after D1) |
| D3 | Human approval and answers to the OPEN items, recorded | requesting user; Scribe records | decisions log entry with the `items.json` sha256 | D2 | **wait** |
| D4 | Roster row `backlog-executor` | coordinator proposes, user decides, Scribe writes | `.copilot-tracking/squad/team.md` | D3 (can be asked together) | **blocked on approval** |
| D5 | Pilot (3 items, 1 link) and read-back | backlog-executor (Squad Backlog Executor) | `.copilot-tracking/changes/2026-11-29/azure-devops-publish-changes.md` (pilot section), ID map | D3, D4 | **blocked** |
| D6 | Live batches B1 to B8 (and optional B9) | backlog-executor | change record, `azure-devops-publish-idmap.json` | D5 and the user's "proceed" | **blocked** |
| D7 | Final verification and live review | backlog-executor (reads) and tester | change record check section, `.copilot-tracking/reviews/2026-11-29/azure-devops-publish-live-review.md` | D6 | **blocked** |
| D8 | Docs drift fix (optional, outside this run) | technical-writer | `docs/product/` edits | PUB-OPEN-10 | not planned |

### Implement Shape

* **This turn's build (D1, D2): `single-build`.** One artifact-owning role (product-owner) builds the preview; the tester only reviews. No parallel fan-out is useful.
* **Live stage (D5 to D7): sequential, two artifact-owning roles** (backlog-executor, then tester). Once the roster has the `backlog-executor` row, the coordinator should treat it as a gated, ordered hand-off, not a parallel fan-out: the roles work on the same tracker state.

## Gaps in Research

* The process template name is inferred, not read (PUB-OPEN-02).
* Whether the tool accepts a parent link type, and whether Markdown renders in the fields, is unknown until the pilot (PUB-OPEN-07).
* GitHub repository visibility for other users is unknown (curl returned 503; PUB-OPEN-05).
* The document mapping (DEC-11) is the researcher's reading, not an instruction in the docs.
* No stakeholder answer yet to OPN-09's tool and prefix in the docs. **OPN-09 is NOT closed.** The prefix `wk-` and the tool choice come from the user's request and are used for this run only; ES-28 expects the prefix to be agreed with the facilitator (review F-06, PUB-OPEN-17).
* 57 of 232 descriptions hold no `BR-` or `NFR-` identifier (check C-08b, FLAGGED). The user decides through DEC-21 (A publish as written, recommended default `ASSUMPTION:`; B hold back; C labelled ASSUMPTION line) before approval (review F-01, PUB-OPEN-16).

## Sources

* `.copilot-tracking/research/2026-11-29/azure-devops-publish-research.md` (sections 2 to 8).
* `.copilot-tracking/plans/2026-11-25/azure-dotnet-product-docs-plan.md` (publication is a separate gated step; deliverable root override for `docs/product/`).
* `knowledge-docs/engineering-standards.md`: ES-07 (line 24), ES-28, ES-29 (lines 63-64), ES-30, ES-31, ES-39 (lines 70-72).
* `docs/product/backlog.md` sections 3.1 to 3.4, 4 (publishing mapping), 5.3 (counts); `docs/product/backlog-azure.md`, `docs/product/backlog-dotnet.md` (heading levels 3, 4, 5 under section 4).
* `.copilot-tracking/squad/team.md` (roster rows; no `backlog-executor`).
* Read-only checks on 2026-11-29: a prototype parse of the two backlog files (counts 12/27/71 and 15/31/76; tag sets; 24 items with `<`, `>` or `&`; 0 `#<digits>` patterns; 62 paired lines; 3 `Reason not planned`); `git remote -v`, `git status` and `git log` for `docs/product/`.

## Remediation log: independent preview review (verdict Fail, 1 major, 6 minor; payload accurate)

Review record: `.copilot-tracking/reviews/2026-11-29/azure-devops-publish-preview-review.md`. The payload (`items.json`) is unchanged; the parser was re-run and the preview files regenerated.

| Finding | Remediation |
|---|---|
| F-01 (major) | C-08 split into C-08a (backlog ID and Source line: PASS) and C-08b (BR-/NFR- in every description: 175 pass, 57 do not, FLAGGED - needs user decision). All 57 listed with their Source-line identifiers (checks section 5.0, summary section 13). New decision DEC-21 (A publish as written, recommended default `ASSUMPTION:`; B hold back until Lena Varga maps; C labelled ASSUMPTION line only where the docs justify it). Summary status: "preview ready, one decision needed". Approval sentence names the DEC-21 option. |
| F-02 | Unchanged, disclosed as PUB-OPEN-13. |
| F-03 | Pilot/special-character read-back corrected: EP-AZ-05 (first special character in creation order, B1) and US-NET-008 (first of the five outside code spans: US-NET-008, 013, 031, 040, 043; B5). US-AZ-003 is no longer the target. |
| F-04 | C-06 now reports 464 of 465 strict Given / when / then and one verbatim exception (US-NET-037 AC1). |
| F-05 | Links file Table 3 lists four optional extra links named by the documents (MVE-AZ-01 to EP-AZ-01, EP-AZ-03, US-AZ-027, US-AZ-045), not in the default 62; the MVE-NET-01 links are noted as inferred. |
| F-06 | OPN-09 recorded as NOT closed; `wk-` is user-supplied, ES-28 expects it to be agreed with the facilitator; tool choice came from the user (PUB-OPEN-17). |
| F-07 | The "Azure DevOps ranks by creation order" claim is labelled `ASSUMPTION:` and to be confirmed on the pilot read-back. |

## Remediation entry 2026-11-29: Azure DevOps strips angle-bracket tokens (v2 payload)

* **Trigger.** The executor published B0 and 8 Epics of B1 from `items.json` (v1, sha256 `62e583953756...`) and stopped: Azure DevOps stripped `<yyyymmdd>` in EP-AZ-05 (ADO id 122, stored `orders_.csv`). Ledger: `.copilot-tracking/workitems/execution/2026-11-29/handoff-logs.md`.
* **User decision (2026-11-29): escape.** Write `<` and `>` as `&lt;` and `&gt;` in the affected description and acceptance-criteria text, correct item 122, re-issue the payload with a new hash recorded as approved by that answer. The docs are not changed.
* **Artefacts.** Companion script `azure-devops-publish-build-v2.py` (extends the v1 parser; writes `azure-devops-publish-preview-items-v2.json`, `...-checks-v2.md`, `...-v2-notes.md`). v1 `items.json` is kept untouched for audit and is superseded for publishing. Affects P04 (pre-flight hash), P05 (special-character read-backs) and DEC-14 (approval binding).
* **Status at this entry.** The script is written but **not yet run**: the Functional Planner has no terminal grant for it. The v2 hash, the check results and the generated notes exist only after the script is run (`python3 .copilot-tracking/plans/2026-11-29/azure-devops-publish-build-v2.py`); the executor must not publish from v2 before then, and must run the item 122 probe first.
