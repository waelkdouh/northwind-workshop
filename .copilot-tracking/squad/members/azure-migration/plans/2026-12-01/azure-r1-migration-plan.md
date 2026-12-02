# Plan: move Order Desk and `NorthwindOrders` to Azure (release `azure-r1`, tag `product/azure-r1`)

| Field | Value |
|---|---|
| Date / stage | 2026-12-01, Plan stage, `depth=quick`, one recommended approach, no alternatives matrix |
| Track / release | `track-azure` (BA-01), `azure-r1`; r2 and r3 are cited where the migration needs them |
| Inputs read | Research `research/2026-12-01/azure-r1-migration-blockers-research.md` (BLK-01..23, RA-01..14, RO-01..16), `knowledge-docs/*.md`, `docs/product/releases/azure-r1.md`, r2/r3 story lists |
| Hard limits | Nothing is deployed, no Azure sign-in, no resource created (ES-27). Every output is validated locally and reviewed |
| Implement shape | **deliverable-fan-out**: 5 artifact-owning roles (azure-architect, architect, iac-author, cost-manager, modernizer) own deliverables with real paths |
| Verdict | **Safe to plan at this depth, with gaps.** Not "blocked": the blockers are evidenced, and every unknown is an OPEN item with an owner. The gaps in section 9 must close before r2 stories are built, not before r1 design |

Rule used everywhere (ES-02): each table row, decision and step ends with `(source: ...)` naming `BR-`, `NFR-`, `C-`, `CS-`, `ES-`, `BLK-`, `US-AZ-`, `OPN-`/`RO-`. An item with no source is an **ASSUMPTION:** (ES-03); a question nobody can answer from the sources is **OPEN:** (ES-04).

## 1. Recommended approach (one path)

| Area | Recommendation | Why (source) |
|---|---|---|
| Web tier | **Azure App Service, Windows, one instance, HTTPS only, TLS 1.2+**; runtime is a parameter so the 4.8 build runs first and `net10.0` later. VNet integration for outbound, private endpoint for inbound is not needed (public staff site behind Entra sign-in) | ASM-501, ES-21, C-06, CS-01, RA-01, US-AZ-010, OPN-02 |
| Database | **Azure SQL Database (single database, General Purpose, zone redundant, France Central)**, database name `NorthwindOrders`, collation `French_CI_AS`, private endpoint, Entra-only authentication. ADR-002 confirms; criteria in section 4 | Schema is portable (research section 3), agent/`xp_cmdshell`/`BULK INSERT` must leave the database on either target (BLK-15..17), 48 GB (CS-07), ES-21, ES-25 |
| StockPilot exchange | **Azure Functions timer jobs outside the database**, in the VNet: *export* reads `Confirmed` orders through SQL and writes the CSV; *import* reads `shipments.csv`; both move files by **SFTP over a dedicated Azure-to-Antwerp tunnel (not via Lyon)**; SFTP key in Key Vault; schedule is a parameter (`02:00 Europe/Paris` at cut-over for parity, then an intraday interval); files staged in a private blob container for replay and audit | CS-10, C-03, BLK-15..18, US-AZ-009, US-AZ-035..038, NFR-05 |
| Exchange behaviour | **Keep the file contract, fix the defects** (transaction: mark exported only after upload is confirmed; audit row for `Picking`; filter and archive so the shipment audit is written once). Needs product-owner sign-off | BLK-19, BLK-21, NFR-08, RO-14, PAIR-09 |
| BR-04 freshness | Design for **polling every 15 minutes** (parameter, 5..60). **ASSUMPTION:** 15 min is "up to date" because BR-04 gives no figure. Today's `Picking` is self-assigned at export, so the real gain is `Shipped` arriving sooner, and only if StockPilot writes `shipments.csv` more often than nightly | BR-04, BLK-20, C-03, RO-07, RO-08, RO-09 |
| Invoices | **Azure Blob Storage, private endpoint, read-only managed identity for the web app**; layout `{year}/{invoiceNumber}.pdf` (maps 1:1); one-time AzCopy of about 134 GB by June 2027 before the window; finance write path is OPEN | BLK-04, CS-08, CS-11, RA-12 (Azure Files needs a key), NFR-05, US-AZ-040..043 |
| Identity | **Microsoft Entra ID** for staff (App Service authentication first, code-level sign-in by the .NET track), "assignment required" on the enterprise app, groups for access; managed identity for SQL, Blob, Key Vault | BLK-01, BLK-07, NFR-04, NFR-05, CS-09 (Entra Connect exists), ASM-517 |
| Logging | `ILogger` with Application Insights, one Log Analytics workspace per environment, diagnostics from every resource, alert on downtime Mon-Sat 06:00-20:00 CET; the logger must never throw after an order is committed | BLK-03, BLK-11, ES-16, ES-26, NFR-01, US-AZ-018..020 |
| Session / draft | **No session cache in r1** (US-AZ-012); single instance with affinity; the draft is lost on restart (accepted, not order data); .NET track replaces it before any scale-out | BLK-05, CS-16, RA-13, PAIR-07, US-AZ-012 |
| Resilience | Zone redundancy in region, point-in-time restore 35 days (matches CS-07), long-term retention for the 7-year audit, **no secondary region unless OPN-503 says so** | NFR-06, NFR-08, ES-20, OPN-503 |

## 2. Phases

| Phase | Release | Outcome | Exit criterion |
|---|---|---|---|
| P0 Decide | before build | OPEN items that block design are answered or given stand-ins; ADR-001, 002, 012 accepted | Ahmed Benali signs ADR-002 and ADR-012 (source: OPN-503, OPN-02) |
| P1 Foundation `tst` | `azure-r1` | HLD/LLD, ADRs, diagrams, Bicep for `tst` (and `prd` entry point validated only), cost model with C-04 verdict, migration plan and cut-over runbook drafts, application change list | All 7 deliverables pass their validation command (section 3) |
| P2 Prove data and exchange in `tst` | `azure-r2` | Two timed database copies, rollback drill, restore test, exchange golden-file tests against a **test** SFTP folder, invoice copy checked | Slowest rehearsal copy x 1.5 <= 150 min (slowest <= 100 min; ADR-014 decision 2) *(corrected 2026-12-01 after review, R-01)*; restore meets RPO 1 h and RTO 4 h (source: NFR-06, US-AZ-033, US-AZ-045) |
| P3 Build `prd` | `azure-r3` | `prd` resources, budgets, runbook rehearsed, freeze announced | Runbook rehearsed twice (source: US-AZ-061) |
| P4 Cut over | `azure-r3`, Sunday window | See section 6 | Order Desk live on Azure inside 06:00-12:00 CET (source: BR-13) |
| P5 Exit | `azure-r3` | First Monday 02:00 Azure exchange verified, VPN to Lyon removed, `NWWEB01` and `NWSQL01` off, ESU stopped | C-01, C-02 met by 30 June 2027 (source: US-AZ-063..068) |

**ASSUMPTION (owner Marc Dubois):** proposed cut-over **Sunday 30 May 2027** (ASM-22; ADR-014 decision 8), with fallback Sundays **6, 13, 20 and 27 June** (the lease ends 30 June 2027, C-01). The decision is **OPEN DO-24** (Marc Dubois); Monday 31 May is a month-end day for Finance (OPEN, Julien Moreau). Avoid Sunday 28 March 2027 (clock change at 02:00). Dates are indicative (ASM-19). *(corrected 2026-12-01 after review, R-01)* The earlier text named 6 June as the target.

## 3. Deliverables, owners, paths and checks

Dependency order: **Wave A** architect (D2 HLD/LLD/ADRs) with D7 and D1 publication in parallel, because both start from research alone; **Wave B** D4 IaC, D5 cost and D6 migration plan in parallel once the LLD resource table and ADR-001/002/004/010/012 are accepted; **Wave C** D3 diagrams by the azure-architect right after the LLD table is frozen, regenerated if D4 changes any resource name; **Wave D** tester review of all (gate before hand-off).

| # | Deliverable | Owner role | Output paths | Depends on | Acceptance criteria | Validation command |
|---|---|---|---|---|---|---|
| D1 | Blocker assessment (file:line) | modernizer (promotes the finished research) | Source of record stays `.copilot-tracking/squad/members/azure-migration/research/2026-12-01/azure-r1-migration-blockers-research.md`; published summary `docs/migration/orderdesk-azure-blocker-assessment.md` (ES-09) **not delivered**; the research file is the source of record *(corrected 2026-12-01 after review, F-18)* | none (DONE) | All 23 BLK with file:line, marked fact / ASSUMPTION / OPEN as section 7; no change of severity without a note | `grep -c "^| BLK-" .copilot-tracking/squad/members/azure-migration/research/2026-12-01/azure-r1-migration-blockers-research.md` equals 23 (run 2026-12-01: 23) |
| D2 | HLD, LLD and decision records | azure-architect (HLD, LLD); architect = ADR Creator (ADRs) | `docs/architecture/high-level-design.md`, `docs/architecture/low-level-design.md`, `docs/architecture/decisions/adr-nnn-<kebab-title>.md` (section 5) *(corrected 2026-12-01 after review, F-18)* | D1; P0 answers or stand-ins | HLD covers web, data, StockPilot exchange, invoices, identity, logging, session, DR. LLD has one **resource table** (name per ES-23, SKU, subnet, private endpoint, identity, diagnostics, tags) that D4 and D5 consume. HLD contains a trace table BR/NFR/C -> element. Every ADR has context, decision, criteria, consequences, sources, owner, status | `grep -L "(source:" docs/architecture/*.md` returns nothing; reviewer checks every `BLK-` Blocker has a design element |
| D3 | Diagrams HLD + LLD | azure-architect | Scripts and outputs side by side: `docs/architecture/high-level-design.py`, `low-level-design.py` and `low-level-design-exchange.py`, with `.png` and `.svg` next to them (ES-38); the PNG and SVG files are **not yet rendered** (render pending) *(corrected 2026-12-01 after review, F-18)* | D2 LLD table frozen | `diagrams>=0.25.1` scripts with `outformat=["png","svg"]`, `show=False`; every Azure service a `diagrams.azure` node; Lyon, Antwerp, StockPilot with `diagrams.onprem` nodes (not Azure services); no Mermaid; labels match D2 names | `python3 -m pip show diagrams` (>=0.25.1), `dot -V`, then `cd docs/architecture && python3 high-level-design.py && python3 low-level-design.py && python3 low-level-design-exchange.py`; `ls *.png *.svg`; `grep -ril mermaid docs/architecture` returns nothing |
| D4 | Bicep `tst` + `prd` | iac-author | `infra/azure/orderdesk/modules/*.bicep` as delivered: `naming` (the four tags are functions in `naming.bicep`; there is no `tags` module), `network`, `web` (the Exchange Function app is declared in `web.bicep`; there is no `exchange` module), `sql`, `storage`, `keyvault`, `monitoring`, `alerts`, `identities`, `rbac-rg`, `roles`, `policy-guardrails`, `budget`, `vpn-gateway`, `vpn-connections`, `orderdesk-stack`, `types` *(corrected 2026-12-01 after review, F-32)*, `infra/azure/orderdesk/tst/main.bicep` + `tst.bicepparam`, `infra/azure/orderdesk/prd/main.bicep` + `prd.bicepparam`, `infra/azure/orderdesk/README.md`; change record in `.copilot-tracking/squad/members/azure-migration/changes/` | D2 LLD table; ADR-012 | One `main.bicep` and one `.bicepparam` per environment (ES-22); AVM where a module exists (ASM-307; as delivered, AVM is used for the resource group, NSGs, DNS zones, identities and the Log Analytics workspace, and plain declarations for the rest: the ES-22 exception is **OPEN-F08**, Ahmed Benali, in the IaC change record) *(corrected 2026-12-01 after review, R-01)*; names ES-23, tags ES-24, EU-only region guard (NFR-03); private endpoints, managed identities, no secret or password parameter (ES-17, ES-25, NFR-05); diagnostics to the workspace (ES-26); no Kubernetes (C-06); `prd` is a **build-validated preview**, not r1 scope | `az bicep build --file infra/azure/orderdesk/tst/main.bicep --stdout >/dev/null` and the same for `prd`; `az bicep lint`; `grep -rniE "password\|secret\|sharedaccesskey\|aks\|kubernetes" infra/` shows only Key Vault references; nothing is deployed |
| D5 | Monthly cost, `tst` and `prd`, vs C-04 | cost-manager (price lookups through researcher; the Retail Prices API is public, no sign-in) | `docs/migration/cost-estimate.md` (ES-09) *(corrected 2026-12-01 after review, F-18)* | D2 resource table; ASM-301..305 | Line per resource with SKU, meter, EUR, price date; Log Analytics at low/base/high GB; separate totals `tst`, `prd`, combined; verdict against EUR 1,350 pass line and EUR 1,500 (ASM-302); portal share stated as ASSUMPTION; saving from stopped licences/ESU **listed as OPEN** (OPN-15) | `grep -c "Verdict: Azure platform" docs/migration/cost-estimate.md`; reviewer re-adds the totals from the table |
| D6 | Phased migration plan with data migration, cut-over, rollback | modernizer = Squad SQL Migration Advisor (database path, method, cut-over); azure-architect reviews | `docs/migration/migration-plan.md` (one file: the cut-over runbook is its section 6 and the rollback runbook its section 7; no separate `runbook-*.md` files were delivered) *(corrected 2026-12-01 after review, F-18)* | D2 (ADR-002, 004, 010, 014); RO-01..05 stand-ins | Phases P0-P5 of this plan; data migration with method, timing evidence and checks; time-boxed cut-over inside Sunday 06:00-12:00 CET; rollback with decision times; meets RPO 1 h and RTO 4 h with a test that proves it | `grep -cE "06:00\|12:00\|RPO\|RTO\|go/no-go\|rollback" docs/migration/*.md` > 0 per file; the cut-over table's last row ends at or before 12:00 |
| D7 | Numbered application changes for the modernizing team | modernizer = Squad Modernization Planner | `docs/modernization/orderdesk-application-changes.md` (ES-11; AC-01 to AC-26) *(corrected 2026-12-01 after review, F-18)* | D1; ADR-001, 006, 007, 008, 009, 011 | Numbered list (section 8) with file:line seam, platform reason, test needed, owner track (OPEN where OPN-02/OPN-12 are open); no code is changed here | `grep -cE "^#### AC-" docs/modernization/orderdesk-application-changes.md` (equals 26) *(corrected 2026-12-01 after review, F-18)* >= 16; each row cites a BLK |

Tester (Squad Reviewer) reads D1-D7 against this plan and writes `.copilot-tracking/squad/members/azure-migration/reviews/`. It reads, it does not run tests; running `az bicep build` and the diagram scripts is the iac-author's and architect's own validation (**OPEN**: if no `qa-engineer` role exists, the Coordinator runs the commands).

## 4. Database target: recommendation and criteria (ADR-002, US-AZ-026, US-AZ-027)

**Recommend Azure SQL Database.** Switch to **SQL Managed Instance** only if the `NWSQL01` assessment (RO-15) finds one of these, each of which SQL Database cannot do:

| Criterion | Stays on SQL Database | Moves to Managed Instance |
|---|---|---|
| Other databases queried together with `NorthwindOrders` (cross-database queries), linked servers, CLR, Service Broker, Database Mail, other Agent jobs (RA-08, RO-05) | None found | Any found and not removable |
| Instance-level logins/permissions used by other systems reading the database directly (CS-27) | Can be re-created as database users or Entra principals | Cannot |
| Server time zone must stay Lyon time for SQL code (BLK-06) | Code supplies the date or uses `AT TIME ZONE` | Instance time zone required by unmovable code |
| Cost vs C-04 | Fits the EUR 1,350 line (D5) | Only if D5 still passes (MI is the larger cost driver, ASSUMPTION, D5 confirms) |

Facts both targets share: no `xp_cmdshell`, no local-disk `BULK INSERT` (RA-03, verified for MI), so the exchange moves out of the database in both cases (BLK-15, BLK-16). Compatibility level stays at the value found by the assessment, then is raised after the rehearsal. Sequence `OrderNumberSequence` is restarted at `MAX(order number)+1` after each copy (US-AZ-030).

## 5. ADRs the architect must write

File name `docs/architecture/adr-nnn-<kebab-title>.md`, `nnn` is three digits and is never reused, status `proposed` until the owner signs, header lists `Sources:` and `Owner:` (ES-02).

| ADR | Title | Sources |
|---|---|---|
| ADR-001 | Web hosting platform: Windows App Service, one instance, runtime as a parameter | ASM-501, ES-21, C-06, OPN-02 |
| ADR-002 | Database target: Azure SQL Database vs Managed Instance (criteria in section 4) | US-AZ-027, BLK-15..17, BLK-22, RA-03 |
| ADR-003 | Network: one VNet per environment, VPN to Lyon (temporary), independent Antwerp tunnel, private DNS | US-AZ-007..009, ES-25, CS-09, OPN-507 |
| ADR-004 | StockPilot exchange pattern: Functions timers, SFTP over the Antwerp tunnel, blob staging, schedule parameter | CS-10, C-03, BLK-15..18, BR-04 |
| ADR-005 | Exchange behaviour: preserve the file contract, fix the defects (needs product-owner decision) | BLK-19, BLK-21, RO-14, NFR-08 |
| ADR-006 | Invoice storage: Blob Storage with managed identity, one-way copy, finance write path | BLK-04, CS-11, US-AZ-040, OPN-04 |
| ADR-007 | Identity: Entra ID for staff, managed identities for data, audit "who" format | BLK-01, BLK-07, NFR-04, NFR-05, RO-12 |
| ADR-008 | Observability: workspace per environment, Application Insights, alerts, health endpoint | ES-26, BLK-03, BLK-11, NFR-01 |
| ADR-009 | Draft-order session state: no cache in r1, single instance, loss accepted | BLK-05, US-AZ-012, PAIR-07 |
| ADR-010 | Resilience and recovery: RPO 1 h, RTO 4 h, zone redundancy, backups, 7-year retention, secondary region (OPN-503) | NFR-06, NFR-08, ES-20, CS-23 |
| ADR-011 | Time zone and clock handling | BLK-06, CS-21, RA-05 |
| ADR-012 | Environments, subscription layout, region, naming, tags | ES-20, ES-23, ES-24, US-AZ-001..004, OPN-502 |
| ADR-013 | Add an `Exchange` project to the solution (ES-13 needs a record) | ES-13, ES-19, BLK-15, BLK-16 |
| ADR-014 | Migration method and cut-over approach (offline copy inside the window) | US-AZ-029, BR-13, NFR-06 |

## 6. Data migration, cut-over and rollback (input to D6)

**Before the window (P2-P3):** two timed `tst` copies and a rollback drill (US-AZ-033); invoices copied once with AzCopy, then delta-copied the Friday before (US-AZ-043); DNS TTL lowered to 300 s; Azure exchange timers deployed **disabled**; restore test proves PITR within RPO 1 h and a rebuilt database within RTO 4 h (US-AZ-045, NFR-06); freeze announced (US-AZ-061). Rule: **never both** the on-premises job and the Azure job (double export, BLK-19).

| Time (CET, Sunday) | Step | Check |
|---|---|---|
| 06:00 | **Go/no-go 1**: Sunday 02:00 batch finished and files synced, backups verified, runbook people present | Else stop, next Sunday |
| 06:10 | Maintenance page; stop the app pool on `NWWEB01`; disable SQL Agent job "NW - StockPilot nightly" and the Windows sync task (disable, do not delete) | No open connections |
| 06:30 | Final full backup of `NorthwindOrders` (the on-premises database is left untouched: it is the rollback source) | Backup checksum |
| 06:45-08:45 | Copy and load into Azure SQL Database through the private endpoint (method ADR-014; budget 120 min **ASSUMPTION**, replaced by the gate on the slowest rehearsal copy x 1.5 <= 150 min, ADR-014 decision 2 *(corrected 2026-12-01 after review, R-01)*) | Copy finished |
| 08:45-09:15 | Verify: row counts and checksums for every table, `MAX(OrderNumber)` and sequence restart, `OrderAudit` count, collation, a pricing check (CS-20) | All equal |
| 09:15 | **Go/no-go 2**: last easy rollback; decide by 09:30 | Written decision |
| 09:30-10:30 | Point web app settings to Azure SQL, smoke tests by three named staff over the host override: Entra sign-in, order list, create order, status change, invoice download, error log visible | Pages under 2 s (NFR-02) |
| 10:30 | DNS switch to the Azure web app | Users reach Azure |
| 11:00 | **Go/no-go 3**: after this, **fix forward only** | Alert and availability test green |
| 11:30 | Enable the Azure exchange timers for the **next 02:00 Monday run** (US-AZ-063); confirm on-premises job and task still disabled | One owner of the exchange |
| 12:00 | Window closes; planned downtime about 06:10-10:30 (4 h 20 min; worst case 4 h 50 min to 11:00), inside the 6-hour BR-13 window. **ASM-503 allows 4 h for in-window steps, so it is exceeded by 20 minutes (50 in the worst case): OPEN DO-29** (Ahmed Benali with Marc Dubois; ADR-014 decision 2) *(corrected 2026-12-01 after review, R-01)* | |

**This draft timetable and rollback are superseded by `docs/migration/migration-plan.md` sections 6 and 7** (final times, go/no-go 0 to 3, the restore-point criterion at 11:00, the carry-back script) *(corrected 2026-12-01 after review, R-01)*.

**Rollback.** *Before 10:30 (DNS not switched):* re-enable the app pool, the Agent job and the sync task; discard the Azure copy; no data is lost; target 30 min. *10:30-11:00:* revert DNS (TTL 300 s), carry the orders created in Azure since 10:30 back with a rehearsed **carry-back script that keeps their order numbers** (not re-keying; ADR-014 decision 7); re-enable job and task. *After 11:00:* no rollback; restore a new database from point-in-time (RPO 1 h, RTO 4 h) and fix forward. The Azure exchange timers are enabled only at 11:30, after the point of no return, so a rollback never meets an Azure run (the earlier reset-by-script step is not needed). A failed window uses the next fallback Sunday (US-AZ-064). **ASSUMPTION (Marc Dubois):** keep the on-premises servers intact and read-only until 7 days of clean running or 29 June 2027, whichever is first.

## 7. Findings: fact, ASSUMPTION or OPEN

| Class | Items | Handling |
|---|---|---|
| **Fact** (file:line in research) | BLK-01, 02, 04, 05, 07, 08, 09, 10, 11, 12, 15, 16, 19, 21 and the line evidence of all others | Cite as is |
| **ASSUMPTION** (platform knowledge, owner Ahmed Benali unless stated) | RA-01..RA-14 (RA-03 MI half and RA-04 second half verified on Microsoft Learn); inside BLK: provider limit (BLK-02, RA-04), failure mode (BLK-03, RA-07), UTC default (BLK-06, RA-05), culture (BLK-13, RA-06), collation (BLK-23, RA-11), Azure Files key (BLK-04, RA-12), growth (RA-14); ASM-301..307; this plan's 15-min poll, 120-min copy budget, **30 May 2027 proposed date (6 June is the first fallback)** *(corrected 2026-12-01 after review, R-01)*, 7-day hold | Each listed in the HLD assumptions table with its owner |
| **OPEN** (needs a named person) | BLK-17, 18 (RO-01, RO-02, OPN-18), BLK-21 (RO-03), BLK-22 (RO-04, RO-05, RO-15), BLK-14 (RO-06, OPN-16), BLK-20 (RO-07, RO-08, RO-09), BLK-19 (RO-14), RO-10..13, RO-16; OPN-02, 03, 04, 12, 303, 501, 502, 503, 506, 507, 15 | Never closed by the architect; stand-in value named in each design item |

**New OPEN items from this plan (ES-04):** PO-01 bandwidth Lyon to Azure for the database copy (Ahmed Benali); PO-02 where `NWFS01` and the finance system sit after 30 June 2027, and how they write invoices (Julien Moreau); PO-03 can the Antwerp firewall accept a second tunnel and is a **test** SFTP folder available for r2 (Pieter Janssens, Ahmed Benali); PO-04 may the shipment/export interval change on the StockPilot side without a StockPilot change (Pieter Janssens, `business-case.md:146`); PO-05 who owns the exchange jobs and the audit-gap fix (Ahmed Benali, Lena Varga, PAIR-09/OPN-14).

## 8. Application changes Order Desk needs on this platform (input to D7)

Hand-off to whichever team modernizes it (OPN-02, OPN-12 **OPEN**). Each change needs a new test first, because none exists for these areas (BLK-09). Pricing and status rules do not change (CS-20, ES-19).

**Crosswalk to the delivered list** *(added 2026-12-01 after review, F-18)*: the delivered hand-off is `docs/modernization/orderdesk-application-changes.md` with **AC-01 to AC-26**. This section's items 1 to 17 map as follows. 1 = AC-08; 2 = AC-09; 3 = AC-05; 4 = AC-06; 5 = AC-07; 6 = AC-10; 7 = AC-14; 8 = AC-11; 9 = AC-03 and AC-04; 10 = AC-13; 11 = AC-12; 12 = AC-15 to AC-19; 13 = AC-15 (parity test) and AC-18; 14 = AC-01; 15 = AC-02 and AC-23; 16 = AC-03; 17 = AC-15 to AC-17. AC-20 to AC-23 (ES-14 modernization) and AC-24 to AC-26 (cut-over scripts) have no item here. The delivered list is the one to follow.

| # | Change | Seam (file:line) | Reason | Source |
|---|---|---|---|---|
| 1 | Sign in with Entra ID; read the user from claims; define the audit "who" format (UPN) and map old `NORTHWIND\name` values | `Web.config:20-23`, `FilterConfig.cs:10`, `HomeController.cs:9`, `OrdersController.cs:89,108`, `_Layout.cshtml:12`, `SqlOrderDeskStore.cs:148,286` | BLK-01 | NFR-04, NFR-08, RO-12 |
| 2 | Restrict access by Entra group or app role; status change only for staff role | `FilterConfig.cs:10`, `OrdersController.cs:34-43,101-116` | BLK-07 | CS-03, NFR-04 |
| 3 | Move to `Microsoft.Data.SqlClient` and `Authentication=Active Directory Managed Identity`; no password anywhere | `SqlOrderDeskStore.cs:5,20-27,266-271`, `Web.config:4`, `packages.config` | BLK-02 | NFR-05, ES-17, ES-25, RA-04 |
| 4 | Replace `EventLogErrorLogger` with an `ILogger`/Application Insights implementation behind `IErrorLogger` | `EventLogErrorLogger.cs:17,22`, `ServiceFactory.cs:14`, `IErrorLogger.cs:5-9`, `Global.asax.cs:22` | BLK-03 | ES-16, ES-26 |
| 5 | Make logging after commit non-throwing, so a saved order never shows as failed (duplicate-order risk) | `OrderService.cs:105,109,113`, `OrdersController.cs:90` | BLK-03 | RA-07, NFR-01 |
| 6 | Read invoices from Blob with a managed identity; keep the `{year}/{invoiceNumber}.pdf` layout and the path-safety checks; settle order year vs invoice year | `InvoiceStore.cs:17,34-50`, `ServiceFactory.cs:31-34`, `OrdersController.cs:126`, `Web.config:11` | BLK-04 | CS-11, RO-10 |
| 7 | Keep the draft out of in-process session (DB table or serialisable DTO) before any scale-out | `Web.config:24`, `OrdersController.cs:13,51,57,70,90`, `Order.cs:7,26`, `OrderLine.cs:3` | BLK-05 | CS-16, PAIR-07 |
| 8 | Fix time handling: set `WEBSITE_TIME_ZONE`; pass the date into SQL instead of `GETDATE()`; one rule for local vs UTC, one-off conversion if UTC | `OrderService.cs:18,100`, `OrdersController.cs:29`, `SqlOrderDeskStore.cs:244,281`, `001-schema.sql:39` | BLK-06 | ADR-011, US-AZ-031 |
| 9 | Per-environment settings for server, storage, SMTP; no host name in code; remove `debug="true"` and add secure cookies | `Web.config:4,11,13,18,25,39` | BLK-10, BLK-12 | ES-15, ES-23 |
| 10 | Add an anonymous `/health` action (database check, no data) and Application Insights | `HomeController.cs:7-11`, `FilterConfig.cs:10` | BLK-11 | NFR-01, US-AZ-020 |
| 11 | Set culture explicitly (`fr-FR`) for amounts and dates | `Details.cshtml:25-32`, `Index.cshtml:19` | BLK-13 | RA-06 |
| 12 | New `Exchange` jobs (export, import, SFTP transfer) with the file contract and fixes of BLK-19; no `xp_cmdshell`, no `D:\`; retire the two procedures after the first clean Azure run | `003-stockpilot-exchange.sql:2-44` | BLK-15..19, BLK-21 | ADR-004, ADR-005, ADR-013 |
| 13 | Make the exchange status rules use `OrderStatusRules`; decide `Picking` meaning | `003:19,35`, `OrderStatusRules.cs:5-20` | BLK-20 | RO-08 |
| 14 | Add database-level tests for the store, invoice store, logger and controllers before changing them | `Tests.csproj:41-44,61`, `Fakes/*` | BLK-09 | ES-18, CS-18 |
| 15 | Build pipeline: Windows agent with Visual Studio Build Tools, restore, zip `orderdesk-web.zip` (stand-in), SDK-style projects when the .NET track moves to `net10.0` | `Web.csproj:116`, `Core.csproj:2,12`, `packages.config` | BLK-08 | CS-19, OPN-506, PAIR-06 |
| 16 | Name the code that sends order confirmations or confirm there is none; remove unused SMTP settings | `Web.config:13-15,36-42` | BLK-14 | OPN-16, RO-06 |
| 17 | Move `NorthwindOrders` name and three-part names out of the code; make the join collation explicit | `003:13-15,29,37,43`, `001-schema.sql:2` | BLK-23 | ES-23 |

## 9. Conflicts with the sources and recommended resolution

| # | Conflict | Resolution |
|---|---|---|
| 1 | The request wants `tst` **and** `prd` Bicep now; `azure-r1` is `tst` only and `prd` is `azure-r3` (r1 section 5) | Write both entry points from shared modules (US-AZ-005 and the cost model need `prd`); mark `prd` "build-validated preview, not r1 acceptance". No `prd` deployment text in r1 |
| 2 | **RTO 4 h vs no secondary region** (OPN-503): in-region zone redundancy does not cover loss of the region | ADR-010 records in-region design as recommended and the **regional-loss residual risk as an owner decision (Ahmed Benali)**. Backup storage redundancy chosen as **geo-zone-redundant (GeoZone)**, as in ADR-010 decision 1, LLD section 14 and `infra/azure/orderdesk/prd/prd.bicepparam` (zone-redundant-only was ADR-010 option B and was not chosen; geo-restore from these backups is the fallback, not a promise) *(corrected 2026-12-01 after review, F-06)*. If a copy is needed, use an EU region other than France Central (ES-20); **ASSUMPTION:** check availability and cost with D5 before naming one. Do not claim RTO 4 h for a regional outage |
| 3 | **C-04 EUR 1,500** covers prd, one tst **and the portal**; ES-25 private endpoints, ES-26 workspace, two VPN gateways and a private DNS path for the migration all add cost | D5 reports low/base/high and states the portal share as ASSUMPTION. If MIXED or FAIL the levers are tst sleep/pause, smaller tst sizes, tst gateway only during rehearsals, Log Analytics cap. Relaxing C-04, NFR-06, ES-25 or ES-26 is the owner's call (OPN-303); not pre-answered |
| 4 | ES-23 name pattern vs platform limits (storage accounts, Key Vault 24 characters, SQL names lowercase); only `tst` and `prd` exist, so a third "rehearsal" environment is not allowed | ASM-513: `stnworderdeskprdfrc`, `kv-nw-orderdesk-prd-frc`, `sql-nw-orderdesk-prd-frc`; all rehearsals run in `tst`. Naming lives in one module (US-AZ-003) |
| 5 | The 5 cross-track needs **PAIR-01, 02, 03, 06, 07** (OPN-02, OPN-12, OPN-506) | Recorded as **OPEN**, never waited on (ES-31). IaC uses stand-ins: sign-in tenant parameters, `orderdesk-web.zip`, runtime parameter. Section 8 is the written hand-off. PAIR-04, 05, 08 and 09 apply to r2/r3 and stay OPEN |
| 6 | PAIR-09 says the StockPilot SQL needs no .NET change and the audit-gap fix has no owner (OPN-14); this plan **changes** the exchange logic | PO-05 and ADR-005: the Azure track owns the new exchange jobs; behaviour fixes need Lena Varga's decision (RO-14). Until then build to nightly parity with the file contract unchanged and the fixes behind a flag |
| 7 | US-AZ-035/037 say "contract-preserving"; BLK-19(c) would write about 96 shipment audit rows a day per shipped order at a 15-minute poll | Fixing BLK-19(c) is mandatory before any intraday interval; file naming `orders_<yyyymmdd>.csv` also needs a time part (RO-03) |
| 8 | BR-04 "always up to date" has no figure; StockPilot changes are out of scope (`business-case.md:146`, C-03) | 15 minutes as the design target (ASSUMPTION); cut-over keeps nightly parity; intraday is switched on only after RO-07 and RO-09 are answered |
| 9 | ES-13 allows no new project without a record; ES-14 targets `net10.0` but `Core` is .NET Framework 4.8 and a Functions host cannot reference it | ADR-013: new `Northwind.OrderDesk.Exchange` project, self-contained, no reference to `Core`; tests in `Tests` |
| 10 | ES-18 `dotnet test` cannot run on the old project format (BLK-09) | Out of this track's scope; change 14 and 15 in section 8 |
| 11 | NFR-01 99.5 % with one instance and `InProc` session; r1 US-AZ-012 forbids a cache | No deploys Mon-Sat 06:00-20:00 CET; deploy in the Sunday window; drafts lost on restart accepted (RA-13). Two instances only after change 7 |
| 12 | Roster says iac-author's root is `.copilot-tracking/.../changes/`; ES-10 says IaC is in `infra/` | IaC goes in `infra/azure/orderdesk/` (ES-10 wins); only the change record goes in `changes/` |
| 13 | ES-27 says validate locally; ES-38 needs Graphviz and the `diagrams` package; `az bicep build` may fetch AVM modules | Local tool install is not a deployment (ASM-307); the Coordinator confirms the tools exist before D3/D4 start. If AVM fetch is refused, use plain resource declarations |
| 14 | Private endpoints (ES-25) make the database unreachable from Lyon for the copy unless DNS resolves the private name | LLD includes a private DNS resolver or forwarder for the migration (cost line in D5, PO-01) |
| 15 | CS-12 says the relay sends confirmations, but no code does (BLK-14); a relay on `smtp.northwind.local` is not reachable after the lease ends | OPEN (OPN-04, OPN-11, OPN-16). Out of r1 (US-AZ-070 is unplanned); a finding to close before `NWSQL01` is switched off |

## 10. Open gaps that stop nothing in r1 but must close before r2 (depth=quick)

RO-01 and RO-02 (Agent job and sync task definitions), RO-03 (file contract), RO-05 and RO-15 (other database users and a full assessment), RO-13 (time zone, culture, collation), OPN-503 (secondary region), OPN-507 (address ranges), OPN-15 (current cost, for the saving), PO-01..PO-05. Nothing was built, run or deployed; platform statements other than RA-03 (MI) and RA-04 (second half) are unverified.

Status: complete
