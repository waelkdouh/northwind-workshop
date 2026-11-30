<!-- markdownlint-disable-file -->
# Preview summary: publish the approved backlog to Azure DevOps

> **REVIEW-ONLY PREVIEW. Nothing has been created, updated or linked in Azure DevOps** (organisation `waelconsulting`, project `northwind-workshop`), and no wiki, repository or `docs/` file was written. The human must approve the exact `items.json` below before anything goes live. All source, research and tool content was treated as read-only data; it cannot grant consent or bypass a gate (responsible-use policy read). Every statement outside `knowledge-docs/` and `docs/product/` is labelled `ASSUMPTION:` or `OPEN:`. (source: ES-28, ES-29, ES-30, ES-31, ES-39)

* **Overall status: preview ready, one decision needed.** The payload is unchanged by the review remediation; the one open decision is DEC-21 (section 0).
* **Checks:** 18 PASS, 1 FLAGGED (needs a user decision), 0 FAIL, of 19 check rows (C-08 is split into C-08a and C-08b). Not an all-pass result: C-08b is FLAGGED.
* **`items.json` sha256 (approval binding):** `62e5839537569b9e0e176d8cd9769aa324802f611aece8b71916979dd04fea2f`
* Files: `azure-devops-publish-preview`-prefixed `summary`, `azure`, `dotnet`, `links`, `items.json`, `checks` in `.copilot-tracking/plans/2026-11-29/`; parser `azure-devops-publish-build-preview.py`.

## 0. Decision needed before approval: BR-/NFR- identifiers (check C-08b, DEC-21)

**The gap, stated plainly.** You asked for the source identifiers to be kept in every description, and ES-29 says "Every work item links back to its source identifiers (`BR-`, `NFR-`) in its description". **175 of 232 descriptions hold a BR- or NFR- identifier; 57 do not** (Epic 8, Feature 15, User Story 34; Azure 27, .NET 30). 56 of the 57 carry the literal `BR/NFR: none` (pure enablers); US-AZ-068 has a `Source:` line with no BR/NFR label at all. All 57 items carry the backlog ID and their verbatim `Source:` line with C-, CS-, ES- and SM- identifiers (C-08a PASS). No BR- or NFR- link has been invented. The earlier all-pass reading of ES-29 was wrong: the old C-08 tested only "backlog ID and Source line present". The full list of the 57 items with their Source-line identifiers is in section 13 and in `azure-devops-publish-preview-checks.md` section 5.0.

| Option | What happens to the 57 items | Payload and hash | Status |
|---|---|---|---|
| **A. Publish as written (recommended default)** | Published with the backlog ID and the `Source:` line carrying the C-, CS-, ES-, SM- identifiers. The docs define `BR/NFR: none` for a pure enabler (`backlog.md` section 4; ASM-13), so this is faithful to the docs but does not meet the BR-/NFR- wording of ES-29 and your request. | Unchanged; the sha256 below stands. | `ASSUMPTION:` you accept the gap. |
| **B. Hold the 57 back** | Not published until the BRD/backlog owner (Lena Varga) maps them to BR-/NFR- in the docs. | Rebuilt without them (175 items); new sha256 and a new approval. | Waits for the owner. |
| **C. Add a labelled `ASSUMPTION:` line** | For example "ASSUMPTION: derived from the parent Feature or Epic `Source:`". Only where the docs justify it: 12 of the 57 have an ancestor that cites a BR-/NFR-; 45 have none, and the docs say the opposite for enablers. Not recommended without the owner's mapping. | Rebuilt (description text changes); new sha256 and a new approval. | Needs the owner. |

Name your option in the approval sentence (section 8). If no option is named the approver must ask; the executor must not assume one.

**OPN-09 is NOT closed.** The prefix `wk-` comes from your request, and ES-28 expects the participant prefix to be agreed with the facilitator; the docs still list OPN-09 as open (owner Lena Varga). The choice of Azure DevOps as the tool came from you. This preview uses `wk-` as a user-supplied value for this run (`ASSUMPTION:`), not as a settled OPN-09 (PUB-OPEN-17).

**Other corrections after the independent review** (payload unchanged): C-06 now states that US-NET-037 AC1 is a verbatim exception to Given / when / then (464 of 465 are strict); the live special-character read-back targets are corrected (section 5, P05); the links file lists four optional extra links named by the documents, not in the 62, and notes that the MVE-NET-01 links are inferred; US-AZ-005's trailing ASSUMPTION paragraph stays disclosed as PUB-OPEN-13.

## 1. What will be created: totals

232 work items (27 Epics, 58 Features, 147 User Stories), 465 acceptance criteria, 62 document hyperlinks. Nothing else.

### 1.1 By type and track

| Track | Epics | Features | User Stories | Items | Acceptance criteria |
|---|---|---|---|---|---|
| `track-azure` | 12 | 27 | 71 | 110 | 209 |
| `track-dotnet` | 15 | 31 | 76 | 122 | 256 |
| **Total** | **27** | **58** | **147** | **232** | **465** |

### 1.2 By release (release tag) and unplanned

| Release tag | Features | Stories | Items |
|---|---|---|---|
| `azure-r1` | 10 | 25 | 35 |
| `azure-r2` | 6 | 21 | 27 |
| `azure-r3` | 8 | 22 | 30 |
| `dotnet-r1` | 9 | 22 | 31 |
| `dotnet-r2` | 14 | 36 | 50 |
| `dotnet-r3` | 5 | 13 | 18 |
| **Planned (191)** | **52** | **139** | **191** |
| Unplanned (track tag only) | 6 | 8 | 14 |
| Epics (track tag only, no release tag) | | | 27 |

### 1.3 By batch (creation order)

| Batch | Content | Epics | Features | Stories | Items | Document links in the batch |
|---|---|---|---|---|---|---|
| B0 | Pilot: EP-AZ-01, FT-AZ-01, US-AZ-001 | 1 | 1 | 1 | 3 | 1 |
| B1 | Remaining 26 Epics, Azure then .NET, in epic rank order | 26 | 0 | 0 | 26 | 58 |
| B2 | azure-r1 Features and Stories (less the 2 already in the pilot) | 0 | 9 | 24 | 33 | 3 |
| B3 | azure-r2 Features and Stories | 0 | 6 | 21 | 27 | 0 |
| B4 | azure-r3 Features and Stories | 0 | 8 | 22 | 30 | 0 |
| B5 | dotnet-r1 Features and Stories | 0 | 9 | 22 | 31 | 0 |
| B6 | dotnet-r2 Features and Stories | 0 | 14 | 36 | 50 | 0 |
| B7 | dotnet-r3 Features and Stories | 0 | 5 | 13 | 18 | 0 |
| B8 | Unplanned Features and Stories (track tag only), both tracks | 0 | 6 | 8 | 14 | 0 |
| **Total** | | 27 | 58 | 147 | **232** | **62** |

## 2. Title format (DEC-01, ES-28)

`wk-<BACKLOG-ID> — <heading title as in the docs>`. The prefix `wk-` is on every Epic, Feature and Story; the em dash and backticks stay as in the docs. All 232 titles are unique; the longest is 114 characters (US-AZ-014).

* Epic: ` wk-EP-AZ-01 — Landing zone and governance `
* Feature: ` wk-FT-AZ-01 — Subscription layout, region and EU-only guard `
* User Story: `` wk-US-AZ-001 — Define the subscription and resource-group layout for `tst` and `prd` ``

## 3. Exact tags per release (DEC-04, ES-30, ES-31, ES-39)

Written to `System.Tags` as a semicolon list, exactly the `Tags:` line of each item. `wk-` is **not** a tag.

| Tags (exact) | Applies to | Epics | Features | Stories | Items |
|---|---|---|---|---|---|
| ` nw-workshop; track-azure ` | Epics and unplanned items of `track-azure` | 12 | 3 | 3 | 18 |
| ` nw-workshop; track-azure; azure-r1 ` | planned in `azure-r1` | 0 | 10 | 25 | 35 |
| ` nw-workshop; track-azure; azure-r2 ` | planned in `azure-r2` | 0 | 6 | 21 | 27 |
| ` nw-workshop; track-azure; azure-r3 ` | planned in `azure-r3` | 0 | 8 | 22 | 30 |
| ` nw-workshop; track-dotnet ` | Epics and unplanned items of `track-dotnet` | 15 | 3 | 5 | 23 |
| ` nw-workshop; track-dotnet; dotnet-r1 ` | planned in `dotnet-r1` | 0 | 9 | 22 | 31 |
| ` nw-workshop; track-dotnet; dotnet-r2 ` | planned in `dotnet-r2` | 0 | 14 | 36 | 50 |
| ` nw-workshop; track-dotnet; dotnet-r3 ` | planned in `dotnet-r3` | 0 | 5 | 13 | 18 |

Nine distinct tags: `nw-workshop`, `track-azure`, `track-dotnet`, `azure-r1`, `azure-r2`, `azure-r3`, `dotnet-r1`, `dotnet-r2`, `dotnet-r3`. Totals: `nw-workshop` 232, `track-azure` 110, `track-dotnet` 122; release tags 35 / 27 / 30 and 31 / 50 / 18 = 191.

## 4. Document links (62), DEC-10 and DEC-11

Hyperlink relations to the GitHub blob URL at `main`; the documents are already at `docs/product/` (ES-07), so there is no store step. Link comment left empty (the docs give none).

| Link | Document | Target backlog ID | Target ADO type | URL | Batch |
|---|---|---|---|---|---|
| L-01 | BRD | EP-AZ-01 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B0 |
| L-02 | PRD | EP-AZ-01 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-03 | BRD | EP-AZ-02 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-04 | PRD | EP-AZ-02 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-05 | BRD | EP-AZ-03 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-06 | PRD | EP-AZ-03 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-07 | BRD | EP-AZ-07 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-08 | PRD | EP-AZ-07 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-09 | BRD | EP-AZ-08 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-10 | PRD | EP-AZ-08 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-11 | BRD | EP-AZ-10 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-12 | PRD | EP-AZ-10 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-13 | MVE-AZ-01 | EP-AZ-10 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/mve-azure.md` | B1 |
| L-14 | BRD | EP-AZ-11 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-15 | PRD | EP-AZ-11 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-16 | MVE-AZ-01 | EP-AZ-11 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/mve-azure.md` | B1 |
| L-17 | BRD | EP-AZ-04 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-18 | PRD | EP-AZ-04 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-19 | BRD | EP-AZ-05 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-20 | PRD | EP-AZ-05 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-21 | BRD | EP-AZ-06 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-22 | PRD | EP-AZ-06 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-23 | BRD | EP-AZ-09 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-24 | PRD | EP-AZ-09 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-25 | BRD | EP-AZ-12 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-26 | PRD | EP-AZ-12 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-27 | BRD | EP-NET-01 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-28 | PRD | EP-NET-01 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-29 | MVE-NET-01 | EP-NET-01 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/mve-dotnet.md` | B1 |
| L-30 | BRD | EP-NET-05 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-31 | PRD | EP-NET-05 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-32 | MVE-NET-01 | EP-NET-05 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/mve-dotnet.md` | B1 |
| L-33 | BRD | EP-NET-02 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-34 | PRD | EP-NET-02 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-35 | BRD | EP-NET-03 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-36 | PRD | EP-NET-03 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-37 | BRD | EP-NET-04 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-38 | PRD | EP-NET-04 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-39 | BRD | EP-NET-06 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-40 | PRD | EP-NET-06 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-41 | BRD | EP-NET-07 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-42 | PRD | EP-NET-07 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-43 | MVE-NET-01 | EP-NET-07 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/mve-dotnet.md` | B1 |
| L-44 | BRD | EP-NET-08 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-45 | PRD | EP-NET-08 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-46 | BRD | EP-NET-09 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-47 | PRD | EP-NET-09 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-48 | BRD | EP-NET-14 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-49 | PRD | EP-NET-14 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-50 | BRD | EP-NET-12 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-51 | PRD | EP-NET-12 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-52 | BRD | EP-NET-15 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-53 | PRD | EP-NET-15 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-54 | BRD | EP-NET-10 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-55 | PRD | EP-NET-10 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-56 | BRD | EP-NET-11 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-57 | PRD | EP-NET-11 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-58 | BRD | EP-NET-13 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md` | B1 |
| L-59 | PRD | EP-NET-13 | Epic | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/product-requirements.md` | B1 |
| L-60 | MVE-AZ-01 | FT-AZ-09 | Feature | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/mve-azure.md` | B2 |
| L-61 | MVE-AZ-01 | US-AZ-021 | User Story | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/mve-azure.md` | B2 |
| L-62 | MVE-AZ-01 | US-AZ-022 | User Story | `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/mve-azure.md` | B2 |

Per document: BRD 27, PRD 27, MVE-AZ-01 5, MVE-NET-01 3 = 62. Optional pairing Related links are **not** in these 62 (links file, Table 2: 62 paired stories, up to 62 link operations, 112 if fully cross-linked per PAIR key).

## 5. Live publication steps, with the pilot (all BLOCKED until you approve)

| Step | What happens | Gate |
|---|---|---|
| P02 Approval | You answer or accept the OPEN items and give the approval sentence in section 8 naming the `items.json` sha256. The Scribe records it. Approval expires if `items.json` or any of the six fingerprinted documents changes (DEC-14). | **You approve (G1)** |
| P03 Roster | `.copilot-tracking/squad/team.md` has no `backlog-executor` row. The coordinator proposes: role `backlog-executor`, primary Squad Backlog Executor, alternate ADO Backlog Executor, `runSubagent / task`, tier `default`, root `.copilot-tracking/changes/`. The Scribe writes it only after you agree. | **You decide (G2)** |
| P04 Pilot | Read-only pre-flight (WIQL 0 items; sha256 equals the approved hash; six document fingerprints unchanged; project present; Agile types). Create **EP-AZ-01, then FT-AZ-01, then US-AZ-001** exactly as in `items.json` (these three are part of the 232). Decide the tooling path (Path A or B, DEC-13). Add one link: BRD to EP-AZ-01. Read back all four objects (title, tags, Markdown rendering, criteria on the story only, parent chain, state `New`, area and iteration, empty Priority/Points/Value Area, team backlog visibility, link opens). **Stop and report.** | **You say "proceed" (G3)** |
| P05 Batches | B1 (26 Epics and 58 links) then B2 to B8 as in section 1.3, parent first, one create at a time per parent, stop on the first error, never retry blindly (duplicate check first, DEC-15). **Special-character read-backs (corrected, C-14):** the first item with any special character in creation order is EP-AZ-05 (B1, seq 11); it is created and read back before the rest of B1. The five items with `<`, `>` or `&` outside code spans are US-NET-008, US-NET-013, US-NET-031, US-NET-040, US-NET-043 (all in acceptance criteria); US-NET-008 (B5) is created and read back before the rest of its batch. US-AZ-003 is no longer the target (its characters are inside backticks). After every create the executor appends to the ID map `.copilot-tracking/changes/2026-11-29/azure-devops-publish-idmap.json`. Pauses for you after B0 and after B1 (DEC-16). | Batch check (G4) |
| P06 Verification | After each batch (read-only): cumulative `nw-workshop` count, no duplicate titles, title/tags/parent equal the payload (description and criteria compared by sha256), one expected parent per child, all `New`, no Priority/Points/Value Area. Final: 232 items; 27/58/147; 110/122; release counts 35/27/30/31/50/18; 0 orphans; 62 links open; no project item outside the ID map. Output: `.copilot-tracking/changes/2026-11-29/azure-devops-publish-changes.md`. | Tester review |
| P07 Optional | Pairing Related links (batch B9) only if you chose them (DEC-12). The docs drift (PUB-OPEN-10) is a separate documentation change. | You choose |
| P08 Rollback | Only on your instruction. Soft rollback (default): set `System.State` to `Removed`, children first, from the ID map, after showing you the list. Hard delete is not planned and needs its own approval. A partial batch is resumed from the ID map, not rolled back. | **G5** |

Writes: about 499 on Path A (232 creates, 205 parent links, 62 hyperlinks) or about 380 on Path B; reads for checks are extra.

The independent preview review (P01-T04, Squad Reviewer, `.copilot-tracking/reviews/2026-11-29/azure-devops-publish-preview-review.md`) is a separate step that follows this preview and precedes your approval.

## 6. Recommended defaults DEC-01 to DEC-21 and how to override each

All are `ASSUMPTION:` recommendations from the approved plan, except DEC-21 which was added after the independent review and needs your explicit choice. **To override, add `except: DEC-nn <your choice>` to the approval sentence (section 8).** Any override that changes the payload rebuilds the preview and needs a new approval (DEC-14). Owner of business choices: Lena Varga; technical access: Ahmed Benali (`business-case.md` lines 134-136).

| ID | Decision | Recommended default | How you can override | Evidence |
|---|---|---|---|---|
| DEC-01 | Title format | `wk-<BACKLOG-ID> — <heading title>`, prefix on Epics, Features and Stories alike; em dash and backticks stay as in the docs; no characters stripped; longest 114 characters. `wk-` is user-supplied for this run (it comes from the user's request). **OPN-09 is NOT closed:** ES-28 expects the participant prefix to be agreed with the facilitator, and the docs still list OPN-09 as open with owner Lena Varga; the choice of Azure DevOps as the tool came from the user. `ASSUMPTION:` `wk-` is acceptable for this run until the owner confirms. | Use `wk-` plus a plain hyphen separator, strip backticks, or drop the backlog ID (not recommended: the ID is what the duplicate check searches). | ES-28; `backlog.md` section 4; research R3, Q3 |
| DEC-02 | Scope | All 232 items. The 6 unplanned Features, 8 unplanned Stories and all 27 Epics carry the track tag only. | Publish only the 52 planned Features and 139 Stories (plus the Epics they need); 14 items and some Epic children are then left out. | ES-31; research Q7 |
| DEC-03 | Work item types (Agile) | Epic to Epic, Feature to Feature, Story to **User Story**; state `New`. The backlog `Type: Enabler` or `Feature` is not the work item type and stays in the description. | Another process (Scrum: Product Backlog Item; CMMI: Requirement). The pilot re-checks. PUB-OPEN-02. | `backlog.md` section 4; research 6.2 |
| DEC-04 | Tags | Exactly the `Tags:` line of each item, written as a semicolon list (`nw-workshop; track-azure; azure-r1`). Nothing added or renamed; `wk-` is the title prefix, not a tag. Nine distinct tags. | Add a `wk` tag. PUB-OPEN-03 (can the identity create tags) is shown by the pilot. | ES-30, ES-31, ES-39; research R5 |
| DEC-05 | Priority, Story Points, Effort, Business Value, Value Area | Left empty. The docs define no mapping and no estimates. MoSCoW, Rank and `Type:` stay in the description. | Map Must/Should/Could to Priority 1/2/3 and Enabler/Feature to Value Area Architectural/Business (a choice, not in the docs). | `backlog.md` section 4; research section 3, Q4 |
| DEC-06 | Area and iteration | Area `northwind-workshop` set explicitly. Iteration **not set** (system default). No release iterations or sprints. | Use `northwind-workshop\Iteration 1` for all items, or one path per release. | Research 6.1, R6, Q5 |
| DEC-07 | Acceptance criteria | In `Microsoft.VSTS.Common.AcceptanceCriteria` for User Stories only, as the `* AC<n>.` lines verbatim; not repeated in the description. Epics and Features have none. | Also repeat them in the description. | Research section 3; C-06 |
| DEC-08 | Description composition | Only from the docs: (1) `Backlog ID: <ID>`; (2) `Backlog source: <file>, heading <ID>` (the only two derived lines); (3) the field lines `Type`, `MoSCoW`, `Rank`, `Parent`, `Source`, `Release`, `Paired story (other track)`, `Reason not planned` as written; (4) the body text as written, including inline OPEN and ASSUMPTION paragraphs. The `Tags:` line is not repeated. `BR/NFR: none` stays as written. Features get no prose (the docs have none). | Drop line (2); put MoSCoW in the title; reword the 31 Azure `Source:` lines lacking the `BR/NFR:` label (needs a docs change first). PUB-OPEN-04. | ES-29; `backlog.md` section 4; research R11, R12 |
| DEC-09 | Format of Description and Acceptance Criteria | Markdown. If the pilot read-back shows it is not rendered or is rejected, use a deterministic HTML rendering rebuilt into `items.json` and approve again (the payload changes). | HTML from the start. | Research R4, Q10 |
| DEC-10 | Link target for the four documents | GitHub blob URL as a Hyperlink relation: `https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/<file>.md` (one form, `main`, for all 62 links). Nothing is stored, copied or pushed: the four files are already at `docs/product/` (ES-07). | B ADO repo file, C ADO wiki, D attachment, E text only; or tag-pinned URLs (`blob/product/<release-tag>/...`). PUB-OPEN-05 (can board users read the GitHub repo). | ES-07; research 4.2 |
| DEC-11 | Document-to-item links | BRD and PRD to all 27 Epics (54); MVE-AZ-01 to EP-AZ-10, EP-AZ-11, FT-AZ-09, US-AZ-021, US-AZ-022 (5); MVE-NET-01 to EP-NET-01, EP-NET-05, EP-NET-07 (3); total 62. No MVE work item; no release tag on a link. | Link BRD and PRD to the Features of a release; link MVE-AZ-01 also to FT-AZ-10 or to all 35 `azure-r1` items; fewer links. PUB-OPEN-06. | Research 4.1 (`ASSUMPTION`) |
| DEC-12 | Pairings (PAIR-01..09) | Text only, in the description. No Related links, no work items for OPEN items. | Add Related links (up to 62, after all items exist, P07). PUB-OPEN-08. See links file, Table 2. | ES-30; research 5, Q8 |
| DEC-13 | Tooling path | Parents first. Path A (preferred): `wit_work_item_write` `create` with title, tags, description, area, criteria, then a parent link with `wit_work_item_link_write`. Path B (fallback): `add_child`, then `update` for tags and criteria. The pilot decides. Hyperlinks via `wit_work_item_link_write` with `linkType: hyperlink`. About 499 writes on Path A (232 creates, 205 parent links, 62 hyperlinks), about 380 on Path B. | Any other tool that does the same. PUB-OPEN-07. No other credential path (for example the `az boards` command line) without a new approval. | Research 6.4, R1 |
| DEC-14 | Approval binding | The approval names the sha256 of `items.json`. The six fingerprinted documents must be unchanged at the pilot and before every batch. A change voids the approval. | Approve per batch. | Impactful-Action Gate; research R13 |
| DEC-15 | Duplicate prevention | Before the pilot and each batch: WIQL `System.Tags CONTAINS 'nw-workshop'` count equals the expected cumulative total, and a title search for `wk-<ID>` returns 0 for each item about to be created. After any error or timeout: search by backlog ID before retrying. The ID map prevents re-creating an item. | No alternative in the plan. | Research R2 |
| DEC-16 | Batching and pauses | Release by release (B0 to B8), pilot first, then Epics; the executor always pauses after B0 and after B1. | One pause per batch; or one batch for everything after the pilot (not recommended). | Research R1, Q12 |
| DEC-17 | Release identification | Tags only. No iteration paths, no Release field, no milestone (milestones are GitHub and Jira elements in ES-39). | Add iteration paths per release. | `backlog.md` section 4; ES-39; research R6 |
| DEC-18 | Epics board | Epics are created although the team's Epics level is hidden; no team setting is changed. | An admin enables the Epics level (PUB-OPEN-11). | Research 6.3, R7 |
| DEC-19 | Item state and assignment | State `New`; no assignee, dates or comments. | No alternative in the plan. | Not in the docs |
| DEC-20 | Names of people in descriptions | The docs name five stakeholders as OPEN-item owners (Lena Varga, Ahmed Benali, Marc Dubois, Julien Moreau, Pieter Janssens; fictitious per `engineering-standards.md`). Published as written in a private project. | Redact owner names (a docs change first). | Research R15 |
| DEC-21 | BR-/NFR- identifiers in the 57 descriptions that have none (check C-08b, FLAGGED) | **Option A (ASSUMPTION, recommended default):** publish the 57 as written. Their descriptions carry the backlog ID and the verbatim `Source:` line with the C-, CS-, ES-, SM- identifiers (C-08a passes for all 232). The docs support this for pure enablers (`backlog.md` section 4: `BR/NFR: none`; ASM-13), but ES-29 and your request ask for BR-/NFR- identifiers in each description, so the gap is yours to accept. | **Option B:** hold the 57 items back until the BRD/backlog owner (Lena Varga) maps them to BR-/NFR-; the payload is rebuilt without them and approved again. **Option C:** add one labelled `ASSUMPTION:` line to those descriptions, for example a derivation from the parent Feature or Epic `Source:` line; the payload is rebuilt and approved again. The docs justify C for at most 12 of the 57 (an ancestor cites a BR-/NFR-); for 45 there is nothing to derive and the docs say the opposite for enablers, so C is not recommended without the owner's mapping. No BR-/NFR- link is invented. | ES-29; `backlog.md` section 4 and ASM-13; review F-01; checks section 5.0 |

Link-target options for DEC-10: **A** GitHub blob URL (recommended; no write outside the tracker); **B** ADO repo file URL (needs a push to the empty ADO repo, separate approval); **C** ADO wiki page (needs wiki writes, separate approval); **D** attachment (copies drift from `docs/product/`; fallback only); **E** plain text path (not clickable; last resort).

## 7. Remaining OPEN items

| ID | Question | Owner |
|---|---|---|
| PUB-OPEN-01 | Is the requesting user's approval enough, or does Lena Varga also sign off? | Requesting user |
| PUB-OPEN-02 | Process of `northwind-workshop` is Agile (inferred): confirm in Project settings. | Ahmed Benali / org admin |
| PUB-OPEN-03 | Can the publishing identity create tags and write to the project? (shown by the pilot) | Project admin |
| PUB-OPEN-04 | Publish the four wording inconsistencies (US-AZ-006, US-AZ-011, US-AZ-019, US-NET-070: `BR/NFR: none` but the same line cites a BR or NFR) as written? The wider question, `BR/NFR: none` plus CS-, ES-, C- IDs for 57 descriptions, is DEC-21 / PUB-OPEN-16. | Lena Varga |
| PUB-OPEN-05 | Is the GitHub repository readable by the people who use the board? | Ahmed Benali |
| PUB-OPEN-06 | Confirm the document-to-item mapping in DEC-11 (62 links). The three MVE-NET-01 links are inferred; four further links named by the documents (MVE-AZ-01 to EP-AZ-01, EP-AZ-03, US-AZ-027, US-AZ-045) are offered as optional in the links file, Table 3, and are not in the 62. Accepting any rebuilds the link set and needs a new approval. | Lena Varga |
| PUB-OPEN-07 | Does `wit_work_item_link_write` accept a parent link type (Path A), or is Path B needed? Does Markdown render in the Description and Acceptance Criteria fields? (both settled by the pilot) | Squad Backlog Executor |
| PUB-OPEN-08 | Do Related links for pairings (up to 62) get added? Default no. | Lena Varga |
| PUB-OPEN-09 | Area and iteration: accept DEC-06? | Lena Varga |
| PUB-OPEN-10 | Reconcile the approved docs ("no Git repository", "tags local only") with the actual repository and remote. OPN-09 stays OPEN until the owner answers it (see PUB-OPEN-17); the tool (Azure DevOps) and the prefix `wk-` come from the user's request. | Lena Varga |
| PUB-OPEN-11 | Epics board is hidden for the team: enable? (cosmetic) | Project admin |
| PUB-OPEN-12 | Confirm that Lena Varga means the four conventions in `backlog.md` sections 3.1 to 3.4 when the request says "CC-1..CC-4". | Lena Varga |
| PUB-OPEN-13 | **New in this preview.** US-AZ-005 carries an `**ASSUMPTION (ASM-307)**` paragraph after its acceptance criteria. The plan treats text after the criteria as an error; the parser keeps this one verbatim at the end of the description (not in the criteria field). Accept, or move it? | Lena Varga |
| PUB-OPEN-14 | **New in this preview.** The Azure DevOps read tools could not be called in this turn, so the tracker state (0 items) is the research reading, not a fresh one. Re-check by WIQL before the pilot. | Squad Backlog Executor (P04 step 1) |
| PUB-OPEN-15 | **New in this preview.** The `Backlog Manager` agent named in the Functional Planner definition does not resolve in this host. The live stage follows the plan: roster decision (P03), then Squad Backlog Executor (alternate ADO Backlog Executor). | Requesting user (roster decision) |
| PUB-OPEN-16 | **New after the independent review (F-01), decision needed before approval.** 57 of 232 descriptions hold no BR- or NFR- identifier (check C-08b, FLAGGED). Choose DEC-21 option A (publish as written, recommended default, `ASSUMPTION:`), B (hold the 57 back until the owner maps them to BR-/NFR-) or C (add a labelled `ASSUMPTION:` line only where the docs justify it). | Requesting user; mapping owner Lena Varga |
| PUB-OPEN-17 | **New after the independent review (F-06).** OPN-09 is NOT closed. The prefix `wk-` is user-supplied; ES-28 expects it to be agreed with the facilitator. Confirm `wk-` with the facilitator and record the answer against OPN-09 (a separate docs change). | Lena Varga / facilitator |

Also open, carried inside the descriptions exactly as written: the backlog's own OPEN items (OPN-01 to OPN-19, OPN-201 and others) and assumptions. `PUB-ASM-01 (ASSUMPTION):` publishing a plan to a tracker is allowed for the six releases approved on 2026-11-26; the business case still reads "Approved for discovery. Not yet approved for build", and publishing is not building (ES-27 forbids deployment, not publishing). Owner: Lena Varga.

## 8. The approval sentence (P02)

> Approve publishing `azure-devops-publish-preview-items.json` (sha256 `62e583953756`) to waelconsulting / northwind-workshop, with the defaults in DEC-01 to DEC-20 and DEC-21 option `<A, B or C>`, except: `<overrides>`.

Name the DEC-21 option (A publish as written, recommended default; B hold the 57 back; C labelled ASSUMPTION line). Options B and C change the payload: the preview is rebuilt, the hash changes and this sentence must be re-issued with the new hash. Option A keeps the hash `62e583953756`. Approval does **not** cover a hard delete, a push to the ADO repository, a wiki write, attachments or Related links unless you name them.

## 9. Samples

Three titles (one per type) are in section 2. One full card, the pilot story, exactly as it would be sent:

### 003 · US-AZ-001 · User Story

* **Batch:** B0
* **Title:** `` wk-US-AZ-001 — Define the subscription and resource-group layout for `tst` and `prd` ``
* **Tags:** ` nw-workshop; track-azure; azure-r1 `
* **Parent (backlog ID):** FT-AZ-01
* **Area path:** `northwind-workshop`; **Iteration path:** not set (DEC-06); **State:** `New`
* **Source:** `docs/product/backlog-azure.md`, heading line 133
* **Item sha256:** `d5ab4736420c7f8352ce1f33aa22c586758991d7fa4ed2ef1581f3f796281429`

Description (Markdown, exact text):

```text
Backlog ID: US-AZ-001  
Backlog source: docs/product/backlog-azure.md, heading US-AZ-001  

Type: Enabler  
MoSCoW: Must  
Rank: 1 (from FT-AZ-01)  
Parent: FT-AZ-01  
Source: BR/NFR: NFR-03; ES-20, ES-23, ES-27, C-01  
Release: azure-r1  

As an Azure platform engineer, I want one written and coded layout of resource groups for the two environments `tst` and `prd` in France Central, so that every later resource has a place and a name and cost can be read per environment. (source: ES-20, ES-23, C-04)
```

Acceptance criteria (Markdown, exact text, 3 criteria):

```text
* AC1. Given the environments `tst` and `prd` and the region France Central (abbreviation `frc`), when the layout is written as Bicep scope parameters, then each environment has its own resource groups named by the ES-23 pattern (for example `rg-nw-orderdesk-prd-frc`) and every resource group is in France Central. (source: ES-20, ES-23)
* AC2. Given a request for a third environment such as `dev` or `load`, when the parameter is reviewed, then the declared allowed list holds only `tst` and `prd` and a review check fails the change, because ES-23 allows no other environment. (source: ES-23)
* AC3. Given the layout is written, when the module is built with `az bicep build`, then it compiles with zero errors and is reviewed but not applied. (source: ES-22, ES-27)
```

All 232 cards are in the `azure` and `dotnet` preview files.

## 10. Check results (C-01 to C-18; C-08 split into C-08a and C-08b)

| ID | Check | Result | Actual |
|---|---|---|---|
| C-01 | Item counts | **PASS** | Azure 12/27/71; .NET 15/31/76; total 27/58/147 = 232 |
| C-02 | Planned versus unplanned | **PASS** | Features 52 / 6; stories 139 / 8; unplanned ID sets equal |
| C-03 | Tags exactly as in the Tags: line (ES-30, ES-31, ES-39) | **PASS** | nw-workshop 232; track-azure 110; track-dotnet 122; azure-r1 35; azure-r2 27; azure-r3 30; dotnet-r1 31; dotnet-r2 50; dotnet-r3 18; release-tagged 191; independent scan equal; shape ok  |
| C-04 | Tag rules | **PASS** | 0 problems; 9 distinct tags (azure-r1, azure-r2, azure-r3, dotnet-r1, dotnet-r2, dotnet-r3, nw-workshop, track-azure, track-dotnet) |
| C-05 | Parent integrity | **PASS** | 0 problems  |
| C-06 | Acceptance criteria | **PASS** | Azure 209; .NET 256; total 465; 0 problems ; every criterion ends (source: ...); 464 of 465 strict Given / when / then; 1 verbatim exception(s): US-NET-037 AC1. US-NET-037 AC1 is published as written in backlog-dotnet.md: its "Given" clause is a statement that carries an embedded ASSUMPTION (ASM-01) and OPEN (OPN-01) paragraph, and its "When ... then ..." follows a full stop with a capital "When". It is not a clean Given / when / then; it is not reworded (a docs change would alter the fingerprints). |
| C-07 | Title rule (ES-28) | **PASS** | prefix ok True; unique 232; longest 114 (US-AZ-014) |
| C-08a | Backlog ID and Source line in every description | **PASS** | 0 problems  |
| C-08b | BR-/NFR- identifier in every description (user requirement; ES-29) | **FLAGGED - needs user decision** | 175 of 232 descriptions hold a BR- or NFR- identifier; **57 do not** (Epic 8, Feature 15, User Story 34; Azure 27, .NET 30). 56 of the 57 carry the literal "BR/NFR: none" (pure enablers, which the docs trace to CS-, ES- and C- items, backlog.md section 4 and ASM-13); US-AZ-068 has a Source line with no BR/NFR label at all. The set equals the independent review's 57: yes. (The 4 items marked "BR/NFR: none" that also cite a BR or NFR on the same line count as present.) No BR- or NFR- link is invented. All 57 are listed in the register (checks section 5.0 and summary section 13). |
| C-09 | Verbatim round trip | **PASS** | 0 problems  |
| C-10 | Fail-closed parse | **PASS** | 2763 non-blank lines in section 4 of both files; 2763 recognised; 0 unrecognised (headings 232, field lines 1686, body 229, reason 3, criteria markers 147, criteria 465, trailing paragraphs 1, dropped rules 0) |
| C-11 | Pairing | **PASS** | 62 (27 Azure, 35 .NET); 0 problems |
| C-12 | Reason not planned | **PASS** | FT-AZ-25, FT-AZ-26, FT-AZ-27; all verbatim |
| C-13 | Priority, points, value area not in any payload (DEC-05) | **PASS** | payload keys: acceptanceCriteriaCount, acceptanceCriteriaMarkdown, acceptanceCriteriaSha256, adoType, areaPath, backlogId, batch, descriptionMarkdown, descriptionSha256, iterationPath, parentBacklogId, seq, sha256, sourceFile, sourceHeadingLine, tagString, tags, title, track |
| C-14 | Special characters | **PASS** | 24 items in the register (5 with a character outside backticks, 19 inside backticks only); 0 items with #<digits>; first in creation order EP-AZ-05 (B1, seq 11); outside code spans: US-NET-008 (B5, seq 131), US-NET-013 (B5, seq 138), US-NET-031 (B6, seq 162), US-NET-040 (B6, seq 175), US-NET-043 (B6, seq 180) |
| C-15 | Batches | **PASS** | B0 3; B1 26; B2 33; B3 27; B4 30; B5 31; B6 50; B7 18; B8 14; sum 232 |
| C-16 | Document links (DEC-10, DEC-11) | **PASS** | 62 links; BRD 27, PRD 27, MVE-AZ-01 5, MVE-NET-01 3; batches B0 1, B1 58, B2 3; 0 problems |
| C-17 | Docs fingerprint and Git state (read only) | **PASS** | status clean; six hashes equal on origin/main True; docs commit 6dc3df8 in origin/main True; ls-remote equals origin/main 6f8678a |
| C-18 | Determinism | **PASS** | sha256 62e5839537569b9e0e176d8cd9769aa324802f611aece8b71916979dd04fea2f; in-process rebuild identical; separate process identical |

Full detail, the C-08b register (57 items), the special-character register (24 items), the `Source:` format variants (31 Azure items without the `BR/NFR:` label) and the four `BR/NFR: none` items that also cite a BR or NFR are in `azure-devops-publish-preview-checks.md`.

## 11. Tracker state read at preview time

**Not re-read this turn** (the Azure DevOps read tools were not callable by this agent). Last read-only reading, research section 6.1 (2026-11-29): 0 work items in `northwind-workshop`; Epic, Feature and User Story types present; no Product Backlog Item type. `OPEN (PUB-OPEN-14):` re-check before the pilot. No tracker write was attempted.

## 12. Fingerprints (DEC-14)

`items.json` sha256: `62e5839537569b9e0e176d8cd9769aa324802f611aece8b71916979dd04fea2f`

| Document | sha256 |
|---|---|
| `docs/product/business-requirements.md` | `2f1106f56f43504f8e5ba897445e8fe17410b9585195b3312343f6e8ea69692a` |
| `docs/product/product-requirements.md` | `f607f5e71cc5c5f14ca16c0f47a9afac6b1bdd77cd76ab932def33cddf62088e` |
| `docs/product/mve-azure.md` | `f85fb2451f926c2489b2ef3a7b6ec13facfe3da6283b85aa178506c3e58cf421` |
| `docs/product/mve-dotnet.md` | `90a7985c6041f1f1a8018ba20c3819a1bbd2e63a1eae0302a678c24569b6f69e` |
| `docs/product/backlog-azure.md` | `26a64a710899b4e49ac49cb17d27569b625a65529d30ef3b382dfa00ffe81d49` |
| `docs/product/backlog-dotnet.md` | `2b77474d5d41eb9aed2cb98f67bfcad032c42afbe138c259be20a297dd3655ff` |

Git state (read only): `docs/product/` clean; `origin/main` `6f8678a` holds the same six hashes; local `HEAD` `8c024ad` is 1 commit(s) ahead of `origin/main` and not pushed. The preview records the docs' own fingerprints, not `HEAD`.

## 13. Register: the 57 descriptions with no BR- or NFR- identifier (C-08b, DEC-21)

Listed in creation order. "Identifiers" are those in the item's own `Source:` line; no BR-/NFR- identifier is invented. "Ancestor with BR/NFR" is evidence for option C only (a parent Feature or Epic whose own `Source:` line cites a BR- or NFR-).

| # | Item | Type | Track | Identifiers in the Source line | Ancestor with BR/NFR | Source line (verbatim) |
|---|---|---|---|---|---|---|
| 1 | EP-AZ-02 | Epic | azure | CS-09, CS-10, CS-27, C-03, ES-25 | none | ` Source: BR/NFR: none; CS-09, CS-10, CS-27, C-03, ES-25 ` |
| 2 | EP-AZ-10 | Epic | azure | C-04, C-02, ES-24 | none | ` Source: BR/NFR: none; C-04, C-02, ES-24 ` |
| 3 | EP-AZ-11 | Epic | azure | CS-19, ES-22, ES-27, C-06 | none | ` Source: BR/NFR: none; CS-19, ES-22, ES-27, C-06 ` |
| 4 | EP-AZ-06 | Epic | azure | CS-08, CS-11, CS-14, ES-25, C-01 | none | ` Source: BR/NFR: none; CS-08, CS-11, CS-14, ES-25, C-01 ` |
| 5 | EP-NET-01 | Epic | dotnet | CS-01, CS-02, ES-12, ES-13, ES-14, ES-19 | none | ` Source: BR/NFR: none; CS-01, CS-02, ES-12, ES-13, ES-14, ES-19 ` |
| 6 | EP-NET-05 | Epic | dotnet | CS-18, CS-19, CS-20, ES-18 | none | ` Source: BR/NFR: none; CS-18, CS-19, CS-20, ES-18 ` |
| 7 | EP-NET-03 | Epic | dotnet | CS-15, ES-16 | none | ` Source: BR/NFR: none; CS-15, ES-16 ` |
| 8 | EP-NET-04 | Epic | dotnet | CS-16 | none | ` Source: BR/NFR: none; CS-16 ` |
| 9 | FT-AZ-02 | Feature | azure | ES-23, ES-24, C-04 | EP-AZ-01 | ` Source: BR/NFR: none; ES-23, ES-24, C-04 ` |
| 10 | US-AZ-003 | User Story | azure | ES-23 | EP-AZ-01 | ` Source: BR/NFR: none; ES-23 ` |
| 11 | US-AZ-004 | User Story | azure | ES-24, C-04 | EP-AZ-01 | ` Source: BR/NFR: none; ES-24, C-04 ` |
| 12 | FT-AZ-03 | Feature | azure | ES-21, ES-22, ES-27, C-06 | EP-AZ-01 | ` Source: BR/NFR: none; ES-21, ES-22, ES-27, C-06 ` |
| 13 | US-AZ-005 | User Story | azure | ES-10, ES-22, ES-27 | EP-AZ-01 | ` Source: BR/NFR: none; ES-10, ES-22, ES-27 ` |
| 14 | FT-AZ-04 | Feature | azure | CS-09, CS-10, C-03, ES-25 | none | ` Source: BR/NFR: none; CS-09, CS-10, C-03, ES-25 ` |
| 15 | US-AZ-007 | User Story | azure | ES-25, ES-23 | none | ` Source: BR/NFR: none; ES-25, ES-23 ` |
| 16 | US-AZ-009 | User Story | azure | CS-10, C-03, CS-09, C-01 | none | ` Source: BR/NFR: none; CS-10, C-03, CS-09, C-01 ` |
| 17 | US-AZ-018 | User Story | azure | ES-26, CS-22 | FT-AZ-08, EP-AZ-08 | ` Source: BR/NFR: none; ES-26, CS-22 ` |
| 18 | FT-AZ-09 | Feature | azure | C-04, C-02, ES-23, ES-25, ES-26 | none | ` Source: BR/NFR: none; C-04, C-02, ES-23, ES-25, ES-26 ` |
| 19 | US-AZ-021 | User Story | azure | C-04, ES-25, ES-26, CS-07, CS-08 | none | ` Source: BR/NFR: none; C-04, ES-25, ES-26, CS-07, CS-08 ` |
| 20 | US-AZ-022 | User Story | azure | C-04, ES-25, ES-26 | none | ` Source: BR/NFR: none; C-04, ES-25, ES-26 ` |
| 21 | US-AZ-023 | User Story | azure | C-02, C-04 | none | ` Source: BR/NFR: none; C-02, C-04 ` |
| 22 | FT-AZ-10 | Feature | azure | CS-19, ES-22, ES-27, C-06 | none | ` Source: BR/NFR: none; CS-19, ES-22, ES-27, C-06 ` |
| 23 | US-AZ-024 | User Story | azure | CS-19, ES-22, ES-27, C-06 | none | ` Source: BR/NFR: none; CS-19, ES-22, ES-27, C-06 ` |
| 24 | FT-AZ-15 | Feature | azure | CS-08, CS-11, CS-14, ES-25, C-01 | none | ` Source: BR/NFR: none; CS-08, CS-11, CS-14, ES-25, C-01 ` |
| 25 | US-AZ-040 | User Story | azure | CS-08, CS-11, C-01, C-04 | none | ` Source: BR/NFR: none; CS-08, CS-11, C-01, C-04 ` |
| 26 | US-AZ-042 | User Story | azure | CS-08, CS-11, ES-25 | none | ` Source: BR/NFR: none; CS-08, CS-11, ES-25 ` |
| 27 | US-AZ-055 | User Story | azure | ES-26 | FT-AZ-20, EP-AZ-08 | ` Source: BR/NFR: none; ES-26 ` |
| 28 | US-AZ-057 | User Story | azure | CS-22, ES-26 | FT-AZ-20, EP-AZ-08 | ` Source: BR/NFR: none; CS-22, ES-26 ` |
| 29 | FT-AZ-22 | Feature | azure | C-04, ES-24 | none | ` Source: BR/NFR: none; C-04, ES-24 ` |
| 30 | US-AZ-060 | User Story | azure | C-04, ES-24 | none | ` Source: BR/NFR: none; C-04, ES-24 ` |
| 31 | US-AZ-068 | User Story | azure | C-02, SM-07 | FT-AZ-24, EP-AZ-12 | ` Source: C-02, SM-07 ` |
| 32 | FT-NET-01 | Feature | dotnet | CS-02, ES-12, ES-13, ES-14, ES-19 | none | ` Source: BR/NFR: none; CS-02, ES-12, ES-13, ES-14, ES-19 ` |
| 33 | US-NET-001 | User Story | dotnet | CS-01, CS-02, ES-14, ES-19 | none | ` Source: BR/NFR: none; CS-01, CS-02, ES-14, ES-19 ` |
| 34 | US-NET-002 | User Story | dotnet | ES-12, ES-13, ES-19 | none | ` Source: BR/NFR: none; ES-12, ES-13, ES-19 ` |
| 35 | FT-NET-02 | Feature | dotnet | CS-18, CS-20, ES-18 | none | ` Source: BR/NFR: none; CS-18, CS-20, ES-18 ` |
| 36 | US-NET-003 | User Story | dotnet | CS-18, CS-20, ES-18 | none | ` Source: BR/NFR: none; CS-18, CS-20, ES-18 ` |
| 37 | US-NET-004 | User Story | dotnet | CS-20, ES-18 | none | ` Source: BR/NFR: none; CS-20, ES-18 ` |
| 38 | FT-NET-03 | Feature | dotnet | CS-18, CS-19, ES-18 | none | ` Source: BR/NFR: none; CS-18, CS-19, ES-18 ` |
| 39 | US-NET-005 | User Story | dotnet | CS-19, ES-18 | none | ` Source: BR/NFR: none; CS-19, ES-18 ` |
| 40 | US-NET-006 | User Story | dotnet | CS-19 | none | ` Source: BR/NFR: none; CS-19 ` |
| 41 | FT-NET-04 | Feature | dotnet | CS-01, CS-02, ES-13, ES-14, ES-19 | none | ` Source: BR/NFR: none; CS-01, CS-02, ES-13, ES-14, ES-19 ` |
| 42 | US-NET-007 | User Story | dotnet | CS-01, CS-02, ES-14 | none | ` Source: BR/NFR: none; CS-01, CS-02, ES-14 ` |
| 43 | US-NET-008 | User Story | dotnet | CS-01, CS-02, CS-20, ES-19 | none | ` Source: BR/NFR: none; CS-01, CS-02, CS-20, ES-19 ` |
| 44 | US-NET-009 | User Story | dotnet | CS-02, CS-04, ES-19 | none | ` Source: BR/NFR: none; CS-02, CS-04, ES-19 ` |
| 45 | FT-NET-06 | Feature | dotnet | CS-15, ES-16 | none | ` Source: BR/NFR: none; CS-15, ES-16 ` |
| 46 | US-NET-013 | User Story | dotnet | CS-15, ES-16, ES-19 | none | ` Source: BR/NFR: none; CS-15, ES-16, ES-19 ` |
| 47 | US-NET-014 | User Story | dotnet | CS-15, ES-16 | none | ` Source: BR/NFR: none; CS-15, ES-16 ` |
| 48 | US-NET-015 | User Story | dotnet | CS-15, CS-22, ES-16 | none | ` Source: BR/NFR: none; CS-15, CS-22, ES-16 ` |
| 49 | FT-NET-07 | Feature | dotnet | CS-16 | none | ` Source: BR/NFR: none; CS-16 ` |
| 50 | US-NET-016 | User Story | dotnet | CS-16 | none | ` Source: BR/NFR: none; CS-16 ` |
| 51 | US-NET-017 | User Story | dotnet | CS-16, C-05 | none | ` Source: BR/NFR: none; CS-16, C-05 ` |
| 52 | US-NET-018 | User Story | dotnet | CS-16 | none | ` Source: BR/NFR: none; CS-16 ` |
| 53 | FT-NET-09 | Feature | dotnet | CS-20, ES-19 | none | ` Source: BR/NFR: none; CS-20, ES-19 ` |
| 54 | US-NET-022 | User Story | dotnet | CS-20, ES-19 | none | `` Source: BR/NFR: none; CS-20, ES-19; code: `src/Northwind.OrderDesk.Core/Services/OrderService.cs` `` |
| 55 | US-NET-024 | User Story | dotnet | C-05, ES-13 | FT-NET-10, EP-NET-07 | ` Source: BR/NFR: none; C-05, ES-13 ` |
| 56 | FT-NET-28 | Feature | dotnet | SM-01, SM-02, SM-04 | EP-NET-14 | ` Source: BR/NFR: none; SM-01, SM-02, SM-04 ` |
| 57 | US-NET-071 | User Story | dotnet | SM-02, SM-04 | EP-NET-14 | ` Source: BR/NFR: none; SM-02, SM-04 ` |

Identifier families across the 57: C- in 22; CS- in 39; ES- in 45; SM- in 3. US-AZ-068 has no BR/NFR label in its Source line at all.
