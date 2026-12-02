# ADR-008: Observability - one Log Analytics workspace per environment, Application Insights, business-hours alerts, health endpoint

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Owner (decides) | Ahmed Benali, IT Manager |
| Sources | ES-16, ES-26, NFR-01, CS-15, CS-21, CS-22, C-04, ASM-301, ASM-505, ASM-515, RA-07, OPN-302 |
| Blockers addressed | BLK-03, BLK-11 |
| Stories | US-AZ-018, US-AZ-019, US-AZ-020, US-AZ-039, US-AZ-055, US-AZ-056, US-AZ-057, US-AZ-060 |
| Related | ADR-001, ADR-004, ADR-009, ADR-010 |
| Status | Proposed |

**Y-statement.** In the context of replacing ping checks and a weekly look at the Windows Event Log (CS-22) with monitoring that proves 99.5 % availability from 06:00 to 20:00 CET, Monday to Saturday (NFR-01), facing a logger that cannot work on App Service and can break a saved order (BLK-03), we decided on **one Log Analytics workspace and one workspace-based Application Insights resource per environment, diagnostics from every resource, an availability test on an anonymous `/health` endpoint, and alerts that notify only inside the business-hours window**, to meet ES-26, accepting a monthly ingestion cost that is not in any source and is therefore an assumption.

## Decision

1. **Workspace** `log-nw-orderdesk-<env>-frc`, pay-as-you-go (per GB), retention **30 days** (ASM-515 stand-in, parameter), a **daily cap** as a cost lever (prd 2 GB a day, tst 0.5 GB a day, parameters; a cap can lose logs, so an alert fires at 80 % of it). **ASSUMPTION DA-14 (owner Ahmed Benali; for ASM-301 in the cost model):** ingestion, in GB a month, low / base / high: prd 5 / 10 / 30, tst 1 / 3 / 8.
2. **Application Insights** `appi-nw-orderdesk-<env>-frc`, workspace-based, for the web app and the Function app. The connection string is treated as **not a secret** (**ASSUMPTION DA-13**, owner Ahmed Benali: it identifies the resource, it is not a password; Entra-authenticated ingestion can be added later). Telemetry goes to the public ingestion endpoint; no Azure Monitor Private Link Scope in r1 (ES-25 names database, storage and Key Vault only; a scope would add cost).
3. **Diagnostics from every resource** go to that workspace (ES-26): per-resource categories are in LLD section 12.
4. **Application logging:** `ILogger` with Application Insights replaces `EventLogErrorLogger` behind `IErrorLogger` (hand-off change 4). **Logging after a committed order must never throw** (change 5, RA-07): otherwise a saved order can look failed and be entered twice (BLK-03).
5. **Health:** an anonymous `/health` action returns 200 and no data; it is the only path excluded from sign-in (ADR-007). **Reconciled 2026-12-01 (cost):** in **`tst` it must NOT query the database**. The App Service health probe and the availability test call `/health` every few minutes; a database call would keep the serverless `tst` database awake and it would never auto-pause, which moves its cost from EUR 83.23 to EUR 303.79 a month (`docs/migration/cost-estimate.md` line T02, D11, CE-O4). In `prd` (provisioned, never paused) a light database check is allowed. Proposed switch: an app setting `Health__CheckDatabase` (`false` in `tst`, `true` in `prd`; **ASSUMPTION**, name is a proposal, not yet in the Bicep). **Application requirement for the .NET track (hand-off change 10, BLK-11): OPEN, owner Ahmed Benali.** Until the code exists the availability test targets the sign-in redirect (**ASSUMPTION**: a 302 to the identity provider counts as "up" for a stand-in test).
6. **Availability test** (standard web test, 5-minute frequency, three locations in Europe) on `https://<host>/health`.
7. **Alerts (rules in LLD section 12):** availability, server errors, plan CPU, SQL CPU and storage, VPN tunnel down, Key Vault failures, exchange failures and **no success event within 60 minutes** (ASM-505). An **alert processing rule** suppresses availability and performance notifications outside **Monday to Saturday 06:00 to 20:00 CET** (time zone `Romance Standard Time`); exchange, VPN and security alerts are **not** suppressed.
8. **Budget alerts** at 50 %, 80 % and 100 % of the budget (ASM-516; US-AZ-060) with a budget per environment; the C-04 split between `prd` and `tst` is the cost model's output (US-AZ-021).
9. **Audit data is not stored in logs.** The 7-year audit trail is the `OrderAudit` table (ADR-010); Log Analytics keeps 30 days.

## Consequences

- (+) Failures are visible within minutes; the exchange has a heartbeat; the availability figure for NFR-01 comes from one source (US-AZ-056).
- (-) **Budget risk:** ingestion volume is unknown (ASM-301); SQL auditing and App Service HTTP logs can dominate. Levers: category selection, the daily cap, sampling.
- (-) The measurement period for NFR-01 (week, month, year) and whether planned maintenance counts is **OPEN** (OPN-302, owner Ahmed Benali).
- (-) Alert recipients and on-call are **OPEN** (DO-18, owner Ahmed Benali); the action group `ag-nw-orderdesk-<env>-frc` starts with e-mail only.
