# ADR-019: Logging seam - `IErrorLogger` over `ILogger<T>`, Event Log removed, destination by configuration

| Field | Value |
|---|---|
| Date | 2026-12-06 |
| Track and release | `track-dotnet`, `dotnet-r1` (ES-30, ES-31) |
| Owner (decides) | Ahmed Benali, IT Manager |
| Sources | ES-16, ES-26, ES-19, NFR-01, CS-15, CS-22, ASM-604, RA-07, AC-06, AC-07, AC-13, ADR-008 |
| Release stories enabled | US-NET-013, US-NET-014, US-NET-015 |
| Relation to azure-track records | **Adopts** ADR-008 decision 4 (`ILogger` behind `IErrorLogger`). **Leaves to the azure track** ADR-008 decision 2 (Application Insights wiring). **Does not add** ADR-008 decision 4's "logging never throws" for the order save (AC-07) or decision 5's `/health` (AC-13): no approved story (OPEN-7). |
| Related | ADR-008, ADR-017, ADR-018, ADR-020 |
| Status | Proposed (nobody has approved this record; unattended run, `depth=quick`) |

**Y-statement.** In the context of an Order Desk whose only logger writes to the Windows Event Log, which does not exist on a hosted web platform, and that can fail after an order is saved (CS-15, BLK-03), facing the rule that applications log through `Microsoft.Extensions.Logging` (ES-16) and that tests, domain types and fakes keep their shape (ES-19, ASM-604), we decided to **keep the `IErrorLogger` interface as the seam, implement it over `ILogger<T>`, delete the Event Log logger and its package, choose destination and level by configuration only (console, level Information by default), and never put a token, a connection string or a request body into a log entry**, to let the Azure track attach Application Insights and a workspace without a code change, accepting two behaviours that no approved story covers (logger failure after a save, and a `/health` endpoint).

**In plain words (ES-01).** Errors are still written down, but to the place the hosting platform provides instead of a Windows log that will not exist. Where they go is a setting, not code.

## Context

- `EventLogErrorLogger` writes to the Event Log; the application creates it statically (`ServiceFactory`, `Global.asax`). `IErrorLogger` has two members and is used by `OrderService`. (source: research F1 row 6, CS-15)
- ADR-008 proposes `ILogger` with Application Insights behind `IErrorLogger`, a never-throwing logger after a committed order (so a saved order is not entered twice) and an anonymous `/health` that does not query the database in `tst`. (source: ADR-008 decisions 4 and 5, AC-06, AC-07, AC-13)
- The release stories cover the logger seam, unhandled web errors and destination by configuration. None covers AC-07 or AC-13 (research LB-08, LB-09). (source: US-NET-013, US-NET-014, US-NET-015)
- Today `OrderService` logs an error if saving fails and an information line (order number, user, channel) after a successful save. The information line is **outside** the save's try block, so an exception from a logger there would surface after the order is saved. (source: `OrderService.cs`, lines 118 to 124)

## Options considered

| Option | Verdict |
|---|---|
| A. Keep `IErrorLogger`, implement `LoggingErrorLogger` over `ILogger<T>` | **Chosen.** No change to domain types, fakes or tests (ASM-604). |
| B. Replace `IErrorLogger` with `ILogger<T>` in `Core` | Rejected: edits `OrderService` and every fake; needs its own record (ASM-604). |
| C. Add Application Insights packages in code now | Rejected for r1: the workspace and connection string belong to the Azure track (ADR-008); the host logging configuration can add it later. |
| D. Keep the Event Log behind a platform check | Rejected: ES-16 says do not write to the Windows Event Log. |

## Decision

1. **Seam kept, implementation replaced.** `IErrorLogger` is unchanged. `LoggingErrorLogger` writes through `ILogger<LoggingErrorLogger>` (`LogError(exception, "{Message}", message)` and `LogInformation`). `EventLogErrorLogger` and the Event Log package are deleted (ES-16). (source: ES-16, ASM-604, US-NET-013)
2. **Destination and level by configuration (US-NET-015).** The host's default console provider is used; `appsettings.json` sets `Logging:LogLevel:Default` to `Information`, `Microsoft.AspNetCore` and `Microsoft.AspNetCore.Authentication` and `Microsoft.IdentityModel` to `Warning`. Another destination (for example Application Insights) is added by the Azure track through configuration or a provider, not by editing application code. (source: US-NET-015, ES-26)
3. **Unhandled web errors (US-NET-014).** `UseExceptionHandler("/Home/Error")` plus an `IExceptionHandler` that writes one entry through `IErrorLogger` and swallows a failure of the logger itself; the framework's own duplicate entry is silenced so exactly one Error entry is written (tested). The error page shows a generic text and a request reference, never exception detail outside Development. (source: US-NET-014)
4. **No secrets in logs.** The logger adapter logs only the message it is given; callers never pass a token or connection string; the SQL classes do not log; `IdentityModelEventSource.ShowPII` is set to `false`; a test asserts the error entry has no request body, token, `Data Source` or `Initial Catalog`. (source: NFR-05, ES-17, US-NET-011 AC3)
5. **Not added (OPEN-7).** (a) AC-07: the information line after a successful save is **not** guarded; with `ILogger` an exception there is unlikely but possible. (b) AC-13 and ADR-008 decision 5: **no `/health` endpoint** exists; while it does not, the platform health check and availability test cannot target it. Behaviour is the same as today (ES-19). (source: AC-07, AC-13, ES-19)

## Consequences

- (+) The same code logs to a console on a laptop and, by configuration, to a workspace on Azure; no Windows dependency (ES-16, ES-26).
- (+) Tests and fakes (`RecordingLogger`) are untouched; a new test fake captures `ILogger<T>`.
- (-) **OPEN-7 (owner Ahmed Benali, with the azure track):** decide whether AC-07 (a logging failure must never fail a saved order) and AC-13 (`/health`, no database query in `tst`, ADR-008 decision 5) become stories. Both are in the azure track's hand-off list and have no `dotnet-r1` story. Until then ADR-008's availability test and health check have no `/health` endpoint to call (ADR-008 decision 6 names a stand-in on the sign-in redirect). **Difference recorded; the azure track is not contradicted, the dependency is open.**
- (-) The information line carries the signed-in name (existing behaviour, NFR-08). It goes to whatever destination is configured; a destination with long retention would keep personal data. **OPEN (owner Lena Varga, with Ahmed Benali):** confirm the retention of the chosen destination (ADR-008 decision 1 proposes 30 days).
- (-) Application Insights wiring, sampling and the connection string are **not** done here (ADR-008 decision 2, owner Ahmed Benali).
- (-) The console provider's output reaches a workspace only if the platform collects it; not verified (no Azure here).
