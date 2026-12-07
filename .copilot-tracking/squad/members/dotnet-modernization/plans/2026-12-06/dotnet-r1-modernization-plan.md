# Plan: Order Desk in-place modernization .NET Framework 4.8 → .NET 10 (release `product/dotnet-r1`)

| Field | Value |
|---|---|
| Date / depth | 2026-12-06, `depth=quick`, plan stage only (no edit under `src/` or `docs/` by this artifact) |
| Squad root | `.copilot-tracking/squad/members/dotnet-modernization` |
| Primary input | `research/2026-12-06/dotnet-r1-modernization-research.md` (lane files not needed) |
| Governing sources | `docs/product/releases/dotnet-r1.md`, `docs/product/backlog-dotnet.md` (US-NET-001..022, ASM-6xx), `knowledge-docs/engineering-standards.md` (ES-13..ES-19, ES-21, ES-25, ES-27, ES-31) |
| Reused, not owned | `docs/modernization/orderdesk-application-changes.md` (AC-xx) and ADR-001..016 are azure-track documents and **stay Proposed and unedited** by this track |
| Limits | No deployment (ES-27); no Azure, Power Platform or ADO writes; macOS, SDK 10.0.403, no Windows, so the `net48` build cannot be run here |

## 1. Recommended approach (single)

Port in place, one solution, exactly the three existing projects (ES-13, US-NET-002), SDK-style `net10.0` (ES-14), **Core and Tests first** (MVE-NET-01 slice), then Web. After each phase `dotnet build` and `dotnet test` of `src/Northwind.OrderDesk.sln` are green and the 28 existing tests keep every assertion (ES-18, CS-20).

**Source-of-truth rule used for every conflict:** (1) the approved `dotnet-r1` release and backlog stories, (2) the engineering standards, (3) the azure ADR/AC items only where no story speaks, and as hand-off wording. The ADRs are Proposed (nobody approved them), so an approved story outranks them. Nothing waits on the azure track (ES-31); anything that does need it becomes an OPEN item.

Minimal-diff principle (ES-19): keep namespaces, type names, public members, SQL text, route table, view markup and pricing code as they are; change only what the framework move or a story forces. `PricingService.cs` and `src/**/Domain/*.cs` are not edited. `Nullable` and `ImplicitUsings` stay **off** so no source line changes for them. No new project, no new third-party framework, no DI container other than the built-in one, no cache service.

## 2. Resolutions (one source of truth each)

| ID | Conflict | Resolution (wins) | Why / cites | Residual OPEN |
|---|---|---|---|---|
| DEC-1 | Test framework | **MSTest 3.11.x + `Microsoft.NET.Test.Sdk`**, VSTest runner (default). `[ExpectedException]` stays (7 uses, warning MSTEST0006 tolerated, not suppressed by editing assertions). MSTest 4 is not used because it has no `[ExpectedException]` and ES-18 says adapt, not rewrite. Re-pin versions at implementation (A6) | ES-18, CS-20, AC-21 ("current package"), US-NET-003; probe V1 | none |
| DEC-2 | Conflicts | See rows LB-xx below | | |
| DEC-3 | Seams the stories imply | Add `IInvoiceStore` (file-path implementation only, US-NET-008 AC4 needs the invoice store injected), `IDraftOrderStore` (US-NET-017), business clock (US-NET-022), `IAccessTokenProvider` (US-NET-011 AC2). Seam only, no behaviour change | ES-19, ASM-602 | Blob store = `dotnet-r3` |
| LB-01 | Sign-in mechanism: ADR-007 D1 (App Service built-in auth) vs US-NET-019 (in-code OIDC) | **In-code OpenID Connect against Entra ID** with `Authentication:Staff:Authority` and `:ClientId`, authorization-code flow with PKCE, no client secret in any file, start-up fails naming a missing setting, never anonymous fallback (fallback policy `RequireAuthenticatedUser`). Platform authentication may be switched on by the azure track on top; the code does not depend on it | US-NET-019 AC1/AC3, ASM-619, NFR-04, ES-17 | OPEN-1 (OPN-02/OPN-12): tenant, app registration, credential (certificate or federated identity) supplied by the azure track |
| LB-02 | Audit "who": ADR-007 D6 lower-case UPN vs US-NET-020/ASM-616 | **The identity's name claim, trimmed, exactly as issued** (map `preferred_username` to `Name`), refused when empty or over 100 chars, no case change in r1 | US-NET-020 AC1-3, ASM-616, NFR-08, `NVARCHAR(100)` | OPEN-8 (RO-12): final audit format |
| LB-03 | SQL auth: ADR-007 D5/AC-05 connection-string keyword vs US-NET-011 `AccessToken` | **Connection string with no credentials and no `Integrated Security`**, setting `ConnectionStrings:OrderDesk`; `IAccessTokenProvider` sets `SqlConnection.AccessToken` when the string carries no `Authentication`, `User ID`, `Password` or `Integrated Security` keyword; default provider uses `Azure.Identity` (scope `https://database.windows.net/.default`); a string with an `Authentication=` keyword is passed through untouched (the ADR style stays usable, `AccessToken` cannot be combined with it) | US-NET-011 AC1-4, ASM-618, ES-17, ES-25, NFR-05 | none (Azure side = identity grants) |
| LB-04 | SMTP host: AC-03 (no host in files) vs US-NET-010 AC2 | **US-NET-010 AC2 wins**: `SmtpHost`, `SmtpPort`, `OrderConfirmationFrom` move to `appsettings.json` with their names and values; an environment variable of the same name overrides. A host name is not a secret (ES-17). No send code exists (C13), so none is written | US-NET-010 AC2, CS-14 | OPEN-10: does confirmation e-mail exist, who owns SMTP (CS-12 vs code) |
| LB-05 | `GETDATE()`: ADR-011 D3/AC-11 vs US-NET-022 AC4 | **US-NET-022 AC4 wins: `GETDATE()` and `GETUTCDATE()` in SQL are not changed.** Only the code clock moves to `Europe/Paris` (setting `BusinessTimeZoneId`), injected into `OrderService` and used for the order-history cut-off in `OrdersController` | US-NET-022, CS-20 (pricing unchanged) | OPEN-5 (OPN-601/505/701) |
| LB-07 | Logger/OIDC built twice if 4.8 is cut over first | Build once, on `net10.0`; no `net48` multi-target | ES-14, A7 | OPEN-1 (OPN-12) |
| LB-13 | AC-20/22 need Azure items; US-NET-001 AC4 needs Core to build before US-NET-010/013 | Phase 1 adds a **temporary** `System.Configuration.ConfigurationManager` package, removed in Phase 2 (US-NET-001 AC4, US-NET-010 AC1) | US-NET-001, 010 | none |
| LB-14 | AC-15/ADR-013 fourth `Exchange` project vs US-NET-002 | **Three projects, no fourth.** ADR-013 stays an azure-track Proposed record, outside r1; the new baseline ADR states the review check (count 3 `Project(` lines) | ES-13, US-NET-002 AC1/AC2 | none (exchange = other track) |
| LB-15 | Real-database tests (AC-01) vs fakes only (ASM-602) | **Fakes and in-process test host only**; no SQL container; SQL scripts get a text check only. `SqlOrderDeskStore` keeps its SQL text byte-identical | ASM-602, A1, ES-27 | OPEN-12 (new): a database-backed test run belongs to a later release |
| LB-19/20/21 | Release status/tag provenance inconsistencies | Do not edit release or backlog files (product owner's); note in docs as OPEN-11 provenance | research LB-19..21 | OPEN |
| LB-22 | ES-21 cited for "no cache" | Rely on ADR-009 D1-D3 and C-05 for "no cache, single instance"; cite ES-21 only for "PaaS, small team" | ADR-009 | none |
| Gaps without a story | Logger failure after save (AC-07), `/health` (AC-13), staff status roles (AC-09), staff culture (AC-12), cookie/HTTPS hardening (AC-04) | **Not added** (ES-19 same behaviour; no approved story). AC-04: framework defaults only (secure, HttpOnly, SameSite cookies; `UseHttpsRedirection` only if it does not break the test host). Recorded as OPEN-7/8/13 with the existing behaviour described | ES-19 | OPEN-7, OPEN-8, OPEN-13 |
| Draft store location | Production store, data-protection key sharing | `IDraftOrderStore` over an in-memory, per-user, DTO-based backing store (private to the signed-in name), idle expiry 60 minutes (setting `DraftOrder:IdleMinutes`=60). Single instance assumed (ADR-009); data-protection keys file-persisted by setting only if needed | US-NET-016..018, ADR-009, A5 | OPEN-6 (OPN-603) |
| CI | US-NET-005 needs a CI tool | **No pipeline file is written**: tool and syntax OPEN (OPN-602). Stand-in is the two local commands exiting 0 (release §6). Build artefact named `orderdesk-web` via `dotnet publish` to a temporary folder (US-NET-006) | ASM-603, OPN-602, OPN-506 | OPEN-3, OPEN-4 |

## 3. Phases (ordered; each ends green)

Run all commands from the repository root. "Green" = build 0 errors, test exit 0, test count never below the count of the previous phase.

### Phase 0: Baseline and guardrails
* Record the 28 test names and the assertion lines to be preserved: `grep -rnE "Assert\.|ExpectedException" src/Northwind.OrderDesk.Tests/*Tests.cs > /tmp/assertions-before.txt`; `git show HEAD:src/...` is the reference after edits.
* Confirm `.gitignore` excludes `bin/` and `obj/`.
* Success: baseline file exists; nothing changed under `src/`.
* Validate: `dotnet --list-sdks` (shows 10.0.403).

### Phase 1: Core and Tests to SDK-style `net10.0` (US-NET-001, 003, 004; MVE-NET-01)
* Replace `Core` and `Tests` project files with SDK-style `net10.0`; delete `packages.config` references and the VS-install MSTest HintPath/TeamTest imports; remove explicit `Compile Include` lists; move `AssemblyInfo.cs` values (Version 3.4.0.0 etc.) into csproj properties and delete the files (or set `GenerateAssemblyInfo=false`, whichever compiles cleanly, the first is preferred).
* `Core`: temporary `System.Configuration.ConfigurationManager`, `Microsoft.Data.SqlClient`; replace `System.Data.SqlClient` usings only (SQL text unchanged); `EventLogErrorLogger` temporarily guarded or kept behind `System.Diagnostics.EventLog` so it compiles; it is removed in Phase 2.
* `Tests`: `MSTest` 3.11.x, `Microsoft.NET.Test.Sdk`, `ProjectReference` to Core; edit only `using` lines and the project file in `*Tests.cs`.
* `src/Northwind.OrderDesk.sln`: drop the `Web` project from the build only for this phase if it blocks (solution keeps three entries; if the sln cannot build with the legacy Web project, convert Web to its SDK shell in the same phase with an empty `Program.cs` placeholder rather than removing it).
* Add the US-NET-004 pricing guard test (49/50/99/100 units, Gold at 1,000, half-cent) as a **new** file `PricingGuardTests.cs`; never edit existing pricing assertions.
* Success: 28 existing + new guard tests pass; assertion lines unchanged (diff check below); `PricingService.cs` byte-identical.
* Validate:
  * `dotnet restore src/Northwind.OrderDesk.sln`
  * `dotnet build src/Northwind.OrderDesk.sln -c Release --no-restore`
  * `dotnet test src/Northwind.OrderDesk.sln -c Release --no-build`
  * `git diff --exit-code HEAD -- src/Northwind.OrderDesk.Core/Pricing/PricingService.cs`
  * `git diff -U0 HEAD -- 'src/Northwind.OrderDesk.Tests/*Tests.cs' | grep -E '^[-+][^-+]' | grep -vE '^[-+]\s*using ' ` must print nothing (excluding the new guard file)
  * `grep -c "^Project(" src/Northwind.OrderDesk.sln` prints `3`

### Phase 2: Core seams (US-NET-010, 011, 013, 015, 022; DEC-3)
* Options classes in Core (no new project): `OrderDeskOptions` (`OrderHistoryMonths`, `InvoiceSharePath`, `BusinessTimeZoneId`), validated at start with messages naming the setting (US-NET-010 AC3/AC4). `InvoiceStore(string)` constructor kept as the test seam; the default constructor and `ConfigurationManager` reads removed.
* `SqlOrderDeskStore`: constructor takes connection string plus `IAccessTokenProvider` (LB-03); `Microsoft.Data.SqlClient`; token and connection string never logged (US-NET-011 AC3).
* Logging: `IErrorLogger` unchanged; new implementation over `ILogger<T>` (`Microsoft.Extensions.Logging.Abstractions` 10.0.x); `EventLogErrorLogger` and the EventLog package deleted (ES-16). Log destination by configuration, console Information default (US-NET-015 AC3).
* `IInvoiceStore` extracted from `InvoiceStore` (same members, same path-safety checks); clock: `OrderService` keeps both constructors; `BusinessClock` returns `TimeZoneInfo` converted time for `Europe/Paris` (US-NET-022 AC1/AC2); `GETDATE()` untouched.
* New tests (additive): options parse/failure, token provider sets `AccessToken` on an unopened connection, logger adapter writes through `ILogger`, clock fixed at 2027-01-15 23:30 UTC gives 2027-01-16 00:30 via `InMemoryOrderDesk`.
* Success: `ConfigurationManager`, `System.Configuration`, `System.Data.SqlClient`, `EventLog`, `System.Web` find no match in `src/` **Core and Tests**; all tests pass.
* Validate: Phase 1 build/test commands, plus
  * `grep -rnE "ConfigurationManager|System\.Configuration|System\.Data\.SqlClient|EventLog" src/Northwind.OrderDesk.Core src/Northwind.OrderDesk.Tests --include=*.cs --include=*.csproj` prints nothing
  * `grep -rniE "Password=|Pwd=|AccountKey=|SharedAccessKey=|Integrated Security" src` prints nothing
* **Gate G1 (Core + Tests complete):** if time is short stop here after the docs deliverable (D3) records Web as not started.

### Phase 3: Web to ASP.NET Core MVC (US-NET-007, 008, 009, 014, 006)
* `Northwind.OrderDesk.Web.csproj` to `Microsoft.NET.Sdk.Web`, `net10.0`; delete `Global.asax(.cs)`, `App_Start/*`, `packages.config`, `Web.config`, `Views/Web.config`, `Properties/AssemblyInfo.cs`; add `Program.cs`, `appsettings.json` (keys and values from the old `Web.config`, without credentials: `ConnectionStrings:OrderDesk` has server and database only), `Views/_ViewImports.cshtml` (same namespaces/tag-helper registration).
* Same route `{controller=Home}/{action=Index}/{id?}`; static files keep URL `/Content/site.css` (move to `wwwroot/Content/`, same bytes).
* Constructor injection replaces `ServiceFactory` (deleted); controllers: `HttpNotFound` → `NotFound`, `File(...)`, `TempData`, `[ValidateAntiForgeryToken]` → global auto-validation; `HandleErrorAttribute` → `UseExceptionHandler("/Home/Error")` plus error logging (US-NET-014); views converted syntax-only (`EnumHelper.GetSelectList` → `GetEnumSelectList<OrderStatus>()`, origin to confirm at compile, A2); the Portal-channel omission in `Draft.cshtml` is preserved (A3).
* Web tests in `Tests` (adds `Microsoft.AspNetCore.Mvc.Testing` and a `ProjectReference` to Web; still three projects): GET `/` and `/Orders/Index?customerId=100` with `InMemoryOrderDesk`, anonymous challenge, anti-forgery rejection of a POST without a token, error page returns 500 without a stack trace.
* Success: build/test green on macOS; `Details` page HTML (fixed order, test host) compared with a recorded golden capture taken from the legacy views' expected markup by reading, flagged as Unverified where it cannot be run (R2).
* Validate: Phase 1 commands, plus
  * `dotnet publish src/Northwind.OrderDesk.Web -c Release -o /tmp/orderdesk-web --no-restore` then `test -f /tmp/orderdesk-web/Northwind.OrderDesk.Web.dll` (artefact name `orderdesk-web` documented, US-NET-006)
  * `grep -rnE "System\.Web|ServiceFactory|Session\[|Global\.asax" src --include=*.cs --include=*.cshtml --include=*.csproj` prints nothing

### Phase 4: Draft store and staff sign-in (US-NET-016..021)
* `IDraftOrderStore` with DTO round trip (private-setter `Order.Lines` restored through the public API, US-NET-016 AC2), per-user key = signed-in name, remove on successful submit, 60-minute idle expiry; `Session[` removed.
* Authentication: cookie + OpenID Connect (`Microsoft.AspNetCore.Authentication.OpenIdConnect` 10.0.x), fallback policy requires an authenticated user, start-up failure naming a missing `Authentication:Staff:*` setting, name claim → `CreatedBy`/`ChangedBy` (empty or >100 chars refused before any save), sign-out action, return URL accepted only if local (`Url.IsLocalUrl`), `https://evil.example/` lands on Home. Test authentication handler signs in `staff.user@example.test`.
* Success: US-NET-016..021 acceptance criteria covered by named tests; `grep -rn "Session\[" src` prints nothing.
* Validate: `dotnet build src/Northwind.OrderDesk.sln -c Release` and `dotnet test src/Northwind.OrderDesk.sln -c Release --no-build`; both exit 0.

### Phase 5: Close-out (US-NET-002, 005 stand-in, 012)
* Final full run: `dotnet restore`, `dotnet build src/Northwind.OrderDesk.sln -c Release`, `dotnet test src/Northwind.OrderDesk.sln -c Release --no-build` (exit 0 on macOS); repeat in Debug.
* Secret scan (US-NET-012 text form): `grep -rniE "Password=|Pwd=|AccountKey=|SharedAccessKey=" src` prints nothing.
* Failure-case check for US-NET-005 AC2 on a throw-away working copy only (change one pricing assertion, expect non-zero exit), then discard; never committed.
* Change record under `.copilot-tracking/squad/members/dotnet-modernization/changes/` (developer role).
* Success: all of the above; the docs deliverable D3 lists commands run with their actual results, and what could not be run (no Windows, no `net48` build, no real SQL, no Entra tenant).

## 4. Implement Shape

**`deliverable-fan-out`**. Reason: four artifact-owning deliverables with three distinct artifact roots, so the coordinator selects the fan-out shape rather than a single build: `developer` (src/ and docs/modernization/), `architect` (docs/architecture/decisions/). The `modernizer`, `tester` (reviewer) and `performance` roles do not own a deliverable here (tester reviews after; performance is not applicable because no load or SLO change is in scope). `technical writer` is not on the roster, so docs belong to `developer`.

## 5. DELIVERABLE LIST (execution order; write sets are disjoint)

| # | Deliverable | Owning role (agent) | Exact write set | Depends on | Batch |
|---|---|---|---|---|---|
| D1a | Core + Tests to `net10.0`, Core seams (Phases 0-2) | developer (Squad Implementor) | `src/Northwind.OrderDesk.sln`; `src/Northwind.OrderDesk.Core/**`; `src/Northwind.OrderDesk.Tests/**` (existing test files: `using` lines only; new test files additive); change record `.copilot-tracking/squad/members/dotnet-modernization/changes/dotnet-r1-core-tests-changes.md` | this plan; DEC-1..3 | Batch 1 (parallel with D2) |
| D2 | Decision records ADR-017..ADR-021 and README index row additions | architect (ADR Creator) | `docs/architecture/decisions/adr-017-*.md` to `adr-021-*.md` (new); `docs/architecture/decisions/README.md` (append five rows and one reconciliation note; existing rows and ADR-001..016 not edited) | this plan section 6 | Batch 1 (parallel with D1a) |
| D1b | Web to ASP.NET Core MVC, draft store, sign-in (Phases 3-5) | developer (Squad Implementor) | `src/Northwind.OrderDesk.Web/**`; `src/Northwind.OrderDesk.Tests/Northwind.OrderDesk.Tests.csproj` (adds Web reference and test-host package) and new `src/Northwind.OrderDesk.Tests/Web/**`; `src/Northwind.OrderDesk.Core/**` only for a follow-up fix of a Core defect found by the Web port (named in the change record); change record `.copilot-tracking/squad/members/dotnet-modernization/changes/dotnet-r1-web-changes.md` | D1a (gate G1 green) | Batch 2 |
| D3 | Modernization notes: what changed, why, how verified, stories enabled, OPEN items | developer (Squad Implementor) | `docs/modernization/dotnet-r1-modernization.md` (new; `docs/modernization/orderdesk-application-changes.md` is azure-owned and not edited) | D1a for verification facts, D1b if Web was done (otherwise states "Web not started"), D2 for ADR links | Batch 3 |
| D4 | Implementation-versus-plan review | tester (Squad Reviewer) | `.copilot-tracking/squad/members/dotnet-modernization/reviews/dotnet-r1-review.md` (reads, never writes tests or src) | D1a, D1b, D2, D3 | Batch 4 |

If a reviewer finds a gap, fixes go back through D1a/D1b/D2/D3 as the owner; D4 never edits.

## 6. ADR set (D2): numbered after adr-016, status Proposed, one record per readiness area with no covering ADR

Format as the existing index (Y-statement plus MADR sections, `(source: ...)` citations). Each states the decision, the conflict it resolved, and which Proposed azure ADR it adopts or refines (the azure ADRs are not edited). Decider named per record is the person in the index convention (Ahmed Benali; Lena Varga where behaviour or audit changes).

| ADR | Title (file kebab name) | Covers | Adopts/refines | Must record |
|---|---|---|---|---|
| ADR-017 | `adr-017-dotnet-modernization-baseline` | `net10.0`, SDK-style, three projects, ASP.NET Core MVC in place, MSTest 3.11.x, fakes-only tests, `Europe/Paris` ids, no `net48` multi-target | ADR-013 (refused for r1), ADR-001 (runtime parameter) | DEC-1, LB-07, LB-14, LB-15, ES-13/14/18/19; project-count review check |
| ADR-018 | `adr-018-configuration-database-access-and-mail-in-code` | options pattern, `appsettings.json` keys, no credentials, `IAccessTokenProvider`, `Microsoft.Data.SqlClient`, SMTP keys kept, no mail code | ADR-007 D5, ADR-016 D7 | LB-03, LB-04, OPEN-10, ES-15/17/25 |
| ADR-019 | `adr-019-logging-seam` | `IErrorLogger` over `ILogger<T>`, Event Log removed, console default, destination by config, no secret/token in log; Application Insights wiring left to the azure track | ADR-008 D4/D5 | AC-07 and AC-13 not added (OPEN-7), ES-16/26 |
| ADR-020 | `adr-020-staff-sign-in-and-audit-identity` | in-code OIDC, fallback policy, return-URL rule, name-claim audit value, 100-char limit, no role check added | ADR-007 D1/D3/D6 | LB-01, LB-02, OPEN-1, OPEN-8, privacy note (name is personal data, stored as today) |
| ADR-021 | `adr-021-draft-invoice-stores-and-business-clock` | `IDraftOrderStore` (in-memory, per-user, 60 min), `IInvoiceStore` with file path implementation, business clock, `GETDATE()` unchanged | ADR-009, ADR-006, ADR-011 | LB-05, DEC-3, OPEN-5, OPEN-6, OPEN-9 |

README update by D2: append the five rows and a short "dotnet-r1 records (track-dotnet)" note stating status Proposed and that they refine azure records without editing them.

## 7. Pre-implementation council lenses

Run before Batch 1 starts (or as the squad council's Go-With-Conditions step) and again as D4 inputs:

* **Architecture (required):** confirm the resolution table (section 2) uses approved stories over Proposed ADRs; exactly three projects; no behavioural change beyond a stated story or ADR (ES-19); seams do not create a second order database (C-05); ADR numbering 017-021 does not collide with any existing file.
* **Security:** no secret or token in files or logs; authentication fallback is deny, never anonymous; open-redirect rule; anti-forgery coverage on every POST; OIDC credential never read from files; SQL text and parameterisation unchanged (no new injection surface).
* **Privacy (light):** the audit name is personal data retained as today (NFR-08); nothing new is logged about people.
* Performance lens: not applicable (no load, SLO or capacity change).

## 8. Risks

| ID | Risk | Rating | Mitigation |
|---|---|---|---|
| R1 | Azure cuts over the 4.8 build first, so logger/OIDC/seam work is built twice (OPEN-1) | High | Build once on `net10.0`, keep seams small; record OPEN-1 |
| R2 | Razor/System.Web differences change rendered output (`ToString` culture formats, helpers) | Medium | Syntax-only view edits, test-host smoke tests, OPEN-8 culture note; Unverified on a real browser |
| R3 | Legacy `Web` project blocks a green solution in Phase 1 | Medium | Convert Web to an SDK shell in the same phase (Phase 1 note) |
| R4 | Assembly-info or `[ExpectedException]` surprises at first compile; `Microsoft.Data.SqlClient` 8.0.0 not probed (7.1.2 was) | Low | Use 7.1.2 unless 8.0.0 builds clean; compile in Phase 1 |
| R5 | OIDC needs a credential no file may hold; real sign-in cannot be shown without a tenant | Medium | Tested with a test handler only (US-NET-019 AC4); OPEN-1; do not claim real sign-in works |
| R6 | Time-zone id lookup differs per OS (ICU/tzdata) | Low | Test on macOS here; note Windows untested |
| R7 | Tests passing on macOS prove nothing about Windows or Linux | Low | Stated in D3; CI file stays OPEN (OPEN-4) |

## 9. OPEN items to carry into `docs/modernization` (D3) and the release OPEN table

OPEN-1 (OPN-12/02) which build azure cuts over; Entra tenant, app registration, OIDC credential. OPEN-3 (OPN-506) artefact name `orderdesk-web` stand-in. OPEN-4 (OPN-602) CI tool; no pipeline file written. OPEN-5 (OPN-601/505/701) `GETDATE()` carrier. OPEN-6 (OPN-603) production draft store and data-protection key sharing. OPEN-7 `/health` (AC-13) and logger-failure-after-save (AC-07) have no story. OPEN-8 (RO-12/13) audit "who" format and staff culture. OPEN-9 (DO-07) finance write path for Blob invoices (r3). OPEN-10 does confirmation e-mail exist and who owns SMTP. OPEN-11 provenance LB-19..21, timing (OPEN-11 research). OPEN-12 a database-backed test run (AC-01) belongs to a later release. OPEN-13 staff status roles (AC-09). Each is an OPEN item with the owner shown in the research artifact; none blocks `dotnet-r1`.

## 10. Assumptions the plan rests on

A1 SQL text unchanged keeps behaviour. A2 `EnumHelper.GetSelectList` comes from a restored MVC package (confirm at compile). A3 Portal channel omission in `Draft.cshtml` preserved. A5 one instance after the move. A6 package versions re-pinned at implementation. A7 `dotnet-r1` ships the `net10.0` build. New: P1 `Microsoft.AspNetCore.Authentication.OpenIdConnect` is acceptable in place of `Microsoft.Identity.Web` (fewer packages); P2 the `Web` test host reference from `Tests` does not count as a new project (ES-13).

## 11. Gaps

* Research did not compile `src/` (G1), probe `Microsoft.Data.SqlClient` 8.0.0 (G2), or read azure ADR-001..005, 010, 012-015 and the azure backlog (G4); the plan relies on lane readings for `src/` line numbers.
* Acceptance criteria of US-NET-007..009, 013..016, 018 were not re-read in full by this stage; the implementor must read each story's AC before coding it.
* Whether `Details.cshtml` output equals the 4.8 rendering cannot be proven on macOS.

Status: complete
