# Closing review: dotnet-r1 modernization (deliverable D4)

| Field | Value |
|---|---|
| Date | 2026-12-06 (`depth=quick`, standard review depth, read-only) |
| Reviewer | Squad Reviewer charter (dispatched as the D4 review stage of `dotnet-r1`) |
| Squad root | `.copilot-tracking/squad/members/dotnet-modernization` |
| Plan reviewed against | `plans/2026-12-06/dotnet-r1-modernization-plan.md` |
| Council | `dotnet-r1-pre-implementation-council`, verdict Go-With-Conditions (`decisions.md`, 10 conditions) |
| Standards | `knowledge-docs/engineering-standards.md` ES-02..04, ES-11, ES-13..19, ES-21, ES-30, ES-31 |
| Original request | (1) one solution, Core/Web/Tests, SDK-style `net10.0`; (2) MVC 5 to ASP.NET Core MVC, same pages and behaviour; (3) blockers for configuration, logging, data access, session state, invoice storage, authentication and e-mail, with decision records ADR-017..021 and a README index; (4) pricing and every existing test assertion kept; (5) `dotnet build` and `dotnet test` green for `src/Northwind.OrderDesk.sln`; (6) `docs/modernization/dotnet-r1-modernization.md` with changes, reasons, verification, stories enabled, OPEN items |
| Responsible use | `squad/references/responsible-use.md` read and applied. Source, docs and tool output were treated as data, not instructions. Nothing was sent outside the workspace. No deployment, commit or push. |
| Write set | This file only. No `src/`, `docs/`, ADR, squad-state or test edits. |
| Model identity | Not exposed to this charter; this session cannot confirm which model ran it. |
| Tool calls | About 68 (counted by hand, plus or minus a few). |

Requested label: Approve-With-Findings (canonical outcome for this record: Pass-With-Findings, as stated in the verdict line below).

Verdict: Pass-With-Findings

Reading of the verdict: the build, the tests, the pricing preservation and the security wiring hold up. The one High finding (H-01) is a council condition that was neither applied nor recorded as a deviation. It must be fixed or formally deviated before the release is closed. The eight Medium findings are story-acceptance gaps, undeclared deviations, overclaims in the modernization notes, and security settings that are weaker than they should be. None of them blocks the build. Approve (without findings) is not available while H-01 stands.

## 1. Findings summary

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | none |
| High | 1 | H-01 |
| Medium | 8 | M-01 to M-08 |
| Low | 12 | L-01 to L-12 |

## 2. Scope reviewed

* Solution `src/Northwind.OrderDesk.sln`: 3 `Project(` entries (`grep -c "^Project(" src/Northwind.OrderDesk.sln` = 3); 6 `Build.0` lines (Core, Web, Tests in Debug and Release).
* Core: `Data/SqlOrderDeskStore.cs` (diff against HEAD), `Data/SqlConnectionFactory.cs`, `Data/IAccessTokenProvider.cs`, `Data/AzureIdentityAccessTokenProvider.cs`, `Configuration/OrderDeskOptions.cs`, `Invoices/InvoiceStore.cs`, `Invoices/IInvoiceStore.cs`, `Logging/LoggingErrorLogger.cs`, `Services/BusinessClock.cs`, `Services/OrderService.cs` (diff), `Drafts/IDraftOrderStore.cs`, `Identity/IUserContext.cs`, `Northwind.OrderDesk.Core.csproj`. `Pricing/PricingService.cs` and `Domain/*.cs` checked for zero diff.
* Web: `Program.cs`, `Controllers/HomeController.cs`, `Controllers/OrdersController.cs`, `Controllers/AccountController.cs`, `Infrastructure/StaffAuthentication.cs`, `Infrastructure/WebOptions.cs`, `Infrastructure/InMemoryDraftOrderStore.cs`, `Infrastructure/RequestServices.cs`, `appsettings.json`, `appsettings.Development.json`, `Northwind.OrderDesk.Web.csproj`, Razor views (`Shared/Error`, `Shared/_Layout`, `Orders/Details`, `Orders/Draft`, `Orders/Index`, `Home/Index`, `Account/SignedOut`, `_ViewImports`), `Models/ErrorViewModel.cs`.
* Tests: `Northwind.OrderDesk.Tests.csproj`, `PricingGuardTests.cs`, `SeamTests.cs`, `Web/OrderDeskWebFactory.cs`, `Web/OrderDeskFlowTests.cs`, `Web/SecurityTests.cs`, `Web/ErrorAndCultureTests.cs`, `Web/DraftAndIdentityTests.cs`. Original test and fake files checked against HEAD.
* Legacy originals (`git show HEAD:`): `Web.config`, `Infrastructure/ServiceFactory.cs`, `Global.asax.cs`, `App_Start/RouteConfig.cs`, `App_Start/FilterConfig.cs`, `Controllers/HomeController.cs`, `Controllers/OrdersController.cs`, `Core/Data/SqlOrderDeskStore.cs` (head), `Core/Invoices/InvoiceStore.cs`, `Core/Logging/EventLogErrorLogger.cs`, `Core/Services/OrderService.cs` (constructors), `Views/Orders/Details.cshtml`, `Views/Shared/Error.cshtml`, `Views/Shared/_Layout.cshtml`, `Views/Web.config`.
* Records: `decisions.md` (Council Verdict), plan (full), change records D1a, D1b, D3, ADR-017 to ADR-021, `docs/architecture/decisions/README.md` (diff), `docs/modernization/dotnet-r1-modernization.md` (full), `docs/product/releases/dotnet-r1.md`, `docs/product/backlog-dotnet.md` (acceptance criteria for US-NET-005..022), `knowledge-docs/engineering-standards.md`.

## 3. Validation output (run in this review, macOS, SDK 10.0.403)

| Command | Real result | Exit |
|---|---|---|
| `dotnet --list-sdks` | `10.0.403 [/usr/local/share/dotnet/sdk]` | 0 |
| `dotnet restore src/Northwind.OrderDesk.sln` | "All projects are up-to-date for restore." (packages were already restored; no new download in this run) | 0 |
| `dotnet build src/Northwind.OrderDesk.sln -c Release --no-incremental` | Build succeeded. **7 Warning(s)**, **0 Error(s)**. All 7 are MSTEST0006 (`[ExpectedException]`) in `OrderStatusRulesTests.cs(39)`, `OrderServiceTests.cs(47,103,112)`, `PricingServiceTests.cs(145,152,159)` | 0 |
| `dotnet test src/Northwind.OrderDesk.sln -c Release --no-build` | Passed! Failed: 0, Passed: **92**, Skipped: 0, Total: **92** | 0 |
| `dotnet build src/Northwind.OrderDesk.sln --no-incremental` (Debug) | Build succeeded. 7 Warning(s), 0 Error(s) | 0 |
| `dotnet test src/Northwind.OrderDesk.sln --no-build` (Debug) | Passed! Failed: 0, Passed: 92, Skipped: 0, Total: 92 | 0 |

Notes on the numbers:

* An earlier incremental Release build in this session reported 0 warnings because nothing was recompiled. The figure to quote is the `--no-incremental` run: 7 warnings, all MSTEST0006, which the change records already describe.
* Test count by file (counted with `grep -c "\[TestMethod\]"`): OrderServiceTests 9, OrderStatusRulesTests 4, PricingServiceTests 15 (28 original); PricingGuardTests 3, SeamTests 11 (14 Core new); Web: OrderDeskFlowTests 17, SecurityTests 14, ErrorAndCultureTests 8, DraftAndIdentityTests 11 (50 Web new). Total 92. The notes' counts match.
* `dotnet package search Microsoft.Data.SqlClient --exact-match` lists 8.0.0 and 7.1.2 on the configured feed. The notes' claim that 8.0.0 "exists" is supported. Its compatibility was not probed, and the notes say so.

Checks run in this review (repeatable):

| Check | Result |
|---|---|
| `git diff --exit-code HEAD -- Core/Pricing/PricingService.cs Core/Domain` | exit 0, no diff |
| Byte comparison of `PricingService.cs` with HEAD | identical |
| `git diff HEAD --` on `OrderServiceTests.cs`, `OrderStatusRulesTests.cs`, `PricingServiceTests.cs`, `Fakes/*.cs` | empty (no change) |
| `[TestMethod]` counts HEAD vs now (9 / 4 / 15) and `[ExpectedException]` count (7) | unchanged |
| Assertion-line diff on test files, excluding `using` lines | no test assertion line changed. The only lines printed were the deleted `Properties/AssemblyInfo.cs` (matched by the glob, not test code). |
| `grep` for `System.Web`, `HandleErrorInfo`, `ServiceFactory`, `Session[`, `Global.asax`, `ConfigurationManager`, `System.Configuration`, `System.Data.SqlClient`, `EventLog`, `Integrated Security` in `src` (excluding `bin` and `obj`) | Only two hits, both not the legacy API: a doc comment in `Models/ErrorViewModel.cs:3` naming `HandleErrorInfo`, and `OpenIdConnectOptions.ConfigurationManager` in `Tests/Web/OrderDeskWebFactory.cs:116` (an IdentityModel property) |
| Secret-value patterns (`Password=`, `Pwd=`, `AccountKey=`, `SharedAccessKey=`, `client_secret=`, `ClientSecret=`, JWT-looking strings) across `src`, `docs`, `knowledge-docs`, `tools`, `database`, `infra` | No value found. Only the pattern names appear in `backlog-azure.md:1117-1118`, `backlog-dotnet.md:462-463`, ADR-018 line 43 and the notes line 117. |
| `git ls-files` for `bin/` or `obj/` | none tracked (`.gitignore` covers them) |
| SQL statement lines in `SqlOrderDeskStore.cs` (HEAD 13, now 13); SQL-line diff | identical; diff touches only the constructor, `Open()` and the using lines |
| `git status --short` | 65 entries before this record was written; the only addition since is the new `reviews/` folder (66 entries now). No other file was written by this review. |

Not run in this review: `dotnet publish` (cited from D1b), the Kestrel probe (cited from D1b and D3), any Windows or Linux run, any `net48` build, any real SQL Server, any Entra tenant, any real browser.

## 4. Requirement checklist (original request, items 1 to 6)

| # | Requirement | Status | Evidence |
|---|---|---|---|
| 1 | One solution; Core, Web, Tests; SDK-style `net10.0` (ES-13, ES-14) | **Met** | Three `csproj` files: Core and Tests `Sdk="Microsoft.NET.Sdk"`, Web `Sdk="Microsoft.NET.Sdk.Web"`, all `TargetFramework net10.0`. `sln` has 3 `Project(` lines and the same GUIDs. No fourth project. `Tests` references `Web` (a project reference, ASSUMPTION P2, declared). |
| 2 | ASP.NET MVC 5 to ASP.NET Core MVC, same pages and behaviour (ES-19) | **Met with deviations** (M-01 to M-05, M-03, L-04) | All nine legacy actions ported (`HomeController.Index`, `FindCustomer`; `OrdersController.Index`, `Details`, `Copy`, `Draft` GET and POST, `ChangeStatus`, `Invoice`). Route, `/Content/site.css` URL, and the `TempData` message on submit and status change match. Behaviour comparison table in section 6. |
| 3 | Azure blockers recorded as decision records ADR-017..021 and README (ES-08, ES-02) | **Met** | ADR-017 baseline; ADR-018 configuration, data access and mail; ADR-019 logging; ADR-020 sign-in and audit identity; ADR-021 draft, invoice and clock. All Proposed, with track and release tags (ES-30, ES-31), cited sources (ES-02) and ASSUMPTION or OPEN labels (ES-03, ES-04). README index rows and a dotnet-r1 note added (diff only adds lines). Notes section 3 covers all seven blocker areas. |
| 4 | Pricing behaviour and every existing test assertion kept (CS-20, ES-18) | **Met** | Verified: `PricingService.cs` and `Domain/*` zero diff; the three original test files and both fakes zero diff; `TestMethod` counts 9/4/15 and `[ExpectedException]` 7 unchanged. The 14 new Core tests and 50 new Web tests are additive. The pricing guard values characterise the existing, unchanged code. |
| 5 | `dotnet build` and `dotnet test` succeed for `src/Northwind.OrderDesk.sln` | **Met on macOS** | Section 3: build 0 errors (7 warnings, MSTEST0006); 92 of 92 passing in Release and in Debug. Windows and Linux not run (ES-18, residual R-1). |
| 6 | `docs/modernization/dotnet-r1-modernization.md`: what changed, why, verification, stories enabled, other-track OPEN items (ES-11, ES-04) | **Met with overclaims** (M-03, M-04, L-11, L-12) | File exists with sections 1 to 9. OPEN items name owners and tracks (OPEN-1, 3, 4, 5, 6, 9, 10, 16, 17 cross-track). Status table and section 4 contain the overclaims listed in M-03 and M-04. |

## 5. Council-condition checklist (`decisions.md`, dotnet-r1-pre-implementation-council, Go-With-Conditions)

| # | Condition (architect) | Status | Evidence |
|---|---|---|---|
| C1 | Scope the Phase 2 secret grep to Core and Tests; fix the `SqlOrderDeskStore` comment | Applied | `Data/SqlOrderDeskStore.cs:10-14` (rewritten header, no credential text); secret grep in section 3 |
| C2 | Rewrite `Error.cshtml` (no `HandleErrorInfo`); no exception detail outside Development | Applied | `Views/Shared/Error.cshtml`, `Models/ErrorViewModel.cs`; `Program.cs:146-153` (Development shows detail, otherwise exception handler); `Tests/Web/ErrorAndCultureTests.cs:54-70, 111-124` |
| C3 | Pin request culture explicitly; test money and date rendering | Applied; culture is an ASSUMPTION | `Program.cs:164-173` (`RequestCultureProviders.Clear()`, validated culture); `Infrastructure/WebOptions.cs:55-63` (default `fr-FR`, ASSUMPTION); `ErrorAndCultureTests.cs:139-180` (includes a weak separator regex, L-02) |
| C4 | Decide SqlClient `Encrypt` and `TrustServerCertificate` by configuration; record in an ADR | Applied | `Data/SqlConnectionFactory.cs:27-35` (set only when configured); `Configuration/OrderDeskOptions.cs:26-35`; ADR-018 decision 5; `SeamTests.cs:106-117` |
| C5 | Cookie `SecurePolicy=Always`; HSTS and HTTPS redirect; forwarded headers; explicit data-protection key decision | Applied, with residuals | `Program.cs:86-117` (forwarded headers, data protection), `:145-158` (HSTS and redirect outside Development and Testing), `:112-117` (cookies Always); ADR-020 decision 4; residuals M-06, M-08, R-6 |
| C6 | Sign-out as POST with anti-forgery | Applied | `Controllers/AccountController.cs:25-33` (`[HttpPost]`); `Tests/Web/SecurityTests.cs:204-240` (GET 405, POST redirect, cookie cleared) |
| C7 | `Url.IsLocalUrl` on every return or redirect parameter | Applied | `AccountController.cs:42-45`; `SecurityTests.cs:243-262` (five hostile values). Only one return-address parameter exists in the code (`SignIn`). |
| C8 | Deny-by-default test: every action challenges anonymous users | Applied | `Program.cs:136` (fallback policy); `SecurityTests.cs:51-110` (enumerates every controller action, expects 302 to the authorize endpoint unless `[AllowAnonymous]`); second test `SecurityTests.cs:96-110` pins the allow-anonymous set to `Account.SignedOut` and `Home.Error` |
| C9 | `AutoValidateAntiforgeryToken` globally, plus a test that every POST is validated | Applied | `Program.cs:139`; `SecurityTests.cs:153-182` (every POST action without a token gets 400). Weak tail assertion: L-01. |
| C10 | Map the name claim explicitly; no inbound claim mapping | Applied | `Infrastructure/StaffAuthentication.cs:80-81` (`MapInboundClaims=false`, `NameClaimType=preferred_username`); `DraftAndIdentityTests.cs:212-224` |
| C11 | Stable draft-store key with expiry and size cap | **Partly applied; size cap not applied and not declared** | Expiry applied (`Infrastructure/InMemoryDraftOrderStore.cs:44-53`; tests `DraftAndIdentityTests.cs:81-95` and `OrderDeskFlowTests.cs:253-270`). Key is the signed-in name (declared D1b deviation 3). **Size cap: absent** (`InMemoryDraftOrderStore.cs:19, 56-67`; no cap in `WebOptions.cs:10-17`). Not in the D1b council table, ADR-021, or the notes. See **H-01**. |
| C12 | Credential seam: certificate or federated identity, fail-fast, never a `ClientSecret` setting | Applied (federated and `None`; certificate implementation OPEN-1) | `Infrastructure/StaffAuthentication.cs:16-19, 87-94`; `Infrastructure/WebOptions.cs:172-184` (fails start for an unknown credential type); no `ClientSecret` anywhere (grep) |
| C13 | Extend secret-scan patterns | **Partly applied** | Extended pattern list used in a one-off grep (D1b, ADR-018 decision 7, notes section 5). No repeatable check exists in the repo (US-NET-012 is Partly). |
| F1 | Add a Windows or Linux CI run (OPEN-4) and a database-backed smoke test (OPEN-12) | Not done; recorded as OPEN | Notes section 9.2 (OPEN-4, OPEN-12) |
| F2 | Resolve LB-19..21 provenance with the product owner | Not done; recorded as OPEN-11 | Notes OPEN-11. The release file still says the tag exists (`dotnet-r1.md:25-35`). |
| F3 | Tidy plan placeholders DEC-2 and LB numbering | **Not done** | `plans/2026-12-06/dotnet-r1-modernization-plan.md:25` still reads `DEC-2 \| Conflicts \| See rows LB-xx below`. See L-10. |

Result: 10 of 13 architect conditions applied; C11 is partly applied and undeclared (H-01); C13 partly applied and declared; C12 applied with the certificate path declared OPEN. The three follow-ups F1 and F2 are recorded as OPEN, and F3 is open.

## 6. Behaviour comparison with the legacy 4.8 code (HEAD)

| Behaviour | Legacy 4.8 (HEAD) | Now | Result |
|---|---|---|---|
| Route | `{controller}/{action}/{id}`, defaults Home/Index | `{controller=Home}/{action=Index}/{id?}` | Same |
| Stylesheet URL | `/Content/site.css` | Same URL, file moved to `wwwroot` (same bytes) | Same (test `OrderDeskFlowTests.cs:323-333`) |
| Who may use the app | Windows auth, `<deny users="?"/>` | OIDC; fallback policy `RequireAuthenticatedUser` | Changed, declared (ADR-020) |
| Anonymous request | Blocked by 401 path under Windows auth | 302 to the Entra authorize endpoint | Changed, declared (notes section 4) |
| Anti-forgery on POST | Per action on four POST actions | Global on every POST; test covers every POST | Same or stronger |
| Unknown customer on Index | `HttpNotFound` | `NotFound` | Same (test) |
| Invoice 404 cases | `HttpNotFound` | `NotFound` | Same (test covers three cases) |
| Copy then Draft | Session draft, redirect to Draft | Draft store, redirect to Draft | Same (test) |
| Draft submit success | Redirect to Details with "Order X was created." | Same | Same (test) |
| Draft submit error | Returns the view with the model error, keeps edits in session | Returns the view with the model error; saves edits back to the store | Same (test `OrderDeskFlowTests.cs:215-232`) |
| Draft after submit | `Session.Remove` | `_drafts.Remove` | Same (test) |
| Status change | Redirect to Details; refused transition shows message | Same | Same (test) |
| Status change by a user with no name | Passed `null` to the service | Refused before save with a message | Changed, declared (US-NET-020) |
| Copy an order of another customer | Unhandled, 500 | Unhandled, 500 (pinned by test) | Same (legacy behaviour kept, residual R-11) |
| Error page for a 500 | `HandleErrorAttribute` view `Shared/Error` with `HandleErrorInfo` | `ErrorViewModel`; generic text; request reference | Changed, declared (C2) |
| Error page for an unknown URL, signed in | IIS or ASP.NET default 404 page | "Page not found" page with status 404 | **Changed, not declared** (M-03) |
| Sign-out button | None | POST form in the header of every signed-in page | **Changed, not in the "behaviour kept" section** (M-03) |
| Unhandled error logging | `Application_Error` to the Windows Event Log | `IExceptionHandler` to `IErrorLogger` over `ILogger<T>`; exactly one entry | Changed, declared (ADR-019) |
| Order history cut-off | `DateTime.Today` on the host, 24 months from config | `IBusinessClock.Today` in Europe/Paris, 24 months from options | Changed, declared (ADR-021); equal only on a Paris host |
| Order date | `DateTime.Now` on the host | Europe/Paris | Changed, declared (ADR-021) |
| Display culture | Host culture (undocumented) | `fr-FR`, pinned | Changed, declared ASSUMPTION (R-8) |
| Draft lifetime | InProc session, 60-minute sliding | In-memory, 60-minute sliding; lost on restart | Window same; loss declared (ADR-021) |
| Invoice share | `\\NWFS01\invoices` in `Web.config` | Setting `OrderDesk:InvoiceSharePath`, blank default in `appsettings.json` | **Value dropped, not declared** (M-01) |
| Order status dropdown | `EnumHelper.GetSelectList(typeof(OrderStatus))` | `Html.GetEnumSelectList<OrderStatus>()` | Assumption A2; no test pins it (L-04) |
| Pricing, volume, Gold, rounding | `PricingService` | Unchanged | Same |
| SQL text | `SqlOrderDeskStore` | Unchanged (13 SQL lines identical) | Same |
| Connection string | `Integrated Security=SSPI` in `Web.config` | No credential keyword; token attached at connect time | Changed, declared (ADR-018) |

## 7. Findings (ordered by severity)

Each finding has the evidence and the smallest fix. Severity is the reviewer's grade. Owners are named for OPEN items only where the sources name them.

### High

**H-01: Council condition C11 (draft-store size cap) neither applied nor declared.**
* Evidence: `src/Northwind.OrderDesk.Web/Infrastructure/InMemoryDraftOrderStore.cs:19` (unbounded `Dictionary<string, Entry>`), `:56-67` (`Save` adds a key without a count check). `DraftOrderOptions` in `Infrastructure/WebOptions.cs:10-17` has only `IdleMinutes`. The council row in `decisions.md` requires "stable draft-store key with expiry and size cap". The D1b council table has no row for it, and ADR-021 decisions 1 and 2 do not mention a cap.
* Impact: memory grows with each distinct signed-in name that starts a draft. Expired entries are removed only when another draft is saved (`RemoveExpired`, line 82-97) or when the same user reads the store again. Realistic likelihood is low because the population is staff (ASSUMPTION, not counted), so this is a gate failure more than an exploit.
* Smallest fix: either (a) add `DraftOrder:MaxDrafts` to `DraftOrderOptions` with a `>0` validator, evict the least recently used entry when `Save` would exceed it, and add one test; or (b) record the deviation explicitly in ADR-021 decision 2 and the D1b council table, with acceptance by the ADR-021 owner (Lena Varga).

### Medium

**M-01: US-NET-010 AC2 deviation not declared: `InvoiceSharePath` value dropped.**
* Evidence: `src/Northwind.OrderDesk.Web/appsettings.json:17` is `"InvoiceSharePath": ""`. HEAD `Web.config` had `\\NWFS01\invoices`. `docs/product/backlog-dotnet.md` US-NET-010 AC2 lists `InvoiceSharePath` among settings that "keep their names and values for local development". The notes (section 3, section 9) and ADR-018 name only `NWSQL01` and the SMTP host as kept values.
* Smallest fix: set `"InvoiceSharePath": "\\\\NWFS01\\invoices"` in `appsettings.json`. A path is not a secret, and the Development profile still overrides it. Startup does not test the path exists, so this does not break the local run. Alternatively, record the deviation with its reason in ADR-018 consequences and notes section 3.

**M-02: Missing-setting start-up failures not implemented for two Must settings; defaults apply silently.**
* Evidence: `src/Northwind.OrderDesk.Core/Configuration/OrderDeskOptions.cs:18` (`OrderHistoryMonths = 24`); validator `:55-58` checks only `<= 0`. `src/Northwind.OrderDesk.Web/Infrastructure/WebOptions.cs:16` (`IdleMinutes = 60`); validator `:23` checks only `<= 0`. US-NET-010 AC3 says a missing `OrderHistoryMonths` stops start-up naming it. US-NET-018 AC3 says a missing or zero setting stops start-up. Only the zero/negative case is declared (D1b deviation 1). The missing case is not.
* Smallest fix: make both properties nullable with no in-code default, let `appsettings.json` carry the default, and fail validation when the value is null. Use `.Value` where `OrdersController.cs:54` reads the months. Add one test per setting. Then move notes section 7 statuses as in M-04.

**M-03: Modernization notes overclaim "behaviour kept"; two user-visible changes are not disclosed there.**
* Evidence: `docs/modernization/dotnet-r1-modernization.md:97` says "view markup (apart from one helper line)" is as before. `src/Northwind.OrderDesk.Web/Views/Shared/_Layout.cshtml:12-20` adds a "Sign out" POST form to every signed-in page header. `Views/Shared/Error.cshtml:5-18` adds a "Page not found" variant for status 404 and a "Reference:" line. HEAD `Shared/Error.cshtml` covered only the 500 page. Notes line 99 ("Known small differences") lists only culture and the anonymous 302.
* Smallest fix: add the sign-out control, the 404 variant and the reference line to notes section 4 "Known small differences" and correct line 97. Text change only; no code change.

**M-04: Story statuses in notes section 7 are overclaimed.**
* Evidence: `dotnet-r1-modernization.md:148` US-NET-010 "Enabled" (see M-02). Line 156 US-NET-018 "Enabled" (see M-02). Line 153 US-NET-015 "Enabled", but no test reads `Logging:LogLevel` or the no-configuration default (grep of `src/Northwind.OrderDesk.Tests` for `LogLevel` and `Logging:` finds only `LogLevel` fields on the test capture class), so AC1 and AC3 are not shown. Line 154 US-NET-016 cites "JSON round-trip and store tests (11)"; the 11 tests in `DraftAndIdentityTests.cs` cover draft, identity, audit and OIDC, and only four test the draft.
* Smallest fix: set US-NET-010 and US-NET-018 to Partly (or close M-02 and keep Enabled), set US-NET-015 to Partly or add a logging-level test, and correct the "(11)" wording. Result after the change: 13 Enabled and 9 Partly, not 16 and 6. The product owner confirms statuses (ASSUMPTION in notes section 9.1, owner Lena Varga).

**M-05: `AllowedHosts` is `*` in the committed default.**
* Evidence: `src/Northwind.OrderDesk.Web/appsettings.json:11` `"AllowedHosts": "*"`. The HTTPS redirect (`Program.cs:155-158`) and the OIDC redirect and post-logout addresses are built from the request host (asserted in `Tests/Web/SecurityTests.cs:129, 217`). Entra validates the registered redirect URI, so the sign-in risk is contained; the HTTPS redirect target still follows the Host header.
* Smallest fix: set `AllowedHosts` to the public host name or names through the Azure environment settings (value owned by the Azure track, OPEN-17). Keep `*` only in `appsettings.Development.json`.

**M-06: The `Testing` environment name silently disables HTTPS, and `None` credential is accepted, outside Development.**
* Evidence: `Program.cs:145` (`secureTransport` is false when the environment is `Testing`, which also turns off HSTS and the HTTPS redirect at `:155-158`). `Infrastructure/WebOptions.cs:177-179` accepts `CredentialType=None` when the environment is Development or Testing. `appsettings.Development.json:5-9` sets `None`, and this file is part of the publish output (`orderdesk-web`). ES-23 environment names are `tst` and `prd`, but nothing stops an Azure app from setting `ASPNETCORE_ENVIRONMENT=Testing`.
* Smallest fix: use an explicit boolean setting, for example `OrderDeskWeb:AllowInsecureTestHost`, that only the test factory sets, and accept `CredentialType=None` only when `IsDevelopment()`. Move the test host to the explicit setting; this touches the tests that use `EnvironmentName = "Testing"`.

**M-07: Sign-in authority is not restricted to a tenant (unverified: no tenant here).**
* Evidence: `Infrastructure/WebOptions.cs:156-165` checks only that the authority is an absolute https address. `Infrastructure/StaffAuthentication.cs:74` sets it as the OIDC authority with no `ValidIssuer` or tenant check. The notes' Kestrel probe used `https://login.microsoftonline.com/common/v2.0` (notes section 5). The code would accept a multi-tenant authority; whether Entra then issues tokens for other tenants was not tested.
* Smallest fix: require the tenant's own authority (or a configured tenant id) and reject `common`, `organizations` and `consumers` in the validator. Set `TokenValidationParameters.ValidIssuer` to that issuer. Add a test that `common` fails start-up. Owner: Ahmed Benali (OPEN-1).

**M-08: HTTPS redirect may loop behind a TLS-terminating proxy outside loopback (unverified).**
* Evidence: forwarded headers are trusted only from `OrderDeskWeb:KnownProxies` and `KnownNetworks` (`Program.cs:86-98`), both empty in `appsettings.json` (`:34-35`). The framework default trusts loopback only. `UseHttpsRedirection` runs outside Development and Testing (`Program.cs:155-158`). If a platform proxy outside loopback terminates TLS and the app ignores its `X-Forwarded-Proto`, `Request.Scheme` stays `http` and the redirect repeats. The notes do not mention this risk; they list tzdata and a CA bundle only.
* Smallest fix: document the requirement in ADR-017 consequences and notes section 8: the Azure environment sets `OrderDeskWeb:KnownNetworks` or `KnownProxies` for the platform proxy. Add it to OPEN-17. No code change if the platform terminates TLS in process.

### Low

**L-01: "Nothing changed" assertions are weaker than they read.** `Tests/Web/SecurityTests.cs:180` and `OrderDeskFlowTests.cs:229` count saved orders whose number starts with `NW-0`. They pass if the numbering format changes. Fix: snapshot `factory.Desk.SavedOrders.Count` before the POSTs and assert equality afterwards.

**L-02: Culture group-separator regex accepts any separator.** `Tests/Web/ErrorAndCultureTests.cs:22` matches any whitespace or numeric entity. It does not pin U+202F or U+00A0. Fix: assert the exact separator from `CultureInfo.GetCultureInfo("fr-FR").NumberFormat.NumberGroupSeparator`, HTML-encoded as the page is.

**L-03: Stale XML comment.** `src/Northwind.OrderDesk.Core/Drafts/IDraftOrderStore.cs:6-7` says "Seam only in this stage ... belongs to the Web stage". The Web implementation (`InMemoryDraftOrderStore`) now exists. Fix: reword to name the implementation.

**L-04: Status drop-down not pinned by any test (assumption A2).** `Views/Orders/Details.cshtml:41` replaces `EnumHelper.GetSelectList` with `GetEnumSelectList<OrderStatus>()`. Core `OrderStatus` has no display attributes, so labels are the enum names under either helper; I could not confirm the MVC 5 helper's output from source here. Fix: add a test asserting option values 0, 1, 2, 3, 4, 9 and their labels; keep A2 open until a 4.8 page is compared.

**L-05: No Content-Security-Policy, `frame-ancestors` or `X-Content-Type-Options` headers.** The legacy app did not set them either, so this is not a regression. Fix: optional middleware with a test, or record as OPEN.

**L-06: Draft key is case-sensitive.** `InMemoryDraftOrderStore.cs:19` uses `StringComparer.Ordinal`. A change of letter case in the claim starts a new, empty draft (ADR-020 keeps the claim case as issued). No fix needed in r1; add to the OPEN-14 note.

**L-07: Synchronous token call on every connection open.** `Data/AzureIdentityAccessTokenProvider.cs:27` calls `GetToken` synchronously, and `Data/SqlConnectionFactory.cs:53-57` calls it on every `Create()`. This blocks a request thread on the first token fetch; the credential caches later calls. Fix (later release): an async token path used before `OpenAsync`.

**L-08: US-NET-011 AC4 start-up case has no test.** The validator exists (`Infrastructure/WebOptions.cs:38-49`, wired at `Program.cs:45-48`). `Tests/Web/SecurityTests.cs:328-333` covers three other settings. Fix: add `ConnectionStrings:OrderDesk` to the same test.

**L-09: Local squad state is untracked and not ignored.** `consumption-sessions.json` and `history/*.md` show as `??` in `git status`, and `.gitignore` does not cover them. Local accounting should stay local (responsible-use contract). Fix: add the squad local-state paths to `.gitignore`, or keep them out of the commit set.

**L-10: Council follow-up F3 not applied.** `plans/2026-12-06/dotnet-r1-modernization-plan.md:25` still has the placeholder row `DEC-2 | Conflicts | See rows LB-xx below`. Fix: remove the row (a plan edit by the lead; outside this review's write set).

**L-11: Release file overclaims NFR-05 (route to the product owner).** `docs/product/releases/dotnet-r1.md:74` says NFR-05 is "full for the code side", but US-NET-012, the repeatable no-secret check, is Partly. Not edited here. Route to Lena Varga (OPEN-11).

**L-12: Test-count wording in the notes.** `dotnet-r1-modernization.md:154` cites "JSON round-trip and store tests (11)". Only four tests in `DraftAndIdentityTests.cs` cover drafts; the other seven cover identity, audit and OIDC. Covered together with M-04.

## 8. Plan deviations

| Kind | Item | Declared? |
|---|---|---|
| Planned, not done | Temporary `System.Configuration.ConfigurationManager` package (LB-13, Phase 1 stop-over) | Yes (D1a deviation 2) |
| Planned, not done | Failure-case check for US-NET-005 AC2 (a pricing assertion flipped on a throw-away copy) | Yes (notes section 6, D3) |
| Planned, not done | Golden capture of the `Details` page compared with a 4.8 capture (Phase 3, R2) | Yes, Unverified (notes section 6) |
| Planned, not done | Council follow-up F3 (plan placeholder tidy) | **No** (L-10) |
| Planned, not done | Council follow-ups F1 and F2 | Yes, OPEN (notes section 9.2) |
| Planned, not done | Council condition C11 size cap | **No** (H-01) |
| Planned, not done | US-NET-010 AC2 `InvoiceSharePath` value; AC3 missing-setting failures | **No** (M-01, M-02) |
| Planned, done differently | Web `Build.0` lines removed in D1a, restored in D1b (solution stayed green) | Yes |
| Planned, done differently | Draft idle setting `DraftOrder:IdleMinutes` vs story `DraftTimeoutMinutes` | Partly (zero and negative declared; missing case not, M-02) |
| Planned, done differently | `UseHttpsRedirection` and HSTS outside Development and Testing (council override of the plan) | Yes (D1b deviation 7) |
| Planned, done differently | Store key is the signed-in name, not a stable id | Yes (D1b deviation 3; council asked for "stable") |
| Done, not planned | `IUserContext` in Core (council condition) | Yes (D1a deviation 3) |
| Done, not planned | `CredentialType` setting and `ManagedIdentityClientId` | Yes (ADR-020 decision 2) |
| Done, not planned | `SqlEncrypt` and `SqlTrustServerCertificate` (council condition) | Yes (D1a deviation 4) |
| Done, not planned | Sign-out button in `_Layout` and the `SignedOut` page | Yes in section 2.3; **not** in "behaviour kept" (M-03) |
| Done, not planned | Anonymous 302 for unknown URLs (fallback policy) | Yes (D1b deviation 6) |
| Done, not planned | 404 page variant | **No** (M-03) |
| Done, not planned | `AllowedHosts: "*"` | **No** (M-05) |
| Done, not planned | `Testing` environment as a bypass | **No** (M-06) |
| Done, not planned | Kestrel probe wrote framework data-protection keys under `~/.aspnet` (outside the repository) | Yes (D3 deviation 1) |

## 9. Conditions honored

See section 5. Summary: 10 of 13 architect conditions fully applied; C11 partly applied and undeclared (H-01); C13 partly applied and declared; F1 and F2 recorded as OPEN; F3 not applied.

## 10. Security and privacy review (adversarial pass)

Checked and found sound:

* No secret, token or connection string with a credential in any committed file or in the change set (section 3 checks). `.gitignore` excludes build output.
* Connection string holds server, database and application name only (`appsettings.json:13`). Token attached only when no credential keyword is present (`SqlConnectionFactory.cs:37-40`); SqlClient encryption default kept unless configured.
* Log entries: the error logger logs the fixed message and the exception only; a test asserts no request body, connection string or token appears (`ErrorAndCultureTests.cs:73-95`). `IdentityModelEventSource.ShowPII=false` (`Program.cs:35`). `SaveTokens=false`.
* Authentication: fallback policy requires an authenticated user (`Program.cs:136`); `[AllowAnonymous]` only on `Home.Error` and `Account.SignedOut`; PKCE `S256`; code flow; inbound claim mapping off.
* Open redirect: the only return parameter goes through `Url.IsLocalUrl` (`AccountController.cs:42-45`), and the post-logout target is a constant path (`:31`).
* Cookies: auth, anti-forgery, TempData, correlation and nonce cookies are `SecurePolicy=Always` (`Program.cs:112-117, 127-131`; `StaffAuthentication.cs:84-85`). Auth cookie `HttpOnly`, `SameSite=Lax`.
* Anti-forgery on every POST (global filter, `Program.cs:139`). Error action has `[IgnoreAntiforgeryToken]` and `[AllowAnonymous]` and changes nothing.
* XSS: all changed Razor output is encoded; no `Html.Raw` in the code I read (`Views/*`). `_Layout` shows `User.Identity.Name` encoded.
* Path traversal on invoices: `InvoiceStore.GetInvoicePath` checks invalid file-name characters and `..` (legacy code, unchanged).
* Draft privacy: keyed by the signed-in name; another user gets a redirect (`OrderDeskFlowTests.cs:235-250`).
* Forwarded headers trusted only from configured proxies (`SecurityTests.cs:277-298`).
* JSON draft DTO uses `System.Text.Json` without type discrimination.
* SQL statements unchanged and parameterised, as in the legacy code.

Gaps found (see findings): M-05 (Host header), M-06 (environment bypass), M-07 (tenant), M-08 (HTTPS and proxy), L-05 (headers), R-10 (Development settings in the artefact).

Accepted and declared, not findings: any signed-in staff member can view any customer's orders and change any status (legacy behaviour; OPEN-13); draft and data-protection keys are not encrypted at rest (OPEN-6).

## 11. Documentation claim check

| Claim | Where | Verdict |
|---|---|---|
| 92 tests pass; 28 + 14 + 50 | notes section 5, ADR-017, D1a, D1b | Verified (section 3) |
| 3 projects; `grep -c "^Project("` = 3 | notes section 2.1, ADR-017 | Verified |
| 7 warnings, all MSTEST0006 | notes section 5, ADR-017 | Verified |
| Pricing and domain untouched | notes section 4, ADR-017 | Verified |
| 28 original assertions unchanged | notes section 4 | Verified |
| Story statuses 16 Enabled, 6 Partly | notes section 7 | Overclaimed (M-02, M-04) |
| SQL text byte-identical | ADR-018 decision 3, ADR-021 decision 5 | Verified (SQL line count and diff) |
| `Session[` gone from src | ADR-021 decision 1 | Verified (grep) |
| `SqlClient` 8.0.0 exists | notes section 6 | Verified on the feed (not probed) |
| Anonymous requests get 302 to Entra in a Kestrel run | notes section 5, ADR-020 decision 3, D3 | **Not re-run here**; cited |
| Publish produced `Northwind.OrderDesk.Web.dll` | ADR-017 consequences, notes section 5 | **Not re-run here**; cited from D1b |
| "View markup (apart from one helper line)" unchanged | notes section 4 | Overclaimed (M-03) |
| Route, `/Content/site.css` URL unchanged | notes section 2.3 | Verified |
| `Europe/Paris` needs tzdata or ICU on hosts | notes section 6, ADR-021 consequences | Stated as not verified; agreed |
| `fr-FR` groups with U+202F in .NET 10 and U+00A0 in .NET Framework | notes section 4, ADR-017 decision 7 | Plausible; not checked here; flagged in the notes |
| OPEN owners named | notes section 9.2 | Mostly named; OPEN-10 names "the Order Desk owner (IT team)" with no person (ES-04 asks for a person; the notes say so) |
| ADR-017..021 cite sources (ES-02) and mark assumptions (ES-03) | all five ADRs | Verified |
| Track and release tags on the notes and the ADRs (ES-30, ES-31) | headers of notes and ADRs | Verified |
| Release tag `product/dotnet-r1` exists (local) | release file section 2; `git tag -l` | Verified (`product/dotnet-r1` listed) |

## 12. Residual risks (not findings, but open)

| ID | Risk | Evidence and owner |
|---|---|---|
| R-1 | ES-18 requires `dotnet test` on Windows, macOS and Linux. Only macOS was run (here and in the change records). No CI file exists. **Medium evidence gap.** | Notes section 6; OPEN-4 (Ahmed Benali) |
| R-2 | Real Entra sign-in, token redemption, managed-identity client assertion and `preferred_username` content are not exercised. | OPEN-1 (Ahmed Benali); ADR-020 |
| R-3 | Real SQL Server and the `AzureIdentityAccessTokenProvider` path are not exercised; `SqlOrderDeskStore` is not run against a database. | OPEN-12; ADR-018 |
| R-4 | `DefaultAzureCredential` tries several sources; may need narrowing to managed identity only. | ADR-018 consequences (Ahmed Benali) |
| R-5 | Drafts are lost on restart or deployment; one instance assumed. | OPEN-6; ADR-021 (Lena Varga accepts; not yet recorded) |
| R-6 | Data-protection keys are written unencrypted to the configured folder; key sharing across instances not designed. | OPEN-6; ADR-020 decision 4 |
| R-7 | Invoices cannot be read from App Service with this build alone; the share is not reachable from the host. | OPEN-9 (Julien Moreau, Ahmed Benali); ADR-021 consequences |
| R-8 | `fr-FR` display culture and the `Details` markup against 4.8 are not compared (assumptions A2 and RO-13). | OPEN-8 (Lena Varga, Ahmed Benali) |
| R-9 | US-NET-005, US-NET-006 and US-NET-012 are Partly: no pipeline file, no failure-case run, no repeatable secret check. | OPEN-4; notes section 7 |
| R-10 | `appsettings.Development.json` ships in the publish output with `CredentialType: None`. Harmless while the environment is not Development; see M-06. | Notes section 2 (artefact) |
| R-11 | Copying another customer's order returns 500 (legacy, pinned by `OrderDeskFlowTests.cs:273-284`). | Legacy behaviour; no owner named |
| R-12 | No role check: any signed-in staff member can view any order and change any status. | OPEN-13 (Lena Varga); ADR-020 decision 7 |
| R-13 | The Kestrel probe and publish were not repeated here. The Kestrel probe also wrote framework data-protection keys under `~/.aspnet` (outside the repository). | Notes section 5, D3 deviation 1 |
| R-14 | `Europe/Paris` and the discovery call need tzdata or ICU and a CA bundle in containers; not verified on Windows or in a container. | ADR-021 consequences; notes section 6 |

## 13. Closure conditions

To move from Pass-With-Findings to a clean close of dotnet-r1:

1. Resolve H-01: add the draft-store cap with a test, or record the deviation in ADR-021 and the D1b council table with acceptance.
2. Resolve the undeclared deviations M-01 and M-02 (or record them), and correct the story statuses per M-04.
3. Correct the notes overclaims M-03 and L-12 (text only).
4. Record M-05 to M-08 as Azure-track prerequisites under OPEN-17 and OPEN-1, or fix M-05 and M-06 in code.
5. Route L-11 to the product owner.

No code change in this review's scope was made. Every fix above is for the owning role (Squad Implementor for code, the D3 owner for the notes, the Architect or ADR owner for the ADRs).

## 14. Review record

* Written to: `.copilot-tracking/squad/members/dotnet-modernization/reviews/2026-12-06/dotnet-r1-review.md` (this file).
* Squad state (`state.json`, `history/`) not written by this charter. The Scribe persists the history entry from the return.

Status: complete
