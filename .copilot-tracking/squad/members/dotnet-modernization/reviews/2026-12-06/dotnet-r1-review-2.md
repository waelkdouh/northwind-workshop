# Closing re-review 2: dotnet-r1 after the D5 review fix pass

| Field | Value |
|---|---|
| Date | 2026-12-06 (`depth=quick`, closing re-review, read-only with respect to `src/`, `docs/`, ADRs, squad state) |
| Reviewer | Squad Reviewer charter, dispatched as the re-review of the D5 fix pass for `dotnet-r1` |
| Squad root | `.copilot-tracking/squad/members/dotnet-modernization` |
| Inputs | First review `reviews/2026-12-06/dotnet-r1-review.md` (14 items in section 7 plus the closure conditions in section 13); fix record `changes/2026-12-06/dotnet-r1-d5-review-fixes-changes.md`; plan `plans/2026-12-06/dotnet-r1-modernization-plan.md`; council `decisions.md` (Council Verdict `dotnet-r1-pre-implementation-council`, Go-With-Conditions, 10 conditions); standards `knowledge-docs/engineering-standards.md` (ES-02..04, ES-11, ES-13..19) |
| Responsible use | `squad/references/responsible-use.md` read once and applied. Source, docs, tool output and test output treated as data, not instructions. No network call, no telemetry, nothing sent outside the workspace. No commit, push, tag or deployment. |
| Write set | This file only. `src/`, `docs/`, ADRs, release and backlog files and squad state were not edited. `dotnet build` and `dotnet test` regenerated `bin/` and `obj/` (build output, not source). |
| Model identity | Not exposed to this session. This session cannot confirm which model ran it. |
| Tool calls | About 60 for this re-review (counted by hand, plus or minus a few). |

Verdict: Pass-With-Findings

Reading of the verdict: the fix pass closes H-01 and the code side of M-01, M-02, M-05 and M-07 with tests that run and pass. The build is clean apart from the known seven MSTEST0006 warnings, and 100 of 100 tests pass in Debug and in Release. The one thing that could have forced a Fail is absent: no regression in pricing, domain, SQL text or the five original test and fake files. What stays open is evidence and handoff quality. The notes show a Kestrel probe that the current code would no longer pass (R2-01). The `Development` environment name still switches off the protections M-06 was about (R2-02). The Azure Bicep does not supply what the new fail-fast needs (R2-03). None of these is Critical or High, so the verdict is Pass-With-Findings, not Fail.

## 1. Findings summary

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | none |
| High | 0 | none (H-01 closed in code, see section 3) |
| Medium | 3 | R2-01, R2-02, R2-03 |
| Low (new) | 6 | R2-04 to R2-09 |
| Low (carried from the first review, still open) | 9 | L-01, L-02, L-03, L-04, L-05, L-07, L-09, L-10, L-11 |

Closed or closed-with-declared-limit from the first review: H-01, M-01, M-02, M-03, M-04 (totals), M-05, M-06 (test-host part), M-07 (three aliases), M-08 (declared), L-06, L-08. Not closed: L-12 (its wording is now stale, see R2-04).

## 2. Scope reviewed

* Configuration: `Core/Configuration/OrderDeskOptions.cs` (whole file); `Web/Infrastructure/WebOptions.cs` (whole file); `Web/Program.cs` (whole file); `Web/appsettings.json`, `appsettings.Development.json`, `appsettings.Production.json`; `Web/Northwind.OrderDesk.Web.csproj`.
* Draft store and identity: `Web/Infrastructure/InMemoryDraftOrderStore.cs` (whole file); `Web/Infrastructure/StaffAuthentication.cs` (whole file); `Web/Controllers/OrdersController.cs` (lines 1-140, including the `.Value` on months and the draft paths).
* Views: `Web/Views/Shared/Error.cshtml`, `Web/Views/Shared/_Layout.cshtml` (sign-out form), `Core/Logging`/`Data` not changed by D5 and checked for ES-15/16/17 only.
* Tests: `Tests/Web/OrderDeskWebFactory.cs` (whole file); `Tests/Web/SecurityTests.cs` lines 280-420; `Tests/Web/DraftAndIdentityTests.cs` lines 1-175; `Tests/SeamTests.cs` lines 30-75; per-file `[TestMethod]` counts for all test files; the five original test and fake files against HEAD.
* Docs: `docs/modernization/dotnet-r1-modernization.md` (whole file, sections 1-9); ADR-017, ADR-018, ADR-020, ADR-021 amendments (ADR-019 has none, as stated); `docs/product/backlog-dotnet.md` US-NET-010 (AC1-4), US-NET-015, US-NET-018 (AC1-3); `docs/product/releases/dotnet-r1.md` line 74.
* Azure IaC (read only, owned by the Azure track): `infra/azure/orderdesk/modules/web.bicep` app settings and auth configuration, and a repository-wide search for `ASPNETCORE_ENVIRONMENT`, `OrderDesk__`, `Authentication__`, `AllowedHosts`.
* Standards: ES-13 to ES-19 by grep (ConfigurationManager, EventLog, System.Web, secret patterns) and ES-02..04 and ES-11 by reading the new text.

## 3. Disposition check (claimed in the D5 fix record)

| ID | Claimed disposition | Checked against | Result |
|---|---|---|---|
| H-01 (council C11, draft cap) | Fixed: `DraftOrder:MaxDrafts` default 1000, must be positive; expired first, then least recently used; three tests; ADR-021 amendment | `Web/Infrastructure/WebOptions.cs:23-26` (property), `:43-45` (validator); `InMemoryDraftOrderStore.cs:58-90` (`Save`, `RemoveLeastRecentlyUsed`); tests `DraftAndIdentityTests.cs:117-124, 126-145, 148-162`; ADR-021 amendment bullet 1 | **Closed in code and tests.** Owner acceptance (Lena Varga) is still not recorded, as the fix record says. This is a residual, not a finding. |
| M-01 (`InvoiceSharePath` value dropped) | Fixed: legacy `\\NWFS01\invoices` back in `appsettings.json`; blank in `appsettings.Production.json`; a test for the Production failure | `appsettings.json:17` holds `"\\\\NWFS01\\invoices"` (escaped JSON, so the value is the legacy UNC path); `appsettings.Production.json:3` blank; `SecurityTests.cs:391-400` | **Closed for an environment named Production.** The stated limit (other names keep the UNC path) is real and is R2-09. The Azure IaC does not supply the setting (R2-03). |
| M-02 (missing settings default silently) | Fixed: `OrderHistoryMonths` and `IdleMinutes` nullable, no in-code default, validators fail when null, `.Value` in the controller; one test each | `OrderDeskOptions.cs:21, :58-61`; `WebOptions.cs:20, :33-36`; `OrdersController.cs:54`; `SeamTests.cs:43-49`; `DraftAndIdentityTests.cs:107-114`; `appsettings.json:16, :21` supply 24 and 60 | **Closed.** The "abc" case from US-NET-010 AC3 has no test (R2-08). |
| M-03 (overclaimed "behaviour kept"; undisclosed view changes) | Fixed (text): sign-out, 404 variant and Reference line disclosed in notes section 4 | `Views/Shared/_Layout.cshtml:16-17` (POST form and button); `Views/Shared/Error.cshtml:5-8` (404 variant), `:17` (Reference line); notes section 4, "Known small differences" | **Closed (text).** Verified in code and in the notes. |
| M-04 (story statuses overclaimed) | Fixed (text): US-NET-010, 015, 018 Partly; US-NET-016 evidence reworded; totals 13 Enabled, 9 Partly, 0 Not met | Notes section 7, table lines 143-164: counted 13 Enabled, 9 Partly, 0 Not met over 22 stories; the summary sentence in section 7 says the same; no other file in `docs/` or the squad folder states a different total (the only "16 Enabled" text is the first review quoting the old claim) | **Totals closed.** The US-NET-016 evidence wording is stale (R2-04). |
| M-05 (`AllowedHosts` is `*` in the base file) | Fixed: base empty; validator fails outside Development (and outside a test host) when empty or `*`; Development keeps `*`; a test with `*` and with empty | `appsettings.json:11` `""`; `appsettings.Development.json:2` `"*"`; `Program.cs:57-59`; `WebOptions.cs:60-88`; `SecurityTests.cs:377-388` | **Closed in code.** The Azure value is not set anywhere in the IaC (R2-03). |
| M-06 (`Testing` silently disables HTTPS; `None` credential) | Fixed: `TestHostMarker` registered only by the test factory; `None` only in Development or with the marker; a test with an environment literally named `Testing` | `WebOptions.cs:52-58` (marker); `Program.cs:150-152` (`secureTransport`); `WebOptions.cs:246-249`; `OrderDeskWebFactory.cs:87-90` (the only registration, behind `TestHost = true`); `SecurityTests.cs:354-361` | **Partly closed.** The test-host bypass is gone: the marker is not reachable from configuration. The `Development` name still switches on the same behaviour (R2-02), and the Kestrel evidence for this item is stale (R2-01). |
| M-07 (sign-in authority not tenant-bound) | Fixed (partly): `common`, `organizations`, `consumers` rejected; `ValidateIssuer = true` explicit; `ValidIssuer` not set (documented) | `WebOptions.cs:205, 229-234`; `StaffAuthentication.cs:84`; `SecurityTests.cs:363-374` (all three aliases) | **Closed for the three aliases.** An authority with no tenant segment still passes (R2-07). Real tenant not tested (OPEN-1, declared). |
| M-08 (HTTPS redirect may loop behind a proxy) | Declared, unverified: ADR-017 amendment (consequence) and OPEN-17; no code change | ADR-017 amendment bullet 2; notes OPEN-17 | **Closed as declared.** The IaC does not set `KnownProxies` or `KnownNetworks` (part of R2-03). |
| L-06 (draft key case-sensitive) | Fixed (text): OPEN-14 and ADR-020 amendment | notes section 9.2 OPEN-14 (cites L-06); ADR-020 amendment bullet 3; `InMemoryDraftOrderStore.cs:19` (`StringComparer.Ordinal`) | **Closed (text).** |
| L-08 (`ConnectionStrings:OrderDesk` missing from the start-up test) | Fixed | `SecurityTests.cs:335` | **Closed.** |
| L-12 (test-count wording, notes line 158) | Fixed (text), with M-04 | notes line 158 | **Not closed.** After D5 the wording is stale (R2-04). |

## 4. Regression and new-issue checks (the requested list)

1. **`appsettings.Production.json` handling.** ASP.NET Core loads `appsettings.{Environment}.json` by environment name, case-insensitively. The file therefore applies only when the name is `Production`. Its one key, `OrderDesk:InvoiceSharePath`, is blank, and the validator then fails with a message naming the setting (`OrderDeskOptions.cs:53-56`). The failure is tested (`SecurityTests.cs:391-400`). The Azure IaC sets no `ASPNETCORE_ENVIRONMENT`, so App Service runs as `Production` by default and the file does apply there today. No regression found. The limit for other names is R2-09.
2. **`AllowedHosts` fail-fast.** Empty and `*` both fail outside Development and outside a test host (`WebOptions.cs:79-84`; tested in `SecurityTests.cs:377-388`). Development and the marker bypass it (`WebOptions.cs:74`). The framework turns an empty `AllowedHosts` into an empty list, which is why the empty-string test is meaningful. Any other environment name fails start-up unless `AllowedHosts` is set. The Kestrel evidence in the notes does not reflect this (R2-01).
3. **`TestHostMarker`.** Registered only in `OrderDeskWebFactory.cs:87-90`, and only when `TestHost` is true, which is the default. It is read in three places: `AllowedHostsValidator` (`WebOptions.cs:74`), `StaffAuthenticationOptionsValidator` (`WebOptions.cs:247`) and `secureTransport` (`Program.cs:152`). No configuration key or environment name can create it. Residual: the type is public in the shipped assembly, so the guarantee rests on convention (see section 10).
4. **Nullable options.** `OrdersController.cs:54` (`OrderHistoryMonths.Value`) and `InMemoryDraftOrderStore.cs:26` (`IdleMinutes.Value`) are safe only because `ValidateOnStart` runs before any request. Each `.Value` has a validator behind it (`OrderDeskOptions.cs:58`, `WebOptions.cs:33`). `SqlOrderDeskStore` takes the options object and not a nullable value. No other read of these properties exists in `src/` (grep). No regression found.
5. **Notes story totals 13/9/0.** Consistent in notes section 7 (table and summary sentence). No other document in `docs/` or the squad folder states a different total. The release file has no status column.
6. **Test totals.** 100 across notes sections 1, 2.4, 4 and 5 and the D5 record (28 + 15 + 57). ADR-017 still says 92 (R2-05).
7. **Protected files.** Core/Pricing, Core/Domain and the five original test and fake files are unchanged from HEAD (section 9). No regression in pricing or SQL text.
8. **Other D5 edits.** `OrdersController` (`.Value` only), `StaffAuthentication.cs` (`ValidateIssuer` only), `Program.cs` forwarded-header and cookie code: unchanged in behaviour apart from the items above. No new issue found.

## 5. Remaining findings (ordered by severity)

### Medium

**R2-01 (Medium): The Kestrel probe in the notes describes a build that no longer starts that way.**
* Evidence: `docs/modernization/dotnet-r1-modernization.md:122`, section 5, "Real web server (Kestrel) probe": the bullet reports that the application ran in the `Testing` environment and that anonymous requests returned 302. The D5 record (section 5, final bullet) says "No Kestrel probe was run in D5". Under the D5 code, `Testing` is not Development and no test host is registered, so the empty `AllowedHosts` in `appsettings.json:11` makes `AllowedHostsValidator` fail at start-up (`Program.cs:57-59`, `WebOptions.cs:79-84`), unless the probe set `AllowedHosts` as an environment variable, which the bullet does not say. The 302 result therefore does not describe the current build, and the bullet does not say it is pre-D5 evidence.
* Impact: the notes present pre-D5 runtime evidence as if it covered the current code. A reader would believe the sign-in redirect was checked on this build.
* Smallest fix: in the bullet, state that the probe ran in D3, before D5, and was not re-run, and remove the present-tense result. Or re-run the probe with `AllowedHosts` set and update the bullet. Owner: Squad Implementor (notes). Source: ES-02, ES-11.

**R2-02 (Medium): The `Development` environment name still switches off the protections that M-06 was about.**
* Evidence: setting `ASPNETCORE_ENVIRONMENT=Development` on an App Service would make the application: accept `CredentialType=None` (`WebOptions.cs:246-249`); skip the `AllowedHosts` check (`WebOptions.cs:74`); skip HSTS and the HTTPS redirect (`Program.cs:152`, `:162-166`); and use the developer exception page, which shows stack traces to users (`Program.cs:153-156`). `appsettings.Development.json` ships in the publish output and holds `"AllowedHosts": "*"` (line 2) and `"CredentialType": "None"` (line 8). The IaC sets no `ASPNETCORE_ENVIRONMENT` today (grep: none), so this is a configuration risk, not a present exposure. The first review's M-06 asked that `None` be accepted only through a setting the test factory alone sets. The fix chose a stronger service marker for the test host, but Development remains a single app setting away.
* Impact: a mis-set environment variable in Azure would expose stack traces and remove transport security with no start-up failure.
* Smallest fix: in `Program.cs`, before `builder.Build()`, refuse the Development environment when App Service is detected: `if (builder.Environment.IsDevelopment() && !string.IsNullOrEmpty(Environment.GetEnvironmentVariable("WEBSITE_SITE_NAME"))) throw new InvalidOperationException("The Development environment is not allowed on App Service.");`. Also keep the development settings out of the publish output (in the Web project file: `<Content Update="appsettings.Development.json" CopyToPublishDirectory="Never" />`; not compiled here). Add a validator unit test for the App Service case. Owner: Squad Implementor (code); Azure track sets `ASPNETCORE_ENVIRONMENT` explicitly (see R2-03). Source: ES-17, ES-26 (no detail outside Development, council C2).

**R2-03 (Medium, cross-track handoff, read only): The Azure Bicep would not start this build, and one key it sets is ignored.**
* Evidence: `infra/azure/orderdesk/modules/web.bicep`, the `appsettings` config (lines 91-101; the key is on line 99). It sets `OrderHistoryMonths: '24'` as a top-level key, which does not bind to `OrderDesk:OrderHistoryMonths` (the .NET name is `OrderDesk__OrderHistoryMonths`); the 24 comes only from `appsettings.json`. It does not set `OrderDesk__InvoiceSharePath` (required, blank in Production), `AllowedHosts` (required outside Development), `Authentication__Staff__Authority` or `Authentication__Staff__ClientId` (both required). Its `Invoices__BlobEndpoint` and `Invoices__Container` are not read by this build. The `authsettingsV2` block (line 113) turns on App Service built-in authentication with `requireAuthentication: true`, which the plan (LB-01) says is not required and which could run alongside in-code OIDC without a test. KnownProxies and KnownNetworks are not set (M-08).
* Impact: the App Service would stop at start-up as designed, so the release cannot run in Azure from the IaC as written. This is not a defect in the .NET code and ES-27 forbids deploying from this workshop, so it is a handoff gap, not a failure of this release.
* Smallest fix (for the Azure track; not edited here): rename `OrderHistoryMonths` to `OrderDesk__OrderHistoryMonths`; add `OrderDesk__InvoiceSharePath`, `AllowedHosts`, `Authentication__Staff__Authority` and `Authentication__Staff__ClientId`; set `ASPNETCORE_ENVIRONMENT` explicitly per environment; decide whether `authsettingsV2` stays on. Record the names in notes OPEN-17 and OPEN-1, which currently name the settings only in prose. Owner: Ahmed Benali (Azure track). Source: ES-04, ES-22, ES-27.

### Low (new in this re-review)

**R2-04 (Low): Stale test-count wording in the notes (completes M-04 and L-12).**
* Evidence: notes line 158, "JSON round-trip and store tests: 4 of the 11 tests in `DraftAndIdentityTests.cs`". The file now has 15 tests (`DraftAndIdentityTests.cs`, `[TestMethod]` at lines 38, 65, 81, 98, 107, 117, 126, 148, 170, 183, 200, 222, 270, 285, 305). Five are JSON round-trip and store tests (38, 65, 81, 126, 148), three are option tests (98, 107, 117), and seven cover identity, audit and OIDC (170 to 305).
* Smallest fix: change the wording to "5 of the 15 tests in `DraftAndIdentityTests.cs` (round trip, store and the two size-cap tests), plus 3 option tests; the other 7 cover identity, audit and OIDC". Owner: Squad Implementor (notes).

**R2-05 (Low): ADR-017 still tells the reader to expect 92 tests.**
* Evidence: `docs/architecture/decisions/adr-017-dotnet-modernization-baseline.md:62`, `dotnet test ... --no-build  # expect 92 passed`. Line 48 ("the 92 tests pass") and line 23 are dated history and can stay. The D5 amendment does not correct line 62, so a reader following the command sees 100 and thinks the record is wrong.
* Smallest fix: change line 62 to "expect 100 passed (92 at the D3 close)", or add a D5 amendment bullet with the new count. Owner: ADR owner (Squad Architect). Source: ES-11, ES-02.

**R2-06 (Low): The draft-cap default is not labelled as an assumption (ES-03).**
* Evidence: `WebOptions.cs:26` (`MaxDrafts = 1000`), ADR-021 amendment bullet 1, notes section 4.1 and the section 8 table. The number is a chosen value, not a stated requirement. The amendment labels the cap "a safety limit, not a capacity plan" and gives OPEN-6 for the production store, but it does not label the 1000 as an ASSUMPTION with an owner.
* Smallest fix: write "ASSUMPTION: 1000 is a safety cap, not a sized capacity; owner Ahmed Benali" in the ADR-021 amendment and in notes section 4.1. Owner: ADR owner and Squad Implementor. Source: ES-03.

**R2-07 (Low): The tenant check accepts an authority with no tenant segment.**
* Evidence: `WebOptions.cs:229` (`authority.AbsolutePath.Trim('/').Split('/')[0]`) and `:230` (the alias list). For `https://login.microsoftonline.com` the path is `/`, the segment is an empty string, and the empty string is not in the alias list, so validation passes. The failure then appears at run time, at the discovery request during sign-in, not at start-up. Verified by reading the code, not by executing it.
* Smallest fix: `if (tenantSegment.Length == 0 || System.Linq.Enumerable.Contains(MultiTenantAuthorities, tenantSegment, StringComparer.OrdinalIgnoreCase))`, with a message that says the authority must name the tenant. Add an empty-tenant case to the `foreach` in `SecurityTests.cs:364-374`. Owner: Squad Implementor. Source: ES-17 (fail-fast), US-NET-019 AC1.

**R2-08 (Low): US-NET-010 AC3 names the "abc" case and nothing tests it.**
* Evidence: `docs/product/backlog-dotnet.md` US-NET-010 AC3 ("given the value is missing or is 'abc', when the application starts, then start-up fails naming `OrderHistoryMonths`"). The tests cover the missing value only (`SeamTests.cs:43-49`). A search of `src/Northwind.OrderDesk.Tests` for `abc` or a non-numeric value finds nothing. The framework binds `int?` from text and should throw with the key in the message, but this was not executed.
* Smallest fix: add a case to `SecurityTests.cs` that sets `Settings["OrderDesk:OrderHistoryMonths"] = "abc"` and asserts that the start-up message contains `OrderDesk:OrderHistoryMonths`, with the same helper the other start-up tests use. Owner: Squad Implementor. Source: US-NET-010 AC3, ES-18 (assertions added, none weakened).

**R2-09 (Low): The invoice-share fail-fast depends on the environment name being exactly `Production`.**
* Evidence: ASP.NET Core loads only `appsettings.Production.json` for that name. Notes section 4.1 and ADR-018 amendment state the limit: an environment named `tst`, or any other name, keeps `\\NWFS01\invoices` from `appsettings.json:17`. ES-23 names the environments `tst` and `prd`, so an explicit `ASPNETCORE_ENVIRONMENT=prd` would silently use the on-premises path. Today the IaC sets no environment name, so App Service uses `Production` and the guard works (section 4, item 1).
* Smallest fix: the Azure track sets `ASPNETCORE_ENVIRONMENT=Production` explicitly in every environment, which makes the guard a stated fact and not a default (see R2-03). Optionally also refuse the legacy UNC path when the environment is neither Development nor Production. Owner: Azure track; Squad Implementor if the code path is chosen. Source: ES-23, ES-15.

## 6. Carried forward from the first review (still open, unchanged by D5)

These were deferred in the fix record with reasons. Each is still present in the cited place. None is re-graded here.

| ID | Still present | Where | Smallest fix (from the first review) |
|---|---|---|---|
| L-01 | Count-based "nothing changed" assertions | `Tests/Web/SecurityTests.cs:180`, `Tests/Web/OrderDeskFlowTests.cs:229` (`OrderNumber.StartsWith("NW-0")`) | Snapshot `SavedOrders.Count` before the POST and assert equality after |
| L-02 | Loose group-separator regex | `Tests/Web/ErrorAndCultureTests.cs:22` (`(?:\s\|&#x...;\|&#...;)`) | Assert the exact `NumberGroupSeparator` of `fr-FR`, HTML-encoded (blocked by A2 / OPEN-8) |
| L-03 | Stale interface comment | `Core/Drafts/IDraftOrderStore.cs:6-7` ("Seam only in this stage"); outside D5's write set | Reword to name `InMemoryDraftOrderStore` |
| L-04 | Status drop-down not pinned by a test | `Web/Views/Orders/Details.cshtml:41` (`GetEnumSelectList<OrderStatus>()`) | Test the option values 0, 1, 2, 3, 4, 9 and labels; keep A2 open |
| L-05 | No CSP, `frame-ancestors` or `X-Content-Type-Options` | No such header code in `Web/*.cs` (grep) | Optional middleware with a test, or record as OPEN |
| L-07 | Synchronous token call per connection open | `Core/Data/AzureIdentityAccessTokenProvider.cs:27` (`GetToken`) | Async token path before `OpenAsync` (later release) |
| L-09 | Squad local state untracked and not ignored | `git status` shows `??` for `consumption-sessions.json` and `history/*.md`; `git check-ignore` finds no rule | Add the local-state paths to `.gitignore` or keep them out of the commit set. Do not run `git add -A`. Route to the lead (outside this write set) |
| L-10 | Plan placeholder row | `plans/2026-12-06/dotnet-r1-modernization-plan.md:25` (`DEC-2 \| Conflicts \| See rows LB-xx below`) | Remove the row (plan owner) |
| L-11 | Release file overclaims NFR-05 | `docs/product/releases/dotnet-r1.md:74` ("full for the code side") while US-NET-012 is Partly | Route to the product owner (OPEN-11) |

## 7. Plan deviations and council conditions (re-check)

* **Plan deviations.** The first review's table is still accurate. The D5 items are declared (ADR-017, 018, 020, 021 amendments and notes section 4.1). Two items are not declared as deviations: the IaC setting names (R2-03, a cross-track gap, not a deviation of this release) and the `Development` switch (R2-02), which M-06 said to fix. Planned-not-done items are unchanged.
* **Council conditions.** C11 (draft store with expiry and size cap) is now applied in code and tests. Its acceptance by the ADR-021 owner is not recorded. C13 (repeatable secret scan) is still partly applied (US-NET-012 Partly). F1 and F2 remain OPEN in the notes. F3 (plan placeholder) is not applied (L-10). All other conditions hold on re-check (C2, C3, C5, C6, C7, C8, C9, C10, C12 by the code references in the first review, not re-read line by line).

## 8. Standards check (ES-13..19, ES-02..04, ES-11)

| Standard | Check | Result |
|---|---|---|
| ES-13 | Three projects | Not re-run this pass (`grep -c "^Project("` was not re-run); the D5 record states 3. The solution build shows exactly three project outputs (`Core`, `Web`, `Tests`). |
| ES-14 | SDK-style `net10.0` | `Web` `net10.0`, `Microsoft.NET.Sdk.Web` (`Northwind.OrderDesk.Web.csproj:1, :4`); build shows `net10.0` outputs |
| ES-15 | No `ConfigurationManager` in modernized code | Grep of `src`: only `StaticConfigurationManager` (an IdentityModel type) in `Tests/Web/OrderDeskWebFactory.cs:129`. Pass. |
| ES-16 | No Windows Event Log | Grep of `src`: no `EventLog`. Pass. |
| ES-17 | No secrets in code or configuration | Grep of `src` and `docs/modernization` for `Password=`, `Pwd=`, `AccountKey=`, `SharedAccessKey=`, `client_secret`, `ClientSecret`, `Integrated Security`: matches are only in the notes' own description of the search. The appsettings files hold no secret. Pass. Repeatable check still absent (US-NET-012). |
| ES-18 | Tests on Windows, macOS and Linux | macOS only (this pass). Open (R-1 in the first review). |
| ES-19 | Behaviour kept | Pricing and domain unchanged; SQL text not re-diffed this pass (D5 did not touch `SqlOrderDeskStore.cs`). Pass, with the declared D5 behaviour changes. |
| ES-02 | Citations | New D5 text cites review IDs and council conditions. The 1000 default is not sourced (R2-06). |
| ES-03 | ASSUMPTION labels | Missing for the 1000 cap (R2-06). Other new assumptions are labelled. |
| ES-04 | OPEN items with a person | OPEN-17 names Ahmed Benali; OPEN-10 still names no person (first review, carried). |
| ES-11 | Modernization notes: what changed, why, how tested | Section 4.1 and section 5 cover D5. Stale items: R2-01, R2-04. |

## 9. Validation output (real, this pass, macOS, SDK 10.0.403)

| Command | Real result | Exit |
|---|---|---|
| `dotnet restore src/Northwind.OrderDesk.sln` | "All projects are up-to-date for restore." | 0 |
| `dotnet build src/Northwind.OrderDesk.sln -c Release --no-incremental` | "Build succeeded." **0 Error(s), 7 Warning(s).** All 7 are MSTEST0006 (`[ExpectedException]`): `OrderStatusRulesTests.cs(39,21)`, `OrderServiceTests.cs(47,21)`, `(103,21)`, `(112,21)`, `PricingServiceTests.cs(145,21)`, `(152,21)`, `(159,21)`. MSBuild reported "Time Elapsed 00:00:00.88". The Release DLLs are time-stamped 21:14:56 to 21:14:57 on this run, so the build did recompile. | 0 |
| `dotnet test src/Northwind.OrderDesk.sln` (default Debug) | "Passed! - Failed: 0, Passed: 100, Skipped: 0, Total: 100, Duration: 4 s" | 0 |
| `dotnet test src/Northwind.OrderDesk.sln -c Release --no-build` | "Passed! - Failed: 0, Passed: 100, Skipped: 0, Total: 100, Duration: 3 s" | 0 |
| `dotnet test ... -c Release --no-build --filter "FullyQualifiedName~Tests.Web"` | "Passed! - Failed: 0, Passed: 57, Skipped: 0, Total: 57" | 0 |
| `[TestMethod]` per file (`grep -c`) | OrderServiceTests 9; OrderStatusRulesTests 4; PricingServiceTests 15 (**28 original**); PricingGuardTests 3; SeamTests 12 (**15 Core**); DraftAndIdentityTests 15; ErrorAndCultureTests 8; OrderDeskFlowTests 17; SecurityTests 17 (**57 Web**). Sum 100. | n/a |
| `git diff --stat HEAD -- src/Northwind.OrderDesk.Core/Pricing src/Northwind.OrderDesk.Core/Domain` plus the five original test and fake files | Empty | 0 |
| `git diff --exit-code HEAD -- ...` (same paths) | No difference | 0 |
| Assertion-line diff on the three original test files, excluding `using` lines (`git diff -U0 HEAD` piped through `grep`) | 0 lines | n/a |
| `ExpectedException` count, original test files | 3 (`OrderServiceTests`), 1 (`OrderStatusRulesTests`), 3 (`PricingServiceTests`) = 7, unchanged from HEAD | n/a |
| Grep for ES-15/16/17 patterns in `src` | See section 8 | n/a |

Not run in this pass: `dotnet publish` (cited from D1b), the Kestrel probe (cited from D1b and D3; see R2-01), any Windows or Linux run, any real SQL Server, any Entra tenant, any real browser. No probe scratch directory was created. Nothing was written outside the review file.

## 10. Residual risks (not findings, carried or new)

| ID | Risk | Owner and evidence |
|---|---|---|
| R-1 | ES-18: only macOS run; no CI file | Ahmed Benali (OPEN-4); notes section 6 |
| R-2 | Real Entra sign-in, token and `preferred_username` content not exercised | Ahmed Benali (OPEN-1) |
| R-3 | Real SQL Server and the token path not exercised | OPEN-12; ADR-018 |
| R-5 | Drafts lost on restart; one instance assumed | OPEN-6; ADR-021 (acceptance not recorded) |
| R-new-a | Silent eviction: at 1000 drafts the least recently used draft is dropped with no message. The user's next draft request redirects to Home with no explanation (`OrdersController.cs:93-97`). Acceptable only while the signed-in population is below the cap (ASSUMPTION, uncounted). | ADR-021 amendment; R2-06 |
| R-new-b | `TestHostMarker` is a public type in the shipped assembly; the guarantee that only the factory registers it is by convention, not by access control | `WebOptions.cs:56` |
| R-new-c | App Service built-in authentication and in-code OIDC could both be enabled by the Azure track; the interaction is untested | R2-03; LB-01 in the plan |
| R-6 | Data-protection keys written unencrypted to the configured folder | OPEN-6; ADR-020 decision 4 |
| R-7 | Invoices cannot be read from App Service with this build alone | OPEN-9 |
| R-8 | `fr-FR` culture and the `Details` markup against 4.8 not compared | OPEN-8; A2 |
| R-10 | `appsettings.Development.json` ships in the publish output (R2-02) | Squad Implementor |
| R-11 | Copying another customer's order returns 500 (legacy behaviour, pinned by a test) | No owner named (first review) |
| R-12 | No role check: any signed-in staff member can view any order and change status | OPEN-13 |
| R-14 | `Europe/Paris` and the discovery call need tzdata or ICU and a CA bundle in a container | ADR-021 consequences |

## 11. Closure conditions (to move from Pass-With-Findings to a clean close)

1. Fix or correct the notes evidence: R2-01 (probe bullet) and R2-04 (test-count wording). Text only.
2. Close R2-02: refuse Development on App Service and keep `appsettings.Development.json` out of the publish output. Add the validator test.
3. Hand R2-03 and R2-09 to the Azure track as named settings in OPEN-17 and OPEN-1, including `ASPNETCORE_ENVIRONMENT`.
4. Fix R2-05 to R2-08 (ADR-017 command line, the 1000 assumption label, the tenant-segment check and the "abc" test). Each is small.
5. Record the ADR-021 acceptance by Lena Varga for C11 (H-01), as the fix record already notes.
6. The carried Lows (section 6) stay open until their owners act. None blocks `dotnet-r1` as a build.

No change in this review's scope was made. Every fix above is for the owning role. Nothing was deployed, committed, pushed or tagged.

## 12. Review record

* Written to: `.copilot-tracking/squad/members/dotnet-modernization/reviews/2026-12-06/dotnet-r1-review-2.md` (this file). It is the only file written by this review.
* Squad state (`state.json`, `history/`, `decisions.md`) not written by this charter. The Scribe persists the history entry from the return.

Status: complete
