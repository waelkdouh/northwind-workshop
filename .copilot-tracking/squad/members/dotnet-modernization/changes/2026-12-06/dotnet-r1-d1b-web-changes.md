# Change record: dotnet-r1 D1b, Web to ASP.NET Core MVC, draft store, staff sign-in (Phases 3-5)

| Field | Value |
|---|---|
| Date | 2026-12-06, `depth=quick` |
| Plan | `plans/2026-12-06/dotnet-r1-modernization-plan.md` (Phases 3-5, LB-01, LB-02, LB-04, DEC-3, draft-store row) |
| Input | D1a change record (`dotnet-r1-d1a-core-tests-changes.md`), `knowledge-docs/engineering-standards.md` (ES-13..19), research `dotnet-r1-modernization-research.md` |
| Scope | `src/Northwind.OrderDesk.Web/**`, `src/Northwind.OrderDesk.Tests/*.csproj` and `Tests/Web/**`, `src/Northwind.OrderDesk.sln`. Core, existing tests, `docs/`, ADRs: not edited (`git diff HEAD` on Core `Pricing` and `Domain`: empty). |
| Council conditions | Conditional (Medium), all applied; table below |

## Files changed

### Web (`src/Northwind.OrderDesk.Web`)
| File | Change | Why |
|---|---|---|
| `Northwind.OrderDesk.Web.csproj` | Rewritten: `Microsoft.NET.Sdk.Web`, `net10.0`, `Nullable`/`ImplicitUsings` off, assembly metadata moved from AssemblyInfo (3.4.0.0), `Microsoft.AspNetCore.Authentication.OpenIdConnect` 10.0.15, ProjectReference to Core. Same project GUID in the sln | ES-14, US-NET-007 |
| `Global.asax`, `Global.asax.cs`, `App_Start/*`, `packages.config`, `Web.config`, `Views/Web.config`, `Properties/AssemblyInfo.cs`, `Infrastructure/ServiceFactory.cs` | Deleted (`git rm`) | US-NET-007 AC2, US-NET-008 AC4 |
| `Content/site.css` | `git mv` to `wwwroot/Content/site.css` (rename, same bytes; URL `/Content/site.css` unchanged) | Plan Phase 3 |
| `Program.cs` (new) | Composition root: options + `ValidateOnStart`, DI replacing `ServiceFactory`, exception handler, forwarded headers, data protection, cookies, OIDC, fallback policy, global anti-forgery, request culture, route `{controller=Home}/{action=Index}/{id?}`; `IdentityModelEventSource.ShowPII = false`; `public partial class Program` for the test host | US-NET-007..009, 019 |
| `appsettings.json` (new) | Keys from old `Web.config`: `ConnectionStrings:OrderDesk` (server and database only), `OrderDesk:*`, `SmtpHost`/`SmtpPort`/`OrderConfirmationFrom` (flat, so an env var of the same name overrides, LB-04), `DraftOrder:IdleMinutes`, `Authentication:Staff:*` (empty), `OrderDeskWeb:*`, logging levels | ES-15, ES-17, LB-04 |
| `appsettings.Development.json` (new) | `InvoiceSharePath: invoices`, `CredentialType: None` (Development only) | local runs |
| `Infrastructure/WebOptions.cs` (new) | `DraftOrderOptions`, `SqlConnectionSettings`, `HostingOptions` (culture, key path, trusted proxies), `StaffAuthenticationOptions` and their `IValidateOptions` classes; every message names the setting | US-NET-010 style, US-NET-019 AC3 |
| `Infrastructure/StaffAuthentication.cs` (new) | `IClientAssertionProvider` seam, managed-identity (federated) implementation, `ConfigureStaffOpenIdConnect` (code flow, PKCE, `MapInboundClaims=false`, `NameClaimType=preferred_username`, no saved tokens, secure correlation/nonce cookies, constant local post-logout path) | LB-01, LB-02, council |
| `Infrastructure/InMemoryDraftOrderStore.cs` (new) | `IDraftOrderStore` over process memory: JSON DTO per user, idle expiry 60 min, access restarts it; `DraftOrderJson` round trip (lines rebuilt through the public list) | US-NET-016..018, ADR-009 |
| `Infrastructure/RequestServices.cs` (new) | `HttpContextUserContext : IUserContext` (name claim, trimmed); `UnhandledExceptionLogger : IExceptionHandler` writing through `IErrorLogger`, swallowing logger failures | US-NET-014, US-NET-020 |
| `Controllers/HomeController.cs` | `IActionResult`, `[ValidateAntiForgeryToken]` removed (global), new `[AllowAnonymous]` `Error` action | US-NET-009 |
| `Controllers/OrdersController.cs` | Constructor injection (`IOrderRepository`, `OrderService`, `IInvoiceStore`, `IDraftOrderStore`, `IUserContext`, `IBusinessClock`, `OrderDeskOptions`); `HttpNotFound` to `NotFound`; `Session` to `IDraftOrderStore`; history cut-off from `IBusinessClock.Today` (LB-05); audit name checked (empty or over 100 chars refused before any save); `[HttpGet]` added on the GET `Draft`; draft saved back after a refused submit (the old session object kept the edits) | US-NET-008, 016..018, 020 |
| `Controllers/AccountController.cs` (new) | `SignIn` (return address only if `Url.IsLocalUrl`, else home), `SignOut` POST (constant local post-logout address), `SignedOut` `[AllowAnonymous]` | US-NET-021 |
| `Models/ErrorViewModel.cs` (new) | Replaces `HandleErrorInfo`; holds request id and status only | council |
| `Views/_ViewImports.cshtml` (new) | Namespaces from the old `Views/Web.config` plus MVC tag helpers | Phase 3 |
| `Views/Shared/Error.cshtml` | Model `ErrorViewModel`; generic text, 404 variant, request reference, no exception detail | council |
| `Views/Orders/Details.cshtml` | `EnumHelper.GetSelectList(typeof(OrderStatus))` to `Html.GetEnumSelectList<OrderStatus>()` (the only markup-logic change) | A2 |
| `Views/Shared/_Layout.cshtml` | Sign-out button (POST form, tag helper adds the token) next to the user name | US-NET-021 |
| `Views/Account/SignedOut.cshtml` (new) | Signed-out page | US-NET-021 |
| `Views/Home/Index.cshtml`, `Views/Orders/Index.cshtml`, `Views/Orders/Draft.cshtml`, `Views/_ViewStart.cshtml`, `Models/DraftOrderInput.cs`, `Models/OrderListViewModel.cs` | Unchanged | ES-19 |

### Tests and solution
| File | Change |
|---|---|
| `Northwind.OrderDesk.Tests.csproj` | Added `Microsoft.AspNetCore.Mvc.Testing` 10.0.15 and a ProjectReference to Web (still three projects, P2) |
| `Tests/Web/OrderDeskWebFactory.cs` (new) | In-process host: `InMemoryOrderDesk`, fake invoice store, fixed business clock, controllable `TimeProvider`, capturing logger, fake discovery document for the OIDC scheme (no network), **test-only** header-driven `TestAuthHandler` as the authenticate scheme |
| `Tests/Web/FaultController.cs` (new) | Test-assembly controller that throws (added to the test host only) |
| `Tests/Web/OrderDeskFlowTests.cs` (new, 17 tests) | All 9 actions, 404 cases, invoice rules, copy/draft/submit/remove, per-user privacy, idle expiry, status change, stylesheet URL, one anti-forgery token per form |
| `Tests/Web/SecurityTests.cs` (new, 14 tests) | See council table |
| `Tests/Web/ErrorAndCultureTests.cs` (new, 8 tests) | Error page and logging, culture |
| `Tests/Web/DraftAndIdentityTests.cs` (new, 11 tests) | Draft JSON round trip and store, audit name, OIDC options and client assertion |
| `src/Northwind.OrderDesk.sln` | Web `Build.0` lines (Debug, Release) restored; 3 `Project(` entries, same GUIDs |

Existing test files (`OrderServiceTests`, `OrderStatusRulesTests`, `PricingServiceTests`, `PricingGuardTests`, `SeamTests`, `Fakes/*`): not edited (`git diff` empty).

## Council conditions

| Condition | Result |
|---|---|
| Error view rewritten, no `HandleErrorInfo`, no detail outside Development | `ErrorViewModel`; tests: body has no message, type, stack frame (GET and POST failures); Development shows detail; unhandled exceptions also written through `IErrorLogger`, framework duplicate entry silenced in `appsettings.json` so exactly one Error entry (test) |
| Request culture pinned | `OrderDeskWeb:Culture`, default **`fr-FR`**; providers cleared (browser language ignored); validated at start (`GetCultureInfo(name, predefinedOnly)`); tests with `Accept-Language` null / en-US / de-DE and setting `en-US`. **ASSUMPTION, marked:** the old host culture is undocumented (RO-13 OPEN); `fr-FR` is the azure track's AC-12 proposal |
| Cookie `SecurePolicy=Always`, HSTS + HTTPS redirect, forwarded headers | Auth, antiforgery, TempData, correlation and nonce cookies `Always` (tests read `Set-Cookie`). `UseHsts` + `UseHttpsRedirection` when the environment is neither Development nor `Testing` (test: Production host gets HSTS and a 307 to https). Forwarded headers: `X-Forwarded-For`/`-Proto` only, trusted proxies/networks by `OrderDeskWeb:KnownProxies`/`KnownNetworks` (framework default = loopback only); test proves headers from an untrusted address are ignored and from a configured network are used |
| Data-protection key decision | `SetApplicationName("Northwind.OrderDesk")`; keys persisted to `OrderDeskWeb:DataProtectionKeyPath` when set, otherwise the framework default; no key in the repo. Production must set a persistent folder outside the repo (single instance assumed, ADR-009). Key encryption at rest is not configured (see open items) |
| Sign-out is POST with anti-forgery | `AccountController.SignOut` `[HttpPost]`; test: GET gives 405, POST without token 400, POST with token redirects to the Entra end-session endpoint and clears the cookie |
| `Url.IsLocalUrl` on every return/redirect parameter | `SignIn(returnUrl)` checks it (tested with `https://evil.example/`, `//evil.example/`, `/\evil.example`, `javascript:`, none); `SignOut` takes no address, the post-logout path is the constant `/Account/SignedOut` (test: a `returnUrl` is ignored); the sign-in challenge address is the request's own path |
| Deny-by-default test | Enumerates every controller action (Web and test assembly) through `IActionDescriptorCollectionProvider`; anonymous request must be challenged (302 to the authorization endpoint) except `[AllowAnonymous]`; second test: `[AllowAnonymous]` exists only on `Home.Error` and `Account.SignedOut` |
| `AutoValidateAntiforgeryToken` globally plus test | Global filter; test POSTs every action that declares POST (except `Error`, `[IgnoreAntiforgeryToken]`) without a token and expects 400 and no data change |
| `/health` | Not added (plan: no approved story, OPEN-7) |
| IdentityModel PII logging off; no tokens or connection strings logged | `ShowPII = false` set explicitly; `SaveTokens=false`; framework auth/IdentityModel logging at Warning; test asserts the error entry holds no request body, token, `Data Source`, `Initial Catalog` |
| Secret-scan patterns extended | There is no scan script in the repo (`tools/ready.*` has none). The validation grep below includes `ClientSecret` and `client_secret`; Web, Core and Tests have no match |

## Authentication shape (LB-01, US-NET-019..021)

* `Authentication:Staff:Authority` (absolute https) and `:ClientId` required; start-up fails naming the setting (tests); never anonymous (fallback policy `RequireAuthenticatedUser`; it also challenges URLs that match no endpoint).
* Authorization-code flow with PKCE (test reads `code_challenge_method=S256`, `response_type=code`, `redirect_uri`), `SaveTokens=false`, `MapInboundClaims=false`, `NameClaimType=preferred_username`; `IUserContext.UserName` = that claim, trimmed, case unchanged (LB-02).
* Credential: `Authentication:Staff:CredentialType` = `FederatedIdentity` (default, managed-identity client assertion through `IClientAssertionProvider`, wired in `OnAuthorizationCodeReceived`) or `None` (accepted only in Development and Testing; fails start-up otherwise). No secret setting exists; a certificate implementation can be added behind the seam.
* Test-only: `TestAuthHandler` (header `X-Test-User`) lives in the test assembly and is registered only by `OrderDeskWebFactory`.

## Validation (macOS, SDK 10.0.403; real output)

```
dotnet restore src/Northwind.OrderDesk.sln       -> All projects are up-to-date for restore. (first run restored Web and Tests packages)
dotnet build   src/Northwind.OrderDesk.sln -c Release -> Build succeeded. 0 Error(s), 7 Warning(s)   (Core, Web, Tests all built)
dotnet test    src/Northwind.OrderDesk.sln -c Release --no-build -> Passed! Failed: 0, Passed: 92, Skipped: 0, Total: 92
dotnet build / test (Debug)                       -> 0 Error(s), 7 Warning(s); Passed! Failed: 0, Passed: 92, Total: 92
dotnet test ... --filter FullyQualifiedName~Tests.Web -> Passed! Failed: 0, Passed: 50, Total: 50
```

* 92 = 42 prior (28 original + 3 guard + 11 seam) + 50 new Web tests. The 7 warnings are the existing `MSTEST0006` (`[ExpectedException]`, DEC-1); no new warning from Web or the new tests.
* Existing test files unchanged: `git diff --stat HEAD` over them prints nothing. `git diff --stat HEAD -- Core/Pricing Core/Domain`: empty.
* `grep -rnE "System\.Web|ConfigurationManager|HttpContext\.Current|EventLog"` over Web (excluding `bin/`, `obj/`): exit 1, no match.
* `grep -rniE "ClientSecret|client_secret|Password=|Pwd=|Integrated Security|AccountKey=|SharedAccessKey="` over `src` (excluding `bin/`, `obj/`): exit 1, no match.
* `grep -rnE "System\.Web|ServiceFactory|Session\[|Global\.asax" src --include=*.cs --include=*.cshtml --include=*.csproj`: exit 1, no match.
* `grep -rnE "ConfigurationManager|System\.Configuration|System\.Data\.SqlClient|EventLog"` over `src`: one hit, `Tests/Web/OrderDeskWebFactory.cs` (`StaticConfigurationManager`, an IdentityModel type, not `System.Configuration`); Web and Core: none.
* `grep -c "^Project(" src/Northwind.OrderDesk.sln` = `3`.
* `dotnet publish src/Northwind.OrderDesk.Web -c Release -o /tmp/orderdesk-web`: succeeded, `Northwind.OrderDesk.Web.dll` present (folder removed afterwards; nothing published anywhere).
* Real Kestrel run (Testing environment, `OrderDesk__*` and `Authentication__Staff__*` environment variables, authority `https://login.microsoftonline.com/common/v2.0` so discovery could be read, dummy client id, no sign-in attempted): `GET /Orders?customerId=100`, `/`, `/Orders/Details/1`, `/Nope/Nope` all `302` to `https://login.microsoftonline.com/common/oauth2/v2.0/authorize?...code_challenge=...`; `/Account/SignedOut` and `/Content/site.css` `200`; log grep for `bearer|access_token|id_token`: 0. Started without settings: process stops with `OptionsValidationException ... Setting 'OrderDesk:InvoiceSharePath' is not configured` and `... 'Authentication:Staff:Authority' is not configured`. Process stopped afterwards (`kill <pid>`).
* A first run with a fake authority and no network returned 500 on the challenge (discovery document unreachable): fail-closed, never anonymous.

### Could not prove
No real Entra sign-in (no tenant or app registration), no token redemption, no real client assertion (no managed identity), no real SQL Server, no Windows, no `net48` build, no real invoice share, no real browser (HTML checked as text only), no Linux. HSTS/https redirect proven in the test host only. Data-protection key persistence to a folder not exercised. `Details` markup versus the 4.8 output is compared by reading the views, not against a captured 4.8 page (R2).

## Deviations from the plan

1. `DraftOrder:IdleMinutes` (plan) used; the story text says `DraftTimeoutMinutes`. Zero or negative fails start-up naming `DraftOrder:IdleMinutes`.
2. US-NET-017 AC2 ("store created again over the same backing store") is not met: the plan's in-memory store loses drafts on restart, like the old InProc session. Production store and key sharing stay OPEN-6.
3. Draft key is the signed-in name (plan, `IDraftOrderStore` takes a user name), not a separate stable id; `preferred_username` can change or be reused. `IUserContext` has only `UserName` and Core was not edited.
4. `[HttpGet]` added to the GET `Draft` action (explicit verbs for the overload pair); POST actions lose `[ValidateAntiForgeryToken]` for the global filter (plan).
5. A refused audit name or a user without a name claim cannot copy an order (no draft key); message "Your sign-in has no user name, so nothing was saved." US-NET-020 only required the refusal on submit/status change.
6. The fallback policy also challenges unknown URLs (`/Nope/Nope` anonymous gives 302, signed-in gives 404 with the generic page). US-NET-007 AC3 is shown for a signed-in user.
7. `UseHttpsRedirection`/HSTS are on outside Development and `Testing` (the plan said "only if it does not break the test host"; the council condition overrides).
8. `fr-FR` formats group digits with U+202F (ICU) where .NET Framework on Windows used U+00A0; the visible result is the same, the character differs. Not verified against the 4.8 server.
9. `GET /Account/SignIn` has no `[AllowAnonymous]`: the fallback policy challenges first, then the action redirects to the local return address.
10. No `Properties/launchSettings.json` added. Local run needs environment variables or user secrets for `OrderDesk:InvoiceSharePath` (Development sets `invoices`) and `Authentication:Staff:Authority`/`:ClientId`.
11. Process: `Tests/Web/OrderDeskWebFactory.cs` was patched once with a short script, and two `appsettings` files were first written with a heredoc then recreated with the create tool; all other files were written with create/edit.
12. `SmtpHost`, `SmtpPort`, `OrderConfirmationFrom` are in `appsettings.json` with their old values and read by no code (no send code exists, LB-04).

## Open items

* OPEN-1: tenant, app registration, credential (certificate or federated identity) from the azure track; certificate-based `IClientAssertionProvider` not written.
* OPEN-6: production draft store, data-protection key location and encryption at rest (file keys are unencrypted unless a protector is added).
* OPEN-8 (RO-13): confirm the culture; `fr-FR` is an assumption.
* OPEN-10: does confirmation e-mail exist; SMTP keys are config only.
* Decide whether the draft key should be an immutable id (`oid`) instead of `preferred_username` (needs a Core `IUserContext` change).
* Container hosts need `tzdata` for `Europe/Paris` (from D1a) and a CA bundle for the OIDC discovery call.
* No CI file (OPEN-4); the build artefact name `orderdesk-web` is documented only by the publish command above (US-NET-006).
* `Microsoft.AspNetCore.*` packages pinned at 10.0.15 (same as Core's 10.0.15 extensions); `Microsoft.Data.SqlClient` 8.0.0 still not probed (R4).
* The US-NET-005 AC2 failure-case check (flip one pricing assertion on a throw-away copy) was not run in this deliverable; D1a covered the assertion-diff check.

Status: complete
