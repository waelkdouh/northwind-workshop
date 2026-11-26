# Backlog: .NET track (`track-dotnet`, BA-02 Ordering and customer self-service)

> **Draft for review — not approved. Business case status: Approved for discovery. Not yet approved for build.**
> Nothing described here has been built, deployed, committed or tagged. (source: ES-27, ES-31)

## 1. Document control and how to read

| Field | Value |
|---|---|
| Title | Backlog for the .NET track: epics, features and stories for BA-02 "Ordering and customer self-service" |
| Version | 0.1 draft |
| Date | 2026-11-25 |
| Owner | Lena Varga, Head of Customer Operations (product owner). The author of this draft is the dispatched Functional Planner agent. |
| Status | Draft for review — not approved. Business case (BC) status: Approved for discovery. Not yet approved for build. |
| Scope | Business area BA-02 (`track-dotnet`) only: BR-01 to BR-12, NFR-02, NFR-04, NFR-05, NFR-07, NFR-08, C-05, SM-01 to SM-04, plus the .NET halves of the needs that span both tracks. BA-01 is in [backlog-azure.md](./backlog-azure.md). BA-03 is out of scope. |
| Sources read | `knowledge-docs/business-case.md` (BC), `current-state.md` (CS), `engineering-standards.md` (ES), `src/` and `database/` (file paths are cited in the stories), the research artifact, the intake review, the delivery plan, [product-requirements.md](./product-requirements.md), [mve-dotnet.md](./mve-dotnet.md) and [backlog-azure.md](./backlog-azure.md). |
| Companion documents | Conventions and ranked index of both tracks: [backlog.md](./backlog.md). Product requirements: [product-requirements.md](./product-requirements.md). Experiment: [mve-dotnet.md](./mve-dotnet.md). Traceability: [traceability.md](./traceability.md). Other track: [backlog-azure.md](./backlog-azure.md). Release files: [dotnet-r1](./releases/dotnet-r1.md), [dotnet-r2](./releases/dotnet-r2.md), [dotnet-r3](./releases/dotnet-r3.md). |
| Revision history | Version 0.1 draft, 2026-11-25: first draft of the backlog. |
| Revision | 0.1 draft, 2026-11-25: Given/When/Then completed for US-NET-033 AC4, US-NET-067 AC3 and US-NET-068 AC4; ASM-01 freshness wording and a criterion added to US-NET-031; OPN-03 pilot-hosting question reworded; ASM and OPN rows aligned to the register wording (ASM-01, OPN-01, OPN-02, OPN-03, OPN-12, OPN-505, OPN-601 and the other rows); BR-07 set to Partly covered in section 8 (OPN-19 and OPN-04 OPEN). |
| Revision | 0.1 draft, 2026-11-25: Corrected release dependency and business-decision wording after independent review. |

**Conventions.** The ID scheme, tag rules, MoSCoW (Must, Should, Could, Won't) and rank rules, the item block and the story rules are held in [backlog.md](./backlog.md). This file applies them. In short: (source: ES-30, ES-31, ES-39)

* Every epic, feature and story carries exactly one track tag, `track-dotnet`. A planned feature and each of its stories also carry exactly one release tag (`dotnet-r1`, `dotnet-r2` or `dotnet-r3`). Epics are containers: they carry the track tag only and list the releases their features land in. Items not yet planned carry only the track tag. No item carries an Azure tag.
* The tag line is written `Tags: nw-workshop, track-dotnet, dotnet-r1`. The participant prefix of ES-28 is **OPEN (OPN-09, owner Lena Varga):** which tool receives the published backlog (Azure DevOps, GitHub or Jira) and which participant prefix applies. (source: ES-28, ES-39)
* `Type: Enabler` is work that other work needs (modernisation, configuration, logging, draft state, tests and the continuous-integration (CI) build, sign-in, the performance proof). `Type: Feature` is work that delivers a business requirement. An enabler that realises no BR or NFR shows `BR/NFR: none` and cites CS, ES or C items (ASM-13). (source: ES-29, ASM-13)
* **Rank** is one whole number per feature, 1 first, unique in this track. Rank order equals release order: every `dotnet-r1` feature ranks before every `dotnet-r2` feature, then `dotnet-r3`, then unplanned. The feature number equals its rank. A story inherits the Rank of its feature. A story's MoSCoW is its own and is never higher than its feature's (ASM-701). Stories are listed in build order. Epic MoSCoW is the highest of its features. Epic rank is the best (lowest) rank of its features. (source: ES-31)
* A story from the Azure track is never needed to finish a .NET story. Where one need spans both tracks, this file holds the .NET half and names the other half as "Paired story (other track)". The acceptance criteria of each half are checked inside this track with a stand-in value or a test double that the criterion names. (source: ES-30, ES-31)
* Nothing is built or deployed from this workshop. The stories describe what a developer builds later. **ASSUMPTION (ASM-602):** the stand-ins used in acceptance criteria are in-memory fakes such as `src/Northwind.OrderDesk.Tests/Fakes/InMemoryOrderDesk.cs`, test authentication handlers, configuration values and fake mail or invoice sources. A local SQL Server container is not assumed. (source: ES-27, ES-18)

Facts every story relies on (repeated in the stories so that a developer who has not read the business case can build from the text):

* Today Order Desk is an ASP.NET MVC 5 application on .NET Framework 4.8 with three projects, `Northwind.OrderDesk.Core`, `Northwind.OrderDesk.Web` and `Northwind.OrderDesk.Tests`, in one solution `src/Northwind.OrderDesk.sln`. All use the old project format. `Web` uses `System.Web`, `Global.asax`, `App_Start` and `packages.config`, so it is a port to ASP.NET Core MVC and not a retarget. The target is `net10.0` with SDK-style project files. (source: CS-01, CS-02, ES-13, ES-14, ES-19, `src/Northwind.OrderDesk.Web/Northwind.OrderDesk.Web.csproj`)
* Order statuses are Received (0), Confirmed (1), Picking (2), Shipped (3), Delivered (4) and Cancelled (9). Allowed moves: Received to Confirmed or Cancelled; Confirmed to Picking or Cancelled; Picking to Shipped; Shipped to Delivered; nothing else. (source: BR-04, `src/Northwind.OrderDesk.Core/Domain/OrderStatus.cs`, `OrderStatusRules.cs`)
* The order channel values are Phone (0), Email (1), OrderForm (2) and Portal (3). (source: BR-10, `src/Northwind.OrderDesk.Core/Domain/OrderChannel.cs`)
* The order list shows the last 24 months (setting `OrderHistoryMonths` = 24). (source: BR-02, `src/Northwind.OrderDesk.Web/Web.config`)
* Pricing (do not change): a negotiated price replaces the list price; volume discount per line is 5 % from 50 units and 8 % from 100 units unless the agreement excludes the product (`ExcludeFromVolumeDiscount`); a Gold customer gets 2 % off the order when the lines subtotal is EUR 1,000 or more; amounts are rounded to 2 decimals, half away from zero. (source: CS-20, BR-12, `src/Northwind.OrderDesk.Core/Pricing/PricingService.cs`)
* There is no customer scoping today: `Orders/Index?customerId=` and `Orders/Details/{id}` return any customer's data to any signed-in Windows user, and `CreatedBy` (the staff identity) is shown on the order detail page. (source: BR-01, `src/Northwind.OrderDesk.Web/Controllers/OrdersController.cs`, `Views/Orders/Details.cshtml`)

Dates are indicative (ASM-19). Release status is "planned, not approved". The Git-tag note is in each release file. (source: ES-31, ASM-14)

## 2. Pairing table (needs that span both tracks)

Nine needs span both tracks. This table mirrors the pairing table in [backlog-azure.md](./backlog-azure.md) (section 2): the same keys, the same needs, the same Azure story IDs and the same OPEN items, with this track's story IDs added. The split is an assumption (ASM-02, ASM-04, ASM-05; owner Ahmed Benali, and Julien Moreau for invoices and e-mail). The link is recorded as an OPEN item, not as a condition: neither half needs the other to be finished. (source: ES-30, ES-31)

| Key | Need | Paired story (other track): Azure story IDs | `.NET` stories (this file) | OPEN item that records the link |
|---|---|---|---|---|
| PAIR-01 | Staff and customer sign-in (NFR-04) | US-AZ-016, US-AZ-017, US-AZ-054, US-AZ-069 (unplanned) | Staff: US-NET-019, US-NET-020, US-NET-021 (EP-NET-06). Customer: US-NET-023, US-NET-025, US-NET-026, US-NET-027 to US-NET-031 (EP-NET-07), US-NET-072 (unplanned) | OPN-02, OPN-12 (staff); OPN-06, OPN-201 (customer) |
| PAIR-02 | Secrets and database access (NFR-05, CS-13) | US-AZ-014, US-AZ-052, US-AZ-053 | US-NET-010, US-NET-011, US-NET-012 (EP-NET-02) | OPN-02 |
| PAIR-03 | Logging (CS-15, ES-26) | US-AZ-018, US-AZ-019, US-AZ-055 | US-NET-013, US-NET-014, US-NET-015 (EP-NET-03) | OPN-02 |
| PAIR-04 | Invoice PDFs (CS-14, BR-07) | US-AZ-040, US-AZ-041, US-AZ-042, US-AZ-043 | US-NET-059, US-NET-060, US-NET-061, US-NET-062 (EP-NET-10) | OPN-04, OPN-19 |
| PAIR-05 | E-mail (CS-12, BR-09) | US-AZ-070 (unplanned) | US-NET-067, US-NET-068, US-NET-069 (EP-NET-13) | OPN-04, OPN-11, OPN-16 |
| PAIR-06 | Build versus deploy (CS-19) | US-AZ-024, US-AZ-025 | US-NET-005, US-NET-006 (EP-NET-05) | OPN-506 |
| PAIR-07 | Draft and session state (CS-16) | US-AZ-012 | US-NET-016, US-NET-017, US-NET-018 (EP-NET-04) | OPN-02 |
| PAIR-08 | Audit retention (NFR-08) | US-AZ-046, US-AZ-058 | US-NET-048, US-NET-049, US-NET-050 (EP-NET-14) | OPN-14 |
| PAIR-09 | StockPilot SQL (CS-10) | US-AZ-034 to US-AZ-039, US-AZ-063 | None for Order Desk code. The audit-gap fix in the Order Desk SQL scripts has no owner yet; if the owner is this track, US-NET-075 and US-NET-076 (unplanned) | OPN-14, OPN-18 |

(source: ES-30, CS-10, CS-12, CS-13, CS-14, CS-15, CS-16, CS-19, NFR-04, NFR-05, NFR-08, BR-07, BR-09)

Note on OPN-506 and OPN-201: both IDs are written in the Azure backlog and are reused here unchanged (their text is copied into section 7). This file answers OPN-506 only with a stand-in artefact name (US-NET-006, ASM-603), and OPN-201 only by leaving the provider-specific work unplanned (FT-NET-29). (source: CS-19, OQ-01)

## 3. Ranked epic list

Order: best feature rank first. The epic spine is fixed. Epics carry the track tag only; the releases are those of their features. (source: ES-30, ES-31)

| Rank | Epic | Title | Type | MoSCoW | Features | Releases of its features |
|---|---|---|---|---|---|---|
| 1 | EP-NET-01 | Modernise Order Desk to .NET 10 | Enabler | Must | FT-NET-01, FT-NET-04, FT-NET-09 | `dotnet-r1` |
| 2 | EP-NET-05 | Tests and CI build | Enabler | Must | FT-NET-02, FT-NET-03 | `dotnet-r1` |
| 5 | EP-NET-02 | Configuration and secrets | Enabler | Must | FT-NET-05 | `dotnet-r1` |
| 6 | EP-NET-03 | Logging | Enabler | Must | FT-NET-06 | `dotnet-r1` |
| 7 | EP-NET-04 | Draft-order state | Enabler | Must | FT-NET-07 | `dotnet-r1` |
| 8 | EP-NET-06 | Staff sign-in with Entra ID | Enabler | Must | FT-NET-08 | `dotnet-r1` |
| 10 | EP-NET-07 | Customer identity and company scoping | Feature | Must | FT-NET-10, FT-NET-11, FT-NET-12, FT-NET-29 | `dotnet-r2`; unplanned (provider-specific configuration) |
| 13 | EP-NET-08 | Orders: list, detail and status | Feature | Must | FT-NET-13, FT-NET-14, FT-NET-15 | `dotnet-r2` |
| 16 | EP-NET-09 | Reorder and submit | Feature | Must | FT-NET-16, FT-NET-17, FT-NET-18, FT-NET-19 | `dotnet-r2` |
| 20 | EP-NET-14 | Audit and measures | Feature | Must | FT-NET-20, FT-NET-28, FT-NET-31 | `dotnet-r2` (audit), `dotnet-r3` (measures), unplanned (StockPilot SQL audit gaps) |
| 21 | EP-NET-12 | Language and accessibility | Feature | Must | FT-NET-21, FT-NET-22, FT-NET-30 | `dotnet-r2` (French, English, WCAG), unplanned (Dutch) |
| 23 | EP-NET-15 | Performance proof | Enabler | Must | FT-NET-23 | `dotnet-r2` |
| 24 | EP-NET-10 | Invoices | Feature | Should | FT-NET-24, FT-NET-25 | `dotnet-r3` |
| 26 | EP-NET-11 | Customer administration | Feature | Should | FT-NET-26 | `dotnet-r3` |
| 27 | EP-NET-13 | Shipped e-mail | Feature | Could | FT-NET-27 | `dotnet-r3` |

Feature index in rank order (1 = first):

| Rank | Feature | Title | Epic | Type | MoSCoW | Release |
|---|---|---|---|---|---|---|
| 1 | FT-NET-01 | Core on `net10.0` in one solution | EP-NET-01 | Enabler | Must | `dotnet-r1` |
| 2 | FT-NET-02 | Existing tests keep their assertions | EP-NET-05 | Enabler | Must | `dotnet-r1` |
| 3 | FT-NET-03 | Continuous-integration build and test | EP-NET-05 | Enabler | Must | `dotnet-r1` |
| 4 | FT-NET-04 | Port `Web` to ASP.NET Core MVC in place | EP-NET-01 | Enabler | Must | `dotnet-r1` |
| 5 | FT-NET-05 | Configuration without `ConfigurationManager` | EP-NET-02 | Enabler | Must | `dotnet-r1` |
| 6 | FT-NET-06 | Logging through `ILogger<T>` | EP-NET-03 | Enabler | Must | `dotnet-r1` |
| 7 | FT-NET-07 | Draft order without in-process session | EP-NET-04 | Enabler | Must | `dotnet-r1` |
| 8 | FT-NET-08 | Staff sign-in with Microsoft Entra ID | EP-NET-06 | Enabler | Must | `dotnet-r1` |
| 9 | FT-NET-09 | One explicit business clock | EP-NET-01 | Enabler | Should | `dotnet-r1` |
| 10 | FT-NET-10 | Portal foundations and the identity decision record | EP-NET-07 | Enabler | Must | `dotnet-r2` |
| 11 | FT-NET-11 | Customer sign-in, provider-neutral | EP-NET-07 | Feature | Must | `dotnet-r2` |
| 12 | FT-NET-12 | Company scoping on the server | EP-NET-07 | Feature | Must | `dotnet-r2` |
| 13 | FT-NET-13 | Order list, last 24 months | EP-NET-08 | Feature | Must | `dotnet-r2` |
| 14 | FT-NET-14 | Order detail | EP-NET-08 | Feature | Must | `dotnet-r2` |
| 15 | FT-NET-15 | Order status | EP-NET-08 | Feature | Must | `dotnet-r2` |
| 16 | FT-NET-16 | Reorder by copying an order | EP-NET-09 | Feature | Must | `dotnet-r2` |
| 17 | FT-NET-17 | Negotiated prices in the draft | EP-NET-09 | Feature | Must | `dotnet-r2` |
| 18 | FT-NET-18 | Submit a portal order | EP-NET-09 | Feature | Must | `dotnet-r2` |
| 19 | FT-NET-19 | Staff see the order channel | EP-NET-09 | Feature | Must | `dotnet-r2` |
| 20 | FT-NET-20 | Audit coverage for every order change | EP-NET-14 | Feature | Must | `dotnet-r2` |
| 21 | FT-NET-21 | French and English | EP-NET-12 | Feature | Should | `dotnet-r2` |
| 22 | FT-NET-22 | WCAG 2.2 level AA | EP-NET-12 | Feature | Must | `dotnet-r2` |
| 23 | FT-NET-23 | Response-time proof for the order list and detail | EP-NET-15 | Enabler | Must | `dotnet-r2` |
| 24 | FT-NET-24 | Invoice source and year rule | EP-NET-10 | Enabler | Should | `dotnet-r3` |
| 25 | FT-NET-25 | Invoice download | EP-NET-10 | Feature | Should | `dotnet-r3` |
| 26 | FT-NET-26 | Customer administration | EP-NET-11 | Feature | Should | `dotnet-r3` |
| 27 | FT-NET-27 | E-mail when an order is Shipped | EP-NET-13 | Feature | Could | `dotnet-r3` |
| 28 | FT-NET-28 | Success-measure figures from the portal | EP-NET-14 | Feature | Should | `dotnet-r3` |
| 29 | FT-NET-29 | Provider-specific identity configuration | EP-NET-07 | Enabler | Must | unplanned |
| 30 | FT-NET-30 | Dutch language | EP-NET-12 | Feature | Should | unplanned |
| 31 | FT-NET-31 | Audit gaps in the StockPilot SQL scripts | EP-NET-14 | Feature | Must | unplanned |

(source: ES-30, ES-31, BC section 3.1, ASM-23)

## 4. Epics, features and stories

### EP-NET-01 — Modernise Order Desk to .NET 10

Tags: nw-workshop, track-dotnet  
Type: Enabler  
MoSCoW: Must  
Rank: 1 (best feature rank, FT-NET-01)  
Parent: none  
Source: BR/NFR: none; CS-01, CS-02, ES-12, ES-13, ES-14, ES-19  
Release: features land in `dotnet-r1` (an epic carries the track tag only)  

Move Order Desk from .NET Framework 4.8 to `net10.0` in place, with the same three projects, the same namespaces and the same behaviour. Every portal story needs this first. It adds no new business requirement. (source: CS-01, CS-02, ES-13, ES-14, ES-19)

#### FT-NET-01 — Core on `net10.0` in one solution

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 1  
Parent: EP-NET-01  
Source: BR/NFR: none; CS-02, ES-12, ES-13, ES-14, ES-19  
Release: dotnet-r1  

##### US-NET-001 — Convert `Northwind.OrderDesk.Core` to an SDK-style project on `net10.0`

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 1 (from FT-NET-01)  
Parent: FT-NET-01  
Source: BR/NFR: none; CS-01, CS-02, ES-14, ES-19  
Release: dotnet-r1  

As a .NET developer, I want `Core` (domain, pricing and data access) to be an SDK-style project that targets `net10.0` with the same namespaces, folders and behaviour, so that every later story builds on the current long-term support release of .NET. (source: ES-14, ES-19)

Acceptance criteria:

* AC1. Given `src/Northwind.OrderDesk.Core/Northwind.OrderDesk.Core.csproj` is today a non-SDK file (`ToolsVersion 15.0`, `TargetFrameworkVersion v4.8`, one `<Compile Include>` per file), when it is converted, then it is SDK-style with `<TargetFramework>net10.0</TargetFramework>`, it has no `<Compile Include>` for source files, and the root namespace `Northwind.OrderDesk.Core` and the folders Data, Domain, Invoices, Logging, Pricing and Services are unchanged. (source: CS-02, ES-14, ES-19)
* AC2. Given the numeric values that the database and the StockPilot scripts rely on, when a new test `EnumValueGuardTests` runs, then it asserts OrderStatus Received=0, Confirmed=1, Picking=2, Shipped=3, Delivered=4, Cancelled=9 and OrderChannel Phone=0, Email=1, OrderForm=2, Portal=3, and it passes. (source: BR-04, BR-10, `src/Northwind.OrderDesk.Core/Domain/OrderStatus.cs`, `OrderChannel.cs`)
* AC3. Given the files `Domain/OrderStatusRules.cs`, `Pricing/PricingService.cs` and `Services/OrderService.cs`, when the conversion is reviewed as a diff, then these files show no change except where the compiler requires one, and no pricing constant (50 units, 5 %, 100 units, 8 %, EUR 1,000, 2 %) changes. (source: CS-20, ES-19)
* AC4. Given `Core` still uses `System.Configuration` and the Windows Event Log until stories US-NET-010 and US-NET-013 are done, when `dotnet build src/Northwind.OrderDesk.Core` runs, then it builds with zero errors by referencing, temporarily, the packages that supply those types, and the diff lists each temporary package so it can be removed. This criterion is the failure case: a build that needs those stories first is not accepted. (source: CS-15, CS-17, ES-15, ES-16)

##### US-NET-002 — Keep one solution and the three projects

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 1 (from FT-NET-01)  
Parent: FT-NET-01  
Source: BR/NFR: none; ES-12, ES-13, ES-19  
Release: dotnet-r1  

As a .NET developer, I want the work to stay in the existing solution `src/Northwind.OrderDesk.sln` with exactly the projects `Core`, `Web` and `Tests`, so that the team does not carry one project per class or feature. (source: ES-12, ES-13)

Acceptance criteria:

* AC1. Given the solution file `src/Northwind.OrderDesk.sln` lists three projects today, when modernisation is finished, then the same file path lists exactly the same three projects, and no project is added for a class, a feature or a plugin. (source: ES-12, ES-13)
* AC2. Given a change proposes a fourth project (for example an API project for the portal), when the change is reviewed, then it is refused unless a decision record under `docs/architecture/` explains why. A review check counts the projects in the solution file: 3 without such a record. (source: ES-13)
* AC3. Given a type moves or is renamed, when the change is reviewed, then namespaces and domain types keep their names unless a decision record explains the change. (source: ES-19)

#### FT-NET-04 — Port `Web` to ASP.NET Core MVC in place

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 4  
Parent: EP-NET-01  
Source: BR/NFR: none; CS-01, CS-02, ES-13, ES-14, ES-19  
Release: dotnet-r1  

##### US-NET-007 — Host `Web` on ASP.NET Core with the same URLs

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 4 (from FT-NET-04)  
Parent: FT-NET-04  
Source: BR/NFR: none; CS-01, CS-02, ES-14  
Release: dotnet-r1  

As a .NET developer, I want the `Web` project to start as an ASP.NET Core application that serves the URL pattern `{controller}/{action}/{id}` with the default Home/Index, so that staff keep their bookmarks and later stories add pages to a supported framework. (source: CS-02, ES-14, `src/Northwind.OrderDesk.Web/App_Start/RouteConfig.cs`)

Acceptance criteria:

* AC1. Given the route `{controller}/{action}/{id}` with defaults controller `Home` and action `Index`, when the application is started in an in-process test host with the fake order store `InMemoryOrderDesk` (customers 100 and 200), then a GET of `/` returns the Home page and a GET of `/Orders/Index?customerId=100` reaches the Orders list action. (source: CS-02, ASM-602)
* AC2. Given `Northwind.OrderDesk.Web.csproj` is today non-SDK with `packages.config` (Mvc 5.2.9, Razor 3.2.9, WebPages 3.2.9, Web.Infrastructure 2.0.0), when it is ported, then it is SDK-style on `net10.0`, and `packages.config`, `Global.asax`, `App_Start` and every `System.Web` reference are gone: a search of `src/` for `System.Web` finds no match. (source: CS-02, `src/Northwind.OrderDesk.Web/packages.config`)
* AC3. Given a request for a path that does not exist (for example `/Nope/Nope`), when the host handles it, then it returns HTTP 404 and an error page that shows no stack trace. (source: CS-02)

##### US-NET-008 — Port the controllers and views and replace `ServiceFactory` with dependency injection

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 4 (from FT-NET-04)  
Parent: FT-NET-04  
Source: BR/NFR: none; CS-01, CS-02, CS-20, ES-19  
Release: dotnet-r1  

As a .NET developer, I want `HomeController` (Index, FindCustomer) and `OrdersController` (Index, Details, Copy, Draft, ChangeStatus, Invoice) and their views ported to ASP.NET Core MVC with the same behaviour, and the static `ServiceFactory` replaced by the built-in dependency injection, so that the staff screens work as before and the services can be replaced by test doubles. (source: CS-02, ES-19, `src/Northwind.OrderDesk.Web/Infrastructure/ServiceFactory.cs`)

Acceptance criteria:

* AC1. Given the staff flow today (open a customer's orders, open an order, copy an order to a draft, edit quantities, submit, change the status), when each action runs against `InMemoryOrderDesk`, then the inputs, redirects and messages are the same as today: Copy redirects to Draft; a successful Draft submit redirects to Details with the message "Order <number> was created."; ChangeStatus redirects to Details. (source: CS-02, `src/Northwind.OrderDesk.Web/Controllers/OrdersController.cs`)
* AC2. Given the controllers have no tests today, when the port is done, then at least one controller test exists for each of the 9 actions, and Details with an id that does not exist returns HTTP 404. (source: CS-18, ES-18)
* AC3. Given an order that is not Delivered, or that has an empty `InvoiceNumber`, when the Invoice action is called, then it returns HTTP 404, as today. (source: CS-14, `OrdersController.cs`)
* AC4. Given `ServiceFactory` is removed, when the application starts, then `OrderService`, `PricingService`, the order store and the invoice store are created through constructor injection, and a test replaces the store with `InMemoryOrderDesk`. (source: ES-19, ASM-602)

##### US-NET-009 — Keep anti-forgery checks, the sign-in default and the error page

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 4 (from FT-NET-04)  
Parent: FT-NET-04  
Source: BR/NFR: none; CS-02, CS-04, ES-19  
Release: dotnet-r1  

As a .NET developer, I want every POST action to check an anti-forgery token, every page to require a signed-in user, and unhandled errors to show a generic error page, as `FilterConfig` and `Web.config` do today, so that the port does not remove a protection. (source: CS-02, `src/Northwind.OrderDesk.Web/App_Start/FilterConfig.cs`, `Web.config`)

Acceptance criteria:

* AC1. Given the POST actions FindCustomer, Copy, Draft and ChangeStatus carry `[ValidateAntiForgeryToken]` today, when a POST arrives without a valid token, then the response is HTTP 400 and nothing is changed. (source: CS-02)
* AC2. Given today's `AuthorizeAttribute` and `<deny users="?"/>`, when an anonymous request (no signed-in user, simulated with a test authentication handler that signs nobody in) asks for `/Orders/Index?customerId=100`, then the user is not served the page and is challenged to sign in. (source: CS-04, ASM-602)
* AC3. Given an unhandled exception in an action (a test action that throws), when the host handles it, then the response is HTTP 500 with the view `Views/Shared/Error.cshtml` and no stack trace in the body. (source: CS-02)

#### FT-NET-09 — One explicit business clock

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Should  
Rank: 9  
Parent: EP-NET-01  
Source: BR/NFR: none; CS-20, ES-19  
Release: dotnet-r1  

##### US-NET-022 — Set the order date from one clock in the business time zone

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Should  
Rank: 9 (from FT-NET-09)  
Parent: FT-NET-09  
Source: BR/NFR: none; CS-20, ES-19; code: `src/Northwind.OrderDesk.Core/Services/OrderService.cs`  
Release: dotnet-r1  

As a .NET developer, I want `OrderService` to set `OrderDate` from one clock that returns Central European Time, so that an order placed near midnight keeps the right date when the host runs in Coordinated Universal Time (UTC). (source: `OrderService.cs`, ASM-601)

Acceptance criteria:

* AC1. Given `OrderService` has a constructor that takes a `Func<DateTime>` clock and another that defaults to `DateTime.Now` (the local time of the host), when the application registers the service, then it passes a clock that returns the time in the business time zone `Europe/Paris` (setting `BusinessTimeZoneId`, a stand-in value, ASM-601). (source: `OrderService.cs`, ASM-601)
* AC2. Given a fake time provider fixed at 2027-01-15 23:30 UTC, when an order is submitted through `InMemoryOrderDesk`, then `OrderDate` is 2027-01-16 00:30, not 2027-01-15 23:30. (source: ASM-601, ASM-602)
* AC3. Given the 15 `PricingServiceTests`, when they run after this change, then all pass with unchanged assertions, because `PricingService.cs` is not edited. (source: CS-20, ES-18)
* AC4. Given the price-agreement validity check uses the database function `GETDATE()` in `SqlOrderDeskStore.cs` and the audit rows use `GETUTCDATE()`, when this story is accepted, then neither is changed here, and the question of which "today" the validity check should use is recorded as **OPEN (OPN-601, owner Ahmed Benali):** does the price-agreement validity date stay on database time or does the application supply it, and who changes it? See also OPN-505 (track-azure, same question; OPN-701 asks whether to merge them). (source: CS-20, `SqlOrderDeskStore.cs`)

### EP-NET-05 — Tests and CI build

Tags: nw-workshop, track-dotnet  
Type: Enabler  
MoSCoW: Must  
Rank: 2 (best feature rank, FT-NET-02)  
Parent: none  
Source: BR/NFR: none; CS-18, CS-19, CS-20, ES-18  
Release: features land in `dotnet-r1` (an epic carries the track tag only)  

The 28 existing tests keep every assertion, run with one command on three operating systems, and a build runs them automatically. Deployment is not here: it is in the Azure track. (source: CS-18, CS-19, CS-20, ES-18)

#### FT-NET-02 — Existing tests keep their assertions

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 2  
Parent: EP-NET-05  
Source: BR/NFR: none; CS-18, CS-20, ES-18  
Release: dotnet-r1  

##### US-NET-003 — Move `Tests` to `net10.0` and keep all 28 tests with unchanged assertions

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 2 (from FT-NET-02)  
Parent: FT-NET-02  
Source: BR/NFR: none; CS-18, CS-20, ES-18  
Release: dotnet-r1  

As a .NET developer, I want the `Tests` project to be SDK-style on `net10.0` with the MSTest framework from a package, so that `dotnet test src/Northwind.OrderDesk.sln` runs all 28 tests on Windows, macOS and Linux without Visual Studio. (source: CS-18, ES-18)

Acceptance criteria:

* AC1. Given `Northwind.OrderDesk.Tests.csproj` references `Microsoft.VisualStudio.QualityTools.UnitTestFramework 10.1.0.0` through `$(VsInstallRoot)\Common7\IDE\PublicAssemblies`, so the tests run only inside Visual Studio, when the project is converted, then `dotnet test src/Northwind.OrderDesk.sln` runs the 28 `[TestMethod]` tests (OrderServiceTests 9, OrderStatusRulesTests 4, PricingServiceTests 15) and all 28 pass, with no reference to a Visual Studio folder. (source: CS-18, ES-18)
* AC2. Given the 5 `[ExpectedException]` uses, when they are adapted to the new framework, then each still asserts the same exception type for the same input, so no assertion is weakened (for example an exact value check is not changed to a range). (source: ES-18, CS-20)
* AC3. Given the baseline is 28 tests, when a diff of `src/Northwind.OrderDesk.Tests` is reviewed, then only attributes, using-lines and framework calls changed, the test count is 28 or more, and a count below 28, a deleted assertion or a loosened one fails the story. (source: ES-18)
* AC4. Given the tests use the fakes `InMemoryOrderDesk` and `RecordingLogger`, when they run on a machine without `D:\` paths or Windows-only services, then they pass, because no test needs a database, a file share or the Event Log. (source: ES-18, `src/Northwind.OrderDesk.Tests/Fakes/`)

##### US-NET-004 — Pin the pricing rules with a guard test

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 2 (from FT-NET-02)  
Parent: FT-NET-02  
Source: BR/NFR: none; CS-20, ES-18  
Release: dotnet-r1  

As the product owner, I want a test class that states the pricing figures in one place and fails if any of them changes, so that the move to `net10.0` cannot change what a customer pays. (source: CS-20)

Acceptance criteria:

* AC1. Given a product with list price EUR 10.00 and no price agreement, when quantities 49, 50, 99 and 100 are priced, then the volume discount is 0 %, 5 %, 5 % and 8 % (EUR 490.00, EUR 475.00, EUR 940.50 and EUR 920.00 line totals). (source: CS-20, `PricingService.cs`)
* AC2. Given a negotiated price of EUR 8.50 for the product, when 60 units are priced, then the unit price is EUR 8.50, the discount is 5 % and the line total is EUR 484.50 (60 x 8.50 x 0.95, derived); and when the agreement has `ExcludeFromVolumeDiscount` set and 100 units are priced at a negotiated EUR 12.00, then the discount is 0 % and the line total is EUR 1,200.00. (source: CS-20, BR-12)
* AC3. Given a Gold customer, when the lines subtotal is EUR 999.99, then there is no order discount, and when it is EUR 1,000.00, then the order discount is 2 % (EUR 1,200.00 becomes EUR 1,176.00); a Standard customer with EUR 1,200.00 gets no order discount. (source: CS-20)
* AC4. Given an amount that ends in exactly half a cent (for example a line total of 0.125), when it is rounded, then it becomes 0.13 (half away from zero). (source: CS-20, `PricingService.cs`)

#### FT-NET-03 — Continuous-integration build and test

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 3  
Parent: EP-NET-05  
Source: BR/NFR: none; CS-18, CS-19, ES-18  
Release: dotnet-r1  

##### US-NET-005 — Add a build that restores, builds and tests on every change

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 3 (from FT-NET-03)  
Parent: FT-NET-03  
Source: BR/NFR: none; CS-19, ES-18  
Release: dotnet-r1  
Paired story (other track): PAIR-06, the Azure need is "deploy pipeline and infrastructure as code" (US-AZ-024, US-AZ-025). The link is OPN-506. This story is a build only and does not need the pipeline.  

As a .NET developer, I want an automated build that builds the solution and runs all tests on Windows, macOS and Linux on every change, so that nobody publishes from Visual Studio to a file share without the tests passing. (source: CS-19, ES-18)

Acceptance criteria:

* AC1. Given there is no automated build today, when the build definition is written (a file for the team's CI tool; **OPEN (OPN-602, owner Ahmed Benali):** which CI tool and which definition syntax does the team use?), then it runs `dotnet build src/Northwind.OrderDesk.sln -c Release` and `dotnet test src/Northwind.OrderDesk.sln -c Release --no-build` on three runner types, Windows, macOS and Linux. Run locally, the two commands finish with exit code 0 on the developer's machine, which is the stand-in for the runners. (source: CS-19, ES-18, ASM-603)
* AC2. Given a test that fails on purpose (a scratch branch that changes one pricing assertion), when the two commands run, then the second returns a non-zero exit code and the build is marked failed. This is the failure case. (source: ES-18, CS-20)
* AC3. Given the build definition is reviewed, when its text is searched, then it holds no password, key or token value and no deploy step: it builds and tests only. Deployment is in the Azure track. (source: NFR-05, CS-19, ASM-603)

##### US-NET-006 — Publish the web build output as one named artefact, without deploying

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 3 (from FT-NET-03)  
Parent: FT-NET-03  
Source: BR/NFR: none; CS-19  
Release: dotnet-r1  
Paired story (other track): PAIR-06 (see US-NET-005). The Azure deploy pipeline will pick up this artefact. The link is OPN-506.  

As a .NET developer, I want the build to produce the `Web` output as one artefact with a fixed name, so that a deploy pipeline can take it without a developer copying files by hand. (source: CS-19)

Acceptance criteria:

* AC1. Given the ported `Web` project, when `dotnet publish src/Northwind.OrderDesk.Web -c Release -o <folder>` runs, then the folder holds the application and its settings file, and the build definition stores the folder as an artefact named `orderdesk-web` (a stand-in name until the Azure track answers OPN-506). (source: CS-19, ASM-603)
* AC2. Given the artefact folder, when it is searched for secrets, then no connection string with a password, no key and no token is found. (source: NFR-05, ES-17)
* AC3. Given the build definition, when it runs, then it never calls a deployment service and never needs an Azure credential. This is the boundary: the story is finished when the artefact exists, even if no pipeline can take it yet. (source: CS-19, ASM-603)

### EP-NET-02 — Configuration and secrets

Tags: nw-workshop, track-dotnet  
Type: Enabler  
MoSCoW: Must  
Rank: 5 (best feature rank, FT-NET-05)  
Parent: none  
Source: BR/NFR: NFR-05; CS-13, CS-14, CS-17, ES-15, ES-17  
Release: features land in `dotnet-r1` (an epic carries the track tag only)  

Settings come from `Microsoft.Extensions.Configuration` and typed options. No secret is in a file. The database is reached without a password in the code base. The values themselves are supplied by whoever runs the application; in the Azure track that is a managed identity and Key Vault. (source: CS-13, CS-17, ES-15, ES-17, NFR-05)

#### FT-NET-05 — Configuration without `ConfigurationManager`

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 5  
Parent: EP-NET-02  
Source: BR/NFR: NFR-05; CS-13, CS-14, CS-17, ES-15, ES-17  
Release: dotnet-r1  

##### US-NET-010 — Read settings through the options pattern

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 5 (from FT-NET-05)  
Parent: FT-NET-05  
Source: BR/NFR: NFR-05; CS-14, CS-17, ES-15  
Release: dotnet-r1  
Paired story (other track): PAIR-02, the Azure need is "Key Vault, managed identity, private endpoint" (US-AZ-014, US-AZ-052, US-AZ-053). The link is OPN-02. This story takes its values from a configuration source and a test double, and does not need the Azure resources.  

As a .NET developer, I want every setting read through `Microsoft.Extensions.Configuration` into typed options classes, so that the same code runs with different values in each environment and no code calls `ConfigurationManager`. (source: CS-17, ES-15)

Acceptance criteria:

* AC1. Given `ConfigurationManager.AppSettings` is used today in the `SqlOrderDeskStore` constructor, the default `InvoiceStore` constructor and `OrdersController.Index` (for `OrderHistoryMonths`), when they are changed, then each receives a typed options object through its constructor, and a search of `src/` for `ConfigurationManager` and `System.Configuration` finds no match (the temporary package of US-NET-001 AC4 for `System.Configuration` is removed). (source: CS-17, ES-15, `src/Northwind.OrderDesk.Core/Data/SqlOrderDeskStore.cs`, `Invoices/InvoiceStore.cs`)
* AC2. Given the settings `OrderHistoryMonths` (24), `InvoiceSharePath`, `SmtpHost` (`smtp.northwind.local`), `SmtpPort` (25) and `OrderConfirmationFrom` (`orderdesk@northwind.example`) sit in `Web.config` today, when they move to `appsettings.json`, then they keep their names and values for local development, and an environment variable of the same name overrides the file value (the stand-in for a value that the Azure track supplies). (source: CS-14, CS-17, `src/Northwind.OrderDesk.Web/Web.config`)
* AC3. Given a test supplies `OrderHistoryMonths=24` through an in-memory configuration source, when the options are read, then `OrderHistoryMonths` is 24; given the value is missing or is "abc", when the application starts, then start-up fails with a message that names `OrderHistoryMonths` and no stack trace is shown to a user. This is the failure case. (source: ES-15, BR-02)
* AC4. Given the invoice path is empty, when `InvoiceStore` is created, then it fails with a message that names the setting `InvoiceSharePath`, as it does today with `ConfigurationErrorsException`. (source: CS-14, `Invoices/InvoiceStore.cs`)

##### US-NET-011 — Connect to the database without a password in any file

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 5 (from FT-NET-05)  
Parent: FT-NET-05  
Source: BR/NFR: NFR-05; CS-13, ES-17  
Release: dotnet-r1  
Paired story (other track): PAIR-02 (see US-NET-010). The Azure half gives the web app a managed identity (US-AZ-014, US-AZ-053). This story proves the code path with a fake access-token provider.  

As a .NET developer, I want the database connection to take its connection string from configuration with no credentials in it, and to accept a Microsoft Entra access token, so that the application can reach the database in Azure without a password and no longer needs `Integrated Security=SSPI`. (source: NFR-05, CS-13, ES-17)

Acceptance criteria:

* AC1. Given the connection string today is `Data Source=NWSQL01;Initial Catalog=NorthwindOrders;Integrated Security=SSPI;Application Name=OrderDesk` in `Web.config`, when it moves to the setting `ConnectionStrings:OrderDesk`, then the committed default contains no `Password`, no `Pwd` and no `Integrated Security=SSPI`, and the real value is supplied by user secrets or an environment variable on a developer machine. (source: CS-13, ES-17, `Web.config`)
* AC2. Given an interface for an access-token provider and a fake provider that returns the text `test-token`, when the store creates a connection (the connection object is created and not opened, so no database is needed), then the connection's `AccessToken` is `test-token` and the connection string still has no password. (source: NFR-05, ASM-602, ASM-618)
* AC3. Given the fake provider throws an error, when a page needs the database, then the user sees the generic error page (HTTP 500), the error log holds the exception type and message, and neither the token nor the connection string appears in the log. This is the failure case. (source: NFR-05, ES-16)
* AC4. Given no connection string is supplied, when the application starts, then start-up fails with a message that names `ConnectionStrings:OrderDesk`. (source: ES-15)

##### US-NET-012 — Add a check that no secret is committed

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 5 (from FT-NET-05)  
Parent: FT-NET-05  
Source: BR/NFR: NFR-05; ES-17  
Release: dotnet-r1  
Paired story (other track): PAIR-02 (see US-NET-010). The Azure half is the secret store and the managed identity (US-AZ-014, US-AZ-052, US-AZ-053). The link is OPN-02. This story scans repository files and does not need the Azure resources.  

As the IT Manager, I want an automated check that no password, key or token value is in the repository files, so that NFR-05 stays true after every change. (source: NFR-05, ES-17)

Acceptance criteria:

* AC1. Given the files `*.json`, `*.config`, `*.csproj`, `*.cs` and `*.yml` under `src/` and the build definition, when the check runs, then it finds none of the patterns `Password=`, `Pwd=`, `AccountKey=` and `SharedAccessKey=`, and the check passes. (source: NFR-05, ES-17)
* AC2. Given a scratch file that contains `Password=abc123`, when the check runs, then it fails and names the file. This is the failure case. (source: NFR-05)
* AC3. Given the check is part of `dotnet test src/Northwind.OrderDesk.sln`, when the tests run, then the check runs with them and needs no network. (source: ES-18)

### EP-NET-03 — Logging

Tags: nw-workshop, track-dotnet  
Type: Enabler  
MoSCoW: Must  
Rank: 6 (best feature rank, FT-NET-06)  
Parent: none  
Source: BR/NFR: none; CS-15, ES-16  
Release: features land in `dotnet-r1` (an epic carries the track tag only)  

Errors and information go through `Microsoft.Extensions.Logging` (`ILogger<T>`), not the Windows Event Log. The destination is chosen by configuration, so the Azure track can send logs to Application Insights without code changes. (source: CS-15, ES-16, ES-26)

#### FT-NET-06 — Logging through `ILogger<T>`

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 6  
Parent: EP-NET-03  
Source: BR/NFR: none; CS-15, ES-16  
Release: dotnet-r1  

##### US-NET-013 — Implement the logger seam over `ILogger<T>` and remove the Event Log

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 6 (from FT-NET-06)  
Parent: FT-NET-06  
Source: BR/NFR: none; CS-15, ES-16, ES-19  
Release: dotnet-r1  
Paired story (other track): PAIR-03, the Azure need is "Log Analytics workspace, Application Insights, alerts" (US-AZ-018, US-AZ-019, US-AZ-055). The link is OPN-02. This story uses an in-memory log provider and does not need the workspace.  

As a .NET developer, I want `IErrorLogger` (`LogError`, `LogInformation`) implemented on top of `ILogger<T>` and `EventLogErrorLogger` removed, so that logging follows ES-16 and the existing tests and domain types keep their shape. (source: CS-15, ES-16, ES-19)

Acceptance criteria:

* AC1. Given a fake `ILogger` that records entries (an in-memory provider), when `LogError("Saving order X failed.", exception)` is called, then one entry with level Error, that message and that exception is recorded; when `LogInformation("m")` is called, then one entry with level Information and the text `m` is recorded. (source: ES-16, ASM-604)
* AC2. Given `EventLogErrorLogger.cs` writes to the Windows Event Log with the source "Northwind Order Desk" today, when this story is done, then the file is gone, no source file under `src/` refers to `EventLog`, and the temporary package of US-NET-001 AC4 for the Event Log is removed. (source: CS-15, `src/Northwind.OrderDesk.Core/Logging/EventLogErrorLogger.cs`)
* AC3. Given `OrderServiceTests` use the fake `RecordingLogger` through `IErrorLogger`, when they run, then all 9 pass with unchanged assertions, including the failure message "Saving order <number> failed." and the information message "Order <number> created by <user> via <channel>.". (source: ES-18, `src/Northwind.OrderDesk.Core/Services/OrderService.cs`)
* AC4. Given a decision to remove `IErrorLogger` altogether would change a domain seam, when the change is proposed, then a decision record is required first (ES-19). This is the boundary. (source: ES-19, ASM-604)

##### US-NET-014 — Log unhandled web errors through the same logger

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 6 (from FT-NET-06)  
Parent: FT-NET-06  
Source: BR/NFR: none; CS-15, ES-16  
Release: dotnet-r1  
Paired story (other track): PAIR-03 (see US-NET-013).  

As a support engineer, I want every unhandled error in a page to be written to the log with its exception, so that the errors that `Global.asax.cs` `Application_Error` wrote to the Event Log are not lost. (source: CS-15, `src/Northwind.OrderDesk.Web/Global.asax.cs`)

Acceptance criteria:

* AC1. Given a test action that throws `InvalidOperationException("boom")`, when it is requested in the test host, then exactly one Error entry holding that exception is recorded and the user sees the error page with HTTP 500. (source: CS-15, ES-16)
* AC2. Given the error entry, when its text is read, then it holds no request body, no connection string and no token. (source: NFR-05)
* AC3. Given the logging provider itself throws while an error is being written, when the error page is produced, then the user still gets the error page with HTTP 500 and the host does not crash. This is the failure case. (source: CS-15)

##### US-NET-015 — Choose the log destination and level by configuration only

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 6 (from FT-NET-06)  
Parent: FT-NET-06  
Source: BR/NFR: none; CS-15, CS-22, ES-16  
Release: dotnet-r1  
Paired story (other track): PAIR-03 (see US-NET-013). The Azure half sends the log to Application Insights (US-AZ-019); here the stand-in is the console provider and the in-memory provider.  

As a .NET developer, I want the log level and the log destination to come from configuration, so that the Azure track can switch on Application Insights without a code change in `Core` or the controllers. (source: CS-22, ES-16)

Acceptance criteria:

* AC1. Given the setting `Logging:LogLevel:Default` is `Information`, when an order is created, then the Information entry is recorded; given it is `Warning`, then that entry is not recorded. (source: ES-16)
* AC2. Given `Core` must not depend on a log destination, when the project file of `Core` is read, then it refers only to the logging abstractions package, not to a console, Event Log or Application Insights package. (source: ES-16, ES-19)
* AC3. Given no logging section is configured, when the application starts, then it logs to the console at level Information (a stand-in default) and does not fail. (source: ES-16, ASM-602)

### EP-NET-04 — Draft-order state

Tags: nw-workshop, track-dotnet  
Type: Enabler  
MoSCoW: Must  
Rank: 7 (best feature rank, FT-NET-07)  
Parent: none  
Source: BR/NFR: none; CS-16  
Release: features land in `dotnet-r1` (an epic carries the track tag only)  

The order being entered is kept in `Session["DraftOrder"]` with `InProc` session state (timeout 60 minutes) and the `Order` class is not serialisable, so a restart or a second server loses it. This epic moves the draft behind a replaceable store. (source: CS-16, `src/Northwind.OrderDesk.Web/Web.config`, `Controllers/OrdersController.cs`)

#### FT-NET-07 — Draft order without in-process session

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 7  
Parent: EP-NET-04  
Source: BR/NFR: none; CS-16  
Release: dotnet-r1  

##### US-NET-016 — Make the draft order save and restore without loss

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 7 (from FT-NET-07)  
Parent: FT-NET-07  
Source: BR/NFR: none; CS-16  
Release: dotnet-r1  
Paired story (other track): PAIR-07, the Azure need is "platform choice only if a cache is needed" (US-AZ-012). The link is OPN-02. This story needs no cache.  

As a .NET developer, I want an `Order` draft to be turned into text (JSON) and back without losing any field, so that it can be kept outside the web server's memory. (source: CS-16)

Acceptance criteria:

* AC1. Given a draft for customer 100 with a delivery address and 3 lines (line number, product id, SKU, product name, quantity), when it is saved and restored, then every field of the order and of each line equals the original. (source: CS-16, `src/Northwind.OrderDesk.Core/Domain/Order.cs`)
* AC2. Given `Order.Lines` has a private setter, when a restored draft is read, then it holds 3 lines and not 0. This is the failure case that a naive restore would hit. (source: CS-16)
* AC3. Given the draft status, channel and totals, when it is restored, then `Status` is Received and `Total`, `OrderDiscountPercent` and `Channel` keep their values. (source: BR-04, CS-16)

##### US-NET-017 — Keep the draft in a replaceable store that is private to the signed-in user

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 7 (from FT-NET-07)  
Parent: FT-NET-07  
Source: BR/NFR: none; CS-16, C-05  
Release: dotnet-r1  
Paired story (other track): PAIR-07 (see US-NET-016). The Azure half keeps hosting free of a session cache (US-AZ-012).  

As a .NET developer, I want the draft kept in a store behind an interface (`IDraftOrderStore`), keyed by the signed-in user, instead of `Session["DraftOrder"]`, so that a restart or a second web server does not lose the draft and no user can see another user's draft. (source: CS-16, ASM-605)

Acceptance criteria:

* AC1. Given user A copies an order, when user A opens the Draft page, then the draft is shown; when user B opens the Draft page, then B is redirected to Home and sees nothing of A's draft. (source: CS-16)
* AC2. Given the store is created again over the same backing fake store (the stand-in for an application restart or a second server), when user A opens the Draft page, then the draft is still there. (source: CS-16, ASM-602, ASM-605)
* AC3. Given a draft is submitted successfully, when the order is saved, then the draft is removed from the store, as `Session.Remove` does today. (source: CS-16, `OrdersController.cs`)
* AC4. Given the draft holds no `Id` and no `OrderNumber`, when it is stored, then it is not an order and the store is not a second order database; the orders stay in `IOrderRepository` only. The place where the draft is stored in production is **OPEN (OPN-603, owner Ahmed Benali):** where is the draft kept (a table in `NorthwindOrders`, or another place) without a second order database (C-05) and without a cache service (ES-21)? (source: C-05, ES-21, ASM-605)
* AC5. Given `Web.config` has `sessionState mode="InProc"` today, when this story is done, then no `Session[` call remains under `src/`. (source: CS-16)

##### US-NET-018 — Expire an idle draft after 60 minutes

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 7 (from FT-NET-07)  
Parent: FT-NET-07  
Source: BR/NFR: none; CS-16  
Release: dotnet-r1  
Paired story (other track): PAIR-07 (see US-NET-016).  

As a staff member, I want an idle draft to expire after 60 minutes as the session does today, so that old drafts do not stay forever. (source: CS-16, `src/Northwind.OrderDesk.Web/Web.config`)

Acceptance criteria:

* AC1. Given the setting `DraftTimeoutMinutes` is 60 and a fake clock, when a draft is saved at 10:00 and opened at 10:59, then it is found; when opened at 11:01 with no earlier access, then it is not found and the user is redirected to Home. (source: CS-16, ASM-602)
* AC2. Given a draft opened at 10:30, when it is opened again at 11:20, then it is found, because each access restarts the 60 minutes (the `InProc` session behaves this way). (source: CS-16)
* AC3. Given the setting is missing or 0, when the application starts, then start-up fails with a message that names `DraftTimeoutMinutes`. (source: ES-15)

### EP-NET-06 — Staff sign-in with Entra ID

Tags: nw-workshop, track-dotnet  
Type: Enabler  
MoSCoW: Must  
Rank: 8 (best feature rank, FT-NET-08)  
Parent: none  
Source: BR/NFR: NFR-04; CS-04  
Release: features land in `dotnet-r1` (an epic carries the track tag only)  

Staff sign in with Windows Integrated Authentication against the on-premises domain `NORTHWIND` today. NFR-04 says staff use Microsoft Entra ID accounts. The code change is here; the Entra tenant and app-registration prerequisites are Azure stories. (source: CS-04, NFR-04, ASM-04)

#### FT-NET-08 — Staff sign-in with Microsoft Entra ID

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 8  
Parent: EP-NET-06  
Source: BR/NFR: NFR-04; CS-04  
Release: dotnet-r1  

##### US-NET-019 — Replace Windows authentication with Microsoft Entra ID sign-in for staff

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 8 (from FT-NET-08)  
Parent: FT-NET-08  
Source: BR/NFR: NFR-04; CS-04  
Release: dotnet-r1  
Paired story (other track): PAIR-01 (staff), the Azure need is "Entra tenant and app-registration prerequisites, hosting authentication settings" (US-AZ-016, US-AZ-017, US-AZ-054). The link is OPN-02 and OPN-12. This story uses a test authentication handler and configuration values, and does not need the tenant.  

As Order Desk staff, I want to sign in with my Microsoft Entra ID account, so that I no longer depend on Windows Integrated Authentication against the on-premises domain `NORTHWIND`. (source: CS-04, NFR-04)

Acceptance criteria:

* AC1. Given `Web.config` has `<authentication mode="Windows" />` today, when the port is done, then no Windows authentication is configured and the application signs staff in with the OpenID Connect (OIDC) protocol against Microsoft Entra ID, with the settings `Authentication:Staff:Authority` and `Authentication:Staff:ClientId` read from configuration and no client secret in any file. The protocol and the setting names are an assumption (ASM-619). (source: NFR-04, ES-17, ASM-619)
* AC2. Given the test host uses a test authentication handler that signs in the user `staff.user@example.test` (a stand-in; the real tenant is not needed), when `/Orders/Index?customerId=100` is requested, then the page is served for that user. (source: CS-04, ASM-602)
* AC3. Given the sign-in settings are missing, when the application starts, then start-up fails with a message that names the missing setting and the application never falls back to anonymous access. This is the failure case. (source: NFR-04, ES-15)
* AC4. Given the criteria above are checked using the stand-in described in ASM-901 (a test host, not the on-premises Active Directory), when the story is accepted, then the criteria above do not call Active Directory at all. The question of which build `azure-r1` hosts stays **OPEN (OPN-02, owner Ahmed Benali)**. (source: CS-04, OPN-02, ASM-901)

##### US-NET-020 — Keep the signed-in name as the "created by" and "changed by" value

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 8 (from FT-NET-08)  
Parent: FT-NET-08  
Source: BR/NFR: NFR-04, NFR-08; CS-04  
Release: dotnet-r1  
Paired story (other track): PAIR-01 (see US-NET-019).  

As the auditor, I want `Orders.CreatedBy` and the audit column `ChangedBy` to hold the staff member's sign-in name as they do today, so that the audit trail still shows who made each change after the sign-in changes. (source: NFR-08, CS-04, `database/001-schema.sql`)

Acceptance criteria:

* AC1. Given the signed-in staff user has the name claim `staff.user@example.test` (the user-name claim of the identity provider, ASM-616), when the user submits an order, then the saved `CreatedBy` is `staff.user@example.test`; when the user changes a status, then the audit row's `ChangedBy` is the same value (read from the `InMemoryOrderDesk` fake). (source: NFR-08, ASM-616, ASM-602)
* AC2. Given a signed-in user without a name claim, when the user submits an order or changes a status, then the action is refused, nothing is saved, and no audit row is written. `OrderService.Submit` already throws `ArgumentException` "A user is required." for an empty user. (source: NFR-08, `OrderService.cs`)
* AC3. Given `CreatedBy` and `ChangedBy` are columns of 100 characters (`NVARCHAR(100)`), when the name has 101 characters, then the action is refused with a clear message before anything is saved. This is the boundary. (source: `database/001-schema.sql`, NFR-08)

##### US-NET-021 — Sign out and refuse an outside return address

Tags: nw-workshop, track-dotnet, dotnet-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 8 (from FT-NET-08)  
Parent: FT-NET-08  
Source: BR/NFR: NFR-04; CS-04  
Release: dotnet-r1  
Paired story (other track): PAIR-01 (see US-NET-019).  

As Order Desk staff, I want a sign-out action that ends my session, and a sign-in that only returns me to a page of this application, so that a shared computer is safe and a crafted link cannot send me elsewhere. (source: NFR-04, CS-04)

Acceptance criteria:

* AC1. Given a signed-in test user, when the user signs out and then requests `/Orders/Index?customerId=100`, then the user is challenged to sign in again. (source: NFR-04, ASM-602)
* AC2. Given a sign-in request with the return address `https://evil.example/`, when sign-in finishes, then the user lands on the home page of this application and not on that address. This is the failure case. (source: NFR-04)
* AC3. Given a sign-in request with the return address `/Orders/Index?customerId=100`, when sign-in finishes, then the user lands on that page. (source: NFR-04)

### EP-NET-07 — Customer identity and company scoping

Tags: nw-workshop, track-dotnet  
Type: Feature  
MoSCoW: Must  
Rank: 10 (best feature rank, FT-NET-10)  
Parent: none  
Source: BR/NFR: BR-01, NFR-04; OQ-01, C-05  
Release: features land in `dotnet-r2`; the provider-specific feature (FT-NET-29) is unplanned (an epic carries the track tag only)  

A customer user signs in with an identity managed outside the application and sees only the orders of their own company. No customer scoping exists today: any signed-in Windows user can read any customer's orders. Sign-in stories are provider-neutral because the identity provider is not decided (OQ-01). One decision story produces the decision record. (source: BR-01, NFR-04, OQ-01, C-05, `src/Northwind.OrderDesk.Web/Controllers/OrdersController.cs`)

#### FT-NET-10 — Portal foundations and the identity decision record

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 10  
Parent: EP-NET-07  
Source: BR/NFR: NFR-04; OQ-01, C-05, ES-08, ES-13  
Release: dotnet-r2  

##### US-NET-023 — Record the decision on the customer identity provider

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 10 (from FT-NET-10)  
Parent: FT-NET-10  
Source: BR/NFR: NFR-04; OQ-01, ES-08, C-05  
Release: dotnet-r2  
Paired story (other track): PAIR-01 (customer), the Azure need is "settings for the chosen customer identity provider" (US-AZ-069, unplanned). The link is OPN-06 and OPN-201. This story informs that Azure story and does not need it.  

As the IT Manager, I want a decision record that compares the options for customer sign-in and states the decision, so that no one builds provider-specific sign-in on a guess. (source: OQ-01, NFR-04, ES-08)

Acceptance criteria:

* AC1. Given the business case names two options, Microsoft Entra External ID and invitations into the Northwind tenant (OQ-01), when the record is written in `docs/architecture/` (ES-08), then it lists both, and for each: how users are created, how an administrator invites and removes users (BR-08), where data is held in relation to the EU (NFR-03), the effect on run cost against C-04 (stated as unknown if no figure exists), and the fit with a 6-person IT team that knows .NET and SQL Server (C-06). (source: OQ-01, NFR-03, C-04, C-06)
* AC2. Given the record answers where the user-to-company mapping lives, when it is read, then it states whether the mapping is held in Order Desk tables or in the identity provider, and that the choice creates no second order database (C-05). **OPEN (OPN-10, owner Ahmed Benali):** where does the user-to-company mapping live without a second order database (C-05)? (source: C-05, OPN-10)
* AC3. Given no decision is taken yet, when the record is reviewed, then its status is "proposed", and no story in `dotnet-r2` names a provider as chosen. This is the boundary: the record may stay "proposed" and the `dotnet-r2` stories still build against the provider-neutral interface of US-NET-025. (source: OQ-01, OPN-06)
* AC4. Given the record is a review artefact, when the story is accepted, then a reviewer confirms the file exists under `docs/architecture/` and has the three parts: options, mapping location and decision with its owner (Ahmed Benali answers OQ-01, Lena Varga answers OQ-02 and OQ-03, per OPN-06). (source: OPN-06, ES-08)

##### US-NET-024 — Add a customer area to the existing `Web` project

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 10 (from FT-NET-10)  
Parent: FT-NET-10  
Source: BR/NFR: none; C-05, ES-13  
Release: dotnet-r2  

As a .NET developer, I want the customer pages in the existing `Web` project, in an area named `Portal` under the path `/portal` with its own layout, so that the portal reuses the Order Desk code in `Core` as the single source of truth and no new project is created. (source: C-05, ES-13, ASM-16, ASM-615)

Acceptance criteria:

* AC1. Given the ported `Web` project, when the area `Portal` is added, then the portal pages are served under `/portal/...` and the staff pages under `/Orders/...` and `/Home/...` work as before: the controller tests of US-NET-008 still pass. (source: ES-13, ASM-615)
* AC2. Given the portal needs orders, when its controllers are read, then they use `OrderService` and `IOrderRepository` from `Core`, and a search finds no second implementation of `IOrderRepository` apart from `SqlOrderDeskStore` and the test fake. This protects C-05. (source: C-05)
* AC3. Given the solution file, when it is read, then it still lists 3 projects, `Core`, `Web` and `Tests`. This is the boundary against a new "portal" project; a fourth project needs a decision record (ES-13). (source: ES-13, ASM-16)

#### FT-NET-11 — Customer sign-in, provider-neutral

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 11  
Parent: EP-NET-07  
Source: BR/NFR: BR-01, NFR-04; OQ-01  
Release: dotnet-r2  

##### US-NET-025 — Sign in a customer user with an identity managed outside the application

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 11 (from FT-NET-11)  
Parent: FT-NET-11  
Source: BR/NFR: BR-01, NFR-04; OQ-01  
Release: dotnet-r2  
Paired story (other track): PAIR-01 (customer), the Azure need is "settings for the chosen customer identity provider" (US-AZ-069, unplanned). The link is OPN-06 and OPN-201. This story uses a test authentication handler and does not need any provider or tenant.  

As a customer user, I want to sign in with an identity that is managed outside Order Desk, so that I do not need a separate password stored in the application. (source: NFR-04, BR-01)

Acceptance criteria:

* AC1. Given the portal accepts any identity provider that returns a stable unique user identifier and an e-mail address (ASM-609), when the test host uses a customer test authentication handler that signs in the user `buyer@example.test` with the identifier `ext-0001`, then the portal page `/portal/orders` is served for that user. (source: NFR-04, ASM-609, ASM-602)
* AC2. Given the provider is not decided, when the settings and the code are read, then the settings keys are generic (`Authentication:Customer:Authority`, `Authentication:Customer:ClientId`) and no provider is named as chosen. The OpenID Connect protocol, if used, is an assumption (ASM-619). (source: OQ-01, ASM-619)
* AC3. Given an anonymous request for `/portal/orders`, when it arrives, then the user is challenged to sign in and no order data is returned. (source: BR-01, NFR-04)
* AC4. Given an identity that has no unique identifier or no e-mail address, when it signs in, then the portal shows a page that says the account cannot be used, returns HTTP 403 and shows no order data. This is the failure case. (source: NFR-04, ASM-609)

##### US-NET-026 — Keep staff identities and customer identities apart

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 11 (from FT-NET-11)  
Parent: FT-NET-11  
Source: BR/NFR: BR-01, NFR-04  
Release: dotnet-r2  
Paired story (other track): PAIR-01 (see US-NET-025).  

As the IT Manager, I want a signed-in person to be either a staff member (Microsoft Entra ID) or a customer user, never both, so that a customer cannot reach a staff page. (source: BR-01, NFR-04, CS-04)

Acceptance criteria:

* AC1. Given a signed-in customer user, when the user requests the staff page `/Orders/Index?customerId=100`, then the response is HTTP 403 and no order data is shown. (source: BR-01, `OrdersController.cs`)
* AC2. Given a signed-in staff user (the Entra identity of US-NET-019), when the user requests `/portal/orders`, then the portal does not show any company's orders and tells the user to use the staff pages. (source: BR-01, NFR-04)
* AC3. Given a test identity that has both a staff claim and a customer claim, when it requests any page, then it is treated as neither and refused with HTTP 403. This is the boundary. (source: BR-01)

#### FT-NET-12 — Company scoping on the server

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 12  
Parent: EP-NET-07  
Source: BR/NFR: BR-01, NFR-04; C-05  
Release: dotnet-r2  

##### US-NET-027 — Map each customer user to exactly one company

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 12 (from FT-NET-12)  
Parent: FT-NET-12  
Source: BR/NFR: BR-01, NFR-04; C-05  
Release: dotnet-r2  
Paired story (other track): PAIR-01 (customer) (see US-NET-025).  

As a customer user, I want my sign-in to be linked to my company, so that Order Desk knows which company's orders I may see. (source: BR-01)

Acceptance criteria:

* AC1. Given an interface `ICustomerUserDirectory` and an in-memory fake that holds `ext-0001` linked to customer 100 and `ext-0002` linked to customer 200, when the portal asks for the company of `ext-0001`, then it gets customer 100. (source: BR-01, ASM-602, ASM-609)
* AC2. Given the user `ext-9999` has no link, when that user signs in, then the portal shows "Your account is not linked to a company. Contact Northwind.", returns HTTP 403 and shows no order data. This is the failure case. (source: BR-01)
* AC3. Given one user belongs to one company (ASM-609), when a second link for `ext-0001` (customer 200) is added, then it is rejected with an error and the first link stays. This is the boundary. (source: BR-01, ASM-609)
* AC4. Given the link must not become a second order database, when the design is reviewed, then it holds only user identifier, e-mail address and customer id, and its location stays behind the interface until **OPEN (OPN-10, owner Ahmed Benali)** is answered. (source: C-05, OPN-10)

##### US-NET-028 — Show only the signed-in company's orders in the list and the detail

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 12 (from FT-NET-12)  
Parent: FT-NET-12  
Source: BR/NFR: BR-01  
Release: dotnet-r2  
Paired story (other track): PAIR-01 (customer) (see US-NET-025).  

As a customer user, I want to see only the orders of my own company, so that no other customer can see my business. (source: BR-01)

Acceptance criteria:

* AC1. Given orders 1001 and 1002 belong to customer 100 and order 2001 belongs to customer 200 in `InMemoryOrderDesk`, when `ext-0001` (company 100) opens `/portal/orders`, then the list holds 1001 and 1002 and not 2001; when `ext-0002` (company 200) opens it, then the list holds 2001 only. (source: BR-01, ASM-602)
* AC2. Given the staff page takes `customerId` from the request today, when a portal request carries `customerId=200` in the query string or the form, then the value is ignored and the list is still company 100's; the company always comes from the link of US-NET-027 and never from the request. This is the failure case. (source: BR-01, `OrdersController.cs`)
* AC3. Given the page body of company 100's list, when it is searched for the name and code of customer 200, then neither appears. (source: BR-01)

##### US-NET-029 — Refuse an order of another company in a way that does not reveal it

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 12 (from FT-NET-12)  
Parent: FT-NET-12  
Source: BR/NFR: BR-01  
Release: dotnet-r2  
Paired story (other track): PAIR-01 (customer) (see US-NET-025).  

As a customer user, I want a request for an order that is not my company's to be refused, so that guessing an order number gets nothing. (source: BR-01)

Acceptance criteria:

* AC1. Given `ext-0001` (company 100), when the user requests `/portal/orders/details/2001` (an order of company 200), then the response is HTTP 404 and nothing of that order is in the body. The refusal is 404 and not 403 (ASM-620). (source: BR-01, ASM-620)
* AC2. Given an order id that does not exist (for example 999999), when `ext-0001` requests it, then the response is the same HTTP 404 page, so the user cannot tell "not yours" from "does not exist". This is the boundary. (source: BR-01, ASM-620)
* AC3. Given an order of company 100, when `ext-0001` requests it, then the response is HTTP 200. (source: BR-01)
* AC4. Given a refused request, when the log is read, then it holds one Warning entry with the user identifier and the requested id and no order content. (source: BR-01, ASM-620)

##### US-NET-030 — Scope copy, pricing and submit to the signed-in company

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 12 (from FT-NET-12)  
Parent: FT-NET-12  
Source: BR/NFR: BR-01, BR-05; C-05  
Release: dotnet-r2  
Paired story (other track): PAIR-01 (customer) (see US-NET-025).  

As a customer user, I want copy, price preview and submit to work only on my company's orders and drafts, so that I cannot create or price an order for another company. (source: BR-01, BR-05)

Acceptance criteria:

* AC1. Given `OrderService.CopyOrder(sourceOrderId, customerId)` accepts a `customerId` that comes from the request today, when the portal calls it, then `customerId` is the company of the signed-in user; when `ext-0001` copies order 2001 (company 200), then the call is refused ("The order to copy was not found for this customer.") and the user sees the HTTP 404 page. (source: BR-01, `src/Northwind.OrderDesk.Core/Services/OrderService.cs`)
* AC2. Given a posted form that contains `customerId=200`, when the draft is changed or submitted, then the value is ignored and the draft keeps customer 100. (source: BR-01)
* AC3. Given a draft in the store whose `CustomerId` was changed to 200 by a test, when `ext-0001` submits it, then the submit is refused and no order is saved, because the draft's customer is not the signed-in company. (This check comes before pricing; `PricingService.PriceOrder` also throws when the order's customer differs from the customer it is priced for.) This is the failure case. (source: BR-01, CS-20, `PricingService.cs`)

##### US-NET-031 — Keep the staff-only actions away from customer users

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 12 (from FT-NET-12)  
Parent: FT-NET-12  
Source: BR/NFR: BR-01, BR-04; CS-04  
Release: dotnet-r2  
Paired story (other track): PAIR-01 (customer) (see US-NET-025).  

As Order Desk staff, I want only staff to change an order's status, so that a customer cannot mark an order Delivered or Cancelled. (source: BR-04, BR-01)

**ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered?

Acceptance criteria:

* AC1. Given `ChangeStatus` has no role check today and the order detail page offers a dropdown of all statuses, when a customer user posts to `/Orders/ChangeStatus` for the user's own order with status Delivered, then the response is HTTP 403 and the status is unchanged. (source: BR-04, `OrdersController.cs`, `Views/Orders/Details.cshtml`)
* AC2. Given a portal order detail page, when its HTML is read, then it holds no status dropdown, no "Change status" form and no "Entered by" value. (source: BR-01, BR-03)
* AC3. Given a staff user, when the user changes a Received order to Confirmed, then it works as today; when the user changes a Delivered order to Picking, then the message "Order <number> cannot move from Delivered to Picking." is shown and nothing is saved. (source: BR-04, `OrderStatusRules.cs`)
* AC4. Given a staff user has just changed order 1001 of company 100 from Received to Confirmed in Order Desk, when a customer user of company 100 opens the order, then the page shows Confirmed (the current status held in Order Desk) and a note that Picking and Shipped come through the nightly update (02:00) and can be up to one night late. This checks the freshness statement. (source: BR-04, ASM-01, OPN-01)

#### FT-NET-29 — Provider-specific identity configuration

Tags: nw-workshop, track-dotnet  
Type: Enabler  
MoSCoW: Must  
Rank: 29  
Parent: EP-NET-07  
Source: BR/NFR: NFR-04; OQ-01  
Release: unplanned  

##### US-NET-072 — Configure the chosen customer identity provider

Tags: nw-workshop, track-dotnet  
Type: Enabler  
MoSCoW: Must  
Rank: 29 (from FT-NET-29)  
Parent: FT-NET-29  
Source: BR/NFR: NFR-04; OQ-01  
Release: unplanned  
Paired story (other track): PAIR-01 (customer), the Azure need is "settings for the chosen customer identity provider" (US-AZ-069, unplanned). The link is OPN-06 and OPN-201.  

As a .NET developer, I want the settings and any provider-specific code for the chosen identity provider added behind the provider-neutral sign-in of US-NET-025, so that customers can sign in with the real provider. This story stays unplanned until OQ-01 is decided (OPN-06). (source: OQ-01, NFR-04)

Acceptance criteria:

* AC1. Given the decision record of US-NET-023 names a provider, when its settings are added to `Authentication:Customer:*`, then a recorded sample token in that provider's format (a stand-in) signs in a test user, and the portal receives the unique identifier and the e-mail address. (source: OQ-01, NFR-04, ASM-609)
* AC2. Given a token that is expired or has a wrong signature (test samples), when it is presented, then the sign-in is refused and no order data is shown. This is the failure case. (source: NFR-04)

### EP-NET-08 — Orders: list, detail and status

Tags: nw-workshop, track-dotnet  
Type: Feature  
MoSCoW: Must  
Rank: 13 (best feature rank, FT-NET-13)  
Parent: none  
Source: BR/NFR: BR-02, BR-03, BR-04, NFR-02; CS-10  
Release: features land in `dotnet-r2` (an epic carries the track tag only)  

A customer user sees the company's orders of the last 24 months, opens one to see lines and prices, and sees one of six statuses: Received, Confirmed, Picking, Shipped, Delivered, Cancelled. The status is as fresh as Order Desk holds it: Picking and Shipped arrive through the nightly StockPilot exchange, so they can be up to one night late. (source: BR-02, BR-03, BR-04, CS-10)

#### FT-NET-13 — Order list, last 24 months

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 13  
Parent: EP-NET-08  
Source: BR/NFR: BR-02, NFR-02  
Release: dotnet-r2  

##### US-NET-032 — List the company's orders of the last 24 months

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 13 (from FT-NET-13)  
Parent: FT-NET-13  
Source: BR/NFR: BR-02; CS-05  
Release: dotnet-r2  

As a customer user, I want a list of my company's orders from the last 24 months with order date, status and total, so that I can find an order without calling the Order Desk. (source: BR-02)

Acceptance criteria:

* AC1. Given the setting `OrderHistoryMonths` is 24 and today is 2027-06-15 (a fake clock), when `ext-0001` (company 100) opens `/portal/orders`, then the list holds every order of company 100 with an order date on or after 2025-06-15 and shows for each the order number, the order date, the status (one of Received, Confirmed, Picking, Shipped, Delivered, Cancelled) and the total in EUR. (source: BR-02, `src/Northwind.OrderDesk.Web/Web.config`)
* AC2. Given orders of company 100 dated 2025-06-15 and 2025-06-14, when the list is opened, then the order of 2025-06-15 is shown and the order of 2025-06-14 is not. This is the boundary of the 24-month window. (source: BR-02)
* AC3. Given the list is shown, when it is read, then the newest order is first. The application sorts by order date, newest first, itself, because the fake store `InMemoryOrderDesk` does not sort and the real store does. (source: BR-02, ASM-602)
* AC4. Given company 100 has no order in the last 24 months, when the list is opened, then the page says there are no orders in the last 24 months, and it shows no error. (source: BR-02)

##### US-NET-033 — Page the list

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 13 (from FT-NET-13)  
Parent: FT-NET-13  
Source: BR/NFR: BR-02, NFR-02  
Release: dotnet-r2  

As a customer user, I want a long list shown in pages, so that the page opens quickly even for a company with many orders. (source: NFR-02, BR-02)

Acceptance criteria:

* AC1. Given the page size is 25 (setting `OrderListPageSize`, a stand-in value, ASM-607) and company 100 has 60 orders in the window, when the list is opened, then page 1 shows the 25 newest orders and says "Page 1 of 3", and page 3 shows the 10 oldest. (source: NFR-02, ASM-607)
* AC2. Given the page number in the address is 0, negative or not a number, when the list is opened, then page 1 is shown. Given it is 99 with only 3 pages, then page 3 is shown. This is the boundary. (source: NFR-02)
* AC3. Given the page size is missing or 0 in the settings, when the application starts, then start-up fails with a message that names `OrderListPageSize`. (source: ES-15, ASM-607)
* AC4. Given the largest 24-month list of one customer is unknown, when the paging and the NFR-02 test are sized, then the page size is set later by the performance story US-NET-058 and the question stays open. **OPEN (OPN-17, owner Ahmed Benali):** what is the largest 24-month order list of one customer (rows per customer), so that paging and the NFR-02 test can be sized? (source: NFR-02, OPN-17)

#### FT-NET-14 — Order detail

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 14  
Parent: EP-NET-08  
Source: BR/NFR: BR-03, BR-12, NFR-02  
Release: dotnet-r2  

##### US-NET-034 — Open an order and see its lines, prices, address and status

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 14 (from FT-NET-14)  
Parent: FT-NET-14  
Source: BR/NFR: BR-03, BR-12  
Release: dotnet-r2  

As a customer user, I want to open an order and see its lines, quantities, prices, delivery address and current status, so that I know what I ordered and at what price. (source: BR-03)

Acceptance criteria:

* AC1. Given order 1001 of company 100 with 2 lines, when `ext-0001` opens `/portal/orders/details/1001`, then the page shows the order number, the order date, the status, the delivery address and, for each line, the line number, SKU, product name, quantity, unit price, discount percent and line total, then the order discount percent and the total in EUR. (source: BR-03, `src/Northwind.OrderDesk.Web/Views/Orders/Details.cshtml`)
* AC2. Given the unit price on the line was saved when the order was submitted (`OrderLines.UnitPrice`), when the negotiated price changes later (a fake agreement changes from EUR 8.50 to EUR 8.00), then the old order still shows EUR 8.50, because the page shows saved values and does not price again. (source: BR-12, CS-20, `database/001-schema.sql`)
* AC3. Given an order id that belongs to another company, when it is requested, then US-NET-029 applies (HTTP 404). (source: BR-01)

##### US-NET-035 — Keep staff-only data off the customer page

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 14 (from FT-NET-14)  
Parent: FT-NET-14  
Source: BR/NFR: BR-03, BR-10; CS-04  
Release: dotnet-r2  

As Northwind, I want the customer order page to leave out the staff identity (`CreatedBy`), the StockPilot export marker and the order channel, so that a customer sees no internal data. (source: BR-03, BR-10, ASM-610)

Acceptance criteria:

* AC1. Given a staff-entered order whose `CreatedBy` is `staff.user@example.test`, when a customer user of that company opens it, then the page text holds neither that value, nor the label "Entered by", nor the channel name, nor the StockPilot export date. (source: BR-03, ASM-610, `Views/Orders/Details.cshtml`)
* AC2. Given a portal order whose `CreatedBy` is the customer user's e-mail address, when staff open it on the staff page, then staff still see "Entered by" and the channel Portal (staff view unchanged). (source: BR-10)
* AC3. Given the customer view model is reviewed, when its members are read, then it has no `CreatedBy`, no `Channel` and no export date member. This is the boundary: a hidden field is not enough. (source: ASM-610)

#### FT-NET-15 — Order status

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 15  
Parent: EP-NET-08  
Source: BR/NFR: BR-04; CS-10  
Release: dotnet-r2  

##### US-NET-036 — Show the status as one of six values

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 15 (from FT-NET-15)  
Parent: FT-NET-15  
Source: BR/NFR: BR-04; CS-10  
Release: dotnet-r2  

As a customer user, I want the status of an order shown as one of Received, Confirmed, Picking, Shipped, Delivered or Cancelled, so that I understand where my order is. (source: BR-04, ASM-17)

Acceptance criteria:

* AC1. Given orders with the stored status values 0, 1, 2, 3, 4 and 9, when they are shown in the list and in the detail, then the status text is Received, Confirmed, Picking, Shipped, Delivered and Cancelled in that order of values, and no other word is used. (source: BR-04, `src/Northwind.OrderDesk.Core/Domain/OrderStatus.cs`, ASM-17)
* AC2. Given a stored status value that is not in the set (for example 7), when the order is shown, then the page shows "Unknown" and one Warning entry is logged; the page does not fail. This is the failure case. (source: BR-04)
* AC3. Given the status shown is subject to this statement, when a reviewer checks the criteria, then the statement is: **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? (source: BR-04, CS-10, ASM-01, OPN-01)

##### US-NET-037 — Show the status as it is in Order Desk now, with a note about the nightly update

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 15 (from FT-NET-15)  
Parent: FT-NET-15  
Source: BR/NFR: BR-04; CS-10, C-03  
Release: dotnet-r2  

As a customer user, I want the page to show the current status held in Order Desk and to tell me when a status can be late, so that I do not call the Order Desk for a delay that is expected. (source: BR-04, CS-10)

Acceptance criteria:

* AC1. Given this statement holds until OPN-01 is answered: **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? When the list or the detail page is shown, then it carries the note "Picking and Shipped are updated once a night." (the wording of the note is a proposal for Lena Varga to confirm). (source: BR-04, CS-10, ASM-01, OPN-01)
* AC2. Given an order is Confirmed in the fake store at the first request and the fake store then sets it to Picking (the stand-in for the 02:00 StockPilot job), when the page is requested again, then it shows Picking, because the page reads the store on each request and sets `Cache-Control: no-store`. (source: BR-04, CS-10, ASM-602)
* AC3. Given the portal texts, when they are searched, then no text promises real-time or live status, and no code changes StockPilot or its files (C-03). This is the boundary. (source: BR-04, C-03)

### EP-NET-09 — Reorder and submit

Tags: nw-workshop, track-dotnet  
Type: Feature  
MoSCoW: Must  
Rank: 16 (best feature rank, FT-NET-16)  
Parent: none  
Source: BR/NFR: BR-05, BR-06, BR-10, BR-12; CS-20, C-05  
Release: features land in `dotnet-r2` (an epic carries the track tag only)  

A customer user copies a previous order, changes quantities or removes lines, sees their own prices, and submits. The portal sets the channel `Portal` on the server and the order arrives in Order Desk with status Received. Pricing rules do not change. (source: BR-05, BR-06, BR-10, BR-12, CS-20)

#### FT-NET-16 — Reorder by copying an order

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 16  
Parent: EP-NET-09  
Source: BR/NFR: BR-05  
Release: dotnet-r2  

##### US-NET-038 — Copy a previous order into a draft

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 16 (from FT-NET-16)  
Parent: FT-NET-16  
Source: BR/NFR: BR-05  
Release: dotnet-r2  

As a customer user, I want to create a new order by copying a previous order of my company, so that I do not type the whole list again (70 % of orders repeat a previous order). (source: BR-05, P-04)

Acceptance criteria:

* AC1. Given order 1001 of company 100 with 3 lines (product 1 quantity 10, product 2 quantity 5, product 3 quantity 20) and the delivery address "1 Rue Example, Lyon" (a stand-in), when `ext-0001` chooses "Copy to new order", then a draft is created with the same 3 products and quantities, the same delivery address, line numbers 1 to 3, no order number and no saved prices, and the original order is unchanged. (source: BR-05, `src/Northwind.OrderDesk.Core/Services/OrderService.cs`)
* AC2. Given "Copy to new order" changes data, when it is requested with GET, then it is refused (HTTP 405) and only POST with a valid anti-forgery token creates a draft. (source: BR-05, `OrdersController.cs`)
* AC3. Given order 2001 of company 200, when `ext-0001` copies it, then US-NET-030 applies (HTTP 404, no draft). This is the failure case. (source: BR-01, BR-05)

##### US-NET-039 — Change quantities and remove lines before submitting

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 16 (from FT-NET-16)  
Parent: FT-NET-16  
Source: BR/NFR: BR-05  
Release: dotnet-r2  

As a customer user, I want to change the quantity of a line or remove it before I submit, so that the new order is what I need this time. (source: BR-05)

Acceptance criteria:

* AC1. Given a draft with lines product 1 quantity 10 and product 2 quantity 5, when the user sets product 1 to 12 and removes product 2 (quantity 0 or the "Remove line" action), then the submitted order holds one line, product 1 quantity 12, with line number 1 (lines are renumbered from 1, as `Submit` does today). (source: BR-05, `OrderService.cs`)
* AC2. Given all quantities are 0, when the user submits, then nothing is saved and the page shows "An order needs at least one line with a quantity." This is the boundary. (source: BR-05)
* AC3. Given a quantity that is negative, empty or not a whole number, when the user submits, then the page shows an error next to the line and nothing is saved. (source: BR-05)
* AC4. Given the delivery address is empty, when the user submits, then the default delivery address of the customer is used (as `Submit` does today); given the address has 401 characters (the column holds 400), then the submit is refused with a message and nothing is saved. (source: BR-05, `database/001-schema.sql`)

##### US-NET-040 — Handle a product that is no longer active, line by line

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 16 (from FT-NET-16)  
Parent: FT-NET-16  
Source: BR/NFR: BR-05; CS-20  
Release: dotnet-r2  

As a customer user, I want a product that Northwind no longer sells to be left out of the copy with a clear notice, so that one old line does not make my whole order fail. Today an inactive product in a copied order fails the whole submission with "Product <id> is not available for ordering." (source: BR-05, `src/Northwind.OrderDesk.Core/Pricing/PricingService.cs`, ASM-614)

Acceptance criteria:

* AC1. Given order 1001 has product 1 (active) and product 4 (inactive in the sample data), when it is copied in the portal, then the draft holds product 1 only and a notice says "Product <SKU> <name> is no longer available and was not copied." This is done by a new `OrderService` method used by the portal; `CopyOrder` and its tests stay unchanged. (source: BR-05, ASM-614, ES-19)
* AC2. Given a product becomes inactive after the copy, when the user submits, then the submit is refused with the message "Product <SKU> is not available for ordering." for that line, nothing is saved, and the user can remove the line and submit again. The pricing rule that throws for an inactive product is not changed. (source: CS-20, ASM-614)
* AC3. Given every line of the source order is inactive, when it is copied, then no draft is created and the page says "None of the products of this order can be ordered any more." This is the boundary. (source: BR-05, ASM-614)

#### FT-NET-17 — Negotiated prices in the draft

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 17  
Parent: EP-NET-09  
Source: BR/NFR: BR-12; CS-20  
Release: dotnet-r2  

##### US-NET-041 — Show the customer's own price on each draft line

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 17 (from FT-NET-17)  
Parent: FT-NET-17  
Source: BR/NFR: BR-12; CS-20  
Release: dotnet-r2  

As a customer user, I want the draft to show my negotiated price and my expected total before I submit, so that I know what I will pay. Today no price is shown before submit. (source: BR-12, `src/Northwind.OrderDesk.Core/Data/SqlOrderDeskStore.cs`)

Acceptance criteria:

* AC1. Given customer 100 has a negotiated price of EUR 8.50 for product 1 (list price EUR 10.00), when the draft holds 60 units of product 1, then the line shows unit price EUR 8.50, discount 5 % and line total EUR 484.50 (60 x 8.50 x 0.95, derived), and the list price EUR 10.00 appears nowhere on the page. (source: BR-12, CS-20)
* AC2. Given product 2 has no agreement for customer 100 and a list price of EUR 4.00 (a stand-in), when the draft holds 10 units, then the line shows EUR 4.00 and line total EUR 40.00, because the customer's price is then the list price. (source: BR-12, CS-20)
* AC3. Given customer 100 is Gold and the lines subtotal is EUR 1,200.00, when the draft is shown, then it shows "Order discount 2 %" and the total EUR 1,176.00; given the customer is Standard, then no order discount is shown. (source: CS-20)
* AC4. Given the agreement has ended (the fake agreement source returns none), when the draft is shown, then the list price is used. This is the failure case for a stale agreement. (source: BR-12, CS-20)
* AC5. Given the preview is only a calculation, when it is shown, then the draft lines are priced on a copy, no order number is used and no order or audit row is written. The pricing code `PricingService` is called as it is and is not edited. (source: CS-20)

##### US-NET-042 — Make the saved order match the preview

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 17 (from FT-NET-17)  
Parent: FT-NET-17  
Source: BR/NFR: BR-12; CS-20  
Release: dotnet-r2  

As a customer user, I want the submitted order to carry the prices I saw, so that the confirmation does not surprise me. (source: BR-12, CS-20)

Acceptance criteria:

* AC1. Given the agreements do not change between preview and submit, when the draft is submitted, then every saved `UnitPrice`, `DiscountPercent` and `LineTotal` and the saved `Total` equal the preview. (source: BR-12, CS-20)
* AC2. Given the negotiated price changes from EUR 8.50 to EUR 8.00 between preview and submit (the fake agreement is changed), when the draft is submitted, then the order is saved with EUR 8.00 (prices are calculated at submit, as today), the confirmation page shows the saved prices, and it says that prices were updated since the preview. This is the boundary. (source: BR-12, CS-20, `OrderService.cs`)

#### FT-NET-18 — Submit a portal order

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 18  
Parent: EP-NET-09  
Source: BR/NFR: BR-06, BR-10; C-05  
Release: dotnet-r2  

##### US-NET-043 — Submit the draft as an order with status Received

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 18 (from FT-NET-18)  
Parent: FT-NET-18  
Source: BR/NFR: BR-06; C-05  
Release: dotnet-r2  

As a customer user, I want to submit my draft so that it appears in Order Desk without anyone re-keying it, with the status Received. (source: BR-06, C-05)

Acceptance criteria:

* AC1. Given a valid draft of company 100 with 2 lines, when `ext-0001` (e-mail `buyer@example.test`) submits it, then one order is saved through `OrderService.Submit` with status Received, a new order number from `NextOrderNumber()`, the order date from the business clock (US-NET-022), and `CreatedBy` `buyer@example.test`; and the order is listed with status Received on the staff page `/Orders/Index?customerId=100`, so no one re-keys it. (source: BR-06, C-05, `OrderService.cs`)
* AC2. Given the order is saved, when the user is redirected, then the detail page of the new order opens with the message "Order <number> was created." and the draft is removed. (source: BR-06, `OrdersController.cs`)
* AC3. Given the user presses "Create order" a second time (double click or back button), when the second request arrives, then no second order is created, because the draft no longer exists and the user is sent to the list. This is the boundary. (source: BR-06, CS-16)
* AC4. Given the fake store throws while saving, when the user submits, then the error "Saving order <number> failed." is logged with the exception, the user sees the error page, no order exists, and the draft is still there so the user can try again. This is the failure case. (source: BR-06, `OrderService.cs`)
* AC5. Given `CreatedBy` holds 100 characters at most (`NVARCHAR(100)`), when the e-mail address has 101 characters, then the submit is refused with a message and nothing is saved. (source: BR-06, `database/001-schema.sql`)

##### US-NET-044 — Set the channel Portal on the server

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 18 (from FT-NET-18)  
Parent: FT-NET-18  
Source: BR/NFR: BR-10, NFR-08; CS-20  
Release: dotnet-r2  

As Order Desk staff, I want every order from the portal to carry the channel Portal (value 3) set by the server, so that portal orders are always identifiable and the share of portal orders (SM-01) is right. Today the channel comes from the form field `DraftOrderInput.Channel`. (source: BR-10, SM-01, `src/Northwind.OrderDesk.Web/Models/DraftOrderInput.cs`)

Acceptance criteria:

* AC1. Given a portal submit, when the order is saved, then `Order.Channel` is Portal (3) and the stored `Orders.Channel` is 3, and the audit row "Created" holds channel 3. (source: BR-10, NFR-08, `database/001-schema.sql`)
* AC2. Given a crafted portal request that posts `Channel=Phone` (0), when it is submitted, then the value is ignored and the saved channel is still Portal (3). This is the failure case. (source: BR-10)
* AC3. Given the portal draft form, when its HTML is read, then it has no channel field, and the portal uses its own input model without a `Channel` member. (source: BR-10, `Views/Orders/Draft.cshtml`)

##### US-NET-045 — Refuse a submit that breaks an order rule, with a clear message

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 18 (from FT-NET-18)  
Parent: FT-NET-18  
Source: BR/NFR: BR-06  
Release: dotnet-r2  

As a customer user, I want a clear message when my order cannot be placed, so that I know what to do. (source: BR-06)

Acceptance criteria:

* AC1. Given the customer of company 100 is inactive (`IsActive` false), when the user submits, then nothing is saved and the page says "Your company cannot place orders. Contact Northwind." (today `Submit` throws "Orders can only be placed for active customers."). (source: BR-06, `OrderService.cs`)
* AC2. Given a draft whose lines all have quantity 0, when the user submits, then nothing is saved and the page says "An order needs at least one line with a quantity." (source: BR-06, `OrderService.cs`)
* AC3. Given any refusal, when the page is shown, then the draft is kept and no stack trace is shown. This is the boundary. (source: BR-06)

#### FT-NET-19 — Staff see the order channel

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 19  
Parent: EP-NET-09  
Source: BR/NFR: BR-10  
Release: dotnet-r2  

##### US-NET-046 — Show the channel of every order to staff

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 19 (from FT-NET-19)  
Parent: FT-NET-19  
Source: BR/NFR: BR-10; CS-05  
Release: dotnet-r2  

As Order Desk staff, I want the staff order list and detail to show the channel (Phone, Email, OrderForm or Portal), so that I can see whether an order came through the portal or was entered by staff. (source: BR-10)

Acceptance criteria:

* AC1. Given four orders with the channels Phone (0), Email (1), OrderForm (2) and Portal (3), when staff open `/Orders/Index?customerId=100`, then the "Channel" column shows those four names and the detail page shows "Channel". (source: BR-10, `src/Northwind.OrderDesk.Web/Views/Orders/Index.cshtml`)
* AC2. Given a portal order, when staff open it, then they see the channel Portal and "Entered by" with the customer user's e-mail address. (source: BR-10)
* AC3. Given the staff views already show the channel today, when the port is done, then a test guards that the column is still present. This is the regression boundary. (source: BR-10, ES-19)

##### US-NET-047 — Stop staff from entering an order with the channel Portal

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 19 (from FT-NET-19)  
Parent: FT-NET-19  
Source: BR/NFR: BR-10  
Release: dotnet-r2  

As Order Desk staff, I want only portal orders to be able to carry the channel Portal, so that the portal share stays true. (source: BR-10, SM-01)

Acceptance criteria:

* AC1. Given the staff order-entry form offers Phone, E-mail and Order form only, when its HTML is read, then it has no Portal option. (source: BR-10, `Views/Orders/Draft.cshtml`)
* AC2. Given a crafted staff request that posts `Channel=Portal`, when it is submitted on the staff page, then it is refused with "Portal is set only for orders placed in the portal." and nothing is saved. This is the failure case. (source: BR-10)

### EP-NET-14 — Audit and measures

Tags: nw-workshop, track-dotnet  
Type: Feature  
MoSCoW: Must  
Rank: 20 (best feature rank, FT-NET-20)  
Parent: none  
Source: BR/NFR: NFR-08, BR-10, SM-01, SM-02, SM-03, SM-04; CS-10  
Release: features land in `dotnet-r2` (audit) and `dotnet-r3` (success measures); one feature is unplanned (an epic carries the track tag only)  

Every change to an order (who, what, when, channel) is recorded for 7 years. The audit table `OrderAudit` already holds the columns, but the channel is empty on every status change, the StockPilot export procedure writes no audit row and the import procedure can write false ones. This epic also gives staff the figures that the portal itself can produce for the success measures. (source: NFR-08, SM-01, SM-04, `database/001-schema.sql`, `database/003-stockpilot-exchange.sql`)

#### FT-NET-20 — Audit coverage for every order change

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 20  
Parent: EP-NET-14  
Source: BR/NFR: NFR-08, BR-10  
Release: dotnet-r2  

##### US-NET-048 — Record the channel on every status change

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 20 (from FT-NET-20)  
Parent: FT-NET-20  
Source: BR/NFR: NFR-08; CS-10  
Release: dotnet-r2  
Paired story (other track): PAIR-08, the Azure need is "backup and retention configuration" (US-AZ-046, US-AZ-058). The link is OPN-14. This story needs no backup setting.  

As the auditor, I want each status change made in Order Desk to be recorded with who, what, when and the channel, so that NFR-08 is met for status changes and not only for creation. Today `UpdateStatus` writes `Status:<x>` with the channel empty. (source: NFR-08, `src/Northwind.OrderDesk.Core/Data/SqlOrderDeskStore.cs`)

Acceptance criteria:

* AC1. Given `IOrderRepository.UpdateStatus(orderId, status, changedBy)` has no channel argument, when this story is done, then the member takes the channel of the change as one more argument and `SqlOrderDeskStore` passes it to the existing `InsertAudit(..., OrderChannel? channel)`. This changes a `Core` interface, so a decision record under `docs/architecture/` is written first (ES-19), and the fake `InMemoryOrderDesk` and its tests are updated with no assertion weakened. (source: NFR-08, ES-19, ES-18)
* AC2. Given a staff user changes a Received order that has the channel Phone to Confirmed, when the audit entries are read from the fake, then there is one entry with Action `Status:Confirmed`, `ChangedBy` equal to the staff user's name, a channel that is not empty (Phone, the stand-in of ASM-606) and a time in UTC. (source: NFR-08, ASM-15, ASM-606)
* AC3. Given the change is refused by the status rules (Delivered to Picking), when the call ends, then no audit entry is written. This is the failure case. (source: NFR-08, `OrderStatusRules.cs`)
* AC4. Given changes made by the StockPilot procedures are not made by Order Desk code, when this story is accepted, then it covers Order Desk code only. **OPEN (OPN-608, owner Lena Varga, Ahmed Benali):** how is a status change made by StockPilot recorded in the `Channel` column, because no `OrderChannel` value exists for StockPilot (ASM-15 says the channel is the channel of the change source)? (source: ASM-15, NFR-08)

##### US-NET-049 — Prove that every order change from the code is audited

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 20 (from FT-NET-20)  
Parent: FT-NET-20  
Source: BR/NFR: NFR-08, BR-10  
Release: dotnet-r2  
Paired story (other track): PAIR-08 (see US-NET-048).  

As the auditor, I want a test that fails when a code path changes an order without an audit entry, so that the 7-year trail stays complete as the portal adds new paths. (source: NFR-08)

Acceptance criteria:

* AC1. Given a portal order is submitted by `buyer@example.test`, when the audit entries of the fake are read, then there is one entry with Action `Created`, `ChangedBy` `buyer@example.test`, channel Portal (3) and a time in UTC. (source: NFR-08, BR-10, `SqlOrderDeskStore.cs`)
* AC2. Given a staff user changes the status of that order, when the audit entries are read, then there are two entries in all, `Created` and `Status:<new status>`. (source: NFR-08)
* AC3. Given the code that writes the `Orders` table is only `SaveNewOrder` and `UpdateStatus` (plus the two StockPilot procedures), when a new method that writes an order is added without an audit call (a scratch example), then the test or the review check fails. This is the failure case. (source: NFR-08)
* AC4. Given the audit time is written with `GETUTCDATE()`, when the audit entries are shown to staff or reported, then the time is labelled as UTC. (source: NFR-08, `SqlOrderDeskStore.cs`)

##### US-NET-050 — Make sure no code removes audit rows

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 20 (from FT-NET-20)  
Parent: FT-NET-20  
Source: BR/NFR: NFR-08  
Release: dotnet-r2  
Paired story (other track): PAIR-08 (see US-NET-048). The Azure half keeps backups and retention for the 7 years (US-AZ-046, US-AZ-058); this story only checks the code.  

As the auditor, I want a check that nothing in the code or the database scripts deletes, truncates or archives `dbo.OrderAudit`, so that the table is kept for 7 years. (source: NFR-08, `database/001-schema.sql`)

Acceptance criteria:

* AC1. Given no purge or archive logic exists today, when `src/` and `database/` are searched for `DELETE`, `TRUNCATE` and `DROP` on `OrderAudit`, then no match is found, and the check passes as a test. (source: NFR-08)
* AC2. Given a scratch script with `DELETE FROM dbo.OrderAudit`, when the check runs, then it fails and names the file. This is the failure case. (source: NFR-08)
* AC3. Given the 7-year rule, when the story is reviewed, then it states that retention of the data (backups and retention settings) belongs to the Azure track and is not tested here. **OPEN (OPN-14, owner Ahmed Benali):** who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). (source: NFR-08, OPN-14)

#### FT-NET-28 — Success-measure figures from the portal

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Should  
Rank: 28  
Parent: EP-NET-14  
Source: BR/NFR: none; SM-01, SM-02, SM-04  
Release: dotnet-r3  

##### US-NET-070 — Show staff the share of orders placed through the portal

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Should  
Rank: 28 (from FT-NET-28)  
Parent: FT-NET-28  
Source: BR/NFR: none; SM-01, BR-10  
Release: dotnet-r3  

As Lena Varga, I want a staff page that shows, for each month, the number of orders, the number with the channel Portal (value 3) and the share in percent, so that SM-01 (0 % today, 35 % six months after portal launch) can be read. (source: SM-01, BR-10, ASM-617)

Acceptance criteria:

* AC1. Given the fake store holds 100 orders in January 2028, of which 35 have the channel Portal, when staff open the page for that month, then it shows 100, 35 and 35.0 % (35 / 100, derived). (source: SM-01, `src/Northwind.OrderDesk.Core/Domain/OrderChannel.cs`)
* AC2. Given a month with no orders, when the page is shown, then it shows "no orders" and no division error. This is the boundary. (source: SM-01)
* AC3. Given the six-month period starts at general availability and the date is not decided, when the page is read, then it takes a start and end month from the user and does not hold a launch date. **OPEN (OPN-05, owner Lena Varga):** what are "portal launch" and general availability (dates), and are SM-01 to SM-04 measured from the pilot or from general availability? (source: SM-01, OPN-05, ASM-201)
* AC4. Given a customer user, when the user requests the page, then the response is HTTP 403. (source: BR-01)

##### US-NET-071 — Count portal order views and invoice downloads as inputs for SM-02 and SM-04

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Should  
Rank: 28 (from FT-NET-28)  
Parent: FT-NET-28  
Source: BR/NFR: none; SM-02, SM-04  
Release: dotnet-r3  

As Lena Varga, I want the portal to log one event when a customer opens an order and one when a customer downloads an invoice, so that self-service use can be counted per week next to the call and request counts that Northwind keeps elsewhere. (source: SM-02, SM-04, ASM-617)

Acceptance criteria:

* AC1. Given the in-memory log provider, when a customer of company 100 opens the detail of order 1001, then one Information event `PortalOrderViewed` is recorded with the company id and the date, and no order lines, prices or addresses. (source: SM-02, ASM-617)
* AC2. Given a customer downloads the invoice of a Delivered order, when the download succeeds, then one event `InvoiceDownloaded` is recorded with the company id and the date; when the download fails (HTTP 404), then no such event is recorded. This is the failure case. (source: SM-04, BR-07)
* AC3. Given the counts are only inputs, when this story is accepted, then it states that SM-02 (calls per week), SM-03 (lines needing correction) and the baseline of SM-04 (requests handled by staff) are counted outside the application. **OPEN (OPN-203, owner Lena Varga):** how are SM-02, SM-03 and SM-04 counted (call log, correction log, invoice-request log), and who records them? The business case gives baselines but no counting method. (source: SM-02, SM-03, SM-04, OPN-203)

#### FT-NET-31 — Audit gaps in the StockPilot SQL scripts

Tags: nw-workshop, track-dotnet  
Type: Feature  
MoSCoW: Must  
Rank: 31  
Parent: EP-NET-14  
Source: BR/NFR: NFR-08; C-03, CS-10  
Release: unplanned  

##### US-NET-075 — Audit the move from Confirmed to Picking in the export procedure

Tags: nw-workshop, track-dotnet  
Type: Feature  
MoSCoW: Must  
Rank: 31 (from FT-NET-31)  
Parent: FT-NET-31  
Source: BR/NFR: NFR-08; C-03, CS-10  
Release: unplanned  
Paired story (other track): PAIR-09, the Azure need is "host the StockPilot job and the SFTP path" (US-AZ-034 to US-AZ-039, US-AZ-063). The link is OPN-14 and OPN-18. This story is unplanned until **OPEN (OPN-14, owner Ahmed Benali):** who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken).  

As the auditor, I want the export procedure `usp_ExportConfirmedOrdersForStockPilot` to write an audit row for every order it moves from Confirmed to Picking, so that NFR-08 holds for that change. Today it updates `Status = 2` and `ExportedToStockPilot` with no audit row. (source: NFR-08, `database/003-stockpilot-exchange.sql`)

Acceptance criteria:

* AC1. Given three orders with Status 1 (Confirmed) and `ExportedToStockPilot` empty, when the changed procedure text is reviewed (a scripted text check is acceptable; no SQL Server is assumed, ASM-602), then it inserts one row into `dbo.OrderAudit` for each order it sets to Status 2, with Action `Status:Picking`, `ChangedBy` `StockPilot`, the channel per OPN-608 and `ChangedAt` `GETUTCDATE()`. (source: NFR-08, ASM-602)
* AC2. Given no order has Status 1, when the procedure runs, then it inserts no audit row. This is the boundary. (source: NFR-08)
* AC3. Given the file contract (`orders_<yyyymmdd>.csv`, the `;` delimiter, the columns OrderNumber, LineNumber, Sku, Quantity, DeliveryAddress, the 02:00 run) must not change, when the procedure text is compared with the current one, then the file name, delimiter, columns and the selection `Status = 1 AND ExportedToStockPilot IS NULL` are unchanged. (source: C-03, CS-10)

##### US-NET-076 — Write an audit row on import only for orders that changed

Tags: nw-workshop, track-dotnet  
Type: Feature  
MoSCoW: Must  
Rank: 31 (from FT-NET-31)  
Parent: FT-NET-31  
Source: BR/NFR: NFR-08; C-03, CS-10  
Release: unplanned  
Paired story (other track): PAIR-09 (see US-NET-075). The Azure backlog proposes the same condition for the Azure import job; which track owns the SQL text is OPN-14.  

As the auditor, I want the import procedure `usp_ImportShipmentsFromStockPilot` to write an audit row `Status:Shipped` only for an order whose status it changed, so that importing the same file twice adds no false rows. Today the update has the filter `o.Status = 2` but the audit insert has none. (source: NFR-08, `database/003-stockpilot-exchange.sql`)

Acceptance criteria:

* AC1. Given a file with orders A (Status 2) and B (Status 3, already Shipped), when the changed procedure text is reviewed, then the audit insert has the same condition as the update, so only A gets a row. (source: NFR-08, ASM-602)
* AC2. Given the same file is imported twice, when the audit rows are counted by the text check (a model of the two statements over a small table of rows), then the second import adds 0 rows. This is the failure case. (source: NFR-08)
* AC3. Given the file contract does not change, when the procedure text is compared with the current one, then the file name `shipments.csv`, the `;` delimiter, the header row skipped and the columns OrderNumber, ShippedAt, Carrier are unchanged. (source: C-03, CS-10)

### EP-NET-12 — Language and accessibility

Tags: nw-workshop, track-dotnet  
Type: Feature  
MoSCoW: Must  
Rank: 21 (best feature rank, FT-NET-21)  
Parent: none  
Source: BR/NFR: BR-11, NFR-07; OQ-02  
Release: features land in `dotnet-r2` (French, English and WCAG); Dutch is unplanned (an epic carries the track tag only)  

The portal is available in French and English from the first portal release and meets the Web Content Accessibility Guidelines (WCAG) 2.2 at level AA. Dutch, requested by Belgian customers, stays unplanned until OQ-02 is answered. (source: BR-11, NFR-07, OQ-02, ASM-18)

#### FT-NET-21 — French and English

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Should  
Rank: 21  
Parent: EP-NET-12  
Source: BR/NFR: BR-11; OQ-02  
Release: dotnet-r2  

##### US-NET-051 — Keep all portal text in French and English resource files

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Should  
Rank: 21 (from FT-NET-21)  
Parent: FT-NET-21  
Source: BR/NFR: BR-11; OQ-02  
Release: dotnet-r2  

As a customer user, I want the portal in French or English, so that I can use it in my language. (source: BR-11, ASM-18)

Acceptance criteria:

* AC1. Given every label, heading, button and message of the portal (including the messages written in the stories above), when the views and controllers are searched, then no portal text is written as a literal; each comes from a resource file with a French (`fr`) and an English (`en`) version. The staff screens stay in English (ASM-608). (source: BR-11, ASM-608)
* AC2. Given a key that exists in the English file but not in the French file (or the reverse), when the tests run, then a test fails and names the key. This is the failure case. (source: BR-11)
* AC3. Given the culture `nl` is requested, when a page is shown, then the default language French is used and no Dutch text is shown, because Dutch is not planned (OQ-02). This is the boundary. (source: BR-11, OQ-02, ASM-608)

##### US-NET-052 — Let the user choose the language and remember it

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Should  
Rank: 21 (from FT-NET-21)  
Parent: FT-NET-21  
Source: BR/NFR: BR-11  
Release: dotnet-r2  

As a customer user, I want to switch the language with a visible control and have it remembered, so that I do not choose it on every page. (source: BR-11)

Acceptance criteria:

* AC1. Given the user opens the portal for the first time with the browser language `en`, when the page is shown, then it is in English; with `fr`, French; with `de`, the default French. (source: BR-11, ASM-608)
* AC2. Given the user chooses English with the language control, when the user opens any other portal page later in the same browser, then it is in English. (source: BR-11)
* AC3. Given a stored language value `nl` or `xx` (a crafted value), when a page is shown, then the value is ignored and the default is used. This is the failure case. (source: BR-11)

##### US-NET-053 — Show statuses, dates and amounts in the chosen language

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Should  
Rank: 21 (from FT-NET-21)  
Parent: FT-NET-21  
Source: BR/NFR: BR-11, BR-04  
Release: dotnet-r2  

As a customer user, I want the six statuses, the dates and the amounts shown in my language, so that I read them naturally. (source: BR-11, BR-04)

Acceptance criteria:

* AC1. Given the language French, when the six statuses are shown, then the texts are Reçue, Confirmée, En préparation, Expédiée, Livrée and Annulée (a proposal for Sofie Peeters to confirm, ASM-608); given English, they are Received, Confirmed, Picking, Shipped, Delivered and Cancelled. The stored values 0, 1, 2, 3, 4 and 9 do not change. (source: BR-04, BR-11, ASM-608)
* AC2. Given the note "Picking and Shipped are updated once a night." of US-NET-037, when the language is French, then the note is shown in French. (source: BR-04, BR-11)
* AC3. Given a total of 1,176.00, when it is shown, then the amount has two decimals, the currency EUR, a comma as the decimal separator in French and a point in English. (source: BR-11)
* AC4. Given the code decides on the status value, when it is reviewed, then no code compares the translated text. This is the boundary. (source: BR-04)

#### FT-NET-22 — WCAG 2.2 level AA

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 22  
Parent: EP-NET-12  
Source: BR/NFR: NFR-07  
Release: dotnet-r2  

##### US-NET-054 — Make the list and detail pages meet WCAG 2.2 level AA

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 22 (from FT-NET-22)  
Parent: FT-NET-22  
Source: BR/NFR: NFR-07  
Release: dotnet-r2  

As a customer user who uses a keyboard, a screen reader or a magnifier, I want the order list and the order detail to be accessible, so that I can use the portal. (source: NFR-07)

Acceptance criteria:

* AC1. Given the order table, when it is checked, then it has header cells (`th` with a scope) and a caption or heading (WCAG 1.3.1), and the status is written as text and not only as a colour (1.4.1). (source: NFR-07, ASM-611)
* AC2. Given the page colours, when the contrast is computed, then normal text has at least 4.5 to 1 and large text at least 3 to 1 (1.4.3), and the page works at 200 % zoom and at a width of 320 CSS pixels without sideways scrolling (1.4.4, 1.4.10). (source: NFR-07, ASM-611)
* AC3. Given a keyboard only, when the user goes through the list, the paging links, the language control and a "Copy to new order" button, then every control can be reached and used in a logical order (2.1.1), the focus is visible (2.4.7) and is not hidden behind other content (2.4.11). (source: NFR-07, ASM-611)
* AC4. Given each page, when its source is read, then it has a unique `<title>` (2.4.2) and the `lang` attribute equals the chosen language, `fr` or `en` (3.1.1). (source: NFR-07, ASM-611)
* AC5. Given buttons and links, when their size is measured, then each target is at least 24 by 24 CSS pixels (2.5.8). This is the boundary; a 20 by 20 pixel button fails. (source: NFR-07, ASM-611)
* AC6. Given the automated checker (**OPEN (OPN-604, owner Ahmed Benali):** which automated accessibility checker does the team use, and who does the manual review?), when it runs on both pages in both languages, then it reports no violation at levels A and AA. (source: NFR-07, OPN-604)

##### US-NET-055 — Make the order form and the messages accessible

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 22 (from FT-NET-22)  
Parent: FT-NET-22  
Source: BR/NFR: NFR-07  
Release: dotnet-r2  

As a customer user, I want the draft order form, the sign-in messages and the error messages to be accessible, so that I can place an order without a mouse or without sight. (source: NFR-07)

Acceptance criteria:

* AC1. Given the draft form, when it is checked, then every input has a visible label tied to it (3.3.2) and each quantity field has an accessible name that includes the product name (4.1.2). (source: NFR-07, ASM-611)
* AC2. Given the user enters a quantity of "abc", when the form is refused, then the error is written in text next to the field, tied to it, and announced to a screen reader (3.3.1, 3.3.3); the user's other entries are kept. This is the failure case. (source: NFR-07, ASM-611)
* AC3. Given the delivery address is already known from the copied order, when the draft is shown, then it is filled in and the user is not asked to type it again (3.3.7). (source: NFR-07, ASM-611)
* AC4. Given the portal adds no puzzle, code-copying or memory test of its own to sign in (3.3.8), when the sign-in is reviewed, then the portal part has none; the page of the identity provider is checked when the provider is chosen (OPN-06). (source: NFR-07, OPN-06, ASM-611)

##### US-NET-056 — Put the accessibility check in the definition of done

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Feature  
MoSCoW: Must  
Rank: 22 (from FT-NET-22)  
Parent: FT-NET-22  
Source: BR/NFR: NFR-07  
Release: dotnet-r2  

As the product owner, I want every portal story to run the accessibility check before it is accepted, so that NFR-07 is not left to the end. (source: NFR-07)

Acceptance criteria:

* AC1. Given a portal story changes a page, when it is reviewed, then the automated check and a keyboard-only walk-through of that page in French and in English are recorded as done. (source: NFR-07, OPN-604)
* AC2. Given a deliberately broken sample page (an image without a text alternative, a button of 20 by 20 CSS pixels), when the check runs, then it fails. This is the failure case that proves the check can fail. (source: NFR-07, ASM-611)

#### FT-NET-30 — Dutch language

Tags: nw-workshop, track-dotnet  
Type: Feature  
MoSCoW: Should  
Rank: 30  
Parent: EP-NET-12  
Source: BR/NFR: BR-11; OQ-02  
Release: unplanned  

##### US-NET-073 — Add Dutch resource files and the Dutch language choice

Tags: nw-workshop, track-dotnet  
Type: Feature  
MoSCoW: Should  
Rank: 30 (from FT-NET-30)  
Parent: FT-NET-30  
Source: BR/NFR: BR-11; OQ-02  
Release: unplanned  

As a Belgian customer user, I want the portal in Dutch, so that I can use it in my language. This story stays unplanned until **OPEN (OPN-06, owner Ahmed Benali for OQ-01, Lena Varga for OQ-02 and OQ-03):** OQ-01 identity provider, OQ-02 Dutch in the first release and OQ-03 customer administrators for all customers are answered before `dotnet-r2` or `dotnet-r3` approval, or kept open. (source: BR-11, OQ-02, ASM-18)

Acceptance criteria:

* AC1. Given the resource files of US-NET-051, when the Dutch file `nl` is added, then it holds every key of the English file (the test of US-NET-051 AC2 now covers three languages) and the language control offers Dutch. (source: BR-11)
* AC2. Given the browser language `nl`, when the portal is opened for the first time, then it is shown in Dutch; given a key is missing in Dutch, then the test fails and names it. This is the failure case. (source: BR-11)

##### US-NET-074 — Show statuses, dates and amounts in Dutch

Tags: nw-workshop, track-dotnet  
Type: Feature  
MoSCoW: Should  
Rank: 30 (from FT-NET-30)  
Parent: FT-NET-30  
Source: BR/NFR: BR-11, BR-04; OQ-02  
Release: unplanned  

As a Belgian customer user, I want the six statuses and the amounts in Dutch, so that I read them naturally. (source: BR-11, BR-04)

Acceptance criteria:

* AC1. Given the language Dutch, when the six statuses are shown, then each has a Dutch text confirmed by Sofie Peeters (the texts are not written here because the sources do not give them), and the stored values 0, 1, 2, 3, 4 and 9 do not change. (source: BR-04, BR-11, ASM-18)
* AC2. Given a total of 1,176.00, when it is shown in Dutch, then it has two decimals, the currency EUR and a comma as the decimal separator. This is the boundary. (source: BR-11)

### EP-NET-15 — Performance proof

Tags: nw-workshop, track-dotnet  
Type: Enabler  
MoSCoW: Must  
Rank: 23 (best feature rank, FT-NET-23)  
Parent: none  
Source: BR/NFR: NFR-02; CS-03, CS-05  
Release: features land in `dotnet-r2` (an epic carries the track tag only)  

The order list and the order detail respond in under 2 seconds for 95 % of requests (NFR-02). The proof uses a provisional load model that is a placeholder and not a source figure (ASM-10). (source: NFR-02, ASM-10, CS-03)

#### FT-NET-23 — Response-time proof for the order list and detail

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 23  
Parent: EP-NET-15  
Source: BR/NFR: NFR-02; CS-03, CS-05  
Release: dotnet-r2  

##### US-NET-057 — Generate repeatable load data

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 23 (from FT-NET-23)  
Parent: FT-NET-23  
Source: BR/NFR: NFR-02; CS-05  
Release: dotnet-r2  

As a .NET developer, I want a generator that fills the fake store with orders sized like Northwind's volume, so that response times can be measured with data of the right size. The sample data has only 4 customers and 6 products and cannot be used. (source: NFR-02, CS-05, `database/002-sample-data.sql`)

Acceptance criteria:

* AC1. Given a fixed seed, 1,150 customers and 2,300 products (CS-05), when the generator runs for 24 months (104 weeks) at 1,900 orders and 14,000 lines per week, then it creates 197,600 orders (1,900 x 104, derived) with about 7.4 lines per order (14,000 / 1,900, derived). (source: CS-05, NFR-02)
* AC2. Given the largest customer is not known (**OPEN (OPN-17, owner Ahmed Benali):** what is the largest 24-month order list of one customer?), when the generator adds one customer with 500 orders in the window, then the stand-in value 500 is used and recorded as ASM-612. (source: OPN-17, ASM-612)
* AC3. Given the same seed is used twice, when the data is compared, then it is identical. This is the boundary for repeatable runs. (source: NFR-02)

##### US-NET-058 — Prove the 2-second response time for 95 % of list and detail requests

Tags: nw-workshop, track-dotnet, dotnet-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 23 (from FT-NET-23)  
Parent: FT-NET-23  
Source: BR/NFR: NFR-02; CS-03  
Release: dotnet-r2  

As the IT Manager, I want a repeatable test that measures the response time of the order list and the order detail under the provisional load, so that NFR-02 is shown before the pilot. (source: NFR-02, ASM-10)

Acceptance criteria:

* AC1. Given the provisional load model of 175 concurrent users (about 115 portal users and the 60 internal peak users, ASM-10) and the data of US-NET-057, when the test sends list and detail requests at that concurrency for 60 seconds (a stand-in duration, ASM-612) to the in-process host, then the 95th percentile response time of each page is under 2,000 ms. (source: NFR-02, ASM-10, ASM-612)
* AC2. Given the 95th percentile is 2,000 ms or more, when the test ends, then it fails and records the three slowest requests. This is the failure case. (source: NFR-02)
* AC3. Given the in-memory fake has no database delay, when the result is read, then it says that it measures the application code only. **OPEN (OPN-605, owner Ahmed Benali):** where can the response-time test run against a real SQL Server instance (a local SQL Server container is not assumed)? The real peak concurrency and request profile are **OPEN (OPN-08, owner Ahmed Benali):** real peak concurrency and request profile for the portal (NFR-01 and NFR-02 tests). (source: NFR-02, OPN-08, OPN-605)
* AC4. Given the list query is `WHERE CustomerId = @customerId AND OrderDate >= @fromDate ORDER BY OrderDate DESC` and the index is `IX_Orders_Customer_Date (CustomerId, OrderDate DESC)`, when the query text and the index are compared in review, then the filter and the order match the index key. (source: NFR-02, `database/001-schema.sql`, `SqlOrderDeskStore.cs`)

### EP-NET-10 — Invoices

Tags: nw-workshop, track-dotnet  
Type: Feature  
MoSCoW: Should  
Rank: 24 (best feature rank, FT-NET-24)  
Parent: none  
Source: BR/NFR: BR-07; SM-04, CS-11, CS-14  
Release: features land in `dotnet-r3` (an epic carries the track tag only)  

A customer user downloads the PDF invoice of a Delivered order. The finance system writes one PDF per invoice to `\\NWFS01\invoices\{year}\{invoiceNumber}.pdf` (about 120 GB). Where the PDFs live in Azure is an Azure decision (OPN-04); this track reads them through a configured source. (source: BR-07, CS-08, CS-11, CS-14, ASM-05)

#### FT-NET-24 — Invoice source and year rule

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Enabler  
MoSCoW: Should  
Rank: 24  
Parent: EP-NET-10  
Source: BR/NFR: BR-07; CS-11, CS-14  
Release: dotnet-r3  

##### US-NET-059 — Read invoices through a configured invoice source

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Enabler  
MoSCoW: Should  
Rank: 24 (from FT-NET-24)  
Parent: FT-NET-24  
Source: BR/NFR: BR-07; CS-14  
Release: dotnet-r3  
Paired story (other track): PAIR-04, the Azure need is "storage or connectivity for the 120 GB of invoices" (US-AZ-040, US-AZ-041, US-AZ-042, US-AZ-043). The link is OPN-04 and OPN-19. This story uses a temporary folder and a fake source and does not need the share or any storage account.  

As a .NET developer, I want invoices read through an interface (`IInvoiceSource`) that is configured by setting, so that the source can be a folder today and storage in Azure later without a code change in the controllers. (source: CS-14, BR-07)

Acceptance criteria:

* AC1. Given `InvoiceStore` builds `{InvoiceSharePath}\{year}\{invoiceNumber}.pdf` and opens it with `File.OpenRead`, when the folder implementation of `IInvoiceSource` is written, then it keeps that layout and a test with a temporary folder (the stand-in for the share, ASM-602) finds the file `2026/INV-1001.pdf` for invoice `INV-1001` and year 2026. (source: CS-11, CS-14, `src/Northwind.OrderDesk.Core/Invoices/InvoiceStore.cs`)
* AC2. Given an invoice number such as `..\secret` or `a/b`, when it is requested, then it is refused with "Invoice number contains invalid characters." and no file is opened, as `InvoiceStore` does today. This is the failure case. (source: CS-14, `InvoiceStore.cs`)
* AC3. Given a fake in-memory implementation of `IInvoiceSource` that serves one PDF (the stand-in for Azure storage), when the download action runs with that fake, then it works with no change in the controller. (source: CS-14, ASM-602)
* AC4. Given the setting `InvoiceSharePath` is empty and the folder source is chosen, when the application starts, then start-up fails with a message that names `InvoiceSharePath`. (source: ES-15)

##### US-NET-060 — Make the invoice-year rule one named, tested place

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Enabler  
MoSCoW: Should  
Rank: 24 (from FT-NET-24)  
Parent: FT-NET-24  
Source: BR/NFR: BR-07; CS-11  
Release: dotnet-r3  
Paired story (other track): PAIR-04 (see US-NET-059).  

As a .NET developer, I want the choice of the year folder to sit in one place with tests, so that the answer from Finance changes one method. Today the `Invoice` action passes the order date, so the folder is the order year, and the schema holds no invoice date. (source: CS-11, `src/Northwind.OrderDesk.Web/Controllers/OrdersController.cs`, `database/001-schema.sql`)

Acceptance criteria:

* AC1. Given the current rule uses the year of the order date (`OrderYear`), when an order dated 2026-12-30 has invoice `INV-1001` and the file is in folder `2026`, then the file is found. (source: CS-11, ASM-20)
* AC2. Given the same order whose invoice was written in January 2027 into folder `2027` (the risk of ASM-20), when it is requested, then the result is "not found" (HTTP 404) and a Warning is logged that names the invoice number and the folder year. This documents the known gap and is the boundary. (source: ASM-20, CS-11)
* AC3. Given the rule is one method with its tests, when the answer of OPN-19 arrives, then only that method and its tests change. **OPEN (OPN-19, owner Julien Moreau):** the invoice-year rule (see ASM-20), and whether the finance system can write to Azure storage. (source: CS-11, OPN-19, ASM-20)

#### FT-NET-25 — Invoice download

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Should  
Rank: 25  
Parent: EP-NET-10  
Source: BR/NFR: BR-07; SM-04  
Release: dotnet-r3  

##### US-NET-061 — Download the PDF invoice of a Delivered order

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Should  
Rank: 25 (from FT-NET-25)  
Parent: FT-NET-25  
Source: BR/NFR: BR-07; SM-04, P-05  
Release: dotnet-r3  
Paired story (other track): PAIR-04 (see US-NET-059).  

As a customer user, I want to download the PDF invoice of a Delivered order, so that I do not ask Northwind staff by e-mail (about 120 requests a week today). (source: BR-07, P-05)

Acceptance criteria:

* AC1. Given order 1001 of company 100 has the status Delivered and the invoice number `INV-1001`, and the fake invoice source holds a small PDF (a stand-in file that starts with `%PDF`), when `ext-0001` chooses "Download invoice INV-1001", then the response is HTTP 200 with the content type `application/pdf`, the file name `INV-1001.pdf` and the bytes of that file. (source: BR-07, `OrdersController.cs`)
* AC2. Given an order of company 200, when `ext-0001` requests its invoice, then the response is HTTP 404 (US-NET-029). (source: BR-01, BR-07)
* AC3. Given an order that is Shipped (not Delivered) or has an empty invoice number, when its detail page is shown, then there is no download link, and a direct request returns HTTP 404. This is the boundary. (source: BR-07, `OrdersController.cs`)

##### US-NET-062 — Handle an invoice that is missing or cannot be read

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Should  
Rank: 25 (from FT-NET-25)  
Parent: FT-NET-25  
Source: BR/NFR: BR-07  
Release: dotnet-r3  
Paired story (other track): PAIR-04 (see US-NET-059).  

As a customer user, I want a clear message when the invoice is not available, and no internal server name in it, so that I know to contact Northwind. (source: BR-07, CS-14)

Acceptance criteria:

* AC1. Given a Delivered order whose invoice file is not in the source, when the user asks for it, then the page says "The invoice is not available yet. Contact Northwind." (HTTP 404) and one Warning is logged with the invoice number. (source: BR-07)
* AC2. Given the source throws an error (the share cannot be reached, simulated by the fake), when the user asks for it, then the user sees the generic error page (HTTP 500), the error is logged, and the page and the log message shown to the user do not contain a path such as `\\NWFS01\invoices`. This is the failure case. (source: BR-07, CS-14)

### EP-NET-11 — Customer administration

Tags: nw-workshop, track-dotnet  
Type: Feature  
MoSCoW: Should  
Rank: 26 (best feature rank, FT-NET-26)  
Parent: none  
Source: BR/NFR: BR-08; OQ-03  
Release: features land in `dotnet-r3` (an epic carries the track tag only)  

A customer administrator invites and removes users of their own company. The scope is written for any customer; whether administrators exist for every customer or only for large ones is open (OQ-03). (source: BR-08, OQ-03)

#### FT-NET-26 — Customer administration

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Should  
Rank: 26  
Parent: EP-NET-11  
Source: BR/NFR: BR-08; OQ-03  
Release: dotnet-r3  

##### US-NET-063 — Let staff designate a customer administrator

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Should  
Rank: 26 (from FT-NET-26)  
Parent: FT-NET-26  
Source: BR/NFR: BR-08; OQ-03  
Release: dotnet-r3  

As Order Desk staff, I want to mark a linked user as the administrator of a company, so that the company can manage its own users. (source: BR-08, ASM-613)

Acceptance criteria:

* AC1. Given user `ext-0001` is linked to customer 100, when staff mark the user as administrator, then the directory shows the flag for `ext-0001` and for no other user. (source: BR-08, ASM-613)
* AC2. Given a user who is not an administrator, when the user requests an administration page, then the response is HTTP 403. (source: BR-08, BR-01)
* AC3. Given no rule limits administrators to large customers, when a company has 0 or 2 administrators, then the code accepts both, because the scope is not decided. **OPEN (OPN-06, owner Ahmed Benali for OQ-01, Lena Varga for OQ-02 and OQ-03):** OQ-01 identity provider, OQ-02 Dutch in the first release and OQ-03 customer administrators for all customers are answered before `dotnet-r2` or `dotnet-r3` approval, or kept open. This is the boundary. (source: BR-08, OQ-03, OPN-06)

##### US-NET-064 — Show an administrator the users of their own company

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Should  
Rank: 26 (from FT-NET-26)  
Parent: FT-NET-26  
Source: BR/NFR: BR-08  
Release: dotnet-r3  

As a customer administrator, I want a list of the users of my company, so that I know who has access. (source: BR-08)

Acceptance criteria:

* AC1. Given company 100 has users `ext-0001` and `ext-0003` and company 200 has `ext-0002`, when the administrator of company 100 opens the page, then it lists the e-mail addresses of `ext-0001` and `ext-0003` and not that of `ext-0002`. (source: BR-08, BR-01)
* AC2. Given the request carries `customerId=200`, when the page is shown, then the value is ignored and company 100's users are shown. This is the failure case. (source: BR-08, BR-01)

##### US-NET-065 — Let an administrator invite a user of their own company

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Should  
Rank: 26 (from FT-NET-26)  
Parent: FT-NET-26  
Source: BR/NFR: BR-08; CS-12  
Release: dotnet-r3  

As a customer administrator, I want to invite a colleague by e-mail address, so that the colleague can sign in and see our company's orders. (source: BR-08)

Acceptance criteria:

* AC1. Given the administrator of company 100 enters `new.user@example.test`, when the invitation is sent, then an invitation entry for company 100 exists with that address and the fake mail sender (`IMailSender`) records one message to that address; the mail settings are `SmtpHost`, `SmtpPort` and `OrderConfirmationFrom`. How the identity provider itself invites a person is provider-specific and stays unplanned (OQ-01); the stand-in is the entry in the user directory. (source: BR-08, CS-12, ASM-602, OQ-01)
* AC2. Given the person later signs in (with the test handler) with the same e-mail address, when the portal links the sign-in, then the user is linked to company 100. (source: BR-08, ASM-609)
* AC3. Given an address that is not a valid e-mail address, when the administrator submits it, then it is refused with a message and nothing is sent. (source: BR-08)
* AC4. Given the address is already linked to company 200, when company 100's administrator invites it, then it is refused with "This e-mail address cannot be used." (no mention of the other company), and company 200's link stays. This is the boundary of one company per user. (source: BR-08, BR-01, ASM-609)

##### US-NET-066 — Let an administrator remove a user of their own company

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Should  
Rank: 26 (from FT-NET-26)  
Parent: FT-NET-26  
Source: BR/NFR: BR-08  
Release: dotnet-r3  

As a customer administrator, I want to remove a user of my company, so that a colleague who has left cannot see our orders. (source: BR-08)

Acceptance criteria:

* AC1. Given `ext-0003` is linked to company 100, when the administrator of company 100 removes the user, then the link is deleted, the user's next request returns HTTP 403 with "Your account is not linked to a company. Contact Northwind." (US-NET-027), and the user's draft is removed from the draft store. (source: BR-08, BR-01)
* AC2. Given the administrator is the only administrator of company 100, when the administrator tries to remove themself, then it is refused with a message. This is the boundary. (source: BR-08)
* AC3. Given a crafted request that removes `ext-0002` (company 200), when the administrator of company 100 sends it, then the response is HTTP 404 and company 200's link is unchanged. This is the failure case. (source: BR-08, BR-01)
* AC4. Given an invitation or a removal, when the log is read, then it holds one Information entry with who, what and when and with the company id. (source: BR-08)

### EP-NET-13 — Shipped e-mail

Tags: nw-workshop, track-dotnet  
Type: Feature  
MoSCoW: Could  
Rank: 27 (best feature rank, FT-NET-27)  
Parent: none  
Source: BR/NFR: BR-09; CS-12  
Release: features land in `dotnet-r3` (an epic carries the track tag only)  

A customer user receives an e-mail when an order changes to Shipped. The status Shipped is set by the StockPilot import procedure in SQL, not by Order Desk code, so the code has to find out. The relay `smtp.northwind.local` on port 25 is used today without authentication, and no code in `src/` sends mail. (source: BR-09, CS-10, CS-12, `database/003-stockpilot-exchange.sql`)

#### FT-NET-27 — E-mail when an order is Shipped

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Could  
Rank: 27  
Parent: EP-NET-13  
Source: BR/NFR: BR-09; CS-12  
Release: dotnet-r3  

##### US-NET-067 — Find the orders that became Shipped

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Could  
Rank: 27 (from FT-NET-27)  
Parent: FT-NET-27  
Source: BR/NFR: BR-09; CS-10  
Release: dotnet-r3  
Paired story (other track): PAIR-05, the Azure need is "a reachable e-mail relay or service" (US-AZ-070, unplanned). The link is OPN-04, OPN-11 and OPN-16. This story uses a fake order source and does not need the relay.  

As a .NET developer, I want the code to find the orders that have become Shipped since the last check, so that a notification can be sent. (source: BR-09, CS-10)

Acceptance criteria:

* AC1. Given Shipped is set by the SQL procedure `usp_ImportShipmentsFromStockPilot` and not by `OrderService`, when a new interface `IShippedOrderSource` (so that `IOrderRepository` is not changed) returns the orders that became Shipped and are not yet notified, then a fake source returns order 1001 once, and after it is marked as notified it is not returned again. (source: BR-09, CS-10, ASM-602)
* AC2. Given the import can write two `Status:Shipped` audit rows for one order (the re-import gap, OPN-14), when the fake holds two such rows for order 1001, then the order is returned once. This is the boundary. (source: NFR-08, OPN-14)
* AC3. Given how the code learns of Shipped and where the "notified" marker lives are not decided, when the story is built, then both stay behind `IShippedOrderSource` so that either choice can be put in without changing the callers, and the choice is recorded as **OPEN (OPN-606, owner Ahmed Benali):** how does Order Desk learn that an order became Shipped (polling the table or the audit rows, or a change in the SQL), and where is the "already notified" marker kept without a second order database (C-05)? (source: BR-09, C-05, OPN-606)

##### US-NET-068 — Send the Shipped e-mail to the users of the company

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Could  
Rank: 27 (from FT-NET-27)  
Parent: FT-NET-27  
Source: BR/NFR: BR-09; CS-12  
Release: dotnet-r3  
Paired story (other track): PAIR-05 (see US-NET-067).  

As a customer user, I want an e-mail when one of my company's orders changes to Shipped, so that I do not have to look at the portal. (source: BR-09)

Acceptance criteria:

* AC1. Given order 1001 of company 100 became Shipped and `ext-0001` (`buyer@example.test`) is linked to company 100, when the check runs, then the fake `IMailSender` records one message to `buyer@example.test` from the setting `OrderConfirmationFrom` (`orderdesk@northwind.example`), through `SmtpHost` and `SmtpPort` (25, no authentication, as the relay works today), that holds the order number, the word Shipped and a link to the order page in the portal, in the user's language (French or English), and no prices. (source: BR-09, CS-12, `src/Northwind.OrderDesk.Web/Web.config`)
* AC2. Given the recipients are not decided, when the check runs for a company with two linked users, then the stand-in sends one message to each linked user. **OPEN (OPN-607, owner Lena Varga):** which users of the company receive the Shipped e-mail: the user who placed the order, all users of the company, or those who chose it? (source: BR-09, OPN-607)
* AC3. Given a company with no linked user, when the check runs, then no message is sent and no error is raised. This is the boundary. (source: BR-09)
* AC4. Given the relay and the sender are not settled, when the Shipped e-mail is built, then it sends only through the `IMailSender` seam with the settings `SmtpHost`, `SmtpPort` and `OrderConfirmationFrom`, and no relay name is fixed in code, so that any answer can be put in by configuration; the questions stay open: **OPEN (OPN-04, owner Ahmed Benali, Julien Moreau):** are invoice PDFs moved to Azure or read over VPN, and is the SMTP relay `smtp.northwind.local` reachable from Azure? **OPEN (OPN-11, owner Ahmed Benali):** should the Shipped e-mail (BR-09) use the existing relay or a new service? **OPEN (OPN-16, owner Ahmed Benali):** CS-12 says order confirmations go through the SMTP relay, but no code in `src/` sends mail; which system sends them, and does BR-09 reuse it? (source: CS-12, OPN-04, OPN-11, OPN-16)

##### US-NET-069 — Never let a failed e-mail block the order, and send it once

Tags: nw-workshop, track-dotnet, dotnet-r3  
Type: Feature  
MoSCoW: Could  
Rank: 27 (from FT-NET-27)  
Parent: FT-NET-27  
Source: BR/NFR: BR-09  
Release: dotnet-r3  
Paired story (other track): PAIR-05 (see US-NET-067).  

As Order Desk staff, I want a failed e-mail to leave the order and the pages unaffected, and each order to produce one e-mail, so that customers get no duplicates. (source: BR-09)

Acceptance criteria:

* AC1. Given the fake sender throws an error for order 1001, when the check runs, then one Error is logged with the order number and no e-mail body, the order status and the portal pages are unaffected, and the order stays "not notified" so the next check tries again. This is the failure case. (source: BR-09, ES-16)
* AC2. Given the check runs twice with no new Shipped order, when the messages are counted, then one message exists for order 1001. This is the boundary. (source: BR-09)
* AC3. Given confirmation e-mails for new orders (CS-12) are not in the code, when this story is accepted, then it adds no confirmation e-mail. (source: CS-12, OPN-16)

## 5. Items not yet planned

These items carry only the track tag and no release tag. They stay unplanned until the question that blocks them is answered. (source: ES-31)

| Feature | Stories | Epic | MoSCoW | Rank | Why it is not planned | What plans it |
|---|---|---|---|---|---|---|
| FT-NET-29 Provider-specific identity configuration | US-NET-072 | EP-NET-07 | Must | 29 | The customer identity provider is not decided (OQ-01). It does not block `dotnet-r2`, which builds against the provider-neutral sign-in with a test handler. | OPN-06 answered, then Lena Varga and Ahmed Benali assign a release. |
| FT-NET-30 Dutch language | US-NET-073, US-NET-074 | EP-NET-12 | Should | 30 | OQ-02 (Dutch in the first release) is not answered. | OPN-06 answered for OQ-02, then Lena Varga assigns a release. |
| FT-NET-31 Audit gaps in the StockPilot SQL scripts | US-NET-075, US-NET-076 | EP-NET-14 | Must | 31 | The owner of the fix in the Order Desk SQL scripts is not decided (OPN-14); the Azure track may take it (PAIR-09). | OPN-14 answered. |

Not .NET items (shown only so the reader knows where they are): BR-13, NFR-01, NFR-03, NFR-06, C-01 to C-04, C-06 and SM-07 are in [backlog-azure.md](./backlog-azure.md). BA-03 identifiers are out of scope here. (source: BC section 4, ES-06)

## 6. Assumptions table

Owner can confirm each one. IDs up to 24 and the 200s are reused unchanged (copied from the research artifact and [product-requirements.md](./product-requirements.md)). IDs 601 to 620 are new in this file. ASM-701 is copied unchanged from [backlog.md](./backlog.md). (source: ES-03)

| ID | Assumption | Owner |
|---|---|---|
| ASM-01 | **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | Lena Varga |
| ASM-02 | Code changes go to `track-dotnet`; hosting, data, network and IaC go to `track-azure`; shared needs are split per ES-30. | Ahmed Benali |
| ASM-04 | Staff Entra sign-in is a `track-dotnet` story; the Azure-side prerequisites are `track-azure` stories. | Ahmed Benali |
| ASM-05 | `track-azure` owns invoice and SMTP connectivity and storage; `track-dotnet` owns code. | Ahmed Benali, Julien Moreau |
| ASM-10 | Provisional load model: portal peak of about 10 % of 1,150 active customers at once (about 115) plus the 60 internal peak users (CS-03), about 175 at once. A placeholder, not a source figure. | Ahmed Benali |
| ASM-13 | Enabler stories trace to CS and ES items; the traceability table shows "no BR/NFR" for them. | Lena Varga |
| ASM-14 | Git tags `product/<track>-r<n>` are written as "pending approval"; none is created (the folder is not a Git repository). | Lena Varga |
| ASM-15 | NFR-08 "channel" means the channel of the change source (Portal, staff channel or StockPilot) on every status change, not only at creation. | Lena Varga |
| ASM-16 | The portal lives inside the existing `Web` project (ES-13); a new project only with a decision record. | Ahmed Benali |
| ASM-17 | Portal statuses for customers use the existing six statuses unchanged. | Lena Varga |
| ASM-18 | French and English ship with the first portal release; Dutch is unplanned until OQ-02 is answered. | Lena Varga, Sofie Peeters |
| ASM-19 | Release dates are indicative. | Marc Dubois, Lena Varga |
| ASM-20 | The folder year in `\\NWFS01\invoices\{year}` is the invoice year; the code uses the order year. | Julien Moreau |
| ASM-23 | NFR are Must in the release that first exposes them (the business case gives NFR no priority). | Lena Varga |
| ASM-201 | The six-month period of SM-01 to SM-04 starts at the general-availability date of `dotnet-r3`, not at the pilot. SM-04 is read only once BR-07 ships in `dotnet-r3`. | Lena Varga |
| ASM-601 | The business time zone is Central European Time, the zone named in NFR-01 and CS-21. It is held in the setting `BusinessTimeZoneId`, with the stand-in value `Europe/Paris`. The sources do not name a zone identifier. | Ahmed Benali |
| ASM-602 | Acceptance criteria are checked with stand-ins: in-memory fakes (`InMemoryOrderDesk`, `RecordingLogger`), an in-process test host, test authentication handlers, configuration values, temporary folders, fake mail and invoice sources, and a text check of SQL scripts. A local SQL Server container is not assumed and nothing is deployed (ES-27). | Ahmed Benali |
| ASM-603 | The CI build only builds, tests and publishes; it never deploys (deploy is the Azure track, CS-19). It runs on Windows, macOS and Linux runners. The artefact name `orderdesk-web` is a stand-in until OPN-506 is answered. | Ahmed Benali |
| ASM-604 | `IErrorLogger` stays as the logging seam of `Core` and its implementation is written over `ILogger<T>`, so domain types and test fakes keep their shape (ES-19). Removing the seam needs a decision record. | Ahmed Benali |
| ASM-605 | The draft order is kept server-side per signed-in user behind an interface (`IDraftOrderStore`). The draft has no order id and no order number, so it is not a second order database (C-05), and it needs no cache service (ES-21). | Ahmed Benali |
| ASM-606 | Until OPN-608 is answered, the channel recorded on a status change made by staff in Order Desk is the channel of the order itself. | Lena Varga |
| ASM-607 | The order list page size is 25 rows (setting `OrderListPageSize`), a stand-in value. The sources give none. | Lena Varga |
| ASM-608 | The default portal language is French (customers are in France, Belgium and Luxembourg); the staff screens stay in English. The French status words Reçue, Confirmée, En préparation, Expédiée, Livrée and Annulée are a proposal. The sources give none. | Sofie Peeters, Lena Varga |
| ASM-609 | A customer user is identified by a stable unique identifier and an e-mail address from the identity provider, and is linked to exactly one company. The `CreatedBy` of a portal order is the user's e-mail address. | Ahmed Benali |
| ASM-610 | A customer does not see the channel, the staff identity (`CreatedBy`) or the StockPilot export date of an order. BR-10 gives the channel to staff only. | Lena Varga |
| ASM-611 | The WCAG 2.2 success-criterion numbers and thresholds in the accessibility stories (for example 1.4.3 contrast 4.5 to 1, 2.5.8 target size 24 by 24 CSS pixels) come from the published WCAG 2.2 text. They are platform knowledge and are not in the sources. | Ahmed Benali |
| ASM-612 | Load-proof stand-ins: the largest customer has 500 orders in the 24-month window, the test runs for 60 seconds, and the data generator uses a fixed seed. The sources give none. | Ahmed Benali |
| ASM-613 | Northwind staff designate the administrator of a customer company; there is no self-service way to become one. | Lena Varga |
| ASM-614 | A product that is inactive is left out when an order is copied in the portal, with a notice. If it becomes inactive before submit, the submit is refused for that line and nothing is saved. The pricing rule that throws for an inactive product is not changed (CS-20). | Lena Varga |
| ASM-615 | The portal pages sit in an area named `Portal` under the path `/portal` in the existing `Web` project. | Ahmed Benali |
| ASM-616 | The user-name claim issued by the staff identity provider becomes the signed-in user's name, and is the value stored in `CreatedBy` and `ChangedBy`. | Ahmed Benali |
| ASM-617 | SM-01 is read as orders with `Channel` = 3 over all orders of a month, by order date. The portal's inputs to SM-02 and SM-04 are log events; the call and request counts are kept outside the application. | Lena Varga |
| ASM-618 | The database access uses the `Microsoft.Data.SqlClient` package on `net10.0`, whose connection object accepts a Microsoft Entra access token. Platform knowledge, not in the sources. | Ahmed Benali |
| ASM-619 | Staff sign-in uses the OpenID Connect protocol with the settings `Authentication:Staff:Authority` and `Authentication:Staff:ClientId`. Customer sign-in, if it uses the same protocol, uses `Authentication:Customer:Authority` and `Authentication:Customer:ClientId`. Platform knowledge, not in the sources. | Ahmed Benali |
| ASM-620 | A request for an order of another company gets the same HTTP 404 as a request for an order that does not exist, and one Warning is logged. | Ahmed Benali |
| ASM-701 | A story carries its own MoSCoW line, which is never higher than its feature's. In `backlog-dotnet.md` every story equals its feature (76 of 76); in `backlog-azure.md` three stories are one step lower (US-AZ-012, US-AZ-023, US-AZ-057, each Should under a Must feature). This index reads both files as they are. | Lena Varga |
| ASM-901 | Windows authentication against the on-premises Active Directory domain `NORTHWIND` (CS-04) may not work from an Azure platform-service host without further setup, for example a change of sign-in. This is not verified. | Ahmed Benali |

## 7. OPEN table

Each question has the person who can answer it. IDs up to 19, the 200s, OPN-03 and OPN-506 are reused unchanged (copied from the research artifact, [product-requirements.md](./product-requirements.md), [backlog.md](./backlog.md) and [backlog-azure.md](./backlog-azure.md)). IDs 601 to 608 are new in this file. OPN-505 is copied from [backlog-azure.md](./backlog-azure.md), OPN-701 from [backlog.md](./backlog.md), and OPN-802 and OPN-803 from [traceability.md](./traceability.md). (source: ES-04)

| ID | Open question | Owner |
|---|---|---|
| OPN-01 | **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | Lena Varga |
| OPN-02 | Who owns CS-13 to CS-17 and Entra staff sign-in changes? Must `azure-r1` run the existing .NET Framework 4.8 build unmodified? Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-03 | Where does the 20-customer portal pilot (`dotnet-r2`) run: on the on-premises `NWWEB01`, in the `azure-r1` test environment, or in `azure-r3` production? May the pilot depend on the Azure test environment, and what is the Azure cutover date inside Q2 2027? The `dotnet-r2` stories need no hosting to be built and verified; the answer sets the pilot date. | Marc Dubois, Ahmed Benali |
| OPN-04 | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? | Ahmed Benali, Julien Moreau |
| OPN-05 | What are "portal launch" and general availability (dates)? Are SM-01 to SM-04 measured from the pilot or from general availability? | Lena Varga |
| OPN-06 | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) |
| OPN-08 | Real peak concurrency and request profile for the portal (NFR-01 and NFR-02 tests). | Ahmed Benali |
| OPN-09 | Which tool receives the published backlog (Azure DevOps, GitHub or Jira, ES-39) and which participant prefix applies (ES-28)? | Lena Varga |
| OPN-10 | Where does the user-to-company mapping live without a second order database (C-05): Order Desk database tables or the identity provider? | Ahmed Benali |
| OPN-11 | Should the Shipped e-mail (BR-09) use the existing relay or a new service? | Ahmed Benali |
| OPN-12 | Cross-track, `track-azure` from `track-dotnet`: which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-14 | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). | Ahmed Benali |
| OPN-16 | CS-12 says order confirmations go through the SMTP relay, but no code in `src/` sends mail. Which system sends them, and does BR-09 reuse it? | Ahmed Benali |
| OPN-17 | What is the largest 24-month order list of one customer (rows per customer), so paging and the NFR-02 test can be sized? | Ahmed Benali |
| OPN-18 | Hosting of the Antwerp-side SFTP and sync after the SQL host disappears (the sync is a Windows task on `NWSQL01` today), and the owner of the exact file contract. | Ahmed Benali (with Pieter Janssens as warehouse contact) |
| OPN-19 | The invoice-year rule (see ASM-20), and whether the finance system can write to Azure storage. | Julien Moreau |
| OPN-201 | Once OPN-06 is answered, which release carries the Azure side of customer identity? It is unplanned today. | Ahmed Benali |
| OPN-203 | How are SM-02, SM-03 and SM-04 counted (call log, correction log, invoice-request log), and who records them? The business case gives baselines but no counting method. | Lena Varga |
| OPN-505 | If the target database stays in UTC, who changes the code that uses `DateTime.Now` and `GETDATE()` (a `track-dotnet` change), and in which release? See also OPN-601 (track-dotnet, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. | Ahmed Benali |
| OPN-506 | What does the `.NET` build hand to the deploy pipeline (artefact name and format)? | Ahmed Benali |
| OPN-601 | Does the price-agreement validity check (the database function `GETDATE()` in `SqlOrderDeskStore`) stay on database time, or does the application supply "today", and who changes it? Pricing results must not change (CS-20). See also OPN-505 (track-azure, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. | Ahmed Benali |
| OPN-602 | Which continuous-integration tool and which definition syntax does the team use for the build of US-NET-005? | Ahmed Benali |
| OPN-603 | Where is the draft order kept in production (a table in `NorthwindOrders` or another place), without a second order database (C-05) and without a cache service (ES-21)? | Ahmed Benali |
| OPN-604 | Which automated accessibility checker does the team use, and who does the manual keyboard and screen-reader review (NFR-07)? | Ahmed Benali |
| OPN-605 | Where can the response-time test (NFR-02) run against a real SQL Server instance? A local SQL Server container is not assumed. | Ahmed Benali |
| OPN-606 | How does Order Desk learn that an order became Shipped (polling the table or the audit rows, or a change in the SQL), and where is the "already notified" marker kept without a second order database (C-05)? | Ahmed Benali |
| OPN-607 | Which users of a company receive the Shipped e-mail (BR-09): the user who placed the order, all users of the company, or those who chose it? | Lena Varga |
| OPN-608 | How is a status change made by StockPilot recorded in the audit `Channel` column, since no `OrderChannel` value exists for StockPilot (ASM-15)? | Lena Varga, Ahmed Benali |
| OPN-701 | OPN-505 and OPN-601 ask the same question and now cross-refer; should they be merged into one item with one owner? | Ahmed Benali |
| OPN-802 | No story cites SM-03 (order lines needing correction). Should a story be added in `dotnet-r3` to count corrected lines, or is SM-03 measured outside the product? OPN-203 separately asks how it is counted. | Lena Varga |
| OPN-803 | Does US-NET-044 (set the Portal channel on the server) also support BR-06? The .NET coverage table lists it as OPEN, but its `Source:` line cites BR-10, NFR-08 and CS-20 only. Confirm, and make the line and the table agree. | Lena Varga |

### 7.1 Cross-reference: direction of the cross-track OPEN items

The direction wording is the wording of section 8 of [backlog.md](./backlog.md), which lists all 13 cross-track OPEN items of both tracks; only the items that a .NET release file lists are repeated here. "`track-X` to `track-Y`" and "`track-X` from `track-Y`" both mean that track X needs the answer that track Y holds; "both" means each track needs the other. These items are not conditions: no .NET release waits for another track. (source: ES-31)

| OPN | Cross-reference: direction only, as written in backlog.md section 8 | Listed in |
|---|---|---|
| OPN-02 | `track-azure` and `track-dotnet` | `dotnet-r1` |
| OPN-03 | `track-dotnet` to `track-azure` | `dotnet-r2` |
| OPN-04 | `track-dotnet` to `track-azure` (`azure-r2`, `azure-r3`); `track-dotnet` from `track-azure` (`dotnet-r3`) | `dotnet-r3` |
| OPN-06 | `track-azure` and `track-dotnet` | `dotnet-r2`, `dotnet-r3` |
| OPN-11 | `track-dotnet` from `track-azure` | `dotnet-r3` |
| OPN-12 | `track-azure` from `track-dotnet` | `dotnet-r1` |
| OPN-14 | `track-azure` and `track-dotnet` | `dotnet-r2` |
| OPN-16 | `track-dotnet` from `track-azure` | `dotnet-r3` |
| OPN-19 | `track-dotnet` to `track-azure` (`azure-r2`); `track-dotnet` and `track-azure` (`dotnet-r3`) | `dotnet-r3` |
| OPN-201 | `track-azure` from `track-dotnet` | `dotnet-r2` |
| OPN-506 | `track-azure` and `track-dotnet` (`azure-r1`); `track-azure` from `track-dotnet` (`dotnet-r1`) | `dotnet-r1` |

OPN-01 and OPN-05 are business decisions owned by Lena Varga, not cross-track items. OPN-18 (PAIR-09) is held on the Azure side and no .NET release lists it. (source: ES-31)

## 8. Coverage of identifiers by story

Input for [traceability.md](./traceability.md). Only identifiers that the .NET track covers are listed. The status words are those of [traceability.md](./traceability.md) (section 1): **Covered**, **Partly covered** and **Not covered**. A story is listed when its `Source:` line cites the identifier; the lists follow the `Source:` lines. Where this track shares an identifier with `track-azure`, the row says ".NET part", and the status is that of the whole identifier in traceability.md. Story numbers are `US-NET-nnn`. (source: ES-06)

| Identifier | Planned stories | Unplanned stories | Status (as in traceability.md) | What is covered, and what is not |
|---|---|---|---|---|
| BR-01 | `dotnet-r2`: 025, 026, 027, 028, 029, 030, 031 | none | Partly covered | Customer sign-in and company scoping on the server; provider-neutral. The identity provider is not chosen (OQ-01, OPN-06), so the provider settings (US-NET-072) are unplanned. |
| BR-02 | `dotnet-r2`: 032, 033 | none | Covered | Last 24 months, date, status, total, paged. |
| BR-03 | `dotnet-r2`: 034, 035 | none | Covered | Lines, quantities, prices, delivery address, status; staff identity hidden. |
| BR-04 (.NET part) | `dotnet-r2`: 031, 036, 037, 053 | 074 | Partly covered | Six statuses with the freshness statement of ASM-01; "always up to date" cannot be met as written; OPEN OPN-01. Dutch status words (US-NET-074) are unplanned. The Azure alert story US-AZ-039 is supporting. |
| BR-05 | `dotnet-r2`: 030, 038, 039, 040 | none | Covered | Copy, change, remove; inactive product handled per line (ASM-614). |
| BR-06 | `dotnet-r2`: 043, 045 | none | Covered | Order appears in Order Desk with status Received, no re-keying. US-NET-044 (channel) does not cite BR-06 and is not listed here; whether it also supports BR-06 is OPEN (OPN-803). |
| BR-07 | `dotnet-r3`: 059, 060, 061, 062 | none | Partly covered | Download for Delivered orders. The invoice year rule is OPEN (OPN-19) and can change the download path; the invoice store is the Azure decision (OPN-04). |
| BR-08 | `dotnet-r3`: 063, 064, 065, 066 | none | Partly covered | Written for any customer; whether administrators exist for every customer or only for large ones is OPEN (OQ-03, OPN-06) and may change the stories. |
| BR-09 | `dotnet-r3`: 067, 068, 069 | none | Partly covered | The .NET side is planned (Could). The e-mail relay or service is unplanned (OPN-04, OPN-11, OPN-16); recipients and detection OPEN (OPN-607, OPN-606). |
| BR-10 | `dotnet-r2`: 035, 044, 046, 047, 049; `dotnet-r3`: 070 (supporting) | none | Covered | Server-set `Portal` channel; staff see the channel. |
| BR-11 | `dotnet-r2`: 051, 052, 053 | 073, 074 | Partly covered | French and English only; Dutch unplanned (OQ-02, OPN-06). |
| BR-12 | `dotnet-r2`: 034, 041, 042 | none | Covered | Negotiated price shown; pricing rules unchanged (CS-20). |
| NFR-02 | `dotnet-r2`: 033, 057, 058 | none | Partly covered | 2 seconds for 95 % under the provisional load (ASM-10); database time needs a real SQL Server test (OPN-605); real load OPN-08, OPN-17. |
| NFR-04 (.NET part) | `dotnet-r1`: 019, 020, 021; `dotnet-r2`: 023, 025, 026, 027 | 072 | Partly covered | Staff Entra sign-in code; customer sign-in provider-neutral. The Azure side is in `track-azure` (PAIR-01); provider-specific work unplanned. |
| NFR-05 (.NET part) | `dotnet-r1`: 010, 011, 012 | none | Covered | No secret in code or files; the Azure side is Key Vault and managed identity (PAIR-02). |
| NFR-07 | `dotnet-r2`: 054, 055, 056 | none | Covered | WCAG 2.2 level AA; checker OPEN (OPN-604). |
| NFR-08 (.NET part) | `dotnet-r1`: 020; `dotnet-r2`: 044, 048, 049, 050 | 075, 076 | Partly covered | Audit coverage in code; the StockPilot SQL gaps are unplanned (OPN-14, OPN-608); retention is the Azure side (PAIR-08). |
| C-05 | `dotnet-r1`: 017; `dotnet-r2`: 023, 024, 027, 030, 043 | none | Covered | One order store; no second order database. |
| C-03 (.NET part) | `dotnet-r2`: 037 | 075, 076 | Covered | No story changes StockPilot or its file contract; the .NET side only protects it. |
| SM-01 | `dotnet-r3`: 070 | none | Covered (as a measure) | Share of orders with `Channel` = 3; start date OPEN (OPN-05, ASM-201). |
| SM-02 | `dotnet-r3`: 071 | none | Partly covered | Portal view events only; call counts are kept outside the application (OPN-203). |
| SM-03 | none | none | Not covered (measure, no story) | No story cites SM-03. The counting method is not defined (OPN-203). Whether a story is needed is OPEN (OPN-802). |
| SM-04 | `dotnet-r3`: 061, 071 | none | Partly covered | Invoice download events only; staff-handled request counts are outside the application (OPN-203). |

Business-case open questions (not coverage statuses): OQ-01 has a decision story (`dotnet-r2`: 023, 025; unplanned: 072; provider-neutral build). OQ-02 is kept open (`dotnet-r2`: 051; unplanned: 073, 074; Dutch not planned). OQ-03 is kept open (`dotnet-r3`: 063; scope written for any customer). (source: BC section 7, OPN-06)

Shared and other-track identifiers, with the reason (source: BC section 4, ES-06):

* BR-13, C-01, C-02, C-04, C-06 and SM-07 are covered by the Azure track ([backlog-azure.md](./backlog-azure.md)); no .NET story covers them.
* NFR-01 (availability) is covered by the Azure track. The .NET track supports it only through the restart-safe draft store (US-NET-017 AC2, `dotnet-r1`) and the portal's lack of in-process state; it has no story of its own.
* NFR-03 (EU data) and NFR-06 (RPO and RTO) are covered by the Azure track. The .NET track has no story for them.
* NFR-09, BR-14 to BR-19, C-07, C-08, SM-05, SM-06, OQ-04, OQ-05, P-06 and ES-32 to ES-37 belong to BA-03 (`track-power-platform`) and are out of scope.

## 9. Summary counts

Counted from the item blocks above. (source: ES-30, ES-31)

| Measure | Count |
|---|---|
| Epics | 15 (7 Enabler, 8 Feature). Epics carry the track tag only. |
| Features | 31: `dotnet-r1` 9, `dotnet-r2` 14, `dotnet-r3` 5, unplanned 3. By type: 13 Enabler, 18 Feature. By MoSCoW: Must 23, Should 7, Could 1. |
| Stories | 76: `dotnet-r1` 22, `dotnet-r2` 36, `dotnet-r3` 13, unplanned 5. |
| Stories by MoSCoW | Must 57, Should 16, Could 3. |
| Stories by type | Enabler 29, Feature 47. |
| Stories by release and MoSCoW | `dotnet-r1`: Must 21, Should 1. `dotnet-r2`: Must 33, Should 3. `dotnet-r3`: Should 10, Could 3. Unplanned: Must 3, Should 2. |

(source: ES-30, ES-31)
