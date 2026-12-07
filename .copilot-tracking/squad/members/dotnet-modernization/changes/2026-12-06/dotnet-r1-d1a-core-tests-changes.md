# Change record: dotnet-r1 D1a, Core + Tests to net10.0 and Core seams (Phases 0-2)

| Field | Value |
|---|---|
| Date | 2026-12-06, `depth=quick` |
| Plan | `plans/2026-12-06/dotnet-r1-modernization-plan.md` (Phases 0-2, DEC-1..3, LB-03/04/05) |
| Scope | `src/Northwind.OrderDesk.sln`, `src/Northwind.OrderDesk.Core/**`, `src/Northwind.OrderDesk.Tests/**` only. `Web/**` and `docs/` untouched (D1b / D3). |
| Council conditions | Conditional (Medium), applied below |

## Files changed

### Core
| File | Change | Why |
|---|---|---|
| `Northwind.OrderDesk.Core.csproj` | Rewritten SDK-style `net10.0`; `Nullable`/`ImplicitUsings` off; assembly metadata and version 3.4.0.0 moved from AssemblyInfo; packages `Microsoft.Data.SqlClient` 7.1.2, `Azure.Identity` 1.21.0, `Microsoft.Extensions.Logging.Abstractions` 10.0.15, `Microsoft.Extensions.Options` 10.0.15 | ES-14, US-NET-001; R4 (7.1.2 used, 8.0.0 not probed) |
| `Properties/AssemblyInfo.cs` | Deleted | Values moved to csproj |
| `Data/SqlOrderDeskStore.cs` | `Microsoft.Data.SqlClient`; `ConfigurationManager` constructor replaced by `(connectionString, IAccessTokenProvider, OrderDeskOptions = null)` and `(SqlConnectionFactory)`; connection created by the factory; header comment rewritten (it contained the credential-pattern text). SQL text byte-identical | ES-15, ES-17, LB-03, council |
| `Data/SqlConnectionFactory.cs` (new) | Builds unopened `SqlConnection`; sets `AccessToken` only when the string has no Authentication / User ID / Password / integrated keyword; applies `Encrypt` / `TrustServerCertificate` only when configured, otherwise the SqlClient defaults stay (encrypt on, certificate validated) | LB-03, council (no silent trust) |
| `Data/IAccessTokenProvider.cs`, `Data/AzureIdentityAccessTokenProvider.cs` (new) | Token seam; default uses `DefaultAzureCredential`, scope `https://database.windows.net/.default`; no secret | US-NET-011, ES-17 |
| `Configuration/OrderDeskOptions.cs` (new) | `OrderDeskOptions` (section `OrderDesk`: `OrderHistoryMonths`=24, `InvoiceSharePath`, `BusinessTimeZoneId`=Europe/Paris, `SqlEncrypt`, `SqlTrustServerCertificate`) and `OrderDeskOptionsValidator : IValidateOptions` with messages naming the setting | ES-15, US-NET-010 AC3/AC4 |
| `Invoices/InvoiceStore.cs` | Default constructor and `ConfigurationManager`/`ConfigurationErrorsException` removed; `(string sharePath)` kept; implements `IInvoiceStore`; blank path throws `InvalidOperationException` naming `OrderDesk:InvoiceSharePath`. Path-safety code unchanged | US-NET-010 AC1, DEC-3 |
| `Invoices/IInvoiceStore.cs` (new) | Same two members as `InvoiceStore` | DEC-3 |
| `Logging/EventLogErrorLogger.cs` | Deleted | ES-16 |
| `Logging/LoggingErrorLogger.cs` (new) | `IErrorLogger` over `ILogger<LoggingErrorLogger>`; `IErrorLogger` unchanged | ES-16, US-NET-015 |
| `Services/BusinessClock.cs` (new) | `IBusinessClock` (`Now`, `Today`) and `BusinessClock(timeZoneId[, utcNow])` converting UTC to the configured zone | US-NET-022 AC1/AC2, DEC-3 |
| `Services/OrderService.cs` | Added one constructor overload taking `IBusinessClock`; both existing constructors kept | DEC-3 |
| `Drafts/IDraftOrderStore.cs` (new) | `Get / Save / Remove` by user name. Interface only | DEC-3, US-NET-017 |
| `Identity/IUserContext.cs` (new) | `UserName` seam for the audit "who". Interface only | Council condition (plan places sign-in in Web, Phase 4) |

`Pricing/PricingService.cs` and `Domain/*.cs`: not edited (`git diff --exit-code` exits 0).

### Tests
| File | Change |
|---|---|
| `Northwind.OrderDesk.Tests.csproj` | SDK-style `net10.0`, `MSTest` 3.11.1 (DEC-1, `[ExpectedException]` kept), `Microsoft.NET.Test.Sdk` 18.12.0, ProjectReference to Core; VS-install MSTest reference and TeamTest imports removed |
| `Properties/AssemblyInfo.cs` | Deleted (values in csproj) |
| `OrderServiceTests.cs`, `OrderStatusRulesTests.cs`, `PricingServiceTests.cs`, `Fakes/InMemoryOrderDesk.cs`, `Fakes/RecordingLogger.cs` | **Unchanged**: the MSTest 3 package keeps the `Microsoft.VisualStudio.TestTools.UnitTesting` namespace, so not even a `using` changed |
| `PricingGuardTests.cs` (new) | 3 tests: 49/50/99/100 units, Gold threshold at exactly 1,000 vs 999.20, half-cent (62.985 to 62.99) |
| `SeamTests.cs` (new) | 11 tests: options valid/failure names setting, invoice store blank path and interface, token set on unopened connection, pass-through for `Authentication=` and integrated strings (provider not called), encrypt/trust follow configuration, store without connection string, logger adapter, clock 2027-01-15 23:30 UTC gives 00:30 on 01-16, `OrderService` order date from the clock |
| `Fakes/CapturingLogger.cs` (new) | `ILogger<T>` capture fake |

### Solution
`src/Northwind.OrderDesk.sln`: still 3 `Project(` entries and the same GUIDs. Only change: the two `Build.0` lines for `Northwind.OrderDesk.Web` were removed (Debug and Release), so the Web project stays listed and restorable but is **not built** by the solution.

## Council conditions

| Condition | Result |
|---|---|
| Scope the credential grep to Core and Tests; fix the `SqlOrderDeskStore.cs` comment | Done; grep below prints nothing |
| SqlClient with Encrypt/TrustServerCertificate by configuration, never a silent `true` | Config keys `OrderDesk:SqlEncrypt`, `OrderDesk:SqlTrustServerCertificate` (nullable; unset = SqlClient defaults); test asserts default is not trusted |
| No `ConfigurationManager` | Removed; options pattern |
| `ILogger<T>`, not Event Log | Done |
| No credentials in code or config | None added; token via `DefaultAzureCredential` |
| Scan pattern includes `ClientSecret`, `client_secret` | Included in the run below |
| Logging free of tokens and connection strings | The adapter logs only the message passed in; the token/connection string are never passed to a logger (no logging in the SQL classes) |
| `IUserContext`-style seam | Added (interface only) |

## Validation (macOS, SDK 10.0.403)

```
dotnet restore src/Northwind.OrderDesk.sln
  Restored .../Northwind.OrderDesk.Core.csproj
  Restored .../Northwind.OrderDesk.Tests.csproj
dotnet build src/Northwind.OrderDesk.sln -c Release --no-restore  -> Build succeeded, 0 Error(s), 7 Warning(s)
dotnet test  src/Northwind.OrderDesk.sln -c Release --no-build    -> Passed! Failed: 0, Passed: 42, Skipped: 0, Total: 42
dotnet build src/Northwind.OrderDesk.sln --no-restore (Debug)     -> Build succeeded, 0 Error(s), 7 Warning(s)
dotnet test  src/Northwind.OrderDesk.sln --no-build (Debug)       -> Passed! Failed: 0, Passed: 42, Skipped: 0, Total: 42
```

* 42 = 28 existing + 3 pricing guard + 11 seam tests. Existing test files are byte-identical to HEAD (no assertion line changed).
* The 7 warnings are all `MSTEST0006` (`[ExpectedException]`, tolerated per DEC-1, not suppressed).
* Before removing the Web `Build.0` lines, `dotnet build src/Northwind.OrderDesk.sln` failed only on `Northwind.OrderDesk.Web.csproj(116,3): error MSB4019 ... Microsoft.WebApplication.targets was not found` (legacy ASP.NET project; Core and Tests built).
* `git diff --stat HEAD -- Core/Pricing Core/Domain`: empty; `git diff --exit-code HEAD -- PricingService.cs Domain`: exit 0.
* Assertion-diff check (`git diff -U0 HEAD -- 'Tests/*Tests.cs' | grep -E '^[-+][^-+]' | grep -vE '^[-+]\s*using '`): prints nothing.
* `grep -rnE "ConfigurationManager|System\.Configuration|System\.Data\.SqlClient|EventLog|System\.Web"` over Core and Tests (`*.cs`, `*.csproj`): no match (exit 1).
* `grep -rniE "Password=|Pwd=|AccountKey=|SharedAccessKey=|Integrated Security|ClientSecret|client_secret"` over Core and Tests (excluding `bin/`, `obj/`): no match (exit 1).
* `grep -c "^Project(" src/Northwind.OrderDesk.sln`: `3`.
* Not run: no Windows, no `net48` build, no real SQL Server, no Entra tenant; `AzureIdentityAccessTokenProvider` is compiled only, not exercised.

## Deviations

1. Solution state: Web `Build.0` lines removed (see above) rather than converting Web to an SDK shell, because the Web write set belongs to D1b. D1b must restore the `Build.0` lines when Web becomes `net10.0`. Until then `dotnet build/test src/Northwind.OrderDesk.sln` covers Core and Tests only. The plan's alternative (SDK shell for Web in this phase) was not used.
2. The temporary `System.Configuration.ConfigurationManager` package (LB-13) was never added: Core and Tests compile without it, so the Phase 1 stop-over was skipped.
3. `IUserContext` added to Core although the plan puts identity in Web (Phase 4); added per the council condition, interface only.
4. `OrderDeskOptions` carries two extra keys, `SqlEncrypt` and `SqlTrustServerCertificate`, to satisfy the council configuration condition.
5. Plan expected `using` edits in existing test files; none were needed (MSTest 3 keeps the namespace).
6. `Web/Infrastructure/ServiceFactory.cs` still calls the removed `new SqlOrderDeskStore()`, `new InvoiceStore()` and `EventLogErrorLogger`; the legacy Web project no longer matches Core's API. Expected, and resolved in D1b.
7. Process note: the two csproj files were first written with a shell heredoc rather than the create tool; content is as listed above, all later files used the create/edit tools.

## Open items

* D1b: convert Web to `Microsoft.NET.Sdk.Web`, restore Web `Build.0` in the sln, register `OrderDeskOptions` + `OrderDeskOptionsValidator` (`ValidateOnStart`), `SqlOrderDeskStore(connectionString, tokenProvider, options)`, `LoggingErrorLogger`, `IBusinessClock`, `InvoiceStore(options.InvoiceSharePath)`, implement `IDraftOrderStore` and `IUserContext`; `Web.config` still holds a credential-pattern connection string that must not be carried over to `appsettings.json`.
* `Microsoft.Data.SqlClient` 8.0.0 is available but not probed; 7.1.2 used (R4).
* `DefaultAzureCredential` in the default token provider may be narrowed (managed identity only) by the azure track; not decided here.
* Time zone id `Europe/Paris` needs ICU/tzdata on the host (works on macOS here); containers may need `tzdata`. Not verified on Windows or Linux.
* OPEN-5 (business time zone) and OPEN-6 (draft store location) remain open per the plan.

Status: complete
