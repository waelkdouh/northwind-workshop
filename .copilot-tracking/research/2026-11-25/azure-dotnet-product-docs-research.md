# Research: BA-01 (Azure) and BA-02 (.NET) product documents

Date: 2026-11-25 · Role: Squad Researcher · Status: complete, planning-ready with gaps
Inputs treated as read-only data (responsible-use policy read once): `knowledge-docs/business-case.md` (BC), `current-state.md` (CS), `engineering-standards.md` (ES), the intake review (`.copilot-tracking/reviews/2026-11-25/intake-readiness-azure-dotnet-product-docs.md`, Ready-With-Gaps, G-01..G-14, Q1..Q6), `src/`, `database/`.
Posture: focused. No lane workers were dispatched: the evidence fits one direct read (see section 9). One external fact was checked on Microsoft Learn (E-19).

## 0. Request, scope, non-goals

* Request: evidence to write, for **BA-01 (Platform and data-centre exit, `track-azure`)** and **BA-02 (Ordering and customer self-service, `track-dotnet`)** only: BRD, PRD (planned releases), one MVE per area, prioritized backlog with Given/When/Then, per-track release files, traceability table (ES-06, ES-07).
* Non-goals: BA-03 content; any build or deploy (ES-27); creating Git tags (ES-31, G-14); publishing to a tracker (ES-39, OPN-09).
* Marking convention in this file: **ASSUMPTION:** = ASM-nn (table 6.1). **OPEN:** = OPN-nn (table 6.2). `E-nn` = code/database evidence (section 2). `X-nn` = extra conflict found by this research (section 6.3).

## 1. In-scope source inventory (exact)

BC section 4 Identifiers column applied; NFR-03/04/05 "apply wherever relevant" (BC §4 note).

### 1.1 BA-01 Platform and data-centre exit — `track-azure`

| ID | Statement (one line) | Priority/target |
|---|---|---|
| BR-13 | Order Desk staff keep working through the move to Azure; planned downtime stays inside the Sunday window. | Must |
| NFR-01 | Availability 99.5 % Mon–Sat 06:00–20:00 CET (84 h/week; 0.5 % ≈ 25 min/week, derived). | — |
| NFR-03 | Customer and order data stay in the EU. | — |
| NFR-05 | No secret in source code or repository config files. | — |
| NFR-06 | RPO 1 hour, RTO 4 hours for order data. | — |
| C-01 | Data-centre lease ends 30 June 2027; Order Desk in Azure before then. | — |
| C-02 | Web server Windows Server 2012 R2 and DB SQL Server 2014 are past end of support; ESU is paid and should stop. | — |
| C-03 | StockPilot stays on premises in Antwerp until at least 2028; exchanges order and shipment data with Order Desk. | — |
| C-04 | Azure run cost (Order Desk and portal, prd plus one tst) at most EUR 1,500/month. | — |
| C-06 | IT team (6) knows .NET and SQL Server; limited container/Kubernetes experience. | — |
| SM-07 | Production servers past end of support: 2 → 0 by 30 June 2027. | — |
| CS (justifying) | CS-01, CS-06..CS-12, CS-13..CS-17, CS-19, CS-21..CS-23, CS-27. | — |
| ES (applicable) | ES-07..ES-11 (locations), ES-20..ES-27, ES-38, ES-17, ES-30, ES-31, ES-39. | — |
| OQ | none assigned. | — |
| P- | none assigned (P-01..P-05 describe BA-02 problems; the move itself has no P-). | — |

### 1.2 BA-02 Ordering and customer self-service — `track-dotnet`

| ID | Statement (one line) | Priority/target |
|---|---|---|
| BR-01 | Customer user signs in and sees only own company's orders. | Must |
| BR-02 | List of own company's orders, last 24 months: date, status, total. | Must |
| BR-03 | Open an order: lines, quantities, prices, delivery address, status. | Must |
| BR-04 | Status is one of Received, Confirmed, Picking, Shipped, Delivered, Cancelled; "always up to date". | Must |
| BR-05 | Create a new order by copying a previous one and changing quantities/removing lines. | Must |
| BR-06 | Submitted portal order appears in Order Desk, no re-keying, status Received. | Must |
| BR-07 | Download PDF invoice of a delivered order. | Should |
| BR-08 | Customer administrator invites/removes users of own company. | Should |
| BR-09 | E-mail when an order changes to Shipped. | Could |
| BR-10 | Staff can see whether an order came via portal or staff entry. | Must |
| BR-11 | Portal in French and English; Dutch requested by Belgian customers. | Should |
| BR-12 | Portal shows each customer's negotiated price, not list price. | Must |
| NFR-02 | Order list and detail respond in under 2 s for 95 % of requests. | — |
| NFR-03 | (shared, relevant) Customer and order data stay in the EU. | — |
| NFR-04 | Customer users authenticate with an identity managed outside the application; staff use Entra ID. | — |
| NFR-05 | (shared) No secrets in code or repo config. | — |
| NFR-07 | Portal meets WCAG 2.2 AA. | — |
| NFR-08 | Every order change (who, what, when, channel) recorded for 7 years. | — |
| C-05 | Portal reuses Order Desk as the single source of truth; no second order database. | — |
| SM-01 | Orders through portal: 0 % → 35 %, 6 months after portal launch. | — |
| SM-02 | "Where is my order?" calls/week: 410 → ≤ 250, 6 months after launch. | — |
| SM-03 | Lines needing correction: 4.1 % → ≤ 2.5 %, 6 months after launch. | — |
| SM-04 | Invoice copy requests handled by staff/week: 120 → ≤ 40, 6 months after launch. | — |
| P- | P-01 (1,900 orders/wk entered manually, 62 % phone/e-mail), P-02 (4.1 % lines corrected), P-03 (410 calls/wk ≈ 35 % of calls), P-04 (70 % of orders repeat), P-05 (120 invoice requests/wk). | — |
| OQ | OQ-01 identity provider; OQ-02 Dutch in first release; OQ-03 customer admins for all customers. | open |
| CS (justifying) | CS-01..CS-05, CS-13..CS-20, CS-27, CS-04, CS-11, CS-12. | — |
| ES (applicable) | ES-13..ES-19, ES-17, ES-30, ES-31, ES-39, ES-11/12 (locations). | — |

### 1.3 Cross-cutting

Standards that apply to both: ES-01..ES-07, ES-28, ES-29, ES-30, ES-31, ES-39. Out of scope for the first release (BC §6): online payment, a native mobile app, changes to StockPilot, replacing the finance system, customers recording claims.

### 1.4 ES-06 scope set (traceability table rows)

* BR in scope: **BR-01..BR-13** (13). NFR in scope: **NFR-01..NFR-08** (8; NFR-09 is BA-03 only). Expected "no BR/NFR" enabler rows trace to CS/ES (G-13).
* Note: BR-10 and NFR-08 look "already met" in code (E-05, E-09) but need portal-specific stories (server-set channel, audit coverage).

### 1.5 Out of scope: BA-03 Delivery claims and credit notes — `track-power-platform`

Exact list, to be shown only as "out of scope" (ES-06): **BR-14, BR-15, BR-16, BR-17, BR-18, BR-19; NFR-09; C-07, C-08; SM-05, SM-06; OQ-04, OQ-05; P-06; CS-24..CS-28 (claims facts); ES-32..ES-37 (Power Platform standards).** NFR-03/04 are shared with BA-03 but covered here only for BA-01/BA-02 stories. Informational only (OPN-13): ES-36 expects BA-03 to reach Order Desk through an API, and CS-27 says none exists.

## 2. Evidence from `src/` and `database/` (verified by reading; paths relative to repo root)

| ID | Finding | File (lines) | Bears on |
|---|---|---|---|
| E-01 | CS-13 confirmed: `Data Source=NWSQL01;...Integrated Security=SSPI`. | `src/Northwind.OrderDesk.Web/Web.config` L3-5 | NFR-05, ES-17, ES-25, CS-13 |
| E-02 | CS-14 confirmed: `InvoiceSharePath=\\NWFS01\invoices`; `InvoiceStore` builds `{share}\{year}\{invoiceNumber}.pdf`, rejects invalid chars/`..`; read via `File.OpenRead`. | `Web.config` L11; `src/Northwind.OrderDesk.Core/Invoices/InvoiceStore.cs` L16-51 | BR-07, CS-08/11/14 |
| E-03 | CS-15 confirmed: `EventLogErrorLogger` writes `EventLog.WriteEntry` (source "Northwind Order Desk"); abstraction `IErrorLogger` exists (`LogError`, `LogInformation`), shared via `ServiceFactory.SharedLogger`, also called from `Global.asax.cs` `Application_Error`. | `Core/Logging/EventLogErrorLogger.cs`, `Core/Logging/IErrorLogger.cs`, `Web/Infrastructure/ServiceFactory.cs` L14, `Web/Global.asax.cs` L17-24 | ES-16, ES-26, CS-15, CS-22 |
| E-04 | CS-16 confirmed: `sessionState mode="InProc" timeout="60"`; draft in `Session["DraftOrder"]` (Copy L51, Draft L57/70/90). `Order` class has no `[Serializable]` (grep: no `Serializable` anywhere in `src/`), so out-of-process session would fail without change. | `Web.config` L24; `Web/Controllers/OrdersController.cs` L13, 51-90; `Core/Domain/Order.cs` | CS-16, NFR-01 (restart/scale-out loses drafts) |
| E-05 | CS-17 confirmed: `ConfigurationManager` used in `SqlOrderDeskStore` (ctor), `InvoiceStore` (default ctor), `OrdersController.Index` (`OrderHistoryMonths`). `Core.csproj` references `System.Configuration`. Settings: `OrderHistoryMonths=24` (matches BR-02), `SmtpHost=smtp.northwind.local`, `SmtpPort=25`, `OrderConfirmationFrom`. No `.cs` file in `src/` references `Smtp` or `MailMessage` (grep, 0 matches): SMTP appears only in `Web.config`, so the order-confirmation mail of CS-12 is not implemented in this code (verified for `src/`; the SQL scripts or other systems are not checked). | `Core/Data/SqlOrderDeskStore.cs` L20; `InvoiceStore.cs` L17; `OrdersController.cs` L24; `Web.config` L12-15 | ES-15, BR-09, CS-12 |
| E-06 | CS-18 confirmed: Tests csproj references `Microsoft.VisualStudio.QualityTools.UnitTestFramework 10.1.0.0` via `$(VsInstallRoot)\Common7\IDE\PublicAssemblies`; 28 `[TestMethod]` (OrderServiceTests 9, OrderStatusRulesTests 4, PricingServiceTests 15); 5 `[ExpectedException]` uses; fakes `Fakes/InMemoryOrderDesk.cs`, `Fakes/RecordingLogger.cs`. No tests for `SqlOrderDeskStore`, `InvoiceStore`, controllers, the SQL scripts, or logging (grep of test names). | `Northwind.OrderDesk.Tests/*.csproj` L41-45; `*Tests.cs` | ES-18, CS-18, CS-20 |
| E-07 | CS-02 confirmed: all three csproj are non-SDK (`ToolsVersion 15.0`, `TargetFrameworkVersion v4.8`, explicit `<Compile Include>`); Web uses `packages.config` (Mvc 5.2.9, Razor 3.2.9, WebPages 3.2.9, Web.Infrastructure 2.0.0) and `System.Web*`, `Global.asax`, `App_Start`. Web is therefore a port to ASP.NET Core, not a retarget. Solution has the three projects only. | `src/*/*.csproj`; `Web/packages.config`; `src/Northwind.OrderDesk.sln` | ES-13, ES-14, ES-19 |
| E-08 | CS-19 consistent: no build/pipeline files exist in the repo (no `.github`, `azure-pipelines.yml`; `ls`: `README.md database docs knowledge-docs src tools`). | repo root | CS-19, ES-22 |
| E-09 | **Status enum** matches BR-04 exactly: `Received=0, Confirmed=1, Picking=2, Shipped=3, Delivered=4, Cancelled=9`. Rules: Received→Confirmed/Cancelled; Confirmed→Picking/Cancelled; Picking→Shipped; Shipped→Delivered; no reversal. DB column comment matches. | `Core/Domain/OrderStatus.cs`; `OrderStatusRules.cs`; `database/001-schema.sql` L40 | BR-04 |
| E-10 | **Who sets each status:** Received on `Submit`; Confirmed and Delivered only by staff through `OrdersController.ChangeStatus` (a dropdown of all statuses on the order detail page, no role check); Picking by `usp_ExportConfirmedOrdersForStockPilot` (`Status=2` at 02:00); Shipped by `usp_ImportShipmentsFromStockPilot`. No code sets Delivered automatically; the import sets Shipped only. Confirms G-01 and sharpens Q1. | `OrderService.cs` L97, 117-127; `OrdersController.cs` L101-116; `Details.cshtml` L37-43; `database/003-stockpilot-exchange.sql` L19-20, 35-38 | BR-04, SM-02, G-01 |
| E-11 | **OrderChannel**: `Phone=0, Email=1, OrderForm=2, Portal=3` (`Portal` exists). DB `Orders.Channel` TINYINT NOT NULL with same comment. Order list and detail views already show Channel (BR-10 partly met for staff). | `Core/Domain/OrderChannel.cs`; `001-schema.sql` L41; `Views/Orders/Index.cshtml` L9,17; `Details.cshtml` L9 | BR-10, SM-01 (measurable by `Channel=3`) |
| E-12 | **Channel is client-supplied**: `DraftOrderInput.Channel` is bound from the form and passed to `Submit`; the `Draft.cshtml` dropdown offers only Phone/Email/OrderForm. A portal must set `Portal` server-side, never from input. | `Web/Models/DraftOrderInput.cs`; `OrdersController.cs` L89; `Views/Orders/Draft.cshtml` L24-28 | BR-10, NFR-08 |
| E-13 | **OrderAudit** (`Id, OrderId, Action, ChangedBy, Channel NULL, ChangedAt`, comment "kept for 7 years (NFR-08)", index on `OrderId`). `SaveNewOrder` audits "Created" with channel; `UpdateStatus` audits `Status:<x>` with **Channel NULL**; timestamps are `GETUTCDATE()`. No audit purge or archive logic exists in the repo. | `001-schema.sql` L64-73; `SqlOrderDeskStore.cs` L174, 193, 278-290 | NFR-08 |
| E-14 | **Audit gaps in the StockPilot SQL:** the export proc moves Confirmed→Picking and sets `ExportedToStockPilot` with **no audit row**; the import proc inserts a `Status:Shipped` audit row for every order in the file **without the `o.Status = 2` filter** the update has, so re-importing a file adds false audit rows. These are Order Desk database scripts, not StockPilot changes. | `003-stockpilot-exchange.sql` L19-20, L40-43 | NFR-08, C-03, OPN-14 |
| E-15 | **StockPilot exchange script (CS-10)** `003-stockpilot-exchange.sql`: SQL Agent job at 02:00 on NWSQL01; `xp_cmdshell` + `bcp ... queryout D:\Exchange\StockPilot\out\orders_<yyyymmdd>.csv -c -t; -T -S NWSQL01` (columns OrderNumber, LineNumber, Sku, Quantity, DeliveryAddress; where `Status=1 AND ExportedToStockPilot IS NULL`); import via `BULK INSERT` from fixed file `D:\Exchange\StockPilot\in\shipments.csv` (`;`, header row skipped; columns OrderNumber, ShippedAt, Carrier); a Windows scheduled task on NWSQL01 syncs the folder to the Antwerp SFTP server (script header). Uses trusted connection, server-local disk, local time `GETDATE()`. The file contract (names, `;` delimiter, columns) is what must not change (C-03, BC §6). | `database/003-stockpilot-exchange.sql` L1-45 | C-03, CS-10, BR-13, BR-04 |
| E-16 | **Price agreements**: `dbo.PriceAgreements` PK `(CustomerId, ProductId, ValidFrom)`, `NegotiatedPrice`, `ExcludeFromVolumeDiscount`, `ValidFrom`, `ValidTo NULL`; `GetAgreement` filters validity with `GETDATE()`. `PricingService`: negotiated price replaces list; volume 5 % ≥ 50, 8 % ≥ 100 unless excluded; Gold 2 % when subtotal ≥ EUR 1,000; rounding half away from zero (CS-20). `CopyOrder` copies product and quantity, not prices ("Prices are recalculated when the draft is submitted"); inactive product throws `InvalidOperationException` and fails the whole submission (sample product 4 is inactive). No price preview exists before submit. | `001-schema.sql` L23-31; `SqlOrderDeskStore.cs` L239-264; `Core/Pricing/PricingService.cs`; `OrderService.cs` L38-65; `002-sample-data.sql` L17-19 | BR-12, BR-05, CS-20 |
| E-17 | **No customer scoping or authorisation**: `Orders/Index?customerId=` and `Orders/Details/{id}` return any customer's data to any authenticated Windows user (only `<deny users="?"/>`); `CopyOrder` checks `source.CustomerId == customerId`, but `customerId` comes from the request. `Details.cshtml` shows `CreatedBy` (internal staff identity). Schema has no user-to-customer mapping, language, invoice-date or e-mail table. | `Web.config` L20-23; `OrdersController.cs` L15-43, 47-52; `Details.cshtml` L10; `001-schema.sql` | BR-01, BR-03, BR-08, BR-11, NFR-04, C-05 |
| E-18 | **Invoice lookup quirks:** `Invoice` action requires `Status==Delivered` and a non-empty `InvoiceNumber`, then calls `OpenInvoice(InvoiceNumber, order.OrderDate)`, i.e. the year folder is taken from the **order date**; the schema has no invoice date. CS-11 does not say which year the finance system uses. **Unverified**; could mismatch for orders ordered in December and invoiced in January. | `OrdersController.cs` L118-132; `InvoiceStore.cs` L31-40; `001-schema.sql` L43 | BR-07, ASM-20 |
| E-19 | **External fact (Microsoft Learn, T-SQL differences SQL Server vs Azure SQL Managed Instance, retrieved 2026-11-25):** `xp_cmdshell` is not supported; Managed Instance cannot access file shares or Windows folders; `BULK INSERT` must read from Azure Blob (DATASOURCE). SQL Agent T-SQL job steps are supported on Managed Instance. Azure SQL Database equivalents **not verified here**. So E-15 needs a redesign for any Azure SQL target. | https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/transact-sql-tsql-differences-sql-server | CS-10, C-03, CS-07 |
| E-20 | **Time handling:** `OrderService` uses `DateTime.Now` (local); the store audit uses `GETUTCDATE()`; price validity and the export file name use `GETDATE()`. Azure hosts default to UTC (platform knowledge, unverified here): around midnight CET, price-agreement validity and `Orders.OrderDate` would shift 1-2 h unless handled; CS-20 says pricing must not change. | `OrderService.cs` L18-20, 100; `SqlOrderDeskStore.cs` L244; `003-stockpilot-exchange.sql` L11 | CS-20, BR-12, NFR-08 |
| E-21 | **List query:** `GetOrdersForCustomer(customerId, fromDate)` orders by `OrderDate DESC` with index `IX_Orders_Customer_Date`; no paging. 24 months = config `OrderHistoryMonths`. | `SqlOrderDeskStore.cs` L81-101; `001-schema.sql` L49 | BR-02, NFR-02 |
| E-22 | Collation `French_CI_AS` and 6-table schema (`Customers, Products, PriceAgreements, Orders, OrderLines, OrderAudit` + `OrderNumberSequence`); sample data is 4 customers, 6 products, 2 agreements (tiny; not usable for load or size). | `001-schema.sql` L1-2; `002-sample-data.sql` | NFR-02, G-10 |
| E-23 | Local tooling available to authors (macOS): .NET SDK 10.0.403 and Bicep CLI 0.49.2 / Azure CLI 2.92.0 installed. Local MVE steps are possible. Web (System.Web) cannot build on macOS; Core could. | `tools/ready.sh` L48-57 plus shell check | ES-27, ES-18 |
| E-24 | **Not verifiable from sources:** Windows Server/SQL licence cost (ESU), current run cost, portal concurrency, real order volume per customer, finance-system invoice-year rule, SFTP server OS (G-11), what `NW - StockPilot nightly` job does besides the two procs, whether SQL Agent also runs the import proc (script header only says the 02:00 job). | — | G-10, G-11, OPN-07/08/15 |

## 3. Candidate epic/feature structure (CANDIDATES for authors; each carries source IDs)

ES-30: every epic/feature/story has exactly one track tag; a story needing two tracks is split into two stories (one per track). ES-31: add release tag when planned.

### 3.1 `track-azure` (BA-01)

| Candidate epic | Candidate features / enablers | Sources |
|---|---|---|
| AZ-E1 Landing zone and governance (enabler) | Subscription/resource layout; France Central, EU-only policy; naming `<abbr>-nw-<workload>-<env>-<region>`; mandatory tags `workload, environment, owner, costCenter`; Bicep + AVM skeleton, one `main.bicep` and `.bicepparam` per env; local `az bicep build` validation. | C-01, C-06, NFR-03, ES-20..24, ES-27, CS-09 |
| AZ-E2 Hybrid connectivity to Lyon and Antwerp (enabler) | Site-to-site connectivity Azure↔Lyon (until exit) and ↔Antwerp (StockPilot/SFTP stays, C-03); private endpoints; DNS. | CS-09, CS-10, CS-27, C-03, ES-25, G-03 |
| AZ-E3 Application hosting (Order Desk, and portal hosting per ASM-06) | PaaS plan per env (`tst`,`prd`), deployment approach, TLS/DNS; sized from CS-06 (18 % avg/55 % peak CPU); decision whether first hosting runs the unmodified .NET Framework 4.8 build (OPN-02). | NFR-01, ES-21, ES-23, CS-06, CS-03, G-06 |
| AZ-E4 Database migration | Assessment of SQL 2014 `NorthwindOrders` (48 GB, +1 GB/mo); target decision (ADR); collation `French_CI_AS`; migration rehearsal; cutover runbook in Sunday 06:00-12:00 window; rollback. | BR-13, C-02, C-01, CS-07, CS-21, NFR-06, NFR-03, SM-07, G-08, E-19, E-20 |
| AZ-E5 StockPilot exchange in Azure | Re-host 02:00 export/import without changing file contract; replace `xp_cmdshell`/`D:\`/`bcp -T`; SFTP path to Antwerp; failure alerting; idempotent import. | C-03, CS-10, BR-13, BR-04, E-14, E-15, E-19, OPN-20 |
| AZ-E6 Invoice storage and access (enabler for BR-07) | Choose migrate (120 GB, +2 GB/mo) vs hybrid VPN read of `\\NWFS01`; finance-system write path; managed-identity access; private endpoint. | CS-08, CS-11, CS-14, ES-25, G-05, OPN-04 |
| AZ-E7 Identity, secrets, access (enabler) | Key Vault, managed identities for DB/storage, no passwords; Entra app registration prerequisites (Azure side of NFR-04, split from dotnet story). | NFR-05, ES-17, ES-25, CS-13, NFR-04, G-04 |
| AZ-E8 Observability and operations (enabler) | One Log Analytics workspace per env, Application Insights, availability tests and alerts for NFR-01 (replaces ping + weekly Event Log look). | ES-26, CS-22, NFR-01 |
| AZ-E9 Backup, recovery, DR (enabler) | RPO ≤ 1 h / RTO ≤ 4 h design and a restore test; EU secondary region if any; check long-term retention fits NFR-08 7-year audit data. | NFR-06, CS-07, CS-23, ES-20, NFR-08 |
| AZ-E10 Cost control (enabler) | Monthly cost model for prd + tst vs EUR 1,500; budgets and alerts; ESU saving evidence. | C-04, ES-24, C-02, G-07 |
| AZ-E11 Deployment pipeline (Azure side of CS-19) | IaC and release deploy pipeline design (not applied, ES-27); split from dotnet CI build (ES-30). | CS-19, ES-22, ES-27, C-06 |
| AZ-E12 Cutover and decommission | Production cutover inside a Sunday window; freeze/comms; verify StockPilot night run; switch off NWWEB01/NWSQL01 to reach SM-07 = 0; hypercare. | C-01, BR-13, SM-07, C-02, CS-21 |

### 3.2 `track-dotnet` (BA-02)

| Candidate epic | Candidate features / stories | Sources |
|---|---|---|
| NET-E1 Modernise Order Desk to .NET 10 (enabler) | SDK-style `Core`, `Tests`, `Web` (net10.0); port MVC 5 Web to ASP.NET Core MVC in place, keeping namespaces and the three projects (decision record for any new project); keep Core types/behaviour. | CS-01, CS-02, ES-13, ES-14, ES-19, E-07 |
| NET-E2 Configuration and secrets (enabler) | `Microsoft.Extensions.Configuration` + options for connection string, `InvoiceSharePath` (or invoice source), `OrderHistoryMonths`, SMTP; remove `Integrated Security=SSPI` dependency (value supplied by azure track); no secrets in files. | CS-13, CS-14, CS-17, ES-15, ES-17, NFR-05, E-01, E-05 |
| NET-E3 Logging (enabler) | `ILogger<T>` behind `IErrorLogger` or replacing it; no Event Log; telemetry sink supplied by azure track. | CS-15, ES-16, E-03 |
| NET-E4 Draft-order state (enabler) | Replace `InProc` session for the draft order (serialisable draft or server-side draft store). | CS-16, E-04 |
| NET-E5 Tests and CI build (enabler) | MSTest/xUnit migration with unchanged assertions (28 tests, pricing included); `dotnet test src/Northwind.OrderDesk.sln` on Windows/macOS/Linux; CI build workflow (build and test only). | CS-18, CS-19, CS-20, ES-18, E-06 |
| NET-E6 Staff sign-in with Entra ID | Replace Windows auth (`<authentication mode="Windows"/>`, `User.Identity.Name`) with Entra ID; keep `CreatedBy` meaning. | NFR-04, CS-04, G-04, ASM-04 |
| NET-E7 Customer identity and company scoping | Provider-neutral customer sign-in; user→company mapping; every query scoped to the signed-in company (fixes E-17); decision story for OQ-01. | BR-01, NFR-04, OQ-01, C-05, E-17 |
| NET-E8 Orders: list, detail, status | 24-month list (paged), detail with lines/prices/address, six-status display; hide staff identity; freshness text for Picking/Shipped per ASM-01. | BR-02, BR-03, BR-04, NFR-02, G-01, E-09, E-10, E-17, E-21 |
| NET-E9 Reorder and submit | Copy previous order, edit/remove lines, price preview with negotiated prices, handle inactive products per line, submit with server-set `Portal` channel and status Received. | BR-05, BR-06, BR-10, BR-12, CS-20, C-05, E-12, E-16 |
| NET-E10 Invoices | Download PDF of delivered order via invoice source (azure supplies store); invoice-year rule. | BR-07, SM-04, CS-11, CS-14, E-02, E-18, G-05 |
| NET-E11 Customer administration | Invite/remove users of own company; scope per OQ-03. | BR-08, OQ-03, OQ-01 |
| NET-E12 Language and accessibility | FR + EN resources from first portal release (cheaper than retrofit, ASM-18); Dutch OPEN (OQ-02); WCAG 2.2 AA checks in the definition of done. | BR-11, NFR-07, OQ-02 |
| NET-E13 Shipped e-mail | Notification on Shipped, relay from Azure per OPN-04. | BR-09, CS-12 |
| NET-E14 Audit and measures | Audit rows for every order change incl. channel (status-change channel NULL today, E-13) and the StockPilot SQL gaps (E-14); `Channel=Portal` counts for SM-01. | NFR-08, SM-01, E-11, E-13, E-14 |
| NET-E15 Performance proof | Load model and a response-time test for NFR-02 against provisional load (ASM-10). | NFR-02, G-10, E-21, E-22 |

### 3.3 ES-30 split rule: needs that span both tracks (one story per track each)

| Need | `track-azure` story | `track-dotnet` story |
|---|---|---|
| Staff and customer sign-in (NFR-04) | Entra tenant/app registration prerequisites, hosting auth settings | Replace Windows auth; customer scoping |
| Secrets and DB access (NFR-05, CS-13) | Key Vault, managed identity, private endpoint | Options-pattern configuration, token-based connection |
| Logging (CS-15, ES-26) | Log Analytics workspace, App Insights, alerts | `ILogger<T>` code |
| Invoice PDFs (CS-14, BR-07) | Storage/connectivity for 120 GB | Read via configured source, download action |
| E-mail (CS-12, BR-09) | Reachable relay or service | Send on Shipped |
| Build vs deploy (CS-19) | Deploy pipeline and IaC | CI build and test |
| Draft/session state (CS-16) | Platform choice only if a cache is needed (avoid; ES-21) | Draft storage change |
| Audit retention (NFR-08) | Backup/retention config | Audit coverage code |
| StockPilot SQL (CS-10) | Host the job, SFTP path (AZ-E5) | none unless Order Desk logic changes (OPN-14 decides owner of the SQL fix) |

## 4. Proposed priority order and release count (PROPOSAL for authors)

### 4.1 MoSCoW

* **Must (BC priorities):** BR-01..BR-06, BR-10, BR-12, BR-13. **Should:** BR-07, BR-08, BR-11. **Could:** BR-09. (BC §3.1.)
* NFR-01..NFR-08 have no stated priority in BC. **ASSUMPTION (ASM-23):** treat as Must for the release that first exposes them (NFR-03, 05, 06, 01 for `prd`; NFR-04, 07, 08, 02 for portal pilot).
* Constraints C-01..C-06 are not optional; enablers justified only by a constraint or ES inherit **Must** when they gate a Must BR or C-01 (landing zone, connectivity, DB migration, StockPilot exchange, .NET 10 upgrade, CI/test, staff sign-in), else **Should** (cost dashboards, extra alerts, performance polish).
* Order of value/risk (proposal): (1) enablers that unblock everything: AZ-E1, AZ-E2, NET-E1, NET-E5; (2) the migration critical path to C-01: AZ-E4, AZ-E5, AZ-E6, AZ-E9, AZ-E12; (3) portal Musts: NET-E7, NET-E8, NET-E9, NET-E14, NET-E15; (4) Shoulds BR-07, BR-08, BR-11; (5) Could BR-09; (6) Dutch (OQ-02) unplanned.

### 4.2 Release counts and contents (dates are ASSUMPTIONS, ASM-19)

Anchors: BC §8 (discovery Oct-Nov 2026; Azure before 30 Jun 2027 = Wednesday; portal pilot with 20 customers Q2 2027), C-01. The last Sunday maintenance windows before the lease end are **13, 20 and 27 June 2027** (Sundays, verified by calendar computation); cutover should target an earlier window so that two fallback windows remain.

| Release | Theme | Contents (candidates) | BR/NFR/SM it covers | Leaves out / OPEN dependencies | Indicative timing |
|---|---|---|---|---|---|
| `azure-r1` | Foundation and test environment | AZ-E1, AZ-E2, AZ-E3 (tst), AZ-E7, AZ-E8, AZ-E10, AZ-E11 design; cost model | NFR-03, NFR-05, NFR-01 (design), C-04 (evidence), C-06 | No data, no prd. OPEN: does it host the unmodified .NET FW 4.8 build (OPN-02); portal pilot hosting (OPN-03) | Q1 2027 (early) |
| `azure-r2` | Data and integration proven in tst | AZ-E4 (rehearsals), AZ-E5, AZ-E6, AZ-E9 restore test, load test target for NFR-01/02 | BR-13 (rehearsed), NFR-06, NFR-03, C-03 | No prd cutover. OPEN: invoice move vs hybrid (OPN-04); identity (OPN-06) | Feb-Apr 2027 |
| `azure-r3` | Production cutover and exit | `prd` environment, AZ-E12 cutover in a Sunday window, decommission, hypercare | BR-13, NFR-01, NFR-06, SM-07, C-01, C-02 | OPEN: app build version to cut over (OPN-02) | Cutover no later than the 30 May 2027 window (ASM-22); fallback 13/20/27 Jun |
| `dotnet-r1` | Modernised Order Desk (staff), behaviour preserved | NET-E1..E6, NET-E5 CI; no new features | NFR-05, NFR-04 (staff), ES-14..19; protects CS-20 | OPEN: Entra tenant settings (azure side) | Q1 2027 |
| `dotnet-r2` | Portal pilot, 20 customers | NET-E7, E8, E9, E12 (FR+EN, WCAG), E14, E15 | BR-01..06, BR-10, BR-12, NFR-02, NFR-04, NFR-07, NFR-08, C-05 | Leaves out BR-07, BR-08, BR-09, Dutch. OPEN: OQ-01 must be decided before build (OPN-06); hosting (OPN-03); freshness (OPN-01) | Q2 2027 |
| `dotnet-r3` | General availability and Shoulds/Could | NET-E10, E11, E13, Dutch if OPN-06 says yes, SM instrumentation | BR-07, BR-08, BR-11 (Dutch), BR-09, SM-01..SM-04 | OPEN: GA date (OPN-05); invoice store (OPN-04); BR-08 scope (OQ-03) | H2 2027, TBC |

Rationale for 3 + 3: C-01 forces separable stage gates (prove, rehearse, cut over) so a failed rehearsal can still leave a defined fallback; the pilot (Q2 2027) cannot carry the modernisation work and the Must portal features in one release (G-09). **Divergence from intake G-09:** intake assumed `dotnet-r1` = pilot, `dotnet-r2` = GA. This proposal inserts a modernisation release first because every Must portal story needs net10.0 Core (E-07); authors may merge `dotnet-r1` and `dotnet-r2` if the product owner prefers (ASM-09, owner Lena Varga). **Rule applied (ES-31):** no release waits for another track; every cross-track need appears as an OPEN item with an owner (section 6.2), not as a precondition.

## 5. Riskiest-assumption candidates and cheapest ES-27-compliant test

### 5.1 BA-01 / `track-azure` (recommended MVE)

* **Candidate:** "Order Desk (prd) plus one tst can run on Azure PaaS in France Central for at most EUR 1,500/month **while** meeting NFR-01 (99.5 %), NFR-06 (RPO 1 h/RTO 4 h), private endpoints (ES-25), Log Analytics and Application Insights (ES-26), connectivity to Antwerp for StockPilot (C-03) and invoice access (CS-08)." Sources: G-07, C-04, ES-20..26.
* **Cheapest test (desk plus local, nothing deployed):** (1) bill of materials per environment for the AZ-E1..E10 services, priced from the public Azure Retail Prices list or the Azure pricing calculator (no deployment); (2) assumptions for data volumes from CS-07/CS-08 (48 GB +1 GB/mo; 120 GB +2 GB/mo) and a stated Log Analytics ingest volume; (3) availability and recovery mapping from each service's published SLA/backup features to NFR-01/NFR-06; (4) a minimal Bicep skeleton validated with `az bicep build` (E-23); (5) desk review of E-15 against E-19.
* **Pass/fail ideas:** PASS = modelled prd+tst total ≤ EUR 1,350 (10 % margin on C-04) with every ES-25/26 item priced and each of NFR-01/NFR-06 mapped to a feature with a named source; Bicep builds with zero errors; E-15 has a documented redesign path that keeps the CSV contract (columns, `;`, 02:00 daily). FAIL = total > EUR 1,500, or any NFR unmapped, or no contract-preserving StockPilot path. Mixed = EUR 1,350-1,500 → record which requirement or ES item to relax as an OPEN decision for Marc Dubois (cost) and Ahmed Benali (design).
* **Alternates:** cutover fits the Sunday 06:00-12:00 window (G-08): back-of-envelope transfer time for 48 GB (plus 120 GB if invoices move) vs the 6 h window, with a differential-sync assumption; StockPilot exchange portability (E-19 shows it is certain to need redesign, so it is a design task, not an experiment).

### 5.2 BA-02 / `track-dotnet` (recommended MVE; intake suggested adoption or identity, G-12)

* **Candidate (technical, cheapest):** "The existing Core (domain, pricing, order service) can be moved to `net10.0` and used by a customer-scoped portal as the single source of truth (C-05) **without changing pricing behaviour (CS-20) or weakening any test assertion (ES-18)**, and the portal can enforce one-company access (BR-01) and server-set `Portal` channel (BR-10, E-12)." Sources: C-05, CS-20, ES-14, ES-18, E-06, E-12, E-17.
* **Cheapest test (local):** in a scratch copy, make `Core` and `Tests` SDK-style `net10.0` (E-23: SDK 10.0.403), run the 28 tests via `dotnet test` on macOS; add a small scoping test over `InMemoryOrderDesk` (E-06) showing a user of company A cannot read, copy or price company B's order.
* **Pass/fail ideas:** PASS = 28/28 existing tests pass with unchanged assertions (only the test framework attributes adapted); pricing tests untouched; the scoping and channel tests pass; `System.Configuration`/`EventLog` replaceable behind existing seams (`IErrorLogger`, `IOrderRepository`, `InvoiceStore` ctor). FAIL = any pricing assertion must change, or Core needs a second order store (breaks C-05).
* **Alternate (business risk, SM-01):** "Customers adopt portal reorder at the scale of SM-01 (35 % of orders)". Needs customer contact: a clickable prototype test with 5-8 customer users via Sofie Peeters/Lena Varga; pass idea ≥ 4 of 5 complete a reorder unaided in under 3 minutes. Not recommended as the primary MVE because customer access is unconfirmed (OPN-05, ASM-12).

## 6. Consolidated tables

### 6.1 ASSUMPTION table (ES-03; owner can confirm)

| ID | Assumption | Origin | Owner |
|---|---|---|---|
| ASM-01 | BR-04 "always up to date" means the current Order Desk status; Picking and Shipped may lag up to one nightly sync (02:00). Acceptance criteria state that freshness. Confirmed and Delivered are staff actions (E-10). | G-01 | Lena Varga |
| ASM-02 | Code changes → `track-dotnet`; hosting, data, network, IaC → `track-azure`; shared needs split per ES-30 (section 3.3). | G-02 | Ahmed Benali |
| ASM-03 | `azure-r1` provides an early test environment and connectivity; releases remain independent. | G-03 | Marc Dubois, Ahmed Benali |
| ASM-04 | Staff Entra sign-in is a `track-dotnet` story; the Azure-side prerequisites are `track-azure` stories. | G-04 | Ahmed Benali |
| ASM-05 | `track-azure` owns invoice and SMTP connectivity/storage; `track-dotnet` owns code. | G-05 | Ahmed Benali, Julien Moreau |
| ASM-06 | NFR-01, NFR-03, NFR-05, NFR-06 also apply to the portal; cost for both is tracked under `track-azure`. | G-06 | Marc Dubois |
| ASM-07 | The availability/recovery/private-endpoint/observability set is affordable within C-04 (unvalidated; MVE 5.1). | G-07 | Ahmed Benali |
| ASM-08 | Cutover (48 GB DB, optional 120 GB share) fits the Sunday 06:00-12:00 window. | G-08 | Ahmed Benali |
| ASM-09 | Release split: 3 per track (section 4.2); intake's pilot=`dotnet-r1` replaced by pilot=`dotnet-r2`; GA = `dotnet-r3`; dates TBC. | G-09 | Lena Varga |
| ASM-10 | Provisional load model: portal peak ≈ 10 % of 1,150 active customers concurrent (≈ 115) plus the 60 internal peak users (CS-03) ≈ 175 concurrent. Placeholder only, not a source figure. | G-10 | Ahmed Benali |
| ASM-11 | Only NWWEB01 and NWSQL01 count for SM-07 (baseline 2). | G-11 | Ahmed Benali |
| ASM-12 | MVE "riskiest assumptions" in section 5 are chosen by authors; desk/local tests only. | G-12 | Lena Varga |
| ASM-13 | Enabler stories trace to CS/ES items; traceability shows "no BR/NFR" for them. | G-13 | Lena Varga |
| ASM-14 | Git tags `product/<track>-r<n>` are written as "pending approval"; none created (repo is not a Git repository). | G-14 | Lena Varga (product owner) |
| ASM-15 | NFR-08 "channel" means the channel of the change source (Portal, staff channel, or StockPilot) on every status change, not only creation. | E-13 | Lena Varga |
| ASM-16 | The portal lives inside the existing `Web` project (ES-13); a new project only with a decision record. | ES-13, X-13 | Ahmed Benali |
| ASM-17 | Portal statuses for customers use the existing six statuses unchanged (E-09). | BR-04 | Lena Varga |
| ASM-18 | French and English ship with the first portal release; Dutch is unplanned until OQ-02 is answered. | BR-11, OQ-02 | Lena Varga, Sofie Peeters |
| ASM-19 | Release dates in section 4.2 are indicative. | BC §8 | Marc Dubois, Lena Varga |
| ASM-20 | Invoice folder year in `\\NWFS01\invoices\{year}` is the invoice year; code uses order year (E-18). | CS-11 | Julien Moreau |
| ASM-21 | Azure SQL target (Database vs Managed Instance) is chosen by a decision record in `docs/architecture/`; compatibility is not proven in the sources. | E-19 | Ahmed Benali |
| ASM-22 | Cutover target is no later than the 30 May 2027 Sunday window, leaving 13, 20, 27 June as fallbacks. | C-01 | Marc Dubois, Ahmed Benali |
| ASM-23 | NFRs are Must in the release that first exposes them (BC gives NFR no priority). | BC §3.2 | Lena Varga |
| ASM-24 | P-01 implies the remaining 38 % of orders (not phone/e-mail) arrive by the PDF form (three channels sum to 100 %). | P-01 | Lena Varga |

### 6.2 OPEN table (ES-04)

| ID | OPEN question | Origin | Owner |
|---|---|---|---|
| OPN-01 | Is a nightly delay for Picking/Shipped acceptable for BR-04 and SM-02? What sets Delivered (staff today, E-10)? | Q1, G-01 | Lena Varga |
| OPN-02 | Who owns CS-13..CS-17 and Entra staff sign-in changes; must `azure-r1` run the existing .NET Framework 4.8 build unmodified (Windows auth cannot reach on-prem AD from PaaS without further setup)? | Q2, G-02, G-04 | Ahmed Benali |
| OPN-03 | May the portal pilot depend on the Azure test environment? What is the Azure cutover date inside Q2 2027? (cross-track `track-dotnet` → `track-azure`) | Q3, G-03 | Marc Dubois, Ahmed Benali |
| OPN-04 | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? | Q4, G-05 | Ahmed Benali, Julien Moreau |
| OPN-05 | What are "portal launch" and general availability (dates)? Are SM-01..SM-04 measured from pilot or GA? | Q5, G-09 | Lena Varga |
| OPN-06 | OQ-01 identity provider (Entra External ID vs invitations); OQ-02 Dutch in first release; OQ-03 customer admins for all customers: answered before `dotnet-r2`/`dotnet-r3` approval or kept OPEN? | Q6, OQ-01..03 | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) |
| OPN-07 | SM-07 baseline: do `NWFS01` and the SFTP host count as servers past end of support? | G-11 | Ahmed Benali |
| OPN-08 | Real peak concurrency and request profile for the portal (NFR-01, NFR-02 tests). | G-10 | Ahmed Benali |
| OPN-09 | Which tool receives the published backlog (Azure DevOps, GitHub, Jira, ES-39) and which participant prefix applies (ES-28)? | G-13 | Lena Varga |
| OPN-10 | Where does the user→company mapping live without a "second order database" (C-05)? Order Desk DB tables vs the identity provider. | E-17, C-05 | Ahmed Benali |
| OPN-11 | Should the Shipped e-mail (BR-09) use the existing relay or a new service? | BR-09, CS-12 | Ahmed Benali |
| OPN-12 | Cross-track, `track-azure` ← `track-dotnet`: which build (4.8 or net10.0) does `azure-r3` cut over? Tenant/app-registration settings for Entra sign-in. | G-02, G-04 | Ahmed Benali |
| OPN-13 | Informational: BA-03 (out of scope) needs an Order Desk API (ES-36, CS-27); not planned here. | ES-36 | Lena Varga |
| OPN-14 | Who fixes the audit gaps in `usp_Export...` and `usp_Import...` (E-14)? They are Order Desk SQL, not StockPilot (C-03 not violated). | E-14, NFR-08 | Ahmed Benali |
| OPN-15 | Current annual cost of the data centre, Windows/SQL licences and ESU, to show a saving against C-04. | C-02, C-04 | Marc Dubois |
| OPN-16 | CS-12 says order confirmations go through the SMTP relay, but no code in `src/` sends mail (E-05). Which system sends them, and does BR-09 reuse it? | CS-12 | Ahmed Benali |
| OPN-17 | What is the largest 24-month order list of one customer (rows per customer) so that paging and the NFR-02 test are sized? | NFR-02, E-21 | Ahmed Benali |
| OPN-18 | Hosting of the Antwerp-side SFTP/sync after the SQL host disappears (script header: Windows task on NWSQL01) and the exact file contract owner. | E-15, C-03 | Ahmed Benali (with Pieter Janssens as warehouse contact) |
| OPN-19 | The invoice-year rule (see ASM-20) and whether the finance system can write to Azure storage. | CS-11 | Julien Moreau |

### 6.3 Additional conflicts and checks found by this research (beyond G-01..G-14)

| ID | Finding | Sources | Effect |
|---|---|---|---|
| X-01 | Numeric check passes: 410 calls = 35 % of calls → ≈ 1,171 inbound calls/week (derived). SM-02 target 250 is −160 calls/week (−39 % of "where is my order" calls; ≈ 14 % of all inbound calls). Other derived: 4.1 % × 14,000 lines ≈ 574 lines/week; 35 % × 1,900 ≈ 665 portal orders/week; 62 % × 1,900 ≈ 1,178 phone/e-mail orders. No numeric contradiction. | P-01, P-02, P-03, CS-05, SM-01..03 | Use as stated; mark derived figures "derived". |
| X-02 | **Priority tension:** SM-04 (120 → 40 requests) depends on BR-07, which is only Should; SM-02 depends on BR-04 (Must) but BR-04 freshness conflicts with CS-10 (G-01); BR-09 (Could) supports SM-02. | BR-07, SM-04, BR-04, SM-02 | State in PRD; SM measured only once `dotnet-r3` ships BR-07. |
| X-03 | **C-04 vs ES-20..26:** C-04 includes the portal while BA-01 names only Order Desk (G-06); private endpoints, two workspaces/App Insights, connectivity, backup/DR and two environments all drain the EUR 1,500; ES-23 allows only `tst` and `prd` (no separate load/dev environment). | C-04, ES-23, ES-25, ES-26, NFR-06 | MVE 5.1. |
| X-04 | **Identifier lists vs requirement text:** BA-02 list omits NFR-01, NFR-03, NFR-06 although the portal is production traffic (G-06); BA-01 omits NFR-04 although staff sign-in changes on Azure (G-04) and omits NFR-08 although the 7-year audit data migrates; BR-13 is only BA-01 but the `dotnet` modernisation also affects staff. No identifier is missing from the BR/NFR/C/SM lists overall (reconfirmed: BR-01..19, NFR-01..09, C-01..08, SM-01..07 each assigned). | BC §4 | Handled by ASM-06, ASM-04, ASM-15. |
| X-05 | **C-01 and the pilot collide:** the portal pilot is "Q2 2027" (Apr-Jun) and the lease ends 30 Jun 2027 (Wed); pilot customers would hit the platform during the migration quarter. | BC §8, C-01 | OPN-03, ASM-22. |
| X-06 | **BR-01 not met by any current code path** (E-17): no customer scoping, no customer identity. BR-10 channel is client-supplied (E-12). | BR-01, BR-10 | Stories must say "server-side". |
| X-07 | **NFR-08 gaps** in current code: status-change audit has no channel (E-13); Confirmed→Picking via StockPilot export is not audited and Shipped import can duplicate (E-14). | NFR-08 | Enabler stories NET-E14, OPN-14. |
| X-08 | **StockPilot SQL not portable** to Azure SQL Managed Instance (E-19); contradiction between BR-13 ("staff keep working") and C-03 (do not change StockPilot) is resolved only if the file contract is preserved. | C-03, BR-13 | AZ-E5. |
| X-09 | **Time zone drift** `GETDATE`/`DateTime.Now` vs `GETUTCDATE` (E-20) affects price validity (CS-20) after the move. | E-20 | Enabler in both tracks (AZ-E4 config, NET-E1/E14 code). |
| X-10 | **Customer-visible staff identity:** `Details.cshtml` shows `CreatedBy` (Windows account or staff name). | E-17 | Hide in portal story (BR-03). |
| X-11 | **No API** (CS-27) while C-05 forces reuse of Order Desk: either the portal lives in the `Web` project (ASM-16) or an API is added (ES-13 needs a decision record). | CS-27, C-05, ES-13 | OPN-10, ASM-16. |
| X-12 | SM-01..04 are "6 months after portal launch"; with a pilot in Q2 2027 and `dotnet-r3` in H2 2027, no measure can be read before 2028 unless launch is defined (OPN-05). | SM-01..04 | OPN-05. |
| X-13 | `ES-38` (diagram standard) sits in the Azure section but applies to architecture docs (ES-08), not to the product documents; product docs need no diagrams. ES-28/29 are labelled "optional" but ES-39 says they apply in every tool: apply them to every item. | ES-28, ES-29, ES-38, ES-39 | Style. |
| X-14 | The BC status says "Approved for discovery. Not yet approved for build"; release files therefore describe plans, and Git tags stay pending (G-14). | BC header | Wording. |

## 7. Writing-style notes for authors

* **ES-01:** business reader first; short sentences, plain words; spell out each acronym at first use (ESU, RPO, RTO, SFTP, WCAG, IaC, MVE, AVM, MoSCoW, SLO).
* **ES-02:** every requirement, story, decision and plan item ends with `(source: BR-05, CS-10)`. Enablers cite CS/ES.
* **ES-03:** anything not in `knowledge-docs` is `**ASSUMPTION:**` and listed in an assumptions table with an owner; never phrase as requirement.
* **ES-04:** `**OPEN:**` with the person who can answer (stakeholders in BC §5: Lena Varga, Marc Dubois, Ahmed Benali, Sofie Peeters, Julien Moreau, Pieter Janssens).
* **ES-05:** *As a ... I want ... so that ...* then Given/When/Then; a developer who has not read the BC must be able to build from the story text alone (so repeat the key facts: status names, field names, the 24-month window, EUR thresholds).
* **ES-06:** traceability table maps every BR and NFR in scope (BR-01..13, NFR-01..08) to covering stories and lists any not covered; list BA-03 as out of scope (section 1.5).
* **ES-07:** product documents and releases in `docs/product/`, releases in `docs/product/releases/` (folders exist, empty).
* **ES-28/29:** work-item style: tag `nw-workshop` plus participant prefix (OPN-09); each description links its `BR-`/`NFR-` source identifiers.
* **ES-30:** exactly one track tag per epic/feature/story: `track-azure` or `track-dotnet` (`track-power-platform` only appears as out of scope); split any two-track story (section 3.3).
* **ES-31:** release names `azure-r1`.. and `dotnet-r1`..; an item has the track tag plus at most one release tag; unplanned items keep only the track tag. Each `docs/product/releases/<track>-r<n>.md` must contain: its stories, the BR/NFR it covers, what it leaves out, its dependencies on other tracks as **OPEN:** items. A release never waits for another track. Git tag `product/<track>-r<n>` only after product-owner approval: write "pending approval".
* **ES-39:** publishing notes: Azure DevOps work-item tags; GitHub labels plus one milestone per release; Jira labels plus one fix version per release; titles, descriptions and source IDs follow ES-28/29.
* Enabler stories use the same story form; the traceability row shows "no BR/NFR; source: CS-/ES-" (G-13).
* MVEs must be desk or local (ES-27): nothing deployed; IaC validated with `az bicep build`.
* Do not weaken assertions of existing tests (ES-18); do not change pricing behaviour (CS-20).

## 8. Key findings summary (see tables for sources)

Summarised in the return message; full detail in sections 2, 5 and 6.

## 9. Lanes, conflicts, gaps, readiness

* **Lanes dispatched:** none. All evidence (3 knowledge documents, 1 review, 40 source files, 3 SQL scripts) fit one direct read; delegating would have duplicated the reading. One external check (E-19) done with a single web search against Microsoft Learn.
* **Conflicts:** G-01 and X-02..X-12 above. Hard conflicts: G-01/BR-04 vs CS-10; X-08 BR-13/C-03 vs script portability; X-03 C-04 vs ES.
* **Gaps:** E-24 and OPN-01..OPN-19.
* **Planning readiness: ready-with-gaps.** Authors can write BRD, PRD, MVEs, backlog, releases and traceability now with ASSUMPTION/OPEN labels. Nothing blocks authoring; OPN-06 (OQ-01) blocks the build of customer sign-in (not the documents); OPN-02/OPN-03 block precise release sequencing for `azure-r3` and `dotnet-r2`.
