# ADR-018: Configuration, database access and mail settings in code - options pattern, no credentials, access token for SQL

| Field | Value |
|---|---|
| Date | 2026-12-06 |
| Track and release | `track-dotnet`, `dotnet-r1` (ES-30, ES-31) |
| Owner (decides) | Ahmed Benali, IT Manager; mail question: the Order Desk owner (IT team), named person **OPEN** |
| Sources | ES-15, ES-17, ES-25, NFR-05, CS-12, CS-13, CS-14, CS-17, BR-09, C-05, ASM-602, ASM-618, OPN-02, RA-01, RA-04, AC-03, AC-05, AC-20, ADR-002, ADR-007, ADR-016 |
| Release stories enabled | US-NET-010, US-NET-011, US-NET-012 (partly, see consequences), US-NET-008 |
| Relation to azure-track records | **Adopts** ADR-007 decision 5 and ADR-016 decision 7 (no password, no `Integrated Security`, `Microsoft.Data.SqlClient`) and **refines** them with a second way to sign in to SQL (access token). **Differs from** AC-03 on host names in files (recorded below, OPEN for the azure track). |
| Related | ADR-002, ADR-007, ADR-016, ADR-017, ADR-019, ADR-021 |
| Status | Proposed (nobody has approved this record; unattended run, `depth=quick`) |

**Y-statement.** In the context of an Order Desk that reads its database server, invoice share, history window and mail settings through `ConfigurationManager` and connects to SQL Server with Windows integrated security (CS-13, CS-14, CS-17), facing the rule that no secret is kept in code or configuration files and that data services are reached by managed identity (NFR-05, ES-17, ES-25), we decided to **read every setting through the options pattern with start-up validation, keep no credential anywhere, move to `Microsoft.Data.SqlClient`, and let a small token seam (`IAccessTokenProvider`) attach a Microsoft Entra access token when the connection string carries no credential keyword**, to make the database connection password-free and identical in every environment, accepting that the real Entra token path was compiled but not exercised here and that the mail settings are kept as configuration only because no mail code exists.

**In plain words (ES-01).** The application no longer carries a database password or a Windows login in its files. Where it runs decides who it is. The mail settings stay in the settings file so nothing is lost, but the application does not send any e-mail today, and the owner must say whether it should.

## Context

- Settings came from `Web.config` through three `ConfigurationManager` reads (connection string, invoice path, history months). The connection string named the server and used `Integrated Security=SSPI` (CS-13, CS-17). (source: CS-13, CS-17)
- Azure-track choice: SQL is Entra-only and the connection string holds only server, database and `Authentication=Active Directory Managed Identity` with the identity's client id (ADR-007 decision 5, ADR-016 decision 7, AC-05). The release story US-NET-011 and assumption ASM-618 instead describe a connection object that accepts an access token. Both are sound; the story is the approved text. (source: ADR-007, AC-05, US-NET-011, ASM-618)
- **E-mail.** CS-12 says order confirmations are e-mailed through an unauthenticated relay on port 25. The code contains only the keys `SmtpHost`, `SmtpPort` and `OrderConfirmationFrom`; there is **no** `SmtpClient` or `MailMessage` anywhere (research C13). BR-09 (Shipped e-mail) is `dotnet-r3`. (source: CS-12, BR-09, research F1 row 13)
- **ASSUMPTION A1 (owner Ahmed Benali):** swapping the provider leaves SQL text and behaviour unchanged. Collation and clock effects on Azure SQL are untested.

## Options considered

| Option | Verdict |
|---|---|
| A. Options pattern; connection string without credentials; token seam with `Azure.Identity` default; connection-string keyword passed through untouched | **Chosen.** Meets US-NET-011 and stays compatible with the ADR-007 style. |
| B. Only `Authentication=Active Directory Managed Identity` in the connection string (ADR-007 style) | Not chosen as the only path: US-NET-011 AC wants a token seam testable without Azure. Kept usable as a pass-through. |
| C. Keep `ConfigurationManager` through a compatibility package | Rejected: ES-15 forbids direct `ConfigurationManager` calls in modernized code. |
| D. SQL user and password in Key Vault | Rejected: NFR-05, ES-25, ADR-007 decision 5. |
| E. Add mail-sending code now | Rejected: no source says it exists or who owns the relay; ES-19 forbids new behaviour without a story (OPEN-10). |

## Decision

1. **Options pattern with start-up validation (ES-15, US-NET-010).** `OrderDeskOptions` (section `OrderDesk`): `OrderHistoryMonths` (24), `InvoiceSharePath`, `BusinessTimeZoneId` (`Europe/Paris`), `SqlEncrypt`, `SqlTrustServerCertificate` (both nullable). Web option classes (all validated at start, every message names the setting): `DraftOrder:IdleMinutes`, `OrderDeskWeb:Culture`, `OrderDeskWeb:DataProtectionKeyPath`, `OrderDeskWeb:KnownProxies`, `OrderDeskWeb:KnownNetworks`, `Authentication:Staff:*` (ADR-020). A missing or invalid setting stops the application at start; it never starts half-configured. An environment variable of the same name overrides the file (App Service application settings use the same mechanism, RA-01). `InvoiceStore(string)` stays as the test seam; the old default constructor is removed. (source: ES-15, US-NET-010, AC-20)
2. **No credential in any file (NFR-05, ES-17).** `appsettings.json` holds `ConnectionStrings:OrderDesk` as server, database and application name only (`Data Source=NWSQL01;Initial Catalog=NorthwindOrders;Application Name=OrderDesk`). No `Password`, `Pwd`, `Integrated Security`, account key or client secret setting exists in `src`. Locally: user secrets or environment variables. (source: ES-17, US-NET-011)
3. **Provider.** `Microsoft.Data.SqlClient` 7.1.2 (8.0.0 exists and was not probed, R4). SQL text in `SqlOrderDeskStore` is byte-identical. (source: AC-05, AC-20)
4. **Token seam (LB-03).** `IAccessTokenProvider`; the default implementation uses `DefaultAzureCredential` with scope `https://database.windows.net/.default`. `SqlConnectionFactory` sets `SqlConnection.AccessToken` **only** when the connection string carries none of `Authentication`, `User ID`, `Password` or integrated-security keywords. A string with an `Authentication=` keyword (the ADR-007 style) is passed through untouched, because `AccessToken` cannot be combined with it. The token and the connection string are never passed to a logger. (source: US-NET-011, ASM-618, ADR-007)
5. **Encryption by configuration, never a silent "trust".** `Encrypt` and `TrustServerCertificate` are applied only when `OrderDesk:SqlEncrypt` and `OrderDesk:SqlTrustServerCertificate` are set; unset means the SqlClient defaults (encrypt on, certificate validated). A test asserts the default is not trusted. (council condition, ES-25)
6. **Mail: configuration seam only.** `SmtpHost` (`smtp.northwind.local`), `SmtpPort` (`25`) and `OrderConfirmationFrom` (`orderdesk@northwind.example`) sit in `appsettings.json` as flat keys with their old values, so an environment variable of the same name overrides them (US-NET-010 AC2, LB-04). No code reads them and **no send code was written**. A host name is not a secret (ES-17). (source: US-NET-010, CS-12, research C10)
7. **Secret check.** The scan (`Password=`, `Pwd=`, `AccountKey=`, `SharedAccessKey=`, `Integrated Security`, `ClientSecret`, `client_secret`) was run as a `grep` over `src` with no match. **There is no scan script or pipeline step in the repository** (US-NET-012 asks for a check that fails when a secret is committed): see consequences. (source: US-NET-012, D1b change record)

## Consequences

- (+) Same code and same settings names in every environment; the Azure track supplies values (server, identity) without a code change.
- (+) Wrong or missing settings fail at start, with the setting's name, instead of at the first order.
- (-) **Gap against US-NET-012:** only a manual `grep` evidences the "no secret committed" rule; an automated check that fails a build is **not** in the repository (and no CI file exists, OPN-602). **OPEN (owner Ahmed Benali):** choose the place for the scan with the CI tool.
- (-) **Difference from AC-03, recorded:** AC-03 says no host names in code; `appsettings.json` keeps `NWSQL01` and `smtp.northwind.local` as ordinary default values because US-NET-010 AC2 requires the old names and values to move. They are not secrets and Azure overrides them by setting. **OPEN for the azure track (owner Ahmed Benali):** confirm the override values per environment (ADR-016 decision 7).
- (-) **Difference from ADR-007 decision 5, recorded:** the approved story asks for an access token; ADR-007 proposes the connection-string keyword. Both are supported. Which one the Azure track uses is **OPEN** (owner Ahmed Benali); the Azure side needs the table-level grants of ADR-002 decision 5 either way.
- (-) `AzureIdentityAccessTokenProvider` is compiled and tested only through a fake (no tenant, no managed identity here). `DefaultAzureCredential` may try several credential sources; the Azure track may narrow it to the managed identity only. **OPEN (owner Ahmed Benali).**
- (-) **OPEN-10 (owner: the Order Desk owner, IT team; named person not in the sources):** does confirmation e-mail exist today, and who owns the SMTP relay (CS-12 says it exists, the code says it does not)? Until answered, the three keys are inert and BR-09 stays in `dotnet-r3`.
- (-) **Privacy note (light):** the sender address and relay name are not personal data; no recipient data is read or logged by this change.

## Amendment 2026-12-06 (review follow-through, D5)

* **Decision 1 amended (review M-01, M-02):** `appsettings.json` holds the legacy `InvoiceSharePath` value `\\NWFS01\invoices` again (a plain path with no credential, so it is not a secret under ES-17). `appsettings.Production.json` blanks it, so a Production environment must supply its own value or start-up stops; an environment with another name (for example `tst`) does not load that file and must override the value in its own settings (not verified on Azure). `OrderHistoryMonths` has no in-code default any more: a missing value stops start-up naming the setting, and `appsettings.json` supplies 24.
