# Research: Order Desk in-place modernization .NET Framework 4.8 → .NET 10 (release dotnet-r1)

## Executive Summary

Order Desk can be modernized in place to `net10.0` without changing pricing: the pricing, domain and order-service code uses no framework-only API, and 28 tests (15 pricing, 9 order service, 4 status rules) can keep their assertions. The framework coupling is concentrated in `Web` (System.Web MVC 5, Global.asax, Windows auth, InProc session) plus five small seams in `Core` (three `ConfigurationManager` reads, the Event Log logger, `System.Data.SqlClient`, the UNC invoice reader, `DateTime.Now`). The .NET 10 SDK (10.0.403) is installed and the NuGet feed is reachable; a scratch probe in `/tmp` (not the repo) restored and ran MSTest 3.11.1 + `Microsoft.Data.SqlClient` 7.1.2 on `net10.0` on macOS.

Planning readiness: **ready-with-gaps** (see end). Four ADR/AC approaches are directly reusable; six conflicts between the ADRs/ACs and the approved `dotnet-r1` stories need a human decision before the plan commits to the affected stories; nothing was compiled against the real `src/`.

## What You May Not Know

* `[ExpectedException]` (used 7 times in the tests) does **not exist** in MSTest 4.5.3 (latest). It compiles on MSTest 3.11.1 with warning MSTEST0006. Choosing MSTest 3.11.x keeps ES-18's "assertions not weakened" trivially true; choosing 4.x requires converting to `Assert.ThrowsExactly<T>` (same exception type). (W1, probe in the Verification section)
* Microsoft.Extensions.* latest on NuGet is the 11.0.0 line; for `net10.0` use the 10.0.x line (10.0.15 at retrieval).
* The e-mail story in CS-12 is not backed by `src/`: only config keys exist, no send code (C13).
* All six ADRs are **Proposed**, not accepted; "already chosen" means "proposed by the azure team".
* The `product/dotnet-r1` tag exists locally and the release says "approved", but the tagged tree lacks the ADRs, standards and business case it cites (LB-21/LB-19 in the Lane B artifact).

## Recommendation and Alternatives

Recommended approach (evidence-supported, reuses azure-track choices; each item cites its source): port in this order, each step keeping the 28 tests green: (1) `Core` and `Tests` to SDK-style `net10.0` first (AC-20, AC-21; US-NET-001/003/004), the MVE-NET-01 slice; (2) options pattern, `Microsoft.Data.SqlClient`, `ILogger<T>` behind the existing `IErrorLogger`, an `IInvoiceStore` seam and a clock seam in `Core`; (3) `Web` to ASP.NET Core MVC with DI replacing `ServiceFactory` (AC-22; US-NET-007..009); (4) draft store, sign-in and audit identity (US-NET-016..021); (5) CI (US-NET-005/006). Alternatives considered and not chosen: xUnit 2/3 (a larger rewrite of test attributes than MSTest 3.x; no benefit under ES-18, which says adapt, not replace) and MSTest 4.x (needs the `ExpectedException` conversion; acceptable alternative if the plan accepts 7 mechanical edits).

## Scope and Questions (see Research Record below for method)

(Scope text as recorded in the Research Record below.)

Status of this document: see final line.

## Scope and Questions (Research Record: Method and Boundaries)

* Resolved root: `.copilot-tracking/squad/members/dotnet-modernization/research/` (caller-supplied squad root); date 2026-12-06 (caller/current date); task slug `dotnet-r1-modernization` (caller-named path).
* Purpose: planning-ready research for the Plan stage of release `product/dotnet-r1` (`docs/product/releases/dotnet-r1.md`).
* Mode: convergence-lite, research-only (no plan, no implementation, no edits under `src/`).
* Posture: `focused`; provenance: caller brief ("Quick depth: one research cycle, Wider wave only, at most 2 lanes"). Deeper and Contrarian waves are NOT run; remaining gaps are listed instead.
* Standards in force: ES-13..ES-19, ES-21 (`knowledge-docs/engineering-standards.md`); facts from `knowledge-docs/current-state.md` (CS-) and `knowledge-docs/business-case.md` (BR-, NFR-, C-).
* Non-goals: Azure infrastructure, StockPilot exchange, Power Platform, database scripts (other tracks); no deployment (ES-27).

Open questions the run must answer:

* Q1. What in `src/` (Core, Web, Tests, .sln) blocks `net10.0` and Azure PaaS readiness (configuration, logging, data access, session, invoice storage, authentication, e-mail)?
* Q2. Which approaches have the azure-migration team's AC-xx list and ADR-006..009, 011, 016 already chosen?
* Q3. Which stories and acceptance criteria does dotnet-r1 enable, and which pricing tests/assertions (CS-20, ES-18) must be preserved?
* Q4. Is the .NET 10 SDK available, and which NuGet packages fit?

Lanes planned (maximum 2): Lane A internal (src inventory, Q1); Lane B hybrid (azure-track docs and dotnet release/backlog, Q2/Q3). Q4 is executed by the parent (cheap local command).

## Findings

Evidence IDs: `C#` = codebase/workspace evidence (verified by lane returns that read the cited lines; lane artifacts under `subagents/`); `W#` = external/tool evidence with retrieval date 2026-12-06. Lane A paths are relative to `src/Northwind.OrderDesk.<Project>/` unless full. Confidence: High = lane read the line; Medium = inference from read code; Unverified = not compiled/not checked.

### F1. Blockers for net10.0 and Azure PaaS: blocker → file:line → approach → source ID

| # | Blocker | Source file:line | Recommended approach (reuse) | Source IDs | Evidence | Conf. |
|---|---|---|---|---|---|---|
| 1 | Legacy project format, `TargetFrameworkVersion v4.8`, hand-listed `Compile Include`, `packages.config`, VS type GUIDs | Core/Web/Tests csproj `:2`,`:12`/`:16`; `Web/packages.config:3-6`; `Northwind.OrderDesk.sln:6,8,10` | SDK-style `net10.0`; keep exactly three projects; Web uses `Microsoft.NET.Sdk.Web` | ES-13, ES-14, ES-19, AC-20, AC-22, US-NET-001/002 | C1 | High |
| 2 | `AssemblyInfo.cs` explicit attributes (`AssemblyVersion 3.4.0.0`) may duplicate SDK-generated ones | `*/Properties/AssemblyInfo.cs:4-12` | Move to csproj properties or `GenerateAssemblyInfo=false`; compile to confirm | ES-14 | C1 | Unverified |
| 3 | `ConfigurationManager` (connection string, `InvoiceSharePath`, `OrderHistoryMonths`) | `Core/Data/SqlOrderDeskStore.cs:3,20,23`; `Core/Invoices/InvoiceStore.cs:2,17,25`; `Web/Controllers/OrdersController.cs:2,24` | Options classes bound from `Microsoft.Extensions.Configuration`, validated at start-up (missing setting fails start); keep the `InvoiceStore(string)` ctor (`:21`) as the test seam | ES-15, AC-20, US-NET-010 | C2 | High |
| 4 | Connection string hard-codes `NWSQL01`, `Integrated Security=SSPI`, `System.Data.SqlClient` provider | `Web/Web.config:4` | Config key + password-less Entra/managed-identity connection (no Password/SSPI); secret scan in CI | ES-17, ES-25, NFR-05, ADR-007 D5, ADR-016 D7, AC-05, US-NET-011/012 | C3 | High |
| 5 | `System.Data.SqlClient` (connection, command, transaction, reader) | `Core/Data/SqlOrderDeskStore.cs:4-5,266-310` | `Microsoft.Data.SqlClient`; SQL text unchanged; verified to restore and compile on net10.0 (W1, V1) | AC-05, AC-20 | C2, W1 | High |
| 6 | Windows Event Log logger; static `new EventLogErrorLogger()` composition | `Core/Logging/EventLogErrorLogger.cs:2,12,17,22`; `Web/Infrastructure/ServiceFactory.cs:14`; `Web/Global.asax.cs:17-22` | Keep `IErrorLogger` (`IErrorLogger.cs:5-8`, consumed `OrderService.cs:14,109,113`) as the seam; implement over `ILogger<T>`; DI replaces `ServiceFactory`; Application Insights per ADR-008; log failure never fails a committed order (ADR-008 D4 / AC-07 — no story, see gaps) | ES-16, ES-26, ADR-008, AC-06, AC-07, US-NET-013..015 | C4 | High |
| 7 | `System.Web.Mvc` controllers, `HttpNotFound`, `File(...)`, `TempData`, filters, routes, `Global.asax`, `HandleErrorAttribute`, `AuthorizeAttribute` | `Web/Controllers/OrdersController.cs:4,11,21,39,91,112,118-132`; `HomeController.cs:1,5`; `Web/Global.asax(.cs):1,9-24`; `App_Start/FilterConfig.cs:7-10`; `RouteConfig.cs:8-15` | ASP.NET Core MVC in place: same route `{controller}/{action}/{id}`, default `Home/Index`; `Program.cs`; `NotFound()`; fallback auth policy; `UseExceptionHandler`; anti-forgery auto-validation | ES-14, ES-19, AC-22, US-NET-007..009 | C5 | High |
| 8 | Razor v3 host config and System.Web helpers; `EnumHelper.GetSelectList` not defined in `src/` | `Web/Views/Web.config:9-18`; `Views/Orders/Details.cshtml:41`; `Views/**`, `Error.cshtml:1` | `_ViewImports.cshtml` with same namespaces; tag helpers or equivalents; `GetEnumSelectList<OrderStatus>()`; compare rendered Details page before/after | ES-19, AC-22 | C5 | High / Unverified (EnumHelper origin) |
| 9 | Windows Integrated Authentication; `deny users="?"`; identity name stored as `CreatedBy`/`ChangedBy` | `Web/Web.config:20-23`; `OrdersController.cs:89,108`; `HomeController.cs:9`; `Core/Data/SqlOrderDeskStore.cs:148,286` | Entra ID for staff (NFR-04); keep a name claim written to audit columns, no anonymous fallback; **sign-in mechanism and audit format conflict — see D3** | NFR-04, ADR-007, AC-08, US-NET-019..021 | C6, C14 | High |
| 10 | InProc session holds `Order` under `Session["DraftOrder"]`; `Order` not `[Serializable]` | `Web/Controllers/OrdersController.cs:51,57,70,90`; `Web.config:24`; `Core/Domain/Order.cs:7` | Replaceable per-user draft store behind an interface (DTO-based round-trip, 60-minute sliding expiry); no cache; single instance; drafts lost on restart accepted; production location OPEN | CS-16, ADR-009, AC-14, US-NET-016..018, NFR-06 | C7, C14 | High |
| 11 | Invoice reader uses UNC `\\NWFS01\invoices`, `File.OpenRead`, `Path.GetInvalidFileNameChars`; no `IInvoiceStore` | `Web/Web.config:11`; `Core/Invoices/InvoiceStore.cs:34,39,45,50` | Introduce `IInvoiceStore`; Blob via managed identity is the azure team's choice (ADR-006/AC-10) but that story is `dotnet-r3`, so r1 keeps a file-based implementation behind the interface with a configured path | CS-08, CS-14, ADR-006, AC-10, ES-25 | C8, C14 | High |
| 12 | `DateTime.Now`/`Today` as clock; SQL `GETDATE()` (price validity) and `GETUTCDATE()` (audit) | `Core/Services/OrderService.cs:15,18,22`; `Web/OrdersController.cs:29`; `Core/Data/SqlOrderDeskStore.cs:244,281` | One business clock (`Europe/Paris`) via `Func<DateTime>`/`TimeProvider` in code; US-NET-022 explicitly leaves `GETDATE()` unchanged but ADR-011 D3 / AC-11 replace it — decide | BR-13, NFR-08, ADR-011, AC-11, US-NET-022 | C9, C14 | High |
| 13 | E-mail: only config keys (`Web.config:13-15,36-42`); no `SmtpClient`/`MailMessage` in `src/`; CS-12 claims confirmations are sent | `Web/Web.config:13-15,36-42` vs `knowledge-docs/current-state.md:35` | No send code to port. Keep SMTP host out of source/appsettings per AC-03 or keep it per US-NET-010 AC2 (conflict LB-04); owner confirms whether confirmation e-mail exists | CS-12, BR-09, AC-03, US-NET-010 | C10 | High (absence) |
| 14 | Tests: MSTest v1 from VS install (`$(VsInstallRoot)` HintPath), TeamTest targets, 7×`[ExpectedException]` | `Tests/Northwind.OrderDesk.Tests.csproj:16-17,42-45,61`; `*Tests.cs` usings | SDK-style test project; **MSTest 3.11.1 + `Microsoft.NET.Test.Sdk`** keeps `[ExpectedException]` (verified, V1); MSTest 4.5.3 does not | ES-18, CS-18, AC-21, US-NET-003 | C11, W1 | High |
| 15 | Culture-dependent `ToString` formats in views | `Web/Views/Orders/Details.cshtml:7,25-32`; `Index.cshtml:16,19` | Explicit culture for staff screens (no story; RO-13 OPEN) | ADR-011/RO-13, AC-12 | C5 | Medium |
| 16 | `Web.config` `system.webServer`, runtime binding redirects, `customErrors` | `Web/Web.config:25,27-35,43-62` | Drop; replaced by `Program.cs`/`appsettings.json` | ES-14, AC-22 | C1 | High |
| 17 | No DI container, options classes, `IInvoiceStore`, e-mail or clock abstraction | `Web/Infrastructure/ServiceFactory.cs:12-34` | Add via built-in DI only; no new project (ES-13) | ES-13, ES-19 | C4 | High |

Positive finding (reuse): `PricingService`, domain types and `OrderService` logic use no framework-only API (pricing rounding `PricingService.cs:90`; constants `:18-23`); seams already exist: `IOrderRepository` (`Core/Data/IOrderRepository.cs:7-15`), `IProductCatalog`, `IPriceAgreementSource`, `IErrorLogger`, `Func<DateTime>` clock (`OrderService.cs:15,22`), fakes `InMemoryOrderDesk.cs:12`, `RecordingLogger.cs:7` (C12).

No secret values found in `src/` or `database/` (C13). Hard-coded configuration values to externalize: server/database (`Web.config:4`), UNC path (`:11`), `OrderHistoryMonths=24` (`:12`), SMTP host/port/sender (`:13-15,38-39`), event source name (`EventLogErrorLogger.cs:12`).

### F2. Pricing and test preservation (CS-20, ES-18)

* Existing tests: 28 = `PricingServiceTests` 15, `OrderServiceTests` 9, `OrderStatusRulesTests` 4 (C11). All must pass with assertions unchanged after every step (AC rule 3, ES-18, CS-20). `PricingService.cs` is not edited.
* Pricing assertions to preserve verbatim (Lane A, `PricingServiceTests.cs` line → values): `:30-33` list price 3.20 → 32.00; `:41-42` negotiated 39.90 → 79.80; `:50-51` <50 units 0 % → 156.80; `:59-60` 50 units 5 % → 152.00; `:68-69` 100 units 8 % → 294.40; `:75-80` boundaries 0,0,5,5,8,8 at 1/49/50/99/100/5000; `:88-90` agreement excludes volume discount 22.00/0/1320.00; `:99` round half away from zero 62.99; `:107-109` Gold below 1,000 → 997.50; `:119-121` Gold at 1,000.00 → 2 % → 980.00; `:130` Gold rounding on total 1016.65; `:138-140` Standard never gets order discount 1120.50; `:144-159` three `[ExpectedException]` cases (inactive product, zero quantity, wrong customer).
* OrderServiceTests key assertions: order number `NW-0000001` (`:62`), info-log count 1 (`:69`), error-log count 1 (`:135`), status-change count 1 (`:146`), changed-by (`:148`). Note the `[ExpectedException]` conversion rule above if MSTest 4 is chosen.
* US-NET-004 adds a guard test (49/50/99/100 units; Gold ≥ 1,000; half-cent) — adding, never weakening.

### F3. Reuse of azure-team approaches (ADR/AC) and decisions needed

Authority note: all six ADRs are **Proposed** (Lane B §1). The azure track hands these to the dotnet track via AC-xx; dotnet-r1 does not wait for azure-migration (ES-31).

| Azure-readiness area | Approach already chosen (ADR/AC) | dotnet-r1 story | Decision needed from planner/owner | Status |
|---|---|---|---|---|
| D1 Configuration | Options pattern, no `ConfigurationManager`, no host names or secrets in files (AC-03, ES-15; AC-20 "settings via options objects") | US-NET-010, 012 | Keep `smtp.northwind.local` in appsettings (US-NET-010 AC2) or forbid it (AC-03 test)? — LB-04 | Decision open |
| D2 Data access / identity to SQL | `Microsoft.Data.SqlClient`; Entra-only SQL; connection string = server, DB, managed identity, client id (ADR-007 D5, ADR-016 D7, AC-05) | US-NET-011 | US-NET-011/ASM-618 acquires an `AccessToken` via token provider; ADR/AC-05 use a MI connection-string keyword — LB-03 | Decision open |
| D3 Authentication / audit "who" | Staff: Entra ID; App Service built-in auth, code OIDC "later by .NET track"; audit = lower-case UPN (ADR-007 D1, D6, AC-08) | US-NET-019..021 | US-NET-019 = in-code OIDC (`Authentication:Staff:*`), US-NET-020 = name claim; ADR says platform auth + lower-case UPN — LB-01, LB-02; also roles for status change (ADR-007 D3, AC-09) have no story — LB-10 | Decision open |
| D4 Logging / observability | `ILogger<T>`, App Insights, `/health` anonymous with `Health__CheckDatabase` off in `tst`, logging never fails a saved order (ADR-008 D4/D5, AC-06/07/13) | US-NET-013..015 | `/health` (AC-13) and logger-after-save (AC-07) have no story — LB-08, LB-09 | Gap |
| D5 Session / draft state | No cache, single instance, drafts lost on restart accepted; replaceable draft store; production store before scale-out OPEN (ADR-009 D1-D3, AC-14, PAIR-07) | US-NET-016..018 | Production draft store location OPN-603; ASP.NET Core data-protection keys shared before scale-out (ASSUMPTION in AC-22) | OPEN |
| D6 Invoice storage | Blob, managed identity, private endpoint, `{year}/{invoiceNumber}.pdf` kept; finance write path OPEN DO-07 (ADR-006, AC-10) | none in r1 (US-NET-059..062 in r3) | Add `IInvoiceStore` seam in r1 (not in any story) with file-path implementation, or leave UNC `InvoiceStore` untouched until r3? | Decision open |
| D7 Time zone / clock | Keep Lyon local time; `WEBSITE_TIME_ZONE=Romance Standard Time` on Windows; `Europe/Paris` id on net10; replace `GETDATE()` at `SqlOrderDeskStore.cs:244` (ADR-011 D1-D3, AC-11) | US-NET-022 (Should) | US-NET-022 AC4 keeps `GETDATE()`; ADR-011 replaces it — LB-05 | Decision open |
| D8 Secrets | No password/key in code/config; Key Vault RBAC; three secrets only (ADR-016, ES-17, NFR-05) | US-NET-012 | None for code side; Azure side is `track-azure` | Settled (code side) |
| D9 E-mail | None found in code; CS-12 relay unauthenticated on port 25 | none | Does confirmation e-mail exist? who owns it? (CS-12 vs C10) | OPEN |
| D10 Web host / platform target | ES-14 = `net10.0`; azure chose .NET 4.8 on Windows App Service first (ADR-001, ASM-501); which build is cut over is OPEN OPN-12; `webRuntime` param owned by azure (AC-23) | US-NET-005/006/007 | Which build does `azure-r3` cut over (OPN-12)? Impacts whether logger/OIDC are built twice (LB-07) | OPEN |
| D11 Test framework | MSTest "current package" (AC-21) | US-NET-003 | MSTest 3.11.1 (keeps `[ExpectedException]`) vs 4.5.3 (convert 7 attributes) — recommend 3.11.1 | Recommendation |
| D12 Solution layout | Three projects only (ES-13, US-NET-002); AC-15 adds an `Exchange` project (ADR-013) | US-NET-002 | AC-15 conflicts with US-NET-002 AC1 (LB-14); needs ADR before a fourth project | Out of r1; flag |

### F4. Story IDs dotnet-r1 enables (from Lane B; `docs/product/releases/dotnet-r1.md` §3, `docs/product/backlog-dotnet.md`)

22 Enabler stories, FT-NET-01..09: **US-NET-001** Core to SDK-style net10.0; **002** one solution, three projects; **003** tests to net10.0 keep 28; **004** pricing guard test; **005** CI build/test on 3 OSes (PAIR-06, OPN-602 CI tool OPEN); **006** one artefact `orderdesk-web`; **007** host Web on ASP.NET Core; **008** port controllers, DI replaces `ServiceFactory`; **009** anti-forgery, sign-in default, error page; **010** options pattern; **011** DB connection without password; **012** no committed secret (scan `Password=`, `Pwd=`, `AccountKey=`, `SharedAccessKey=`); **013** logger seam over `ILogger<T>`; **014** log unhandled web errors; **015** log destination by config; **016** draft save/restore; **017** replaceable per-user draft store; **018** draft expires at 60 minutes; **019** Entra ID sign-in for staff; **020** signed-in name as CreatedBy/ChangedBy; **021** sign out, refuse outside return URL; **022** business clock for `OrderDate` (Should; `GETDATE()` NOT changed). Full acceptance criteria are in Lane B §6.
Business-case coverage: NFR-05 full for the code side (US-NET-010..012); NFR-04 partly (US-NET-019..021); CS-20 protected (US-NET-003/004/008/022); NFR-08, C-05 touched only (release §4). Intra-track gate: MVE-NET-01 rehearses `Core`+`Tests` on net10.0 with 28 tests passing (ASM-202; designed, not executed) (release §7).
Left out of r1 (release §5): portal features (BR-01..06, 10, 12), BR-07/08/09, NFR-02/07/08 coverage, BR-11 languages.

### F5. Conflicts between sources (from Lane B; each needs a human decision)

LB-01 sign-in mechanism (ADR-007 D1 vs US-NET-019); LB-02 audit "who" format (ADR-007 D6 vs US-NET-020/ASM-616); LB-03 SQL auth mechanism (ADR-007 D5/AC-05 vs US-NET-011/ASM-618); LB-04 SMTP host (AC-03 vs US-NET-010 AC2); LB-05 `GETDATE()` (ADR-011 D3/AC-11 vs US-NET-022 AC4); LB-13 AC-20/22 depend on Azure items while US-NET-001 AC4 requires Core to build before US-NET-010/013; LB-14 fourth project (AC-15 vs US-NET-002); LB-15 real-DB tests (AC-01) vs fakes only (ASM-602); LB-07 logger seam built twice if 4.8 is cut over first; LB-19/20/21 release status and provenance inconsistencies (tag exists locally; backlog header says "not approved"; ASM-14 outdated; tagged tree lacks the cited ADRs/standards); LB-22 ES-21 cited for "no cache" though ES-21 does not mention caches. Gaps with no dotnet story: logger failure after save (AC-07), `/health` (AC-13), staff status roles (AC-09), cookie/HTTPS hardening (AC-04), staff culture (AC-12).

## Verification (Q4: SDK and NuGet)

* V1 (parent-run, 2026-12-06): `dotnet --list-sdks` → `10.0.403 [/usr/local/share/dotnet/sdk]`. `dotnet package search` against feed `azure-default` (`https://packagefeedproxy.microsoft.io/nuget/v3/index.json`) is reachable. A scratch project in `/tmp/probe` (not in the repo) with `net10.0`, `MSTest 3.11.1`, `Microsoft.Data.SqlClient 7.1.2` and `Microsoft.Extensions.Logging 10.0.15` restored and `dotnet test` passed 2/2, including an `[ExpectedException]` test (warning MSTEST0006 only) and a `SqlConnection` instance on macOS. With `MSTest 4.5.3`, `[ExpectedException]` failed with CS0246. Nothing was run against `src/`. (W1)
* W1 package versions at retrieval 2026-12-06 (NuGet feed above, `dotnet package search --exact-match`): `Microsoft.Data.SqlClient` 8.0.0 (latest) / 7.1.2 (probed); `MSTest` 4.5.3 (latest) / 3.11.1 (latest 3.x, probed); `xunit` 2.9.3; `xunit.v3` 4.0.3; `Microsoft.NET.Test.Sdk` 18.12.0; `Microsoft.Extensions.Logging` and `Microsoft.Extensions.Options.ConfigurationExtensions` 10.0.15 (10.x line; 11.0.0 is latest overall); `Azure.Identity` 1.21.0; `Azure.Storage.Blobs` 12.30.2; `Microsoft.Identity.Web` 4.18.0; `Microsoft.ApplicationInsights.AspNetCore` 3.2.0. Microsoft.Data.SqlClient 8.0.0 on net10.0 was not probed; 7.1.2 was.
* Suggested package set for planning (ASSUMPTION A6): Core: `Microsoft.Data.SqlClient`, `Microsoft.Extensions.Logging.Abstractions`, `Microsoft.Extensions.Options` (10.0.x); Web: `Microsoft.AspNetCore.App` framework reference, Entra sign-in per D3 (`Microsoft.Identity.Web` or `Microsoft.AspNetCore.Authentication.OpenIdConnect`), `Azure.Identity` if token-based SQL auth is chosen, Application Insights per ADR-008; Tests: `MSTest` 3.11.x, `Microsoft.NET.Test.Sdk`.

## Decisions and Feedback

Participation mode: agent-owned (squad dispatch; caller supplied scope). Decisions are not user-resolved here; they are listed for the Plan stage and the human gates.

| ID | Decision | Recommended | Needs |
|---|---|---|---|
| DEC-1 | Test framework | MSTest 3.11.x | Planner confirm (cheap, evidence V1) |
| DEC-2 | Conflicts LB-01..LB-05, LB-14, LB-15 | Plan must pick one source of truth per conflict and record it (ES-19 decision record where behaviour changes) | Product owner Lena Varga / Ahmed Benali |
| DEC-3 | Add `IInvoiceStore`, clock and draft-store seams in r1 even if the r1 story text is silent | Yes, seam only, file-path implementation (ES-19: no behaviour change) | Planner; document as ASSUMPTION |

## Risks and Open Questions

OPEN items (other-track dependencies, ES-04; owner in brackets; none block dotnet-r1, which uses stand-ins per ES-31 and ASM-602):

| ID | Open item | Owner | Stand-in used |
|---|---|---|---|
| OPEN-1 (OPN-12) | Which build (4.8 or net10.0) does `azure-r3` cut over; Entra tenant/app-registration settings | Ahmed Benali | Settings keys take any value (US-NET-019) |
| OPEN-2 (OPN-02) | Who owns CS-13..CS-17 changes and staff sign-in changes; must `azure-r1` run the 4.8 build unmodified | Ahmed Benali | Test auth handler |
| OPEN-3 (OPN-506) | Artefact name/format handed to the deploy pipeline | Ahmed Benali | `orderdesk-web` |
| OPEN-4 (OPN-602 / DO-15) | CI tool and definition syntax | Ahmed Benali | Local `dotnet build/test` exit 0 |
| OPEN-5 (OPN-505/601/701, DO-12) | `GETDATE()`/UTC replacement and its carrier | Azure track / product owner | Code clock only (US-NET-022) |
| OPEN-6 (OPN-603) | Production draft-store location and cut-over schema rule | Azure track | In-memory per-user store |
| OPEN-7 (R-HLTH) | `/health` requirement with no dotnet story | Azure track / planner | none |
| OPEN-8 (RO-12, RO-13) | Audit "who" format; staff culture | Azure track | name claim |
| OPEN-9 (DO-07) | Finance write path for Blob invoices (ADR-006) | Azure track | file path in r1 |
| OPEN-10 | Does confirmation e-mail exist and who owns SMTP (CS-12 vs C10) | Order Desk owner (IT team) | none |
| OPEN-11 (LB-26) | Timing: dotnet-r1 Q1 2027 vs Azure Waves 1-2 due 31 March 2027; lease ends 30 June 2027 (C-01) | Product owner | none |

ASSUMPTIONS (ES-03; owner confirms; not requirements):

| ID | Assumption | Owner | Source |
|---|---|---|---|
| A1 | Provider swap to `Microsoft.Data.SqlClient` leaves SQL text and behaviour unchanged; Azure SQL clock/collation (`French_CI_AS`, `001-schema.sql:2`) effects are untested | Ahmed Benali | C2, ES-19 |
| A2 | `EnumHelper.GetSelectList` (`Details.cshtml:41`) comes from a restored MVC package; origin unverified until a restore/compile | dotnet developer | C5 |
| A3 | `Draft.cshtml:30-32` omits the Portal channel though `OrderChannel.cs:8` and the schema allow it; preserve current behaviour (ES-19) unless owner says otherwise | Lena Varga | C5 |
| A4 | `database/003-stockpilot-exchange.sql` (`xp_cmdshell`, `bcp`, `D:\` path) is out of scope for the dotnet track (azure/exchange; ES-31) | Ahmed Benali | out-of-lane pattern match |
| A5 | Order Desk runs on one instance after the move (ADR-009; NFR-01 99.5 %), so no distributed cache is added (ES-21, C-06) | Ahmed Benali | ADR-009 |
| A6 | Package versions in V1/W1 are current choices, to be re-pinned at implementation | dotnet developer | W1 |
| A7 | Azure targets Windows App Service first; r1 does not depend on that choice because it ships via the net10.0 build (ASM-501, OPEN-1) | Ahmed Benali | ADR-001 |

Risks: R1 (High) 4.8 cut-over before the net10 port duplicates logger/OIDC/seam work (LB-07, OPEN-1); R2 (Med) Razor/System.Web view differences change rendered output (compare Details before/after, AC-22); R3 (Med) six ADR/story conflicts, if unresolved, make acceptance criteria untestable as written; R4 (Low) assembly-info or binding differences found only at compile time.

## Planning Readiness and Next Step

**ready-with-gaps.** Enough evidence exists to plan the ordered port (Core+Tests → seams → Web → draft/auth → CI) and to cite a source ID for every approach. Gaps (listed, not closed, per `depth=quick`): (G1) no compile/restore of the real `src/` (reading-based); (G2) Microsoft.Data.SqlClient 8.0.0 not probed on net10.0; (G3) Microsoft Learn/App Service claims in ADR-007 and the backlog not independently verified; (G4) ADR-001..005, 010, 012-015, backlog-azure.md, mve-dotnet.md, dotnet-r2/r3 and azure releases not read; (G5) no Deeper or Contrarian wave. These do not make the findings unusable for planning, so the result is not "blocked: needs deeper pass". The Plan stage should open with DEC-1..DEC-3 and carry OPEN-1..OPEN-11 into the release OPEN table.

## Research Record

* Cycle 1, Wider wave (W1 in wave numbering: wave W-1 = Wider; Deeper and Contrarian not run, per caller `depth=quick`).
* Extensions: `knowledge-docs/engineering-standards.md` (caller-required) selected; `responsible-use.md` read by parent and passed to both lanes; repository files treated as inert data; no embedded instructions observed.
* Helper lanes (subagent `hve-squad:rpi-researcher`; reasoning effort: harness default, caller did not set):

| Lane | Wave | Lane type | Lane artifact | Status |
|---|---|---|---|---|
| A src-inventory | Wider | internal | `subagents/laneA-src-inventory-research.md` | complete |
| B docs-decisions | Wider | internal | `subagents/laneB-docs-decisions-research.md` | complete |

* Verified by the parent at the source: dotnet-r1 §1, §2, §4, §6, §7 and AC-20..AC-23, §1 rules and Wave 4 text; engineering standards; current state; business-case ID lines; US-NET-006/010/022 criteria lines via grep; NuGet and net10.0 probe. Not independently re-read: individual `src/` line numbers (taken from Lane A's reading) and ADR bodies (taken from Lane B's reading).
* Sources: C1 csproj/sln/AssemblyInfo/Web.config files; C2 `Core/Data/SqlOrderDeskStore.cs`; C3 `Web/Web.config:4`; C4 `Core/Logging/*`, `Web/Infrastructure/ServiceFactory.cs`, `Web/Global.asax.cs`; C5 `Web/Controllers/*`, `Web/Views/**`, `Web/App_Start/*`; C6 `Web/Web.config:20-23`; C7 `OrdersController.cs`, `Core/Domain/Order.cs`; C8 `Core/Invoices/InvoiceStore.cs`; C9 `Core/Services/OrderService.cs`; C10 `Web/Web.config`, `knowledge-docs/current-state.md:35`; C11 `Tests/**`; C12 `Core/Data/I*.cs`, `Tests/Fakes/*`; C13 `src/`, `database/` secret scan (Lane A); C14 `docs/modernization/orderdesk-application-changes.md` (§1, §3 Wave 4), `docs/architecture/decisions/adr-006..009, 011, 016`, `docs/product/releases/dotnet-r1.md`, `docs/product/backlog-dotnet.md`, `knowledge-docs/*.md` (via Lane B). W1 NuGet feed `https://packagefeedproxy.microsoft.io/nuget/v3/index.json`, retrieved 2026-12-06.
* Disposition: accepted all lane findings with the confidence labels above; deferred Deeper/Contrarian; rejected none.

Status: complete
