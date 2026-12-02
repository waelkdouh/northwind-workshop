# ADR-013: Add an `Exchange` project to the solution

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Owner (decides) | Ahmed Benali, IT Manager (with the team that modernizes Order Desk) |
| Sources | ES-13, ES-14, ES-18, ES-19, CS-02, BLK-09, ADR-004, ADR-005, OPN-02, OPN-12 |
| Blockers addressed | BLK-15, BLK-16 (where the replacement code lives) |
| Stories | US-AZ-035, US-AZ-037, US-AZ-038 |
| Related | ADR-004, ADR-005 |
| Status | Proposed |

**Y-statement.** In the context of a rule that the solution keeps one project each for `Core`, `Web` and `Tests` and adds a project only with a decision record (ES-13), facing exchange jobs (ADR-004) that run in an Azure Functions host and must target `net10.0` (ES-14) while `Core` is .NET Framework 4.8 in the old project format (CS-02), we decided to **add one project, `Northwind.OrderDesk.Exchange` (`net10.0`, SDK style, Azure Functions isolated worker), with no reference to `Core`, and put its tests in the existing `Tests` project**, to keep the exchange code separate from the web application and testable, accepting a small duplication of status constants and a parity test.

## Context

- A `net10.0` project cannot reference the .NET Framework 4.8 `Core` project in the old format; and a Functions host that targets `net10.0` should not depend on it (plan conflict 9).
- Azure Functions isolated worker can also target .NET Framework 4.8 (Microsoft Learn, 2026-11): that would allow referencing `Core`, but it would build new code on the runtime being retired and still needs a new SDK-style project.
- Existing tests are MSTest v1 inside Visual Studio (BLK-09); the new tests must run with `dotnet test` (ES-18).

## Options considered

| Option | Verdict |
|---|---|
| A. New `net10.0` project, self-contained, no `Core` reference | **Chosen.** |
| B. New Functions project on .NET Framework 4.8 referencing `Core` | Rejected: new code on the old runtime. Reconsider only if the exchange must reuse `Core` code before `Core` moves. |
| C. Put the jobs in `Web` (a hosted service) | Rejected: web app and job lifecycles differ; the web app runs once per instance on a different framework. |
| D. Scripts or SQL only (no project) | Rejected: untestable, keeps today's problem (BLK-09). |

## Decision

1. Add `src/Northwind.OrderDesk.Exchange/Northwind.OrderDesk.Exchange.csproj` (`net10.0`), added to `src/Northwind.OrderDesk.sln`. It contains the two functions, the file-contract reader and writer, the SFTP client wrapper and the SQL access (Microsoft.Data.SqlClient, Entra managed identity).
2. It has **no project reference** to `Core`. The allowed status steps (only 1 to 2 and 2 to 3) are duplicated as constants, and a **parity test** in the `Tests` project asserts they match `OrderStatusRules` (ES-19: no behaviour change).
3. Tests (file contract with golden files, idempotency, failure paths) are added to the existing `Tests` project, runnable with `dotnet test` (ES-18); the project is not created by this design stage.
4. When `Core` moves to `net10.0` (OPN-12), the duplication is removed by referencing `Core`; this decision is then revisited.

## Consequences

- (+) One more project, with a reason; the exchange is deployable and testable on its own.
- (-) Duplicated constants guarded by a parity test.
- (-) Depends on the .NET track for which team writes the project and when (OPN-02, **OPEN** DO-12): the Azure track owns the exchange jobs (PO-05).
- (-) **Audit-gap fix owner is OPEN (OPN-14, owner Ahmed Benali):** `US-NET-075` and `US-NET-076` (`docs/product/backlog-dotnet.md`) overlap this project's audit rows (ADR-005). The design does not wait; one side is marked superseded when the owner decides. The rejected-file event name `ExchangeFileRejected` used by the alert in `infra/azure/orderdesk/modules/alerts.bicep` is **OPEN**: confirm with the .NET track (owner Ahmed Benali).
