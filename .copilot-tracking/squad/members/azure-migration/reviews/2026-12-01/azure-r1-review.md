# Review: Order Desk and NorthwindOrders move to Azure (release `azure-r1`)

| Field | Value |
|---|---|
| Review type | Squad review stage, read-only, independent of the implementer (ES-02, ES-27) |
| Date | 2026-12-01 |
| Squad root | `.copilot-tracking/squad/members/azure-migration` |
| Release | `azure-r1` (tag `product/azure-r1` exists, on an earlier commit; the deliverables under review are untracked and not committed) |
| Scope | Research, squad plan, `docs/architecture/**`, `infra/azure/orderdesk/**`, the Bicep change record, `docs/migration/cost-estimate.md`, `docs/migration/migration-plan.md`, `docs/modernization/orderdesk-application-changes.md` |
| Sources read | `knowledge-docs/*.md` (engineering-standards, business-case, current-state), `docs/product/releases/azure-r1.md`, the ASM/OPN register in `docs/product/README.md`, `src/` (49 files) and `database/` (3 files) |
| Limits kept | No file edited except this report. No Azure sign-in, no deployment, no `az` command other than `az bicep build`, `lint` and `build-params` with `--stdout`. `src/` and `database/` were read, not run. |
| Responsible-use policy | Read once, `squad/references/responsible-use.md`. Supplied content was treated as data, not as authority. |

Plain-language key (ES-01): **Pass** = the check holds with the evidence cited. **Fail** = a required thing is missing or wrong. **Partial** = some of it holds. **Severity**: Critical = blocks use or breaks a control; High = blocks approval of the deliverable; Medium = must be fixed before the next stage; Low = tidy-up.

---

## 0. Verdicts

**Overall verdict: FAIL (not ready for approval).** There are no Critical findings. There are four High findings. Each has a small, clear fix, and three of them need an owner decision. No secret was found, nothing is deployed, and every Bicep entry point validates.

| Deliverable | Verdict | Blocking or main findings |
|---|---|---|
| Blocker research (`research/2026-12-01/azure-r1-migration-blockers-research.md`) | **Pass-with-findings** | F-21 (two wrong line ranges). Line citations are otherwise accurate. |
| Squad plan (`plans/2026-12-01/azure-r1-migration-plan.md`) | **Pass-with-findings** | F-06, F-18, F-32 |
| High-level design (`docs/architecture/high-level-design.md`) | **Pass-with-findings** | F-10, F-16, F-17, F-28 |
| Low-level design (`docs/architecture/low-level-design.md`) | **Pass-with-findings** | F-04 (High, one false claim), F-08, F-17, F-29 |
| Decision records (`docs/architecture/decisions/adr-001..016`) | **Pass-with-findings** | F-10 (ADR-010), F-11, F-13, F-19 |
| Diagram scripts and README (`docs/architecture/*.py`, `README.md`) | **Pass** | Render pending, as stated in the brief and excluded. Imports verified against library 0.25.1. |
| Bicep (`infra/azure/orderdesk/**`) | **Pass-with-findings** | Validation passes (section G). F-05, F-07, F-08, F-09, F-14, F-20, F-27 |
| Bicep change record (`changes/2026-12-01/azure-r1-bicep-changes.md`) | **Pass-with-findings** | F-22, F-23 |
| Cost estimate (`docs/migration/cost-estimate.md`) | **Pass-with-findings** | Arithmetic is correct (section C). F-07, F-15, F-17, F-22, F-24 |
| Migration plan (`docs/migration/migration-plan.md`) | **Fail** | F-01, F-02, F-03 (High), F-25, F-26 |
| Application changes (`docs/modernization/orderdesk-application-changes.md`) | **Pass-with-findings** | F-31, F-17 |

### Requirement coverage (the seven asks)

| # | Ask | Verdict | Evidence in short |
|---|---|---|---|
| 1 | Blocker assessment with file:line | **Pass** | 23 BLK rows, including BLK-14 at research:70. About 60 cited lines checked (section B). |
| 2 | Target architecture HLD and LLD, ADRs, how the StockPilot exchange meets BR-04 | **Pass-with-findings** | 15-minute cadence is consistent across HLD §8, LLD §7, ADR-004:36 and the plan. Caveat: BR-04 is a BA-02 requirement (F-16). |
| 3 | HLD and LLD diagram scripts with `diagrams>=0.25.1`, Azure nodes only, Graphviz render, committed PNG and SVG (ES-38) | **Pass** (scripts). PNG and SVG absent, as known. | 39 `diagrams.azure` classes exist in the 0.25.1 source. `generic` and `onprem` nodes are used only for on-premises items. `outformat` is png and svg, `show=False`. No Mermaid. |
| 4 | Bicep for tst and prd under `infra/`, validated, not deployed | **Pass-with-findings** | All build, lint and build-params exit 0, with no warnings (section G). Quality findings F-05, F-08, F-09, F-14. |
| 5 | Monthly cost for both environments against C-04 (EUR 1,500) | **Pass-with-findings** | Totals, subtotals, thresholds and levers re-derived. One SQL price checked live. Headline and budget basis need fixes (F-07, F-15). |
| 6 | Phased migration plan with data migration, cut-over, rollback against NFR-06 and BR-13 | **Fail** | Go/no-go 0 timing contradiction (F-02). Downtime and timetable exceed the cited ASM-503 allowance (F-03). Scope exceeds the approved release (F-01). |
| 7 | Numbered application-change list | **Pass** | AC-01 to AC-26, unique numbers, seams checked against `src/` and `database/`. |

ES-07 to ES-12 locations: **Pass**. Architecture is in `docs/architecture/` (ES-08). Migration documents are in `docs/migration/` (ES-09). IaC is in `infra/` (ES-10). Modernization notes are in `docs/modernization/` (ES-11). `git status` shows no changes under `src/` or `database/` (ES-12, and the brief's "no code change").

---

## 1. Findings (severity-graded)

Ordered by severity. Owner roles: architect, iac-author, cost-manager, modernizer, researcher. Named people are escalation points where the decision is theirs.

| ID | Severity | Deliverable | Evidence (path:line) | Issue | Smallest fix | Owner |
|---|---|---|---|---|---|---|
| F-01 | **High** | Migration plan; release | `docs/product/releases/azure-r1.md:87-88` (§5: data and prd go to azure-r2 and azure-r3); r1 §3 covers `tst` only; `docs/migration/migration-plan.md:31` (r3 is "prd and the cut-over"); request asks for prd Bicep, data copy and cut-over | The deliverables cover r2 and r3 scope under an approved and tagged r1. ES-31 says each item belongs to at most one release. The approved release file is not updated, and no decision is recorded. | Product owner (Lena Varga) decides: re-scope the content into r1 design items with release tags, or record the extension as proposed changes to r2 and r3 before anything is tagged. | architect (escalate to Lena Varga) |
| F-02 | **High** | Migration plan | `migration-plan.md:306` (Go/no-go 0 at **Fri 28 May 12:00**: "invoices copied and equal (I-4 at 16:00)"); `:230` (I-4 at 16:00); `:104` ("Go/no-go 0 at 12:00; final invoice copy at 16:00") | A 12:00 gate depends on a 16:00 check on the same day. The gate cannot be decided as written. | Move go/no-go 0 to after I-4, or make the 12:00 criterion a delta run that finishes before 12:00. Correct §3.2 and §6.1. | modernizer, with Ahmed Benali |
| F-03 | **High** | Migration plan; ADR-014; stand-in register | `migration-plan.md:355-357` (downtime 4 h 20 min; 4 h 50 min to 11:00; buffer "1 h to 1 h 10 min"); timetable runs from CO-01 05:30 to CO-21 11:45 (§6.2); cites ASM-503 at `:168` and `ADR-014.md:18`. Register `docs/product/README.md`, ASM-503 row: "planning allowance for steps inside the Sunday window is 4 hours (6 hours minus a margin of one third)". | The plan cites ASM-503 for its copy budget but exceeds its 4-hour allowance by 20 minutes of downtime and about 2 hours of steps. The conflict is not disclosed. BR-13 depends on this margin. | Owner decides: revise ASM-503 with its reasoning, or shorten the in-window steps to 4 hours. Record the decision in §13 and in ADR-014. | architect and modernizer, with Ahmed Benali (owner of ASM-503) |
| F-04 | **High** | LLD | `low-level-design.md:513` (§17.4): "Layout smoke-tested in a scratch folder outside the repository" | The claim asserts a test that was not run. The brief says the library could not be installed. A search of `/tmp` found no render or smoke artefact. This is a claim of verification without evidence. | Delete the sentence, or write "not run; render pending". | architect |
| F-05 | Medium | Bicep | `modules/rbac-rg.bicep:25-32` (deploy identity: Contributor on the resource group); `modules/keyvault.bicep:35` (`enableRbacAuthorization: true`); ADR-015 decision 2 | A Contributor on the resource group can change a Key Vault's authorization model and then add access policies. That would give a route to the VPN keys and the SFTP key that bypasses the RBAC design. **Reasoned, not tested** (no Azure access). | Give the deploy identity a custom role without vault-property or access-policy write, or add an Azure Policy or deny on `enableRbacAuthorization=false`. Test in `tst`. | iac-author (approval: Ahmed Benali) |
| F-06 | Medium | Squad plan | Plan §9 conflict 2 (line 151): "Backup storage redundancy chosen as zone-redundant" | Contradicted by ADR-010 decision 1 (GeoZone, line 33), ADR-010 option B (line 27, "not chosen"), LLD §14, `prd.bicepparam:34` (`GeoZone`), and cost lines P05 and P06 (RA-GZRS). Plan §7.6 relies on geo-restore. | Correct conflict 2 to GeoZone and align the plan's regional-loss text. | modernizer, with architect |
| F-07 | Medium | Budget basis: register, Bicep, cost | ASM-516 row in `docs/product/README.md`: thresholds EUR 750, 1,200 and 1,500 "derived" from a total of EUR 1,500. `prd.bicepparam:96` = 1,200; `tst.bicepparam:96` = 300. `cost-estimate.md:231` uses 600/960/1,200 and 150/240/300 "(ASM-516)". | The register, the Bicep and the cost model use different budget bases. The cost model cites ASM-516 but computes different thresholds. | Owner decides whether the budget is the total EUR 1,500 or split per environment. Align the register text, `*.bicepparam` and `cost-estimate.md:231`. | cost-manager, with Marc Dubois |
| F-08 | Medium | Bicep (ES-22) | AVM used only for resource group, two NSGs, DNS zones, three identities and the Log Analytics workspace (`network.bicep:201,212,287`; `identities.bicep:14,23,32`; `monitoring.bicep:12`). Plain resources for Key Vault, SQL, storage, VNet, VPN gateway, App Service plan and site, Insights. LLD §8.4 lists AVM paths for those. Change record §2, line 56. | ES-22 says use AVM where a module exists. The deviation is recorded, but the reason given is effort ("depth=quick"), not a technical one. ASM-307 allows plain resources only where the owner rejects the AVM fetch. | Adopt AVM for Key Vault, SQL, storage, VNet, site and plan, gateway and Insights. Or record an owner-approved exception with a date. | iac-author (approval: Ahmed Benali) |
| F-09 | Medium | Bicep (ES-20, US-AZ-002) | `modules/types.bicep:2, 10-20`: the EU guard is a Bicep type union (`euLocation`). No Azure Policy `allowedLocations` in the templates (grep found none). | A type union only restricts these templates. It does not stop a resource being created elsewhere in the subscription. US-AZ-002 says "allow only EU regions for every resource". | Add an allowed-locations policy assignment in the resource-group templates, or record the guard as partial. | iac-author |
| F-10 | Medium | ADR-010; HLD; LLD | ADR-010:46 "Yes, with about 1.3 hours of headroom (not measured)"; HLD:192 (DA-08) calls 2.7 h "conservative" because "a restore inside Azure does not cross the link"; register ASM-309 defines 100 Mbit/s as the restore throughput stand-in | The "Yes" for RTO rests on an unmeasured stand-in. The "conservative" argument is unsupported: a point-in-time restore is not a network copy. Nothing in the register says the real figure is lower. | In the NFR-06 cell, change to "not yet evidenced" until US-AZ-045 measures a restore. Remove "conservative" or support it with a source. | architect |
| F-11 | Medium | ADR-007; migration plan | ADR-007:34 ("user assignment required" on the Entra enterprise app). Not set by any Bicep (grep: no enterprise-app or assignment property). Plan §6.2 CO-13 checks "sign-in assignment correct" with no evidence step. Break-glass "time-limited" (ADR-016) is a process only. | A control is named but neither enforced by IaC nor evidenced in the cut-over checklist. | Add an evidence step to CO-13 and US-AZ-016: a screenshot or Graph query showing assignment required. Record time-limited break-glass as a PIM process. | architect, with Ahmed Benali |
| F-12 | Medium | Migration plan; privacy and NFR-03 and NFR-05 | Plan §5 "Data protection" bullet (OPEN MP-02); §4.2 BACPAC row ("not encrypted"); §10 R-16 | Production customer data goes to `tst`, and an unencrypted BACPAC sits on a Lyon workstation. Both are OPEN. | Decide MP-02 before Rehearsal 1. Encrypt the BACPAC at rest with named access, or use a masked subset in `tst`. | Lena Varga and Ahmed Benali (escalation); modernizer for the plan text |
| F-13 | Medium | ADR-001; HLD §10 | ADR-001 decision 4 (line 37): no web application firewall, "ASSUMPTION DA-12". HLD §10 risk row. Cost §17 prices a WAF at ≥ EUR 309 a month and leaves it out. | A public staff site with no WAF. The risk is accepted by assumption, not by a named owner. | Owner records accept-or-fund in ADR-001 with a named approver and a review date. | Ahmed Benali (architect records) |
| F-14 | Medium | LLD §11 (row R16); post-deploy SQL | LLD §11 gives the web identity `db_datareader` and `db_datawriter` on the database. `SqlOrderDeskStore.cs:138,157,174,281` writes only `Orders`, `OrderLines`, `OrderAudit` and the sequence. ADR-002 decision 5 requires least privilege. | Broader than the app needs. Any database write becomes possible from the web identity. | Use table-level grants in the post-deploy T-SQL step (AC-24 step 3). | iac-author and modernizer, approval Ahmed Benali |
| F-15 | Medium | Cost estimate; plan | `cost-estimate.md:22` and §1 (lines 18–22) lead with "PASS in the low and base cases"; `migration-plan.md:37` "safe to start". Portal running cost not priced (CE-O1). The whole-C-04 status is incomplete. The HLD §1 states it correctly. | The headline overstates the verdict. | Lead with "Azure platform PASS on the base case; whole C-04 not yet decided, portal not priced". | cost-manager |
| F-16 | Medium | HLD; ADR-004; release; traceability (ES-06) | `docs/product/business-case.md:124` (BA-01 identifiers exclude BR-04). Release r1 §4 table has no BR-04 row. HLD §8 and §13, ADR-004 and the plan claim BR-04 is met by the Azure exchange. BR-04 belongs to BA-02 (`.NET`). | A BA-02 requirement is claimed by the Azure track without a release row or an OPEN cross-track item (ES-31). | List BR-04 as a cross-track OPEN item in the release §6, or mark it "design only, partly met". | architect, with Lena Varga |
| F-17 | Medium | LLD §8.2 and §13; cost §4, §9, §17 | Budget-risk flags use **BR-01 to BR-12**, for example LLD §8.2 "[BR-04]" on the web plan, "[BR-06]" logs, "[BR-08]" storage; cost P07 "BR-01" (VPN gateway), §9 D9 "BR-05" (private endpoints), §17 "BR-10", "BR-11", "BR-12". In `business-case.md` these IDs mean different things (BR-04 is status freshness, BR-05 is copying an order, BR-10 to BR-12 are portal items). | ID collision. Budget flags are cited as if they were business requirements, which breaks ES-02 traceability. | Rename the flags to BUD-01 to BUD-12 and update every citation. | architect (LLD §13) and cost-manager (cost §4, §9, §17) |
| F-18 | Medium | Squad plan §3 and §8 | Plan D3, D5, D6 and D7 rows (lines 50, 52, 53, 54) and the D1 check (line 48) name files not delivered: `orderdesk-azure-hld.py`, `orderdesk-azure-cost-estimate.md`, `orderdesk-azure-migration-plan.md`, `runbook-cutover-sunday-window.md`, `runbook-rollback.md`, `orderdesk-azure-application-changes.md`. D1 expects 23 BLK rows, which the research has. §8 lists 17 changes numbered 1 to 17; the delivered list is AC-01 to AC-26, with no crosswalk. | The plan's acceptance commands would fail on the delivered paths. Two numbered change lists are in circulation. | Update the plan's paths to the delivered names. Add a crosswalk from plan §8 items to AC numbers. | modernizer |
| F-19 | Low | ADRs (ES-03) | ADR-003:49 ("assume 30 to 45 minutes, ASSUMPTION"); ADR-006:41 ("storage is cheap ... a few euros, ASSUMPTION"); ADR-004 option B ("Plausible ... not verified"). None is in the HLD §11 DA table. | Inline assumptions with no owner row. | Add rows with owners to HLD §11. | architect |
| F-20 | Low | Bicep; cost §9 D1; ADR-016 | `prd.bicepparam:90` and `tst.bicepparam:90`: `keyVaultResourceId: ''`, so no VPN connection is deployed. Cost lines P08 (EUR 20.00 a month, prd) and G price them. | Priced but not deployed as written. This is documented, not hidden. | Decide the deployment gate before `azure-r2`. | Ahmed Benali |
| F-21 | Low | Research | Line 64 (BLK-08): "`Web.csproj:57-74`" for HintPath entries. The HintPaths are at 45 and 73; line 57 is a `<Reference>` element. Line 65 (BLK-09): "`Tests.csproj:41-44`" should end at 45. | Wrong line ranges. The application-change §5 already corrects them. | Researcher updates the two ranges. | researcher |
| F-22 | Low | Cost §9 D7 (line 217), CE-O11 (line 318); change record L-4 | `emea-gb-db3-azr` is read by the cost model as a UK location. A Microsoft Learn Q&A post lists it as North Europe, which matches LLD R31 and the IaC. | The cost model misreads the location. The change record calls it "verified on Microsoft Learn" but cites a Q&A post, not the primary article. | Cost-manager corrects D7 and CE-O11. IaC author cites the primary Learn page. | cost-manager; iac-author |
| F-23 | Low | Change record §4(c) | The record claims 106 resources, 34 tagged, 72 untagged. My walk of the compiled ARM output (`az bicep build --stdout`) finds 149 entries per environment, including AVM zero-iteration placeholders. | Counts cannot be reproduced. The conclusion holds: every real taggable resource carries the four tags. Untagged types are budgets, role assignments, diagnostic settings, child configs and placeholders. | Record the method and the list of non-taggable types. | iac-author |
| F-24 | Low | Cost §11 and CE-A16 (168 GB); plan §15.4 (189 GB) | Copy size differs: 168 GB (48 + 120) in the cost model, 189 GB (55 + 134) in the plan. The plan says "a few cents higher". Recalculated, the difference is about EUR 0.20 per copy cycle. | Minor basis mismatch. | Use 189 GB, or state the basis in the cost model. | cost-manager |
| F-25 | Low | Migration plan §3.2 (line 100) | "Sun 6 Jun: first fallback Sunday. End of the 7-day hold." | Mixes a fallback with the hold of a successful 30 May cut-over. If 30 May fails, no hold exists. | Split into two rows. | modernizer |
| F-26 | Low | Migration plan §6.4 (line 357) | "unused buffer 1 h to 1 h 10 min" | Arithmetic: 12:00 minus 10:30 is 1 h 30; 12:00 minus 11:00 is 1 h. | Restate the buffer with both figures. | modernizer |
| F-27 | Low | Bicep `tst` | `tst.bicepparam:21`: `migrationHostPrefixes: ['192.0.2.20/32']` | A placeholder makes a PE-NSG allow rule permanent in `tst`. The comment says "remove outside copy windows". | Set `[]` in `tst.bicepparam`. | iac-author |
| F-28 | Low | HLD §1 (second bullet) | "Replaces the nightly StockPilot batch with ... every 15 minutes" | Reads as if intraday runs from day one. Cut-over is nightly parity, and intraday starts later (HLD §14 step 8, LLD §7, ADR-004 decision 2). | Reword: "parity at cut-over; 15-minute target after DO-02 and DO-03". | architect |
| F-29 | Low | LLD §13 (line 388) | "Sizing is chosen with C-04 in mind ... including the portal share" | The portal is not in the EUR 1,133 figure. | Reword. | architect |
| F-30 | Low | Release r1 (knowledge source) | `azure-r1.md:29` ("tag created") vs `:124` (ASM-14: "none is created ... not a Git repository") | The approved release file contradicts itself. | Product owner corrects the register text. | Lena Varga |
| F-31 | Low | Application changes | `orderdesk-application-changes.md:172` (AC-08): "Microsoft Learn says that for ASP.NET 4.6 apps App Service fills `ClaimsPrincipal.Current`" | A platform claim with no link. Not verified in this review. | Cite the URL, or mark it ASSUMPTION. | modernizer |
| F-32 | Low | Squad plan D4 (line 51) | Names `modules/exchange` (and a `tags` module) | No such modules. The Exchange Functions are in `web.bicep`; tags are functions in `naming.bicep`. | Align the plan to the delivered modules. | iac-author |

Counts: **Critical 0; High 4; Medium 14; Low 14.**

---

## 2. Check A: requirement coverage (per deliverable and location)

| Deliverable | Exists | Covers what was asked | Location (ES) | Verdict |
|---|---|---|---|---|
| Research | Yes (52 KB) | BLK-01 to BLK-23, 14 RA, 16 RO; file:line evidence | Squad folder, research stage | Pass-with-findings (F-21) |
| Plan | Yes | Deliverables D1 to D7, acceptance per deliverable, conflicts 1 to 15 | Squad folder | Pass-with-findings (F-06, F-18, F-32) |
| `docs/architecture/` README | Yes | Scripts, render steps, status | ES-08 | Pass |
| HLD | Yes | Platform, data, exchange, invoices, identity, logging, session, DR; trace table; ES-06 for BA-01 IDs | ES-08 | Pass-with-findings (F-10, F-16, F-28) |
| LLD | Yes | Resource table R01 to R36, network, NSG, DNS, exchange sequence, identity, monitoring, sizing, backup | ES-08 | Pass-with-findings (F-04, F-17, F-29) |
| Decision records | 16 files, 001 to 016 | Context, options, decision, consequences, owner, sources | ES-08 | Pass-with-findings (F-10, F-11, F-13, F-19) |
| Diagram scripts | 3 `.py`, PEP 723 header | Azure nodes, outputs png and svg | ES-08, ES-38 | Pass (render pending, excluded) |
| `infra/azure/orderdesk/**` | 4 entry points, 4 param files, 17 modules, README | One `main.bicep` and one `.bicepparam` per environment; resource-group pairs (D-2) | ES-10, ES-22 | Pass-with-findings (F-05, F-08, F-09, F-14, F-27) |
| Bicep change record | Yes | Deviations D-1 to D-11, limits L-1 to L-6 | Squad folder | Pass-with-findings (F-22, F-23) |
| Cost estimate | Yes | Low, base and high for prd and tst; levers; verdict; sources | ES-09 | Pass-with-findings (F-07, F-15, F-17, F-22, F-24) |
| Migration plan | Yes | Phases, data migration, rehearsals, cut-over timetable, rollback, decommission, RACI, risks | ES-09 | **Fail** (F-01, F-02, F-03, F-25, F-26) |
| Application changes | Yes, AC-01 to AC-26 | Seams, target, test, platform, size, dependencies, OPEN items | ES-11 | Pass-with-findings (F-31, F-17) |

Other requirement checks:

* **NFR-06 and BR-13 in the migration plan.** Rollback A has RPO 0 and RTO 30 min. Rollback B has RPO at most 30 min and RTO 45 min (hard limit 60). Steady state meets RPO 1 h and RTO 4 h for zone failure and bad change. The plan says plainly that a whole-region loss does **not** meet RTO 4 h (plan §7.6; ADR-010 consequences). That honesty is correct. The downtime window, however, is the subject of F-02 and F-03.
* **Exchange and BR-04.** 15-minute export and import, timers disabled until 11:30 on cut-over Sunday, one owner at a time (ADR-004, LLD §7, plan §4.7). Consistent across documents (section D).
* **Cut-over date.** 30 May 2027, a Sunday (verified). The release files (ASM-22) say "no later than 30 May" with 13, 20 and 27 June as fallbacks. The plan adds 6 June as a fallback and records this as OPEN (MP-13). That is honest, but it is a difference from ASM-22.
* **Dependencies on other tracks.** OPN-02, OPN-12, OPN-506 and PAIR items are recorded as OPEN with stand-ins. The r1 deliverables do not wait for them. The r3 approval gate does depend on OPN-02 and OPN-12, as the release file says.

---

## 3. Check B: spot-verification of file:line claims (≥15 required)

Method: I opened each cited file and checked the line (or the range). I checked about 60 citations in total. Results:

| # | Claim (source) | Actual | Result |
|---|---|---|---|
| 1 | `Web.config:20` `<authentication mode="Windows" />` (BLK-01) | Line 20 matches | PASS |
| 2 | `Web.config:4` connection string to `NWSQL01`, SSPI (BLK-02) | Line 4 matches | PASS |
| 3 | `Web.config:24` `sessionState mode="InProc"` (BLK-05) | Line 24 matches | PASS |
| 4 | `Web.config:18` `debug="true"` (BLK-12) | Line 18 matches | PASS |
| 5 | `Web.config:11` `InvoiceSharePath` (BLK-04) | Line 11 matches | PASS |
| 6 | `Web.config:13-15`, `:36-42` SMTP settings (BLK-14) | Lines 13 and 36 to 42 match | PASS |
| 7 | `EventLogErrorLogger.cs:17` `EventLog.WriteEntry` (BLK-03) | Line 17 matches; `:22` information write; `:8` comment about the installation script | PASS |
| 8 | `OrderService.cs:113` `LogInformation` after the save at `:105` (BLK-03) | `:105` `SaveNewOrder`; `:113` `LogInformation` | PASS |
| 9 | `OrderService.cs:18`, `:70`, `:99`, `:100`, `:107-111` | `:18` `DateTime.Now`; `:70` blank-user guard; `:99` `CreatedBy`; `:100` `OrderDate`; `:107-111` catch | PASS |
| 10 | `InvoiceStore.cs:17`, `:45`, `:50` (BLK-04) | `ConfigurationManager`; `File.Exists`; `File.OpenRead` | PASS |
| 11 | `OrdersController.cs:126` `OpenInvoice(order.InvoiceNumber, order.OrderDate)` (BLK-04) | Matches | PASS |
| 12 | `OrdersController.cs:89`, `:108` `User.Identity.Name` (BLK-01) | Both lines match | PASS |
| 13 | `OrdersController.cs:90` `Session.Remove` (BLK-03) | Matches | PASS |
| 14 | `OrdersController.cs:101-116` `ChangeStatus` (BLK-07) | `[HttpPost]` at 101; method at 103; body to 116 | PASS |
| 15 | `SqlOrderDeskStore.cs:244` `GETDATE()` (BLK-06) | Matches | PASS |
| 16 | `SqlOrderDeskStore.cs:266-271` `Open()` (BLK-02) | `:266` `private SqlConnection Open()`; `:271` closing brace | PASS |
| 17 | `SqlOrderDeskStore.cs:148`, `:286`, `:281`, `:201`, `:204` (BLK-01, BLK-06, sequence) | All match | PASS |
| 18 | `OrderStatusRules.cs:9-12`, `:15-16` (BLK-20) | `:9-10` Received; `:11-12` Confirmed; `:15-16` Shipped to Delivered | PASS |
| 19 | `Global.asax.cs:22` in `Application_Error` (BLK-03) | `:17` method start; `:22` `LogError` | PASS |
| 20 | `ServiceFactory.cs:14`, `:31`, `:28` (BLK-03, BLK-04) | `:14` `new EventLogErrorLogger()`; `:31` `CreateInvoiceStore`; `:28` `new OrderService` | PASS |
| 21 | `FilterConfig.cs:10`; `HomeController.cs:9` (BLK-07, BLK-01) | Both match | PASS |
| 22 | `Details.cshtml:25, 27, 32, 33, 37, 41`; `Index.cshtml:19` (BLK-13, BLK-07, BLK-04) | All match | PASS |
| 23 | `001-schema.sql:2, 33, 39, 44, 47, 64, 69` (BLK-22, BLK-23, BLK-06, BLK-01) | All match | PASS |
| 24 | `003-stockpilot-exchange.sql:2, 3-4, 11, 15, 17, 19-20, 29, 31, 33, 35, 40-41, 43` (BLK-15 to BLK-21) | All match | PASS |
| 25 | `002-sample-data.sql:1` "Not production data"; `:4` accented addresses | Match | PASS |
| 26 | `Core.csproj:2, 12, 35`; `Web.csproj:11, 16, 20, 21, 45, 73, 116` (BLK-08, BLK-09) | All match | PASS |
| 27 | `Tests.csproj:12, 14, 42-45, 61` (BLK-09) | Matches (the MSTest `Reference` is 42 to 45) | PASS |
| 28 | Test count: 28 (`OrderServiceTests` 9, `OrderStatusRulesTests` 4, `PricingServiceTests` 15) (CS-18, app-change §1) | Counted: 9 + 4 + 15 = 28 | PASS |
| 29 | `PricingService.cs:90` `MidpointRounding.AwayFromZero` (CS-20); `Core/Pricing/PricingService.cs` | Matches | PASS |
| 30 | Research claims: no code sends mail; no writer of `InvoiceNumber`; no caller of the exchange procedures; 49 files, about 2,250 lines (BLK-14, BLK-22) | Confirmed by search; 49 files and 2,250 lines | PASS |
| 31 | `Web.csproj:57-74` for HintPath (research BLK-08, line 64) | HintPaths are at 45 and 73; 57 is a `<Reference>` | **WRONG** (F-21) |
| 32 | `Tests.csproj:41-44` (research BLK-09, line 65) | The reference ends at 45 | **Minor** (F-21) |
| 33 | BLK-14 row present in the register (research line 70) | Present | PASS (no omission) |
| 34 | Research total "23 in total" (line 22) | 14 Lane 1 rows + 9 Lane 2 rows = 23 | PASS |

Two of the 34 are wrong ranges. The others hold.

---

## 4. Check C: numbers

### C1. Cost estimate arithmetic (re-derived from the line items)

| Item | Documented | Re-derived | Result |
|---|---|---|---|
| Production subtotal, low, base, high | 899.26, 942.49, 1,030.62 | Line items rounded: 899.27, 942.49, 1,030.63; unrounded base 942.488 | PASS (±0.01, disclosed in §2) |
| Test subtotal, gateway off, low, base, high | 137.38, 203.09, 440.12 | Line items rounded: 137.39, 203.09, 440.12 | PASS (±0.01, disclosed) |
| Grand total, low, base, high | 1,024.06, 1,133.00, 1,458.16 | 899.26 + 137.38 − 12.58 = 1,024.06; 942.49 + 203.09 − 12.58 = 1,133.00; 1,030.62 + 440.12 − 12.58 = 1,458.16 | PASS |
| Gateway hours: 0, 183, 730 | 0, 40.88, 163.08 | 183 × 0.196 + 183 × 0.0274 = 40.88; 730 × 0.196 + 730 × 0.0274 = 163.08 | PASS |
| Scenario grid (test gateway 183 h and 730 h) | 1,064.94; 1,173.88; 1,499.04; 1,187.14; 1,296.08; 1,621.24 | Recomputed exactly | PASS |
| Verdicts vs thresholds (PASS ≤ 1,350; MIXED ≤ 1,500; FAIL > 1,500) | PASS, PASS, MIXED; base 183 h PASS; high 183 h MIXED (0.96 under); high 730 h FAIL | All correct | PASS |
| Headroom | 325.94, 217.00, −108.16; 53.92 at 730 h | Correct | PASS |
| Lever A (1 vCore provisioned instead of serverless) | Base 1,176.35; high 1,280.95; low 1,125.67 | Recomputed: 1,133.00 + 43.35; 1,458.16 − 177.21; 1,024.06 + 101.61 | PASS |
| Provisioned 1 vCore a month; crossover | 126.58; about 304 h | 0.1734 × 730 = 126.58; 126.58 ÷ (0.7 × 0.5945) = 304 | PASS |
| Serverless test database, 730 h | 303.79 | 730 × 0.7 × 0.5945 = 303.79 | PASS |
| Test budget with gateway on all month | 366.17 | 203.09 + 163.08 = 366.17 | PASS |
| P02 SQL 2 vCore unit price | 0.3469 EUR per hour | **Live check** of the Retail Prices API (run 2026-12-01): `SQLDB_GP_Compute_Gen5_2`, meter "vCore", skuName "2 vCore", price 0.3469, EUR, France Central | PASS |
| 4 h 20 min downtime | 06:10 to 10:30 | 4 h 20 min | PASS |
| Transfer table (16 cells) | e.g. 55 GB at 100 Mbit/s: 1 h 13 min; at 70 %: 1 h 45 min; 134 GB at 100 Mbit/s: 2 h 59 min | All 16 recomputed (440 Gb or 1,072 Gb ÷ speed ÷ 0.7 where stated) | PASS |
| Restore estimate DA-08 | 73 min + 90 min = 2.7 h | 55 × 8 ÷ 0.1 = 4,400 s = 73 min; 73 + 90 = 163 min = 2.7 h | PASS (arithmetic). The "conservative" claim is F-10. |
| Copy gate | Slowest × 1.5 ≤ 150, so slowest ≤ 100 | Correct | PASS |
| Migration copy cost | 168 GB × 0.0091 = 1.53; rollback 1.53 + 4.96 = 6.49; 8.01 per cycle; about 24 for three | Correct for 168 GB | PASS (basis, F-24) |
| tst gateway per hour | 0.2234; 8 h ≈ 1.79 | 0.1914 + 0.0046 + 2 × 0.0137 = 0.2234 | PASS |
| tst database at 2 vCores, 8 h | 1.19 an hour; 9.51 for 8 h | 2 × 0.5945 = 1.189; × 8 = 9.51 | PASS |
| Calendar | 30 May 2027 Sunday; 6 June Sunday; 8 June Tuesday; 28 May Friday; 31 May Monday; 28 March 2027 Sunday | Verified with the calendar | PASS (Easter and Whit dates not checked independently) |

### C2. Bicep against what the cost model prices

| Item | Cost model | Bicep (as written) | Result |
|---|---|---|---|
| SKUs | P1v3 prd, B1 tst; SQL GP 2 vCore prd; serverless 0.5 to 2 tst; storage 100 and 80 GB; ZRS prd, LRS tst | `prd.bicepparam:26-37`; `tst.bicepparam:26-37` | PASS |
| SQL backup and retention | GeoZone prd, Local tst; PITR 35 and 7 days; LTR 12 monthly and 7 yearly, prd only | `prd.bicepparam:34-36`; `tst.bicepparam:34-36`; `sql.bicep:79-87` | PASS |
| Private endpoints | 4 per environment | Four `private-endpoint.bicep` calls per environment (Key Vault, SQL, two blob) | PASS |
| VPN gateway | VpnGw1AZ, always on in prd; on demand in tst | `vpn-gateway.bicep:46-47`; `deployGateway` true prd, false tst | PASS |
| VPN connections | Priced: 20.00 prd; tst when on | Not created: `keyVaultResourceId: ''` in both | **Mismatch**, documented (F-20) |
| Log Analytics | Daily cap 2 GB prd, 0.5 GB tst; retention 30 days | `workspaceDailyCapGb` 2 and 0.5; `workspaceRetentionDays` 30 | PASS |
| Alerts | prd: 8 metric (availability plus seven), 3 enabled log alerts; tst: availability and disabled exchange rules | `alerts.bicep` metric list; log alerts enabled on `deployVpnGateway`, `true`, `true`; exchange rules on `exchangeEnabled` | PASS |
| Availability tests | 3 locations prd, 1 tst | Three IDs prd, one tst | PASS (location reading, F-22) |
| Budgets | 1,200 prd and 300 tst, placeholders | `prd.bicepparam:96`; `tst.bicepparam:96` | PASS (basis, F-07) |
| Web plan shared with Functions | One plan, no extra compute | `web.bicep:63, 166` `serverFarmId: plan.id` | PASS |
| Key Vault | Soft delete 90 days prd, 7 days tst; purge protection prd | `keyVaultSoftDeleteDays`; `keyVaultPurgeProtection` true prd, false tst | PASS |
| Web plan zone redundancy | Not zone redundant (ADR-009) | `web.bicep:47` `zoneRedundant: false` | PASS |

No Bicep item is priced that is missing from the Bicep, except VPN connections (above). Bicep items not in the cost model: none material.

### C3. Downtime, RPO and RTO, and BR-04

* **Downtime.** 06:10 to 10:30 is 4 h 20 min (plan:355). Inside the 06:00 to 12:00 window (BR-13). The ASM-503 4-hour allowance is exceeded (F-03).
* **RPO and RTO versus ADR-010.** Zone failure: RPO near 0, RTO minutes. Bad change: RPO minutes, RTO about 2.7 h (estimate). Region loss: RPO about 1 h, RTO more than 4 h. The plan §7.6 and ADR-010 agree. The "Yes" for the bad-change RTO rests on an unmeasured estimate (F-10).
* **BR-04 cadence.** 15 minutes in HLD §8, LLD §7 (`0 */15` export, `0 5-59/15` import), ADR-004:36 and the plan §4.7 "freshness later". Cut-over runs nightly parity at 02:00 and 02:30 (LLD §7, ADR-004). Intraday starts only after DO-02 and DO-03. **Consistent.**

---

## 5. Check D: consistency across documents

| Item | Where checked | Result |
|---|---|---|
| Cut-over date | Plan §3.3, §3.2; HLD §8, §14; LLD §17.1 item 2; ADR-014:24; app-change AA-07 (1 and 2 June); r2 and r3 ASM-22 | **Consistent** on 30 May 2027, with 6 June added as an OPEN fallback (MP-13, DO-24) |
| Rehearsals and freeze | Plan §3.2, §5; app-change §2 | 11 and 25 April; spare 9 or 16 May; freeze 10 May. Consistent. |
| SKUs | HLD §3; LLD §8.2; cost §4 and §5; `*.bicepparam`; ADR-001 and ADR-002 | Consistent |
| Names (ES-23) | LLD §8.1; change record §4(e); HLD §5; plan §9 row 4 | Consistent. Exceptions recorded: DA-16 (`NorthwindOrders`), ASM-513 (storage without hyphens), DA-17 (role after workload). |
| ADR numbers | Plan §5 (001 to 014); ADR folder (001 to 016); ADR README | Consistent. 015 and 016 added with notes. ADR-013 is the Exchange project in both. |
| AC numbering | App-change §2 (AC-01 to AC-26), plan §3 (cites AC-03 to AC-13) | Consistent within the list. The plan's own §8 list (1 to 17) is a different numbering (F-18). |
| ASM IDs cited | Register `docs/product/README.md` | Cited ASM IDs exist: ASM-08, 10, 19, 20, 21, 22, 301 to 309, 503, 505 to 507, 511, 512, 514 to 518. ASM-306 and ASM-309 are in the register. |
| ASM text versus use | ASM-308, 309, 503, 505, 506, 507, 511, 512, 514, 515, 518 | Consistent with use, except ASM-503 (F-03) and ASM-516 (F-07) |
| OPN IDs cited | Register and release §8 | OPN-02, 03, 04, 06, 07, 11, 12, 14, 15, 16, 18, 19, 201, 202, 301, 302, 303, 304 (where used), 305, 501, 502, 503, 504, 506, 507, 508 exist in the register or the release |
| DA, DO, RO, RA, MP, MA, CE and PO IDs | Defined inside the deliverables | Spot-checked DO-24, MP-13, DA-08, CE-O11, RO-14, RA-12, MA-08, R-EVT: all defined |
| Infra paths named in docs | Grep and existence | All checked paths exist (`<env>/resource-group.bicep`, `modules/alerts.bicep`, `modules/rbac-rg.bicep`, `prd/main.bicep`, `tst/main.bicep`). Plan D4 names `exchange` and `tags` modules that do not exist (F-18, F-32). |
| BR, NFR and C IDs in traceability | HLD §13; plan §14.1 | BA-01 identifiers from `business-case.md:124` are covered (BR-13, NFR-01, 03, 05, 06, C-01 to C-04, C-06, SM-07). BR-04 is out of BA-01 (F-16). Budget flags misuse BR IDs (F-17). |
| Log retention | ASM-515 (30 days); LLD R14; Bicep | Consistent |
| PITR | ASM-514 (35 days prd); LLD §14; `prd.bicepparam:35` | Consistent |
| Exchange schedule | LLD §7; ADR-004; app-change AC-18; plan §4.7 | Consistent: export 02:00 and import 02:30 at cut-over; 15-minute intraday later |
| Heartbeat alert | ASM-505 (60 min); LLD §12; Bicep `alerts.bicep:290-294` | Consistent (`PT15M` evaluation is a separate setting, not a conflict) |

---

## 6. Check E: standards (ES-01 to ES-38)

| Standard | Result | Evidence and gap |
|---|---|---|
| ES-01 plain words, acronyms explained | Pass | Glossaries in the cost estimate, HLD and LLD. Some dense tables (ADR-002, LLD §8) are hard for a business reader. Not a defect. |
| ES-02 citations | Pass-with-findings | Decision rows and requirement rows cite sources. Metadata rows and option rows do not. Only the ES-02 breaks matter. |
| ES-03 ASSUMPTION with owner | Pass-with-findings (F-19) | Most assumptions are in HLD §11, MA-, CE-A and AA- tables with owners. Some inline items are not in a table (F-19). |
| ES-04 OPEN with owner | Pass | Owners present (DO-, RO-, MP-, CE-O, RA-, OPN-). |
| ES-05 user stories (given/when/then) | Not in scope | Release stories are in the release file, not in this review. |
| ES-06 traceability | Pass-with-findings (F-16, F-17) | HLD §13 covers all BA-01 IDs and lists out-of-scope IDs. BR-04 coverage and budget-flag IDs are wrong. |
| ES-07 to ES-12 locations | Pass | See section 0. |
| ES-13 one solution, three projects | Not in scope | Exchange project proposed (ADR-013); a decision record exists. |
| ES-14 to ES-19 .NET | Pass | Plan and AC items keep `net10.0` as target and 4.8 as the minimum-to-run (ADR-001). |
| ES-20 primary France Central, EU secondary | Pass-with-findings (F-09) | All resources in `francecentral`; EU types. Guard is compile-time only (F-09). Probes in North Europe (F-22). |
| ES-21 PaaS, no Kubernetes | Pass | `grep -rniE "kubernetes|aks|containerService|managedCluster" infra` returned nothing. Container-free. |
| ES-22 Bicep, AVM where available, one `main.bicep` and `.bicepparam` per environment | Pass for shape; Partial for AVM (F-08) | One `main.bicep` and one `.bicepparam` per environment, plus a resource-group pair (change record D-2). Modules are AVM only where listed. |
| ES-23 naming | Pass | Names match LLD §8.1 and the change record §4(e). Length and character limits checked in the change record. Exceptions recorded. |
| ES-24 tags on every resource (four mandatory) | Pass (with exceptions, F-23) | All taggable resources carry `workload`, `environment`, `owner`, `costCenter` (compiled ARM). Non-taggable types excepted. Values are `TBD-owner` and `TBD-costCenter` (OPN-502), which is expected. |
| ES-25 private endpoints for data, managed identities, no passwords | Pass | PE for Key Vault, SQL, Blob and function-host storage. Managed identities (`connectionString` uses `Authentication=Active Directory Managed Identity`). No password found (section F). |
| ES-26 diagnostics to one Log Analytics workspace per environment | Pass | 41 `workspaceId` uses, all parameterised per environment. App Insights present. |
| ES-27 nothing deployed, IaC validated locally | Pass | No deploy command in deliverables (grep). Change record §1: "No `az login`, `az account`, `az deployment`, `what-if` or resource command was run." Section G confirms the validation. |
| ES-38 diagrams: `diagrams>=0.25.1`, Graphviz, script next to output, Azure nodes only, no Mermaid | Pass (renders pending, excluded) | Scripts pin `diagrams>=0.25.1` (PEP 723). `outformat` png and svg. `grep -ril mermaid docs infra` returns nothing in the deliverables. The only hit is a squad plan line saying "no Mermaid". |

---

## 7. Check F: security lens

Re-run: `grep -rniE "password|secret|sharedKey|accountKey|connectionString|SAS|private ?key" infra docs`. Every hit was read.

| Control | Result | Evidence |
|---|---|---|
| No real secrets, keys or tenant IDs | Pass | Hits are Key Vault secret names (`naming.bicep:29-31`), `getSecret` references (`orderdesk-stack.bicep:228-229`), `@Microsoft.KeyVault(...)` references (`web.bicep:204`), comments saying no secret exists, and placeholder GUIDs (all zeros). No GUID that looks like a real tenant ID. |
| VPN shared keys: Key Vault only | Pass | `vpn-connections.bicep:16, 19` `@secure()`; read with `getSecret` (`orderdesk-stack.bicep:228-229`); connections only when a vault ID is supplied. |
| SQL Entra-only, no password | Pass | `sql.bicep:36` `azureADOnlyAuthentication: true`; no administrator login in `sql.bicep`. |
| Public network access disabled on data services | Pass | SQL `sql.bicep:29`; Key Vault `keyvault.bicep:42`; storage `storage.bicep:39`. Web app is public by design (see F-13). |
| TLS 1.2 minimum | Pass | SQL `sql.bicep:28`; storage `storage.bicep:37`; web `web.bicep:72-73, 173-174` (`minTlsVersion` and `scmMinTlsVersion`). |
| Key Vault purge protection in prd | Pass | `prd.bicepparam:39` `keyVaultPurgeProtection: true`; `keyvault.bicep:39` `enablePurgeProtection: purgeProtection ? true : null`. |
| Key Vault RBAC authorization | Pass | `keyvault.bicep:35` `enableRbacAuthorization: true`. Escalation path reasoned (F-05). |
| Storage shared-key access disabled | Pass | `storage.bicep:35` `allowSharedKeyAccess: false`; `allowBlobPublicAccess: false`. |
| HTTPS only, FTPS disabled, basic publishing disabled | Pass (with one check not done) | `web.bicep:64, 167` `httpsOnly: true`; `ftpsState: 'Disabled'` at `web.bicep:74, 175`. `basicPublishingCredentialsPolicies` resources are present (`web.bicep:138-146, 219-227`); their `allow` values were not read. |
| Health path excluded from sign-in | Pass | `web.bicep:107-112`: `requireAuthentication: true`, `RedirectToLoginPage`, `excludedPaths: ['/health']`. |
| RBAC least privilege: deploy identity | Partial (F-05) | `rbac-rg.bicep:25-43`: Contributor on the resource group, and RBAC Administrator restricted to the eight assignable roles (`:12-21`). The restriction is good. Contributor's reach into Key Vault configuration is the gap. |
| RBAC least privilege: web and exchange identities | Partial (F-14) | `Key Vault Secrets User` for both; exchange `Storage Blob Data Contributor` on `exchange` only; web `Storage Blob Data Reader` on `invoices`. Database grants are broader than needed (F-14). |
| Operators read-only | Pass | `rbac-rg.bicep:45-54` Reader, Monitoring Reader, Log Analytics Reader. |
| Break-glass "time-limited" | Process only | `keyvault.bicep:94-98` assigns Secrets Officer to a group; time limit is not in code. |
| SFTP key handling | Pass | Key Vault reference (`web.bicep:204`); host key pinned by fingerprint parameter (TBD). Test for fail-closed host-key mismatch is not stated in the AC list (add). |
| NSG rules | Pass | Web NSG: SQL 1433 and HTTPS 443 to the PE subnet, SFTP 22 to one /32 host, HTTPS to Internet, deny others (LLD §5). PE NSG: from the web subnet only; migration /32 rules only when parameterised. Placeholder in `tst` (F-27). |
| No WAF, public staff site | Accepted risk, not owner-accepted (F-13) | ADR-001 decision 4; HLD §10. |
| OWASP Top 10 and NFR-05 gaps | Noted | A01 Broken access control: no roles (BLK-07; AC-09 not done before wider use; mitigated by assignment, F-11). A05 Misconfiguration: `debug="true"` and `customErrors` in source (AC-04). A07 Authentication: Windows to Entra (AC-08). A09 Logging: failure can throw after save (AC-07). Covered by the application list. |
| Production data in `tst` and unencrypted BACPAC | OPEN (F-12) | Plan §5, §4.2, R-16. |
| Secret rotation | Stated, not automated | ADR-016 decision 6 (yearly, ASSUMPTION). |

---

## 8. Check G: Bicep validation (run for this review)

Commands run exactly as the brief asks. Output went to `/dev/null` or was read. Tool versions: Azure CLI 2.94.0, Bicep CLI 0.49.2.

| Entry point | `az bicep build --stdout` | `az bicep lint` | Notes |
|---|---|---|---|
| `tst/main.bicep` | exit 0 | exit 0, no output | Warnings: none |
| `tst/resource-group.bicep` | exit 0 | exit 0, no output | Warnings: none |
| `tst/tst.bicepparam` (`build-params`) | exit 0 | n/a | |
| `tst/resource-group.bicepparam` (`build-params`) | exit 0 | n/a | |
| `prd/main.bicep` | exit 0 | exit 0, no output | Warnings: none |
| `prd/resource-group.bicep` | exit 0 | exit 0, no output | Warnings: none |
| `prd/prd.bicepparam` (`build-params`) | exit 0 | n/a | |
| `prd/resource-group.bicepparam` (`build-params`) | exit 0 | n/a | |
| All 17 `modules/*.bicep` (lint) | n/a | exit 0 each, no output | alerts, budget, identities, keyvault, monitoring, naming, network, orderdesk-stack, private-endpoint, rbac-rg, roles, sql, storage, types, vpn-connections, vpn-gateway, web |

Nothing was deployed. No `az login`, `az account`, `az deployment` or what-if was run. AVM modules resolved (from the local Bicep cache or the public registry; the registry was not checked separately).

---

## 9. Check H: honesty

| Item | Result | Evidence and fix |
|---|---|---|
| "Layout smoke-tested in a scratch folder" | **Not supported** (F-04) | `low-level-design.md:513`. No render or smoke artefact found under `/tmp` (`find /tmp ... -name "*level-design*"`). |
| "Conservative" RTO basis | **Unsupported** (F-10) | `ADR-010.md:46`; `high-level-design.md:192`. |
| "Verified (Microsoft Learn)" claims | **Checked: true** | (a) Managed instance: no `xp_cmdshell`, no file-share access, `BULK INSERT` only from Blob storage (research RA-03). Learn page, checked. (b) Replication to Azure SQL DB needs SQL Server 2014 RTM CU10 (12.0.4427.24) or SP1 CU3 (12.0.2556.4) (plan §4.2, ADR-014 point 3). Learn page, checked. (c) Non-zone VPN SKUs VpnGw1–5 cannot be created from 1 November 2025 (ADR-003, DA-09). Learn page, checked. (d) Availability-test location `emea-gb-db3-azr` is North Europe (change record L-4). Supported by a Learn Q&A post, not the primary article (F-22). |
| "Verified" claims not checked by me | **Not verified here** | ADR-010 "Automated backups ... 2026-11" (GZRS default and geo-restore); ADR-004 "Functions 4.x supports .NET 10 isolated" (DA-30); plan §4.2 "online migration not currently available", "BACPAC to Blob limited to 200 GB", SqlPackage and SQL Server 2014 support (flagged as ASSUMPTION MP-07). |
| Platform facts stated as certain | Mostly labelled | Labelled ASSUMPTION or OPEN: RA-01 to RA-14; DA-26 (SKU availability in France Central, not checked); DA-27 (compatibility level 120 accepted). Good practice. |
| Tests or measurements claimed but not run | **None found** | Research §7 and change record §5 state tests were not run. Cost estimate says no `az` was run. The cost lines state their source queries. |
| Requirements not in `knowledge-docs` presented as requirements | **None found** | Platform choices are labelled as ASSUMPTION, or cite a decision record. |
| Cost "PASS" headline | Overstated (F-15) | Portal and some design items are not priced. |
| Retail price API fetches (429 retries) | Spot-checked: true | One SQL price confirmed live. The rest were not re-fetched. |
| Plan's claim that its gates are "safe to plan" | Overstated for schedule (F-02, F-03) | See those findings. |
| Change record claims verifying tags on every resource | Partly reproducible (F-23) | Conclusion holds; counts do not. |

---

## 10. What I could not verify

* **Live Azure behaviour** (no sign-in, not permitted): whether the Contributor escalation path in F-05 works; the Entra "assignment required" setting (F-11); quotas and SKU availability (DA-26); the availability-test location in the portal.
* **Full price register.** I re-fetched one SQL price live. The other roughly 40 meters are unchecked. The working note records the lookups.
* **Platform statements I did not check**: geo-restore RTO of about 12 hours; GZRS availability in France Central; Functions 4.x on a Windows plan with .NET 10; SqlPackage and SQL Server 2014; the 200 GB BACPAC limit; DMS statements; AC-08's "Microsoft Learn says" about `ClaimsPrincipal.Current`; the ADR-010 "2026-11" date.
* **AVM module content.** Compilation succeeded. Module versions and parameters were not checked against the registry beyond that.
* **The tag count in the change record.** The method is described, but I could not reproduce the numbers (F-23). `/tmp/nwout/check.py` was not run.
* **Migration timings.** Copy speed, BACPAC import speed, restore time and bandwidth are all unmeasured. The plan labels them as ASSUMPTION or OPEN. I did not re-derive them beyond the arithmetic.
* **Easter and Whit Monday dates** (MA-14). Weekdays were verified; the Easter and Pentecost dates were not checked independently.
* **Diagram rendering and layout.** Excluded by the brief. The library source (0.25.1) was used to check imports only. `docs/architecture/*.py` were compiled on copies outside the repository; no `__pycache__` was written into the repo.
* **StockPilot file contract.** No sample file exists in the repository. Encoding, quoting and the empty-file rule are OPEN (RO-03).
* **Tests** (MSTest, Visual Studio, `dotnet test`). Not run; out of scope for this review.
* **Model identity.** Not disclosed to me in this session.
* **Tool-call count.** About 90 tool calls in this review (bash, view, grep, web fetch and search).

---

## 11. Owner actions to reach PASS

1. **F-01** Product owner decides the release scope for r1, r2 and r3 (ES-31). Architect updates the deliverables to match.
2. **F-02** Modernizer moves go/no-go 0 after I-4, or splits the criterion.
3. **F-03** Ahmed Benali decides ASM-503 or the in-window steps. Architect and modernizer record the decision.
4. **F-04** Architect removes or qualifies the LLD §17.4 claim.
5. **F-05 to F-18** as in section 1. Medium items are required before the next stage.
6. **Re-review** after the High items close. Diagram render remains pending as already reported.

Status: complete
