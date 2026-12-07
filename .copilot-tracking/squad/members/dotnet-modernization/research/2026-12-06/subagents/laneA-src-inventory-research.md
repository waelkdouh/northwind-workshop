# Lane src-inventory (internal): .NET Framework blockers in src/ for net10 and Azure PaaS

* Cycle 1 · Wave: Wider · Lane type: internal (workspace evidence) · Lane: src-inventory
* Repo: `/Users/waelkdouh/Demos/northwind-workshop` · Research date: 2026-12-06
* Parent primary artifact (preflight only, not written by this lane): `.copilot-tracking/squad/members/dotnet-modernization/research/2026-12-06/dotnet-r1-modernization-research.md`
* Status: **Complete** (bounded internal lane). Read-only: no build, package restore, or test run. The only filesystem change made by this lane is the `subagents/` folder and this file.

## Response Format summary

* Status: Complete
* Question: Q1 framework-only APIs per project with file:line; Q2 exact locations; Q3 reusable abstractions; Q4 existing tests and PricingServiceTests assertions; Q5 secrets and hard-coded values; Q6 Azure PaaS readiness blockers by area.
* Stop reason: sources covered (see Method and scope).

## How to read the labels

* **[fact]**: read in the file at the cited path and line.
* **[inference]**: my reading of the facts. Not checked by compiling or running code.
* **[unverified]**: general .NET, ASP.NET Core, MSTest, or Azure knowledge that this lane did not check (no external sources are permitted here), or an input that is missing.
* "Suggested replacement" is a pointer for the caller to verify. It is not a recommendation or a decision.
* Row numbers are local to this artifact. They are not canonical C# or W# identifiers.
* Paths in each table are relative to the base named above it.

## Method and scope

Read in full (view tool), line numbers confirmed with grep -n:

* `src/Northwind.OrderDesk.sln`
* Core (`src/Northwind.OrderDesk.Core/`): csproj plus 19 .cs files (Data 4, Domain 8, Invoices 1, Logging 2, Pricing 1, Services 1, Properties 1).
* Web (`src/Northwind.OrderDesk.Web/`): csproj, `Web.config`, `Views/Web.config`, `packages.config`, `Global.asax`, `Global.asax.cs`, and 22 files in total (App_Start 2, Controllers 2, Infrastructure 1, Models 2, Views 7, Content 1, Properties 1, Global.asax and Global.asax.cs, plus the config files above).
* Tests (`src/Northwind.OrderDesk.Tests/`): csproj plus 6 .cs files (3 test classes, 2 fakes, AssemblyInfo).
* 49 files under `src/` in total (matches the glob count).
* `database/001-schema.sql`: read in full, for schema and types against `SqlOrderDeskStore`.
* `database/002-sample-data.sql`: INSERT column lists only (lines 3, 9, 17). Column lists match the store's column lists.
* `database/003-stockpilot-exchange.sql`: pattern match only. Out of lane (StockPilot, a non-goal). See Conflicts and gaps.
* `knowledge-docs/current-state.md` and `knowledge-docs/engineering-standards.md`: read for IDs and line numbers only.
* Not read (excluded): `docs/modernization/orderdesk-application-changes.md`, ADRs, and other docs.
* Read-only grep sweeps over `src/` and `database/`: configuration, EventLog, SqlClient, System.Web and session, identity, SMTP and mail, time, MSTest, serialization, secrets, async, DI, telemetry, options. Zero matches for: `SmtpClient`, `MailMessage`, `System.Net`, `[Serializable]`, `async`/`await`, `Microsoft.Extensions`, `IOptions`, `ILogger`, `TimeZone`, `ApplicationInsights`, `OpenTelemetry`. Secret scan: no password, key, token, or secret values (see section 4).

## Suggested sources (for the caller to read and verify)

| Source | What it appears to contain | Why it seems relevant | Confidence |
|---|---|---|---|
| `src/Northwind.OrderDesk.Web/Web.config` | connection string, appSettings, system.web, system.webServer, system.net, runtime | config keys, Windows auth, InProc session, SMTP, UNC share | High |
| `src/Northwind.OrderDesk.Web/Controllers/OrdersController.cs` | MVC controller: session, TempData, HttpNotFound, File, identity, config reads | most System.Web coupling in one file | High |
| `src/Northwind.OrderDesk.Core/Data/SqlOrderDeskStore.cs` | ADO.NET data access, ConfigurationManager, GETDATE and GETUTCDATE | SqlClient, config, server clock | High |
| `src/Northwind.OrderDesk.Core/Invoices/InvoiceStore.cs` | UNC invoice path, System.IO | invoice storage blocker | High |
| `src/Northwind.OrderDesk.Core/Logging/EventLogErrorLogger.cs` | Windows Event Log writes | logging blocker (ES-16) | High |
| `src/Northwind.OrderDesk.Web/Infrastructure/ServiceFactory.cs` | static composition root | reusable seams and static wiring | High |
| `src/Northwind.OrderDesk.Tests/Northwind.OrderDesk.Tests.csproj` | MSTest v1 from the VS install | test-run blocker (ES-18) | High |
| `src/Northwind.OrderDesk.Tests/PricingServiceTests.cs` | 15 pricing tests | CS-20 assertions to preserve | High |
| `src/Northwind.OrderDesk.Core/Pricing/PricingService.cs` | pricing rules, constructor seams, rounding | framework-free logic to keep | High |
| `src/Northwind.OrderDesk.Web/Northwind.OrderDesk.Web.csproj` | legacy MVC project, IIS Express, VS targets | project format blocker | High |
| `database/001-schema.sql` | DDL for tables, sequence, types | schema matches the store's SQL; column types | Medium |
| `knowledge-docs/current-state.md` (line 35) | CS-12 e-mail claim | conflicts with src/ (no send code found) | Medium |

## Section 1. Framework-only APIs and patterns by project (Q1, Q2)

### 1.1 Northwind.OrderDesk.Core (base `src/Northwind.OrderDesk.Core/`)

| # | Location | API or pattern [fact] | Why it matters [inference] | Suggested replacement [unverified] |
|---|---|---|---|---|
| 1 | `Data/SqlOrderDeskStore.cs:3, :20, :23` | `System.Configuration.ConfigurationManager.ConnectionStrings["OrderDesk"]`; throws `ConfigurationErrorsException` | ES-15 breach. Read in the constructor, so once per store instance (`Infrastructure/ServiceFactory.cs:23`, per request). | Options pattern: `IOptions<T>` bound from appsettings or environment; validate at startup. |
| 2 | `Invoices/InvoiceStore.cs:2, :17, :25` | `ConfigurationManager.AppSettings["InvoiceSharePath"]`; `ConfigurationErrorsException` | ES-15 breach. | Options class for invoice storage. Keep the path-taking constructor at `:21` as the seam. |
| 3 | `Logging/EventLogErrorLogger.cs:2, :6-9, :12, :17, :22` | `System.Diagnostics`; `EventLog.WriteEntry(...)` to source "Northwind Order Desk" (`:12`). Doc comment says the source must be pre-created on NWWEB01 (`:8`). | ES-16 breach. Windows-only. | `ILogger<T>`-backed implementation of `IErrorLogger` (`Logging/IErrorLogger.cs:5-8`), or call sites use `ILogger<T>` directly. |
| 4 | `Data/SqlOrderDeskStore.cs:4-5`; `:266-270` (`SqlConnection`); `:273-275` (`SqlCommand`); `:278` (`SqlTransaction`); `:292`, `:310` (`SqlDataReader`) | Legacy ADO.NET provider `System.Data.SqlClient` | Legacy provider and namespace. | `Microsoft.Data.SqlClient` (namespace and package change). Keep SQL text and parameters unchanged. |
| 5 | `Data/SqlOrderDeskStore.cs:244` | `ValidFrom <= GETDATE()` and `ValidTo >= GETDATE()` in the agreement lookup | Server clock. Columns are `DATE` (`database/001-schema.sql:28-29`). | One explicit "today" from a clock abstraction (decision needed). |
| 6 | `Data/SqlOrderDeskStore.cs:281` | `GETUTCDATE()` written to `OrderAudit.ChangedAt` (`database/001-schema.sql:71`, `DATETIME`) | UTC audit stamps, while order dates are local `DateTime.Now` (`Services/OrderService.cs:18`). | One time policy (decision needed). |
| 7 | `Data/SqlOrderDeskStore.cs:139`; `:201` | `SCOPE_IDENTITY()`; `NEXT VALUE FOR dbo.OrderNumberSequence` | Objects exist in `database/001-schema.sql:33` and `:35`. | Keep as-is. [unverified] on the target platform. |
| 8 | `Invoices/InvoiceStore.cs:34`; `:39` | `Path.GetInvalidFileNameChars()`; `Path.Combine(_sharePath, year, invoiceNumber + ".pdf")` | The validation and path join depend on the operating system [inference]. Assumes a Windows share path. | Explicit allow-list for invoice numbers (after the number format is confirmed: OPEN). Storage abstraction (no `IInvoiceStore` exists). |
| 9 | `Invoices/InvoiceStore.cs:45`; `:50` | `File.Exists(path)`; `File.OpenRead(path)` on the UNC share | Synchronous SMB file access. No storage abstraction. | Storage client behind an `IInvoiceStore` (decision needed). |
| 10 | `Services/OrderService.cs:18` (default); `:15`, `:22` (`Func<DateTime>` clock) | `() => DateTime.Now` | Server-local time. Time zone depends on the host [inference]. | `TimeProvider`, or keep the `Func<DateTime>` seam with an explicit time zone (decision). |
| 11 | `Northwind.OrderDesk.Core.csproj:2, :12, :34-37, :53` | `ToolsVersion="15.0"`; `TargetFrameworkVersion v4.8`; references `System`, `System.Configuration` (`:35`), `System.Core`, `System.Data` (`:37`); compile item for `EventLogErrorLogger.cs` (`:53`) | Legacy project format (ES-14). | SDK-style `net10.0`. PackageReference for SqlClient and Microsoft.Extensions.*. |
| 12 | `Properties/AssemblyInfo.cs:4-12` | Explicit `AssemblyTitle`, `AssemblyDescription`, `AssemblyCompany`, `AssemblyProduct`, `AssemblyCopyright`, `ComVisible(false)` (`:9`), `Guid` (`:10`), `AssemblyVersion 3.4.0.0` (`:11`), `AssemblyFileVersion` (`:12`) | SDK-generated assembly attributes may duplicate these, which would fail the build [unverified]. | Move values to csproj properties, or disable generation. |

No other framework-only API was found in Core. `Domain/*.cs`, `Pricing/PricingService.cs`, and `Services/OrderService.cs` use only `System`, `System.Collections.Generic`, and `System.Linq`. Zero matches in Core and Tests for `System.Web`, `HttpContext`, `Session`, `System.Net`, `System.Security`, or Windows principal types.

### 1.2 Northwind.OrderDesk.Web (base `src/Northwind.OrderDesk.Web/`)

| # | Location | API or pattern [fact] | Why it matters [inference] | Suggested replacement [unverified] |
|---|---|---|---|---|
| 13 | `Global.asax:1` | `<%@ Application Codebehind="Global.asax.cs" Inherits="Northwind.OrderDesk.Web.MvcApplication" Language="C#" %>` | ASP.NET (System.Web) application host. | `Program.cs` (WebApplication builder). |
| 14 | `Global.asax.cs:2-4, :9` | `using System.Web`, `System.Web.Mvc`, `System.Web.Routing`; `class MvcApplication : HttpApplication` | System.Web host base class. | Remove; move startup into `Program.cs`. |
| 15 | `Global.asax.cs:11-15` | `Application_Start`: `FilterConfig.RegisterGlobalFilters(GlobalFilters.Filters)` (`:13`); `RouteConfig.RegisterRoutes(RouteTable.Routes)` (`:14`) | MVC 5 registration. | `AddControllersWithViews(...)`; `MapControllerRoute` [unverified]. |
| 16 | `Global.asax.cs:17-24` | `Application_Error`; `Server.GetLastError()` (`:19`); `ServiceFactory.Logger.LogError(...)` (`:22`) | System.Web error hook. Logs to the Event Log through the static factory. | Exception-handler middleware plus `ILogger<T>`. |
| 17 | `App_Start/FilterConfig.cs:1, :7, :9, :10` | `GlobalFilterCollection`; `new HandleErrorAttribute()` (`:9`); `new AuthorizeAttribute()` (`:10`) | Global "authenticated users" rule through the System.Web filter. | Global filters; fallback authorization policy (depends on the identity decision, row 49). |
| 18 | `App_Start/RouteConfig.cs:1-2, :8-16` | `RouteCollection`; `IgnoreRoute("{resource}.axd/{*pathInfo}")` (`:10`); `MapRoute` (`:12-15`); `UrlParameter.Optional` (`:15`); defaults Home/Index | System.Web.Routing. | `MapControllerRoute` with the same `{controller}/{action}/{id?}` pattern and defaults [unverified]. |
| 19 | `Controllers/OrdersController.cs:4, :11` | `using System.Web.Mvc`; `class OrdersController : Controller` | MVC 5 base class. | `Microsoft.AspNetCore.Mvc` (namespace swap; behaviour kept). |
| 20 | `Controllers/OrdersController.cs:21, :39, :123, :129` | `HttpNotFound()` | System.Web.Mvc result type. | `NotFound()` [unverified]. |
| 21 | `Controllers/OrdersController.cs:51, :57, :70, :90` | `Session[DraftSessionKey]` write (Copy, `:51`), read (Draft GET `:57`, Draft POST `:70`), `Session.Remove` (`:90`). Key constant at `:13`. | System.Web session holding an `Order`. | ISession with an explicit serialized DTO, or another store (decision). |
| 22 | `Controllers/OrdersController.cs:91, :112`; `Views/Shared/_Layout.cshtml:15, :17` | `TempData["Message"]` | System.Web TempData. | ASP.NET Core `TempData` [unverified provider behaviour]. |
| 23 | `Controllers/OrdersController.cs:89, :108`; `Controllers/HomeController.cs:9`; `Views/Shared/_Layout.cshtml:12` | `User.Identity.Name` passed as the user to `Submit` (`:89`) and `ChangeStatus` (`:108`); shown on the home page and in the layout | The Windows identity string is stored as `CreatedBy` (`Core/Data/SqlOrderDeskStore.cs:148`) and `ChangedBy` (`:286`). | Identity provider decision. The stored value format changes if the identity changes [inference]. |
| 24 | `Controllers/OrdersController.cs:2, :24` | `ConfigurationManager.AppSettings["OrderHistoryMonths"]` read and parsed with `int.Parse` on every request | ES-15 breach. | Options class bound once; validate at startup. |
| 25 | `Controllers/OrdersController.cs:29` | `DateTime.Today.AddMonths(-months)` | Server-local date. | `TimeProvider` (decision with row 10). |
| 26 | `Controllers/OrdersController.cs:46, :67, :102`; `Controllers/HomeController.cs:13-14` | `[HttpPost]`, `[ValidateAntiForgeryToken]` | System.Web.Mvc attributes. | Same names in ASP.NET Core MVC (namespace swap) [unverified]. |
| 27 | `Controllers/OrdersController.cs:118-132` | `Invoice` action: `OpenInvoice(order.InvoiceNumber, order.OrderDate)` (`:126`); `File(stream, "application/pdf", ...)` (`:132`) | System.Web.Mvc `FileResult`. Invoice year comes from `OrderDate` (`Core/Invoices/InvoiceStore.cs:39`). | `File(...)` returns `FileStreamResult` [unverified]. |
| 28 | `Controllers/HomeController.cs:1, :5, :7, :15-17` | `using System.Web.Mvc`; `ActionResult`; `RedirectToAction("Index", "Orders", ...)` (`:17`) | Namespace swap. | Microsoft.AspNetCore.Mvc. |
| 29 | `Controllers/OrdersController.cs:52, :60, :73, :92, :115; :96` | `RedirectToAction(...)`; `ModelState.AddModelError` (`:96`) | Same names in ASP.NET Core. | Keep [unverified]. |
| 30 | `Infrastructure/ServiceFactory.cs:9-12` | Static class `ServiceFactory`. Doc comment (`:9-11`): "Order Desk predates the team's use of a DI container." | Static service locator. No DI container in src/ (grep). | Register in the ASP.NET Core DI container. |
| 31 | `Infrastructure/ServiceFactory.cs:14` | `private static readonly IErrorLogger SharedLogger = new EventLogErrorLogger();` | Event Log hard-wired at the composition root. | Register `IErrorLogger` (or an `ILogger<T>` adapter) in DI. |
| 32 | `Infrastructure/ServiceFactory.cs:16-19, :21-24, :26-29, :31-34` | `Logger` (`:16`); `CreateStore()` returns the concrete `SqlOrderDeskStore` (`:23`); `CreateOrderService(store)` (`:28`); `CreateInvoiceStore()` returns `new InvoiceStore()` (`:33`) | A new instance per call. `Web.config` read again each time (`Core/Data/SqlOrderDeskStore.cs:20`). | Register each service once, with a lifetime (decision). |
| 33 | `Views/Web.config:3-8, :9-21, :22-24, :25-30, :31-37` | Razor v3 host: `MvcWebRazorHostFactory` (`:10`); `pageBaseType="System.Web.Mvc.WebViewPage"` (`:11`); namespaces (`:13-18`: System.Web.Mvc, System.Web.Mvc.Html, System.Web.Routing, Northwind.OrderDesk.Core.Domain, Northwind.OrderDesk.Web, Northwind.OrderDesk.Web.Models); `webpages:Enabled` (`:23`); `BlockViewHandler` (`:27-28`); assembly `System.Web.Mvc` (`:34`) | Legacy Razor host. | `_ViewImports.cshtml` with the same namespaces (ES-19) [unverified]. |
| 34 | `Views/_ViewStart.cshtml:2` | `Layout = "~/Views/Shared/_Layout.cshtml";` | Razor `_ViewStart`. | Keep [unverified]. |
| 35 | `Views/Shared/Error.cshtml:1` | `@model HandleErrorInfo` | System.Web.Mvc error model. | Error view model or exception-handler page. |
| 36 | `Views/Shared/_Layout.cshtml:6-7, :11, :15-19` | `ViewBag.Title` (`:6`); `~/Content/site.css` (`:7`); `Url.Action` (`:11`); `TempData` (`:15`, `:17`); `@RenderBody()` (`:19`) | MVC 5 view base; `~/` paths. | Razor with tag helpers; static files in `wwwroot` [unverified]. |
| 37 | `Views/Shared/_Layout.cshtml:21` | Footer text "Northwind Traders · Order Desk 3.4" | Hard-coded version text. | Configuration or assembly version (decision). |
| 38 | `Views/Orders/Details.cshtml:41` | `Html.DropDownList("status", EnumHelper.GetSelectList(typeof(OrderStatus)))` | `EnumHelper` is not defined anywhere in src/ (grep: this single usage). Origin unverified. | `Html.GetEnumSelectList<OrderStatus>()` or an explicit SelectList [unverified]. |
| 39 | `Views/Orders/Details.cshtml:35, :37, :39, :44`; `Views/Orders/Draft.cshtml:6-9`; `Views/Orders/Index.cshtml:15, :21-23`; `Views/Home/Index.cshtml:6-8` | `Html.ActionLink`, `Html.BeginForm`, `Html.AntiForgeryToken`, `Html.ValidationSummary`, `FormMethod.Post` | System.Web.Mvc.Html helpers. | Tag helpers (`asp-*`) [unverified]. |
| 40 | `Views/Orders/Details.cshtml:7, :25-27, :32`; `Views/Orders/Index.cshtml:16, :19` | `ToString("yyyy-MM-dd HH:mm")`, `ToString("N2")`, `ToString("0.##")` with no explicit culture | Output depends on the current culture [inference]. | Set the culture explicitly (decision). |
| 41 | `Web.config:17-26` | `compilation debug="true" targetFramework="4.8"` (`:18`); `httpRuntime` (`:19`); `authentication mode="Windows"` (`:20`); `authorization` deny anonymous (`:21-23`); `sessionState mode="InProc" timeout="60"` (`:24`); `customErrors mode="RemoteOnly"` (`:25`) | System.Web configuration sections. | Replace per area (rows 49-51). |
| 42 | `Web.config:27-35` (handlers at `:29-34`, incl. `System.Web.Handlers.TransferRequestHandler` at `:33`) | `system.webServer` modules and handlers | IIS and System.Web only. | Drop [unverified]. |
| 43 | `Web.config:43-62` | `runtime/assemblyBinding` redirects for System.Web.Mvc, WebPages, Helpers, Microsoft.Web.Infrastructure | .NET Framework binding redirects. | Drop. |
| 44 | `Web.config:7-10` | `webpages:Version`, `webpages:Enabled`, `ClientValidationEnabled`, `UnobtrusiveJavaScriptEnabled` | MVC 5 flags. No `<script>` tag exists in Views (grep). | Drop, or map to validation settings [unverified]. |
| 45 | `Northwind.OrderDesk.Web.csproj:2, :11-12, :16-23, :113, :116, :123-126` | `TargetFrameworkVersion v4.8` (`:16`); web project flavour GUID (`:11`); `MvcBuildViews` (`:17`); `UseIISExpress` (`:18`); IIS Express anonymous and Windows auth flags (`:20-21`); `$(VSToolsPath)\WebApplications\Microsoft.WebApplication.targets` (`:116`); `DevelopmentServerPort 51340` (`:123`); `IISUrl` (`:125`); `NTLMAuthentication False` (`:126`) | Visual Studio and IIS Express tooling (Windows). | SDK-style `Microsoft.NET.Sdk.Web`, net10.0 (ES-14). `launchSettings.json` for local runs [unverified]. |
| 46 | `Northwind.OrderDesk.Web.csproj:43-73` | HintPath references to `..\packages\...` for System.Web.Helpers, System.Web.Mvc 5.2.9 (`:60-61`), System.Web.Razor, System.Web.WebPages (and Deployment, Razor), Microsoft.Web.Infrastructure (`:44-45`) | Assembly references to .NET Framework packages. | Remove; framework references replace them. Unused in the code read: `System.Web.Abstractions` (`:53`), `System.Web.Extensions` (`:54`), `System.Xml` (`:56`), `System.ComponentModel.DataAnnotations` (`:48`). [inference] |
| 47 | `packages.config:3-6` | Microsoft.AspNet.Mvc 5.2.9; Microsoft.AspNet.Razor 3.2.9; Microsoft.AspNet.WebPages 3.2.9; Microsoft.Web.Infrastructure 2.0.0 (all `targetFramework="net48"`) | NuGet packages.config. | PackageReference or framework reference; remove the file (ES-14). |
| 48 | `Web.config:4` | `Integrated Security=SSPI` in the connection string | Windows identity to SQL Server. | Managed identity (ES-17, ES-25) [unverified]. |
| 49 | `Web.config:20-23`; `Northwind.OrderDesk.Web.csproj:20-21, :126` | `<authentication mode="Windows" />`; `<deny users="?" />`; IIS Express Windows auth enabled | Windows Integrated Authentication (CS-04). | Identity provider decision. Not chosen by this lane. |
| 50 | `Web.config:24` | `<sessionState mode="InProc" timeout="60" />` | In-process session (CS-16). | Session store decision (row 21). |
| 51 | `Web.config:25`; `App_Start/FilterConfig.cs:9`; `Views/Shared/Error.cshtml:1` | `customErrors mode="RemoteOnly"`; `HandleErrorAttribute`; `HandleErrorInfo` model | System.Web error page policy. | Exception-handler middleware and status pages [unverified]. |
| 52 | `Models/DraftOrderInput.cs:6`; `Models/OrderListViewModel.cs:6` | POCO classes; use only `System.Collections.Generic` and `Core.Domain` | None. | Keep as-is (ES-19). |
| 53 | `Content/site.css`; `Views/Shared/_Layout.cshtml:7` | Static CSS. No bundling in code (grep: no BundleConfig, no `@section`, no `Scripts.`/`Styles.` helpers). | Static content only. | Move to `wwwroot` [unverified]. |

### 1.3 Northwind.OrderDesk.Tests (base `src/Northwind.OrderDesk.Tests/`)

| # | Location | API or pattern [fact] | Why it matters [inference] | Suggested replacement [unverified] |
|---|---|---|---|---|
| 54 | `Northwind.OrderDesk.Tests.csproj:12, :14, :16-17, :19` | `TargetFrameworkVersion v4.8` (`:12`); `ProjectTypeGuids` including `{3AC096D0-A1C2-E12C-1390-A8335801FDAB}` (`:14`); `VSToolsPath` (`:16`); `ReferencePath` to VSTT `UITestExtensionPackages` (`:17`); `TestProjectType UnitTest` (`:19`) | Visual Studio MSTest project setup. | SDK-style net10.0 test project (ES-14). |
| 55 | `Northwind.OrderDesk.Tests.csproj:42-45` | `Reference Include="Microsoft.VisualStudio.QualityTools.UnitTestFramework, Version=10.1.0.0"` (`:42`); `HintPath` `$(VsInstallRoot)\Common7\IDE\PublicAssemblies\...` (`:43`); `Private False` (`:44`) | MSTest v1 from the Visual Studio install (CS-18). | Runs only where Visual Studio is installed. Blocks `dotnet test` on macOS and Linux (ES-18). MSTest v2 or v3 packages plus `Microsoft.NET.Test.Sdk` [unverified]. |
| 56 | `Northwind.OrderDesk.Tests.csproj:61` | `<Import Project="$(VSToolsPath)\TeamTest\Microsoft.TestTools.targets" ...>` | Visual Studio-only import. | Remove. |
| 57 | `PricingServiceTests.cs:2`; `OrderServiceTests.cs:3`; `OrderStatusRulesTests.cs:2` | `using Microsoft.VisualStudio.TestTools.UnitTesting;` | MSTest v1 namespace. Expected to be the same in MSTest v2 and later [unverified]. | Keep the namespace if MSTest v2 or later is adopted. Assertions unchanged (ES-18). |
| 58 | `PricingServiceTests.cs:144, :151, :158`; `OrderServiceTests.cs:46, :102, :111`; `OrderStatusRulesTests.cs:38` | `[ExpectedException(typeof(...))]`, 7 uses | Availability in the chosen MSTest version not verified. | Keep if supported. Otherwise `Assert.ThrowsException<T>` with the same exception type (no weakening). |
| 59 | `OrderServiceTests.cs:86` (`CollectionAssert.AreEqual`); `:129` (`Assert.Fail`) | MSTest assertion API | Available in MSTest v2 and later [unverified]. | Keep. |
| 60 | `Properties/AssemblyInfo.cs:4-11` | Explicit `AssemblyTitle`, `AssemblyCompany`, `AssemblyProduct`, `AssemblyCopyright`, `ComVisible(false)`, `Guid`, `AssemblyVersion 3.4.0.0` (`:10`), `AssemblyFileVersion` (`:11`) | Same risk as row 12. | Same as row 12. |
| 61 | `Fakes/RecordingLogger.cs:7-22` | `RecordingLogger : IErrorLogger` (in-memory lists) | No framework API. | Keep. Update only if `IErrorLogger` changes. |
| 62 | `Fakes/InMemoryOrderDesk.cs:12` | Implements `IOrderRepository`, `IProductCatalog`, `IPriceAgreementSource` | No framework API. | Keep. |

### 1.4 Solution (base `src/`)

| # | Location | API or pattern [fact] | Why it matters [inference] | Suggested replacement [unverified] |
|---|---|---|---|---|
| 63 | `Northwind.OrderDesk.sln:6, :8, :10` | Three projects, each with the legacy C# project-type GUID `{FAE04EC0-301F-11D3-BF4B-00C04F79EFBC}` | ES-13 keeps three projects (Core, Web, Tests). | Keep the three projects. The project-type GUID changes during SDK conversion [unverified]. |

## Section 2. Abstractions already present that the modernization can reuse (Q3)

| Abstraction | Location [fact] | Consumers and implementers [fact] | Reuse note [inference] |
|---|---|---|---|
| `IOrderRepository` | `Core/Data/IOrderRepository.cs:7-15` (6 members) | Consumed by `Core/Services/OrderService.cs:12, :17, :22`. Implemented by `Core/Data/SqlOrderDeskStore.cs:14` and the fake `Tests/Fakes/InMemoryOrderDesk.cs:12`. | Reuse unchanged. |
| `IProductCatalog` | `Core/Data/IProductCatalog.cs:6-9` | Consumed by `Core/Pricing/PricingService.cs:25, :28`. Implemented by `SqlOrderDeskStore.cs:14` and the fake. | Reuse unchanged. |
| `IPriceAgreementSource` | `Core/Data/IPriceAgreementSource.cs:5-8` | Consumed by `PricingService.cs:26, :28`. Implemented by `SqlOrderDeskStore.cs:14` and the fake. | Reuse unchanged. |
| `IErrorLogger` | `Core/Logging/IErrorLogger.cs:5-8` (`LogError`, `LogInformation`) | Consumed by `OrderService.cs:14, :17, :22, :109, :113`. Implemented by `EventLogErrorLogger.cs:10` and the fake `RecordingLogger.cs:7`. Used by `Web/Global.asax.cs:22` through `ServiceFactory.Logger`. | Keep the interface as the seam. Add an `ILogger<T>` adapter behind it, or retire it (decision). |
| `ServiceFactory` (static) | `Web/Infrastructure/ServiceFactory.cs:12-34` | Used by controllers (`OrdersController.cs`) and `Global.asax.cs:22`. | Not an interface. It is the composition root to replace with DI registrations. |
| Clock seam | `Core/Services/OrderService.cs:15, :18, :22` (`Func<DateTime>` plus default `DateTime.Now`) | Test passes `() => Now` at `Tests/OrderServiceTests.cs:24`. | Reuse the pattern (`TimeProvider` or the same `Func<DateTime>`). |
| Invoice path constructor | `Core/Invoices/InvoiceStore.cs:21` (`InvoiceStore(string sharePath)`) | Parameterless constructor at `:16-17` reads config. | Reuse the path-taking constructor as the seam. No `IInvoiceStore` exists (gap). |
| Pricing constructor | `Core/Pricing/PricingService.cs:28-34` (null checks at `:30-31`) | `ServiceFactory.cs:28`; tests `PricingServiceTests.cs:22`. | Reuse unchanged. |
| Test doubles | `Tests/Fakes/InMemoryOrderDesk.cs:14-23` (IDs), `:34-46` (synthetic data); `Tests/Fakes/RecordingLogger.cs:7` | Used by all three test classes. | Reuse. |
| Domain types | `Core/Domain/Order.cs:7`, `OrderLine.cs:3`, `Customer.cs:3, :9`, `Product.cs:3`, `PriceAgreement.cs:6`, `OrderStatus.cs:3`, `OrderChannel.cs:3`, `OrderStatusRules.cs:3` | No framework API. | Keep as-is (ES-19). |

Not present in src/: no `IInvoiceStore`, no e-mail or SMTP abstraction, no options classes, no `TimeProvider` or clock interface, no DI container, no async API, no `[Serializable]` attribute.

## Section 3. Existing tests and pricing assertions (Q4)

Totals: 28 test methods. PricingServiceTests has 15, OrderServiceTests has 9, OrderStatusRulesTests has 4. Shared `[TestInitialize]` setups are at `PricingServiceTests.cs:18-23` and `OrderServiceTests.cs:19-25`.

### 3.1 PricingServiceTests.cs (class at `:13`) — preserve per CS-20 and ES-18

| Method (line) | Scenario [fact] | Key asserted values [fact, line] |
|---|---|---|
| ListPriceIsUsedWhenNoAgreementExists (`:26`) | Standard customer 200, Pasta (list 3.20) x 10, no agreement | UnitPrice 3.20 (`:30`); DiscountPercent 0 (`:31`); LineTotal 32.00 (`:32`); Total 32.00 (`:33`) |
| NegotiatedPriceReplacesListPrice (`:37`) | Gold 100, Olive oil x 2 (list 42.50, negotiated 39.90) | UnitPrice 39.90 (`:41`); LineTotal 79.80 (`:42`) |
| BelowFiftyUnitsHasNoVolumeDiscount (`:46`) | Standard, Pasta x 49 | DiscountPercent 0 (`:50`); LineTotal 156.80 (`:51`) |
| FiftyUnitsGetFivePercent (`:55`) | Standard, Pasta x 50 | DiscountPercent 5 (`:59`); LineTotal 152.00 (`:60`) |
| HundredUnitsGetEightPercent (`:64`) | Standard, Pasta x 100 | DiscountPercent 8 (`:68`); LineTotal 294.40 (`:69`) |
| VolumeDiscountTierBoundaries (`:73`) | `VolumeDiscountPercent` at 1, 49, 50, 99, 100, 5000 | 0, 0, 5, 5, 8, 8 (`:75-80`) |
| AgreementCanExcludeVolumeDiscount (`:84`) | Gold, Comte x 60 (negotiated 22.00, excluded from volume discount) | UnitPrice 22.00 (`:88`); DiscountPercent 0 (`:89`); LineTotal 1320.00 (`:90`) |
| LineTotalsRoundHalfAwayFromZero (`:94`) | Standard, Baguette x 51 (51 x 1.30 x 0.95 = 62.985; comment at `:96`) | LineTotal 62.99 (`:99`) |
| GoldCustomerBelowThresholdHasNoOrderDiscount (`:103`) | Gold, Olive oil x 25 (subtotal 997.50) | LinesSubtotal 997.50 (`:107`); OrderDiscountPercent 0 (`:108`); Total 997.50 (`:109`) |
| GoldCustomerAtThresholdGetsTwoPercent (`:113`) | Gold, Honey x 25 twice (subtotal 1000.00) | LinesSubtotal 1000.00 (`:119`); OrderDiscountPercent 2 (`:120`); Total 980.00 (`:121`) |
| GoldOrderDiscountIsRoundedOnTheTotal (`:125`) | Gold, Olive oil x 26 (1,037.40 less 2 %) | Total 1016.65 (`:130`) |
| StandardCustomerNeverGetsOrderDiscount (`:134`) | Standard, Comte x 45 (subtotal 1120.50) | LinesSubtotal 1120.50 (`:138`); OrderDiscountPercent 0 (`:139`); Total 1120.50 (`:140`) |
| InactiveProductCannotBeOrdered (`:145`; attribute `:144`) | ExpectedException InvalidOperationException; discontinued product (id 4) x 1 | Exception type only |
| ZeroQuantityIsRejected (`:152`; attribute `:151`) | ExpectedException ArgumentOutOfRangeException; Pasta x 0 | Exception type only |
| OrderMustBelongToTheCustomer (`:159`; attribute `:158`) | ExpectedException InvalidOperationException; order for customer 100 priced for customer 200 | Exception type only |

Source of the rules (fact): the doc comment `Pricing/PricingService.cs:8-15` (negotiated price, volume discount 5 % from 50 and 8 % from 100 unless excluded, Gold 2 % from EUR 1,000, rounding 2 decimals half away from zero). The constants are at `:18-23`. Code paths: `:36`, `:42` (customer check), `:52` (Gold rule), `:56`, `:61` (quantity), `:68` (inactive product), `:74-77` (agreement and exclusion), `:81` (`VolumeDiscountPercent`), `:88-90` (`Round`, `MidpointRounding.AwayFromZero`).

### 3.2 OrderServiceTests.cs (class at `:12`)

| Method (line) | Asserted behaviour [fact] |
|---|---|
| CopyOrderCopiesProductsAndQuantitiesButNotPrices (`:28`) | Two lines copied with products and quantities; UnitPrice 0; status Received; delivery address kept |
| CopyOrderRefusesAnotherCustomersOrder (`:47`; attribute `:46`) | InvalidOperationException |
| SubmitPricesNumbersAndSavesTheOrder (`:54`) | OrderNumber "NW-0000001" (`:62`); Total 79.80; OrderDate equals fixed clock (`:14`); Information log count 1 (`:69`) |
| SubmitRemovesZeroQuantityLinesAndRenumbers (`:73`) | 2 lines remain; LineNumbers {1, 2} (`:86`, CollectionAssert); product of line 2 |
| SubmitUsesDefaultDeliveryAddressWhenNoneIsGiven (`:91`) | DeliveryAddress "Parklaan 4, 2000 Antwerpen" (`:98`) |
| SubmitRejectsAnOrderWithoutQuantities (`:103`; attribute `:102`) | InvalidOperationException |
| SubmitRejectsInactiveCustomers (`:112`; attribute `:111`) | InvalidOperationException |
| SubmitLogsAndRethrowsWhenSavingFails (`:120`) | `Assert.Fail` guard (`:129`); catch InvalidOperationException (`:131`); Error log count 1 (`:135`) |
| ChangeStatusRecordsWhoChangedIt (`:139`) | StatusChanges count 1 (`:146`); changed-by "NORTHWIND\agent04" (`:148`) |

### 3.3 OrderStatusRulesTests.cs (class at `:8`)

| Method (line) | Asserted behaviour [fact] |
|---|---|
| NormalLifecycleIsAllowed (`:11`) | Received to Confirmed, Confirmed to Picking, Picking to Shipped, Shipped to Delivered: allowed |
| CancellationIsOnlyAllowedBeforePicking (`:20`) | Received and Confirmed to Cancelled allowed; Picking and Shipped to Cancelled refused |
| StepsCannotBeSkippedOrReversed (`:29`) | Received to Shipped, Shipped to Picking, Delivered to Received, Cancelled to Confirmed all refused |
| OrderRejectsAnInvalidTransition (`:39`; attribute `:38`) | `Order.ChangeStatus(Delivered)` from Received throws InvalidOperationException |

## Section 4. Secrets and hard-coded values (Q5)

No password, key, token, or secret value was found in `src/` or `database/`. The secret-pattern hits were `publicKeyToken` strong-name attributes (`Web.config:46, :50, :54, :58`, and csproj lines), `AntiForgeryToken` helpers (controllers and views), and `defaultCredentials="false"` (`Web.config:39`). All are [fact].

| Value | Location [fact] | Note |
|---|---|---|
| Connection string: server `NWSQL01`, database `NorthwindOrders`, `Integrated Security=SSPI`, provider `System.Data.SqlClient` | `src/Northwind.OrderDesk.Web/Web.config:4` | Environment-specific values hard-coded in config. No password in it. |
| `InvoiceSharePath` = `\\NWFS01\invoices` (UNC) | `Web.config:11` | Environment-specific share path. CS-08 and CS-11 describe the same share (`knowledge-docs/current-state.md:26, :34`). |
| `OrderHistoryMonths` = 24 | `Web.config:12`; read at `Controllers/OrdersController.cs:24` | Business setting in config. |
| SMTP host `smtp.northwind.local`, port 25, sender `orderdesk@northwind.example` | `Web.config:13-15` (appSettings) and `:38-39` (mailSettings, `defaultCredentials="false"` at `:39`) | Set twice. No code reads `SmtpHost`, `SmtpPort`, or `OrderConfirmationFrom` (grep). |
| Event source name "Northwind Order Desk" | `Core/Logging/EventLogErrorLogger.cs:12` | Hard-coded in the logger. |
| Pricing constants: 50 units / 5 %; 100 units / 8 %; Gold EUR 1,000 / 2 % | `Core/Pricing/PricingService.cs:18-23` | Business rules (CS-20), not secrets. |
| Footer "Order Desk 3.4"; assembly versions 3.4.0.0 | `Web/Views/Shared/_Layout.cshtml:21`; `Core/Properties/AssemblyInfo.cs:11-12`; `Web/Properties/AssemblyInfo.cs:11-12`; `Tests/Properties/AssemblyInfo.cs:10-11` | Version text repeated in four places. |
| Channel option list (Phone, Email, OrderForm) | `Web/Views/Orders/Draft.cshtml:30-32` | Hard-coded. Portal not offered (see section 7). |
| Dev port 51340; `IISUrl` `http://localhost:51340/` | `Web/Northwind.OrderDesk.Web.csproj:123, :125` | Development tooling only. |
| Synthetic customers, addresses, products | `Tests/Fakes/InMemoryOrderDesk.cs:34-46` | Synthetic test data. |
| Test user names `NORTHWIND\agentNN` | `Tests/OrderServiceTests.cs:83, :96, :107, :116, :128, :144, :148`; `Tests/Fakes/InMemoryOrderDesk.cs:64` | Test data only. |
| Database and server names in a comment | `database/001-schema.sql:2` | No credentials. |

## Section 5. Azure PaaS readiness blockers by area (Q6)

"Reading" is a severity reading by this lane, not a classification. It is unverified.

| Area | Reading [inference] | Evidence [fact] | Note |
|---|---|---|---|
| Configuration | High | `ConfigurationManager` in 3 places: `SqlOrderDeskStore.cs:20`, `InvoiceStore.cs:17`, `OrdersController.cs:24`; sole source is `Web.config:4-15` | Environment values (server, share, SMTP) live in Web.config. Needs per-environment configuration (ES-15, ES-17). |
| Logging | High | `EventLogErrorLogger.cs:17, :22`; `ServiceFactory.cs:14`; `Global.asax.cs:22` | Windows Event Log is not available on a Linux host [unverified for App Service]. ES-16 requires `ILogger<T>`. |
| Data access | High (identity); Medium (provider, clock) | Windows auth to SQL at `Web.config:4` (SSPI); `SqlOrderDeskStore.cs:5, :244, :281`; schema header `database/001-schema.sql:1-2` (SQL Server 2014, collation French_CI_AS) | Managed identity needed (ES-25). Clock semantics change. Collation and target version to confirm (OPEN). All data access is synchronous (no async in src). |
| Session state | High | `Web.config:24` (InProc); session use at `OrdersController.cs:51, :57, :70, :90`; `Order` not `[Serializable]` (`Core/Domain/Order.cs:7`) | An in-process session does not survive a restart or scale-out [inference]. A payload plan is needed for any out-of-process store. |
| Invoice storage | High | UNC path `Web.config:11`; `InvoiceStore.cs:34, :39, :45, :50` | A UNC share path is not usable from App Service [unverified]. Storage option is an OPEN decision not made in src. |
| Authentication | High | `Web.config:20-23`; `Northwind.OrderDesk.Web.csproj:20-21, :126`; `OrdersController.cs:89, :108`; `HomeController.cs:9`; `_Layout.cshtml:12` | Windows Integrated Authentication is not a PaaS model for App Service [unverified]. The identity string is stored in audit fields (`SqlOrderDeskStore.cs:148, :286`). |
| E-mail | Unknown (gap) | Config only: `Web.config:13-15, :36-42`. No `SmtpClient` or `MailMessage` in src. | CS-12 says confirmations are sent (`knowledge-docs/current-state.md:35`). The send path was not found in src/. |
| Time zone | Medium | `Services/OrderService.cs:18`; `Controllers/OrdersController.cs:29`; `SqlOrderDeskStore.cs:244, :281`; `database/001-schema.sql:28-29, :39, :71` | Three clocks mix in one flow: app-local, database-server, and UTC [inference]. |
| Build and tests | High | `Tests csproj:42-45, :61`; `Web csproj:113-116`; `packages.config:3-6`; `ToolsVersion="15.0"` (csproj line 2 in all three) | Needs Visual Studio on Windows. Blocks `dotnet test` on macOS and Linux (ES-18). |
| Web host and errors | High | `Global.asax:1`; `Global.asax.cs:9-24`; `FilterConfig.cs:7-10`; `RouteConfig.cs:8-15`; `Views/Web.config:9-37`; `Web.config:25` | Whole System.Web host and MVC 5 surface to replace (ES-14, ES-19). |

## Section 6. Interpretation (labelled as the helper's unverified reading)

* [inference] Most framework-only use is in Web: the System.Web host, MVC 5 controllers, filters and routes, Razor v3 views, session, TempData, and Windows identity. Core has a small, named set: three ConfigurationManager reads, the Event Log, System.Data.SqlClient, UNC file I/O, and a `DateTime.Now` default clock.
* [inference] Core pricing, domain, and service code (`Pricing/PricingService.cs`, `Domain/*.cs`, `Services/OrderService.cs`) uses no framework-only API. Its logic and the pricing assertions in section 3.1 can probably carry over unchanged (ES-18, CS-20). Not compiled or run here.
* [inference] Several seams already exist: `IOrderRepository`, `IProductCatalog`, `IPriceAgreementSource`, `IErrorLogger`, the `Func<DateTime>` clock, and the path-taking `InvoiceStore` constructor. The net10 change may be containable to adapters and the composition root.
* [inference] The two behaviours most likely to change on PaaS are the identity string stored in `CreatedBy` and `ChangedBy`, and the session-held draft order. The time policy also needs one decision, because three clocks are in use.

## Section 7. Conflicts and gaps

* **E-mail conflict.** CS-12 (`knowledge-docs/current-state.md:35`) says confirmations are sent through `smtp.northwind.local`. src/ has only SMTP configuration (`Web.config:13-15, :36-42`) and no send code. Either the send path lives outside src/, or the feature is not implemented in this code. The owner needs to confirm.
* **CS-17 is broader than the code.** CS-17 (`knowledge-docs/current-state.md:48`) says ConfigurationManager is used "throughout the code". src/ uses it in three places: `SqlOrderDeskStore.cs:20`, `InvoiceStore.cs:17`, `OrdersController.cs:24`.
* **EnumHelper origin not verified.** `Views/Orders/Details.cshtml:41` uses `EnumHelper`, which is not defined in src/. Its namespace cannot be checked without restored packages (no `packages/` folder exists in the repo).
* **No compile evidence.** No build, restore, or test run was done. Compile-level findings (such as duplicate AssemblyInfo attributes, row 12) are readings, not observed errors.
* **ES-18 is not met today.** `dotnet test` on macOS and Linux is blocked by the VS-installed MSTest v1 reference (`Tests csproj:42-45`). This describes the current state, not a conflict inside src/.
* **Out of lane: StockPilot script.** `database/003-stockpilot-exchange.sql:11, :13-14, :17` contains `EXEC master..xp_cmdshell` with a `bcp` command and a `D:\Exchange\...` export path. Seen only by pattern match. Route to the StockPilot or database owner. Not analysed.
* **Channel list omits Portal.** `Views/Orders/Draft.cshtml:30-32` offers Phone, Email, and OrderForm. `Core/Domain/OrderChannel.cs:3-8` defines Portal, and `database/001-schema.sql:41` allows value 3. Behaviour to confirm before preserving.
* **Live database not checked.** Only the scripts were read. Whether the live `NorthwindOrders` matches them is unverified.
* **File encoding not checked.** The source contains non-ASCII text (for example `Tests/Fakes/InMemoryOrderDesk.cs:34-36`, `Views/Shared/_Layout.cshtml:21`). UTF-8 is assumed, not checked.

## Section 8. Items not verified

* .NET 10, ASP.NET Core, MSTest v2 and later, `Microsoft.Data.SqlClient`, SDK `GenerateAssemblyInfo`, App Service (Linux and Windows) behaviour, Azure SQL server clock and xp_cmdshell support, and the default `DateTime.Now` time zone on Linux. All are general knowledge, not checked here (no external sources permitted).
* Compile and runtime behaviour of any finding.
* `EnumHelper` origin (row 38).
* Whether any mail is sent by a component outside src/ (CS-12 conflict).
* Whether `ExpectedException` is available in the MSTest version the caller chooses (row 58).

## Section 9. Suggested next look

* `docs/modernization/` and the ADRs (excluded from this lane) for the decisions on session store, invoice storage, identity, e-mail, and the time policy.
* The owner of the e-mail send path (CS-12 conflict). Check whether any component outside src/ writes to the SMTP relay.
* The invoice-number format (`InvoiceStore.cs:34`) and the access model for `\\NWFS01\invoices`.
* The identity format stored in `CreatedBy` and `ChangedBy` (`SqlOrderDeskStore.cs:148, :286`).
* One approved build and restore step, outside this lane, to confirm the compile-level readings (EnumHelper, AssemblyInfo duplicates, MSTest reference).

## Section 10. Exact material (verbatim, short)

* `Web.config:4`: `<add name="OrderDesk" connectionString="Data Source=NWSQL01;Initial Catalog=NorthwindOrders;Integrated Security=SSPI;Application Name=OrderDesk" providerName="System.Data.SqlClient" />`
* `Web.config:11`: `<add key="InvoiceSharePath" value="\\NWFS01\invoices" />`
* `Web.config:20`: `<authentication mode="Windows" />`
* `Web.config:24`: `<sessionState mode="InProc" timeout="60" />`
* `Core/Logging/EventLogErrorLogger.cs:17`: `EventLog.WriteEntry(Source, text, EventLogEntryType.Error);`
* `Core/Pricing/PricingService.cs:90`: `return Math.Round(amount, 2, MidpointRounding.AwayFromZero);`
* `Core/Data/SqlOrderDeskStore.cs:244` (fragment): `... AND ValidFrom <= GETDATE() AND (ValidTo IS NULL OR ValidTo >= GETDATE())`
