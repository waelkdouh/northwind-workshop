# Order Desk application changes for Azure: a numbered hand-off list

| Field | Value |
|---|---|
| Release | `azure-r1` (tag `product/azure-r1`), track `track-azure` (BA-01) |
| Date and depth | 2026-12-01, `depth=quick` |
| For | Whichever team modernizes Order Desk: `track-dotnet` or the Azure track itself (**OPEN**, OPN-02, owner Ahmed Benali) |
| What this is | A **hand-off list**. Nothing in `src/` or `database/` is changed by this release. The release does not wait for the team (ES-31). |
| Chosen platform | Azure App Service for **Windows**, one instance, runtime as a parameter: `.NET Framework 4.8` first, `net10.0` later (ADR-001). The StockPilot exchange runs as an Azure Functions app (`net10.0`) on the same plan (ADR-004). |
| Reads with | `docs/migration/migration-plan.md`, `docs/architecture/decisions/adr-001..016.md`, `docs/architecture/low-level-design.md` (section 17 "Reconciliation 2026-12-01"), `docs/migration/cost-estimate.md` |
| Revision 3 | 2026-12-01, after review (`reviews/2026-12-01/azure-r1-review.md`): F-14 (table-level grants in AC-24, AC-05 aligned), F-31 (AC-08 Learn link verified), F-18 (crosswalk from the Squad Lead's plan, section 5). No AC was renumbered. |
| Revision | 2026-12-01, second pass: aligned with the architect's reconciliation and the cost estimate. AC numbering is stable: AC-13, AC-17 and AC-18 were changed; **AC-24 to AC-26 were appended**; nothing was renumbered. |
| Status | **Proposed.** Sizes are assumptions (section 3). Which build goes live is **OPEN** (OPN-12). |

(source: ES-02, ES-11, ES-31, ADR-001, OPN-02, OPN-12)

Plain-word key (ES-01): **seam** = the exact place in the code or scripts where the change is made. **Managed identity** = an identity Azure gives to an application so it can reach a service without a password. **Entra ID** = Microsoft's cloud sign-in service. **UPN** = user principal name, such as `jsmith@northwind.example`. **BLK-nn** = a blocker in the research file. **AC-nn** = an application change in this list. Anything not in `knowledge-docs` is **ASSUMPTION:** (ES-03); open questions are **OPEN:** (ES-04).

---

## 1. Rules for every change

These come from the engineering standards and apply to every item below. (source: ES-13 to ES-19)

1. **One solution, three projects** (`Core`, `Web`, `Tests`) in `src/Northwind.OrderDesk.sln`. The only new project is `Northwind.OrderDesk.Exchange` (decision record ADR-013). (ES-13)
2. **Modernize in place.** Keep namespaces, domain types and behaviour. Change them only with a decision record. (ES-19)
3. **Pricing does not change.** Do not edit `PricingService.cs`. Do not weaken any assertion in `PricingServiceTests.cs` (15 tests). All 28 existing tests must still pass after every item (15 in `PricingServiceTests.cs`, 9 in `OrderServiceTests.cs`, 4 in `OrderStatusRulesTests.cs`). A test may be adapted to a new framework, but its assertions stay. (ES-18, CS-20)
4. **No secret** in code or configuration files. Managed identity in Azure; environment variables or user secrets on a developer machine. (ES-17, NFR-05)
5. **Settings** through `Microsoft.Extensions.Configuration` and the options pattern in modernized code; no `ConfigurationManager` calls (ES-15). **Logging** through `ILogger<T>`; no Windows Event Log (ES-16).
6. **Tests run with** `dotnet test src/Northwind.OrderDesk.sln` on Windows, macOS and Linux (ES-18). This is reachable only at the end of the list (AC-21 and AC-22), because the old `Web` project cannot be built outside Windows.
7. **Write the test first** for every seam that has no test today (BLK-09).

### Where the chosen platform differs from the ES-14 target

ES-14 asks for SDK-style projects on `net10.0`. The chosen first platform runs **.NET Framework 4.8** on Windows App Service (ADR-001, ASM-501). So each item says two things:

- **Minimum to run:** the smallest change that lets the existing 4.8 build work on Windows App Service.
- **ES-14 modernization:** what the same item looks like on `net10.0`, SDK-style, options pattern and `ILogger<T>`.

**Can the 4.8 build run unmodified on Windows App Service?** **No.** Four things in the code each need a change: sign-in (BLK-01), the database connection (BLK-02), the logger (BLK-03) and the invoice reader (BLK-04). **ASSUMPTION** (RA-01, owner Ahmed Benali): the platform runs ASP.NET MVC 5 on 4.8 on one instance, and its application settings and connection strings override `Web.config` without code changes. Which build is cut over (4.8 or `net10.0`) and who writes the changes are **OPEN** (OPN-02, OPN-12). (source: research section 1, ADR-001)

---

## 2. The list at a glance, in the order to follow

Sizes are **ASSUMPTION** (owner Ahmed Benali with the team that takes the work): **S** = 2 person-days or less, **M** = 3 to 8, **L** = more than 8. "4.8 unmodified?" answers: can the existing 4.8 build do this on Windows App Service with no code change?

| AC | Title | BLK | 4.8 unmodified? | Needed to run in Azure? | Depends on | Size | Paired story |
|---|---|---|---|---|---|---|---|
| **Wave 1: safety net and build (no behaviour change)** | | | | | | | |
| AC-01 | Pin behaviour with tests before any change | BLK-09 | n/a (tests only) | Yes (safety net) | none | M | US-NET-003, US-NET-004 (no PAIR key) |
| AC-02 | Build and package on a Windows build agent | BLK-08 | n/a (pipeline) | Yes | none | M | PAIR-06 |
| AC-03 | Per-environment settings; no host names in code | BLK-10, BLK-14 | Config only | Yes | none | S | PAIR-02 |
| AC-04 | Production hardening: debug off, secure cookies | BLK-12 | Config plus one line | Yes | none | S | none |
| **Wave 2: minimum to run on Windows App Service (4.8)** | | | | | | | |
| AC-05 | Database connection with a managed identity | BLK-02 | **No** | Yes | AC-01, AC-03 | S | PAIR-02 |
| AC-06 | Logging through `ILogger` and Application Insights | BLK-03 | **No** | Yes | AC-01 | M | PAIR-03 |
| AC-07 | A logging failure must never fail a saved order | BLK-03 | **No** | Yes | AC-06 | S | PAIR-03 |
| AC-08 | Sign in with Entra ID and store the audit "who" | BLK-01 | **No** | Yes | AC-01 | M | PAIR-01 |
| AC-09 | Restrict who may change an order's status | BLK-07 | No (not needed to run) | Before wider use | AC-08 | S | none (gap) |
| AC-10 | Read invoices from Blob Storage | BLK-04 | **No** | Yes | AC-01, AC-03 | M | PAIR-04 |
| AC-11 | One rule for local time and UTC | BLK-06 | Config only to run | Config: yes | AC-01 | S (config) + M (code) | OPN-505, OPN-601 (US-NET-022 proposed) |
| AC-12 | Set the culture for amounts and dates | BLK-13 | Config only | Recommended | none | S | none |
| AC-13 | Add an anonymous health endpoint (no database query in `tst`) | BLK-11 | No (needed for the health check) | Yes (for monitoring) | AC-06 | S | none |
| AC-14 | Keep the draft order out of process memory | BLK-05 | Yes (one instance) | No; before any second instance | AC-01, AC-08 | M | PAIR-07 |
| **Wave 3: the StockPilot exchange (new code, build-independent)** | | | | | | | |
| AC-15 | Create the Exchange project and its foundations | BLK-15 to 18, 21 | n/a (new code) | Yes | AC-01 | L | PAIR-09 |
| AC-16 | Export job: orders to StockPilot | BLK-15, 17, 18, 19 | n/a | Yes | AC-15 | M | PAIR-09 |
| AC-17 | Import job: shipments from StockPilot | BLK-16, 19 | n/a | Yes | AC-15 | M | PAIR-09 |
| AC-18 | Schedules, clock-change nights and cut-over parity mode | BLK-17, 20 | n/a | Yes | AC-16, AC-17 | S | PAIR-09 |
| AC-19 | Retire the old SQL procedures, job and task | BLK-15 to 17, 20 | n/a | After the cut-over | AC-18 and two clean Azure nights | S | PAIR-09, PAIR-08 |
| **Wave 4: modernize to the ES-14 target (`net10.0`)** | | | | | | | |
| AC-20 | Move `Core` to SDK-style `net10.0` | CS-17, CS-18 | n/a | No | AC-05, AC-06, AC-10, AC-11 | M | US-NET-001, US-NET-010 |
| AC-21 | Move `Tests` to `net10.0`; `dotnet test` on all systems | BLK-09 | n/a | No | AC-20 (full command after AC-22) | M | US-NET-003, US-NET-004 |
| AC-22 | Port `Web` to ASP.NET Core MVC in place | BLK-01 to 03, 05, 08, 11, 12 | n/a | No | AC-20, AC-21, AC-08, AC-14 | L | US-NET-007 to US-NET-009 |
| AC-23 | Switch the pipeline and the `webRuntime` to `net10.0` | BLK-08 | n/a | No | AC-22, AC-02 | S | PAIR-06 (US-NET-005, US-NET-006) |
| **Wave 5: database scripts for the cut-over (appended 2026-12-01, Azure track)** | | | | | | | |
| AC-24 | Post-copy database scripts: `ExchangeFile` create and seed (X1 to X3), identity map, contained users, compatibility level, sequence restart | BLK-19, BLK-22, BLK-01 | n/a (SQL scripts) | Yes (cut-over) | AC-15, AC-08 | M | PAIR-09, PAIR-08 |
| AC-25 | Carry-back script for rollback B (keeps order numbers) | BLK-22 | n/a (SQL script) | Yes (cut-over safety) | AC-24 | S | none |
| AC-26 | Validation and reconciliation scripts (checks V1 to V9, invoice year check) | BLK-04, BLK-22 | n/a (SQL and shell scripts) | Yes (cut-over) | AC-10 | M | PAIR-04, PAIR-08 |

**Totals (ASSUMPTION):** Waves 1 and 2 (AC-01 to AC-13) about **25 to 45 person-days**; this is the minimum set the cut-over needs. Wave 3 about 25 to 40; Wave 4 about 30 to 50 depending on the web port; Wave 5 (AC-24 to AC-26) about 6 to 14. The owner of the estimate is Ahmed Benali.

**How a team can follow it.** Do Wave 1 first, in parallel. Then do Wave 2 in parallel by area: (a) AC-05; (b) AC-06, then AC-07, then AC-13; (c) AC-08, then AC-09; (d) AC-10; (e) AC-11, AC-12. In parallel, a second person or pair starts Wave 3 (AC-15, then AC-16 and AC-17 together, then AC-18). Wave 2 and the exchange jobs must be ready for Rehearsal 2 on **25 April 2027** (**ASSUMPTION**, migration plan section 3.2); Waves 1 and 2 must be done by **31 March 2027** or the r3 go-ahead is at risk (migration plan R-01). Wave 5 (AC-24 to AC-26) must be ready, and run in `tst`, for **Rehearsal 1 on 11 April 2027** (**ASSUMPTION**); AC-24 needs the table shape from AC-15. AC-19 happens after the cut-over. Wave 4 can run beside everything else; if it is not finished, the 4.8 build is cut over (OPN-12).

**Schema rule:** the only database additions made in the cut-over window are `dbo.ExchangeFile` (created and seeded in steps X1 to X3 of LLD section 7) and `dbo.AuditIdentityMap` (ADR-004, ADR-007, DA-22). Any other schema change (for example a table for drafts in AC-14) ships after the hold week, not in the window. (source: migration plan sections 4.5, 7.5)

---

## 3. The changes

Line numbers were opened and checked on 2026-12-01 against the files as they are on disk. Paths are under `src/Northwind.OrderDesk.*` unless they start with `database/`. Abbreviations: `Web` = `Northwind.OrderDesk.Web`, `Core` = `Northwind.OrderDesk.Core`, `Tests` = `Northwind.OrderDesk.Tests`.

### Wave 1: safety net and build

#### AC-01 Pin behaviour with tests before any change

- **Why:** The four areas that must change (sign-in, database, logger, invoices) have **no automated test** today. 28 tests exist and none touches `SqlOrderDeskStore`, `InvoiceStore`, `EventLogErrorLogger` or a controller. Without a safety net, the Azure changes are a risk to pricing and orders. (source: BLK-09, CS-18, CS-20, ES-18)
- **Seams:** `Tests/Northwind.OrderDesk.Tests.csproj:41-45` (MSTest v1 taken from the Visual Studio install, `HintPath` at `:43`), `:14` (test project type), `:61` (imports `Microsoft.TestTools.targets`); `Tests/Fakes/InMemoryOrderDesk.cs:12` and `Tests/Fakes/RecordingLogger.cs:7` (the fakes); `Tests/OrderServiceTests.cs:120` (`SubmitLogsAndRethrowsWhenSavingFails`, the only logging test); `Tests/OrderServiceTests.cs:83` and `:148` (user names in the old `NORTHWIND\` form).
- **Target behaviour (neutral):** Before any other item, add tests that **describe today's behaviour** and pass on the current code. Do not change `src/` code in this item. Add: (a) a guard test for `PricingService` with fixed baskets (a Gold and a Standard customer, volume-discount edges, a negotiated price, a rounding case); (b) service tests for `OrderService.Submit` when the logger throws after the save (expected to **fail** today: it documents BLK-03 and is fixed in AC-07); (c) store tests against a real database created from `database/001-schema.sql` and `002-sample-data.sql` (read an order, save an order with lines and audit row, change status, next order number, price agreement lookup); (d) invoice path tests for `InvoiceStore.GetInvoicePath`; (e) a controller test for `Draft` and `ChangeStatus` with a fake service. **On the chosen platform:** the tests run on a Windows build agent with Visual Studio (**ASSUMPTION** RA-09, owner Ahmed Benali).
- **How to test:** all 28 existing tests plus the new ones pass; the one new "logger throws after save" test is marked as a known failure until AC-07. Run the store tests against a throw-away database (Windows: LocalDB, **ASSUMPTION**; later `net10.0` builds can use a SQL Server container on Linux agents).
- **4.8 on Windows App Service:** not applicable (tests only).
- **Minimum to run vs ES-14:** same tests; at ES-14 they move with AC-21 and keep their assertions.
- **Depends on:** none. **Blocks:** every later item.
- **Effort:** M (**ASSUMPTION**, owner Ahmed Benali). **Paired:** US-NET-003 and US-NET-004 (`dotnet-r1`) cover the move and the pricing guard; no PAIR key.

#### AC-02 Build and package on a Windows build agent

- **Why:** There is no build or deployment automation. A developer publishes from Visual Studio and an administrator copies files. The old project format needs Visual Studio components to build. (source: BLK-08, CS-19, CS-02)
- **Seams:** `Web/Northwind.OrderDesk.Web.csproj:11` (web project type), `:16` (`v4.8`), `:45-73` (`HintPath` entries into `..\packages\`, so a package restore is needed), `:116` (imports `Microsoft.WebApplication.targets` from the Visual Studio path); `Core/Northwind.OrderDesk.Core.csproj:2` (`ToolsVersion="15.0"`), `:12` (`v4.8`); `Web/packages.config:3-6`; `.github/` holds only `copilot-instructions.md`, so no pipeline file exists. (`tools/ready.ps1` and `tools/ready.sh` are workshop readiness checks, not build scripts.)
- **Target behaviour (neutral):** On every change: restore, build, run all tests, produce **one named web artefact**, do not deploy from a developer machine. Deploy only through the pipeline identity (OpenID Connect, no stored secret, ADR-015) and only in the Sunday window (ADR-001 point 5, ADR-009). **On the chosen platform (4.8):** a Windows agent with Visual Studio Build Tools; steps: NuGet restore, MSBuild publish to a folder, zip as `orderdesk-web.zip` (stand-in name, **OPEN** OPN-506), run tests, then hand the zip to the deploy stage. The App Service runs from the package (`WEBSITE_RUN_FROM_PACKAGE=1`, LLD section 10).
- **How to test:** a clean checkout builds on a fresh agent; the zip deploys to `tst`; the site answers `/health` after AC-13; the build fails when a test fails.
- **4.8 on Windows App Service:** the pipeline is needed in either case.
- **Minimum to run vs ES-14:** minimum = Windows agent with MSBuild. ES-14 = `dotnet build` and `dotnet test src/Northwind.OrderDesk.sln` on Linux, macOS and Windows agents (done in AC-23). Pipeline platform (GitHub Actions or Azure DevOps) is **OPEN** (DO-15).
- **Depends on:** none (AC-01 improves it). **Effort:** M (**ASSUMPTION**, owner Ahmed Benali). **Paired:** PAIR-06 (US-NET-005, US-NET-006; Azure side US-AZ-024, US-AZ-025).

#### AC-03 Per-environment settings; no host names in code

- **Why:** Three on-premises host names are fixed in `Web.config`, and there are no per-environment files. Azure names come from settings (`tst`, `prd`, ES-23). (source: BLK-10, CS-13, CS-14, ES-15, ES-23)
- **Seams:** `Web/Web.config:4` (server `NWSQL01`), `:11` (`InvoiceSharePath` = `\\NWFS01\invoices`), `:12` (`OrderHistoryMonths`), `:13-15` (`SmtpHost`, `SmtpPort`, `OrderConfirmationFrom`), `:36-42` (`system.net/mailSettings`, host `smtp.northwind.local`); the three places that read settings: `Core/Data/SqlOrderDeskStore.cs:20`, `Core/Invoices/InvoiceStore.cs:17`, `Web/Controllers/OrdersController.cs:24` (`Core.csproj:35` references `System.Configuration`). There is no `Web.Debug.config` or `Web.Release.config` in `Web/`. (Note: `ConfigurationManager` is read in **three** places, not "throughout the code" as CS-17 says.)
- **Target behaviour (neutral):** No server, share, storage or mail host name in source. Every environment-dependent value comes from outside the code: connection string, `Invoices__BlobEndpoint`, `Invoices__Container`, `OrderHistoryMonths`. The setting **names** are proposals (LLD section 10, **ASSUMPTION** owner Ahmed Benali). **On the chosen platform:** App Service application settings and connection strings override `Web.config` values with no code change (**ASSUMPTION** RA-01), so for the 4.8 build this item can be **configuration only**: remove the on-premises defaults from the checked-in file and keep only neutral placeholders. The SMTP settings are **kept until OPN-16 and RO-06 are answered** (no code sends mail today, BLK-14); then they are removed.
- **How to test:** start the app with no on-premises name set and confirm it fails with a clear message, not a default to `NWSQL01`; a test asserts no checked-in file contains `NWSQL01`, `NWFS01` or `smtp.northwind.local`.
- **4.8 on Windows App Service:** **unmodified code works** (settings override). Only the file content changes.
- **Minimum to run vs ES-14:** minimum = placeholders plus App Service settings. ES-14 (ES-15) = `appsettings.json`, environment variables and the options pattern (AC-20).
- **Depends on:** none. **Blocks:** AC-05, AC-10. **Effort:** S. **Paired:** PAIR-02 (US-NET-010 to US-NET-012; Azure side US-AZ-014).

#### AC-04 Production hardening: debug off, secure cookies

- **Why:** `Web.config` turns debug on and sets no cookie or HTTPS protections. App Service is HTTPS-only with TLS 1.2 or later (ASM-501), but the application should still not run in debug mode or send cookies over plain HTTP. (source: BLK-12, ES-17, NFR-05)
- **Seams:** `Web/Web.config:18` (`<compilation debug="true" ...>`), `:24` (`sessionState` with no cookie settings), `:25` (`customErrors mode="RemoteOnly"`), no `httpCookies` element anywhere in the file; `Web/Global.asax.cs:11-15` (`Application_Start`); `Web/Views/Shared/Error.cshtml` (the error page).
- **Target behaviour (neutral):** No debug code in production. Session and sign-in cookies are marked secure and HTTP-only. The anti-forgery cookie is sent only over HTTPS. Error details are never shown to remote users. **On the chosen platform (4.8):** set `debug="false"` for the deployed build (a release transform or the pipeline), add `<httpCookies httpOnlyCookies="true" requireSSL="true" />` under `system.web`, and set `AntiForgeryConfig.RequireSsl = true` in `Application_Start` (one line, `Global.asax.cs:11-15`). Keep `customErrors` on for remote users.
- **How to test:** in `tst`, response headers show `Secure` and `HttpOnly` on cookies; a forced error shows the friendly page; the deployed `Web.config` has `debug="false"`.
- **4.8 on Windows App Service:** config plus one line.
- **Minimum to run vs ES-14:** minimum as above. ES-14 = cookie policy and HSTS in ASP.NET Core startup (AC-22).
- **Depends on:** none. **Effort:** S. **Paired:** none.

### Wave 2: minimum to run on Windows App Service

#### AC-05 Database connection with a managed identity

- **Why:** The connection string uses `Integrated Security=SSPI` and the server `NWSQL01`. Azure SQL Database is Entra-only and password-free (ADR-002, ADR-007, ADR-016). The built-in .NET Framework SQL provider is **assumed** not to support `Authentication=Active Directory Managed Identity`; `Microsoft.Data.SqlClient` 2.1 or later does (Microsoft Learn). (source: BLK-02, CS-13, NFR-05, ES-17, ES-25, RA-04)
- **Seams:** `Web/Web.config:4` (the connection string, provider `System.Data.SqlClient`); `Core/Data/SqlOrderDeskStore.cs:3` (`using System.Configuration`), `:5` (`using System.Data.SqlClient`), `:18-27` (constructor reads connection string `OrderDesk`), `:266-271` (`Open()`, the **only** place a connection is opened), `:273-276` (`Command`); `Core/Northwind.OrderDesk.Core.csproj:35,37` (framework references); `Web/packages.config:3-6` (no data provider package today).
- **Target behaviour (neutral):** The application connects to the database with its own identity and **no password in any file or setting**. The connection string holds only server name, database name, authentication mode and the identity's client id (not a secret). The change stays inside `SqlOrderDeskStore` (one class, one `Open()`); no query changes. **On the chosen platform:** add the `Microsoft.Data.SqlClient` package; change the `using` and the types in `SqlOrderDeskStore.cs`; set the connection string in App Service as `Server=tcp:sql-nw-orderdesk-<env>-frc.database.windows.net,1433;Initial Catalog=NorthwindOrders;Authentication=Active Directory Managed Identity;User Id=<client id of the web identity>;Encrypt=True` (LLD section 10, ADR-016 point 7). The database user for the identity is created by a post-deployment script (ADR-002, LLD section 11); the web identity gets **table-level grants only** (the list in AC-24), **not** `db_datareader`, `db_datawriter` or `db_owner`.
- **How to test:** unit test that the configured connection string contains no `Password`; integration test in `tst` that the app reads an order through the managed identity; a test that a connection with a wrong client id fails closed; run the AC-01 store tests again, unchanged. Check that `NEXT VALUE FOR dbo.OrderNumberSequence` works under the least-privilege user (`SqlOrderDeskStore.cs:201`).
- **4.8 on Windows App Service:** **No**, a package and type change is needed. **ASSUMPTION:** `Microsoft.Data.SqlClient` runs on .NET Framework 4.8 (platform knowledge; owner Ahmed Benali; proven in `tst`).
- **Minimum to run vs ES-14:** minimum = provider swap plus connection string. ES-14 = the connection string and the identity client id come through `IOptions<...>` (AC-20, ES-15).
- **Depends on:** AC-01, AC-03. **Effort:** S. **Paired:** PAIR-02 (US-NET-010, US-NET-011; Azure side US-AZ-014, US-AZ-053).

#### AC-06 Logging through `ILogger` and Application Insights

- **Why:** Errors and events go to the Windows Event Log. A Windows App Service app has no usable Event Log and an administrator must register the source (**ASSUMPTION** RA-02). Standards ask for `ILogger<T>` and Application Insights. (source: BLK-03, CS-15, CS-22, ES-16, ES-26)
- **Seams:** `Core/Logging/EventLogErrorLogger.cs:8` (comment: source created by an installation script that is **not in the repository**), `:12` (`Source`), `:17` (`EventLog.WriteEntry` for errors), `:22` (for information); `Core/Logging/IErrorLogger.cs:5-9` (the interface, one implementation); `Web/Infrastructure/ServiceFactory.cs:14` (creates the logger once), `:16-19` (`Logger` property), `:28` (passes it to `OrderService`); `Web/Global.asax.cs:17-24` (`Application_Error`), `:22` (the log call); `Core/Northwind.OrderDesk.Core.csproj:53` (compile entry).
- **Target behaviour (neutral):** Application and unhandled errors go to the central log with level, message and exception; nothing writes to the Event Log; no log text contains secrets or customer data beyond the order number. Keep `IErrorLogger` as the seam (ES-19) and add an implementation over `ILogger`. **On the chosen platform (4.8):** a new class (for example `ApplicationInsightsErrorLogger`) over `Microsoft.Extensions.Logging` and the Application Insights SDK (**ASSUMPTION:** both work on 4.8; owner Ahmed Benali). `ServiceFactory.cs:14` creates it instead of `EventLogErrorLogger`. The Application Insights connection string is an app setting (not a secret, DA-13).
- **How to test:** unit tests with a fake `ILogger` that `LogError` and `LogInformation` forward level, message and exception; no reference to `System.Diagnostics.EventLog` remains (a test over the assembly's references); in `tst`, a forced error appears in Application Insights within minutes.
- **4.8 on Windows App Service:** **No.**
- **Minimum to run vs ES-14:** minimum = implementation behind `IErrorLogger`. ES-14 (ES-16) = `ILogger<T>` injected where needed and `IErrorLogger` retired when AC-22 brings dependency injection.
- **Depends on:** AC-01. **Blocks:** AC-07, AC-13. **Effort:** M. **Paired:** PAIR-03 (US-NET-013 to US-NET-015; Azure side US-AZ-018, US-AZ-019, US-AZ-055).

#### AC-07 A logging failure must never fail a saved order

- **Why:** `OrderService.Submit` saves the order, then logs. If the log call throws, the order is already saved but the user sees an error and the draft stays, so the user can submit again and create a **duplicate order**. `Application_Error` could also throw inside the error handler. This failure mode is **not** in `current-state.md`. It is derived from the code (**ASSUMPTION** RA-07, not executed). (source: BLK-03, RA-07, NFR-01, ADR-008 point 4)
- **Seams:** `Core/Services/OrderService.cs:105` (`SaveNewOrder`, the commit), `:107-111` (catch, `LogError`, rethrow), `:113` (`LogInformation` after the commit); `Web/Controllers/OrdersController.cs:89` (`Submit`), `:90` (`Session.Remove`, not reached if `Submit` throws), `:91-92` (message and redirect); `Web/Global.asax.cs:22`.
- **Target behaviour (neutral):** After the order is saved, **nothing a logger does can change the result for the user.** A failure to log is swallowed (and counted), never thrown. The same holds inside the global error handler. **On the chosen platform:** make the logger implementation itself never throw (catch inside the AC-06 class), and also wrap the call at `OrderService.cs:113` so a faulty custom logger cannot break the order.
- **How to test:** the AC-01 test "logger throws after save" now passes: the order is saved once, `Submit` returns the saved order, `Session` is cleared (controller test), and a second submit is impossible. A test that `Application_Error` does not throw when the logger throws.
- **4.8 on Windows App Service:** **No** (small change).
- **Minimum to run vs ES-14:** same in both builds.
- **Depends on:** AC-06 (and the AC-01 test). **Effort:** S. **Paired:** PAIR-03.

#### AC-08 Sign in with Entra ID and store the audit "who"

- **Why:** Staff sign in with Windows authentication against the `NORTHWIND` domain. App Service is not in the domain (**ASSUMPTION** RA-02). Staff identities exist in Entra ID (CS-09). The signed-in name is also stored as the audit "who" (`CreatedBy`, `ChangedBy`), so the 7-year audit trail changes format from `NORTHWIND\jsmith` to a user principal name. (source: BLK-01, CS-04, NFR-04, NFR-08, ADR-007, RO-12)
- **Seams:** `Web/Web.config:20` (`<authentication mode="Windows" />`), `:21-23` (`<deny users="?" />`); `Web/Northwind.OrderDesk.Web.csproj:20-21` (IIS Express: anonymous disabled, Windows enabled); `Web/App_Start/FilterConfig.cs:10` (`AuthorizeAttribute`); `Web/Controllers/HomeController.cs:9` (`ViewBag.UserName = User.Identity.Name`); `Web/Controllers/OrdersController.cs:89` (`Submit(..., User.Identity.Name)`), `:108` (`ChangeStatus(..., User.Identity.Name)`); `Web/Views/Shared/_Layout.cshtml:12` (`@User.Identity.Name`); `Core/Services/OrderService.cs:70` (refuses a blank user), `:99` (`CreatedBy = user`); `Core/Data/SqlOrderDeskStore.cs:148` (`@createdBy`, `NVARCHAR(100)`), `:174` (audit "Created"), `:193` (audit "Status:..."), `:286` (`@user`); `database/001-schema.sql:44` (`CreatedBy NVARCHAR(100)`), `:69` (`ChangedBy NVARCHAR(100)`); tests `Tests/OrderServiceTests.cs:83,148` and `Tests/Fakes/InMemoryOrderDesk.cs:64` use `NORTHWIND\...`.
- **Target behaviour (neutral):** Every page needs a signed-in staff member of Northwind. Anonymous access is refused. The application reads **one** current-user value from one place (for example a small `CurrentUser` helper) and uses it for the screen header and for every audit "who". The value is the **user principal name in lower case** (ADR-007 point 6). **Existing audit rows are not rewritten**; a mapping table `dbo.AuditIdentityMap` (old `NORTHWIND\name` to UPN) is loaded at the cut-over so the old and new formats can be joined. If no user name is available, the request fails closed (the guard at `OrderService.cs:70` already refuses a blank user). **On the chosen platform (4.8):** App Service authentication with Entra ID sits in front of the app (assignment required; `/health` excluded, ADR-007). Set `<authentication mode="None" />` for the deployed build (**ASSUMPTION:** Windows mode must not remain on App Service; confirm in `tst`). Microsoft Learn says that for ASP.NET 4.6 apps App Service fills `ClaimsPrincipal.Current` with the signed-in user's claims, so `[Authorize]` keeps working (verified on the page "Work with user identities in Azure App Service", <https://learn.microsoft.com/en-us/azure/app-service/configure-authentication-user-identities>, section "Framework-specific alternatives", read 2026-12-02). The same page says the claims go through a default claims-mapping, so claim names may differ from the token. **ASSUMPTION:** `User.Identity.Name` may be empty or a display name, not the UPN. So read the UPN from the claims (for example the `preferred_username` or UPN claim) in the single helper, never from `User.Identity.Name` directly, and fix the seams above to call the helper. The length of a UPN can exceed 100 characters in theory: check the column length in the assessment (ADR-007 point 6).
- **How to test:** unit tests with a fake claims principal: UPN is lower-cased and used for `CreatedBy` and `ChangedBy`; missing claims fail closed; no seam above calls `User.Identity.Name`. Integration test in `tst`: sign in, create an order for the test customer, read the audit row. A check that every `NORTHWIND\...` value in `CreatedBy` and `ChangedBy` appears in `AuditIdentityMap` (migration plan check V4). Existing tests that pass `NORTHWIND\...` strings keep passing, because `OrderService` takes the user as a string.
- **4.8 on Windows App Service:** **No** (small code change plus the platform setting, ADR-007).
- **Minimum to run vs ES-14:** minimum = App Service authentication plus the claims helper. ES-14 = sign-in in code with `Microsoft.Identity.Web` (ADR-007 option B) in the ASP.NET Core port (AC-22).
- **Depends on:** AC-01. **Blocks:** AC-09, AC-14, AC-22. **Effort:** M. **Paired:** PAIR-01 (US-NET-019 to US-NET-021; Azure side US-AZ-016, US-AZ-017, US-AZ-054). **OPEN:** tenant and app-registration settings (OPN-12, DO-11) and acceptance of the new audit format (RO-12, owner Lena Varga).

#### AC-09 Restrict who may change an order's status

- **Why:** Any signed-in person can open any order and change any status, and the status drop-down offers all six statuses to everyone. Today the audience is limited to domain users (about 83, CS-03). With Entra ID it becomes "whoever the tenant lets in", so access must be restricted. Customer-level access (BR-01) belongs to `track-dotnet` and is **not** in this list. (source: BLK-07, CS-03, NFR-04, ADR-007 point 3)
- **Seams:** `Web/App_Start/FilterConfig.cs:10` (plain `AuthorizeAttribute`, no roles); `Web/Controllers/OrdersController.cs:34-43` (`Details`), `:101-103` (`ChangeStatus` action), `:105-116` (its body); `Web/Views/Orders/Details.cshtml:37-43` (the form), `:41` (the drop-down of all `OrderStatus` values); `Core/Domain/OrderStatusRules.cs:5-20` (allowed steps stay as they are).
- **Target behaviour (neutral):** Staff who are assigned to the application can view. Only a smaller group (for example `sg-nw-orderdesk-staff-writers`, ADR-007 point 3) can **change a status**; others do not see the drop-down and get a refusal if they call the action directly. The allowed status steps do not change (ES-19). **On the chosen platform:** assignment to the enterprise application is the first control (Azure side). The writers group reaches the app as a claim: **OPEN** whether as a groups claim or an app role (DO-11, tenant administrator).
- **How to test:** controller tests: a viewer calling `ChangeStatus` is refused and no audit row is written; a writer can move Received to Confirmed; the drop-down is absent for viewers (view test).
- **4.8 on Windows App Service:** not needed to run; do it **before the audience grows beyond today's**. Without it, behaviour equals today (any signed-in person can change a status), but the audience is limited by assignment.
- **Minimum to run vs ES-14:** minimum = `[Authorize(Roles=...)]` or a claim check on `ChangeStatus` plus the view condition. ES-14 = authorization policy in ASP.NET Core.
- **Depends on:** AC-08. **Effort:** S. **Paired:** **none found.** `US-NET-026` and `US-NET-027` cover customer scoping, not staff roles (gap, reported to the coordinator).

#### AC-10 Read invoices from Blob Storage

- **Why:** Invoices are read from a Windows share by UNC path. A web app on App Service cannot use `\\NWFS01` without a network path and a stored password (NFR-05). `NWFS01` leaves with the data centre. Blob Storage read by the web app's managed identity is the decision (ADR-006). (source: BLK-04, CS-08, CS-11, CS-14, NFR-05, ES-25, ADR-006, RA-12)
- **Seams:** `Core/Invoices/InvoiceStore.cs:14` (`_sharePath`), `:16-19` (reads `InvoiceSharePath`, with `:17` the settings call), `:21-29` (constructor), `:31-40` (`GetInvoicePath`), `:34-37` (path-safety checks: invalid file-name characters and `..`), `:39` (`Path.Combine(_sharePath, year, number + ".pdf")`), `:42-51` (`OpenInvoice`), `:45` (`File.Exists`), `:50` (`File.OpenRead`); `Web/Infrastructure/ServiceFactory.cs:31-34`; `Web/Controllers/OrdersController.cs:118-133` (`Invoice`), `:121` (only a Delivered order with an invoice number), `:126` (`OpenInvoice(order.InvoiceNumber, order.OrderDate)`), `:132` (`File(stream, "application/pdf", ...)`); `Web/Web.config:11`; `Web/Views/Orders/Details.cshtml:33-36` (the download link); `Core/Northwind.OrderDesk.Core.csproj:52`.
- **Target behaviour (neutral):** The invoice PDF of a Delivered order downloads exactly as today, from a configured source. Blob name = `{year}/{invoiceNumber}.pdf`, the same layout as the share. The existing **path-safety checks stay** and also forbid `/` and `\`. A missing invoice returns "not found" as today; an unreadable one is a different, logged error (US-NET-062). **The year rule is settled in one named place** (order year today, `OrdersController.cs:126`; invoice year is **OPEN**, RO-10, ASM-20, owner Julien Moreau). **On the chosen platform:** keep the `InvoiceStore` class and its two public methods (ES-19); put the file read behind a small source interface; add a Blob implementation that uses the web app's managed identity (`Storage Blob Data Reader` on the `invoices` container, LLD section 11) and the settings `Invoices__BlobEndpoint` and `Invoices__Container` (LLD section 10). **ASSUMPTION:** the Azure storage and identity libraries run on .NET Framework 4.8 (owner Ahmed Benali).
- **How to test:** unit tests over a fake source: path-safety cases include `..`, `/`, `\` and a null byte; **on Linux, `Path.GetInvalidFileNameChars` does not list `\`**, so assert both characters explicitly (this matters for the cross-system `dotnet test`, ES-18). A blob-name test for `{year}/{invoiceNumber}.pdf`. A storage-emulator or `tst` test: delivered order downloads; missing blob gives 404. A reconciliation script (read-only) lists delivered orders whose invoice is not found under the order year (migration plan section 4.6).
- **4.8 on Windows App Service:** **No.**
- **Minimum to run vs ES-14:** minimum = Blob source behind `InvoiceStore`. ES-14 = options pattern for the two settings (AC-20).
- **Depends on:** AC-01, AC-03; Azure side US-AZ-041 (storage with private access). **Effort:** M. **Paired:** PAIR-04 (US-NET-059 to US-NET-062; Azure side US-AZ-040 to US-AZ-043). **OPEN:** finance write path after `NWFS01` leaves (DO-07, OPN-19).

#### AC-11 One rule for local time and UTC

- **Why:** The code uses the server's local clock (Lyon time) for order dates and the database clock for others, and UTC for audit rows. Azure App Service and Azure SQL Database default to UTC (**ASSUMPTION** RA-05). Without a rule, new orders are stamped 1 to 2 hours earlier than old ones. (source: BLK-06, NFR-08, ADR-011, US-AZ-031)
- **Seams:** `Core/Services/OrderService.cs:15` (`_clock`), `:18` (`() => DateTime.Now`), `:22` (the constructor that takes a clock), `:100` (`OrderDate = _clock()`); `Web/Controllers/OrdersController.cs:29` (`DateTime.Today.AddMonths(-months)`); `Core/Data/SqlOrderDeskStore.cs:244` (`ValidFrom <= GETDATE()` and `ValidTo >= GETDATE()` in the price lookup), `:281` (`GETUTCDATE()` for `ChangedAt`); `database/001-schema.sql:28-29` (`ValidFrom` and `ValidTo` are `DATE`), `:39` (`OrderDate DATETIME`, no time zone), `:47` (`ExportedToStockPilot DATETIME`), `:71` (`ChangedAt DATETIME`); `database/003-stockpilot-exchange.sql:11,19` (`GETDATE()`), `:41` (`GETUTCDATE()`; these disappear with AC-16 and AC-17).
- **Target behaviour (neutral):** Order dates stay in **Lyon (Central European) local time**, as today, so history does not jump. The audit `ChangedAt` stays UTC, as today. The database never chooses the time of a local-time column: the application passes the date. **On the chosen platform (4.8):** the **minimum to run is configuration only**: set the application setting `WEBSITE_TIME_ZONE=Romance Standard Time` on the web app and the Function app (ADR-011 point 1). Then `DateTime.Now` and `DateTime.Today` (`OrderService.cs:18`, `OrdersController.cs:29`) are local time without a code change. **Residual effect with config only (derived, ASSUMPTION owner Ahmed Benali):** the price lookup at `SqlOrderDeskStore.cs:244` uses the database clock (UTC) against `DATE` columns, so between 00:00 and 02:00 local time an agreement that starts "today" is not yet valid and one that ended "yesterday" still is. Staff work 06:00 to 20:00, so pricing in business hours is unchanged (CS-20). The code change: give `SqlOrderDeskStore` a clock and pass `@today` as a parameter at `:244`, **without changing the `IPriceAgreementSource` interface**, so the pricing tests and `PricingService.cs` are untouched. **ES-14:** one business clock returning Central European time, setting `BusinessTimeZoneId` (US-NET-022); use `Europe/Paris` (IANA) because `Romance Standard Time` is a Windows name; **ASSUMPTION:** `TimeZoneInfo` accepts the right id per operating system; test it on Linux (owner Ahmed Benali).
- **How to test:** a clock-injection test: at 2027-01-15 23:30 UTC the order date is 2027-01-16 00:30 local (this is US-NET-022 AC2). A store test (AC-01) for the price lookup near midnight with a passed date. A `tst` check that the first order created in Azure has a date consistent with the last Lyon order (migration plan V9).
- **4.8 on Windows App Service:** **config only** to run; one small code change recommended.
- **Minimum to run vs ES-14:** minimum = `WEBSITE_TIME_ZONE`. ES-14 = injected business clock.
- **Depends on:** AC-01 (for the code part). **Effort:** S (config) plus M (code and tests). **Paired:** OPN-505 and OPN-601 ask who changes this (both **OPEN**, owner Ahmed Benali); proposed carrier US-NET-022 (`dotnet-r1`).

#### AC-12 Set the culture for amounts and dates

- **Why:** Screens format amounts with the host's culture. If `NWWEB01` uses French settings today and App Service uses an English default, `1 234,50` becomes `1,234.50`. This is **ASSUMPTION** RA-06 (not stated anywhere). Pricing itself does not use culture. (source: BLK-13, RA-06, CS-20)
- **Seams:** `Web/Views/Orders/Details.cshtml:25` (`UnitPrice.ToString("N2")`), `:26` (`DiscountPercent.ToString("0.##")`), `:27` (`LineTotal.ToString("N2")`), `:32` (`OrderDiscountPercent` and `Total`); `Web/Views/Orders/Index.cshtml:19` (`Total.ToString("N2")`); `Web/Web.config` has no `globalization` element (add under `system.web`, near `:19-20`).
- **Target behaviour (neutral):** Amounts and dates look the same before and after the move. The culture is **set explicitly** and comes from configuration, not from the host. The value (`fr-FR` is the proposal) is **OPEN** until RO-13 is answered (owner Ahmed Benali). **On the chosen platform (4.8):** `<globalization culture="fr-FR" uiCulture="en-US" />` or the matching setting. Language switching (BR-11) is the other track.
- **How to test:** a view or formatting test that `1234.5m` shows as `1 234,50` with the chosen culture; compare one Details page before and after in `tst`.
- **4.8 on Windows App Service:** config only.
- **Minimum to run vs ES-14:** same value read through request localization in ASP.NET Core.
- **Depends on:** none. **Effort:** S. **Paired:** none (BR-11 is `track-dotnet`).

#### AC-13 Add an anonymous health endpoint

- **Why:** Every action requires sign-in, so an availability test or the platform health check would only see a redirect. The 99.5 % measure (NFR-01) needs a real check. (source: BLK-11, NFR-01, ES-26, ADR-008 point 5)
- **Seams:** `Web/App_Start/FilterConfig.cs:10` (global `AuthorizeAttribute`); `Web/Controllers/HomeController.cs:5-11` (the only home action; no health action exists in `Controllers/`); `Web/App_Start/RouteConfig.cs:12-15` (default route); `Web/packages.config:3-6` (no Application Insights package).
- **Target behaviour (neutral):** `GET /health` answers **200** without sign-in and returns no data. **Where the setting is on** it first runs a lightweight database check and answers **503** when the database cannot be reached. **Where the setting is off it must not touch the database at all** and answers 200 if the app is running. Reason (reconciled 2026-12-01, ADR-008 point 5, cost estimate T02, D11, CE-O4): the App Service health probe and the availability test call `/health` every few minutes; a database call in `tst` keeps the serverless `tst` database awake, so it never pauses and its cost moves from **EUR 83.23 to EUR 303.79 a month**. In `prd` (provisioned, never paused) the check is allowed. It is the only anonymous path (also excluded from sign-in on the platform, ADR-007 point 1). **The switch:** the app setting **`Health__CheckDatabase`** (`false` in `tst`, `true` in `prd`). **ASSUMPTION** (owner Ahmed Benali): the name is the architect's proposal and is not yet in the infrastructure code; **OPEN** as an application requirement for the team that does this work (R-HLTH). **On the chosen platform (4.8):** a small `HealthController` with `[AllowAnonymous]` (the global filter at `FilterConfig.cs:10` would otherwise apply), a `SELECT 1` through the same connection as the store (`SqlOrderDeskStore.cs:266-271`) only when the setting is on, and the Application Insights package (with AC-06). The web app's health-check path is `/health` (ADR-001 point 2).
- **How to test:** controller tests: with `Health__CheckDatabase=true`, 200 when the check passes and 503 when it fails; with `false`, 200 **and a fake store that records zero calls** (no connection opened); no body data; every other action still requires sign-in; in `tst` the availability test sees 200 (US-AZ-020) and, over a day, the `tst` database shows pause periods.
- **4.8 on Windows App Service:** not needed to run; **needed for monitoring** (until it exists, the availability test treats a redirect to the identity provider as "up", ADR-008 point 5, **ASSUMPTION**).
- **Minimum to run vs ES-14:** minimum = controller. ES-14 = ASP.NET Core health checks endpoint (AC-22).
- **Depends on:** AC-06 (telemetry), AC-05 (database check, `prd` only). **Effort:** S. **Paired:** none; Azure side US-AZ-019, US-AZ-020; cost side `cost-estimate.md` D11.

#### AC-14 Keep the draft order out of process memory

- **Why:** The order being typed lives in `InProc` session. `Order` and `OrderLine` are **not serializable**, so a shared session store (Redis, SQL, State Server) would fail until the types or the storage change. On App Service, every restart, platform patch or second instance loses the draft. ADR-009 accepts this for one instance in r1. (source: BLK-05, CS-16, RA-13, ADR-009, US-AZ-012)
- **Seams:** `Web/Web.config:24` (`<sessionState mode="InProc" timeout="60" />`); `Web/Controllers/OrdersController.cs:13` (`DraftSessionKey`), `:47-53` (`Copy`, `:51` stores the draft), `:55-64` (`Draft` GET, `:57` reads it), `:66-99` (`Draft` POST, `:70` reads, `:90` removes); `Core/Domain/Order.cs:7` (class not marked serializable), `:26` (`List<OrderLine> Lines { get; private set; }`); `Core/Domain/OrderLine.cs:3` (not serializable); `Core/Services/OrderService.cs:38-65` (`CopyOrder` builds the draft).
- **Target behaviour (neutral):** The draft a user is typing survives an application restart and works with more than one instance. It is private to the signed-in user and expires after 60 minutes of inactivity, as today. It is **not order data** (NFR-06 does not cover it, RA-13). The store is replaceable. **On the chosen platform:** **no change is needed to run** (one instance, client affinity on, no cache, ADR-009). The change is a prerequisite for **any scale-out** or zone-redundant web tier (ADR-001 option E). A new database table for drafts is a schema change: **ship it after the hold week**, never in the cut-over window.
- **How to test:** a test that saves a draft, "restarts" (a new store instance), and loads the same draft; a test that user A cannot read user B's draft; an expiry test at 60 minutes with a fake clock.
- **4.8 on Windows App Service:** **works unmodified on one instance.**
- **Minimum to run vs ES-14:** minimum = none. ES-14 = in the ASP.NET Core port the draft is a serializable object in a replaceable store (US-NET-016 to US-NET-018).
- **Depends on:** AC-01, AC-08 (to know the user). **Effort:** M. **Paired:** PAIR-07 (US-NET-016 to US-NET-018; Azure side US-AZ-012).

### Wave 3: the StockPilot exchange

The exchange moves **out of `database/003-stockpilot-exchange.sql`** into two timer functions in a new project (ADR-004, ADR-005, ADR-013). The Azure track owns these jobs (PO-05); this is stated so it is not done twice (see the note on `US-NET-075` and `US-NET-076` in section 4). The step-by-step sequence is in LLD section 7; the items below list what must be true. (source: BLK-15 to BLK-21, ADR-004, ADR-005, ADR-013, C-03)

**File contract kept (C-03, ASM-506):** export `orders_<yyyymmdd>.csv`, separator `;`, columns `OrderNumber;LineNumber;Sku;Quantity;DeliveryAddress`, **no header row**; import fixed name `shipments.csv`, columns `OrderNumber;ShippedAt;Carrier`, **with a header row**, never moved or deleted. Text encoding, quoting of `;` inside an address, empty-file behaviour and a time part in the name for intraday are **OPEN** (RO-03, OPN-508, owner Pieter Janssens). Delivery addresses contain accents (`database/002-sample-data.sql:4-7`), so encoding must be tested.

#### AC-15 Create the Exchange project and its foundations

- **Why:** The scripts use `xp_cmdshell`, `bcp`, `BULK INSERT` from `D:\`, a SQL Server Agent job and a Windows task, none of which exist on Azure SQL Database or a PaaS web app. The scheduler, file movement and transfer live in code that can be tested. A `net10.0` Functions host cannot reference the .NET Framework 4.8 `Core`, so a new project is needed and the standards require a decision record for it (ADR-013). (source: BLK-15, BLK-16, BLK-17, BLK-18, BLK-21, ES-13, ES-14, ES-18, ADR-013)
- **Seams (what is replaced):** `database/003-stockpilot-exchange.sql:2` (Agent job "NW - StockPilot nightly", not in the repository), `:3-4` (Windows scheduled task on `NWSQL01`, not in the repository), `:11` (file path `D:\Exchange\StockPilot\out\orders_<yyyymmdd>.csv`), `:12-15` (the `bcp` command with `-T -S NWSQL01` and three-part names `NorthwindOrders.dbo.*`), `:17` (`xp_cmdshell`), `:31-33` (`BULK INSERT` from `D:\Exchange\StockPilot\in\shipments.csv`). Related: `database/001-schema.sql:47` (`ExportedToStockPilot`), `:64-73` (`OrderAudit`).
- **Target behaviour (neutral):** A self-contained project `Northwind.OrderDesk.Exchange` (`net10.0`, SDK-style, Azure Functions isolated worker), added to `src/Northwind.OrderDesk.sln`, with **no project reference to `Core`**. It contains: the contract reader and writer, an SFTP client wrapper, blob staging, SQL access, and the settings from LLD section 10 (`Exchange__*`). The allowed status steps (1 to 2 and 2 to 3 only) are duplicated as constants with a **parity test** against `OrderStatusRules` in `Tests` (ES-19). SQL access uses the exchange identity with the least-privilege role `nw_exchange` (LLD section 11); the SFTP key is read from Key Vault by reference (`sftp-antwerp-private-key`, ADR-016) and the host key is pinned. A new table `dbo.ExchangeFile` records each file (direction, name, SHA-256 hash, row count, status, times) so a restore returns database and exchange state together (ADR-004 point 5, **ASSUMPTION** DA-22). The database name, server name and collation come from settings, not from code (BLK-23).
- **How to test:** golden-file tests with accented names and an address containing `;`; a test that the project builds and tests with `dotnet test` on all systems (ES-18); the parity test; a test that no secret appears in settings.
- **On the chosen platform:** runs in `func-nw-orderdesk-xchg-<env>-frc` on the same Windows plan as the web app (ADR-001 point 6, ADR-004). **ASSUMPTION** DA-30: .NET 10 isolated Functions run on a Windows dedicated plan with identity-based host storage (.NET 10 support verified on Microsoft Learn; the rest is confirmed in `tst`). It does **not** depend on which web build (4.8 or `net10.0`) is cut over.
- **4.8 on Windows App Service:** not applicable: new code, independent of the web runtime.
- **Minimum to run vs ES-14:** same; this is already ES-14.
- **Depends on:** AC-01 for the shared test conventions (not a code dependency). **Blocks:** AC-16, AC-17, AC-18. **Effort:** L. **Paired:** PAIR-09 (US-AZ-034 to US-AZ-039, US-AZ-063). **OPEN:** which team writes the project (OPN-02, DO-12).

#### AC-16 Export job: orders to StockPilot

- **Why:** The export marks orders `Picking` and "exported" whether or not the file was written, with no transaction (`NO_OUTPUT`, no result check). A failed export silently loses orders; a repeated run can send them twice. The `Picking` change has **no audit row**. The update can catch an order confirmed after the query. These are existing defects that a "lift" would copy; NFR-08 needs every change recorded. (source: BLK-15, BLK-17, BLK-18, BLK-19 a, b, e, NFR-08, ADR-005)
- **Seams:** `database/003-stockpilot-exchange.sql:6-21` (the procedure `usp_ExportConfirmedOrdersForStockPilot`), `:14` (`WHERE o.Status = 1 AND o.ExportedToStockPilot IS NULL`), `:17` (`xp_cmdshell ... NO_OUTPUT`, no return-code check), `:19-20` (`UPDATE ... SET ExportedToStockPilot = GETDATE(), Status = 2 WHERE Status = 1 AND ExportedToStockPilot IS NULL`, runs whether or not the file exists, no transaction, no audit); for comparison `Core/Data/SqlOrderDeskStore.cs:193` (the application **does** write an audit row).
- **Target behaviour (neutral):** Each run (ADR-004, LLD section 7 steps E0 to E7): take a lock; finish any unfinished earlier run first; read Confirmed orders not yet exported; build the file; stage a copy in blob; upload to SFTP as a temporary name then rename; **only then, in one transaction**, update exactly the order ids that are in the file (status 1 to 2, `ExportedToStockPilot`, set by the application in local time) and insert an `OrderAudit` row `Status:Picking` per changed order (`ChangedBy = 'OrderDesk.Exchange'`); record the file in `ExchangeFile`; emit a success event. **When there is nothing to export, no file is written** (**ASSUMPTION** DA-20, owner Pieter Janssens, OPN-508). A failed upload leaves the orders unmarked; the next run completes it. The status join uses an explicit `COLLATE French_CI_AS` (BLK-23, **ASSUMPTION** RA-11). The setting `Exchange__AuditMode` is `fixed` (default in `tst`) or `legacy`; **an intraday schedule requires `fixed`**; the value for production is the product owner's decision (**OPEN** RO-14, DO-04, owner Lena Varga).
- **How to test:** unit and integration tests: (a) upload fails, so no order is marked; (b) commit fails after upload, so the next run completes it and no second file is built; (c) an order confirmed between the select and the update is **not** marked (it is not in the file); (d) one audit row per changed order, none for unchanged; (e) empty run writes no file; (f) accented names round-trip; (g) the file equals the golden file byte for byte (once RO-03 is answered).
- **4.8 on Windows App Service:** not applicable (new code).
- **Minimum to run vs ES-14:** same.
- **Depends on:** AC-15. **Effort:** M. **Paired:** PAIR-09; Azure stories US-AZ-035, US-AZ-036. **OPEN:** PO-03 (a **test** SFTP folder), DO-01 (SFTP host, user, directories).

#### AC-17 Import job: shipments from StockPilot

- **Why:** The import reads a file from the database server's disk with `BULK INSERT`, which Azure SQL cannot do. It also writes a `Shipped` audit row **for every order in the file on every run**, because the file is never archived and the insert has no status filter; at one run every 15 minutes that is about 96 rows a day for each shipped order, and it spoils the meaning of the 7-year audit trail. `ShippedAt` and `Carrier` are loaded but never stored. (source: BLK-16, BLK-19 c, d, NFR-08, ADR-005)
- **Seams:** `database/003-stockpilot-exchange.sql:24-44` (the procedure `usp_ImportShipmentsFromStockPilot`), `:29` (`#Shipments` with `OrderNumber NVARCHAR(20)`, no collation), `:31-33` (`BULK INSERT ... 'D:\Exchange\StockPilot\in\shipments.csv'`, `FIRSTROW = 2`), `:35-38` (`UPDATE ... SET Status = 3 ... WHERE o.Status = 2`), `:37` and `:43` (joins on `OrderNumber`), `:40-43` (the audit insert with no status filter, `ChangedBy = N'StockPilot'`, `GETUTCDATE()` at `:41`); `database/001-schema.sql:35-48` (`Orders` has no `ShippedAt` or `Carrier` column).
- **Target behaviour (neutral):** List and download `in/shipments.csv`; compute a SHA-256; **skip a file whose hash was already committed**; stage a copy in blob; validate (header row, `;`, three columns, order-number format, parsable date), else mark `Rejected`, apply nothing and alert; then **in one transaction** load the rows, update `Status = 3` **only where `Status = 2`**, capture the changed ids, and write **one `Status:Shipped` audit row per changed order** (`ChangedBy = 'StockPilot'`, as today, ASM-511). A repeated or unchanged file changes nothing. **Alert on a rejected file:** the infrastructure alert uses the event name **`ExchangeFileRejected`**, which the design does not define; **OPEN** (R-EVT, owner Ahmed Benali, to confirm with the team that writes the project). The alternative is to alert on an `ExchangeFile` row with status `Rejected` (LLD section 12). Success events keep the names `ExchangeExportSucceeded` and `ExchangeImportSucceeded` (LLD section 7). The remote file is **never moved or deleted** (RO-03). `ShippedAt` and `Carrier` stay only in the staged file for now; storing them is a schema change and is **OPEN** (owner Lena Varga, ADR-005 point 5).
- **How to test:** repeated import changes nothing and writes no audit row; an order already Shipped is not touched; an unknown order number is counted, not applied; a bad header is rejected and alerted; a kill after commit and before the success event is safe; the audit count equals the number of status changes; a test with mixed-case order numbers proves the collation rule.
- **4.8 on Windows App Service:** not applicable (new code).
- **Minimum to run vs ES-14:** same.
- **Depends on:** AC-15. **Effort:** M. **Paired:** PAIR-09, PAIR-08 (audit); Azure stories US-AZ-037, US-AZ-038. **Overlap to resolve:** `US-NET-075` and `US-NET-076` (unplanned, `dotnet-r1` backlog) would fix the same audit gaps **inside the SQL procedures**; if ADR-005 is accepted they are superseded (OPN-14, PO-05).

#### AC-18 Schedules, clock-change nights and cut-over parity mode

- **Why:** The 02:00 schedule today is a SQL Agent job and must stay "02:00 Central European time", including on clock-change nights. At cut-over the warehouse must see no change (nightly), and a faster interval is switched on only after StockPilot's own schedule is known. (source: BLK-17, BLK-20, CS-10, CS-21, ADR-004 point 2, ADR-011 point 4, US-AZ-036, US-AZ-063)
- **Seams:** `database/003-stockpilot-exchange.sql:1-2` (nightly at 02:00); `:11`, `:19` (`GETDATE()`, replaced by a passed local time, AC-11); no job definition exists in `database/`.
- **Target behaviour (neutral):** Schedules are **settings**, not code: `Exchange__ExportSchedule`, `Exchange__ImportSchedule`, `Exchange__Enabled`, `Exchange__ExportFileNamePattern` (LLD section 7). **Cut-over parity mode:** export `0 0 2 * * *`, import `0 30 2 * * *`, file name `orders_{yyyyMMdd}.csv`, `Exchange__Enabled=false` until 11:30 on cut-over Sunday (**false by default in both environments**; `tst` until a rehearsal needs it; false also switches off the three exchange alerts, LLD section 7). **Intraday mode:** every 15 minutes (export :00 :15 :30 :45, import :05 :20 :35 :50), file name with a time part (**OPEN** RO-03), allowed 5 to 60 minutes, switched on only after DO-02 and DO-03 are answered. Only one runner at a time (timer singleton plus a database lock). **The old SQL Agent job and Windows task must be disabled before `Exchange__Enabled` is set to `true`** (never both, BLK-19).
- **How to test:** a clock-change test: on the spring-forward night 02:00 does not exist locally; the timer fires at the next valid time (**ASSUMPTION** DA-15, not verified); on the autumn night 02:00 occurs twice and the export runs once. Simulate with an injected clock. A test that `Exchange__Enabled=false` runs nothing.
- **4.8 on Windows App Service:** not applicable. `WEBSITE_TIME_ZONE=Romance Standard Time` makes the timers run in Paris time on the Windows plan; if the plan ever moves to Linux the zone id must be `Europe/Paris`.
- **Minimum to run vs ES-14:** same.
- **Depends on:** AC-16, AC-17, AC-11. **Effort:** S. **Paired:** PAIR-09.

#### AC-19 Retire the old SQL procedures, job and task

- **Why:** After the Azure exchange has run cleanly, the old procedures must not be callable by mistake (they cannot work on Azure SQL anyway), and the on-premises job and task must be removed. (source: BLK-15, BLK-16, BLK-17, BLK-20, migration plan section 8)
- **Seams:** `database/003-stockpilot-exchange.sql:6-21` and `:24-44` (the two procedures, **no application code calls them**); the job and the task live on `NWSQL01` and are not in the repository.
- **Target behaviour (neutral):** After **two clean Azure nights with real orders** (Tuesday 1 June and Wednesday 2 June 2027 for a 30 May cut-over, **ASSUMPTION**), drop both procedures in the Azure database and delete the old job and task. Keep `database/003-stockpilot-exchange.sql` history in Git; mark the file as retired in a header comment (this is the only edit to that file, done by the team that modernizes). Remove the `legacy` audit mode when it is no longer needed.
- **How to test:** a search shows no caller of `usp_ExportConfirmedOrdersForStockPilot` or `usp_ImportShipmentsFromStockPilot`; the exchange still runs after the drop.
- **4.8 on Windows App Service:** not applicable.
- **Minimum to run vs ES-14:** same.
- **Depends on:** AC-18 and two clean Azure nights (**after** the cut-over). **Effort:** S. **Paired:** PAIR-09, PAIR-08.

### Wave 4: modernize to the ES-14 target

These items move the code to `net10.0`. They are **not needed to run on Windows App Service** (ADR-001). Which of them are done before the cut-over is **OPEN** (OPN-12). Each keeps behaviour (ES-19).

#### AC-20 Move `Core` to SDK-style `net10.0`

- **Why:** ES-14 asks for SDK-style projects on `net10.0`; ES-15 forbids direct `ConfigurationManager` calls; ES-16 forbids the Event Log. (source: ES-13 to ES-16, ES-19, CS-02, CS-17)
- **Seams:** `Core/Northwind.OrderDesk.Core.csproj:2` (old format, `ToolsVersion="15.0"`), `:12` (`v4.8`), `:33-38` (framework references including `System.Configuration` at `:35`), `:39-58` (every file listed by hand as `Compile Include`, which an SDK-style project does not need); `Core/Data/SqlOrderDeskStore.cs:3,20`, `Core/Invoices/InvoiceStore.cs:2,17` (`ConfigurationManager`); `Web/Controllers/OrdersController.cs:2,24`.
- **Target behaviour (neutral):** Same namespaces, same domain types, same behaviour. Settings arrive through options objects (database, invoices, history months); no `ConfigurationManager`; no `EventLog`; the data provider is `Microsoft.Data.SqlClient` (AC-05); invoices read through the source interface (AC-10); logging through `ILogger<T>` (AC-06). `Core` stays one project (ES-13).
- **How to test:** all 28 tests pass with unchanged assertions after the move; no reference to `System.Configuration` or `System.Diagnostics.EventLog` remains.
- **4.8 on Windows App Service:** n/a (this is the target state).
- **Depends on:** AC-05, AC-06, AC-10, AC-11 (so the moved code is already the Azure-ready code). **Blocks:** AC-21, AC-22. **Effort:** M. **Paired:** US-NET-001 (`dotnet-r1`), US-NET-010.

#### AC-21 Move `Tests` to `net10.0`; `dotnet test` on all systems

- **Why:** The tests only run inside Visual Studio on a Windows build machine, because MSTest v1 is referenced from the Visual Studio install. ES-18 requires `dotnet test src/Northwind.OrderDesk.sln` on Windows, macOS and Linux. (source: BLK-09, CS-18, ES-18, CS-20)
- **Seams:** `Tests/Northwind.OrderDesk.Tests.csproj:12` (`v4.8`), `:14` (test project type), `:38-46` (MSTest v1 reference with a Visual Studio `HintPath`), `:47-54` (compile entries), `:61` (`Microsoft.TestTools.targets`); `Tests/PricingServiceTests.cs` (15 tests), `Tests/OrderServiceTests.cs` (9), `Tests/OrderStatusRulesTests.cs` (4); `Tests/Fakes/RecordingLogger.cs:9-10` and `InMemoryOrderDesk.cs:12`.
- **Target behaviour (neutral):** SDK-style test project on `net10.0` with a current MSTest package. **All 28 tests keep their assertions** (a test may change its framework calls, never its expected values). Add the tests from AC-01 to AC-19. The solution command works on all three systems once `Web` builds there (AC-22).
- **How to test:** `dotnet test src/Northwind.OrderDesk.sln` passes on a Windows, a macOS and a Linux agent; the count is at least 28 plus the new tests; a diff of assertion lines in the three original files shows no weaker assertion.
- **4.8 on Windows App Service:** n/a.
- **Depends on:** AC-20; **the whole-solution command needs AC-22**. Until then, run `dotnet test` on the `Tests` project only. **Effort:** M. **Paired:** US-NET-003, US-NET-004.

#### AC-22 Port `Web` to ASP.NET Core MVC in place

- **Why:** ASP.NET MVC 5 on System.Web cannot run on `net10.0`. ES-14 targets `net10.0`; ES-19 says keep behaviour and URLs. (source: ES-14, ES-19, CS-01, BLK-08, BLK-11, BLK-12)
- **Seams:** `Web/Northwind.OrderDesk.Web.csproj:11` (web project type), `:16` (`v4.8`), `:45-73` (package references by `HintPath`), `:116`; `Web/Global.asax` and `Web/Global.asax.cs:11-15` (start-up), `:17-24` (`Application_Error`); `Web/App_Start/FilterConfig.cs:9-10` (`HandleErrorAttribute`, `AuthorizeAttribute`), `Web/App_Start/RouteConfig.cs:12-15`; `Web/Infrastructure/ServiceFactory.cs:12-35` (static factory); `Web/Controllers/HomeController.cs`, `Web/Controllers/OrdersController.cs`; `Web/Views/**` including `Web/Views/Web.config`; `Web/Views/Orders/Details.cshtml:41` (`EnumHelper.GetSelectList`); `Web/Web.config:44-61` (binding redirects); `Web/packages.config:3-6`.
- **Target behaviour (neutral):** Same URLs (`{controller}/{action}/{id}`, home = `Home/Index`), same pages, same anti-forgery checks, same sign-in default (every page needs sign-in except `/health`), same error page. `ServiceFactory` becomes dependency injection (US-NET-008); settings and options replace `Web.config`; `ILogger<T>` replaces `Application_Error` logging; a health-check endpoint (AC-13, keeping the `Health__CheckDatabase` switch so `tst` never queries the database); the draft store (AC-14); Entra sign-in in code or kept on the platform (AC-08, ADR-007). Windows-only pieces (`System.Web`, `Web.config`, `Global.asax`) disappear. **Before any scale-out**, share the ASP.NET Core data-protection keys across instances (**ASSUMPTION**, platform knowledge, owner Ahmed Benali). Use `Europe/Paris` as the zone id (AC-11).
- **How to test:** the same controller and view tests as AC-01, plus a request-level test per page; a comparison of the rendered Details page before and after; sign-in, anti-forgery and `/health` tests.
- **4.8 on Windows App Service:** n/a. This is the item that makes `dotnet test` on all systems possible (ES-18).
- **Depends on:** AC-20, AC-21, AC-08, AC-14, AC-13. **Effort:** L. **Paired:** US-NET-007, US-NET-008, US-NET-009 (`dotnet-r1`); PAIR-01.

#### AC-23 Switch the pipeline and the `webRuntime` to `net10.0`

- **Why:** When AC-22 is done, the build and the platform setting move together. (source: BLK-08, ADR-001 point 3, ADR-015, OPN-12)
- **Seams:** the pipeline from AC-02; the infrastructure parameter `webRuntime` (`netframework-4.8` to `net10.0`, ADR-001 point 3, owned by the Azure track); `Web/Web.config` retired.
- **Target behaviour (neutral):** `dotnet build`, `dotnet test src/Northwind.OrderDesk.sln` and `dotnet publish` on the agents; the artefact keeps the agreed name; deployment only in the Sunday window; no stored secret. Windows App Service keeps working; Linux App Service becomes possible later (ADR-001 option B) and is a separate decision.
- **How to test:** the pipeline passes from a clean checkout; `tst` runs the `net10.0` build and passes the smoke tests of the migration plan (S1 to S8).
- **4.8 on Windows App Service:** n/a.
- **Depends on:** AC-22, AC-02. **Effort:** S. **Paired:** PAIR-06 (US-NET-005, US-NET-006; Azure side US-AZ-024, US-AZ-025). If this is not ready by the cut-over, the 4.8 build is cut over and this item moves after it.

### Wave 5: database scripts for the cut-over (appended 2026-12-01)

These three items come from the architect's reconciliation (LLD section 17, ADR-014 points 1, 6 and 7) and from the migration plan. They are **scripts, not application code**. They are rehearsed in `tst` and run by a named operator in the cut-over window. File names are proposals (**ASSUMPTION**, owner Ahmed Benali); the standards place database scripts next to the existing ones in `database/` (ES-12). Nothing is created by this release.

#### AC-24 Post-copy database scripts: `ExchangeFile` create and seed, identity map, users, compatibility level, sequence

- **Why:** After the BACPAC import the new database needs the exchange state table, its seed, the identity map for the audit "who", the contained database users, the compatibility level and a restarted order-number sequence. Without the seed, the first Azure import treats the old `shipments.csv` as new. (source: ADR-014 point 6, ADR-004 point 5 and DA-22, ADR-007 point 6, ADR-002 points 4 and 5, LLD section 7 steps X1 to X3, BLK-19, BLK-22)
- **Seams:** `database/001-schema.sql:33` (`OrderNumberSequence`), `:35-48` (`Orders`, with `:47` `ExportedToStockPilot`), `:64-73` (`OrderAudit`, `:69` `ChangedBy NVARCHAR(100)`); `Core/Data/SqlOrderDeskStore.cs:198-206` (`NEXT VALUE FOR`, number format `NW-` plus seven digits at `:204`), `:148` and `:286` (the "who" values), and the statements that decide the grants: `:35-36`, `:86-87`, `:138`, `:185` (`Orders`), `:55`, `:157` (`OrderLines`), `:281` (`OrderAudit`), `:107` (`Customers`), `:212`, `:227` (`Products`), `:243-244` (`PriceAgreements`), `:201` (sequence); `database/003-stockpilot-exchange.sql:11` (the file name pattern whose last on-premises file is seeded).
- **Target behaviour (neutral):** One or more **idempotent** scripts (safe to run twice), run in this order by the named DBA after the copy and before go/no-go 2: (1) restart `OrderNumberSequence` at the highest existing order number plus one; (2) set the compatibility level to 120 by T-SQL (no ARM property exists, DA-27); (3) create the contained users for the two managed identities (`CREATE USER ... FROM EXTERNAL PROVIDER`) and give them **table-level grants only**, from the derivation in section 8.4 of the Bicep change record (review F-14), **not** `db_datareader`, `db_datawriter` or `db_owner` (this replaces the grant in LLD section 11 row R16): **web identity** (role `nw_orderdesk_web`): `dbo.Orders` `SELECT`, `INSERT`, and `UPDATE` on the column `Status` only (`SqlOrderDeskStore.cs:35-36`, `:86-87`, `:138`, `:185`); `dbo.OrderLines` `SELECT`, `INSERT` (`:55`, `:157`); `dbo.OrderAudit` `INSERT` only (`:281`; the store never reads it); `dbo.Customers` `SELECT` (`:107`); `dbo.Products` `SELECT` (`:212`, `:227`); `dbo.PriceAgreements` `SELECT` (`:243-244`); `dbo.OrderNumberSequence` `UPDATE` (needed for `NEXT VALUE FOR`, `:201`); no `DELETE`, no `EXECUTE`, no schema or database permission. **Exchange identity** (role `nw_exchange`): `dbo.Orders` `SELECT` and `UPDATE` on the columns `Status` and `ExportedToStockPilot` only; `dbo.OrderLines` `SELECT`; `dbo.OrderAudit` `INSERT` only; `dbo.ExchangeFile` `SELECT`, `INSERT`, `UPDATE` (confirm the column list when AC-15 fixes the table); the application lock needs no grant expected (confirm at first run, LLD section 11). `dbo.AuditIdentityMap` needs no grant for either identity. If the rewrite of the store adds a statement (for example a read of `OrderAudit`), re-derive the list; approval of the grants: OPEN-F14, Ahmed Benali; (4) **X1** create `dbo.ExchangeFile` (direction, name, SHA-256 hash, row count, status, times) and grant the `nw_exchange` role its rights; (5) **X2** seed it with the names and SHA-256 hashes of the last on-premises files (`orders_<yyyymmdd>.csv` of the 02:00 run on cut-over Sunday, direction Out, `Committed`; the last `shipments.csv`, direction In, `Committed`); (6) create and load `dbo.AuditIdentityMap` (old `NORTHWIND\name` to lower-case UPN) from an Active Directory export and list any `CreatedBy` or `ChangedBy` value with no row; (7) **X3** leave `Exchange__Enabled=false`. The table shape must match what AC-15 writes and reads. No password or secret appears in any script.
- **How to test:** run the full set twice on a `tst` copy; the second run changes nothing. **Permission tests:** the web identity cannot `DELETE`, cannot `SELECT` `OrderAudit`, cannot `UPDATE` any `Orders` column except `Status`, cannot write `ExchangeFile`, and is in no fixed database role; the exchange identity can `SELECT` `ExchangeFile` and cannot update `Orders` columns other than `Status` and `ExportedToStockPilot`; the full store tests of AC-01 still pass under the web identity; `sys.sequences` current value is above `MAX` of the order numbers; `ExchangeFile` has two seed rows; the unmapped-name list is empty or handed to Lena Varga (migration plan check V4). The first import in `tst` skips the seeded `shipments.csv`.
- **4.8 on Windows App Service:** not applicable.
- **Minimum to run vs ES-14:** same in both builds.
- **Depends on:** AC-15 (table shape), AC-08 (the UPN format). **Schema rule:** these are the only schema additions allowed in the window. **Effort:** M. **Paired:** PAIR-09 (exchange state), PAIR-08 (audit). **OPEN:** length of a UPN against `NVARCHAR(100)` (ADR-007 point 6, assessment).

#### AC-25 Carry-back script for rollback B (keeps order numbers)

- **Why:** Between the DNS switch (10:30) and the point of no return (11:00), Azure may hold a few orders (at least the smoke-test order). If the decision is to roll back, they must return to the old database **with their original order numbers**, because the Azure sequence restarts at the same base as the old one and a re-keyed order could get a number already told to a customer. (source: ADR-014 point 7(b), migration plan section 7.3, NFR-06)
- **Seams:** `database/001-schema.sql:35-48` (`Orders`), `:51-62` (`OrderLines`), `:65-72` (`OrderAudit`); `Core/Data/SqlOrderDeskStore.cs:138` (insert of an order), `:157` (insert of a line), `:281` (insert of an audit row), `:198-206` (order number from the sequence).
- **Target behaviour (neutral):** A script that, given the baseline taken at the freeze (highest `Orders.Id`, highest `OrderAudit.Id`), lists everything Azure wrote after it (orders and lines with `Id` above the baseline; audit rows with `Id` above the baseline, which also shows status changes on older orders) and **inserts them into the old database with their original order numbers, order dates and "created by"**, then restarts the old sequence above the highest number. It never re-numbers. It runs against the old database set back to read-write, and prints counts before and after. For a handful of orders it may be replaced by re-keying only if the numbers are kept by hand.
- **How to test:** in `tst`, create at least 5 test orders (with lines, one status change on an older order) after a baseline; run the script; compare counts and numbers; a new order on the old side then gets a number above all carried numbers; run it twice and nothing is duplicated (RC-6 in the migration plan).
- **4.8 on Windows App Service:** not applicable.
- **Depends on:** AC-24. **Effort:** S. **Paired:** none.

#### AC-26 Validation and reconciliation scripts (checks V1 to V9, invoice year check)

- **Why:** The same checks run on the frozen source, in every rehearsal and at the cut-over, so they must be scripts, not typed ad hoc. The invoice year rule (order year in code, possibly invoice year at Finance) needs an empirical check. (source: migration plan sections 4.5 and 4.6, US-AZ-030, US-AZ-043, RO-10, NFR-08)
- **Seams:** `database/001-schema.sql:35-73` (tables compared); `Core/Invoices/InvoiceStore.cs:39` (`{year}\{invoiceNumber}.pdf` from the order date, called with the order date at `Web/Controllers/OrdersController.cs:126`); `Core/Data/SqlOrderDeskStore.cs:244` (price lookup, for the pricing check).
- **Target behaviour (neutral):** Read-only scripts that print a result sheet: **V1** row counts; **V2** per-table and per-year checksums; **V3** highest ids and order number, orders by status, count with `ExportedToStockPilot IS NULL`, monthly totals; **V4** `OrderAudit` rows per year, first and last date, distinct `ChangedBy`, orphans, unmapped names; **V5** sequence value; **V6** collation, compatibility level, object lists; **V8** access checks; **V9** first-order time check. A second script lists every Delivered order whose invoice is **not** found at `{order year}/{invoiceNumber}.pdf` in storage (read-only; output to Julien Moreau). The scripts run on source and target and diff the sheets.
- **How to test:** run on identical databases (all equal); change one row in a copy (the check names the table and year); timings recorded in Rehearsal 1 (the plan assumes about 10 minutes per side on 55 GB).
- **4.8 on Windows App Service:** not applicable.
- **Depends on:** AC-10 (blob layout) for the invoice check. **Effort:** M. **Paired:** PAIR-04 (invoices), PAIR-08 (audit).

---

## 4. Tests to add, in one place

All new tests must run with `dotnet test` once AC-21 is done; until then they run in the existing test project on a Windows agent (RA-09). (source: BLK-09, ES-18)

| Area | Test | AC |
|---|---|---|
| Pricing | Guard test with fixed baskets (Gold and Standard customer, discount edges, negotiated price, rounding) | AC-01 |
| Orders | Submit when the logger throws after save: order saved once, user gets the order, draft cleared | AC-01, AC-07 |
| Store | Read order, save order with lines and audit row, change status, next order number, price lookup near midnight (real database from `001-schema.sql`) | AC-01, AC-11 |
| Configuration | No password in the connection string; no on-premises host name in checked-in files | AC-03, AC-05 |
| Identity | Claims principal gives lower-case UPN; missing claims fail closed; no direct `User.Identity.Name` use | AC-08 |
| Authorization | Viewer cannot change a status and no audit row is written; writer can | AC-09 |
| Invoices | Blob name `{year}/{invoiceNumber}.pdf`; `..`, `/`, `\`, null byte rejected on every system; missing gives 404; unreadable logged | AC-10 |
| Time | Business clock gives 00:30 local at 23:30 UTC; price lookup uses a passed date | AC-11 |
| Culture | `1234.5` shows as `1 234,50` with the chosen culture | AC-12 |
| Health | With `Health__CheckDatabase=true`: 200 healthy, 503 when the database fails. With `false`: 200 and **no database call**. Other actions still need sign-in | AC-13 |
| Draft | Survives restart; private to the user; expires at 60 minutes | AC-14 |
| Exchange contract | Golden files with accents and `;` in an address; no header on export, header on import | AC-15, AC-16, AC-17 |
| Exchange safety | Upload fails, nothing marked; commit fails after upload, next run completes; late-confirmed order not marked; repeated import changes nothing; one audit row per change | AC-16, AC-17 |
| Exchange clock | Spring-forward and autumn nights with an injected clock; `Exchange__Enabled=false` runs nothing | AC-18 |
| Parity | Allowed status steps in `Exchange` equal `OrderStatusRules` | AC-15 |
| Rejected file | A rejected import raises the agreed event or row (`ExchangeFileRejected`, name OPEN) and applies nothing | AC-17 |
| Cut-over scripts | Post-copy set is idempotent; carry-back keeps numbers and is idempotent; validation sheets diff clean on identical data | AC-24, AC-25, AC-26 |
| Framework | All 28 existing tests unchanged in assertions | AC-20, AC-21 |

---

## 5. Notes for the coordinator

**Line references corrected from the research file** (checked on 2026-12-01): `Tests.csproj` MSTest reference is `:41-45` (comment at `:41`, reference `:42-45`), not `:41-44`; `Web.csproj` package `HintPath` entries are `:45-73`, not `:57-74`. All other seams in the research were found as stated.

**Crosswalk from the Squad Lead's plan section 8 (review F-18).** The Lead's plan listed 17 changes; the delivered list is AC-01 to AC-26. Plan item to AC: 1 = AC-08; 2 = AC-09; 3 = AC-05; 4 = AC-06; 5 = AC-07; 6 = AC-10; 7 = AC-14; 8 = AC-11; 9 = AC-03 and AC-04; 10 = AC-13; 11 = AC-12; 12 = AC-15 to AC-19; 13 = AC-15 (parity test) and AC-18; 14 = AC-01; 15 = AC-02 and AC-23; 16 = AC-03; 17 = AC-15 to AC-17. AC-20 to AC-23 (ES-14 modernization) and AC-24 to AC-26 (cut-over scripts) are new. The delivered list is the one to follow; the Lead's plan carries the same crosswalk.

**Overlap to route:** `US-NET-075` and `US-NET-076` (`track-dotnet`, unplanned) fix audit gaps inside the SQL procedures; ADR-004, ADR-005 and ADR-013 move that logic into the Exchange jobs and retire the procedures (AC-17, AC-19). Decide one owner (OPN-14, PO-05).

**Gap:** no `track-dotnet` story covers staff roles for `ChangeStatus` (AC-09, BLK-07).

**Reconciliation 2026-12-01 (what changed in this list).** (1) AC-13: `/health` must not query the database in `tst` (cost: EUR 83.23 against 303.79 a month for the `tst` database); proposed switch `Health__CheckDatabase`. (2) AC-17: the rejected-file event name `ExchangeFileRejected` is OPEN. (3) AC-18: `Exchange__Enabled` is false by default in both environments. (4) New AC-24 (post-copy scripts, steps X1 to X3), AC-25 (carry-back script that keeps order numbers) and AC-26 (validation and invoice-year scripts), appended; AC-01 to AC-23 keep their numbers. (5) Items with **no** application change: DMS dropped and the time-limited Entra admin-group member for the BACPAC import (an operating step), the emergency-deployment exception (a rule, migration plan section 7.4), the slowest-copy gate (a rehearsal rule). (6) Link to the cost estimate: [`../migration/cost-estimate.md`](../migration/cost-estimate.md).

**Not in this list:** customer sign-in and company scoping (BR-01, `track-dotnet`); order-confirmation e-mail (no code sends mail today, BLK-14, OPN-16); language (BR-11); a second region (OPN-503).

## 6. Assumptions and OPEN items

| ID | **ASSUMPTION:** | Owner |
|---|---|---|
| AA-01 | Sizes S, M, L and the totals in section 2 | Ahmed Benali |
| AA-02 | `Microsoft.Data.SqlClient`, the Azure storage and identity libraries, `Microsoft.Extensions.Logging` and the Application Insights SDK run on .NET Framework 4.8 | Ahmed Benali |
| AA-03 | `User.Identity.Name` under App Service authentication may not hold the UPN, so the claims helper is needed | Ahmed Benali |
| AA-04 | `<authentication mode="None" />` is right for the deployed 4.8 build | Ahmed Benali |
| AA-05 | The pricing lookup effect between 00:00 and 02:00 local is the only residual effect with `WEBSITE_TIME_ZONE` alone | Ahmed Benali |
| AA-06 | Store tests can run against LocalDB on a Windows agent | Ahmed Benali |
| AA-07 | Two clean Azure nights with real orders are Tuesday 1 and Wednesday 2 June 2027 | Ahmed Benali |
| AA-08 | The setting name `Health__CheckDatabase` (the architect's proposal, not yet in the infrastructure code) and its values (`false` in `tst`, `true` in `prd`) | Ahmed Benali |
| AA-09 | File names of the cut-over scripts in `database/` (AC-24 to AC-26) and that they run as an Entra administrator, never with a stored password | Ahmed Benali |

| ID | **OPEN:** question | Owner |
|---|---|---|
| OPN-02 | Who owns these changes? | Ahmed Benali |
| OPN-12 | Which build is cut over, and the Entra tenant and app-registration settings | Ahmed Benali |
| OPN-506 | Artefact name (stand-in `orderdesk-web.zip`) and pipeline platform (DO-15) | Ahmed Benali |
| OPN-14, PO-05 | Owner of the exchange jobs and the audit-gap fix | Ahmed Benali, Lena Varga |
| RO-03, OPN-508, DO-23 | File contract: encoding, quoting, naming, empty file | Pieter Janssens |
| RO-08 | Does `Picking` mean "sent to StockPilot" (today) or "picking started"? The job keeps today's meaning | Pieter Janssens, Lena Varga |
| RO-10, OPN-19 | Invoice year rule; finance write path | Julien Moreau |
| RO-12 | Is the new audit "who" format acceptable for the 7-year trail? | Lena Varga |
| RO-13 | Culture, time zone and collation of the old servers | Ahmed Benali |
| OPN-505, OPN-601 | Who changes `DateTime.Now` and `GETDATE()` | Ahmed Benali |
| OPN-16 | Which system sends order confirmations | Ahmed Benali |
| R-HLTH | `/health` must not query the database in `tst`: application requirement and setting name for the team that does AC-13 | Ahmed Benali |
| R-EVT | Event name `ExchangeFileRejected` for the rejected-file alert (confirm with the team that writes the Exchange project) | Ahmed Benali |
| R-AUD (OPN-14) | Owner of the audit-gap fix: Exchange jobs or `US-NET-075` and `US-NET-076` | Ahmed Benali |
| MP-08 | Does SqlPackage import into the existing empty Bicep-created database with Entra authentication? Decides who owns the database resource (AC-24 depends on the outcome) | Ahmed Benali |

## 7. Traceability

| Blocker or requirement | Change |
|---|---|
| BLK-01 (sign-in, audit who) | AC-08, AC-22 |
| BLK-02 (connection) | AC-05 |
| BLK-03 (logging, failure mode) | AC-06, AC-07 |
| BLK-04 (invoices) | AC-10 |
| BLK-05 (draft session) | AC-14 |
| BLK-06 (time) | AC-11, AC-18 |
| BLK-07 (access) | AC-09 |
| BLK-08 (build) | AC-02, AC-23 |
| BLK-09 (tests) | AC-01, AC-21 |
| BLK-10 (settings) | AC-03 |
| BLK-11 (health) | AC-13 (and cost line T02 of the cost estimate) |
| BLK-12 (hardening) | AC-04 |
| BLK-13 (culture) | AC-12 |
| BLK-14 (SMTP settings, no code) | AC-03 (kept until OPN-16) |
| BLK-15 to BLK-18 (exchange host, schedule, sync) | AC-15, AC-16, AC-17, AC-18, AC-19 |
| BLK-19 (audit gaps and silent loss) | AC-16, AC-17, AC-24 (seed) |
| BLK-20 (status rules, freshness) | AC-15 (parity test), AC-18, AC-19 |
| BLK-21 (file contract) | AC-15, AC-16, AC-17 |
| BLK-22 (unknown database estate) | Assessment RO-15 (migration plan); AC-24, AC-25, AC-26 (scripts) |
| BLK-23 (collation, names) | AC-15, AC-16, AC-17 |
| ES-13 to ES-19 | Section 1; AC-15, AC-20 to AC-23 |
| CS-20 (pricing unchanged) | Section 1 rule 3; AC-01, AC-11, AC-21 |

## 8. Status

Status of this document: **complete for `depth=quick`**. 26 numbered changes (AC-24 to AC-26 appended in the second pass), every seam opened and checked. Sizes and platform behaviour marked **ASSUMPTION** need the owners above.

Status: complete
