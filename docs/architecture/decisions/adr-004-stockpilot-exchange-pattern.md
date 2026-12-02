# ADR-004: StockPilot exchange pattern - timer-triggered Azure Functions outside the database, SFTP over the dedicated Antwerp tunnel, blob staging, 15-minute interval

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Owner (decides) | Ahmed Benali, IT Manager; interval meaning: Lena Varga; StockPilot side: Pieter Janssens |
| Sources | BR-04, BR-13, C-03, CS-10, NFR-05, NFR-06, NFR-08, ES-14, ES-21, ES-25, ES-26, ASM-308, ASM-505, ASM-506, RO-01, RO-02, RO-03, RO-07, RO-08, RO-09, OPN-18 |
| Blockers addressed | BLK-15, BLK-16, BLK-17, BLK-18, BLK-20, BLK-21 |
| Stories | US-AZ-009, US-AZ-034, US-AZ-035, US-AZ-036, US-AZ-037, US-AZ-038, US-AZ-039, US-AZ-048, US-AZ-063 |
| Related | ADR-003, ADR-005, ADR-008, ADR-011, ADR-013, ADR-016 |
| Status | Proposed |

**Y-statement.** In the context of Order Desk exchanging order and shipment files with StockPilot (which stays in Antwerp, C-03) and needing the order status to be "always up to date" (BR-04), facing a database that can no longer run `xp_cmdshell`, `bcp`, `BULK INSERT` or SQL Server Agent (BLK-15 to BLK-17) and a Windows sync task that disappears with `NWSQL01` (BLK-18), we decided to run **two timer-triggered Azure Functions (export and import) outside the database, on the web app's App Service plan, exchanging the existing CSV files over SFTP through the dedicated Antwerp tunnel, staging every file in a private blob container, polling every 15 minutes**, to get an exchange that is observable, restartable and as fresh as StockPilot allows, accepting that the 15-minute interval is an assumption and that StockPilot's own schedule decides the end-to-end freshness.

## Context

- Today (CS-10, `003-stockpilot-exchange.sql`): a SQL Agent job runs at 02:00 and calls an export procedure (`bcp` writes `D:\Exchange\StockPilot\out\orders_<yyyymmdd>.csv`) and an import procedure (`BULK INSERT` reads `...\in\shipments.csv`); a separate Windows task on `NWSQL01` syncs the folders with the Antwerp SFTP server. The job steps and the task are not in the repository (BLK-17, BLK-18, RO-01, RO-02).
- `Picking` is set by Order Desk's own export, not by StockPilot; only `Shipped` comes back from StockPilot, nightly (BLK-20). So the real gain of an intraday exchange is `Shipped` arriving sooner, and only if StockPilot writes `shipments.csv` more often than nightly (RO-09).
- Changes to StockPilot are out of scope (`business-case.md` section 6, C-03). The contract (columns, delimiter `;`, export without a header, import with one, fixed name `shipments.csv`) is known only from the scripts and is **not owned by anyone** (BLK-21, RO-03).
- **Verified (Microsoft Learn, "Guide for running C# Azure Functions in an isolated worker process", 2026-11):** Functions 4.x supports .NET 10 in the isolated worker model. **ASSUMPTION DA-30 (owner Ahmed Benali):** it runs on a Windows dedicated (App Service) plan with an identity-based host-storage connection; to be confirmed in `tst`.

## Options considered

| Option | Verdict |
|---|---|
| A. Functions (isolated worker, `net10.0`) on the web app's Windows App Service plan, VNet-integrated | **Chosen.** No extra compute cost; always-on timers; `WEBSITE_TIME_ZONE` works on Windows (ADR-011); no Azure Files content share; one deploy surface. Coupling to the web plan is accepted (**DA-02**). |
| B. Functions Flex Consumption (Linux) | Plausible and near-free to run, and isolates failures from the web app. Not chosen: a second hosting model and a second subnet to operate for a six-person team (C-06), and different time-zone handling for the 02:00 parity run (**ASSUMPTION DA-35**, not verified, owner Ahmed Benali, HLD section 11). |
| C. Functions Elastic Premium | Rejected: always-ready instances add a compute line of the same order as the web plan (C-04). |
| D. Logic Apps Standard or Data Factory with an SFTP connector | Rejected for r1: extra monthly cost and a second tool; the logic (transaction, hash, status rules) is code with tests (ES-18). |
| E. Keep it in SQL (Managed Instance Agent, `BULK INSERT` from blob) | Rejected: Agent steps cannot run `xp_cmdshell` or reach file shares (RA-03); keeps logic untestable. |
| F. StockPilot pushes to a storage account SFTP endpoint | Rejected: needs a StockPilot change (out of scope); a storage SFTP endpoint is billed per hour (**ASSUMPTION**, large against C-04). |

## Decision

1. **Two timer-triggered functions** in `func-nw-orderdesk-xchg-<env>-frc`: `ExportOrders` and `ImportShipments` (project: ADR-013). Schedules are **parameters** (NCRONTAB in app settings, evaluated in Europe/Paris time through `WEBSITE_TIME_ZONE`).
2. **Interval for BR-04: poll every 15 minutes, all day, every day.** Export at :00 :15 :30 :45, import at :05 :20 :35 :50 so the two never overlap. Allowed range 5 to 60 minutes.
   - **ASSUMPTION DA-01 (owner Lena Varga):** 15 minutes counts as "up to date" for BR-04, which gives no figure. The question "what is 'up to date' in minutes?" is **OPEN** (RO-07, owner Lena Varga).
   - **What decides end-to-end freshness:** the Azure side adds at most 15 minutes plus seconds of transfer. For a `Shipped` status, freshness is **the interval at which StockPilot writes `shipments.csv`** plus that 15 minutes; if StockPilot still writes once a night, `Shipped` is still up to a day late, whatever Azure does. For orders going to StockPilot, freshness is at most 15 minutes plus StockPilot's own read schedule. **The StockPilot-side schedule is out of scope: OPEN DO-02 (RO-09, PO-04), owners Pieter Janssens and Ahmed Benali.**
   - **Cut-over parity:** at the Sunday cut-over the schedule is the nightly `0 0 2 * * *` (02:00 Europe/Paris, ASM-308) with the file name `orders_<yyyymmdd>.csv`, so the warehouse sees no change (US-AZ-063). **First night after cut-over (reconciled 2026-12-01):** nobody confirms orders on the cut-over Sunday, so the **first Monday 02:00 export (31 May 2027 for a 30 May cut-over) is empty by design**; that is a pass, not a fault. The **first export with real orders is Tuesday 1 June 02:00**; US-AZ-063 must check both nights (Monday: zero rows and a heartbeat event; Tuesday: the real file reaches Antwerp). With a fallback Sunday the same two-night rule applies. The parity import time (02:30 in LLD section 7) must match what the on-premises job does today: **OPEN** RO-02 (owner Pieter Janssens). The intraday schedule is switched on only after DO-02 and DO-03 are answered and ADR-005 is applied. The intraday file name needs a time part (`orders_<yyyymmddHHmm>.csv`): **OPEN** with Pieter Janssens (RO-03).
3. **Transport:** SFTP (port 22) from the function to the Antwerp SFTP server over the **dedicated Antwerp connection** (ADR-003, US-AZ-009), key-based authentication, the private key held in Key Vault as the secret `sftp-antwerp-private-key` and read through a Key Vault reference (ADR-016); the server's host-key fingerprint is pinned in settings. The exchange never goes through Lyon.
4. **Staging:** every outgoing and incoming file is also written to the private container `exchange` (`out/` and `in/`, dated paths) of the storage account `stnworderdesk<env>frc` (LLD R23), for replay and audit (NFR-08).
5. **State in the database, not in the function:** a new table `dbo.ExchangeFile` records each file (direction, name, SHA-256 hash, row count, status, times). Keeping state in the database means a restore brings database and exchange state back together (NFR-06; research section 4.7). **ASSUMPTION DA-22 (owner Ahmed Benali):** adding this table is an accepted schema change. At cut-over the table is created and seeded with the last on-premises file hashes by the post-copy scripts (ADR-014 decision 6).
6. **Single runner:** the timer is a singleton on one instance, plus a database application lock; the on-premises job and task are **disabled before** the Azure timers are enabled (never both, plan section 6, BLK-19).
7. **Idempotency, failure handling, alerting:** the step-by-step sequence is in LLD section 7. In short: nothing is marked exported until the file is confirmed uploaded; an unfinished run is completed first on the next tick; the import skips a file whose hash is already committed; three retries two minutes apart; an Application Insights event per success; an alert when no success event is seen within **60 minutes** (ASM-505 stand-in) or when a run fails (US-AZ-039).
8. **Tests:** the golden-file specification (US-AZ-034) and a **test** SFTP folder in `tst` are r2 work; whether a test folder exists is **OPEN** (PO-03).

## Consequences

- (+) No operating-system access from the database; each step is code that can be unit-tested and replayed; staged files are the audit evidence.
- (+) Freshness is a parameter, not a redesign, and costs almost nothing to raise (about 200 runs a day).
- (-) **Dependency on the web plan:** a runaway export could slow the web app (alert on plan CPU above 80 %); sharing means a plan-size change affects both.
- (-) **The 15 minutes is only as good as StockPilot's schedule.** If StockPilot cannot write more often, BR-04 stays unmet for `Shipped` and that is a decision for Lena Varga and Pieter Janssens, not a technical gap in this design.
- (-) **Cross-track OPEN DO-28 (review fix F-16), owner Lena Varga, with Pieter Janssens:** BR-04 belongs to BA-02 (see `business-case.md` section 4); the Azure design provides the exchange cadence only; end-to-end freshness also depends on the StockPilot write schedule (DO-02) and on the .NET track.
- (-) Contract unknowns (encoding, quoting of `;` in addresses, empty-file behaviour, file naming, archive rules) stay **OPEN** (RO-03, DA-20) until the golden file is agreed.
- (-) New dependency: the Antwerp firewall and SFTP server must support a second tunnel and key-based login (DO-01, DO-06).
