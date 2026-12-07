# ADR-017: .NET modernization baseline - `net10.0`, three projects, ASP.NET Core MVC in place, MSTest 3.11.x, tests with fakes only

| Field | Value |
|---|---|
| Date | 2026-12-06 |
| Track and release | `track-dotnet`, `dotnet-r1` (ES-30, ES-31) |
| Owner (decides) | Ahmed Benali, IT Manager; product owner of record: Lena Varga |
| Sources | ES-13, ES-14, ES-18, ES-19, ES-21, ES-27, CS-01, CS-02, CS-18, CS-19, CS-20, C-05, ASM-501, ASM-602, ASM-603, ASM-604, OPN-02, OPN-12, OPN-506, OPN-602, AC-01, AC-20, AC-21, AC-22, AC-23, ADR-001, ADR-013 |
| Release stories enabled | US-NET-001, US-NET-002, US-NET-003, US-NET-004, US-NET-005 (stand-in only), US-NET-006, US-NET-007, US-NET-008, US-NET-009 |
| Relation to azure-track records | **Refines** ADR-001 (runtime is a parameter): this record fixes what the `net10.0` value of `webRuntime` runs. **Does not adopt** ADR-013 (fourth `Exchange` project) for `dotnet-r1`; ADR-013 stays an azure-track record, unedited. |
| Related | ADR-001, ADR-009, ADR-013, ADR-018, ADR-019, ADR-020, ADR-021 |
| Status | Proposed (nobody has approved this record; unattended run, `depth=quick`) |

**Y-statement.** In the context of an Order Desk written for .NET Framework 4.8 (ASP.NET MVC 5, old project files, tests that only run inside Visual Studio) that must run on a supported runtime on any developer machine (CS-01, CS-02, CS-18, ES-14), facing a rule that existing behaviour and the 28 existing tests stay intact (ES-18, ES-19, CS-20), we decided to **port in place to `net10.0` with SDK-style project files, keep exactly the three projects `Core`, `Web` and `Tests`, move `Web` to ASP.NET Core MVC with the same URLs, use MSTest 3.11.x, and prove behaviour with in-memory fakes and an in-process test host only**, to keep pricing and screens the same while gaining `dotnet build` and `dotnet test` on every system, accepting that the Windows, `net48` and real-database behaviour was not run here and that no `net48` build is kept alive next to the new one.

**In plain words (ES-01).** The order screens and the price rules keep working the way staff know them. Only the technology underneath changes, so that the application can be built and tested on any computer and later hosted by the Azure team.

## Context

- **What exists.** Three projects in old-format files on .NET Framework 4.8 and ASP.NET MVC 5 (CS-01, CS-02); 28 tests (15 pricing, 9 order service, 4 status rules) that run only through the Visual Studio install (CS-18, CS-20, AC-21). The standards demand SDK-style `net10.0`, one solution with `Core`, `Web` and `Tests` (a new project only with a decision record), and "adapt a test to a new framework but never weaken an assertion" (ES-13, ES-14, ES-18, ES-19). (source: ES-13, ES-14, ES-18, ES-19)
- **Azure-track position.** ADR-001 hosts the app on Windows App Service with `webRuntime` as a parameter (`netframework-4.8` as the stand-in default, `net10.0` later). AC-20 to AC-23 describe the same port as a later wave. Which build the Azure track cuts over is **OPEN** (OPN-12, owner Ahmed Benali). (source: ADR-001, AC-20, AC-22, AC-23, OPN-12)
- **Research verified (2026-12-06, macOS, SDK 10.0.403):** a scratch project restored and ran MSTest 3.11.1 with `Microsoft.Data.SqlClient` 7.1.2 on `net10.0`; `[ExpectedException]` compiles on MSTest 3.11.1 (warning MSTEST0006) and does **not** exist in MSTest 4.5.3. `Microsoft.Data.SqlClient` 8.0.0 was **not** probed. (source: research V1, W1)
- **Verified after the work (change records D1a and D1b):** `dotnet build` 0 errors, `dotnet test` 92 passed of 92 in Release and Debug (28 existing + 3 pricing guard + 11 seam + 50 web tests); `PricingService.cs` and `Domain/*.cs` have no diff; no existing test file was edited; the solution has 3 `Project(` entries; `dotnet publish` of `Web` produced `Northwind.OrderDesk.Web.dll`. (source: D1a, D1b change records)

## Options considered

| Option | Verdict |
|---|---|
| A. Port in place to `net10.0`, three projects, ASP.NET Core MVC, MSTest 3.11.x, fakes and an in-process test host | **Chosen.** Smallest change that meets ES-13, ES-14, ES-18, ES-19. |
| B. Keep `net48` and add `net10.0` as a second target (multi-target) | Rejected: the logger, sign-in and configuration work would be built twice and `System.Web` cannot be shared with ASP.NET Core (research LB-07, R1). |
| C. A fourth `Exchange` project in this release (ADR-013, AC-15) | Rejected for `dotnet-r1`: US-NET-002 and ES-13 fix three projects; the exchange belongs to the Azure track (research LB-14). |
| D. MSTest 4.x or xUnit | Rejected: MSTest 4 has no `[ExpectedException]` (seven uses) so assertions would be rewritten; xUnit is a larger rewrite. ES-18 says adapt, not replace (DEC-1). |
| E. Tests against a real SQL Server container (AC-01) | Rejected for r1: ASM-602 names fakes and an in-process host, ES-27 forbids deploying anything; recorded as OPEN-12. |

## Decision

1. **Target and format.** All three projects are SDK-style, `net10.0` (ES-14). `Core` and `Tests` use `Microsoft.NET.Sdk`; `Web` uses `Microsoft.NET.Sdk.Web`. `Nullable` and `ImplicitUsings` are **off**, so no source line changes for them (ES-19). Assembly metadata and version 3.4.0.0 moved from `AssemblyInfo.cs` into the project files. (source: ES-14, ES-19, US-NET-001, US-NET-007)
2. **Exactly three projects (ES-13, US-NET-002).** No fourth project. **Review check:** `grep -c "^Project(" src/Northwind.OrderDesk.sln` must print `3`. `Tests` referencing `Web` (for the in-process test host) is a project reference, not a new project (assumption P2, owner Ahmed Benali). (source: ES-13, US-NET-002)
3. **ASP.NET Core MVC in place.** Same route `{controller=Home}/{action=Index}/{id?}`, same `/Content/site.css` URL (file moved to `wwwroot/Content`, same bytes), controllers and views ported syntax-only (the only markup-logic change: `EnumHelper.GetSelectList` became `GetEnumSelectList<OrderStatus>()`, assumption A2). `ServiceFactory` is deleted; built-in dependency injection replaces it; no other container. Anti-forgery is checked on every POST by a global filter. The Portal channel omission in `Draft.cshtml` is preserved (assumption A3, owner Lena Varga). (source: US-NET-007, US-NET-008, US-NET-009, ES-19)
4. **Unchanged by design:** `PricingService.cs`, `Domain/*.cs`, SQL text in `SqlOrderDeskStore`, view markup other than the line above. (source: CS-20, ES-19)
5. **Tests.** MSTest 3.11.x with `Microsoft.NET.Test.Sdk`, VSTest runner; `[ExpectedException]` stays (seven uses, warning MSTEST0006 tolerated and not suppressed). The 28 tests keep every assertion; they are listed as unchanged files. New tests are additive: a pricing guard (US-NET-004), seam tests, 50 web tests. **Fakes and an in-process test host only** (`InMemoryOrderDesk`, a capturing logger, test-only authentication handler); no SQL container; SQL scripts are not executed. (source: ES-18, DEC-1, ASM-602, US-NET-003, US-NET-004)
6. **Time zone id in code is `Europe/Paris`** (setting `OrderDesk:BusinessTimeZoneId`, assumption ASM-601); detail in ADR-021. (source: ASM-601)
7. **Web host baseline that is not a sign-in matter:** secure-only cookies, HSTS and HTTPS redirect outside Development and Testing, forwarded headers read only from trusted proxies or networks set by `OrderDeskWeb:KnownProxies` and `OrderDeskWeb:KnownNetworks` (framework default: loopback only), generic error page without exception detail. The **request culture is pinned** by `OrderDeskWeb:Culture`, default **`fr-FR`**, browser language ignored. **ASSUMPTION (owner Lena Varga, with Ahmed Benali; OPEN-8, RO-13):** the old server's culture is undocumented; `fr-FR` is the azure track's AC-12 proposal. Effect seen in tests: `fr-FR` groups digits with U+202F where .NET Framework on Windows used U+00A0; the visible result is the same, not checked against the old server. (source: AC-04, AC-12, ES-19, US-NET-009)
8. **Build and publish.** `dotnet publish src/Northwind.OrderDesk.Web -c Release -o <folder>` gives the artefact; the name `orderdesk-web` is a **stand-in** (OPN-506, ASM-603). **No pipeline file is written**: the CI tool and syntax are OPEN (OPN-602, OPEN-4); the stand-in is the two local commands both exiting 0. (source: US-NET-005, US-NET-006, ASM-603, OPN-506, OPN-602)

## Consequences

- (+) Pricing, domain types and SQL text are untouched, so the business behaviour has no intended change; the 92 tests pass on macOS (ES-18, CS-20).
- (+) One build, one runtime: nothing is written twice for a `net48` target.
- (-) **The `net48` build is not kept and cannot be run here** (no Windows). If the Azure track deploys the old 4.8 build first (ADR-001 default `netframework-4.8`), none of the seams in ADR-018 to ADR-021 are in that build. **OPEN-1 (OPN-12, owner Ahmed Benali):** decide which build `azure-r3` cuts over and whether `azure-r1` may run the new build.
- (-) **Difference from ADR-001, recorded:** the Azure track proposed 4.8 on Windows App Service as the default `webRuntime`. This record supports the `net10.0` value only. App Service for Linux, which ADR-001 option B ruled out for 4.8, becomes possible for this build; **not verified**, and not decided here (owner Ahmed Benali).
- (-) **ADR-013 trigger.** ADR-013 decision 4 says its duplication is revisited "when `Core` moves to `net10.0`". `Core` now targets `net10.0` in this repository. The Azure track should revisit ADR-013 (it still needs an ES-13 record for a fourth project). **OPEN (owner Ahmed Benali), azure track.**
- (-) Not proven here: Windows and Linux runs, `Details` markup against a captured 4.8 page, `Europe/Paris` lookup on Windows hosts (needs ICU or tzdata in containers), real browser behaviour (R2, R6, R7).
- (-) Seven `MSTEST0006` warnings stay in the build; they are tolerated, not hidden (DEC-1).
- OPEN items owned elsewhere: OPEN-3 artefact name (OPN-506), OPEN-4 CI tool (OPN-602), OPEN-12 a database-backed test run belongs to a later release (owner Ahmed Benali), OPEN-11 release status and tag provenance inconsistencies noted in the research (LB-19 to LB-21; the release and backlog files are the product owner's and are not edited here; owner Lena Varga).

## Validation commands (reviewer)

```
dotnet restore src/Northwind.OrderDesk.sln
dotnet build   src/Northwind.OrderDesk.sln -c Release
dotnet test    src/Northwind.OrderDesk.sln -c Release --no-build      # expect 100 passed (92 was the D1b/D3 figure)
grep -c "^Project(" src/Northwind.OrderDesk.sln                        # expect 3
git diff --exit-code HEAD -- src/Northwind.OrderDesk.Core/Pricing src/Northwind.OrderDesk.Core/Domain
```

(source: D1a and D1b change records)

## Amendment 2026-12-06 (review follow-through, D5)

* **Decision 7 amended (review M-06):** the `Testing` environment name no longer switches off HSTS and the HTTPS redirect. Only Development, or an in-process test host that registers `TestHostMarker` in code, does; no configuration value or environment name can. HSTS and the redirect now apply in every other environment, whatever its name.
* **Consequence added (review M-08, unverified):** forwarded headers are trusted only from `OrderDeskWeb:KnownProxies` and `OrderDeskWeb:KnownNetworks`. If a TLS-terminating platform proxy sits outside loopback and is not listed, `Request.Scheme` stays `http` and the HTTPS redirect may repeat. The Azure environment must set the proxy (OPEN-17, owner Ahmed Benali). No proxy was available to test this.
* **Added (review M-05):** `AllowedHosts` is empty in the committed `appsettings.json` and start-up stops outside Development when it is empty or `*`.
* **Validation command corrected (review R2-05):** the expected result of `dotnet test src/Northwind.OrderDesk.sln` is now **100 passed** (`Failed: 0`, `Skipped: 0`). **92 was the D1b figure** (D3 close) and stays as dated history in this record; the 8 added tests are the D5 follow-through. The "50 web tests" in decision 5 is likewise the D1b figure (57 after D5).
* **Residual risk (review R2-02, OPEN-18; owner Squad Implementor for the code, Ahmed Benali accepts until then):** decision 7 says HSTS, the HTTPS redirect and the generic error page apply outside Development. The `Development` environment name still switches them off, accepts `CredentialType=None` and skips the `AllowedHosts` check, and `appsettings.Development.json` ships in the publish output. **Recommended guard (not written here):** refuse the Development environment when the App Service site-name variable (`WEBSITE_SITE_NAME`) is set, exclude `appsettings.Development.json` from publish, add a validator test. The IaC sets no `ASPNETCORE_ENVIRONMENT` today, so this is a configuration risk, not a present exposure.
* **Cross-track handoff (review R2-03, OPEN-19; read only, `infra/` not edited; owner Ahmed Benali, azure-migration track):** `infra/azure/orderdesk/modules/web.bicep` uses `OrderHistoryMonths`, which does not bind (the name is `OrderDesk__OrderHistoryMonths`), and sets none of `OrderDesk__InvoiceSharePath`, `AllowedHosts`, `Authentication__Staff__*` or `ASPNETCORE_ENVIRONMENT`. This build would stop at start-up on Azure until they are set.
* **Residual risk (review R2-09, OPEN-21; owner Ahmed Benali, azure track):** the invoice-share fail-fast of ADR-018 applies only in an environment named exactly `Production`; `tst` and `prd` environments must override the setting or set `ASPNETCORE_ENVIRONMENT=Production`.
* **Deferred (carried-forward Lows L-01 to L-05, L-07, L-09 to L-11):** listed one line each in the notes section 9.3. L-09: squad accounting files are not git-ignored; do not run `git add -A`.
