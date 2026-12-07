# Change record D5: review follow-through for `dotnet-r1` (2026-12-06, depth=quick)

Source: `reviews/2026-12-06/dotnet-r1-review.md` section 7 (0 Critical, 1 High, 8 Medium, 12 Low). Written by the Squad Implementor. Nothing was deployed, committed, pushed or tagged.

## Files changed

| File | Change |
|---|---|
| `src/Northwind.OrderDesk.Core/Configuration/OrderDeskOptions.cs` | `OrderHistoryMonths` is `int?` with no default; validator fails when null |
| `src/Northwind.OrderDesk.Web/Infrastructure/WebOptions.cs` | `IdleMinutes` is `int?`, validator fails when null; new `MaxDrafts` (default 1000, validated > 0); new `TestHostMarker` and `AllowedHostsValidator`; `CredentialType=None` only in Development or test host; multi-tenant authority rejected |
| `src/Northwind.OrderDesk.Web/Infrastructure/InMemoryDraftOrderStore.cs` | Size cap: expired first, then least recently used |
| `src/Northwind.OrderDesk.Web/Infrastructure/StaffAuthentication.cs` | `ValidateIssuer = true` made explicit |
| `src/Northwind.OrderDesk.Web/Program.cs` | Registers the AllowedHosts validator; secure transport switched off only for Development or `TestHostMarker` (no `Testing` environment name) |
| `src/Northwind.OrderDesk.Web/Controllers/OrdersController.cs` | `.Value` on the nullable months |
| `src/Northwind.OrderDesk.Web/appsettings.json` | `InvoiceSharePath` = `\\NWFS01\invoices`, `AllowedHosts` = empty, `DraftOrder:MaxDrafts` = 1000 (`OrderHistoryMonths` 24 and `IdleMinutes` 60 kept) |
| `src/Northwind.OrderDesk.Web/appsettings.Production.json` (new) | Blanks `OrderDesk:InvoiceSharePath` so Production must supply it |
| `src/Northwind.OrderDesk.Web/appsettings.Development.json` | Adds `AllowedHosts: *` (Development only) |
| `src/Northwind.OrderDesk.Tests/Web/OrderDeskWebFactory.cs`, `Web/SecurityTests.cs`, `Web/DraftAndIdentityTests.cs`, `SeamTests.cs` | New and changed Web and option tests only (new files from D1a/D1b); `TestHost` switch replaces the `Testing` environment name |
| `docs/modernization/dotnet-r1-modernization.md` | Notes corrected (M-03, M-04, L-12), new section 4.1, counts, settings table, OPEN-1, OPEN-14, OPEN-17 |
| `docs/architecture/decisions/adr-017`, `adr-018`, `adr-020`, `adr-021` | Dated amendment notes (2026-12-06); ADR-019 needed none |

Not touched: `Core/Pricing`, `Core/Domain`, the five original test and fake files, the D1a/D1b/D3 change records.

## Disposition per finding

| ID | Disposition | Detail |
|---|---|---|
| H-01 | **Fixed** | `DraftOrder:MaxDrafts` (default 1000, > 0). Test: `Store_never_holds_more_than_max_drafts_and_drops_the_least_recently_used_first`, `Store_prefers_dropping_expired_drafts_before_a_live_one`, `Draft_options_max_drafts_must_be_positive`. ADR-021 amendment. Acceptance by Lena Varga still not recorded. |
| M-01 | **Fixed** | HEAD `Web.config` held `\\NWFS01\invoices`, a plain UNC path with no credential, so it is restored in `appsettings.json`. Azure fail-fast kept by `appsettings.Production.json` (blank) plus test `Production_start_up_fails_when_the_invoice_share_is_not_supplied_by_the_environment`. Limit (not verified): an environment not named Production or Development (for example `tst`) does not load that file. Declared in ADR-018 amendment and notes 4.1. |
| M-02 | **Fixed** | Both settings nullable, no in-code default, validators fail when null; `appsettings.json` still supplies 24 and 60 (the host-based tests start without setting them). Tests: `OptionsWithoutOrderHistoryMonthsFailStartupNamingTheSetting`, `Draft_options_without_idle_minutes_fail_startup_naming_the_setting`. |
| M-03 | **Fixed (text)** | Notes section 4: view-markup claim corrected; sign-out control, 404 variant and "Reference:" line added to "Known small differences". |
| M-04 | **Fixed (text)** | US-NET-010, 015, 018 now Partly; US-NET-016 evidence reworded (4 of 11 tests); totals **13 Enabled, 9 Partly, 0 Not met** in the one place they appeared (notes section 7). US-NET-010 and 018 are Partly although M-02 is fixed because the fixes are not yet re-reviewed or confirmed by the product owner (Lena Varga); they can move to Enabled on that confirmation. |
| M-05 | **Fixed** | Base `AllowedHosts` is empty; start-up fails outside Development (and outside a test host) when it is empty or `*`. Chosen over a placeholder string because the framework treats an empty value as `*`, so the validator catches both. Test: `Start_up_fails_outside_development_when_allowed_hosts_is_a_wildcard_or_empty`. Azure value is OPEN-17. |
| M-06 | **Fixed** | `Testing` environment name has no meaning now. Test-only switch is a `TestHostMarker` service registered in code by the test factory (`TestHost` property), stronger than a setting because no configuration value or Azure app setting can turn it on. `None` credential accepted only in Development or test host. Test covers an environment literally named `Testing`. |
| M-07 | **Fixed (partly)** | `common`, `organizations`, `consumers` authorities rejected at start-up (test over all three). `ValidateIssuer` made explicit; `ValidIssuer` not set: without a tenant id the discovery-document issuer of the tenant-specific authority is the accepted issuer. Not verified against a real tenant (OPEN-1). ADR-020 amendment. |
| M-08 | **Deviation declared (documented)** | ADR-017 amendment and notes OPEN-17: Azure sets `KnownProxies` or `KnownNetworks` for a TLS-terminating proxy outside loopback; unverified, no proxy available. No code change. |
| L-01 | Deferred | Three test sites need a count snapshot each; not one line. |
| L-02 | Deferred | Needs the exact U+202F or U+00A0 pinned against the .NET `fr-FR` data, which is an assumption (A2, OPEN-8). |
| L-03 | Deferred | `Core/Drafts/IDraftOrderStore.cs` is outside the write set. |
| L-04 | Deferred | New test with its own assumption (A2); not one line. |
| L-05 | Deferred | Optional hardening, not a regression; record as OPEN by the product owner. |
| L-06 | **Fixed (text)** | Added to OPEN-14 in the notes and to the ADR-020 amendment. |
| L-07 | Deferred | Later release (async token path); code in `Core/Data`, outside the write set. |
| L-08 | **Fixed** | `ConnectionStrings:OrderDesk` added to `Start_up_fails_naming_the_missing_sign_in_setting_and_never_falls_back_to_anonymous`. |
| L-09 | Deferred | `.gitignore` is outside the write set; keep the local squad state out of the commit set. |
| L-10 | Deferred | Plan file is outside the write set (lead's edit). |
| L-11 | Deferred | Release file is outside the write set; route to Lena Varga (OPEN-11). |
| L-12 | **Fixed (text)** | Covered with M-04. |

## Validation (real output, macOS, SDK 10.0.403)

* `dotnet build src/Northwind.OrderDesk.sln -c Release --no-incremental`: **0 Error(s)**, 7 Warning(s) (all `MSTEST0006` in the original test files, as before).
* `dotnet test src/Northwind.OrderDesk.sln`: **Passed! Failed: 0, Passed: 100, Skipped: 0, Total: 100** (92 before; 8 new: 1 Core option, 4 draft or draft-option, 3 start-up). Web filter: Passed 57 of 57.
* `git diff --stat HEAD -- src/Northwind.OrderDesk.Core/Pricing src/Northwind.OrderDesk.Core/Domain`: empty.
* `git diff --stat HEAD` over `OrderServiceTests.cs`, `OrderStatusRulesTests.cs`, `PricingServiceTests.cs`, `Fakes/InMemoryOrderDesk.cs`, `Fakes/RecordingLogger.cs`: empty (original 28 assertions unchanged).
* Text search `System.Web|ConfigurationManager|HttpContext.Current|EventLog|ClientSecret|client_secret` over `src` (`bin`, `obj` excluded): one match, `StaticConfigurationManager` in the test factory (an OpenID Connect type, not the legacy API). Nothing relevant.
* No Kestrel probe was run in D5; no process started, no temporary key folder created.

## Deviations and notes

* Three early source edits (the `OrderDeskOptions.cs` and `OrdersController.cs` changes) were applied with a script instead of the edit tool; content verified by grep afterwards. All later edits used the edit tool.
* The Production invoice-share failure is tested in the in-process host (the in-memory setting is removed, so the committed `appsettings.Production.json` blank is what triggers it); a real Production-environment Kestrel run was not done.

Status: complete
