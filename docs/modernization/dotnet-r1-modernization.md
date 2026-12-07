# Order Desk modernization notes: .NET Framework 4.8 to .NET 10 (release `dotnet-r1`)

| Field | Value |
|---|---|
| Track and release | `track-dotnet`, `dotnet-r1` (release tag `product/dotnet-r1`, local only) (source: ES-30, ES-31) |
| Date | 2026-12-06, `depth=quick`, written by the Squad Implementor (deliverable D3, ES-11) |
| Status of this document | Draft. Nobody has approved it. The business case says "Approved for discovery, not yet approved for build" (source: `docs/product/releases/dotnet-r1.md`). |
| Decision records | ADR-017 to ADR-021 in `docs/architecture/decisions/`, all **Proposed** (nobody has approved them) |
| Inputs read | Change records D1a and D1b, ADR-017 to ADR-021, the release and backlog files, the plan and research of 2026-12-06, and `docs/modernization/orderdesk-application-changes.md` (the Azure team's file, read only) |
| Not edited | `docs/modernization/orderdesk-application-changes.md`, the Azure ADRs (ADR-001 to ADR-016), the release and backlog files |

The Azure team and the .NET team write for the same application. Terms used here: **ADR** is an architecture decision record. **AC-xx** is a change item in the Azure team's file. **US-NET-xxx** is a story in the .NET backlog. **SDK-style** is the short project file format used by current .NET. **MVC** is the Model-View-Controller web pattern. **Entra ID** is Microsoft's sign-in service for staff (formerly Azure Active Directory). **OIDC** is OpenID Connect, the sign-in protocol used with Entra ID. **CI** is continuous integration, an automatic build on every change. (source: ES-01)

## 1. Summary and scope

Order Desk is the internal web application that staff use to look up customers, build orders, change an order's status and open invoices. Before this release it ran on .NET Framework 4.8 with ASP.NET MVC 5, Windows sign-in, the Windows Event Log, in-process session memory and a file share. None of these work well on Azure. (source: CS-01, CS-02, CS-04, CS-15, CS-16)

This release moves the whole application to **.NET 10 (`net10.0`)** and puts a small, replaceable "seam" in front of each thing that blocked a move to Azure. A seam is a place where the code asks for a service through an interface, so the real service can be swapped by configuration. **No pricing rule and no domain type was changed.** (source: ES-14, ES-19, CS-20, ADR-017)

In scope: the three existing projects (`Core`, `Web`, `Tests`), the solution file, tests, and decision records. **Out of scope:** any Azure resource, deployment, pipeline file, the StockPilot exchange, customer portal features, invoices in Azure Blob Storage, and real database or sign-in testing (source: ES-27, release section 5). Nothing was deployed, committed, pushed or tagged by this work.

Result in one line: the solution restores, builds with 0 errors and passes 100 tests on macOS with SDK 10.0.403 (92 at the end of D3, plus 8 added by the review follow-through D5, section 4.1). The unproven parts are listed in section 6, and they matter. (source: section 5)

## 2. What changed

### 2.1 Solution and projects

| Area | Change | Files | Reason |
|---|---|---|---|
| Solution | Still one solution with exactly three projects (`grep -c "^Project(" src/Northwind.OrderDesk.sln` prints `3`; same project IDs). `Tests` now references `Web` so tests can start the web application in-process. That is a project reference, not a new project. | `src/Northwind.OrderDesk.sln` | (source: ES-13, US-NET-002, ADR-017) |
| `Core` | SDK-style, `net10.0`; assembly name and version 3.4.0.0 moved from `AssemblyInfo.cs` into the project file. Packages: `Microsoft.Data.SqlClient` 7.1.2, `Azure.Identity` 1.21.0, `Microsoft.Extensions.Logging.Abstractions` 10.0.15, `Microsoft.Extensions.Options` 10.0.15. | `Northwind.OrderDesk.Core.csproj`; `Properties/AssemblyInfo.cs` deleted | (source: ES-14, US-NET-001) |
| `Web` | `Microsoft.NET.Sdk.Web`, `net10.0`; package `Microsoft.AspNetCore.Authentication.OpenIdConnect` 10.0.15. | `Northwind.OrderDesk.Web.csproj` | (source: ES-14, US-NET-007) |
| `Tests` | SDK-style, `net10.0`; `MSTest` 3.11.1, `Microsoft.NET.Test.Sdk` 18.12.0, `Microsoft.AspNetCore.Mvc.Testing` 10.0.15. The old reference to the Visual Studio install is gone, so `dotnet test` works from the command line. | `Northwind.OrderDesk.Tests.csproj`; `Properties/AssemblyInfo.cs` deleted | (source: ES-18, US-NET-003, ADR-017) |

Nullable reference types and implicit usings are switched **off**, so no source line had to change for them (source: ES-19, ADR-017 decision 1).

### 2.2 Core seams

| Seam | What it is | Files | Decision |
|---|---|---|---|
| Settings | `OrderDeskOptions` (section `OrderDesk`) with a validator that names the missing or wrong setting; the old `ConfigurationManager` calls are gone | `Core/Configuration/OrderDeskOptions.cs` | ADR-018 |
| Database connection | `SqlOrderDeskStore` now takes a connection string, a token provider and the options; `SqlConnectionFactory` builds the connection; `IAccessTokenProvider` with a default `Azure.Identity` implementation. SQL text is byte-identical. | `Core/Data/*` | ADR-018 |
| Invoices | `IInvoiceStore` (same two members); `InvoiceStore` takes the path from configuration; a blank path stops start-up | `Core/Invoices/*` | ADR-021 |
| Logging | `IErrorLogger` unchanged; `LoggingErrorLogger` writes through `ILogger<T>`; `EventLogErrorLogger` deleted | `Core/Logging/*` | ADR-019 |
| Clock | `IBusinessClock` (`Now`, `Today`) converting UTC to `Europe/Paris`; one added `OrderService` constructor, both old constructors kept | `Core/Services/BusinessClock.cs`, `OrderService.cs` | ADR-021 |
| Draft and user | `IDraftOrderStore` and `IUserContext`, interfaces only | `Core/Drafts/*`, `Core/Identity/*` | ADR-021, ADR-020 |

Not edited: `Core/Pricing/PricingService.cs` and `Core/Domain/*.cs`. (source: CS-20, ADR-017 decision 4)

### 2.3 Web port: ASP.NET MVC 5 to ASP.NET Core MVC

**Removed:** `Global.asax`, `Global.asax.cs`, `App_Start/*` (routes and filters), `Web.config`, `Views/Web.config`, `packages.config`, `Properties/AssemblyInfo.cs` and `Infrastructure/ServiceFactory.cs` (replaced by dependency injection, which is the built-in way to hand each class what it needs). Every use of `System.Web`, `Session[...]` and `HttpContext.Current` is gone (grep, section 5).

**Added:**

| File | Purpose |
|---|---|
| `Program.cs` | Start-up: settings checked at start, services, error handler, forwarded headers, data protection, cookies, sign-in, "everything needs sign-in" policy, global anti-forgery check, culture, the same route `{controller=Home}/{action=Index}/{id?}` |
| `appsettings.json`, `appsettings.Development.json` | The old `Web.config` settings, with no password; Development only sets a local invoice folder and no sign-in credential |
| `Infrastructure/WebOptions.cs`, `StaffAuthentication.cs`, `InMemoryDraftOrderStore.cs`, `RequestServices.cs` | Web settings and validators; Entra ID sign-in; draft store; signed-in user and unhandled-error logging |
| `Controllers/AccountController.cs`, `Views/Account/SignedOut.cshtml` | Sign in, sign out (POST only) and the signed-out page |
| `Models/ErrorViewModel.cs`, `Views/_ViewImports.cshtml` | Replaces the old error model; Razor imports from the old `Views/Web.config` |

**Changed:** `HomeController` (new `Error` action), `OrdersController` (constructor injection; `HttpNotFound` to `NotFound`; draft through `IDraftOrderStore`; 24-month cut-off from `IBusinessClock`; audit-name check), `Views/Shared/Error.cshtml` (generic text, no exception detail), `Views/Orders/Details.cshtml` (one line: `EnumHelper.GetSelectList` to `Html.GetEnumSelectList<OrderStatus>()`, ASSUMPTION A2), `Views/Shared/_Layout.cshtml` (sign-out button). `Content/site.css` moved to `wwwroot/Content/site.css`; the URL `/Content/site.css` is the same. `Views/Home/Index`, `Views/Orders/Index`, `Views/Orders/Draft`, `Models/DraftOrderInput` and `OrderListViewModel` are unchanged. (source: US-NET-007, US-NET-008, ES-19, ADR-017 decision 3)

### 2.4 Tests

| Area | Result |
|---|---|
| Original 28 tests (`OrderServiceTests` 9, `OrderStatusRulesTests` 4, `PricingServiceTests` 15) and the two fakes | Files **unchanged**. MSTest 3 keeps the same namespace, so not even a `using` line was edited. `[ExpectedException]` is kept, which produces 7 warnings (`MSTEST0006`), tolerated and not suppressed (DEC-1). |
| **New** `PricingGuardTests` (3), `SeamTests` (12) | The 15 new Core guard and seam tests: pricing edges (49/50/99/100 units, Gold at 1,000.00 versus 999.20, half-cent rounding), options, token seam, encryption defaults, logger adapter, business clock |
| **New** `Tests/Web/*` (57) | In-process web host with fakes: all actions, anti-forgery on every POST, deny by default, return-address rules, error page, culture, draft store (with the size cap), audit name, sign-in options, start-up failures |

(source: US-NET-003, US-NET-004, ADR-017 decision 5, ASM-602)

## 3. Azure-readiness blockers and the approach chosen

Each blocker is a reason the old build could not run on Azure. "Adopted" means the Azure team's record chose the same thing and this work follows it. "Refined" means this work follows it and adds to it. "Differs" means this work chose something else, for a reason given. The ADRs of this release are Proposed, so every row below still needs the owner's approval.

| Blocker | Approach chosen | Decision record | Relation to the Azure team's record |
|---|---|---|---|
| **Configuration** (`ConfigurationManager`, `Web.config`) | Options pattern; settings checked at start with the setting's name in the message; environment variable of the same name overrides the file | ADR-018 | **Adopted** (AC-03 intent: per-environment settings). **Differs** from AC-03 in one point: `appsettings.json` keeps `NWSQL01` and `smtp.northwind.local` as ordinary default values because US-NET-010 AC2 asks for the old names and values to move. They are not secrets. OPEN, see 9.2. |
| **Logging** (Windows Event Log) | `IErrorLogger` kept; `LoggingErrorLogger` over `ILogger<T>`; console by default; destination and level by configuration; one error entry per unhandled exception; no token or connection string logged | ADR-019 | ADR-008 decision 4 **adopted** (AC-06). Application Insights wiring left to the Azure team. AC-07 (logging failure must not fail a saved order) and AC-13 (`/health`) are **not added**: no approved story (OPEN-7). |
| **Data access** (Windows login to SQL Server) | `Microsoft.Data.SqlClient`; no password and no `Integrated Security` anywhere in `src`; token from `DefaultAzureCredential` set on the connection **only** when the connection string has no sign-in keyword; `Authentication=Active Directory Managed Identity` in the string is passed through untouched; encrypt and certificate trust only by explicit setting | ADR-018 | ADR-007 decision 5 and ADR-016 decision 7 **adopted**, **refined** by the token path. **Differs** in default: US-NET-011 asks for a token, ADR-007 proposes the keyword. Both work; which one Azure uses is OPEN. |
| **Session state** (draft order in `Session["DraftOrder"]`) | `IDraftOrderStore` with an in-memory implementation: one copy per signed-in name, 60-minute idle expiry (`DraftOrder:IdleMinutes`), at most `DraftOrder:MaxDrafts` (default 1000, **ASSUMPTION**, ASM-620) drafts, private to the user | ADR-021 | ADR-009 **adopted** (no cache, one instance, loss on restart accepted). **Gap recorded:** US-NET-017 AC2 is not met (section 6). |
| **Invoice storage** (`\\NWFS01\invoices`) | `IInvoiceStore` interface; the file-path implementation stays with its path checks; path from `OrderDesk:InvoiceSharePath`. No Blob code, no new credential. | ADR-021 | ADR-006 / AC-10 **refined**: this gives the interface a Blob store can plug into later (`dotnet-r3`). **Differs**: on Azure the share cannot be read without a stored credential, so invoices will not open until Blob (OPEN, see 9.2). |
| **Authentication** (Windows sign-in, `NORTHWIND\jsmith`) | In-code OIDC against Entra ID: authorization-code flow with PKCE, no secret setting, federated managed-identity credential, deny by default, local-only return addresses, sign-out by POST, name claim (`preferred_username`) as the audit "created by / changed by", refused if empty or over 100 characters | ADR-020 | ADR-007 decision 2 (no secret) **adopted**; decision 1 **refined** (in code, not App Service built-in authentication); decision 6 **differs** (name stored as issued, not lower-case with a mapping table). Group and assignment rules (decisions 3 and 4, AC-09) left to Azure. |
| **E-mail** (SMTP settings) | The three settings (`SmtpHost`, `SmtpPort`, `OrderConfirmationFrom`) moved to `appsettings.json` with old values. **No send code exists in the application, so none was written.** | ADR-018 | **Differs** from AC-03 (host name in a file; see above). OPEN: does confirmation e-mail exist at all (OPEN-10). |

Other decisions in the same records: ADR-017 fixes the baseline (`net10.0`, three projects, ASP.NET Core in place, MSTest 3.11.x, fakes only). It **refines** ADR-001 (the runtime is a parameter; this fixes what `net10.0` runs) and **does not adopt** ADR-013 (a fourth `Exchange` project). ADR-021 also sets the business clock and **differs** from ADR-011 decision 3 and AC-11: `GETDATE()` in SQL is not changed, because US-NET-022 AC4 forbids it. (source: ADR-017, ADR-021, US-NET-022, LB-05)

## 4. Behaviour kept

* **Pricing and domain are unchanged.** `git diff --exit-code HEAD -- src/Northwind.OrderDesk.Core/Pricing src/Northwind.OrderDesk.Core/Domain` exits 0 (re-run on 2026-12-06). (source: CS-20, ES-19)
* **The 28 original test assertions are unchanged.** The five original test and fake files show no difference from the last commit, and the assertion-line diff check (lines that are not `using`) prints 0 lines. The test counts are still 9 + 4 + 15 = 28 `[TestMethod]`.
* **New tests are extra, not replacements.** The 15 new Core tests (3 pricing guard + 12 seam) and the 57 new Web tests are new. 28 + 15 + 57 = 100.
* SQL text in `SqlOrderDeskStore`, the route, the stylesheet URL, the Portal channel omission in the draft page (ASSUMPTION A3) and the "any signed-in staff member may change status" rule are as before. View markup is **not** all as before: apart from one helper line in `Details`, the layout gained a "Sign out" control and the error page gained a 404 variant and a "Reference:" line (see "Known small differences"). (source: ES-19, ADR-017 decisions 3 and 4, ADR-020 decision 7)

Known small differences: the culture on the old server is undocumented, so the pinned `fr-FR` is an assumption; the thousands separator in `fr-FR` amounts is U+202F in current .NET and U+00A0 on .NET Framework (looks the same, differs as a character); unknown URLs now ask anonymous users to sign in (302) instead of showing a 404. (source: D1b deviations 6 and 8) Also new and visible to users (review finding M-03): a **"Sign out" button** (a POST form) in the header of every signed-in page, a **"Page not found" variant** of the error page for status 404, and a **"Reference:" line** on the error page. The 4.8 error page covered only the 500 case.

### 4.1 Review follow-through (D5, 2026-12-06)

The closing review (`reviews/2026-12-06/dotnet-r1-review.md`, 0 Critical, 1 High, 8 Medium, 12 Low) was followed up with the smallest changes. The change record is `changes/2026-12-06/dotnet-r1-d5-review-fixes-changes.md`. What changed for a reader of this document: the draft store is capped (`DraftOrder:MaxDrafts`, default 1000, least recently used dropped first; **ASSUMPTION:** 1000 is a safety cap, not a sized capacity, owner Ahmed Benali, see ASM-620 in section 9.1); `OrderDesk:OrderHistoryMonths` and `DraftOrder:IdleMinutes` have no in-code default and stop start-up when missing (the committed `appsettings.json` supplies 24 and 60); `OrderDesk:InvoiceSharePath` holds the legacy plain path `\\NWFS01\invoices` again (a path, no credential), and `appsettings.Production.json` blanks it so a Production environment must supply it; `AllowedHosts` is empty in the committed file and start-up stops outside Development when it is empty or `*`; the `Testing` environment name is no longer special (a test host registers `TestHostMarker`, which configuration cannot do); a `common`, `organizations` or `consumers` authority stops start-up. **Limit (not verified):** an environment whose name is neither `Development` nor `Production` (for example a custom `tst`) does not load `appsettings.Production.json`, so it keeps the legacy share path unless its own settings replace it.

**Closing re-review 2 (D6/D7, text only).** The second review (`reviews/2026-12-06/dotnet-r1-review-2.md`, Pass-With-Findings, 0 Critical, 0 High, 3 Medium, 6 new Low) confirmed 100 of 100 tests passing (`dotnet test src/Northwind.OrderDesk.sln`). D7 changed text only (no file under `src/`, `infra/` or the release and backlog files): the Kestrel evidence is labelled as pre-D5 (R2-01), the US-NET-016 test counts are the real ones (R2-04), ADR-017 expects 100 passed (R2-05) and the 1000 cap is labelled an assumption (R2-06). The remaining items are recorded as OPEN-18 to OPEN-21 (R2-02, R2-03, R2-07, R2-08, R2-09) and section 9.3 (carried-forward Lows). Story totals are unchanged: **13 Enabled, 9 Partly, 0 Not met**.

## 5. How it was verified

All commands ran on macOS (Darwin) with .NET SDK **10.0.403**, from the repository root, on 2026-12-06. I re-ran them for this document; the figures below are from that run.

| Command | Result |
|---|---|
| `dotnet restore src/Northwind.OrderDesk.sln` | "All projects are up-to-date for restore." (packages were already restored) |
| `dotnet build src/Northwind.OrderDesk.sln` | Build succeeded, **0 Error(s)**. The incremental run showed 0 warnings. `dotnet build src/Northwind.OrderDesk.sln --no-incremental` showed **7 Warning(s)**, all `MSTEST0006` (`[ExpectedException]`), 0 Error(s). All three projects target `net10.0`. |
| `dotnet test src/Northwind.OrderDesk.sln` | **Passed! Failed: 0, Passed: 100, Skipped: 0, Total: 100** (D5 re-run; 92 at the end of D3) |
| `dotnet test src/Northwind.OrderDesk.sln --no-build --filter "FullyQualifiedName~Tests.Web"` | Passed: 57, Total: 57 (50 at the end of D3) |

Other checks:

* **Core untouched where it must be:** `git diff --stat HEAD -- src/Northwind.OrderDesk.Core/Pricing src/Northwind.OrderDesk.Core/Domain` prints nothing and `git diff --exit-code` exits 0.
* **Original tests untouched:** `git diff --stat HEAD` over the five original files prints nothing; assertion-line diff count 0.
* **No old Windows pieces left (text search, `bin/` and `obj/` excluded):** `System.Web|ConfigurationManager|HttpContext.Current|EventLog` over `Web`: no match. `System.Web|ServiceFactory|Session[|Global.asax` over `src`: no match. `ConfigurationManager|System.Configuration|System.Data.SqlClient|EventLog` over `src`: one hit, `Tests/Web/OrderDeskWebFactory.cs`, which is `StaticConfigurationManager`, an IdentityModel type and not the old API.
* **No secret patterns:** `Password=|Pwd=|Integrated Security|AccountKey=|SharedAccessKey=|ClientSecret|client_secret` over `src`: no match. This is a one-off search; the repository has no repeatable check (US-NET-012, section 7).
* **Real web server (Kestrel) probe (historical evidence from D3, before the D5 fixes; not re-run on the current build; review R2-01):** started `Northwind.OrderDesk.Web.dll` from the `Web` folder in the `Testing` environment (an environment name that had a special meaning in D3 and has none since D5, finding M-06) with settings given as environment variables (a public Microsoft authority, a dummy client ID, no real sign-in). Anonymous `GET /`, `/Orders?customerId=100`, `/Orders/Details/1` and `/Nope/Nope` each returned **302** to `https://login.microsoftonline.com/common/oauth2/v2.0/authorize?...`; `/Account/SignedOut` and `/Content/site.css` returned **200**; the log held 0 lines with `bearer`, `access_token` or `id_token`. The process was stopped afterwards. Started from the repository root instead, the application stopped at start-up with `Setting 'ConnectionStrings:OrderDesk' is not configured` (the settings file was not found), which is the intended fail-closed behaviour. The D1b run also showed start-up stopping with named messages for `OrderDesk:InvoiceSharePath` and `Authentication:Staff:Authority`. **Read this bullet as pre-D5 evidence only.** It does not describe the current code: since D5 the committed `AllowedHosts` is empty and, outside Development and outside a test host, start-up stops when it is empty or `*`, so a new probe must set `AllowedHosts` (for example as an environment variable) and must not rely on the `Testing` name. No Kestrel probe was run in D5 or D7; the sign-in redirect and anonymous-access results are therefore **not verified on the current build** (the in-process test host checks the same behaviour in tests).
* **Publish:** `dotnet publish src/Northwind.OrderDesk.Web -c Release -o <temporary folder>` succeeded during D1b (folder removed afterwards; not repeated now).

## 6. Not proven, and limits

* **No Windows and no Linux run.** Everything ran on macOS only. Tests passing here say nothing about the other two systems. (source: R7, ES-18)
* **No real Entra ID sign-in.** There is no tenant or app registration. The 302 to the Microsoft address proves only that anonymous users are redirected. Token exchange, the real managed-identity credential and the real `preferred_username` content are unproven; the sign-in tests use a test-only handler. (source: NFR-04, US-NET-019, R5)
* **No real SQL Server.** `SqlOrderDeskStore` runs against fakes; the SQL text is unchanged but was not executed. `AzureIdentityAccessTokenProvider` is compiled, not exercised. (source: ASM-602, LB-15)
* **No `net48` build.** The old build is not kept and could not be run here (no Windows). Behaviour is compared from the old source and the 28 tests, not by running version 4.8. (source: ADR-017)
* **Rendering is not compared** with a captured .NET 4.8 page. The views were ported syntax-only and checked as text in the test host, not in a real browser. (source: R2)
* **Draft orders are lost on restart, patch or deployment.** US-NET-017 AC2 ("a store created again over the same backing store keeps the draft") is **not met**. The store is correct for one running instance only. (source: ADR-021 decision 2, ADR-009)
* **No CI build file** and no failure-case run for US-NET-005 AC2 (changing one pricing assertion on a throw-away copy). **No repeatable secret check** (grep only).
* Time zone `Europe/Paris` and the sign-in discovery call need time-zone data and a CA certificate bundle on the host; not verified on Windows or in a container. `Microsoft.Data.SqlClient` 8.0.0 exists and was not tried; 7.1.2 is used.
* Data-protection keys are not encrypted at rest when written to a folder, and persisting them to a chosen folder was not exercised. (The Kestrel probe also wrote default keys to `~/.aspnet/DataProtection-Keys` under the user profile, outside the repository; this is framework default behaviour and the files hold no repository data.)

## 7. Release stories enabled

"Enabled" means the story's intent is met and shown by a test or check in this repository. "Partly" means a stated part is missing. "Not met" means nothing useful exists. **ASSUMPTION:** status is judged from the D1a/D1b change records and my own reading of the acceptance criteria of US-NET-005, 006 and 012; the product owner or reviewer should confirm each before closing a story (owner: Lena Varga). Result: **13 Enabled, 9 Partly, 0 Not met** (after the review of 2026-12-06 moved US-NET-010, 015 and 018 from Enabled to Partly; M-04). (source: ES-02, ES-31)

| Story | Status | One-line evidence | BR / NFR |
|---|---|---|---|
| US-NET-001 Core SDK-style `net10.0` | Enabled | `Core.csproj` is SDK-style `net10.0`; build 0 errors | none |
| US-NET-002 One solution, three projects | Enabled | `grep -c "^Project("` = 3 | none |
| US-NET-003 Tests on `net10.0`, 28 tests unchanged | Enabled | 28 `[TestMethod]`, assertion diff 0 lines, all pass | none (CS-20) |
| US-NET-004 Pricing guard test | Enabled | `PricingGuardTests`, 3 tests pass | none (CS-20) |
| US-NET-005 Build on every change | Partly | The two commands exit 0 locally; **no build definition file** (tool is OPN-602); failure case not run | none |
| US-NET-006 Publish named artefact | Partly | `dotnet publish` succeeded (D1b); **artefact name `orderdesk-web` is a stand-in** (OPN-506), no pipeline step | none |
| US-NET-007 Host Web on ASP.NET Core, same URLs | Enabled | Same route and `/Content/site.css`; probe 200; `Global.asax`, `Web.config` removed | none |
| US-NET-008 Port controllers and views, dependency injection | Enabled | `ServiceFactory` deleted; 17 flow tests cover all 9 actions | none (CS-20) |
| US-NET-009 Anti-forgery, sign-in default, error page | Enabled | Global check; every POST tested without token = 400; deny-by-default test; generic error page | none |
| US-NET-010 Options pattern | Partly | Validators name the setting; start-up stop shown in probe. D5 fixed the gaps the review found (legacy `InvoiceSharePath` value restored; missing `OrderHistoryMonths` stops start-up, tested); **not yet re-reviewed or confirmed by the product owner** | NFR-05 |
| US-NET-011 Database connection without a password | Partly | No credential in `src`; token seam tested with a fake; **real token not exercised** | NFR-05 |
| US-NET-012 No-secret check | Partly | One-off grep: no match; **no repeatable check in the repository** | NFR-05 |
| US-NET-013 Logger seam over `ILogger<T>`, Event Log removed | Enabled | `LoggingErrorLogger`; `EventLogErrorLogger` deleted; seam test | none |
| US-NET-014 Unhandled web errors logged | Enabled | Exactly one Error entry per failure (test); no exception detail on the page | none |
| US-NET-015 Log destination and level by configuration | Partly | Levels are in `appsettings.json` and the console is the default; **no test reads `Logging:LogLevel` or the no-configuration default (AC1, AC3 not shown)**; other destinations are Azure's | none |
| US-NET-016 Draft saves and restores without loss | Enabled | JSON round-trip and store tests: 5 of the 15 tests in `DraftAndIdentityTests.cs` (round trip, store and the two size-cap tests added in D5), plus 3 option tests in the same file; the other 7 cover identity, audit and OIDC | none |
| US-NET-017 Replaceable, per-user draft store | Partly | Interface and per-user privacy tested; **AC2 (survive a new store) not met** | none (C-05) |
| US-NET-018 Idle draft expires after 60 minutes | Partly | Idle-expiry test with a controllable clock; zero, negative and missing setting stop start-up (tests, D5). **Not yet re-reviewed or confirmed by the product owner**; the setting is named `DraftOrder:IdleMinutes`, not `DraftTimeoutMinutes` | none |
| US-NET-019 Entra ID sign-in for staff | Partly | In-code OIDC, PKCE, probe 302; **no real sign-in**, tenant and credential OPEN | NFR-04 |
| US-NET-020 Signed-in name as "created by / changed by" | Enabled | Name claim trimmed; empty or over 100 characters refused before save (tests); claim content assumed | NFR-04, NFR-08 |
| US-NET-021 Sign out, refuse outside return address | Enabled | POST with token only; `https://evil.example/`, `//evil.example/`, `/\evil.example`, `javascript:` all refused (tests) | NFR-04 |
| US-NET-022 One clock in the business time zone | Enabled | 2027-01-15 23:30 UTC gives 2027-01-16 00:30; SQL clock calls unchanged (AC4) | none (CS-20) |

Coverage of identifiers, using the release's own words: **NFR-05** is covered on the code side only partly, because the repeatable check (US-NET-012) is missing and the token path is unproven. **NFR-04** is partly covered (staff only; customer sign-in is `dotnet-r2`). CS-20 is protected. (source: release section 4)

## 8. How to run locally

Requirements: .NET SDK 10.0.x. No secret is needed or stored.

```
dotnet restore src/Northwind.OrderDesk.sln
dotnet build   src/Northwind.OrderDesk.sln
dotnet test    src/Northwind.OrderDesk.sln
```

To run the web application, start it **from the `src/Northwind.OrderDesk.Web` folder** (so `appsettings.json` is found) and give these settings by environment variable (double underscore for a colon) or by .NET user secrets:

| Setting | Required | Value |
|---|---|---|
| `ConnectionStrings:OrderDesk` | Yes (already in `appsettings.json`: server, database, application name only) | No password. A real database also needs an identity that can log in (ADR-018). |
| `OrderDesk:InvoiceSharePath` | Yes | A folder path. `appsettings.json` holds the legacy `\\NWFS01\invoices` (a plain path, no credential); `appsettings.Development.json` sets `invoices`; `appsettings.Production.json` blanks it, so a Production environment must supply its own value or start-up stops. |
| `AllowedHosts` | Yes outside Development | The public host name(s), separated by `;`. Empty in `appsettings.json`; `*` only in `appsettings.Development.json`. Start-up stops outside Development when it is empty or `*`. |
| `Authentication:Staff:Authority` | Yes | Absolute https address of the Entra ID tenant (for example `https://login.microsoftonline.com/<tenant>/v2.0`). The tenant's own authority is required; `common`, `organizations` and `consumers` stop start-up. |
| `Authentication:Staff:ClientId` | Yes | The app registration's client ID |
| `Authentication:Staff:CredentialType` | No | `FederatedIdentity` (default, managed identity) or `None` (Development only; start-up fails otherwise). There is no client-secret setting. |
| `OrderDesk:OrderHistoryMonths`, `DraftOrder:IdleMinutes` | Yes (supplied by `appsettings.json`: 24 and 60) | No in-code default; a missing value stops start-up naming the setting. |
| `OrderDeskWeb:Culture`, `OrderDeskWeb:DataProtectionKeyPath`, `OrderDeskWeb:KnownProxies`, `OrderDeskWeb:KnownNetworks`, `DraftOrder:MaxDrafts`, `OrderDesk:BusinessTimeZoneId`, `OrderDesk:SqlEncrypt`, `OrderDesk:SqlTrustServerCertificate` | No | Defaults: `fr-FR`, framework default, none, none, 1000 (**ASSUMPTION**, ASM-620), `Europe/Paris`, unset, unset |

```
cd src/Northwind.OrderDesk.Web
ASPNETCORE_ENVIRONMENT=Development \
Authentication__Staff__Authority=<tenant authority> \
Authentication__Staff__ClientId=<client id> \
dotnet run
```

A missing or invalid setting stops the application at start with a message naming the setting. Production needs a persistent data-protection key folder outside the repository and a Production-grade credential; neither is set here. (source: ADR-018, ADR-020 decision 4)

## 9. OPEN items and assumptions

### 9.1 Assumptions (ES-03)

| ID | **ASSUMPTION:** | Owner who can confirm |
|---|---|---|
| ASM-601 | The business time zone is `Europe/Paris`. | Ahmed Benali |
| RA-05 | Azure SQL Database runs on UTC, so "price valid today" (`GETDATE()`) can differ from the Paris date for one or two hours around midnight. Not measured. | Ahmed Benali |
| RA-13 | Draft orders are not order data, so NFR-06 does not cover them and losing them on restart is acceptable. Acceptance not yet recorded. | Lena Varga |
| A2 | `Html.GetEnumSelectList<OrderStatus>()` renders the same options as the old `EnumHelper.GetSelectList`. Compiled and tested as text; not compared with a 4.8 page. | Ahmed Benali |
| A3 | The Portal channel omission in `Draft.cshtml` is intended and kept. | Lena Varga |
| A5 | There is exactly one running instance after the move. | Ahmed Benali |
| P1 | `Microsoft.AspNetCore.Authentication.OpenIdConnect` is acceptable in place of `Microsoft.Identity.Web`. | Ahmed Benali |
| P2 | `Tests` referencing `Web` does not count as a new project (ES-13). | Ahmed Benali |
| RO-13 | The pinned culture `fr-FR` (the Azure team's AC-12 proposal) matches the old server. The old culture is undocumented. | Lena Varga, with Ahmed Benali |
| ASM-620 | `DraftOrder:MaxDrafts = 1000` is a safety cap against unbounded memory use, not a sized capacity. It was chosen without a count of signed-in staff; at the cap the least recently used draft is dropped silently and that user's next draft request returns to Home without a message (review R-new-a). | Ahmed Benali |
| ASM-616 | The `preferred_username` claim carries the user principal name or e-mail address and fits in 100 characters. Not checked (no tenant). | Ahmed Benali |
| Status | The story statuses in section 7 are correct. | Lena Varga |

### 9.2 OPEN items (ES-04)

| ID | **OPEN:** question | Who can answer |
|---|---|---|
| OPEN-1 (OPN-02, OPN-12), **azure-r3** | Which build does `azure-r3` cut over, 4.8 or `net10.0`? May `azure-r1` run the new build? If Azure deploys 4.8 first, none of these seams are in it. Also: the Entra app registration, tenant, redirect address, the credential (federated identity or certificate), "assignment required", and the tenant-specific authority address (the code now rejects `common`, `organizations` and `consumers`; whether Entra would issue tokens for other tenants under a multi-tenant authority was never tested). | Ahmed Benali (Azure track) |
| OPEN-3 (OPN-506), **azure** | What does the .NET build hand to the deploy pipeline (artefact name and format)? `orderdesk-web` is a stand-in. | Ahmed Benali |
| OPEN-4 (OPN-602) | Which CI tool and syntax? No build file exists. | Ahmed Benali |
| OPEN-5 (OPN-601, OPN-505, OPN-701), **azure** | Does "price valid today" stay on database time (`GETDATE()`)? If the database stays in UTC, who changes it and in which release? Should OPN-505 and OPN-601 merge? | Ahmed Benali |
| OPEN-6 (OPN-603), **azure** | Where are drafts kept in production, without a second order database (C-05) and without a cache (ES-21)? Where are data-protection keys kept, and are they encrypted? Decide before any second instance. | Ahmed Benali |
| OPEN-7 | Do AC-07 (a logging failure must not fail a saved order) and AC-13 (`/health`, no database query in `tst`) become stories? Without `/health`, the Azure health check has nothing to call. | Ahmed Benali, with the Azure track |
| OPEN-8 (RO-12, RO-13) | Final audit "who" format (ADR-007 lower-case with a mapping table, or the claim as issued, ADR-020) and the staff culture. | Lena Varga |
| OPEN-9 (DO-07), **azure and dotnet-r3** | Who writes invoices once `NWFS01` goes away, and which year rule is right (order year or invoice year, RO-10)? | Julien Moreau, Ahmed Benali |
| OPEN-10 | Does an order confirmation e-mail exist, and who owns SMTP? No send code exists. | The Order Desk owner (IT team, person not named); Ahmed Benali to name them |
| OPEN-11 | Provenance of release status and tag wording (research LB-19 to LB-21); not edited here. | Lena Varga |
| OPEN-12 | A test run against a real database (AC-01) belongs to a later release. | Ahmed Benali |
| OPEN-13 | Who may change an order's status (AC-09)? No role check was added. | Lena Varga |
| OPEN-14 | Whether the draft key should be an immutable user ID (`oid`) instead of `preferred_username` (needs a Core `IUserContext` change). The key is also case-sensitive (ordinal): a change of letter case in the claim starts a new, empty draft (review L-06). | Ahmed Benali |
| OPEN-15 | Retention of the chosen log destination (the log line carries the signed-in name). ADR-008 proposes 30 days. | Lena Varga, with Ahmed Benali |
| OPEN-16, **azure** | Revisit ADR-013 (fourth `Exchange` project) now that `Core` targets `net10.0`; it needs an ES-13 record. | Ahmed Benali |
| OPEN-17, **azure** | Confirm per-environment values for the SQL server and SMTP host (ADR-016 decision 7), and whether App Service for Linux is acceptable for this build (not verified). **Also (review M-05, M-08):** the Azure environment must set `AllowedHosts` to the public host name(s) (start-up stops otherwise), `OrderDesk:InvoiceSharePath` (blank in `appsettings.Production.json`) and, if a TLS-terminating platform proxy sits outside loopback, `OrderDeskWeb:KnownProxies` or `OrderDeskWeb:KnownNetworks` for it. Without that the app ignores the proxy's `X-Forwarded-Proto`, `Request.Scheme` stays `http` and the HTTPS redirect may repeat (**unverified**; no proxy was available). The container also needs tzdata and a CA bundle (section 6). | Ahmed Benali |
| OPEN-18 (review R2-02), **residual risk** | The `Development` environment name still switches off protections: it accepts `CredentialType=None`, skips the `AllowedHosts` check, skips HSTS and the HTTPS redirect, and shows the developer exception page (stack traces); `appsettings.Development.json` ships in the publish output with `AllowedHosts: *` and `CredentialType: None`. No present exposure (the IaC sets no `ASPNETCORE_ENVIRONMENT`), a configuration risk. **Recommended guard (not written; code change in a later pass):** refuse the Development environment when the App Service site-name variable (`WEBSITE_SITE_NAME`) is set, keep `appsettings.Development.json` out of the publish output, add a validator test for it; the Azure track also sets `ASPNETCORE_ENVIRONMENT` explicitly (OPEN-19). | Owner: Squad Implementor (code); Ahmed Benali (accepts the risk until then) |
| OPEN-19 (review R2-03), **azure** (cross-track handoff, read only, `infra/` not edited here) | `infra/azure/orderdesk/modules/web.bicep` would not start this build: it sets `OrderHistoryMonths` as a top-level key, which does not bind (the name is `OrderDesk__OrderHistoryMonths`; the 24 comes only from `appsettings.json`); and it sets none of `OrderDesk__InvoiceSharePath`, `AllowedHosts`, `Authentication__Staff__Authority`, `Authentication__Staff__ClientId` or `ASPNETCORE_ENVIRONMENT`. `Invoices__BlobEndpoint` and `Invoices__Container` are not read by this build. `authsettingsV2` turns on App Service built-in authentication, which could run alongside the in-code sign-in (untested); `KnownProxies` and `KnownNetworks` are not set (OPEN-17). Not a defect in the .NET code; the release cannot run in Azure from the IaC as written. | Ahmed Benali (azure-migration track) |
| OPEN-20 (review R2-07), **residual risk** | The tenant check accepts an authority with no tenant segment (for example `https://login.microsoftonline.com`): the empty segment is not in the alias list, so start-up passes and the failure appears at sign-in time (found by reading the code, not executed). Recommended fix: also refuse an empty tenant segment and add an empty-tenant case to the authority test. Also open (R2-08): US-NET-010 AC3 names the value `abc` and no test covers it (only the missing value is tested); add a test that expects a start-up message containing `OrderDesk:OrderHistoryMonths`. | Squad Implementor; Ahmed Benali |
| OPEN-21 (review R2-09), **azure** | The invoice-share fail-fast works only in an environment named exactly `Production` (the only place `appsettings.Production.json` loads). An environment named `tst` or `prd` (ES-23) keeps `\\NWFS01\invoices` from `appsettings.json`, so **tst and prd environments must override `OrderDesk__InvoiceSharePath`** or set `ASPNETCORE_ENVIRONMENT=Production`. Optional code guard: refuse the legacy UNC path when the environment is neither Development nor Production. | Ahmed Benali (azure track); Squad Implementor if the code guard is chosen |

### 9.3 Deferred Lows carried forward (review 1 and 2, none re-graded)

Deferred with reasons in the D5 record; each is still present. L-06 (case-sensitive draft key) is closed as text (OPEN-14) and L-08 is closed in code.

| ID | Deferred item | Route |
|---|---|---|
| L-01 | Count-based "nothing changed" assertions (`SecurityTests.cs`, `OrderDeskFlowTests.cs`) should compare against a count snapshot. | Squad Implementor |
| L-02 | Loose group-separator regex in `ErrorAndCultureTests.cs`; pin the exact `fr-FR` separator (blocked by A2 / OPEN-8). | Squad Implementor; Lena Varga |
| L-03 | Stale "Seam only in this stage" comment in `Core/Drafts/IDraftOrderStore.cs`. | Squad Implementor |
| L-04 | The status drop-down options are not pinned by a test (A2 stays open). | Squad Implementor |
| L-05 | No CSP, `frame-ancestors` or `X-Content-Type-Options` headers; optional middleware with a test. | Ahmed Benali |
| L-07 | Synchronous token call per connection open in `AzureIdentityAccessTokenProvider`; async path in a later release. | Ahmed Benali |
| L-09 | Squad accounting files (`consumption-sessions.json`, `history/*.md`) are untracked and not git-ignored. **Do not run `git add -A`**; stage named paths only, or add them to `.gitignore` (lead). | Squad lead |
| L-10 | Plan placeholder row `DEC-2 \| Conflicts \| See rows LB-xx below` should be removed. | Plan owner |
| L-11 | `docs/product/releases/dotnet-r1.md` line 74 says "full for the code side" for NFR-05 while US-NET-012 is Partly (OPEN-11). | Lena Varga |

None of the items blocks building `dotnet-r1`. OPEN-1, OPEN-5 and OPEN-6 must be answered before `azure-r3` is approved (source: release section 6). (source: ES-04, ES-31)

---
Track tag: `track-dotnet`. Release tag: `dotnet-r1`. (source: ES-30, ES-31)
