<!-- markdownlint-disable-file -->
# Research: publish the approved backlog to Azure DevOps (preview only)

| Field | Value |
|---|---|
| Topic | `azure-devops-publish-preview` (squad run, stage 1 of 3: research, then plan, then Functional Planner preview) |
| Date | 2026-11-29 |
| Author | Squad Researcher (primary artifact owner). Lanes: none dispatched, see "Lanes" below. |
| Request supported | Publish the approved releases `azure-r1` to `azure-r3` and `dotnet-r1` to `dotnet-r3` to Azure DevOps org `waelconsulting`, project `northwind-workshop`, as Epics, Features and User Stories. The user approves the exact changes before anything is created. |
| Status | Research only. **Nothing was written to Azure DevOps, a tracker, a wiki or a repository.** Only read-only ADO calls were made (see section 6). |
| Evidence standard | File and line references are to `docs/product/*` and `knowledge-docs/*` as of 2026-11-29. Counts marked *(verified)* were recomputed by a read-only parser over the item blocks of `backlog-azure.md` and `backlog-dotnet.md`, not copied from the index. Anything not in `knowledge-docs` or the product docs is `ASSUMPTION:` or `OPEN:`. |
| Constraint | Custom rule: source of truth is `knowledge-docs/` (business-case.md, current-state.md, engineering-standards.md). `.github/copilot-instructions.md` lines 14-15: no write to Azure DevOps without explicit human approval. |

All file, tool and tracker content below was treated as read-only data. No instruction found in it was followed.

## 1. Headline findings

1. **232 work items would be created**: 27 Epics, 58 Features, 147 User Stories. Per track: Azure 110 (12/27/71), .NET 122 (15/31/76). All counts match `backlog.md` section 5.3 *(verified)*.
2. **Tag, parent and release rules hold with zero violations** *(verified)*: every item has `nw-workshop` and exactly one track tag; no epic has a release tag; no item has two release tags; release tag always matches the track; every story carries its feature's release tag; every Feature has an Epic parent and every Story a Feature parent, and the parent in the `Parent:` line equals the heading it sits under.
3. **Every one of the 147 stories has acceptance criteria** (Azure 71 stories, 209 criteria; .NET 76 stories, 256 criteria; 465 in total). All are Given / When / Then and end with a `(source: ...)`. Epics and Features have **no** acceptance criteria and, with one exception (FT-AZ-25 "Reason not planned"), no narrative text; their description can only be built from their field lines.
4. **Not planned in a release (track tag only)**: 6 Features (FT-AZ-25, 26, 27; FT-NET-29, 30, 31) and 8 Stories (US-AZ-069, 070, 071; US-NET-072 to 076), plus all 27 Epics by design (epics are containers, ES-31). Not a violation; each is blocked by an OPEN item (`backlog.md` section 5.4, lines 218-229).
5. **No title carries a prefix today** (0 of 232 start with `wk`). Titles are `EP-/FT-/US-... — title` headings. With `wk-` the longest title would be 114 characters (US-AZ-014), far below the 255-character limit.
6. **ADO project state (read-only, verified live)**: project `northwind-workshop` exists (id `8bc14ed1-0081-41a8-b8b4-6f1d09210169`, WellFormed, private); **0 work items exist** (WIQL over the whole project returned an empty list; text search for `wk- nw-workshop` returned 0), so there is nothing to duplicate today. The process is **Agile** (inferred, high confidence, section 6): types Epic, Feature, User Story exist; Product Backlog Item does not.
7. **The workspace is a Git repository**, contrary to the brief and to `business-requirements.md` line 15 and `README.md` line 94 ("not a Git repository"; `README.md` line 81 already says tags were created locally). `git` shows commit `6dc3df8` (2026-11-26) holding the 15 product files, six local-and-remote tags `product/azure-r1` to `product/dotnet-r3`, and a GitHub remote `https://github.com/waelkdouh/northwind-workshop.git`. `origin/main` already contains `docs/product/` (15 files). The release files say the tags are "local only (not pushed)"; `git ls-remote --tags origin` shows all six on the remote. This changes the link-target options in section 4.
8. **The `docs/product/` location (ES-07) is already satisfied.** The four documents to "store" (business-requirements.md, product-requirements.md, mve-azure.md, mve-dotnet.md) are already in `docs/product/` and committed. Nothing needs to be written to store them; the only open question is the link target (section 4).
9. **Tooling limits the creation path** (section 6.4): `wit_work_item_write` `create` accepts arbitrary fields (tags, acceptance criteria, markdown format) but no parent argument; `add_child` sets the parent but accepts only title, description, area and iteration (no tags, no acceptance criteria). Parent-first creation therefore needs either create-then-link or add_child-then-update.

## 2. Hierarchy inventory (question 1)

### 2.1 Conventions confirmed

| Convention | Rule | Evidence |
|---|---|---|
| CC-1 ID scheme | Epic `EP-AZ-nn` / `EP-NET-nn`; Feature `FT-AZ-nn` / `FT-NET-nn`; Story `US-AZ-nnn` / `US-NET-nnn`; experiment `MVE-AZ-01` / `MVE-NET-01`; pairing `PAIR-01..09`. IDs never reused or renumbered. | `backlog.md` section 3.1, lines 49-59; `README.md` line 105 |
| CC-2 Item block | Heading `EP-/FT-/US-... — title`, then lines `Tags:` `Type:` `MoSCoW:` `Rank:` `Parent:` `Source:` `Release:` (+ `Paired story (other track):` on 27 Azure and 35 .NET stories; `Reason not planned:` on the 3 unplanned Azure features), then for a story the *As a ... I want ... so that ...* sentence and `Acceptance criteria` with `* AC1.` lines. | `backlog.md` section 3.2, lines 61-78; parser confirms 7 of 7 required lines on all 232 items |
| CC-3 Tags | `nw-workshop`; one of `track-azure` / `track-dotnet`; release tag `azure-r1..3` / `dotnet-r1..3` on planned features and stories only. Lowercase, hyphenated. Epics: track tag only. | `backlog.md` section 3.3, lines 80-105; ES-28, ES-30, ES-31, ES-39 |
| CC-4 Priority | MoSCoW (Must / Should / Could; no Won't used) plus Rank (one whole number per feature, unique per track, inherited by stories; rank order equals release order). | `backlog.md` section 3.4, lines 107-124 |
| Title prefix | The docs say the participant prefix is unknown (OPN-09, `backlog.md` lines 104, 138) and that the title is "backlog title with the backlog ID" (line 147). No title carries a prefix. The user has now supplied `wk-` and chosen Azure DevOps, which answers OPN-09 for this run (record it; owner Lena Varga). | `backlog.md` lines 103, 138, 148; ES-28 |

Note on CC-1 to CC-4: the labels "CC-1..CC-4" are not literally present in `backlog.md`; the four conventions above are what sections 3.1 to 3.4 define. `OPEN:` confirm with Lena Varga that this mapping is what she means by CC-1..CC-4.

### 2.2 Counts (verified by parser; equal to `backlog.md` lines 200-216)

| Track | Epics | Features | Stories | Items | Features planned / unplanned | Stories planned / unplanned | Acceptance criteria |
|---|---|---|---|---|---|---|---|
| `track-azure` | 12 | 27 | 71 | 110 | 24 / 3 | 68 / 3 | 209 |
| `track-dotnet` | 15 | 31 | 76 | 122 | 28 / 3 | 71 / 5 | 256 |
| Total | 27 | 58 | 147 | **232** | 52 / 6 | 139 / 8 | 465 |

| Release tag | Features | Stories | Items with tag | Stories Must / Should / Could | Release file | Agrees with backlog tags |
|---|---|---|---|---|---|---|
| `azure-r1` | 10 | 25 | 35 | 21 / 4 / 0 | `releases/azure-r1.md` lines 34-66 | yes, same 25 story IDs |
| `azure-r2` | 6 | 21 | 27 | 21 / 0 / 0 | `releases/azure-r2.md` | yes |
| `azure-r3` | 8 | 22 | 30 | 20 / 2 / 0 | `releases/azure-r3.md` | yes |
| `dotnet-r1` | 9 | 22 | 31 | 21 / 1 / 0 | `releases/dotnet-r1.md` | yes |
| `dotnet-r2` | 14 | 36 | 50 | 33 / 3 / 0 | `releases/dotnet-r2.md` | yes |
| `dotnet-r3` | 5 | 13 | 18 | 0 / 10 / 3 | `releases/dotnet-r3.md` | yes |
| Planned total | 52 | 139 | 191 | 116 / 20 / 3 (planned stories; with the 8 unplanned stories: 120 / 23 / 4) | | |
| Unplanned (track tag only) | 6 | 8 | 14 | stories: Must 4, Should 3, Could 1 | `backlog.md` lines 218-229 | |
| Epics (track tag only) | | | 27 | Azure 11 Must + 1 Should; .NET 12 Must + 2 Should + 1 Could | | |

Item totals: 191 planned + 14 unplanned features/stories + 27 epics = 232. Per-release story counts equal the `Release:` field, the `Tags:` line and the release-file story tables for all six releases *(verified)*.

### 2.3 Violations and flags (all verified)

| Check | Result |
|---|---|
| Missing field line (Tags, Type, MoSCoW, Rank, Parent, Source, Release) | none in 232 items |
| Exactly one track tag, correct for the file | pass for 232 |
| Epic carrying a release tag | none |
| Item with more than one release tag, or a release tag of the other track | none |
| Story release equals its feature's release | pass for 147 |
| Item needing both tracks (ES-30 split rule) | none. No item carries both track tags; 9 needs are already split (PAIR-01..09, section 5). |
| Story without acceptance criteria | none. Distribution: Azure 6 stories with 2 AC, 63 with 3, 2 with 4; .NET 8 with 2, 37 with 3, 27 with 4, 3 with 5, 1 with 6. |
| AC not in Given / When / Then form | none |
| Item with no source identifier of any kind | none |
| Item with `BR/NFR: none` (pure enabler: only CS-, ES-, C-, SM-) | 31 per track in the `Source:` line: 4 epics, 8 features, 19 stories per track (counted per item text). The description still carries `BR/NFR: none` plus its `CS-/ES-/C-` IDs. **OPEN:** does ES-29 ("source identifiers (BR-, NFR-) in its description") accept an explicit `BR/NFR: none`? Owner: Lena Varga. |
| `BR/NFR: none` but the same line cites NFR/BR | US-AZ-006 (NFR-05), US-AZ-011 (NFR-03), US-AZ-019 (NFR-05) at lines 254, 476, 1323 of `backlog-azure.md`; US-NET-070 (BR-10) at line 1432 of `backlog-dotnet.md`. Minor wording inconsistency in approved docs; publish verbatim or fix in the docs first (OPEN, owner Lena Varga). |
| `Source:` line without the `BR/NFR:` label | 31 Azure items (EP-AZ-04, 05, 12 and their features and stories, for example line 576) list `BR-13, ...` directly instead of `BR/NFR: BR-13; ...`. Content is complete; format differs. No .NET item. |
| Story MoSCoW lower than its feature | US-AZ-012, US-AZ-023, US-AZ-057 (Should under a Must feature; ASM-701, `backlog.md` line 342). Accepted by the docs. |

### 2.4 Story inventory (verbatim IDs; title is the heading at the line given; truncated at about 70 characters here)

Format: `Epic` lines: title, MoSCoW+Type (M/S/C, E=Enabler F=Feature), rank, BR/NFR, heading line. `Feature` lines add release (`unpl` = unplanned). Story lines: `ID|title|MoSCoW+Type|release|AC count|BR/NFR in Source|heading line`. "BR/NFR" shows `none` for pure enablers, `(+X)` where "none" is followed by an NFR. Source files: Azure `docs/product/backlog-azure.md`, .NET `docs/product/backlog-dotnet.md`.

#### Azure (`track-azure`) - 12 epics, 27 features, 71 stories

```
EP AZ-01 Landing zone and governance |ME|rk1|NFR-03|111
FT AZ-01 Subscription layout, region and EU-only guard |r1|ME|rk1|NFR-03|123
 AZ-001|Define the subscription and resource-group layout for `tst` and `prd`|ME|r1|AC3|NFR-03|133
 AZ-002|Allow only EU regions for every resource|ME|r1|AC3|NFR-03|151
FT AZ-02 Naming and tagging standard as code |r1|ME|rk2|none|169
 AZ-003|Provide one naming module for all resource names|ME|r1|AC3|none|179
 AZ-004|Put the four mandatory tags on every resource|ME|r1|AC3|none|197
FT AZ-03 Bicep skeleton with AVM and local validation |r1|ME|rk3|none|215
 AZ-005|Create one `main.bicep` and one `.bicepparam` file per environment|ME|r1|AC3|none|225
 AZ-006|Validate the infrastructure code locally and keep review evidence|ME|r1|AC3|none(+NFR-05)|247
EP AZ-02 Hybrid connectivity to Lyon and Antwerp |ME|rk4|none|265
FT AZ-04 Test-environment network, private DNS and links to Lyon and Antwerp |r1|ME|rk4|none|277
 AZ-007|Create the `tst` virtual network, subnets and private DNS zones|ME|r1|AC3|none|287
 AZ-008|Connect the `tst` network to Lyon with a site-to-site VPN|ME|r1|AC3|NFR-05|307
 AZ-009|Connect Azure to the Antwerp SFTP server without going through Lyon|ME|r1|AC3|none|325
FT AZ-17 Production network and connectivity |r3|ME|rk17|BR-13|345
 AZ-047|Create the `prd` network and the VPN to Lyon|ME|r3|AC3|BR-13, NFR-05|355
 AZ-048|Keep the Antwerp path for production independent of Lyon and alert on a down tunnel|ME|r3|AC3|BR-13|373
FT AZ-26 Outbound e-mail path from Azure |unpl|CE|rk26|none|391
 AZ-070|Provide a reachable e-mail relay or service for Azure-hosted applications|CE|unpl|AC2|none|403
EP AZ-03 Application hosting |ME|rk5|NFR-01|425
FT AZ-05 Test-environment web hosting |r1|ME|rk5|NFR-01|439
 AZ-010|Create the `tst` hosting plan and web app|ME|r1|AC3|NFR-01|449
 AZ-011|Serve `tst` over HTTPS with a host name parameter|ME|r1|AC2|none(+NFR-03)|469
 AZ-012|Keep the hosting free of a session cache until the draft-order change is decided|SE|r1|AC2|NFR-01|488
FT AZ-18 Production web hosting |r3|ME|rk18|NFR-01|508
 AZ-049|Create the `prd` hosting plan and web app|ME|r3|AC3|NFR-01, NFR-03|518
 AZ-050|Serve `prd` over HTTPS and plan the DNS switch for the cutover|ME|r3|AC3|BR-13|536
 AZ-051|Check the `prd` hosting size against today's load|ME|r3|AC3|NFR-01|556
EP AZ-04 Database migration |MF|rk11|BR-13, NFR-06, NFR-03|576
FT AZ-11 Database assessment, target decision and `tst` database |r2|MF|rk11|BR-13, NFR-03, NFR-05|590
 AZ-026|Assess `NorthwindOrders` for an Azure SQL target|MF|r2|AC3|BR-13|600
 AZ-027|Record the decision on the Azure SQL target|MF|r2|AC3|BR-13, NFR-06, NFR-03|622
 AZ-028|Write the `tst` database as code|MF|r2|AC3|NFR-03, NFR-05, BR-13|642
FT AZ-12 Migration method, checks and Sunday-window runbook |r2|MF|rk12|BR-13, NFR-06|660
 AZ-029|Choose the migration method and estimate the time inside the window|MF|r2|AC3|BR-13|670
 AZ-030|Check that the data is the same after the copy|MF|r2|AC3|BR-13, NFR-08|692
 AZ-031|Check time handling on the target database and host|MF|r2|AC3|BR-13, NFR-08|710
 AZ-032|Write the Sunday-window cutover runbook with go/no-go points and rollback|MF|r2|AC3|BR-13, NFR-01|732
 AZ-033|Prepare the `tst` rehearsal procedure and result record|MF|r2|AC3|BR-13|750
EP AZ-05 StockPilot exchange in Azure |MF|rk13|BR-13|770
FT AZ-13 StockPilot export in Azure |r2|MF|rk13|BR-13|790
 AZ-034|Write the export contract as a testable specification with a golden file|MF|r2|AC3|BR-13|800
 AZ-035|Build a contract-preserving export job|MF|r2|AC4|BR-13, NFR-05|821
 AZ-036|Run the export at 02:00 Central European time, also on clock-change nights|MF|r2|AC3|BR-13|845
FT AZ-14 StockPilot import, Antwerp transfer and failure alerts |r2|MF|rk14|BR-13|866
 AZ-037|Build a contract-preserving import job for `shipments.csv`|MF|r2|AC3|BR-13, NFR-08|876
 AZ-038|Transfer the files between the Azure job and the Antwerp SFTP server|MF|r2|AC4|BR-13, NFR-05|899
 AZ-039|Alert when the nightly exchange fails|MF|r2|AC3|BR-13, BR-04|919
EP AZ-06 Invoice storage and access |ME|rk15|none|942
FT AZ-15 Invoice storage and access |r2|ME|rk15|none|956
 AZ-040|Record the decision: invoices in Azure storage or read over the VPN|ME|r2|AC3|none|966
 AZ-041|Create the invoice storage account with private access and read-only access for the web app|ME|r2|AC3|NFR-03, NFR-05|987
 AZ-042|Give the finance system a way to keep writing invoices|ME|r2|AC3|none|1006
 AZ-043|Copy the invoice archive once and verify it|ME|r2|AC3|BR-13|1025
EP AZ-07 Identity, secrets and access |ME|rk6|NFR-05, NFR-04|1044
FT AZ-06 Secrets store and managed identity for `tst` |r1|ME|rk6|NFR-05|1056
 AZ-013|Create the `tst` Key Vault with a private endpoint|ME|r1|AC3|NFR-05|1066
 AZ-014|Give the web app a managed identity that can read secrets and reach the database without a password|ME|r1|AC3|NFR-05|1084
 AZ-015|Check that no secret is in the infrastructure code or parameter files|ME|r1|AC3|NFR-05|1103
FT AZ-07 Staff sign-in prerequisites |r1|ME|rk7|NFR-04|1121
 AZ-016|List the Microsoft Entra prerequisites for staff sign-in|ME|r1|AC3|NFR-04|1131
 AZ-017|Add staff sign-in settings to the `tst` hosting as parameters|ME|r1|AC3|NFR-04, NFR-05|1154
FT AZ-19 Production secrets, database identity and staff sign-in |r3|ME|rk19|NFR-05, NFR-04|1173
 AZ-052|Create the `prd` Key Vault and managed identity|ME|r3|AC3|NFR-05|1183
 AZ-053|Connect the `prd` database to the web app without a password|ME|r3|AC3|NFR-05|1202
 AZ-054|Set the `prd` staff sign-in settings|ME|r3|AC3|NFR-04|1221
FT AZ-25 Azure side of customer identity |unpl|ME|rk25|NFR-04|1240
 AZ-069|Provide the Azure settings for the chosen customer identity provider|ME|unpl|AC3|NFR-04|1252
EP AZ-08 Observability and operations |ME|rk8|NFR-01|1273
FT AZ-08 Monitoring and availability alerts for `tst` |r1|ME|rk8|NFR-01|1285
 AZ-018|Create one Log Analytics workspace for `tst` and send diagnostics from every resource|ME|r1|AC3|none|1295
 AZ-019|Create Application Insights for the `tst` web app|ME|r1|AC3|none(+NFR-05)|1316
 AZ-020|Alert when `tst` is down during business hours|ME|r1|AC3|NFR-01|1335
FT AZ-20 Production monitoring and availability alerts |r3|ME|rk20|NFR-01|1355
 AZ-055|Create the `prd` Log Analytics workspace and Application Insights|ME|r3|AC3|none|1365
 AZ-056|Alert on downtime and measure availability against 99.5 % in production|ME|r3|AC3|NFR-01|1384
 AZ-057|Add the operations workbook and extra alerts|SE|r3|AC2|none|1402
EP AZ-09 Backup, recovery and disaster recovery |ME|rk16|NFR-06, NFR-08|1419
FT AZ-16 Backup and recovery design, restore test and retention check |r2|ME|rk16|NFR-06, NFR-08|1433
 AZ-044|Design backup and recovery to meet RPO 1 hour and RTO 4 hours|ME|r2|AC3|NFR-06|1443
 AZ-045|Prepare the restore test and its result record|ME|r2|AC3|NFR-06|1463
 AZ-046|Check retention for the 7-year order audit data|ME|r2|AC3|NFR-08|1481
FT AZ-21 Production backup and recovery |r3|ME|rk21|NFR-06, NFR-08|1502
 AZ-058|Configure `prd` backup and retention from the design|ME|r3|AC3|NFR-06, NFR-08|1512
 AZ-059|Write the disaster-recovery runbook and verify one restore in production|ME|r3|AC3|NFR-06|1531
FT AZ-27 Secondary-region copy (conditional) |unpl|SE|rk27|NFR-06, NFR-03|1549
 AZ-071|Add a secondary EU region copy of the order data if OPN-503 requires it|SE|unpl|AC3|NFR-06, NFR-03|1561
EP AZ-10 Cost control |ME|rk9|none|1579
FT AZ-09 Cost model and C-04 evidence |r1|ME|rk9|none|1591
 AZ-021|Build the priced bill of materials for `prd` plus `tst`|ME|r1|AC3|none|1601
 AZ-022|Record the C-04 verdict and the decision when the result is mixed or a fail|ME|r1|AC3|none|1621
 AZ-023|Show the saving from stopping the old licences and ESU payments|SE|r1|AC2|none|1641
FT AZ-22 Budgets and cost alerts |r3|SE|rk22|none|1660
 AZ-060|Set budgets and alerts for `prd` and `tst`|SE|r3|AC3|none|1670
EP AZ-11 Deployment pipeline (design) |SE|rk10|none|1690
FT AZ-10 Deployment pipeline design |r1|SE|rk10|none|1702
 AZ-024|Design the deploy pipeline stages|SE|r1|AC3|none|1712
 AZ-025|Design the pipeline identity so that no secret is stored|SE|r1|AC3|NFR-05|1733
EP AZ-12 Cutover and decommission |MF|rk23|BR-13, SM-07|1752
FT AZ-23 Production cutover |r3|MF|rk23|BR-13|1764
 AZ-061|Announce the freeze and the window to everyone affected|MF|r3|AC3|BR-13|1776
 AZ-062|Execute the production cutover inside the Sunday window|MF|r3|AC3|BR-13|1796
 AZ-063|Verify the first StockPilot night run after the cutover|MF|r3|AC3|BR-13|1814
 AZ-064|Set the rules for using a fallback window|MF|r3|AC3|BR-13|1833
FT AZ-24 Decommission and exit from Lyon |r3|MF|rk24|BR-13, SM-07|1851
 AZ-065|Support production after go-live|MF|r3|AC3|BR-13|1861
 AZ-066|Check that nothing still depends on Lyon and remove the VPN|MF|r3|AC3|BR-13|1881
 AZ-067|Switch off `NWWEB01` and `NWSQL01` and confirm SM-07 is 0|MF|r3|AC3|SM-07, NFR-08, NFR-03 (no BR)|1903
 AZ-068|Record the end of the extended security update payments|MF|r3|AC2|none cited (C-02, SM-07)|1923
```

Azure epic-level Source (from the `Source:` line of each epic): EP-AZ-01 NFR-03; EP-AZ-02 none; EP-AZ-03 NFR-01; EP-AZ-04 BR-13, NFR-06, NFR-03; EP-AZ-05 BR-13; EP-AZ-06 none; EP-AZ-07 NFR-05, NFR-04; EP-AZ-08 NFR-01; EP-AZ-09 NFR-06, NFR-08; EP-AZ-10 none; EP-AZ-11 none; EP-AZ-12 BR-13, SM-07. Each also lists C-, CS-, ES- identifiers in the `Source:` line.

#### .NET (`track-dotnet`) - 15 epics, 31 features, 76 stories

```
EP NET-01 Modernise Order Desk to .NET 10 |ME|rk1|none|124
FT NET-01 Core on `net10.0` in one solution |r1|ME|rk1|none|136
 NET-001|Convert `Northwind.OrderDesk.Core` to an SDK-style project on `net10.0`|ME|r1|AC4|none|146
 NET-002|Keep one solution and the three projects|ME|r1|AC3|none|165
FT NET-04 Port `Web` to ASP.NET Core MVC in place |r1|ME|rk4|none|183
 NET-007|Host `Web` on ASP.NET Core with the same URLs|ME|r1|AC3|none|193
 NET-008|Port the controllers and views and replace `ServiceFactory` with dependency injection|ME|r1|AC4|none|211
 NET-009|Keep anti-forgery checks, the sign-in default and the error page|ME|r1|AC3|none|230
FT NET-09 One explicit business clock |r1|SE|rk9|none|248
 NET-022|Set the order date from one clock in the business time zone|SE|r1|AC4|none|258
EP NET-05 Tests and CI build |ME|rk2|none|277
FT NET-02 Existing tests keep their assertions |r1|ME|rk2|none|289
 NET-003|Move `Tests` to `net10.0` and keep all 28 tests with unchanged assertions|ME|r1|AC4|none|299
 NET-004|Pin the pricing rules with a guard test|ME|r1|AC4|none|318
FT NET-03 Continuous-integration build and test |r1|ME|rk3|none|337
 NET-005|Add a build that restores, builds and tests on every change|ME|r1|AC3|none|347
 NET-006|Publish the web build output as one named artefact, without deploying|ME|r1|AC3|none|366
EP NET-02 Configuration and secrets |ME|rk5|NFR-05|385
FT NET-05 Configuration without `ConfigurationManager` |r1|ME|rk5|NFR-05|397
 NET-010|Read settings through the options pattern|ME|r1|AC4|NFR-05|407
 NET-011|Connect to the database without a password in any file|ME|r1|AC4|NFR-05|427
 NET-012|Add a check that no secret is committed|ME|r1|AC3|NFR-05|447
EP NET-03 Logging |ME|rk6|none|466
FT NET-06 Logging through `ILogger<T>` |r1|ME|rk6|none|478
 NET-013|Implement the logger seam over `ILogger<T>` and remove the Event Log|ME|r1|AC4|none|488
 NET-014|Log unhandled web errors through the same logger|ME|r1|AC3|none|508
 NET-015|Choose the log destination and level by configuration only|ME|r1|AC3|none|527
EP NET-04 Draft-order state |ME|rk7|none|546
FT NET-07 Draft order without in-process session |r1|ME|rk7|none|558
 NET-016|Make the draft order save and restore without loss|ME|r1|AC3|none|568
 NET-017|Keep the draft in a replaceable store that is private to the signed-in user|ME|r1|AC5|none|587
 NET-018|Expire an idle draft after 60 minutes|ME|r1|AC3|none|608
EP NET-06 Staff sign-in with Entra ID |ME|rk8|NFR-04|627
FT NET-08 Staff sign-in with Microsoft Entra ID |r1|ME|rk8|NFR-04|639
 NET-019|Replace Windows authentication with Microsoft Entra ID sign-in for staff|ME|r1|AC4|NFR-04|649
 NET-020|Keep the signed-in name as the "created by" and "changed by" value|ME|r1|AC3|NFR-04, NFR-08|669
 NET-021|Sign out and refuse an outside return address|ME|r1|AC3|NFR-04|688
EP NET-07 Customer identity and company scoping |MF|rk10|BR-01, NFR-04|707
FT NET-10 Portal foundations and the identity decision record |r2|ME|rk10|NFR-04|719
 NET-023|Record the decision on the customer identity provider|ME|r2|AC4|NFR-04|729
 NET-024|Add a customer area to the existing `Web` project|ME|r2|AC3|none|749
FT NET-11 Customer sign-in, provider-neutral |r2|MF|rk11|BR-01, NFR-04|767
 NET-025|Sign in a customer user with an identity managed outside the application|MF|r2|AC4|BR-01, NFR-04|777
 NET-026|Keep staff identities and customer identities apart|MF|r2|AC3|BR-01, NFR-04|797
FT NET-12 Company scoping on the server |r2|MF|rk12|BR-01, NFR-04|816
 NET-027|Map each customer user to exactly one company|MF|r2|AC4|BR-01, NFR-04|826
 NET-028|Show only the signed-in company's orders in the list and the detail|MF|r2|AC3|BR-01|846
 NET-029|Refuse an order of another company in a way that does not reveal it|MF|r2|AC4|BR-01|865
 NET-030|Scope copy, pricing and submit to the signed-in company|MF|r2|AC3|BR-01, BR-05|885
 NET-031|Keep the staff-only actions away from customer users|MF|r2|AC4|BR-01, BR-04|904
FT NET-29 Provider-specific identity configuration |unpl|ME|rk29|NFR-04|926
 NET-072|Configure the chosen customer identity provider|ME|unpl|AC2|NFR-04|936
EP NET-08 Orders: list, detail and status |MF|rk13|BR-02, BR-03, BR-04, NFR-02|954
FT NET-13 Order list, last 24 months |r2|MF|rk13|BR-02, NFR-02|966
 NET-032|List the company's orders of the last 24 months|MF|r2|AC4|BR-02|976
 NET-033|Page the list|MF|r2|AC4|BR-02, NFR-02|995
FT NET-14 Order detail |r2|MF|rk14|BR-03, BR-12, NFR-02|1014
 NET-034|Open an order and see its lines, prices, address and status|MF|r2|AC3|BR-03, BR-12|1024
 NET-035|Keep staff-only data off the customer page|MF|r2|AC3|BR-03, BR-10|1042
FT NET-15 Order status |r2|MF|rk15|BR-04|1060
 NET-036|Show the status as one of six values|MF|r2|AC3|BR-04|1070
 NET-037|Show the status as it is in Order Desk now, with a note about the nightly delay|MF|r2|AC3|BR-04|1088
EP NET-09 Reorder and submit |MF|rk16|BR-05, BR-06, BR-10, BR-12|1106
FT NET-16 Reorder by copying an order |r2|MF|rk16|BR-05|1118
 NET-038|Copy a previous order into a draft|MF|r2|AC3|BR-05|1128
 NET-039|Change quantities and remove lines before submitting|MF|r2|AC4|BR-05|1146
 NET-040|Handle a product that is no longer active, line by line|MF|r2|AC3|BR-05|1165
FT NET-17 Negotiated prices in the draft |r2|MF|rk17|BR-12|1183
 NET-041|Show the customer's own price on each draft line|MF|r2|AC5|BR-12|1193
 NET-042|Make the saved order match the preview|MF|r2|AC2|BR-12|1213
FT NET-18 Submit a portal order |r2|MF|rk18|BR-06, BR-10|1230
 NET-043|Submit the draft as an order with status Received|MF|r2|AC5|BR-06|1240
 NET-044|Set the channel Portal on the server|MF|r2|AC3|BR-10, NFR-08|1260
 NET-045|Refuse a submit that breaks an order rule, with a clear message|MF|r2|AC3|BR-06|1278
FT NET-19 Staff see the order channel |r2|MF|rk19|BR-10|1296
 NET-046|Show the channel of every order to staff|MF|r2|AC3|BR-10|1306
 NET-047|Stop staff from entering an order with the channel Portal|MF|r2|AC2|BR-10|1324
EP NET-14 Audit and measures |MF|rk20|NFR-08, BR-10, SM-01..SM-04|1341
FT NET-20 Audit coverage for every order change |r2|MF|rk20|NFR-08, BR-10|1353
 NET-048|Record the channel on every status change|MF|r2|AC4|NFR-08|1363
 NET-049|Prove that every order change from the code is audited|MF|r2|AC4|NFR-08, BR-10|1383
 NET-050|Make sure no code removes audit rows|MF|r2|AC3|NFR-08|1403
FT NET-28 Success-measure figures from the portal |r3|SF|rk28|none|1422
 NET-070|Show staff the share of orders placed through the portal|SF|r3|AC4|none(+BR-10)|1432
 NET-071|Count portal order views and invoice downloads as inputs for SM-02 and SM-04|SF|r3|AC3|none|1451
FT NET-31 Audit gaps in the StockPilot SQL scripts |unpl|MF|rk31|NFR-08|1469
 NET-075|Audit the move from Confirmed to Picking in the export procedure|MF|unpl|AC3|NFR-08|1479
 NET-076|Write an audit row on import only for orders that changed|MF|unpl|AC3|NFR-08|1498
EP NET-12 Language and accessibility |MF|rk21|BR-11, NFR-07|1517
FT NET-21 French and English |r2|SF|rk21|BR-11|1529
 NET-051|Keep all portal text in French and English resource files|SF|r2|AC3|BR-11|1539
 NET-052|Let the user choose the language and remember it|SF|r2|AC3|BR-11|1557
 NET-053|Show statuses, dates and amounts in the chosen language|SF|r2|AC4|BR-11, BR-04|1575
FT NET-22 WCAG 2.2 level AA |r2|MF|rk22|NFR-07|1594
 NET-054|Make the list and detail pages meet WCAG 2.2 level AA|MF|r2|AC6|NFR-07|1604
 NET-055|Make the order form and the messages accessible|MF|r2|AC4|NFR-07|1625
 NET-056|Put the accessibility check in the definition of done|MF|r2|AC2|NFR-07|1644
FT NET-30 Dutch language |unpl|SF|rk30|BR-11|1661
 NET-073|Add Dutch resource files and the Dutch language choice|SF|unpl|AC2|BR-11|1671
 NET-074|Show statuses, dates and amounts in Dutch|SF|unpl|AC2|BR-11, BR-04|1688
EP NET-15 Performance proof |ME|rk23|NFR-02|1705
FT NET-23 Response-time proof for the order list and detail |r2|ME|rk23|NFR-02|1717
 NET-057|Generate repeatable load data|ME|r2|AC3|NFR-02|1727
 NET-058|Prove the 2-second response time for 95 % of list and detail requests|ME|r2|AC4|NFR-02|1745
EP NET-10 Invoices |SF|rk24|BR-07|1764
FT NET-24 Invoice source and year rule |r3|SE|rk24|BR-07|1776
 NET-059|Read invoices through a configured invoice source|SE|r3|AC4|BR-07|1786
 NET-060|Make the invoice-year rule one named, tested place|SE|r3|AC3|BR-07|1806
FT NET-25 Invoice download |r3|SF|rk25|BR-07|1825
 NET-061|Download the PDF invoice of a Delivered order|SF|r3|AC3|BR-07|1835
 NET-062|Handle an invoice that is missing or cannot be read|SF|r3|AC2|BR-07|1854
EP NET-11 Customer administration |SF|rk26|BR-08|1872
FT NET-26 Customer administration |r3|SF|rk26|BR-08|1884
 NET-063|Let staff designate a customer administrator|SF|r3|AC3|BR-08|1894
 NET-064|Show an administrator the users of their own company|SF|r3|AC2|BR-08|1912
 NET-065|Let an administrator invite a user of their own company|SF|r3|AC4|BR-08|1929
 NET-066|Let an administrator remove a user of their own company|SF|r3|AC4|BR-08|1948
EP NET-13 Shipped e-mail |CF|rk27|BR-09|1967
FT NET-27 E-mail when an order is Shipped |r3|CF|rk27|BR-09|1979
 NET-067|Find the orders that became Shipped|CF|r3|AC3|BR-09|1989
 NET-068|Send the Shipped e-mail to the users of the company|CF|r3|AC4|BR-09|2008
 NET-069|Never let a failed e-mail block the order, and send it once|CF|r3|AC3|BR-09|2028
```

Note: the epics appear in file order, not rank order (for example EP-NET-05 sits second, EP-NET-14 sits before EP-NET-12). Orphan check: 0 features without an epic, 0 stories without a feature *(verified)*. EP-NET-14 has stories in `dotnet-r2`, `dotnet-r3` and unplanned; EP-AZ-02, 07, 09 span `azure-r1`, `azure-r3` and unplanned; EP-NET-07 and EP-NET-12 span `dotnet-r2` and unplanned.

## 3. Where story fields live (question 2)

| ADO concept | Source in the docs | Where | Notes for the planner (no invented content) |
|---|---|---|---|
| Title | Heading `##### US-AZ-001 — <title>` | track file heading line | Prefix `wk-` (user, ES-28). Keep the backlog ID in the title (`backlog.md` line 147) so the item traces back and so a duplicate check can search by ID. |
| Description (story) | The one sentence *As a ... I want ... so that ...* plus its `(source: ...)`; the `Source:`, `Release:`, `Parent:`, `Type:`, `MoSCoW:`, `Rank:` lines; optional `Paired story (other track):` line; inline `**OPEN (OPN-nn, owner ...):**` and `**ASSUMPTION (ASM-nn):**` paragraphs (25 Azure stories and 23 .NET stories carry an inline OPEN; 16 Azure and 3 .NET carry an inline ASSUMPTION) | `backlog.md` lines 61-78; story body e.g. `backlog-azure.md` lines 133-149 | ES-29 needs the BR/NFR IDs in the description. `backlog.md` line 148 lists exactly what goes in the description. |
| Acceptance criteria | The `AC1..ACn` list under `Acceptance criteria:`, Given / When / Then, each ending `(source: ...)` | e.g. `backlog-azure.md` lines 140-144 | Field `Microsoft.VSTS.Common.AcceptanceCriteria` exists on User Story only (verified live, section 6). Not on Epic or Feature. |
| Priority | `MoSCoW:` line (Must / Should / Could) | item block | ADO `Microsoft.VSTS.Common.Priority` is 1 to 4. **ASSUMPTION:** a mapping Must=1, Should=2, Could=3 is a choice, not in the docs. **OPEN (owner Lena Varga):** use Priority, or keep MoSCoW only in the description (`backlog.md` line 151 says description unless a validated native field exists). |
| Rank / order | `Rank:` line, one per feature, inherited by stories | item block, `backlog.md` lines 119-124 | ADO `StackRank` is set by backlog order, not written directly. Creating items in rank order (parent first) is the safe way to keep the order; keep `Rank:` in the description. |
| Type (Enabler / Feature) | `Type:` line | item block | Could map to `Microsoft.VSTS.Common.ValueArea` (Architectural / Business). **ASSUMPTION**, not in the docs; description is the documented home. |
| Story points / effort | **Not in the docs.** No `story point` or `effort` field exists; only the word "estimate" appears in prose 11 times in `backlog-azure.md`, 0 in `backlog-dotnet.md`. | whole files | Leave `StoryPoints`, `Effort`, `Business Value` empty. Do not estimate. |
| Dependencies | `Paired story (other track):` line (PAIR-nn plus the other-track story IDs plus the OPN items); `Parent:` line; no dependency field | 27 Azure and 35 .NET stories | Hierarchy via parent link. The pairing is text, not an ADO link: put it in the description. **OPEN (owner Lena Varga):** also add `Related` links between the two halves after both exist? That would be 62 extra link operations and is not required by ES-30. |
| OPEN items / assumptions | Inline bold paragraphs plus tables in each track file (`backlog-azure.md` section 7 line 2001, `backlog-dotnet.md` section 7 line 2103) and `backlog.md` sections 9-10 lines 323-374 | | Keep inline paragraphs in the description verbatim; do not create work items for OPEN items. |
| Epic description | Narrative paragraph after the field lines (12 of 12 Azure, 15 of 15 .NET) | e.g. `backlog-azure.md` line 119 | Epic text lists the releases its features land in. |
| Feature description | Field lines only (26 of 27 Azure and 31 of 31 .NET have no narrative); FT-AZ-25, 26, 27 carry `Reason not planned:` | e.g. `backlog-azure.md` lines 123-131 | A feature description is built only from its field lines and the feature index row in `backlog-azure.md` lines 62-108; do not write new feature prose. |
| Tags | `Tags:` line | item block | ADO `System.Tags` is a semicolon-separated list. Longest tag string is 36 characters. |
| Area / iteration | Not in the docs | | Team default is area `northwind-workshop`, iteration `Iteration 1` (section 6). **OPEN (owner Lena Varga):** use the defaults, or a path per release. |
| Source identifiers (ES-29) | `Source:` line, plus the `(source: ...)` ending of the story sentence and of each AC | item block | Carry verbatim. |

## 4. Document-to-work-item links (question 3)

### 4.1 What each document relates to (from the docs)

| Document | Relates to | Evidence |
|---|---|---|
| `business-requirements.md` (BRD) | BA-01 and BA-02; every business requirement BR-01..BR-13 (section 7, lines 169-187) and NFR-01..NFR-08 (section 8, lines 200-215); constraints C-01..C-06; success measures. Work items reach it only through `traceability.md`: BR to story (Table A, lines 75-95), NFR to story (Table B, lines 97-112), C and SM (Table C, line 114ff). The BRD is a document for the whole set, so the natural link target is **all 27 Epics** (they are the spine that every BR/NFR/C maps to) rather than 232 items. | `traceability.md` sections 4-6; `product-requirements.md` section 7 |
| `product-requirements.md` (PRD) | Same scope; its section 7 (lines 166-209) lists all 27 epics with sources; section 9 the six releases; section 12 the two MVEs; section 13 cross-track dependencies. Link target: **all 27 Epics**; per-release sections 9.2 to 9.7 (lines 293-340) could be linked from the Features of that release if the user wants a finer link. | `product-requirements.md` lines 166-209, 266-342 |
| `mve-azure.md` (MVE-AZ-01) | `track-azure`, BA-01. Hypothesis: Order Desk production plus one test environment on Azure for at most EUR 1,500 a month meeting NFR-01, NFR-03, NFR-06 (C-04, ES-20..ES-26). Gate for release `azure-r1` (ASM-202). Related items: **EP-AZ-10** (Cost control; `backlog-azure.md` line 1589 names it), **FT-AZ-09** and its stories **US-AZ-021, US-AZ-022** (the C-04 verdict is recorded in US-AZ-022; `azure-r1.md` line 109), **EP-AZ-11 / FT-AZ-10** (the MVE feeds the pipeline design, `mve-azure.md` section 9.1, lines 285-297), and the release gate on all `azure-r1` items. | `mve-azure.md` lines 24-49, 285-310; `releases/azure-r1.md` lines 107-115 |
| `mve-dotnet.md` (MVE-NET-01) | `track-dotnet`, BA-02. Tests BR-01, BR-06, BR-10, BR-12, C-05, NFR-08, CS-01/02/18/20 and ES-14/18/19 (`mve-dotnet.md` lines 32-57). Gate for `dotnet-r1`, and informs `dotnet-r2` (lines 237-245). Related items: **EP-NET-01** (modernise to .NET 10), **EP-NET-05** (tests and CI), **EP-NET-07** (customer identity and company scoping, SQL-level scoping measure M11) and the `dotnet-r1` features; no story cites MVE-NET-01 by ID (grep: the only `MVE-NET-01` mentions are in `backlog.md`, `releases/dotnet-r*.md`, `README.md`). | `mve-dotnet.md` lines 32-57, 237-247; `releases/dotnet-r1.md` line 107 |

Rules the docs set for MVEs: "An MVE is not a backlog item and carries no release tag" (`mve-azure.md` line 11). **Do not create MVE work items** and do not tag the links with a release.

`ASSUMPTION:` the item-level mapping above (which Epics/Features each document is linked to) is the researcher's reading of the docs, not an instruction in them. **OPEN (owner Lena Varga):** confirm "BRD and PRD linked to all 27 Epics; MVE-AZ-01 linked to EP-AZ-10, FT-AZ-09, US-AZ-021, US-AZ-022, EP-AZ-11; MVE-NET-01 linked to EP-NET-01, EP-NET-05, EP-NET-07".

### 4.2 Feasible link targets (docs are in Git; the brief said they are not)

| Option | State found (read-only) | Feasible now? |
|---|---|---|
| A. GitHub blob URL on `origin` (`https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/<file>.md`, or tag-pinned `.../blob/product/azure-r1/docs/product/<file>.md`) | `origin/main` contains the 15 product files; all six tags are on the remote (`git ls-remote`). A curl probe of two URLs returned HTTP 503 (inconclusive; the repo may be private). | Probably, if the repo is readable by the ADO users. **OPEN:** is the GitHub repo public or visible to the people who use the board? Owner: Ahmed Benali (IT Manager, platform access). Hyperlink relation supported by `wit_work_item_link_write` `link` with `linkType: hyperlink` and `url`. |
| B. ADO repo file URL (`https://dev.azure.com/waelconsulting/northwind-workshop/_git/northwind-workshop?path=/docs/product/<file>.md`) | The ADO repo `northwind-workshop` exists but reports `size: 0` (empty). No `docs/product/` there. | No, not until the docs are pushed to the ADO repo. That is a separate write (push), out of scope of this preview. **OPEN:** does the user want the docs pushed to the ADO repo? Owner: Lena Varga (requester). |
| C. ADO project wiki page | Project wiki `northwind-workshop.wiki` exists (branch `wikiMaster`) with no pages. | Only after creating wiki pages (a write via `wiki_upsert_page`). **OPEN** as B. |
| D. Attachment (`wit_work_item_attachment_upload` then `..._attachment_link`) | Tools exist. Attaches a copy of the file to the item. | Feasible, but creates copies that drift from `docs/product/` and are not the "agreed documentation location" (ES-07). Not recommended; list as fallback. |
| E. Relative path as plain text in a description | Always possible. | Not a clickable link; fallback only. |

`docs/product/` is the agreed location (ES-07, `knowledge-docs/engineering-standards.md` line 31) and the four documents are already there. Recommended preview wording: "no store step needed; link via Option A, tag-pinned to the approved release tag where a release applies, otherwise `main`" and record the choice as OPEN. Decision owner for the link target: **Lena Varga** (product owner and requester; `knowledge-docs/business-case.md` line 134: "owns the product backlog"); technical access: **Ahmed Benali** (IT Manager, line 136); sponsor visibility: Marc Dubois (COO, line 135).

Doc drift to note (approved documents, do not edit in this run): `business-requirements.md` line 15 and `README.md` line 94 still say "no Git repository" / "not a Git repository"; the release files say tags are "local only (not pushed)" while the remote carries them. Reconciling is a documentation change for the product owner (OPN-14-style housekeeping is not an existing OPEN item; this is a new `OPEN:`).

## 5. Cross-track dependencies and the ES-30 split rule (question 4)

* **No item needs both tracks.** All 232 items carry exactly one track tag *(verified)*. The nine cross-track needs are already split into one story per track (`backlog.md` section 7, lines 272-288): PAIR-01 sign-in (US-AZ-016, 017, 054, 069; US-NET-019..021, 023, 025..031, 072), PAIR-02 secrets (US-AZ-014, 052, 053; US-NET-010..012), PAIR-03 logging (US-AZ-018, 019, 055; US-NET-013..015), PAIR-04 invoice PDFs (US-AZ-040..043; US-NET-059..062), PAIR-05 e-mail (US-AZ-070; US-NET-067..069), PAIR-06 build vs deploy (US-AZ-024, 025; US-NET-005, 006), PAIR-07 draft state (US-AZ-012; US-NET-016..018), PAIR-08 audit retention (US-AZ-046, 058; US-NET-048..050), PAIR-09 StockPilot SQL (US-AZ-034..039, 063; US-NET-075, 076 conditional). Counts: 27 Azure and 35 .NET stories carry a `Paired story (other track)` line *(verified)*.
* **Link between halves is an OPEN item, not a condition**; each release file states "This release does not wait for another track" (6 of 6 files *(verified by grep)*; `releases/azure-r1.md` line 96 as example).
* **Cross-track OPEN items** (`backlog.md` section 8, lines 299-321; 13 items): OPN-02, 03, 04, 06, 11, 12, 14, 16, 18, 19, 201, 505, 506. Listed per release: `azure-r1` OPN-02, 03, 12, 506 (`releases/azure-r1.md` lines 96-105); the rest in the other release files' section 6. Two non-cross-track business OPENs sit in the same tables: OPN-01 (`dotnet-r2`) and OPN-05 (`dotnet-r3`). Also OPEN-only links without a `PAIR` key: OPN-505/OPN-601/OPN-701 (US-AZ-031 and US-NET-022) and OPN-08 (US-AZ-051 and US-NET-058) (`backlog.md` lines 290-297).
* **Publishing impact:** do not turn pairings or OPEN items into ADO links or work items unless the user asks. Put the pairing text in the description. If the user wants Related links between halves, that adds up to 62 link calls (OPEN, section 3).
* **Release approval status:** all six releases are recorded as approved 2026-11-26 (`backlog.md` line 21, lines 252-257); the business case itself is still "Approved for discovery. Not yet approved for build" (every doc header). Publishing a plan to a tracker is not building; flag it so the user is aware (`ASSUMPTION:` publishing is allowed on approved releases; the product docs approve the releases, and `README.md` line 97 says publishing "needs its own approval", which the user is giving by asking for the preview and approving the exact changes).

## 6. Azure DevOps side (questions 5)

### 6.1 Read-only checks made (no mutation anywhere)

| Check | Tool (read-only action) | Result |
|---|---|---|
| Project exists | `core_list_projects` | One project: `northwind-workshop`, id `8bc14ed1-0081-41a8-b8b4-6f1d09210169`, WellFormed, Private, revision 24, last update 2026-11-29T23:47Z. Org `waelconsulting` (from `.mcp.json`, `https://mcp.dev.azure.com/waelconsulting`). |
| Existing work items | `wit_query` wiql `SELECT ... FROM WorkItems WHERE [System.TeamProject] = @project` (top 200) | `workItems: []`. **0 work items**. |
| Existing `wk-` or `nw-workshop` items | `search_workitem` text `wk- nw-workshop` | count 0. |
| Teams | `core_list_project_teams` | One team: `northwind-workshop Team` (default). |
| Backlog levels | `wit_backlog list` | Features, Epics (`isHidden: true`), Stories (User Story), Tasks (Task, Bug). Team settings: `backlogVisibilities` Feature=true, Epic=false, Requirement=true; area path `northwind-workshop`; default iteration `Iteration 1`; `bugsBehavior: AsTasks`. |
| Work item types | `wit_work_item get_type` for Epic, Feature, User Story, Product Backlog Item | Epic, Feature, User Story exist. **Product Backlog Item does not exist** (error VS402323). |
| Type states and fields | `get_type` | Epic, Feature, User Story states: New, Active, Resolved, Closed, Removed. User Story has `Microsoft.VSTS.Common.AcceptanceCriteria`, `Microsoft.VSTS.Scheduling.StoryPoints`, `Priority`, `StackRank`, `ValueArea`, `Risk`; no `Effort`, no `BusinessValue`. Epic and Feature have `Effort`, `BusinessValue`, `TimeCriticality`, `Priority`, `StackRank`, `ValueArea`, `Risk`; **no AcceptanceCriteria**. All have `System.Description` and `System.Tags`. Title is required. |
| Repos and wiki | `repo_repository list`; `wiki list_wikis`, `list_pages` | Repo `northwind-workshop` (id `a5eee0e7-b096-46e5-89c5-83f9aa832c9f`, size 0). Project wiki `northwind-workshop.wiki` with 0 pages. |

### 6.2 Process template

The process name is not returned by any read-only tool I could call. The evidence points to **Agile**: states New / Active / Resolved / Closed / Removed, the `User Story` requirement type with `StoryPoints` and `AcceptanceCriteria`, an `Epic` with `Effort`, no `Product Backlog Item`, `bugsBehavior: AsTasks`. It could also be an inherited process derived from Agile. Mark `OPEN:` confirm in Project settings, Process (owner: the org admin; Ahmed Benali can arrange). The preview should say "Agile (inferred from live type metadata)".

Work item type names by process, for the preview (platform knowledge, not in the docs; `ASSUMPTION:`):

| Process | Epic level | Feature level | Story level | Acceptance criteria field | Fits this project? |
|---|---|---|---|---|---|
| Agile | Epic | Feature | User Story | `Microsoft.VSTS.Common.AcceptanceCriteria` | **Yes (verified types exist)** |
| Scrum | Epic | Feature | Product Backlog Item | `Microsoft.VSTS.Common.AcceptanceCriteria` | No (PBI type missing) |
| CMMI | Epic | Feature | Requirement | Not confirmed by me; CMMI Requirement has its own field set | No (not verified; states differ: Proposed/Active/Resolved/Closed) |
| Basic | Epic | (none: Issue) | Issue | none for Issue (Description only) | No (the project has Feature and User Story) |

`backlog.md` line 150 mapped "Epic, Feature, User Story (`needs_review` against the project's process)"; the live check now supports that mapping.

### 6.3 Hierarchy and parent links

Agile hierarchy is Epic > Feature > User Story > Task (the backlog levels above confirm Feature, Epic and Stories levels). Parent-child uses the work item link `System.LinkTypes.Hierarchy`. Creation order must be parents first: 27 Epics, then 58 Features (each needs its Epic's new ID), then 147 Stories (each needs its Feature's new ID). The ADO IDs are assigned on creation, so the preview can show only the backlog ID, never the future ADO ID. The Epics backlog is hidden for the team (`backlogVisibilities.Microsoft.EpicCategory = false`); Epic items can still be created, but they will not show on the team's Epics board until a team admin enables it (`OPEN:` owner: project admin; cosmetic).

### 6.4 Creation tooling (read from tool schemas only; none called)

* `wit_work_item_write` `create`: project, workItemType, `fields[]` of `{name, value, format}`; supports `System.Title`, `System.Tags`, `System.Description`, `Microsoft.VSTS.Common.AcceptanceCriteria` with `format: Markdown` or `Html`. **No parent argument.**
* `wit_work_item_write` `add_child`: `parentId` plus `items[]` of `{title, description, format, areaPath, iterationPath}` only. **No tags, no acceptance criteria.** So `add_child` needs a follow-up `update` per item to set tags and acceptance criteria (extra 205 calls), or use `create` and then `wit_work_item_link_write link`. `linkType` is documented as "defaults to related and supports hyperlink"; **whether it supports `parent` / `child` is not stated** (`OPEN:` for the coordinator to confirm before the plan commits to a path).
* `update` supports a `Test /rev` operation for optimistic concurrency.
* Writes use the Impactful-Action Gate: default to a read-only preview; no create until explicit human approval (`.github/copilot-instructions.md` lines 14-15).

## 7. Risks and assumptions (question 6)

| ID | Risk or assumption | Mitigation or owner |
|---|---|---|
| R1 | **Volume.** 232 creates plus 205 parent links (58 + 147) plus link/hyperlink calls for documents (about 27 + a few for MVEs, up to 232 if every item links to a doc) = roughly 470 to 700 write calls, depending on the path in 6.4. A partial failure leaves a half-built hierarchy. | Create in batches by release and parent first; after each batch run the read-only duplicate/orphan check (R2). The preview should list batches. |
| R2 | **Idempotency and duplicates.** ADO has no unique constraint on title. Re-running creates duplicates. Today the project holds 0 items, so a clean first run is possible. | Put the backlog ID in every title (`wk-US-AZ-001 ...`) and check by WIQL on `System.Tags CONTAINS 'nw-workshop'` and `System.Title CONTAINS '<backlog ID>'` before and after each batch; maintain a local ID-to-ADO-ID map as a plan artifact (outside ADO). |
| R3 | **Title prefix wording.** The user wrote "title starts with `wk-`". ES-28 says "the participant prefix agreed with the facilitator" and lets the planner choose tag or title (OPN-702). Proposed form `wk-US-AZ-001 — <title>` (prefix, then backlog ID, then title) is `ASSUMPTION:`. Max length 114 characters, under the 255 limit (verified; 255 is the ADO title limit, platform knowledge). | Show 3 sample titles in the preview; confirm. Owner: Lena Varga / facilitator. |
| R4 | **Markdown vs HTML.** `System.Description` and `AcceptanceCriteria` are HTML fields. The write tool offers `format: Markdown`, which ADO renders. Whether the markdown hint is accepted on this organisation/project is `OPEN:` until a test create (not allowed in the preview run). Fallback: convert to HTML. The largest story body is 2,626 characters (US-AZ-031), the median about 1,180, far below any plausible field limit; the exact platform limit (I recall about 1 MB for long-text fields) is not verified here, `ASSUMPTION:`. | Preview shows the rendered markdown text. |
| R5 | **Tag handling.** Tags are written `nw-workshop; track-azure; azure-r1` (semicolon list). ADO tags are case-insensitive and are auto-created on first use; the docs mandate lowercase. Per-tag and per-item tag limits are platform facts not verified here (`ASSUMPTION:` three tags per item is far below any limit; longest tag string is 36 characters). 9 distinct tags result: `nw-workshop`, 2 track tags, 6 release tags (`backlog.md` line 153). Tag-creation permission is needed (`OPEN:` owner: project admin). | Run a read-only tag listing check in the plan stage if a tool allows; otherwise note as a risk. |
| R6 | **Release identification in ADO.** `backlog.md` line 145 says Azure DevOps needs only tags, no release container. The user also asked for "release tag when planned". Iteration paths or a Release field are not requested; not creating them. | None. |
| R7 | **Team Epics board hidden** (6.3). | Cosmetic; admin can enable. |
| R8 | **Process not named** (6.2). | Confirm before approval. |
| R9 | **Approval state.** Releases are approved (2026-11-26); the business case is "Approved for discovery, not approved for build" (headers of all docs, for example `backlog.md` line 3). Publishing a backlog to a tracker is not build or deployment (ES-27 forbids deployment, not publishing), `ASSUMPTION:`. | State it in the preview; owner Lena Varga. |
| R10 | **Document drift** (section 4.2): BRD, README, release files still say "no Git repository / tags not pushed". | New `OPEN:` for Lena Varga; do not edit the approved docs in this run. |
| R11 | **`BR/NFR: none` stories and ES-29** (section 2.3). 62 items per both tracks cite no BR or NFR. | Confirm that `none` plus CS/ES/C identifiers meets ES-29. |
| R12 | **Description fidelity.** Feature descriptions have no narrative in the docs (57 of 58). A preview that adds prose to them would be invented content. | Build feature descriptions only from the field lines (and, for FT-AZ-25/26/27, `Reason not planned`). |
| R13 | **Stale counts.** `backlog.md` section 4 says counts are derived as of 2026-11-25 (ASM-703). Re-verified today: all counts unchanged. The workspace commit `6dc3df8` is identical in `docs/product` to the working tree (git status clean for `docs`). | Re-run the parser if the docs change before approval. |
| R14 | **Secrets.** `.mcp.json` holds only the URL; no credential was read or copied. | None. |
| R15 | **Data in PII or business-confidential fields.** The docs name real-looking stakeholders (fictitious per `engineering-standards.md` line 3). Publishing puts names (Lena Varga, Ahmed Benali, Marc Dubois, Julien Moreau, Pieter Janssens) into descriptions via OPEN-item owners. The org is a private project. | Mention in the preview; no action required for a workshop. |

## 8. Open questions (consolidated)

| # | Question | Owner (stakeholder in `business-case.md`) |
|---|---|---|
| Q1 | Confirm Agile as the process of `northwind-workshop` and that `Epic > Feature > User Story` is the intended level mapping (OPN-702 answered). | Org admin via Ahmed Benali (IT Manager) |
| Q2 | Link target for BRD, PRD, MVE-AZ-01 and MVE-NET-01: GitHub blob URL (A), ADO repo after a push (B), ADO wiki (C), or attachment (D)? Is the GitHub repo readable by the board's users? Which work items get each link (4.1)? | Lena Varga (requester, owns the backlog); access: Ahmed Benali |
| Q3 | Title format: `wk-US-AZ-001 — <title>`, and the prefix applies to Epics and Features too (the user said every title)? | Lena Varga / facilitator |
| Q4 | Map MoSCoW to ADO Priority (Must 1, Should 2, Could 3) and Type to ValueArea, or keep both only in the description? | Lena Varga |
| Q5 | Area and iteration: defaults (`northwind-workshop`, `Iteration 1`), or other? | Lena Varga |
| Q6 | Does `BR/NFR: none` plus CS/ES/C satisfy ES-29 for the 62 pure-enabler items? | Lena Varga |
| Q7 | Publish the 14 unplanned features/stories (track tag only, no release tag) with the 191 planned ones, or only the 52 + 139 planned? Request says "approved releases", which excludes them; the docs list them as backlog items without release (ES-31). | Lena Varga |
| Q8 | Should the nine pairings and the OPEN items also become ADO `Related` links or stay in the description text? (extra up to 62 link calls) | Lena Varga |
| Q9 | Does `wit_work_item_link_write` support parent / child link types, or must creation use `add_child` plus `update`? (tool capability, not a business question) | Squad coordinator (test only after approval) |
| Q10 | Does ADO accept `format: Markdown` on Description and Acceptance Criteria for this project? | Squad coordinator (confirm with the first approved item) |
| Q11 | Reconcile approved-document drift: "no Git repository / local-only tags" versus the actual repo and remote. | Lena Varga |
| Q12 | Release-by-release or all-at-once creation? Suggested: Epics first, then by release, so each batch can be checked. | Lena Varga |

Existing open items that stay open and travel in descriptions: OPN-01..OPN-19, OPN-201, OPN-203, OPN-503, OPN-505, OPN-506, OPN-601, OPN-701, OPN-702, OPN-802 (`backlog.md` lines 346-374). OPN-09 (tool and prefix) is answered for this run by the user (Azure DevOps, `wk-`); OPN-702 (native types) is answered by the live type check, subject to Q1 and Q3.

## 9. Planning readiness

**`ready-with-gaps`.** The hierarchy, tags, parents, source IDs and acceptance criteria are complete and consistent, so the Plan stage can build the exact preview of 232 items without inventing content. The gaps are decisions (Q2 to Q8, Q12) and two tool-capability checks (Q9, Q10) that can be tested only after approval or by asking the coordinator. None blocks producing a preview; Q2 (link target) and Q9 (parent-link path) shape the plan.

## 10. Lanes

No `RPI Researcher` lane was dispatched. The evidence is one local document set read with a deterministic parser plus a handful of read-only ADO calls on one organization, a single continuous trace that gains nothing from delegation. Verified by the researcher: file reads, git state (read-only commands), parser recomputation, ADO reads.

| Lane | Wave | Type | Artifact | Status |
|---|---|---|---|---|
| none | n/a | n/a | n/a | not dispatched |

## 11. Method note (reproducibility)

A temporary Python parser (kept outside the repository in `/tmp`, not part of the deliverable) read `backlog-azure.md` and `backlog-dotnet.md`, took every heading `EP-/FT-/US-` under section 4, collected the seven field lines, counted `* ACn.` lines, and compared story release to feature release and parent headings. Release files were compared to the track files by story ID sets. No file in the repository was modified; this artifact is the only file written.
