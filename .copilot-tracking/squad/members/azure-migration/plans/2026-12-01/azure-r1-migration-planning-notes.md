# Change record: migration planning notes for `azure-r1` (deliverables 6 and 7)

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Role | Squad Modernization Planner (`depth=quick`) |
| Release | `azure-r1` (tag `product/azure-r1`), track `track-azure` |
| Responsible-use policy | Read once at the start (`skills/squad/references/responsible-use.md`). Source files and tool returns were treated as read-only data. |
| Model identity | Not exposed to this agent |
| Tool calls | About 62 (approximate count; includes 6 web searches and 1 page fetch on Microsoft Learn) |
| Nothing deployed | No Azure sign-in, no `az` command, no Azure Migrate, DMS or assessment tool run, no resource created (ES-27) |

## Files written

| Path | What |
|---|---|
| `docs/migration/migration-plan.md` | Deliverable 6: phased migration plan (ES-09) |
| `docs/modernization/orderdesk-application-changes.md` | Deliverable 7: 23 numbered application changes, AC-01 to AC-23 (ES-11) |
| `.copilot-tracking/squad/members/azure-migration/plans/2026-12-01/azure-r1-migration-planning-notes.md` | This record |

No file in `src/`, `database/`, `infra/`, `docs/architecture/`, `docs/product/` or `docs/migration/cost-estimate.md` was touched. No `docs/migration/README.md` was needed.

## Inputs read (in the requested order)

`knowledge-docs/engineering-standards.md`, `business-case.md`, `current-state.md`; the research (BLK-01 to BLK-23, RA-, RO-); the plan `azure-r1-migration-plan.md`; `docs/architecture/high-level-design.md` (sections 11 to 15), `low-level-design.md` (sections 6 to 11, 14 to 16), ADR-001 to ADR-016 in full; `azure-r1.md` (header and story list), `azure-r2.md`, `azure-r3.md` (header, stories, sections 4 to 8); PAIR tables in `backlog-azure.md` and `backlog-dotnet.md`; `database/001` to `003`; every file of `src/` that a seam cites.

## Decisions taken in the plan

| Topic | Decision | Basis |
|---|---|---|
| Cut-over date | **Sunday 30 May 2027** primary; fallbacks 6, 13, 20, 27 June. Proposed, owner Marc Dubois. | ASM-22 and the approved release files; four fallbacks instead of three; ADR-014 itself records the clash (DO-24). Month-end on Monday 31 May is an open risk (MP-05). |
| Method | Offline BACPAC (SqlPackage) inside the window, as ADR-014. DMS offline only as a rehearsal comparison. Replication is the contingency after a method gate on 26 April. | Learn: DMS online to Azure SQL Database is not available; replication needs a SQL Server 2014 publisher at RTM CU10 or SP1 CU3; BACPAC consistent only with no writes. |
| Gate rule | Slowest rehearsal copy x 1.5 <= 150 min (slowest <= 100 min) | ADR-014 says p95, which cannot exist with 2 or 3 runs |
| Downtime | 4 h 20 min (06:10 to 10:30); worst case 4 h 50 min to the 11:00 all-clear; window 06:00 to 12:00 | ADR-014 point 7, confirmed against the timetable |
| Point of no return | 11:00 (go/no-go 3), latest 11:15 | ADR-014 point 7 |
| Rollback | A before DNS: 0 data lost, 30 min. B before 11:00: at most 30 min of Azure activity, 45 min target, carry-back script keeps order numbers. After 11:00: fix forward. | ADR-014 point 7, improved (see discrepancy 7) |
| RPO and RTO | Migration rollback within 1 h and 4 h. Steady state met for zone failure and bad changes. **Not met for loss of the whole region** while OPN-503 is open. | ADR-010 |
| Application changes | 23 changes in four waves; AC-01 to AC-13 are the minimum to run on Windows App Service with 4.8 | Research, ADR-001, 004 to 009, 011, 013 |

## Corrections to the earlier plan (`azure-r1-migration-plan.md`)

1. **Date:** the plan's 6 June is replaced by 30 May (above).
2. **Rollback after DNS (plan section 6):** "export Azure orders and re-key them" is replaced by a rehearsed carry-back script that keeps order numbers, because the Azure sequence restarts at the same base as the old one and a re-keyed order could get a number already told to a customer.
3. **Rollback table row "reset `ExportedToStockPilot` if the Azure exchange ran":** removed. The Azure timers are enabled at 11:30, after the point of no return, so a rollback never meets an Azure run.
4. **Gate rule p95:** replaced (above).
5. **Missing in the timetable and now added:** read-only freeze of the old database at 06:20 (so the export is consistent and nothing can be written), post-copy scripts (sequence, contained users, `ExchangeFile`, `AuditIdentityMap`, seed), an Azure backup check before the point of no return, a "copy runs long" table with latest times, DNS time-to-live lowering on 24 May, a Friday go/no-go 0, a staff group check, and the smoke-test list S1 to S8.
6. **Application changes:** 17 became 23. Mapping old to new: 1 to AC-08; 2 to AC-09; 3 to AC-05; 4 to AC-06; 5 to AC-07; 6 to AC-10; 7 to AC-14; 8 to AC-11; 9 to AC-03 and AC-04; 10 to AC-13; 11 to AC-12; 12 to AC-15 to AC-19; 13 to AC-15 (parity test) and AC-18; 14 to AC-01; 15 to AC-02 and AC-23; 16 to AC-03; 17 to AC-15 to AC-17. New: AC-20 to AC-22 (ES-14 modernization).
7. **Line references in the research:** `Tests.csproj:41-44` is `:41-45`; `Web.csproj:57-74` is `:45-73`. All other cited lines were opened and found as stated (196 line checks run).
8. **A fact the earlier plan did not state:** the first Azure export (Monday 02:00) is expected to be empty because nobody confirms orders on Sunday, so the first export with real orders is Tuesday 1 June 02:00; hypercare checks two nights.
9. **Another fact:** with `WEBSITE_TIME_ZONE` set, the only residual effect of the UTC database clock is the price-agreement lookup between 00:00 and 02:00 local (`SqlOrderDeskStore.cs:244` against `DATE` columns, `001-schema.sql:28-29`). Pricing in business hours is unchanged.

## Discrepancies against the architecture documents (route to the architect)

| # | Where | Finding | Suggested change |
|---|---|---|---|
| 1 | `adr-014-migration-method-and-cutover.md` Decision point 2; `high-level-design.md` section 14 step 4; plan section 3 (P2 exit) | "p95 x 1.5 <= 150 minutes" cannot be computed from two or three rehearsals | Use the slowest run: copy <= 100 min |
| 2 | `adr-014` Decision point 8 and `high-level-design.md` section 12 DO-24 | Date clash (6 June vs ASM-22 30 May) still open | Record the owner's decision; this plan proposes 30 May |
| 3 | `adr-014` Decision point 6; `low-level-design.md` section 7 | Post-copy steps omit creating `dbo.ExchangeFile` (ADR-004 point 5, DA-22) and seeding it with the last on-prem file hashes, so the first Azure import treats the old `shipments.csv` as new (harmless through the status filter, noisy) | Add both to ADR-014 point 6 and LLD section 7 |
| 4 | `adr-014` Decision point 7; `adr-010` | Go/no-go 3 at 11:00 does not require a visible Azure automated backup; ADR-010 does not say when the first restore point exists. Until then the frozen old database is the only safety net. | Add the criterion and state the first-restore-point time once measured |
| 5 | `adr-002` Decision point 3; `low-level-design.md` section 15 (`tst` serverless 0.5 to 2 vCores, Basic web plan) | Timed rehearsals in `tst` are not representative. A temporary larger `prd` size for the import is also possible and `prd` is fixed at 2 vCores. | Add a rehearsal sizing parameter and, if needed, a temporary `prd` size lowered after the window; price it |
| 6 | `adr-002` Decision point 1 (Entra-only server) against `adr-014` Decision point 1 (DMS option); `low-level-design.md` R22 (database created by Bicep) | Learn's DMS tutorial describes a SQL login on the target; SqlPackage import is documented as creating a new database, while Bicep creates `NorthwindOrders` with zone redundancy and retention | Confirm in Rehearsal 1 (MP-08, MP-10): import into the existing empty database with an Entra token; otherwise change who owns the database resource |
| 7 | `adr-014` Decision point 7 and Consequences (last bullet) | Rollback after DNS says "re-key orders created in Azure". Order-number collision risk because the Azure sequence restarts at the same base. | Adopt the carry-back script that keeps numbers (migration plan section 7.3) and drill it |
| 8 | `adr-014` Decision point 3 | Contingency replication is "not designed". Its conditions are not recorded. | Record: SQL Server 2014 publisher at RTM CU10 or SP1 CU3, one-way push, distribution database on the source, own rehearsal, trigger = method gate on 26 April |
| 9 | `adr-004` Decision point 2, `low-level-design.md` section 7 (parity mode), and story `US-AZ-063` in `azure-r3.md` | The first Monday export is empty (no Sunday confirmations); the story "verify the first StockPilot night run" would pass or fail on nothing. Parity import is 02:30 in the LLD but the sources say "02:00 job". | Accept "0 rows" for Monday and require Tuesday; align the import time with RO-02 |
| 10 | `adr-004` (PO-05), `adr-005`, `adr-013` against `docs/product/backlog-dotnet.md` (`US-NET-075`, `US-NET-076`, PAIR-09 text) | Two owners for the audit-gap fix: SQL procedures (`track-dotnet`, unplanned) or the new Exchange jobs (Azure track) | Decide one owner (OPN-14) and mark the other superseded |
| 11 | `adr-001` Decision point 5; `adr-009` Decision point 2 | "No deployments Monday to Saturday 06:00 to 20:00" has no emergency exception for the hypercare week | Add a named approver and a rule |
| 12 | `adr-010` DA-08 | The 2.7-hour restore estimate uses a 100 Mbit/s transfer, but a point-in-time restore stays inside Azure; the figure is conservative, not wrong | Keep as a stand-in; replace with the US-AZ-045 and US-AZ-059 measurements |

Product-document finding (route to the product owner, not the architect): `azure-r3.md` header says the release was approved on 2026-11-26, but `azure-r2.md` section 7 and `azure-r3.md` section 6 still say OPN-02, OPN-12 and the rehearsal record are needed "before azure-r3 is approved". The plan reads this as a build go-ahead (MP-12).

## Open gaps (what this depth did not close)

1. **Copy speed is unproven.** The 120-minute budget and the 100 Mbit/s stand-in are assumptions; the rehearsals and the method gate decide.
2. **Source support is unconfirmed:** SqlPackage and DMS from SQL Server 2014 (not stated on the Learn pages read); the patch level of `NWSQL01` for the replication contingency (MP-07).
3. **Contents of the SQL Agent job and Windows task** (RO-01, RO-02) and the **file contract** (RO-03) are unknown; they can change the exchange design.
4. **Other readers of the database** (RO-05) and a full assessment (RO-15).
5. **No team owns the code changes** (OPN-02, OPN-12). The cut-over cannot happen without a runnable build; risk R-01, trigger 31 March 2027.
6. **Finance write path** after `NWFS01` leaves (DO-07, OPN-19): does not block the database cut-over, blocks C-01 for `NWFS01`.
7. **Regional loss does not meet RTO 4 h** (OPN-503). Stated plainly in the plan.
8. **Cost** of the overlap and the C-04 verdict are in the separate cost estimate (not read or duplicated); ESU amounts are open (OPN-15).
9. **Privacy of production data in `tst`** (MP-02) and who may restore the backup for rehearsals (MP-03).
10. **Platform facts that are Azure platform knowledge, not verified:** `app_offline.htm` as the maintenance page, manual start of a timer function, the time to the first Azure backup, `User.Identity.Name` content under App Service authentication, the libraries on .NET Framework 4.8. Each is an **ASSUMPTION** with an owner in the two documents.

## Checks run

- Every `file:line` in `orderdesk-application-changes.md` was checked against the file on disk with a script (196 checks; the 3 flagged were range ends or a continuation line and are correct as ranges).
- Weekday and transfer-time arithmetic checked with a script: 30 May, 6 June, 27 June 2027 are Sundays; 30 June 2027 is a Wednesday; 28 March 2027 is a Sunday; transfer times for 55 GB and 134 GB at 50, 100, 200 and 500 Mbit/s.
- Both documents end with a heading `Status` and the final line `Status: complete`.

## Second pass, 2026-12-01 (alignment with the architect's reconciliation and the cost estimate)

Inputs read: `docs/architecture/low-level-design.md` section 17 and section 7 (X1 to X3), ADR-014 (full), ADR-010 point 7, ADR-008 point 5, ADR-001 point 5, ADR-002 point 3, `docs/migration/cost-estimate.md` (sections 1, 6, 8, 11, 12, 15, 17). Files written: the same three. Nothing in `docs/product/`, `docs/architecture/`, `infra/` or `docs/migration/cost-estimate.md` was edited. No Azure command was run.

**Outcome of the 12 discrepancies:** all 12 are reconciled in the architecture (LLD section 17.1). The plan now says "reconciled" instead of "reported", and no longer carries them as open architecture points.

### Edits to `docs/migration/migration-plan.md`

| Area | Edit |
|---|---|
| Header | Added "Revision" row; "Reads with" now names LLD section 17 and the cost estimate |
| Section 1 | Added a cost pointer with the base figure and link |
| Section 3.3 | Date text now says ADR-014 decision 8 was reconciled to 30 May with fallbacks 6, 13, 20, 27 June; DO-24 stays OPEN until Marc Dubois records it; **6 June as a fallback is not in ASM-22 (13, 20, 27 June)**: recorded OPEN as MP-13 for the product owner |
| Section 4.2 | BACPAC row: Entra-only import by a **time-limited member of `sg-nw-orderdesk-sql-admins`**, empty-database import is an ASSUMPTION (MP-08). DMS row: **dropped** unless the owner accepts a temporary SQL login (MP-10, default no). Replication row: conditions from ADR-014 point 3 |
| Section 4.3 | Gate text cites the reconciled ADR-014 point 2 (slowest copy, <= 100 min); DMS comparison removed from the gate table; replication needs MP-07 patch check |
| Section 4.5 | Post-copy steps now include compatibility level 120 by T-SQL, **X1, X2, X3 as a table**, and removal of the operator from the admin group |
| Section 4.7 | `ExchangeFile` seed no longer a "gap"; parity import time vs RO-02 stays OPEN |
| Section 5 | `tst` database scaled to 2 vCores per rehearsal window (`sizing.sqlMinVCores` `'0.5'` to `'2'`); `tst` gateway only in rehearsal windows; exchange timers off by default; RC-7 also records time to first restore point |
| Section 6.2 | CO-01 (operator added to the admin group at 05:45), CO-09 (Entra authentication), CO-10 (X1 to X3, compatibility level, operator removed), CO-17 and CO-18 (**visible, restorable Azure backup (restore point)** before the point of no return; if absent, Ahmed Benali chooses between waiting to 11:15 and rollback B); database-size note now points to MP-16 |
| Section 7.4 | **Emergency-deployment exception** (production-down or data-integrity only; approver Ahmed Benali via the `prd` environment approval; Lena Varga told first; evidence pack; no agent approves; Marc Dubois to confirm, MP-14) |
| Section 7.5 | Overlap cost row points to the formula in section 15 |
| Section 7.6 note | Restore-point sentence updated |
| Risks, assumptions | R-18 updated (MIXED high case, portal not included); R-19 added; MA-05 and MA-08 updated; MA-17 added |
| Section 13.3 | MP-10 reworded; **MP-12 and MP-13 record the two plan-vs-release inconsistencies for the product owner** (`docs/product` not edited); MP-14 to MP-16 added |
| Section 14.1 | C-04 row now points to section 15 and the cost estimate |
| **New section 15 "Cost of the move"** | 15.1 run cost (low 1,024, base 1,133, high 1,458; PASS / PASS / MIXED vs 1,350; portal not included); 15.2 overlap **formula only** (no ESU or licence figure exists, OPN-15, Marc Dubois); 15.3 `tst` gateway (EUR 0 / 40.88 at 183 h / 163.08 all month; about EUR 1.79 per 8-hour window, derived), `tst` database 2 vCores (about EUR 9.51 per 8-hour day, derived in ADR-002), `/health` must not wake the `tst` database (83.23 to 303.79), budget placeholders; 15.4 copy transfer (EUR 1.53 in, 6.49 rolled back, 8.01 with rollback, about 24 for three runs; estimate uses 168 GB, plan sizes about 189 GB); 15.5 unpriced items. Link to `cost-estimate.md`. Status renumbered to section 16 |

### Edits to `docs/modernization/orderdesk-application-changes.md`

AC numbering is stable: AC-01 to AC-23 are unchanged in number and title (AC-13 title gained "(no database query in `tst`)").

| Item | Edit |
|---|---|
| AC-13 | `/health` must **not** query the database in `tst`; proposed app setting `Health__CheckDatabase` (`false` in `tst`, `true` in `prd`, ASSUMPTION, name is a proposal, OPEN R-HLTH); test with a fake store that records zero calls; cost reason EUR 83.23 against 303.79 |
| AC-17 | Event name `ExchangeFileRejected` recorded as **OPEN** (R-EVT); alternative `ExchangeFile` row with status `Rejected`; success event names `ExchangeExportSucceeded` and `ExchangeImportSucceeded` |
| AC-18 | `Exchange__Enabled` false by default in both environments; false also disables the three exchange alerts |
| AC-22 | Keeps the `Health__CheckDatabase` switch |
| **AC-24 (new)** | Post-copy database scripts: sequence restart, compatibility level 120, contained users, **X1 create `ExchangeFile`, X2 seed it, X3 leave timers off**, `AuditIdentityMap`; idempotent; ready for Rehearsal 1 |
| **AC-25 (new)** | Carry-back script for rollback B that keeps order numbers |
| **AC-26 (new)** | Validation scripts V1 to V9 and the invoice-year check |
| Header, section 2, tests table, notes, assumptions (AA-08, AA-09), OPEN items (R-HLTH, R-EVT, R-AUD, MP-08), traceability (BLK-11, 19, 22), status | Updated; section 2 got a "Wave 5" block and a totals line for it |

Re-verified `file:line` for every seam added or touched in this pass (26 checks, 0 mismatches). Seams in AC-24 to AC-26: `001-schema.sql:33,35-48,47,51-62,64-73,69`; `SqlOrderDeskStore.cs:138,148,157,198-206,204,244,281,286`; `InvoiceStore.cs:39`; `OrdersController.cs:126`; `003-stockpilot-exchange.sql:11`.

### Open gaps after the second pass

1. The cost of a temporary larger `prd` size for two days and of the replication contingency is not priced (MP-16).
2. No ESU, licence or data-centre figure exists (OPN-15): overlap cost is a formula only.
3. The cost estimate uses 168 GB for the copy; the plan sizes about 189 GB. Difference is cents.
4. The setting name `Health__CheckDatabase`, the event name `ExchangeFileRejected` and the file names of the cut-over scripts are proposals, not decided.
5. All earlier open gaps (copy speed, bandwidth, SQL Agent job and task, direct readers, no code owner OPN-02/OPN-12, finance write path, regional loss) are unchanged.

## Third pass, 2026-12-02 (review fixes, `reviews/2026-12-01/azure-r1-review.md`)

Files written: `docs/migration/migration-plan.md`, `docs/modernization/orderdesk-application-changes.md`, this record, and (F-06, F-18, F-32 only, each marked "corrected 2026-12-01 after review") `plans/2026-12-01/azure-r1-migration-plan.md`. No deployment, no Azure sign-in, no `az` command. Nothing in `docs/product/`, `docs/architecture/`, `infra/`, `src/`, `database/` or `cost-estimate.md` was edited.

| Finding | Edit |
|---|---|
| **F-02 (High)** | Go/no-go 0 stays **Fri 28 May 12:00**. The final invoice delta **I-4 moved to Fri 10:00** (checked by 11:30), so every criterion is known by 12:00. A closing delta **I-4b at 16:00** is added and is **not a gate**; Sunday I-5 (06:15) and the 15-minute delta cover it. Changed: section 3.2 row, section 4.6 table (I-4, I-4b), section 6.1 (new 10:00 and 16:00 rows, gate wording) |
| **F-03 (High)** | Disclosed in sections 4.3 and 6.4 (same wording as ADR-014 point 2): downtime 4 h 20 min (worst case 4 h 50 min); BR-13 window of 6 h met; **ASM-503's 4 h exceeded by 20 minutes (50 in the worst case)**; timings **not changed**. Also stated: if ASM-503 means all steps from 06:00 to 11:45, they run 5 h 45 min (1 h 45 min over). **OPEN DO-29** (Ahmed Benali with Marc Dubois) in section 13.2; Verdict sentence no longer says "safe to start" |
| **F-06** | Lead's plan conflict 2: "zone-redundant" corrected to **geo-zone-redundant (GeoZone)** per ADR-010 decision 1, LLD section 14, `prd.bicepparam` |
| **F-12** | New migration-plan **section 4.8** with controls PC-1 to PC-8 (encrypt BACPAC at rest and in transit, limit access, delete after validation, mask `tst` data after V1 to V9, end date for `tst` data, encrypted final backup, no customer rows in evidence). BACPAC is **no longer kept 7 years** (D-2, MA-12, MP-09 changed): only the encrypted final backup is. R-16, section 5 bullet and the BACPAC row point to 4.8. **MP-02 stays OPEN** (Lena Varga, Ahmed Benali), to be decided before Rehearsal 1 (Fri 9 April); default meanwhile: masked copy |
| **F-14** | AC-24 item (3) now uses the **table-level grants of Bicep change record section 8.4** for both identities (no `db_datareader`, `db_datawriter`, `db_owner`); seams re-verified against `SqlOrderDeskStore.cs` (35-36, 55, 86-87, 107, 138, 157, 185, 201, 212, 227, 243-244, 281: 14 checks, 0 mismatches); permission tests added; AC-05 and migration-plan check V8 aligned; approval OPEN-F14 (Ahmed Benali) |
| **F-15** | Headline in migration-plan section 1 and 15.1 and the C-04 traceability row now lead with: **Azure platform (prd + tst) PASS at base; C-04 as a whole INCOMPLETE because the portal is not priced** |
| **F-18** | Lead's plan: D1 to D7 paths corrected to the delivered files (`high-level-design.md`, `low-level-design.md`, `decisions/adr-*.md`, `.py` diagram scripts with PNG and SVG **not yet rendered**, `cost-estimate.md`, `migration-plan.md` (cut-over runbook = section 6, rollback = section 7), `orderdesk-application-changes.md`); D1 summary file marked not delivered; validation commands fixed (BLK count run: 23). **Crosswalk plan items 1 to 17 to AC-nn** added to the Lead's plan section 8 and to the application-changes notes |
| **F-25** | Section 3.2: "Sun 6 Jun" split into a fallback row and a hold-ends row |
| **F-26** | Section 6.4: unused time restated: **1 h 30 min** after the downtime ends (10:30 to 12:00), **1 h** after the all-clear (11:00 to 12:00); rollback-margin sentence updated |
| **F-31** | AC-08: Learn claim now cites <https://learn.microsoft.com/en-us/azure/app-service/configure-authentication-user-identities> (section "Framework-specific alternatives"), **verified by fetching the page**; the page's default claims-mapping note supports the claims helper |
| **F-32** | Lead's plan D4: actual modules named (no `tags` module: tags are functions in `naming.bicep`; no `exchange` module: Function app is in `web.bicep`); path `infra/azure/orderdesk/` |
| Cascade F-10 | Plan SC-02, RC-7 and section 7.6: bad-change RTO now "**not yet evidenced**" (2.7 h desk estimate), "conservative" argument dropped, as in ADR-010 |
| Cascade F-11 | CO-13 gets an evidence step ("assignment required" screenshot or Graph query, group members) |
| Cascade F-16 | **OPEN DO-28** (BR-04 is a BA-02 requirement; Lena Varga, Pieter Janssens) in sections 4.7 and 13.2 |
| Cascade F-01 | Section 1 **scope note**: this plan is r2 and r3 scope carried forward as proposed input; **OPEN DO-26** (Lena Varga with Ahmed Benali); `docs/product` not edited |
| Cascade F-13 | **OPEN DO-27** (WAF, not in the estimate, at least EUR 309 a month; Ahmed Benali) in 15.1, 15.5 and 13.2 |
| **Cost cascade** | Section 15.4 now uses **189 GB: EUR 1.72 copy in, 8.21 rollback copy-back, 9.93 per copy cycle with rollback, about 30 for three cycles, +1.91 per cycle** (not "a few cents"). 15.1: high case with levers C, D, G is **MIXED (1,365.13)** and needs relaxations of NFR-08, NFR-06 and ES-26; the `tst` budget of EUR 300 is also exceeded in the high case with the gateway off (440.12); **budget basis OPEN CE-O14** (Marc Dubois); MP-15 and the 15.3 budget row updated |

Also recorded: the two plan-vs-release inconsistencies stay OPEN for the product owner as **MP-12 and MP-13** (unchanged from the second pass).

### Open gaps after the third pass

1. **DO-29 is not decided:** the timetable exceeds ASM-503 and the meaning of "steps" is open.
2. **MP-02 (production data in `tst`) is not decided;** the plan assumes a masked copy until it is. Disk encryption on the migration workstation and backup encryption on `NWSQL01` are assumptions (PC-1, PC-7).
3. **DO-26, DO-27, DO-28 and CE-O14 are owner decisions** outside this track's writing; nothing in `docs/product/` was changed.
4. The Lead's plan is otherwise unchanged and still names `docs/migration/orderdesk-azure-blocker-assessment.md` as not delivered; the diagram PNG and SVG files are still not rendered.
5. All earlier gaps (copy speed, bandwidth, SQL Agent job and task, direct readers, code owner OPN-02 and OPN-12, finance write path, regional loss) are unchanged.

## Fourth pass, 2026-12-02 (re-review R-01)

Re-review item **R-01 (Medium)**, `reviews/2026-12-01/azure-r1-review-2.md`: the Squad Lead's plan still named 6 June 2027 as the target. Fixed in `plans/2026-12-01/azure-r1-migration-plan.md`, each edit marked "corrected 2026-12-01 after review, R-01". Only that plan and this record were written; nothing else was touched; no Azure command was run.

| Where in the Lead's plan | Edit |
|---|---|
| Section 2, the date paragraph (line 40) | Target is now **proposed Sunday 30 May 2027** (ASM-22, ADR-014 decision 8) with fallbacks **6, 13, 20 and 27 June**; decision **OPEN DO-24** (Marc Dubois); month-end risk for Finance noted (Julien Moreau) |
| Section 7, assumption row (line 119) | "6 June 2027 date" replaced by "30 May 2027 proposed date (6 June is the first fallback)" |
| Other stale statements found in the same plan | **P2 exit criterion** "Copy p95 x 1.5" changed to the slowest-copy gate (<= 100 min, ADR-014 decision 2); **timetable row 06:45-08:45** "rehearsal p95" changed the same way; **last timetable row** now states worst-case downtime 4 h 50 min and discloses that ASM-503's 4 h is exceeded by 20 minutes (50 in the worst case), **OPEN DO-29**; **rollback paragraph** "re-key" replaced by the carry-back script that keeps order numbers, and the "reset `ExportedToStockPilot`" step removed (timers are enabled only at 11:30); a **pointer** says the draft timetable and rollback are superseded by `docs/migration/migration-plan.md` sections 6 and 7; **D4 acceptance** notes the real AVM coverage and the open ES-22 exception (OPEN-F08) |
| Checked and found not stale | Grants: the plan has no `db_datareader` or `db_datawriter` text (item 3 and 2 only say no password and restrict by group). Backup redundancy: already corrected to GeoZone (F-06). Module names and delivered paths: already corrected (F-18, F-32) |

Gap left as is: the Lead's plan keeps its original draft timetable body for history; the final times are in the migration plan.

Status: complete
