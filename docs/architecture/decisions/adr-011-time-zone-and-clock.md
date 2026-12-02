# ADR-011: Time zone and clock handling

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Owner (decides) | Ahmed Benali, IT Manager |
| Sources | NFR-08, BR-13, CS-10, CS-21, ASM-308, ASM-510, RA-05, RO-13, `OrderService.cs:18,100`, `OrdersController.cs:29`, `SqlOrderDeskStore.cs:244,281`, `001-schema.sql:39`, `003-stockpilot-exchange.sql:11,19,41` |
| Blockers addressed | BLK-06 |
| Stories | US-AZ-031, US-AZ-036 |
| Related | ADR-002, ADR-004, ADR-005 |
| Status | Proposed |

**Y-statement.** In the context of an application and a database that today use the Lyon server clock (local time, with `GETDATE()` for most columns and `GETUTCDATE()` for audit rows), facing Azure hosts and Azure SQL Database that run on UTC (RA-05), we decided to **keep Lyon (Central European) local time for the columns that hold local time today, set the web and function hosts to `Romance Standard Time`, and never let the database pick the time of a local-time column**, to avoid a one- or two-hour jump in order dates at cut-over, accepting that UTC stays the format only for the audit `ChangedAt` column as today.

## Context

- `OrderDate` is `DATETIME` without a time zone and comes from `DateTime.Now` (`OrderService.cs:18, 100`); the 24-month filter uses `DateTime.Today` (`OrdersController.cs:29`); "price valid today" uses `GETDATE()` (`SqlOrderDeskStore.cs:244`); `OrderAudit.ChangedAt` uses `GETUTCDATE()` (`SqlOrderDeskStore.cs:281`). Local and UTC already mix.
- **ASSUMPTION (RA-05, ASM-510):** Azure App Service and Azure SQL Database default to UTC. The time zone of `NWWEB01` and `NWSQL01` is **OPEN** (RO-13, ASM-308: "02:00" is read as Central European time).
- The exchange moves out of the database (ADR-004), so `003`'s `GETDATE()` calls disappear.

## Options considered

| Option | Verdict |
|---|---|
| A. Keep local (Lyon) time for existing local columns; pass the time from the application; set `WEBSITE_TIME_ZONE` | **Chosen.** No history conversion; no jump at cut-over. |
| B. Move everything to UTC with a one-off conversion of history | Cleaner long term, but converts 7 years of audit-relevant order dates and is a .NET-track decision; not for the move. |
| C. SQL Managed Instance with the instance time zone set | Rejected for this reason alone (ADR-002), but it is one of its switch criteria. |

## Decision

1. **Hosts:** `WEBSITE_TIME_ZONE=Romance Standard Time` (the Windows zone for Paris, Brussels and Copenhagen, which follows Central European time) on the web app and the Function app. This also makes the exchange timers run at Paris local time and gives the cut-over a "02:00 CET" that stays 02:00 on clock-change nights (US-AZ-036).
2. **Database:** the application and the exchange **pass the date and time as parameters** (`SYSUTCDATETIME()` converted to local time in code, or `DateTime.Now` on the host) for local-time columns (`OrderDate`, `ExportedToStockPilot`); no `GETDATE()` in new SQL. Audit `ChangedAt` stays UTC.
3. **Hand-off to the .NET track (change 8):** one rule for local versus UTC; replace `GETDATE()` in `SqlOrderDeskStore.cs:244`.
4. **Clock-change nights:** intraday polling is not affected. In nightly parity mode `0 0 2 * * *` does not occur on the spring-forward night at 02:00 local (the hour is skipped): the behaviour is tested in US-AZ-036 (**ASSUMPTION DA-15**, owner Ahmed Benali: the timer fires at the next valid time; not verified). The cut-over avoids Sunday 28 March 2027 (plan section 2).
5. **Check before the copy:** a `tst` check that the first order created in Azure carries a timestamp consistent with the last order from Lyon (US-AZ-031).

## Consequences

- (+) No change to history; users see the same dates; the 02:00 batch keeps its meaning.
- (-) Local time is ambiguous for one hour a year (clock back); acceptable for order dates, which are not used for ordering of events (audit uses UTC).
- (-) Relies on a code change in the .NET track (change 8) to stop using the database clock: **OPEN** dependency (DO-12).
