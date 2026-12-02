# Migration plan: Order Desk and `NorthwindOrders` from the Lyon data centre to Azure

| Field | Value |
|---|---|
| Release | `azure-r1` (tag `product/azure-r1`); this plan also maps the steps that `azure-r2` and `azure-r3` deliver |
| Track | `track-azure` (BA-01 Platform and data-centre exit) |
| Date and depth | 2026-12-01, `depth=quick`: one recommended approach, steps and success criteria, no alternatives matrix |
| Author role | Squad Modernization Planner, working from the research, the plan, the architecture and the release files |
| Reads with | `docs/architecture/high-level-design.md`, `low-level-design.md` (section 17 "Reconciliation 2026-12-01"), `decisions/adr-001..016`; `docs/migration/cost-estimate.md`; `docs/modernization/orderdesk-application-changes.md` (the code hand-off) |
| Revision | 2026-12-01, second pass: aligned with the architect's reconciliation (LLD section 17; ADR-014, 010, 004, 005, 002, 008, 001, 009) and the cost estimate (base EUR 1,133, low 1,024, high 1,458 a month; PASS / PASS / MIXED against the 1,350 pass line; customer portal cost not included). See section 15 for cost. |
| Revision 3 | 2026-12-01, after review (`reviews/2026-12-01/azure-r1-review.md`): F-02 (go/no-go 0 sequencing), F-03 (downtime against ASM-503, DO-29), F-12 (copies of production data, section 4.8), F-14 (table-level grants, in the application-changes list), F-15 (cost headline), F-25, F-26, and the cost corrections (section 15). Scope note added in section 1 (DO-26). |
| Status | **Proposed. Needs the owners named in sections 9, 12 and 13.** Nothing is built, deployed or signed in (ES-27). No Azure command was run. |

(source: ES-02, ES-27, ASM-504)

How to read this document (ES-01): short sentences, plain words. **RPO** (recovery point objective) = the most data we may lose, here 1 hour. **RTO** (recovery time objective) = the longest we may take to be back, here 4 hours. **PITR** = point-in-time restore, an Azure database feature that rebuilds a database as it was at a chosen minute. **BACPAC** = one file that holds a database's tables and data. **DNS** = the phone book that turns a web name into a server address. **Go/no-go** = a named person decides to continue or to stop. Anything not stated in `knowledge-docs` is marked **ASSUMPTION:** (ES-03). Open questions are marked **OPEN:** (ES-04). Time zone: all clock times are Paris time, which the business documents call "CET" (ASM-308).

---

## 1. Summary and scope

**What we are doing.** Order Desk is a web application and a database (`NorthwindOrders`, 48 GB, SQL Server 2014) in the Lyon data centre. The lease ends on **30 June 2027** (C-01). We move both to Azure, keep the StockPilot file exchange with the Antwerp warehouse working, and switch off the old servers (C-02, SM-07). (source: C-01, C-02, CS-06, CS-07, CS-10, SM-07)

**The approach in one paragraph.** The architecture is already decided (ADR-001, 002, 004, 006, 010, 014). The web app runs on Azure App Service for Windows. The database runs on Azure SQL Database. The StockPilot exchange runs as two timer jobs outside the database. Invoices move to Blob Storage. We copy the database **offline on one Sunday morning** inside the 06:00 to 12:00 window, after **two timed dress rehearsals** in the test environment. The old servers stay intact and read-only as the rollback source until the rollback door closes at 11:00 on that Sunday, and as a reference for one week more. (source: ADR-014, BR-13, CS-21)

**Proposed cut-over: Sunday 30 May 2027.** Fallback Sundays: 6, 13, 20 and 27 June. Planned downtime: **4 hours 20 minutes** (06:10 to 10:30), inside the six-hour window. See section 3.3 for why this date and section 6 for the timetable. (source: BR-13, CS-21, ASM-22)

| Release | What it delivers for this move | Stories (source: release files) |
|---|---|---|
| `azure-r1` (Q1 2027 early, ASM-19) | The `tst` foundation: network, hosting, identity, monitoring, Key Vault, cost model, pipeline design, and **this plan**. No data moves, no code runs. | US-AZ-001 to US-AZ-025 |
| `azure-r2` (Feb to Apr 2027, ASM-19) | **Data and exchange proven in `tst`**: assessment, method, timed copies, data checks, rollback drill, restore test, exchange jobs with golden-file tests, invoice copy. | US-AZ-026 to US-AZ-046 |
| `azure-r3` (cut-over by 30 May 2027, ASM-22) | **`prd` and the cut-over**: production network, hosting, backup, freeze, the Sunday cut-over, first exchange night, exit and switch-off. | US-AZ-047 to US-AZ-068 |

**Scope note (DO-26, review F-01).** `azure-r1` itself delivers the `tst` foundation (US-AZ-001 to US-AZ-025, `azure-r1.md` section 3). The data migration, rehearsals, cut-over, rollback and exit in this plan are **r2 and r3 scope, carried forward as proposed input**, not an approved change to the tagged r1. Whether the `azure-r2` and `azure-r3` release files adopt it, and with which stories, is **OPEN DO-26** (owner Lena Varga, with Ahmed Benali). `docs/product` is not edited by this plan.

**Out of scope here:** the Customer Portal and customer sign-in (`track-dotnet`, OQ-01), the delivery-claims solution (`track-power-platform`), the order-confirmation e-mail path (OPN-16), a second Azure region (OPN-503). Code changes are listed in `docs/modernization/orderdesk-application-changes.md` and are done by whichever team modernizes the code (OPN-02). This plan does not wait for that team, but **the cut-over cannot happen without a runnable build** (see risk R-01). (source: ES-30, ES-31, BR-13)

**Cost:** **Azure platform (prd + tst) is PASS at base (EUR 1,133 a month against the 1,350 pass line); C-04 as a whole is INCOMPLETE because the customer portal is not priced** (CE-O1). High case MIXED (1,458). Source: [`cost-estimate.md`](cost-estimate.md). Section 15 adds what the move itself costs: the overlap, the rehearsal windows and the copy.

**Verdict at this depth:** the plan can be **started**, with named gates; it is not yet decided or approved as a schedule (the downtime exceeds the ASM-503 allowance, DO-29; the release scope is DO-26). It is **not** "blocked". Four facts are unproven and are tested by the rehearsals, not guessed: copy speed (section 4.3), the bandwidth from Lyon (OPN-305), the SQL Agent job and sync task contents (RO-01, RO-02), and who else reads the database (RO-05). (source: ADR-014, research section 7)

---

## 2. Principles and success criteria

**Principles.**

1. **Rehearse, then do once.** At least two timed dress rehearsals in `tst`; the production run follows the same written timetable (ASM-512, US-AZ-033).
2. **One owner of every job at a time.** Never the old StockPilot job and the new Azure job together: that would export orders twice (BLK-19).
3. **Keep the way back open until a stated minute.** The old database is frozen, not changed or deleted (ADR-014).
4. **Use the window for the copy only.** Invoices, access, monitoring and exchange are prepared before (BR-13).
5. **No secret in any step.** Sign-ins are named people with Entra ID; copy tools use short-lived tokens; keys sit in Key Vault (NFR-05, ADR-016).
6. **Say honestly what is not proven.** Where a figure is a stand-in, the plan says so and names the test that replaces it.

(source: ADR-014, ADR-016, BLK-19, ASM-512)

**Success criteria.** Each criterion has a test and an owner.

| ID | Requirement (source) | Criterion for this move | How and when it is shown | Owner |
|---|---|---|---|---|
| SC-01 | BR-13 staff keep working | Order Desk is open Saturday until 20:00 and again Monday 06:00. Planned downtime is inside Sunday 06:00 to 12:00. | Cut-over record (US-AZ-062); section 6 timetable | Ahmed Benali |
| SC-02 | NFR-06 RPO 1 h, RTO 4 h | (a) Migration rollback loses at most 30 minutes of data and takes at most 60 minutes. (b) Steady state (ADR-010): zone failure meets RPO and RTO for data (web recovery to be proven); the RTO for a bad change or corruption is **not yet evidenced** (a 2.7-hour desk estimate, to be measured); loss of the whole region does **not** meet RTO 4 h (OPN-503). | Rollback drill and restore test in `tst` (US-AZ-033, US-AZ-045); one restore in `prd` (US-AZ-059) | Ahmed Benali |
| SC-03 | NFR-01 99.5 % Mon to Sat 06:00 to 20:00 | The cut-over uses only Sunday. No deployment Monday to Saturday in business hours. Availability test and alerts are live before 11:00. | US-AZ-056, US-AZ-062 | Ahmed Benali |
| SC-04 | NFR-03 EU only | Every Azure resource is in France Central. Copy files and the final backup stay in the EU. | Resource list; backup location (US-AZ-067) | Ahmed Benali |
| SC-05 | NFR-05 no secret | No password or key in runbooks, scripts or the repository. | No-secret scan (US-AZ-015); runbook review | Ahmed Benali |
| SC-06 | NFR-08 7-year audit | After the copy, `OrderAudit` row counts per year and the first and last dates equal the source. Retention is set (35-day PITR, long-term retention). | Check V4 (section 4.5); US-AZ-046, US-AZ-058 | Lena Varga |
| SC-07 | C-03 StockPilot unchanged | The warehouse sees the same files, names and times at cut-over. No file is sent twice or lost. | Section 4.7; US-AZ-063 | Pieter Janssens |
| SC-08 | C-01 before 30 June 2027 | Live in Azure by 30 May 2027, or by a fallback Sunday no later than 27 June. | Section 3 | Marc Dubois |
| SC-09 | C-02, SM-07 | `NWWEB01` and `NWSQL01` are off and paid support (ESU, extended security updates) is stopped by 30 June 2027. | US-AZ-067, US-AZ-068; section 8 | Ahmed Benali |

(source: BR-13, NFR-01, NFR-03, NFR-05, NFR-06, NFR-08, C-01, C-02, C-03, SM-07)

---

## 3. Phases, owners and dates

### 3.1 Phases with entry and exit criteria

Owners come from the stakeholder list (`business-case.md` section 5). Ahmed Benali's team has six people (C-06); named operators are **OPEN** (MP-11).

| Phase | Release | Entry criterion | What happens | Exit criterion | Owner |
|---|---|---|---|---|---|
| **P0 Decide** | r1 | Release `azure-r1` approved (2026-11-26) | ADR-001, 002 and 012 signed. Questions asked: bandwidth (OPN-305), finance write path (OPN-19), test SFTP folder (PO-03), OPN-02 and OPN-12. | Ahmed Benali signs the ADRs. Every question has an owner and a date. | Ahmed Benali, Marc Dubois |
| **P1 Foundation `tst`** | r1 | P0 started | HLD, LLD, ADRs, Bicep for `tst`, cost model, this plan, code hand-off. A human deploys `tst` (nothing is deployed from this workshop, ASM-504). | All r1 deliverables pass their checks (`az bicep build`, no-secret scan). `tst` exists. | Ahmed Benali |
| **P2 Prove in `tst`** | r2 | `tst` exists; VPN gateway to Lyon on demand | Assess `NWSQL01`; measure bandwidth; build exchange jobs; copy invoices; **Rehearsal 1 and 2**; rollback drill; restore test. **Method gate** after Rehearsal 2 (section 4.3). | Rehearsal 2 passes all criteria in section 5. Record signed. | Ahmed Benali |
| **P3 Build `prd` and prepare** | r3 | **r3 build go-ahead** from Marc Dubois and Lena Varga, on the rehearsal record (r2 section 7). OPN-02 and OPN-12 answered. (The r3 file already shows approval on 2026-11-26, yet r2 section 7 and r3 section 6 still speak of "before azure-r3 is approved". This plan reads it as the go-ahead to build; see section 13.3 note.) | `prd` network, VPN, hosting, Key Vault, identity, monitoring, backup, budgets; restore proof in `prd`; invoice copy to `prd`; freeze announced; staff group filled; DNS lowered. | **Go/no-go 0** on Friday 28 May 12:00 (section 6.1) is green. | Ahmed Benali |
| **P4 Cut over** | r3 | Go/no-go 0 green | Sunday 06:00 to 12:00 (section 6). | Go/no-go 3 at 11:00 is "go". Azure exchange timers enabled at 11:30. | Ahmed Benali (decider); Lena Varga (business acceptance) |
| **P5 Stabilise** | r3 | P4 exit | One week of daily checks; first exchange nights; hold of old servers (section 7.5). | 7 clean days (no severity-1 problem, exchange verified on two nights with orders). | Ahmed Benali |
| **P6 Exit** | r3 | P5 exit | Decommission (section 8): servers off, VPN removed, ESU stopped, evidence kept. | SM-07 = 0 and C-02 met by 30 June 2027. | Ahmed Benali, Marc Dubois |

(source: ADR-014, ASM-512, azure-r2 section 7, azure-r3 section 6, US-AZ-061 to US-AZ-068)

### 3.2 Indicative dates, working back from 30 June 2027

All dates are **ASSUMPTION** (owner Marc Dubois) unless a source is named, because release dates are indicative (ASM-19). Bank-holiday and Easter dates are calendar facts that are not in `knowledge-docs`.

| Date | Event | Why this date |
|---|---|---|
| Wed 30 Jun 2027 | Lease ends (C-01). Last day for SM-07 = 0. | (source: C-01, SM-07) |
| Sun 27 Jun | Last fallback Sunday | Three days of margin only |
| Tue 15 Jun | Lyon VPN removed; ESU stop recorded | After the nothing-depends-on-Lyon check (US-AZ-066, US-AZ-068) |
| Tue 8 Jun | `NWWEB01` and `NWSQL01` switched off, if the hold was clean | 7 clean days after cut-over (ADR-014 point 9) |
| Sun 6 Jun (fallback) | First fallback Sunday. **Only if 30 May failed**; no hold exists in that case. | Only if the cause of the failed 30 May is fixed and the failed step is re-run in `tst` |
| Sun 6 Jun (hold ends) | End of the 7-day hold of the old servers. **Only if the cut-over succeeded on 30 May.** | ADR-014 point 9 |
| Tue 1 Jun, 02:00 | First Azure export that carries real orders | Section 4.7 |
| Mon 31 May | First business day on Azure. First Azure night run at 02:00 (export) and 02:30 (import) is expected to be **empty** for exports. | Section 4.7 |
| **Sun 30 May** | **Cut-over** | Section 3.3 |
| Fri 28 May | Final invoice delta I-4 at **10:00** (checked by 11:30); **go/no-go 0 at 12:00**, which uses the I-4 result; closing delta I-4b at 16:00 (not a gate) | Last working day before the window. No gate depends on a later check. |
| Thu 27 May | App deployed to `prd` and smoke-tested against the empty database | One clear day before |
| Mon 24 May | DNS time-to-live lowered to 300 seconds | Six days before, so old cached answers have expired |
| Tue 18 May | Change freeze on Order Desk code, schema and infrastructure | Monday 17 May is Whit Monday (public holiday in France and Belgium) |
| Sun 16 May | Spare rehearsal (Rehearsal 3), only if needed | Pentecost Sunday |
| Mon 10 May | Freeze and window announced to everyone affected | Three weeks before (US-AZ-061) |
| Sun 9 May | Spare rehearsal; invoice initial copy to `prd` runs the weekend of 8 and 9 May | |
| Mon 26 Apr | **Method gate and r3 build go-ahead** | Five weeks before cut-over, enough to rehearse a changed method |
| **Sun 25 Apr** | **Rehearsal 2 (dress)** | |
| **Sun 11 Apr** | **Rehearsal 1** | After Easter weekend (Sun 28 Mar is Easter Sunday and a clock-change Sunday) |
| Sun 28 Mar | Clock changes at 02:00. **Not used** for any rehearsal or cut-over. | (source: ADR-011, plan section 2) |
| Feb to Apr | `azure-r2` build | (source: ASM-19) |
| Jan to Feb | `tst` deployed by a human; bandwidth measured in the first week of r2 | |

### 3.3 Date conflict resolved: 30 May, not 6 June

Two sources disagreed. `azure-r2.md` and `azure-r3.md` (ASM-22) say the cut-over is "no later than the Sunday window of 30 May 2027", with 13, 20 and 27 June as fallbacks. The earlier plan said 6 June. **Reconciled 2026-12-01:** ADR-014 decision 8 now states 30 May 2027 with fallbacks 6, 13, 20 and 27 June, withdraws 6 June as the primary, and keeps DO-24 OPEN until Marc Dubois records the decision. The plan and the architecture now agree. **6 June is a fallback this plan adds to the ASM-22 list (13, 20, 27 June)**: recorded as OPEN for the product owner (MP-13). (source: ASM-22, ADR-014 point 8, DO-24, LLD section 17.1 item 2)

**This plan proposes Sunday 30 May 2027**, for three reasons:

1. It is the wording of the **approved release files** (ASM-22). The 6 June date is withdrawn as the primary.
2. It leaves **four** fallback Sundays (6, 13, 20, 27 June) instead of three. If one attempt fails, there is still room to fix and retry before 30 June (C-01).
3. A 7-day clean hold after 30 May ends on 6 June, so the old servers can be off by 8 June with three weeks of margin to the lease end.

**Trade-off to confirm:** Monday 31 May is a month-end day, so Finance (Julien Moreau) will be busy with invoices in the first hours on Azure. This is **OPEN** (MP-05). If Finance cannot accept it, use 6 June as the primary and keep 13, 20 and 27 June as fallbacks. **The date decision belongs to Marc Dubois** (ADR-014, DO-24). Nothing else in this plan depends on the date, only the calendar in section 3.2.

**Clock-change Sundays to avoid:** the last Sunday of March (28 March 2027) and of October (31 October 2027, after the lease). Neither is a candidate. (source: ADR-011, ADR-014)

---

## 4. Data migration

### 4.1 What moves, and how big it is at cut-over

| Item | Today | At 30 May 2027 | Basis |
|---|---|---|---|
| Database `NorthwindOrders` | 48 GB, +1 GB a month, full backup nightly, log backup every 15 minutes, 35 days kept | **about 54 GB; plan with 55 GB** | **ASSUMPTION:** growth is linear and 48 GB was true in December 2026 (RA-14, owner Ahmed Benali) (source: CS-07) |
| Invoice archive `\\NWFS01\invoices` | 120 GB, +2 GB a month | **about 132 GB; plan with 134 GB** | Same assumption (source: CS-08) |
| StockPilot files | Files in `D:\Exchange\StockPilot\out` and `\in` on `NWSQL01` | Small. Two files a day. | (source: `database/003-stockpilot-exchange.sql:11,32`) |
| Tables | `Customers`, `Products`, `PriceAgreements`, `Orders`, `OrderLines`, `OrderAudit`, the sequence `OrderNumberSequence`, two procedures | Same, plus two new tables `ExchangeFile` and `AuditIdentityMap` | (source: `database/001-schema.sql:4-73`, ADR-004, ADR-007, DA-22) |

### 4.2 Source limits: what SQL Server 2014 can do toward Azure SQL Database

The target is **Azure SQL Database** (ADR-002). It cannot restore a `.bak` backup file. Evidence from Microsoft Learn, read on 2026-12-01:

| Method | Works from SQL Server 2014? | Online (low downtime)? | What Learn says (verified) | Use in this plan |
|---|---|---|---|---|
| **BACPAC** with SqlPackage (export, then import) | **ASSUMPTION:** yes, on the export side. Learn pages read do not state the supported source versions (owner Ahmed Benali, MP-07). Proven by Rehearsal 1. | No. Offline. | An export is transactionally consistent only if nothing writes during it. A BACPAC to Blob is limited to 200 GB. For large tables, Learn advises a clustered index with non-null values, or an export may fail after 6 to 12 hours (our tables have primary keys, which are clustered by default: **ASSUMPTION**, checked in the assessment). The file is compressed but **not encrypted**: controls in section 4.8. SqlPackage import is described as creating a new database; whether it imports into the existing empty database that Bicep creates (R22) is an **ASSUMPTION** proven in Rehearsal 1 (MP-08). **Entra-only server:** the import is run by a **named operator who is a time-limited member of the Entra admin group `sg-nw-orderdesk-sql-admins`**, using Entra authentication; no SQL password exists; membership is removed after the post-copy scripts (ADR-014 point 1). (Learn: "Export a database to a BACPAC file", "SqlPackage") | **Chosen** |
| **Azure Database Migration Service (DMS), offline** | **OPEN:** source version support for SQL Server 2014 not confirmed on the pages read (owner Ahmed Benali, MP-07). | **No.** Learn: online migration to Azure SQL Database "isn't currently available". | Needs a self-hosted integration runtime installed in Lyon. Uses Azure Data Factory pipelines, so Data Factory limits apply. The target login described is a SQL login, which conflicts with our Entra-only server (ADR-002). (Learn: "Supported database migration scenarios", "Prepare for migration to Azure SQL Database") | **Dropped** (ADR-014 point 1, reconciled). It returns only if the owner accepts a **temporary SQL login** on the target: **OPEN** (MP-10, owner Ahmed Benali; default: no). |
| **Transactional replication** (push from `NWSQL01`) | **Yes, if patched.** A SQL Server 2014 publisher must be at least RTM CU10 (12.0.4427.24) or SP1 CU3 (12.0.2556.4). The patch level of `NWSQL01` is unknown (MP-07). | **Yes.** One way. Azure SQL Database can only be a push subscriber. The first copy is a snapshot. | **Conditions recorded in ADR-014 point 3:** one-way push only; the **distribution database sits on the source** (`NWSQL01`); first copy is a snapshot; own rehearsal on 9 and 16 May; the owner's approval, because it adds a distribution database and agents to the production server. Peer-to-peer and merge are not supported. (Learn: "Replication to Azure SQL Database") | **Contingency**, section 4.3 |
| Native backup and restore | No | - | Not available on SQL Database (ADR-002) | Not used |

Compatibility level stays at 120 (the SQL Server 2014 value) during the copy and is raised only after the rehearsal. **ASSUMPTION:** Azure SQL Database accepts level 120 (DA-27, owner Ahmed Benali). (source: ADR-002)

### 4.3 Chosen method, and the gate that can change it

**One recommended method (ADR-014, with the tool named): an offline BACPAC copy inside the Sunday window.**

1. At the freeze, the application is stopped and the old database is set **read-only**, so nothing can change.
2. SqlPackage **exports** the database to a file on a Lyon migration workstation, then **imports** it into the empty `NorthwindOrders` database in Azure through the VPN and the private endpoint.
3. Checks (section 4.5) compare the Azure database with the frozen source before anyone decides to go on.

**Why this method.** It meets BR-13 because all of it happens in the window. It meets NFR-06 for the migration because the old database is never touched after the freeze, so rollback loses no data (section 7). It adds no new Azure service and no software on the production server, which suits a six-person team (C-06). The export file is short-lived and holds production data, so it is protected and deleted (section 4.8). (source: BR-13, NFR-06, C-06, ADR-014)

**What is NOT yet shown:** whether the copy fits the time budget. The plan carries a **120-minute budget (06:45 to 08:45) and a 150-minute hard limit** (ADR-014 point 2, **ASSUMPTION** ASM-503/ASM-08, owner Ahmed Benali). **Disclosure (review F-03, ADR-014 point 2):** ASM-503 is cited for the 120-minute copy budget and for a **4-hour allowance for the in-window steps**. This plan's **planned downtime is 4 h 20 min (06:10 to 10:30; worst case 4 h 50 min to 11:00)**. The BR-13 window is 6 h and **is met**; **ASM-503's 4 h allowance is exceeded by 20 minutes (50 minutes in the worst case)**. See section 6.4 and **OPEN DO-29**. **ASSUMPTION:** a BACPAC import into a small General Purpose size may be slow, so a temporary larger size during the import may be needed (owner Ahmed Benali, MP-08; see the note after the section 6.2 table).

**Method gate (Monday 26 April, after Rehearsal 2).** ADR-014 says: planning figure = 95th percentile of the copy time x 1.5, and it must not exceed 150 minutes. Two or three rehearsals cannot give a 95th percentile, so this plan uses a stricter, simple rule: **the slowest rehearsal copy time x 1.5 must be at most 150 minutes, so the slowest copy must be 100 minutes or less.** (source: ADR-014 point 2, reconciled 2026-12-01; LLD section 17.1 item 1)

| Gate result | Decision |
|---|---|
| Slowest copy <= 100 min | Keep BACPAC. Budget stays 120 min. |
| 100 to 120 min | Try one tuning step (temporary larger `prd` database size, decided after Rehearsal 1 and lowered outside the window; import from a machine with a faster link). Re-run in Rehearsal 3 (Sun 9 May). |
| > 120 min after tuning | **Switch to the contingency: transactional replication** (pre-seed and delta, downtime in minutes). It needs its own rehearsal on 9 and 16 May, an `NWSQL01` patch-level check (SQL Server 2014 at RTM CU10 or SP1 CU3, **OPEN** MP-07), and the owner's approval because it touches the production server (ADR-014 point 3). DMS is not an alternative unless MP-10 is accepted. If that also fails by 16 May, ask Marc Dubois to choose a later fallback Sunday and review lease options (MP-01). |

(source: ADR-014 points 2, 3; Learn: "Replication to Azure SQL Database")

### 4.4 Link bandwidth and transfer time

The usable bandwidth from Lyon to Azure is **OPEN** (OPN-305 / PO-01 / DO-22, owner Ahmed Benali). Only the Lyon-to-Antwerp VPN is described today (CS-09). The planning stand-in is **100 Mbit/s** (ASM-503). The VPN gateway (VpnGw1AZ) supports up to 650 Mbit/s, so the **Lyon internet link and firewall** are the likely limit, not Azure (ADR-003).

**Calculation.** Time = size in gigabits / speed. 55 GB = 440 gigabits. "Real" assumes 70 % of the speed is usable after VPN and protocol overhead (**ASSUMPTION**, owner Ahmed Benali).

| Speed | 55 GB database, line rate | 55 GB, real (70 %) | 134 GB invoices, line rate | 134 GB, real (70 %) |
|---|---|---|---|---|
| 50 Mbit/s | 2 h 27 min | 3 h 30 min | 5 h 57 min | 8 h 30 min |
| **100 Mbit/s (stand-in)** | **1 h 13 min** | **1 h 45 min** | **2 h 59 min** | **4 h 15 min** |
| 200 Mbit/s | 37 min | 52 min | 1 h 29 min | 2 h 8 min |
| 500 Mbit/s | 15 min | 21 min | 36 min | 51 min |

**What this means.** (a) The BACPAC file is compressed, so the data actually sent is smaller than 55 GB; the compression ratio is unknown (**ASSUMPTION**, tested in Rehearsal 1). The table is therefore an upper bound for the database. (b) At 100 Mbit/s the network alone can use 73 to 105 minutes of the 120-minute copy budget, which leaves little for export and import work. **At 50 Mbit/s the budget cannot be met** unless compression is large, and the method gate would move to replication. (c) The invoices (3 to 4 hours at 100 Mbit/s) are copied **before** the window, so they are not a problem. (d) The first action in `azure-r2` is a measured transfer test of a 10 GB file over the `tst` tunnel; the real figure replaces the stand-in. (source: ASM-503, CS-07, CS-08, ADR-003, ADR-006)

### 4.5 Validation: how we know the data is the same

Run on the frozen source and on Azure, by two people, with the results written in the cut-over record. The same checks run in every rehearsal. (source: US-AZ-030, BR-13, NFR-08, CS-20)

| ID | Check | Pass when |
|---|---|---|
| V1 | Row count of every table (`Customers`, `Products`, `PriceAgreements`, `Orders`, `OrderLines`, `OrderAudit`), plus any object the assessment finds (RO-15) | Equal |
| V2 | A checksum per table (`CHECKSUM_AGG(CHECKSUM(*))`), and per year for `Orders` and `OrderAudit` | Equal. **ASSUMPTION:** the queries run in about 10 minutes per side on 55 GB; timed in Rehearsal 1. A weak checksum is a first filter; the per-year split narrows any difference. |
| V3 | `MAX(Orders.Id)`, `MAX(OrderAudit.Id)`, `MAX(OrderNumber)`; order count by status; count of orders with `ExportedToStockPilot IS NULL`; total of `Orders.Total` per month for 24 months | Equal. The last two prove the exchange state travelled with the data. |
| V4 | **7-year audit (NFR-08):** `OrderAudit` rows per year of `ChangedAt`, earliest and latest `ChangedAt`, number of distinct `ChangedBy`; no audit row without an order; every `NORTHWIND\name` in `CreatedBy` and `ChangedBy` has a row in `AuditIdentityMap` | Equal; zero unmapped (any unmapped name is listed for Lena Varga) |
| V5 | Sequence `OrderNumberSequence`: restart at `MAX(order number) + 1`, then read the sequence's current value | Next number is greater than any existing number (US-AZ-030). The sequence value is not copied by the tools: **ASSUMPTION**, checked in Rehearsal 1. |
| V6 | Collation `French_CI_AS`; compatibility level 120; list of tables, indexes, constraints and procedures | Equal to the source (ADR-002) |
| V7 | **Pricing (CS-20):** `PricingServiceTests` (15 tests) pass in the deployed build; checksums of `Customers`, `Products`, `PriceAgreements` equal; one test order priced by the app equals a value calculated independently | All true. Pricing rules do not change in the move (CS-20). |
| V8 | Access: only the two managed identities and the Entra admin group exist; no SQL login; no fixed database role (`db_datareader`, `db_datawriter`, `db_owner`) for either identity, only the table-level grants of AC-24; public network access is off | As designed (ADR-002, ADR-016) |
| V9 | Time: the first order created in Azure shows an order date consistent with the last Lyon order (local time, not UTC) | Within the same local day logic (US-AZ-031, ADR-011) |

**Post-copy steps (CO-10)** are scripts run by a named operator, rehearsed, not typed ad hoc: restart the sequence; **set the compatibility level to 120 by T-SQL** (no ARM property exists, DA-27); create the contained database users for the two managed identities with least privilege (`CREATE USER ... FROM EXTERNAL PROVIDER`); create and load `dbo.AuditIdentityMap` from an Active Directory export (old `NORTHWIND\name` to new user principal name); and the three **`ExchangeFile` steps of LLD section 7**:

| Step | Action | Check |
|---|---|---|
| X1 | `CREATE TABLE dbo.ExchangeFile` and grant the `nw_exchange` role its rights | Table exists; the exchange identity can `SELECT` it |
| X2 | Seed it with the **names and SHA-256 hashes of the last on-premises files**: `orders_20270530.csv` (direction Out, status `Committed`) and the last `shipments.csv` (direction In, status `Committed`) | Two rows (or as found); the first Azure import skips the old `shipments.csv` |
| X3 | Leave `Exchange__Enabled=false` until 11:30 (CO-20); never both owners | Written check at 11:30 |

After the scripts, **remove the operator from `sg-nw-orderdesk-sql-admins`** (time-limited access). (source: ADR-002, ADR-004, ADR-007, ADR-014 points 1 and 6, LLD section 7)

### 4.6 Invoice archive (120 GB now, +2 GB a month)

The finance system writes one PDF per invoice to `\\NWFS01\invoices\{year}\{invoiceNumber}.pdf`; Order Desk reads it (CS-08, CS-11). Target: Blob Storage with the same layout, read by the web app's managed identity (ADR-006).

| Step | When | What | Check |
|---|---|---|---|
| I-1 | `azure-r2`, with Rehearsal 1 | Copy the archive to the `tst` account with AzCopy from `NWFS01` over the Lyon tunnel, using a short-lived token (no key stored). Throttle to protect Lyon users; run nights and weekends. | Count and bytes equal; time recorded |
| I-2 | Weekend 8 and 9 May 2027 | **Initial copy to `prd`** (about 3 to 4 hours at 100 Mbit/s, section 4.4) | Same |
| I-3 | From Mon 10 May | Delta copy (`azcopy sync`), every 15 minutes (ADR-006) | Next run shows no differences |
| I-4 | Fri 28 May **10:00** | **Final delta before go/no-go 0**; then count, total bytes and a sample of checksums, finished by 11:30 | Equal (this is the check go/no-go 0 uses) |
| I-4b | Fri 28 May 16:00 | Closing delta for invoices written after 10:00. **Not a gate criterion**; it is verified by I-5 on Sunday 06:15 and by the delta every 15 minutes (I-3) | Counts equal on Sunday |
| I-5 | Sun 30 May 06:15 (CO-05) | One last delta pass (seconds) | |
| I-6 | After cut-over, until the finance write path is settled | The delta keeps running one way from `NWFS01` to Blob, so new invoices still appear (at most one interval late) | Daily count comparison |
| I-7 | Before `NWFS01` is switched off | Final delta; verify; stop (US-AZ-066) | Equal |

**Year rule check (RO-10, ASM-20).** The code looks for `{year of the ORDER date}\{invoiceNumber}.pdf`; the finance system may use the invoice year. In Rehearsal 1 and on 28 May, a read-only script lists every delivered order whose invoice file is **not** found under the order year. Any miss goes to Julien Moreau. The blob layout does not depend on the answer. (source: research BLK-04, `OrdersController.cs:126`)

**Finance write path after `NWFS01` leaves is OPEN** (DO-07, OPN-19, PO-02; owners Julien Moreau and Ahmed Benali). It does **not** block the database cut-over. It **does** block switching off `NWFS01` and therefore C-01 for that server. Proposed decision date: **31 March 2027** (**ASSUMPTION**, owner Marc Dubois). (source: ADR-006, US-AZ-042)

### 4.7 StockPilot exchange continuity

Facts that drive the steps: today a SQL Agent job at 02:00 runs two procedures; a Windows task on `NWSQL01` syncs `D:\Exchange\StockPilot` with the Antwerp SFTP server; the job and task definitions are not in the repository (RO-01, RO-02, OPN-18). On Azure, two timer functions replace both (ADR-004). (source: CS-10, `database/003-stockpilot-exchange.sql:2-4`)

| Question | Answer |
|---|---|
| **Last batch on premises** | Sunday 30 May, **02:00**, normal. Go/no-go 1 at 06:00 checks it finished, `orders_20270530.csv` is on the Antwerp SFTP server, and `shipments.csv` was imported. |
| **Files in flight** | Go/no-go 1 confirms no half-written or unsynced file. The old Agent job and Windows task are **disabled (not deleted)** at 06:10, before the freeze (CO-04). |
| **First batch on Azure** | Monday 31 May, **02:00** export and **02:30** import, in "parity mode" (nightly, file name `orders_<yyyymmdd>.csv`), enabled at 11:30 on cut-over day (ADR-004, LLD section 7). |
| **Avoid double export** | The Azure timers are deployed **disabled** (`Exchange__Enabled=false`) and enabled only **after** the point of no return, so a rollback never meets an Azure run. The old job and task stay disabled. A written check at 11:30 confirms "one owner". |
| **Duplicate Picking** | Export marks orders only after the file is confirmed uploaded, in one transaction, for exactly the orders in the file; a failed or repeated run cannot export an order twice (ADR-005, BLK-19). |
| **Idempotency of the first import** | `shipments.csv` already imported by the Sunday 02:00 on-prem job may still be on the server. The new import changes only orders in status Picking and writes audit rows only for changed orders, so a repeat changes nothing (ADR-005). `ExchangeFile` is created and seeded with the last on-prem file hashes at CO-10 (steps X1 to X3, section 4.5, LLD section 7), so the first import skips the old `shipments.csv`. The parity import time (02:30) against what the old job really does stays **OPEN** (RO-02, owner Pieter Janssens). |
| **First export with real orders** | **Tuesday 1 June 02:00.** **ASSUMPTION:** nobody confirms orders on Sunday (the window and NFR-01 hours are Monday to Saturday), so the Monday 02:00 export has nothing to send (an empty run, no file, DA-20). Hypercare therefore checks **both** Monday and Tuesday nights. (owner Lena Varga, MP-06) |
| **Test before cut-over** | In `tst`: golden-file tests and runs against a **test** SFTP folder (PO-03, **OPEN**, owner Pieter Janssens). If no test folder exists, a stub is used (US-AZ-038) and the first production run stays unproven end to end: risk R-08. |
| **Safety in `tst`** | The `tst` database is a copy of production. Before any `tst` timer is enabled, a script sets `ExportedToStockPilot` on every Confirmed order, so **no real order can be sent** even if the target is wrong. |
| **Freshness later** | After cut-over and after DO-02 and DO-03 are answered, the schedule moves to every 15 minutes (ADR-004). Not part of the cut-over. BR-04 (status always up to date) is a **BA-02 requirement**; this track provides the exchange cadence only (**OPEN DO-28**, owner Lena Varga, with Pieter Janssens). |

### 4.8 Protecting the copies of production data (review F-12)

The migration creates copies of production customer data: the BACPAC file on a Lyon workstation (compressed but **not encrypted**), the restored source copy used for rehearsals, the `tst` database, and the final backup. Each gets a control, an owner and an end date. (source: NFR-03, NFR-05, ES-25, SqlPackage page on Microsoft Learn)

| ID | Control | Applies to | Owner |
|---|---|---|---|
| PC-1 | **Encrypt at rest.** The BACPAC is written only to an encrypted volume on the named migration workstation, never to a shared folder, e-mail or a cloud drive. **ASSUMPTION:** disk encryption is available on that workstation. | BACPAC, rehearsal source copy | Ahmed Benali |
| PC-2 | **Encrypt in transit.** Over the IPsec tunnel (ADR-003); SQL connections with encryption on (`Encrypt=True`, LLD section 10); AzCopy over HTTPS to the private endpoint. | Copy, invoices | Ahmed Benali |
| PC-3 | **Limit access.** Only the named operators (MP-11) and Ahmed Benali can open the file, the restored copy or the `tst` data, through an Entra group; no copy on a developer machine; EU only. | All copies | Ahmed Benali |
| PC-4 | **Delete after validation.** A rehearsal BACPAC is deleted (secure delete) at the end of its rehearsal day, after the record is written. The cut-over BACPAC is deleted **after go/no-go 3** (11:00) once V1 to V9 are green, at the latest within 24 hours; a deletion record goes into the evidence pack. Rehearsal source copies are deleted when the rehearsal series ends. | BACPAC, restored copy | Ahmed Benali |
| PC-5 | **Mask or restrict `tst` data.** After checks V1 to V9 have passed on the copy, a masking script replaces customer names and delivery addresses (`Customers.Name`, `Customers.DefaultDeliveryAddress`, `Orders.DeliveryAddress`) with synthetic values before anyone other than the named operators opens `tst`. Keys, statuses, amounts and row counts stay, so timings stay representative. Golden-file tests use the synthetic accented sample, not production values. An **unmasked** `tst` copy is used only if MP-02 is decided "yes", with PC-3. | `tst` database | Lena Varga, Ahmed Benali |
| PC-6 | **End date for `tst` data.** The `tst` copy is dropped 7 days after the last rehearsal and re-created from the infrastructure code (**ASSUMPTION**). | `tst` database | Ahmed Benali |
| PC-7 | **Final backup.** The native backup of CO-08 is encrypted at rest (method **OPEN**: backup encryption on `NWSQL01` if the edition allows it, otherwise an encrypted store) and kept in EU storage with private access (section 8, D-2). | Final backup | Ahmed Benali |
| PC-8 | **No customer data in logs or runbook evidence.** Evidence packs hold counts and checksums, not rows. | Evidence | Ahmed Benali |

**Decision still OPEN: MP-02** (owners Lena Varga and Ahmed Benali): may production customer data be copied into `tst` unmasked, and who may open it? Decide before Rehearsal 1. (source: NFR-03, NFR-05)

---

## 5. Rehearsals in `tst`

**Rule:** at least **two full, timed dress rehearsals**, on Sundays, following the production timetable of section 6 minute by minute, with the same people in the same roles. All rehearsals use `tst`; there is no third environment (ADR-012). A spare slot exists on 9 and 16 May.

| Run | Date | Purpose |
|---|---|---|
| Rehearsal 1 | Sun 11 Apr 2027 | First full run. Expected to find problems. Times every step. |
| Rehearsal 2 | Sun 25 Apr 2027 | Dress rehearsal on the corrected runbook. **Must pass.** |
| Rehearsal 3 (spare) | Sun 9 May, or Sun 16 May | Re-run after a failed Rehearsal 2, or to test the contingency method |

**Set-up that makes the timings honest (ASSUMPTION, owner Ahmed Benali).**

- **Source of the data:** a restore of the most recent full backup of `NorthwindOrders`, under another name, on a spare SQL Server (**OPEN**, MP-03: which host has the space and CPU; running the export on the live `NWSQL01` in business hours would slow staff; the restored copy is protected and deleted under PC-1, PC-3 and PC-4). Size within 10 % of the expected production size.
- **Compute:** `tst` is smaller than `prd` (Basic web plan; serverless database up to 2 vCores, LLD section 15). For each rehearsal window the `tst` database is **scaled to 2 vCores** (Bicep parameter `sizing.sqlMinVCores` from `'0.5'` to `'2'`) and returned to `'0.5'` after the window. Otherwise the copy time is not representative. A temporary larger `prd` size for the import is decided after Rehearsal 1 and lowered outside the window (ADR-002 point 3, reconciled). Cost: section 15.
- **Network and exchange:** the `tst` VPN gateway runs **only during rehearsal windows** (`deployGateway=false` by default, ADR-003). `tst` exchange timers stay `Exchange__Enabled=false` until a rehearsal needs them (LLD section 7).
- **Network:** the `tst` VPN gateway is created for the rehearsal and deleted after (DA-10). Gateway creation takes 30 to 45 minutes (ASSUMPTION), so the run starts with that step.
- **Data protection:** the `tst` database and the restored source copy hold production customer data (EU only, NFR-03). Controls are in **section 4.8**. Whether a full, unmasked copy is allowed in `tst`, and who may open it, is **OPEN** (MP-02, owners Lena Varga and Ahmed Benali), to be decided **before Rehearsal 1 (Friday 9 April)**. Until then the plan assumes the safer option: a masked copy.

**Pass criteria (Rehearsal 2 must meet all; Rehearsal 1 records what failed).** (source: BR-13, NFR-06, NFR-08, CS-20, ASM-512, US-AZ-033, US-AZ-045)

| ID | Criterion |
|---|---|
| RC-1 | **Timing.** The timetable runs from freeze to "smoke tests green" in 4 h 20 min or less. The copy step (CO-09) takes 100 min or less in the slower run (so x 1.5 <= 150, section 4.3). Every step time is recorded. |
| RC-2 | **Data.** Checks V1 to V8 equal, with zero differences, on full-size data. |
| RC-3 | **Numbers.** The first new order after the copy gets a number above every existing number; no duplicates (V5). |
| RC-4 | **Time.** The first order created in Azure has a date consistent with the last Lyon order (V9, US-AZ-031). |
| RC-5 | **App.** Smoke tests S1 to S8 (section 6.2) pass with the build that will be cut over. Ten sample pages answer in under 2 seconds (NFR-02, informational). |
| RC-6 | **Rollback.** Both rollback paths (R-A and R-B, section 7) are run from the runbook only: R-A in 30 minutes or less, R-B in 45 minutes or less. The carry-back script moves at least 5 test orders with no loss and no number clash. |
| RC-7 | **Recovery.** A point-in-time restore in `tst` to a time 60 minutes or less before "now", then reconnect the app, in **4 hours or less**; the last order present equals the expected one (NFR-06, US-AZ-045). The measured time replaces the 2.7-hour desk estimate (DA-08; ADR-010 withdraws the earlier "conservative" argument). **Also record the time from the end of the import to the first visible, restorable Azure backup (restore point)**; this replaces assumption MA-08. |
| RC-8 | **Exchange.** Golden-file tests are green. Two export runs and two import runs against the test folder (or stub). A repeated import changes nothing. A run stopped after upload resumes without a second file. The check "never both jobs" is done. |
| RC-9 | **Invoices.** Initial and delta copy equal in count and bytes. The year-rule script is run and misses are listed (section 4.6). |
| RC-10 | **People.** Every named decider attended and decided in writing at each go/no-go. Messages went out on time. Nothing was done outside the runbook. Runbook changes after Rehearsal 1 are version-controlled. |
| RC-11 | **Record.** The rehearsal record (US-AZ-033) holds start and end time of each step, who ran it, outputs, and every deviation. |

**If Rehearsal 2 fails any criterion:** fix, then Rehearsal 3 (9 or 16 May). If Rehearsal 3 also fails, **no cut-over on 30 May**: use the next fallback and tell Marc Dubois the same day (US-AZ-064).

---

## 6. Cut-over runbook (Sunday 30 May 2027)

### 6.1 Before the window

| When | What | Owner | Gate |
|---|---|---|---|
| Mon 10 May | Announce the freeze and the window (e-mail and notice): what happens, when, what staff do (section 11) | Lena Varga | US-AZ-061 |
| Mon 24 May | Lower the DNS time-to-live of the Order Desk host name to 300 seconds. Prepare the new record. Who manages DNS and what name staff use today is **OPEN** (DO-14). | Ahmed Benali | |
| By Thu 27 May | `prd` app deployed and tested against the empty `prd` database: `/health` returns 200, sign-in works, private endpoints resolve, exchange timers **disabled**. Custom host name and certificate are bound at least one week earlier (**ASSUMPTION**, US-AZ-050). | IT team | |
| By Fri 28 May | Everyone who works in Order Desk is in the Entra group `sg-nw-orderdesk-staff` (about 83 people, CS-03); a sample signs in (**ASSUMPTION** DA-23: group name is a proposal). | Ahmed Benali | |
| Fri 28 May, 10:00 | Final invoice delta **I-4** (section 4.6); result checked by 11:30 | IT team; Julien Moreau | Equal, else go/no-go 0 is red |
| Fri 28 May, 12:00 | **Go/no-go 0.** Every criterion is known by 12:00. Green only if: rehearsal record signed; `prd` restore proof done (US-AZ-059); invoices copied and equal (I-4, checked by 11:30); Antwerp SFTP connection tested by **listing only**; named people confirmed; rollback kit ready; no severity-1 problem open. | Ahmed Benali decides; Marc Dubois informed | Else: next Sunday |
| Fri 28 May, 16:00 | Closing invoice delta I-4b (not a gate) | IT team | Counts re-checked at CO-05 |
| Sat 29 May | Business as normal until 20:00 (NFR-01 hours). No deployments. | Ahmed Benali | |
| Sun 30 May, 02:00 | Last normal on-prem exchange job | - | |

### 6.2 The Sunday timetable (all times Paris time)

Deciders: **Ahmed Benali** (go/no-go 1, 2, 3; IT Manager), **Lena Varga** (business acceptance at go/no-go 3), **Pieter Janssens** (warehouse files at go/no-go 1), **Julien Moreau** (invoices at go/no-go 1); **Marc Dubois** (sponsor) is informed at every go/no-go and decides on a failed window. The three smoke testers are named before the day (**OPEN**, MP-11). (source: business-case section 5, ADR-014)

| ID | Time | Step | Owner | Check or evidence | Way back |
|---|---|---|---|---|---|
| CO-01 | 05:30 | Bridge call opens. Read-only pre-flight: `prd` health, tunnel up, database empty, migration workstation ready, SqlPackage works, backups of `NWSQL01` verified, people present. At 05:45 the named operator is added to `sg-nw-orderdesk-sql-admins` for the window only (ADR-014 point 1). | Ahmed Benali | Checklist signed | n/a |
| **CO-02** | **06:00** | **Go/no-go 1.** The 02:00 batch finished; `orders_20270530.csv` on the SFTP server; `shipments.csv` imported; no unsynced file; last full and log backup good; all green. | Ahmed Benali (Pieter Janssens, Julien Moreau confirm) | Written decision | If no: stop. Next Sunday. Nothing changed. |
| CO-03 | 06:05 | **Comms 1:** "Order Desk is in maintenance". Maintenance page on `NWWEB01` (**ASSUMPTION:** an `app_offline.htm` file in the site root). | Lena Varga; IT team | Page visible | |
| CO-04 | 06:10 | **Downtime starts.** Stop the app pool on `NWWEB01`. Disable the SQL Agent job "NW - StockPilot nightly" and the Windows sync task (disable, do not delete). | IT team | Job and task show disabled; screenshot | R-A |
| CO-05 | 06:15 | List and close every other session on `NorthwindOrders` (direct readers, RO-05). One last invoice delta pass (I-5). | IT team | Only the migration login remains | R-A |
| CO-06 | 06:20 | **Freeze:** set `NorthwindOrders` to **read-only** (rollback immediate). Write down the freeze time and the baseline: highest `Orders.Id`, highest `OrderAudit.Id`, highest order number, counts. | IT team (DBA) | Baseline sheet | R-A |
| CO-07 | 06:25 to 06:45 | Run checks V1 to V4 on the frozen source (in parallel with CO-08) | IT team | Results on the sheet | R-A |
| CO-08 | 06:30 | **Final full backup** with checksum to the backup appliance. It is the pre-migration evidence and is later copied to EU storage (US-AZ-067). | IT team (DBA) | Backup verified | R-A |
| CO-09 | 06:45 to 08:45 | **Copy.** Export the BACPAC, import into the empty `prd` `NorthwindOrders` through the private endpoint with Microsoft Entra authentication (the time-limited admin-group member; hosts-file entry on the workstation, ADR-003). Checkpoints: 07:30 export done; 08:15 import under way. **Hard limit 09:15** (the later steps shift, section 6.3). | IT team (DBA); Ahmed Benali watches | Timings written | R-A |
| CO-10 | 08:45 | **Post-copy scripts:** sequence restart; compatibility level 120; contained users; `AuditIdentityMap`; **X1 create `ExchangeFile`, X2 seed it, X3 leave the timers off** (section 4.5); then remove the operator from the admin group. | IT team (DBA) | Script output saved | R-A |
| CO-11 | 08:50 to 09:15 | **Verify:** V1 to V8 on Azure against the baseline | Two people | All equal | R-A |
| **CO-12** | **09:15** | **Go/no-go 2: the last easy rollback.** All checks equal, or stop. Decision by 09:30. Last allowed time to pass: **09:45**. | Ahmed Benali (Lena Varga present) | Written decision | R-A |
| CO-13 | 09:30 | Open Azure to the team only. `/health` 200; timers still disabled; sign-in assignment correct. **Evidence:** a screenshot or Graph query showing "assignment required" on the Entra enterprise application and the members of `sg-nw-orderdesk-staff` (this setting is outside the infrastructure code, ADR-007). | IT team | Evidence saved | R-A |
| CO-14 | 09:30 to 10:15 | **Smoke tests** by three named staff on the Azure host name (before DNS moves). S1 Entra sign-in. S2 order list of a known customer shows history. S3 order detail. S4 invoice download for a delivered order. S5 copy to a new order, submit it for the **designated test customer** (**OPEN** MP-04), check the audit row shows the user name in the new format, then cancel it. S6 a controlled error appears in Application Insights. S7 `/health`. S8 ten pages under 2 seconds. | Lena Varga (accepts); three staff | Test sheet | R-A |
| CO-15 | 10:15 | Confirm the new DNS record is ready and the TTL is 300 s. The Azure app is still open to the testers only. | IT team | | R-A |
| **CO-16** | **10:30** | **DNS switch** to the Azure web app. Check resolution from Lyon, Antwerp and the internet. **Downtime ends.** The maintenance page stays on `NWWEB01` for any cached answer. | IT team (DNS owner) | Pages open on the real name | **R-B** |
| CO-17 | 10:30 to 11:00 | Watch: availability test green, no server errors, repeat S1, S2, S4 on the real name; check the backup history (view named in ADR-010 point 7: `sys.dm_database_backups`, **ASSUMPTION**) and the portal for a **visible, restorable Azure automated backup (restore point)**; alert rules active. Staff are asked **not to start work until 11:00**. | IT team; Ahmed Benali | Evidence pack | R-B |
| **CO-18** | **11:00** | **Go/no-go 3: the point of no return.** Go only if all hold: 30 minutes healthy; smoke tests repeated; **a visible, restorable Azure backup (restore point) exists**; no data issue; old job and task still disabled; rollback owner confirms. **If no restore point is visible, the criterion is not met:** Ahmed Benali decides between waiting up to the latest time 11:15 and rollback B (ADR-014 point 7). **Comms 2: "Order Desk is open on Azure".** | Ahmed Benali (Lena Varga confirms business; Marc Dubois informed) | Written decision | After this: fix forward only |
| CO-19 | 11:15 | Leave `NorthwindOrders` on `NWSQL01` **read-only** and the web server stopped. Do not delete anything. Start the hold (section 7.5). | IT team | | n/a |
| CO-20 | 11:30 | **Enable the Azure exchange timers** (`Exchange__Enabled=true`, nightly parity schedule). Next runs: Monday 02:00 export, 02:30 import. List the SFTP folder to prove the connection (no file is written). Written check: old job and task disabled, Azure timers enabled = one owner. | IT team; Pieter Janssens informed | Check signed | n/a |
| CO-21 | 11:45 | Evidence pack, hypercare roster, **Comms 3** to Pieter Janssens and Julien Moreau | Ahmed Benali | | n/a |
| CO-22 | 12:00 | Window closes. **All work, including any rollback, must be finished.** | | | |

**Note on database size:** if Rehearsal 1 shows a temporary larger `prd` database size is needed for the import, it is raised at 05:45 and **lowered on Tuesday 1 June, outside the window**, to avoid a resize during the window (**ASSUMPTION**; the cost of a larger size for two days is not in the cost estimate: **OPEN**, MP-16). (source: ADR-002 point 3, reconciled)

### 6.3 If the copy runs long

| Copy finishes | What shifts |
|---|---|
| By 08:45 | Timetable as written |
| 08:45 to 09:15 (up to 150 min) | Verification 09:15 to 09:45. Go/no-go 2 at 09:45. Smoke tests 09:45 to 10:15 (shortened to S1, S2, S4, S5). DNS stays 10:30. |
| After 09:15 | **No-go.** Roll back with R-A. Reason: the later steps and a safe rollback no longer fit before 12:00. |

**Latest times:** pass go/no-go 2 by 09:45; switch DNS by 10:45; hold go/no-go 3 by 11:15, so a rollback (45 minutes) still ends by 12:00.

### 6.4 Total downtime and why it fits BR-13

| Measure | Value |
|---|---|
| System downtime (app stopped to DNS on Azure) | **4 h 20 min** (06:10 to 10:30) |
| Worst case until staff are told they may work | 4 h 50 min (to 11:00) |
| Window | 6 h (06:00 to 12:00) |
| Unused time left in the window | **1 h 30 min** after the downtime ends (10:30 to 12:00); **1 h** after the all-clear at 11:00 (11:00 to 12:00) |
| ASM-503 allowance for in-window steps | 4 h. **Exceeded by 20 minutes** by the planned downtime (50 minutes in the worst case). If the allowance means all steps from go/no-go 1 (06:00) to the evidence pack (11:45), the steps run 5 h 45 min and exceed it by 1 h 45 min, although users are on Azure from 10:30. |

**ASM-503 disclosure (review F-03; same wording as ADR-014 point 2).** ASM-503 gives 4 hours for steps inside the Sunday window and is cited for the copy budget. The planned downtime is 4 h 20 min (worst case 4 h 50 min). **The BR-13 window of 6 hours is met. ASM-503's 4 hours is exceeded by 20 minutes (50 in the worst case).** The timings are not changed here. **OPEN DO-29** (owner Ahmed Benali, with Marc Dubois): revise ASM-503 to cover the measured time after the rehearsals, or shorten the steps. Also open: does ASM-503's "steps" mean downtime only, or every step in the timetable (the second reading gives the 5 h 45 min above)?

It fits BR-13 because (1) the whole outage is on **Sunday morning**, when Order Desk staff do not normally work (NFR-01 and the window cover Monday to Saturday for service hours; **ASSUMPTION:** nobody works Order Desk on Sunday morning, owner Lena Varga, MP-06); (2) staff work as usual on Saturday until 20:00 and from Monday 06:00; (3) it ends inside the window with a rollback margin (1 h 30 min after the downtime, 1 h after the all-clear). It also keeps NFR-01 untouched, because the outage is outside Monday-to-Saturday service hours (whether planned maintenance counts is **OPEN**, OPN-302). (source: BR-13, CS-21, NFR-01)

---

## 7. Rollback

### 7.1 Decision points

| Point | Time | Decider | What is still safe |
|---|---|---|---|
| Go/no-go 1 | 06:00 | Ahmed Benali | Nothing has changed |
| Any time before DNS | 06:10 to 10:30 | Ahmed Benali | Old database frozen, never altered |
| Go/no-go 2 | 09:15 (latest 09:45) | Ahmed Benali | Last easy rollback |
| DNS switch | 10:30 | Ahmed Benali | Reversible in about 5 minutes (TTL 300 s) |
| **Go/no-go 3: point of no return** | **11:00** (latest 11:15) | Ahmed Benali, Lena Varga | After this, Azure holds the only live data |

### 7.2 Rollback A: before the DNS switch (up to 10:30)

Target **30 minutes or less**. **Data lost: none.** The old database was read-only from 06:20 and the app was stopped, so no order was entered after it. Azure was never live.

| Step | Action | Owner |
|---|---|---|
| A1 | Say "stop" on the bridge. Write the time. | Ahmed Benali |
| A2 | Set `NorthwindOrders` on `NWSQL01` back to **read-write**. Check counts equal the baseline sheet. | IT team (DBA) |
| A3 | Remove the maintenance page, start the app pool on `NWWEB01`. DNS was not changed. | IT team |
| A4 | Re-enable the SQL Agent job "NW - StockPilot nightly" and the Windows sync task. Check the next 02:00 run is scheduled. The Azure timers were never enabled. | IT team |
| A5 | Smoke test on the old system (S2, S3, S5 on the test customer). | Three testers |
| A6 | Keep the Azure database for diagnosis; leave Azure timers disabled. **Comms:** "Order Desk is back on the current system; next date is <fallback Sunday>". | Lena Varga |

### 7.3 Rollback B: after the DNS switch, before go/no-go 3 (10:30 to 11:00)

Target **45 minutes or less, hard limit 60**; decided no later than 11:00 so it ends by 12:00. **Maximum data loss: orders written in Azure between 10:30 and the decision, at most 30 minutes.** Expected: only the smoke-test order, because staff are asked not to start before 11:00 (**ASSUMPTION**, MP-06). That is inside the RPO of 1 hour.

| Step | Action | Owner |
|---|---|---|
| B1 | Stop the Azure web app (no further writes). Write the time. | IT team |
| B2 | Revert the DNS record to `NWWEB01` (TTL 300 s, about 5 minutes). | IT team |
| B3 | List what Azure wrote after the freeze: `Orders` with `Id` above the baseline; `OrderAudit` rows with `Id` above the baseline (status changes on older orders appear here too). Save the list. | IT team (DBA) |
| B4 | Set the old database back to read-write. Apply the **carry-back script** (rehearsed, RC-6): it inserts the listed orders and audit rows **keeping their order numbers, dates and "created by"**, then restarts the old sequence above the highest number. For a handful of orders, re-key by hand through the Order Desk screen with the same number rules. | IT team (DBA) |
| B5 | Start the app pool, re-enable job and task (as A3 and A4). | IT team |
| B6 | Smoke test; comms as A6. | Lena Varga |

**Why numbers must be kept:** the Azure sequence was restarted at the same base as the old one. If an Azure order number was told to a customer and the old system then issued the same number to a different order, there would be two orders with one number. The carry-back keeps the Azure number. (source: ADR-014 point 6, `SqlOrderDeskStore.cs:198-206`)

### 7.4 After the point of no return (11:00)

**There is no rollback.** Azure holds real orders from now on. Going back would lose them. Problems are **fixed forward**:

- Bad data or a bad change: restore Azure SQL Database to a point in time as a new database, switch the connection (section 7.6).
- Web problem: restart or redeploy the package from the pipeline (one instance, ADR-001).
- Exchange problem on the first nights: run the export or import by hand from the Function app, then fix the cause. **ASSUMPTION:** a timer function can be started manually (platform knowledge, owner Ahmed Benali; proven in `tst`, RC-8).

**Emergency deployment during hypercare (ADR-001 point 5, reconciled; ASSUMPTION, Marc Dubois to confirm).** The rule is no deployment Monday to Saturday 06:00 to 20:00. The only exception is a production-down or data-integrity fault that cannot wait for Sunday. The approver is **Ahmed Benali** through the `prd` environment approval of the pipeline (ADR-015); **Lena Varga is told first** because open drafts are lost on restart (ADR-009); the reason, time and approver are written in the evidence pack; no agent or automatic trigger may approve.

The frozen old database is a **reference and a last-resort fallback only**: if Azure were lost completely during the hold week, orders entered since 11:00 on 30 May would have to be re-keyed from staff records. This is not an NFR-06 claim. **ASSUMPTION:** acceptable for one week (owner Ahmed Benali).

### 7.5 The old servers stay until a stated date, and what it costs

| Item | Rule | Source |
|---|---|---|
| `NWWEB01` and `NWSQL01` | Kept **intact**, `NorthwindOrders` **read-only**, web stopped, until **7 clean days** or **29 June 2027**, whichever is first. For a 30 May cut-over: until Sunday 6 June; switch-off Tuesday 8 June. If a fallback Sunday is used, the hold is shorter (a 27 June cut-over leaves 2 days). | ADR-014 point 9 (**ASSUMPTION**, owner Marc Dubois) |
| `NWFS01` | Stays until the finance write path is settled and the last delta is verified; also holds other shares (claims spreadsheet, finance import folder, CS-24, CS-25) that the other tracks must move first | ADR-006, CS-24, CS-25, OPN-07 |
| Cost of the overlap | One more week of extended security updates (ESU) for the two servers, plus Azure `prd` and `tst` already running. **No on-premises figure exists; amounts are OPEN** (OPN-15, US-AZ-023, owner Marc Dubois). Formula and Azure figures: section 15 and [`cost-estimate.md`](cost-estimate.md). | C-02, SM-07 |

### 7.6 Maximum data loss and time to restore: evidence

**For the migration rollback**

| Case | Max data loss (RPO) | Time to restore (RTO) | Meets NFR-06? | Evidence |
|---|---|---|---|---|
| Rollback A | **0** | 30 min target | Yes | Frozen source (CO-06); drill RC-6 |
| Rollback B | at most **30 min** of Azure activity (expected: test order only) | 45 min target, 60 hard limit | Yes (1 h and 4 h) | Carry-back script; drill RC-6 |
| After 11:00 | Not a rollback case; see steady state | - | - | - |

**For steady state in Azure** (from ADR-010; the figures are desk estimates until `azure-r2` and `azure-r3` measure them)

| Failure | RPO | RTO | Meets NFR-06? |
|---|---|---|---|
| Zone outage in France Central | Near 0 for data (zone-redundant database) | Minutes for the database. **Web: restart or redeploy, to be rehearsed** (one instance, US-AZ-059). | Yes for data; web proof pending |
| Accidental change or corruption | Minutes (**ASSUMPTION:** log backups every few minutes; 35-day PITR) | About **2.7 hours** for 55 GB (**DA-08:** 73 minutes at 100 Mbit/s plus 90 minutes; **not measured**). It is a desk estimate; the "conservative" argument is withdrawn in ADR-010 because no measurement backs it. The real figure comes from US-AZ-045 and US-AZ-059. | **Not yet evidenced** (estimate: about 1.3 hours of headroom) |
| Loss of the whole France Central region | Up to about 1 hour (**ASSUMPTION**, geo-restore from geo-zone-redundant backups) | **More than 4 hours** (about 12 hours quoted, **ASSUMPTION**) | **No.** The design does **not** meet RTO 4 h for a regional loss while OPN-503 is open (owner Ahmed Benali, cost Marc Dubois). Do not describe the design as "RTO 4 h" without this exception. |
| Antwerp tunnel or SFTP down | n/a | Alert within 60 minutes; fix depends on Antwerp | Not an NFR-06 case; BR-04 freshness degrades |

**Before the first Azure backup exists** (the first minutes after the import), the frozen old database and its backup chain are the safety net. That is why go/no-go 3 requires a visible, restorable Azure backup (CO-18; ADR-010 point 7). The time to the first restore point is not known: measured in the rehearsals. (source: ADR-010, NFR-06, CS-23)

---

## 8. Decommission after the stable period

Start only when the hold is clean (7 days, section 7.5). Owner: Ahmed Benali, evidence to Marc Dubois. (source: US-AZ-066, US-AZ-067, US-AZ-068, ADR-003 point 8)

| Step | Action | Target date | Gate |
|---|---|---|---|
| D-1 | Prove **nothing depends on Lyon**: 14 days of connection logs on `NWSQL01`, `NWWEB01`, `NWFS01` and the firewall show no unknown user (direct readers, RO-05); find the sender of order confirmations (OPN-16) before `NWSQL01` goes (BLK-14). | by 4 Jun | List empty or owners named |
| D-2 | Keep the **encrypted final backup** (PC-7) in EU storage (Cool tier): the only independent copy of the pre-move history. Retention proposal **7 years** to match NFR-08. The **BACPAC is not kept**: it is deleted after validation (PC-4). | by 4 Jun | Backup restores (test once). **ASSUMPTION:** 7 years (owner Lena Varga, MP-09) |
| D-3 | Disable then delete the old SQL Agent job and Windows sync task | 8 Jun | After the first two clean Azure nights with orders |
| D-4 | Switch off `NWWEB01` and `NWSQL01` (shut down, then retire the virtual machines). SM-07 = 0. | Tue 8 Jun | D-1, D-2 done |
| D-5 | Record the end of ESU payments (US-AZ-068) | 15 Jun | D-4 |
| D-6 | `NWFS01`: final invoice delta, verify, stop, then retire (after the claims shares have moved, other track) | after the finance path (DO-07), by 25 Jun | **Blocks C-01 for this server** |
| D-7 | Remove the Lyon VPN connection, the local network gateway, the hosts-file entries, and the secret `vpn-psk-lyon`. **The Antwerp connection stays** until StockPilot leaves Antwerp (2028 at the earliest, C-03). | 15 Jun | D-1 |
| D-8 | Delete the `tst` VPN gateway (it is on demand) and drop the two old procedures from the Azure database after the first clean run | 15 Jun | |
| D-9 | Evidence pack: server list showing 0 past end of support, ESU notice, backup location, VPN removal | by 25 Jun | SM-07 |

Fallback: if the cut-over used a later Sunday, every date above moves by the same number of weeks, and D-4 must still be done by 29 June.

---

## 9. RACI

R = does the work, A = accountable (one per row), C = consulted, I = informed. IT = Ahmed Benali's team (names **OPEN**, MP-11).

| Activity | Ahmed Benali | Lena Varga | Marc Dubois | Julien Moreau | Pieter Janssens | IT team |
|---|---|---|---|---|---|---|
| Choose the cut-over date and accept the lease risk | C | C | **A** | I | I | I |
| Answer P0 questions (bandwidth, OPN-02, OPN-12) | **A** | C | C | I | I | R |
| Run the rehearsals and keep the record | **A** | C | I | I | C | R |
| Method gate (section 4.3) | **A** | I | I | I | I | R |
| Give the r3 build go-ahead on the rehearsal record | C | R | **A** | I | I | I |
| Invoice copy and finance write path | A | I | I | **R** (write path) | I | R (copy) |
| Exchange jobs, test folder, file contract | **A** | C | I | I | R (contract, SFTP) | R |
| Announce the freeze and window; train staff | C | **A/R** | I | C | C | C |
| Go/no-go 0, 1, 2 | **A/R** | C | I | C (invoices) | C (files) | R |
| Go/no-go 3 (point of no return) | **A** | R (business) | I | I | I | R |
| Execute the cut-over steps | **A** | C | I | I | I | **R** |
| Smoke tests and acceptance | C | **A/R** | I | I | I | R |
| Rollback, if called | **A** | C | I | I | I | R |
| First two exchange nights (verification) | A | I | I | I | **R** (warehouse side) | R |
| Hold, decommission, ESU stop | **A** | I | R (ESU, contracts) | I | I | R |
| Accept regional-loss risk (OPN-503) | **A** | C | R (cost) | I | I | I |

(source: business-case section 5, ADR-014, ADR-010)

---

## 10. Risks and mitigations

| ID | Risk | Likelihood / impact (ASSUMPTION) | Mitigation | Owner |
|---|---|---|---|---|
| R-01 | **No runnable build.** The 4.8 build cannot run on Azure unmodified (BLK-01 to BLK-04). If no team has done the minimum code changes by 31 March 2027, r3 cannot be approved and C-01 is at risk. | Medium / **Very high** | Decide who does AC-03 to AC-13 (OPN-02) by 31 Jan 2027. Review progress at each rehearsal. If nobody can, escalate to Marc Dubois; the Azure track takes the minimum set (about 25 to 45 person-days, application-changes list). | Ahmed Benali |
| R-02 | Copy does not fit 120 to 150 minutes | Medium / High | Rehearsals; method gate 26 Apr; contingency replication; fallback Sundays | Ahmed Benali |
| R-03 | Bandwidth lower than 100 Mbit/s (OPN-305) | Medium / High | Measure in first week of r2; plan changes at the gate | Ahmed Benali |
| R-04 | SQL Agent job or Windows task does more than the two procedures (RO-01, RO-02) | Medium / High | Export job and task definitions in P0; compare before Rehearsal 1 | Ahmed Benali |
| R-05 | Unknown direct readers of the database (RO-05) are cut off | Medium / Medium | Full assessment (RO-15); 14-day connection log before the cut-over; DNS resolver only if needed (DO-10) | Ahmed Benali |
| R-06 | Finance write path not solved, so `NWFS01` cannot leave (DO-07, OPN-19) | Medium / **High** (blocks C-01) | Decision by 31 Mar; fallback landing host; delta keeps running | Julien Moreau |
| R-07 | Double export or lost orders at the exchange hand-over (BLK-19) | Low / High | One-owner rule; timers disabled until 11:30; transaction and hash in the new job; `tst` copy has exports pre-marked | Ahmed Benali, Pieter Janssens |
| R-08 | No test SFTP folder (PO-03); first production exchange untested end to end | Medium / Medium | Stub in `tst`; list-only check on 28 May and 30 May; manual run ready; hypercare on Mon and Tue nights | Pieter Janssens |
| R-09 | Entra sign-in problems on Monday (group not filled, first-time MFA setup by 83 people, name format) | Medium / High | Group filled by 28 May; sample sign-ins; training card; super-users at 06:00 Monday | Ahmed Benali, Lena Varga |
| R-10 | The audit "who" changes format; the 7-year trail mixes two formats (NFR-08) | Certain / Low | `AuditIdentityMap` loaded at CO-10; check V4; owner sign-off (RO-12) | Lena Varga |
| R-11 | A restart during business hours loses open order drafts (ADR-009) | Medium / Low | Accepted; deploy only in the Sunday window; no order data is lost | Lena Varga |
| R-12 | One web instance and a failed zone or host (ADR-001) | Low / Medium | Redeploy from pipeline; rehearsed in US-AZ-059 | Ahmed Benali |
| R-13 | Regional loss does not meet RTO 4 h (OPN-503) | Very low / High | Owner decision; stated in section 7.6; US-AZ-071 only if the owner asks | Ahmed Benali, Marc Dubois |
| R-14 | Failed window uses a fallback; last fallback is 3 days before the lease ends | Medium / Very high | Rules in US-AZ-064; Marc Dubois reviews lease options (MP-01) after any failed attempt | Marc Dubois |
| R-15 | Month-end load for Finance on Monday 31 May (MP-05) | Medium / Medium | Julien Moreau confirms, or move to 6 June | Julien Moreau |
| R-16 | Production data in `tst` and the BACPAC file are unprotected copies (NFR-03, NFR-05) | Medium / Medium | Controls PC-1 to PC-8 (section 4.8): encrypt the BACPAC at rest and in transit, limit access, delete after validation, mask `tst` data; decision MP-02 stays OPEN (Lena Varga, Ahmed Benali) | Ahmed Benali |
| R-17 | Order-confirmation e-mail sender is unknown (OPN-16) and may live on `NWSQL01` | Medium / Medium | Find it before D-4; out of r1 | Ahmed Benali |
| R-18 | Cost: running `prd`, `tst` and the old servers together. High case is MIXED (EUR 1,458 a month against the 1,350 pass line); the customer portal cost is not in the estimate. | Medium / Medium | Section 15; `tst` gateway only in rehearsal windows; `tst` database 2 vCores only in rehearsal windows; `/health` does not query the database in `tst` (AC-13); short hold (7 days) | Marc Dubois |
| R-19 | An emergency deployment in the hypercare week is needed, and drafts are lost on restart (ADR-009) | Low / Medium | Human-gated exception rule (section 7.4); approver Ahmed Benali; Lena Varga told first | Ahmed Benali |

---

## 11. Communications and training

| When | Audience | Message | Sender |
|---|---|---|---|
| Mon 10 May | All Order Desk users (38 staff plus about 45 others, CS-03), Finance, Antwerp warehouse (supervisors, CS-28), IT | Window date and times; what stops; that **Saturday and Monday are normal**; the new sign-in; whom to call | Lena Varga |
| Mon 24 May | Same | Reminder; training card sent | Lena Varga |
| Fri 28 May | Same; Finance (invoice freeze for the final delta); Pieter Janssens (exchange hand-over, next file times) | Final reminder; go/no-go 0 result | Lena Varga; Ahmed Benali |
| Sun 06:05 | Staff and warehouse | Maintenance has started | Lena Varga |
| Sun 11:00 | Staff and warehouse | Order Desk is open on Azure; how to sign in; what is different | Lena Varga |
| Sun 11:45 | Pieter Janssens, Julien Moreau | Exchange now runs from Azure; first nights Monday and Tuesday | Ahmed Benali |
| Mon 06:00 | Staff | Super-users at the desk; support channel open; known differences | Lena Varga |
| Tue 1 Jun | Warehouse | Confirmation of the first real export | Pieter Janssens |
| After a failed attempt | Everyone | New date | Marc Dubois |

**Training (30 minutes, one card).** How to sign in with the work account (first-time prompts), what the screen looks like, that the user name shown is the new format, that an open order draft is lost if the app restarts, what to do if a page fails, and the support contact. Super-users: the Order Desk team leads (**OPEN**, names, MP-11). (source: BR-13, CS-03, CS-28, ADR-007, ADR-009)

---

## 12. Assumptions

Each row is **ASSUMPTION:** something not stated in `knowledge-docs` (ES-03). IDs `MA-` belong to this plan; architecture IDs (`DA-`, `RA-`, `ASM-`) keep their own owner.

| ID | **ASSUMPTION:** | Owner who can confirm |
|---|---|---|
| MA-01 | Cut-over Sunday 30 May 2027; fallbacks 6, 13, 20, 27 June (section 3.3) | Marc Dubois |
| MA-02 | Database about 55 GB and invoices about 134 GB at cut-over (linear growth) | Ahmed Benali |
| MA-03 | 70 % of line speed is usable; 100 Mbit/s stand-in until measured (ASM-503) | Ahmed Benali |
| MA-04 | Copy budget 120 minutes, hard limit 150; slowest rehearsal x 1.5 <= 150 as the gate | Ahmed Benali |
| MA-05 | SqlPackage can export a SQL Server 2014 database that is read-only; BACPAC import works into an **existing empty** database created by the infrastructure code, with Entra authentication by a time-limited member of `sg-nw-orderdesk-sql-admins` (ADR-014 point 1) | Ahmed Benali |
| MA-06 | Nobody confirms or enters orders on Sunday morning; the Monday 02:00 export is empty | Lena Varga |
| MA-07 | An `app_offline.htm` maintenance page works on `NWWEB01` | Ahmed Benali |
| MA-08 | A visible, restorable Azure automated backup (restore point) exists within about 30 minutes of the import; measured in the rehearsals, and go/no-go 3 does not pass without it | Ahmed Benali |
| MA-17 | The emergency-deployment exception (section 7.4) is acceptable to the sponsor | Marc Dubois |
| MA-09 | DNS time-to-live 300 seconds is honoured by clients; the host name and DNS owner are known (DO-14) | Ahmed Benali |
| MA-10 | The `tst` database can be set to `prd` compute for rehearsal days | Ahmed Benali |
| MA-11 | A designated test customer exists for smoke orders | Lena Varga |
| MA-12 | The encrypted final backup (not the BACPAC) is kept 7 years in EU storage | Lena Varga |
| MA-13 | A human deploys `tst` by February 2027 and `prd` by mid-May 2027 (nothing is deployed from this workshop, ASM-504) | Ahmed Benali |
| MA-14 | Easter, Ascension and Whit Monday dates in France and Belgium as stated in section 3.2 | Marc Dubois |
| MA-15 | A function timer can be run by hand for a recovery | Ahmed Benali |
| MA-16 | Order-entry staff and the Entra group of about 83 people can be filled by 28 May | Ahmed Benali |

---

## 13. OPEN items

Owners are stakeholders from `business-case.md` section 5 (ES-04). **This plan does not wait for any item owned by another track**; the stand-in is named.

**13.1 Dependencies on other tracks (not waited for)**

| ID | **OPEN:** question | Stand-in used here | Owner |
|---|---|---|---|
| OPN-02 | Who owns the code changes and must `azure-r1` run the 4.8 build unmodified? The research says it cannot (BLK-01 to BLK-04). | `docs/modernization/orderdesk-application-changes.md`; risk R-01 | Ahmed Benali |
| OPN-12 | Which build (4.8 or `net10.0`) is cut over? Entra tenant and app registration settings. **Must be answered before r3 approval.** | Runtime is a parameter; the runbook works for either build | Ahmed Benali |
| PAIR-01 to PAIR-03, PAIR-06, PAIR-07 | Sign-in, secrets and database access, logging, build, draft state: paired `.NET` stories (US-NET-005, 006, 010 to 021) | Minimum-to-run list; stand-ins in infrastructure code | Ahmed Benali |
| PAIR-04, OPN-04, OPN-19 | Invoices: Blob (this plan) or VPN; year rule; finance write path | Blob with one-way copy and delta | Julien Moreau, Ahmed Benali |
| PAIR-08, OPN-14 | Audit coverage and who fixes the audit gaps in the exchange SQL | New jobs fix them (ADR-005); `US-NET-075` and `US-NET-076` would duplicate this (reported) | Ahmed Benali |
| PAIR-09, OPN-18 | StockPilot SQL and the Antwerp-side sync; file contract owner | New jobs keep the file contract | Ahmed Benali, Pieter Janssens |
| OPN-03 | Where the 20-customer portal pilot (`dotnet-r2`, Q2 2027) runs. If it ran on `NWWEB01` it would collide with the switch-off on 8 June. | None. This plan does not depend on it. The owners should know the old servers go off on 8 June. | Marc Dubois, Ahmed Benali |
| OPN-506 | Name of the build artefact | `orderdesk-web.zip` | Ahmed Benali |
| OPN-505, OPN-601, OPN-701 | Who changes `DateTime.Now` and `GETDATE()` | Host time zone setting (ADR-011) | Ahmed Benali |
| OPN-16, OPN-11 | Which system sends order confirmations | Out of scope; check before D-4 | Ahmed Benali |

**13.2 Azure-track open items that decide this plan**

| ID | **OPEN:** question | Needed by | Owner |
|---|---|---|---|
| OPN-305 (PO-01, DO-22) | Usable bandwidth Lyon to Azure | First week of r2 | Ahmed Benali |
| RO-01, RO-02, OPN-18 | Contents of the SQL Agent job and Windows sync task | Before Rehearsal 1 | Ahmed Benali |
| RO-03, DO-23, OPN-508 | File contract: encoding, quoting of `;`, naming with a time, empty-file behaviour | Before golden-file tests | Pieter Janssens |
| RO-05, RO-15, DO-10 | Direct readers of `NorthwindOrders`; full assessment of `NWSQL01` (jobs, logins, linked servers, patch level) | February 2027 | Ahmed Benali |
| RO-13 | Time zone, culture and collation of the old servers | February 2027 | Ahmed Benali |
| RO-14, DO-04 | Preserve or fix the exchange defects (ADR-005) | Before r2 build | Lena Varga |
| DO-07, OPN-19 | Finance write path after `NWFS01` leaves | 31 Mar 2027 (ASSUMPTION) | Julien Moreau |
| DO-24 | Cut-over date: 30 May (this plan, ADR-014) or 6 June | Before r3 approval | Marc Dubois |
| DO-26 | **Scope of the release files (review F-01):** do `azure-r2` and `azure-r3` adopt the content this plan carries forward? Until decided it is proposed input, not an approved change to r1 | Before r2 build | Lena Varga (with Ahmed Benali) |
| DO-27 | Accept or fund a web application firewall (not in the cost estimate, at least EUR 309 a month) | Before r3 | Ahmed Benali |
| DO-28 | BR-04 is a BA-02 requirement; the Azure design provides the exchange cadence only | Before r3 | Lena Varga, Pieter Janssens |
| DO-29 | **Downtime against ASM-503** (4 h allowance for in-window steps; planned downtime 4 h 20 min, worst case 4 h 50 min; BR-13 window met): revise ASM-503 after the rehearsals, or shorten steps (section 6.4) | After Rehearsal 2 (26 Apr) | Ahmed Benali, with Marc Dubois |
| CE-O14 | Budget basis: one EUR 1,500 total or per environment | Before r3 | Marc Dubois |
| OPN-503, DO-09 | Second EU region, or accept the regional-loss risk | Before r3 | Ahmed Benali, Marc Dubois |
| OPN-504 | Is the live table enough for 7 years of audit, or must backups be kept too (long-term retention proposed) | Before r3 | Lena Varga |
| PO-03, DO-06 | Test SFTP folder; second tunnel accepted by the Antwerp firewall; address ranges (OPN-507) | r2 | Ahmed Benali, Pieter Janssens |
| DO-14 (OPN-501) | Host name staff use, and who manages DNS | 24 May | Ahmed Benali |
| OPN-07 | Do `NWFS01` and the SFTP host count for SM-07? | Before D-4 | Marc Dubois |
| OPN-15, DO-25 | Current cost, ESU saving, Hybrid Benefit | Before r3 | Marc Dubois |
| OPN-302, DO-19 | Does planned maintenance count in the 99.5 % figure | r3 | Ahmed Benali |

**13.3 New open items from this plan.** Note on sources: `azure-r3.md` shows the release as approved on 2026-11-26, but `azure-r2.md` section 7 and `azure-r3.md` section 6 say OPN-02, OPN-12 and the rehearsal record are needed "before azure-r3 is approved". **OPEN:** does "approved" there mean a build go-ahead? (owner Lena Varga, MP-12)

| ID | **OPEN:** question | Owner |
|---|---|---|
| MP-01 | Is there a lease-extension option if no Sunday before 30 June works? | Marc Dubois |
| MP-02 | May production customer data be copied into `tst`, and who may open it? | Lena Varga, Ahmed Benali |
| MP-03 | Which spare SQL Server host can restore the backup for rehearsals? | Ahmed Benali |
| MP-04 | Which active customer is the designated test customer for smoke orders? | Lena Varga |
| MP-05 | Is the month-end on Monday 31 May a problem for Finance? | Julien Moreau |
| MP-06 | Does anyone confirm or enter orders on Sunday morning or in the warehouse on Sunday? | Lena Varga, Pieter Janssens |
| MP-07 | Does SqlPackage or DMS support SQL Server 2014 as source, and what is the patch level of `NWSQL01` (replication needs RTM CU10 or SP1 CU3)? | Ahmed Benali |
| MP-08 | Does the BACPAC import work into the empty database that the infrastructure code creates, and is a temporary larger size needed? | Ahmed Benali |
| MP-09 | How long to keep the final backup (7 years proposed). The BACPAC is deleted after validation (PC-4) | Lena Varga |
| MP-10 | Accept a **temporary SQL login** on the target so that DMS can be used? Default: no, BACPAC only (ADR-014 point 1) | Ahmed Benali |
| MP-11 | Names of the IT operators, the three smoke testers, the super-users and the DNS owner | Ahmed Benali, Lena Varga |
| MP-12 | **Plan-vs-release inconsistency 1:** `azure-r3.md` shows approval on 2026-11-26, but `azure-r2.md` section 7 and `azure-r3.md` section 6 say "before azure-r3 is approved". What does "approved" mean there? (`docs/product` is not edited by this plan.) | Lena Varga (product owner) |
| MP-13 | **Plan-vs-release inconsistency 2:** ASM-22 lists fallbacks 13, 20 and 27 June; this plan and ADR-014 add **6 June** as the first fallback. Add it to ASM-22 or drop it? | Lena Varga, Marc Dubois |
| MP-14 | Confirm the emergency-deployment exception for the hypercare week (section 7.4) | Marc Dubois |
| MP-15 | Budget amounts in the Bicep (EUR 1,200 `prd`, 300 `tst`) are placeholders, not derived from the cost model (CE-O8); the `tst` 300 is exceeded at 366.17 if the `tst` gateway runs all month, and at 440.12 in the high case with the gateway off. **Budget basis: CE-O14** (one total or per environment) | Marc Dubois |
| MP-16 | Cost of the temporary `tst` database scale-up in rehearsal windows (about EUR 9.51 per 8-hour window, derived in ADR-002) and of a larger `prd` size for two days: cost manager to confirm | Cost manager, Ahmed Benali |

---

## 14. Traceability

**14.1 Requirement to plan section** (ES-06)

| ID | Requirement | Covered in | Status |
|---|---|---|---|
| BR-13 | Staff keep working; downtime inside the Sunday window | 2 (SC-01), 3, 5, 6, 6.4 | Covered |
| NFR-06 | RPO 1 h, RTO 4 h for order data | 2 (SC-02), 5 (RC-6, RC-7), 7.2 to 7.6 | Covered, with the **regional-loss exception** (OPN-503) |
| NFR-01 | 99.5 % Mon to Sat 06:00 to 20:00 | 2 (SC-03), 6.4 | Covered; measurement period OPEN (OPN-302) |
| NFR-03 | EU only | 2 (SC-04), 4.5, 8 (D-2), 10 (R-16) | Covered |
| NFR-05 | No secret | 2 (SC-05), 4.6, 6.2 | Covered |
| NFR-08 | 7-year audit | 2 (SC-06), 4.5 (V4), 8 (D-2) | Covered (retention: OPN-504 open) |
| C-01 | Before 30 June 2027 | 2 (SC-08), 3 | Covered; depends on R-01, R-06, R-14 |
| C-02, SM-07 | End of support, ESU | 2 (SC-09), 7.5, 8 | Covered |
| C-03 | StockPilot unchanged | 4.7 | Covered |
| C-04 | EUR 1,500 a month | 15, 7.5, R-18 | Azure platform PASS at base, MIXED high; **C-04 as a whole INCOMPLETE (portal not priced)**. [`cost-estimate.md`](cost-estimate.md). Move costs in section 15. |
| C-06 | Small team, no Kubernetes | 4.3 | Covered |
| NFR-04 | Entra sign-in (Azure side) | 6.1, 6.2 (S1), R-09 | Partly; code side is `track-dotnet` |
| BR-01 to BR-12, BR-14 to BR-19, NFR-02, NFR-07, NFR-09, SM-01 to SM-06 | Other business areas | - | Out of scope (other tracks) |

**14.2 Which story delivers which step** (source: release files `azure-r1.md`, `azure-r2.md`, `azure-r3.md`)

| Step in this plan | Stories | Release |
|---|---|---|
| Network and VPN to Lyon and Antwerp (`tst`) | US-AZ-007, US-AZ-008, US-AZ-009 | r1 |
| Hosting, HTTPS, no session cache | US-AZ-010, US-AZ-011, US-AZ-012 | r1 |
| Key Vault, managed identity, Entra prerequisites and settings | US-AZ-013 to US-AZ-017 | r1 |
| Monitoring, Application Insights, availability alert | US-AZ-018 to US-AZ-020 | r1 |
| Cost model and C-04 verdict | US-AZ-021 to US-AZ-023 | r1 |
| Pipeline design and identity | US-AZ-024, US-AZ-025 | r1 |
| Assess `NWSQL01`, record target decision, `tst` database as code | US-AZ-026, US-AZ-027, US-AZ-028 | r2 |
| Method and time estimate (section 4.3, 4.4) | US-AZ-029 | r2 |
| Data checks V1 to V9 | US-AZ-030, US-AZ-031 | r2 |
| Runbook with go/no-go and rollback (section 6, 7) | US-AZ-032 | r2 |
| Rehearsal procedure and record (section 5) | US-AZ-033 | r2 |
| Exchange: contract, export, 02:00 and clock-change, import, SFTP transfer, alert | US-AZ-034 to US-AZ-039 | r2 |
| Invoices: decision, storage, finance write path, copy | US-AZ-040 to US-AZ-043 | r2 |
| Backup design, restore test, 7-year retention | US-AZ-044, US-AZ-045, US-AZ-046 | r2 |
| `prd` network, VPN, Antwerp path | US-AZ-047, US-AZ-048 | r3 |
| `prd` hosting, HTTPS and DNS switch plan, sizing | US-AZ-049, US-AZ-050, US-AZ-051 | r3 |
| `prd` Key Vault, database without password, sign-in settings | US-AZ-052, US-AZ-053, US-AZ-054 | r3 |
| `prd` monitoring and availability | US-AZ-055, US-AZ-056, US-AZ-057 | r3 |
| `prd` backup, DR runbook and one restore | US-AZ-058, US-AZ-059 | r3 |
| Budgets | US-AZ-060 | r3 |
| Freeze and window announcement (section 11) | US-AZ-061 | r3 |
| **The Sunday cut-over** (section 6) | US-AZ-062 | r3 |
| First StockPilot night run (section 4.7) | US-AZ-063 | r3 |
| Fallback window rules (section 3, 7) | US-AZ-064 | r3 |
| Support after go-live (section 7.5, P5) | US-AZ-065 | r3 |
| Nothing depends on Lyon; remove VPN (D-1, D-7) | US-AZ-066 | r3 |
| Switch off servers, SM-07 = 0 (D-4) | US-AZ-067 | r3 |
| End of ESU (D-5) | US-AZ-068 | r3 |
| Not planned: customer identity, outbound e-mail, second region | US-AZ-069, US-AZ-070, US-AZ-071 | unplanned |

---

## 15. Cost of the move

Source: [`cost-estimate.md`](cost-estimate.md) (the cost manager's estimate; section numbers below are its own). This section adds only what the move itself changes. **No number here is new**: where a figure is derived from a unit price in the estimate, it says "derived". (source: C-04, ASM-303, US-AZ-021 to US-AZ-023)

**15.1 Run cost the plan relies on (EUR a month, test gateway off, the design default).** **Azure platform (prd + tst): PASS at base. C-04 as a whole is INCOMPLETE because the portal is not priced (CE-O1).** Low **1,024**, base **1,133**, high **1,458**. Against the 1,350 pass line: **PASS / PASS / MIXED**. If the `tst` gateway runs all month the base case is 1,296 (PASS, headroom 54) and the high case is 1,621 (FAIL). **Not included:** the customer portal's running cost (CE-O1, so C-04 is not yet recorded as a whole-target pass), the one-off cost of tools, people and time (ASM-303), and the old servers' licence and ESU costs. (cost-estimate sections 1, 6, 17)

Further points from the corrected estimate: (a) the high case with levers C, D and G together is still **MIXED (1,365.13)**, not PASS, and needs three relaxations (NFR-08, NFR-06, ES-26); (b) the test budget placeholder EUR 300 is **also exceeded in the high case with the gateway off** (440.12), not only with the gateway on; (c) the **budget basis is OPEN (CE-O14**, owner Marc Dubois): one EUR 1,500 total (ASM-516) or EUR 1,200 `prd` plus 300 `tst` (Bicep placeholders); (d) a **web application firewall is not in the estimate** (at least EUR 309 a month; base with WAF 1,442.01, MIXED) and accepting or funding it is **OPEN DO-27** (owner Ahmed Benali).

**15.2 Cost during the overlap.** The old servers keep running until the stated date (section 7.5): for a 30 May cut-over, a clean 7-day hold and switch-off on Tuesday 8 June; never later than 29 June 2027. During the overlap Northwind pays for both sides.

| Part | Figure | Status |
|---|---|---|
| Azure side during the overlap | The run cost in 15.1 applies from the day `prd` exists (r3 build, about late April, **ASSUMPTION**) | Priced in the estimate |
| Old side: data-centre, Windows Server 2012 R2 and SQL Server 2014 licences, ESU | **No figure exists in any source. OPEN** (OPN-15, owner Marc Dubois). Nothing is entered here (ES-03). | Not computed |
| Formula (cost-estimate section 12, US-AZ-023) | Overlap cost = Azure run total per month x months with both sides running + old-side cost per month (A / 12) x months of the old side that are **avoidable** (those after the date the payment could have stopped). Monthly difference after switch-off = (A / 12) - Azure run total. A = annual old-side cost with the date of each figure; compare run cost only, one-off migration excluded. | Needs A, the date each payment stops against the lease end on 30 June 2027 (C-01), and the ESU period still to pay |

The lease runs to 30 June 2027 whatever we do, so only the ESU and licence payments that a switch-off on 8 June (instead of 30 June) can stop are a saving. The hold is therefore kept short (7 days).

**15.3 Rehearsal windows (the test environment is expensive only while it is on).**

| Item | Rule in this plan | Figure from the estimate |
|---|---|---|
| `tst` VPN gateway (needed for the copy rehearsals) | On **only during rehearsal windows**, deleted after (ADR-003) | 0 h: EUR 0 a month (design default); 183 h (25 % of the month, DA-10): **EUR 40.88**; all month: EUR 163.08. Base total with 183 h: 1,173.88. Per hour about 0.2234 (gateway 0.1914 + IP 0.0046 + two connections 2 x 0.0137), so about **EUR 1.79 for an 8-hour window** (derived; cost manager to confirm) |
| `tst` database at 2 vCores in rehearsal windows | `sizing.sqlMinVCores` `'0.5'` to `'2'` for the window, then back (section 5) | Unit price 0.5945 EUR per vCore-hour (line T02): 2 vCores about EUR 1.19 an hour, **about EUR 9.51 for an 8-hour day** (derived in ADR-002; MP-16). Monthly totals unchanged (base `tst` database EUR 83.23 assumes 200 awake hours) |
| `tst` database must be able to pause | `/health` must **not** query the database in `tst` (AC-13) | If it does, the database never pauses: EUR 83.23 becomes EUR 303.79 a month (T02, CE-O4) |
| Budgets | Bicep placeholders EUR 1,200 `prd` and 300 `tst` are not derived from the model (MP-15); basis OPEN (CE-O14, Marc Dubois) | The `tst` 300 is exceeded (366.17) if its gateway runs all month, and in the **high case even with the gateway off (440.12)** |

**15.4 Data transfer of the migration copy** (cost-estimate section 11, outside the run rate; corrected there to the plan's size). The estimate now copies **189 GB** (55 GB database and 134 GB invoices at cut-over, section 4.1 of this plan). Inbound data is free; private endpoint processing is 0.0091 EUR per GB. One copy into Azure **EUR 1.72**; a copy read back out for a rollback **EUR 8.21** (egress above the free 100 GB at 0.0729 per GB); one copy cycle with its rollback **EUR 9.93**; two rehearsals plus one cut-over, each with a rollback, **about EUR 30**. That is **EUR 1.91 more per cycle** than the earlier 168 GB basis (0.19 more for the copy in, the rest for the rollback read-out and egress); not "a few cents". Rollback A sends nothing out of Azure; rollback B reads only the carry-back rows, so the egress line is the worst case. The estimate assumes the whole free 100 GB of outbound data is available in the rollback month.

**15.5 What would change the picture.** If the replication contingency (section 4.3) is used, its extra cost is **not priced** (a distribution database on the old server, more rehearsal hours: **OPEN**, MP-16). A DNS resolver, a web application firewall (DO-27) or a second region are not in the design and not in the estimate (cost-estimate section 17).

## 16. Status

Status of this document: **complete for `depth=quick`**, third pass after review (F-02, F-03, F-12, F-15, F-25, F-26, cost cascade); second pass aligned with the architect's reconciliation (LLD section 17) and the cost estimate. Verdict: **safe to plan, with gates**; not "blocked: needs deeper pass". The gates that can still change the plan are the rehearsals (copy speed), the bandwidth measurement, the SQL Agent job and task definitions, and the code hand-off (R-01).

Status: complete
