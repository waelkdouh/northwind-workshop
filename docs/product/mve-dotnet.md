# MVE-NET-01 (Minimum Viable Experiment) — Can the existing Order Desk code move to .NET 10 and serve a customer portal safely?

## 1. Document control

| Field | Value |
|---|---|
| Title | MVE-NET-01: .NET technical-reuse experiment for business area BA-02 (Ordering and customer self-service) |
| Abbreviations used | Identifier prefixes: BR business requirement, NFR non-functional requirement, C constraint, SM success measure, OQ open question, P problem, CS current-state statement, ES engineering standard, ASM assumption, OPN open item (all from `knowledge-docs` or the product requirements document). Origin codes G, Q and X in section 12 are identifiers from the research notes of this run. Other terms: IT information technology, COO chief operating officer, SQL Structured Query Language, SDK software development kit, CET Central European Time, UTC Coordinated Universal Time, EUR euro, SHA-256 a 256-bit Secure Hash Algorithm checksum, IaC infrastructure as code, GA general availability, TBC to be confirmed, MVP minimum viable product, AI artificial intelligence, MSTest the Microsoft unit-test framework (source: ES-01) |
| Related documents | [product-requirements.md](product-requirements.md) (sections 9, 12 and 16), [mve-azure.md](mve-azure.md) (the sibling experiment for business area BA-01) |
| Experiment ID and label | `MVE-NET-01`, label `track-dotnet`. An experiment is not a backlog item, so it carries no release tag (source: ES-30, ES-31) |
| Version | 0.1 draft |
| Date | 2026-11-25 (25 November 2026) |
| Owner | Lena Varga, Head of Customer Operations and product owner. The author is the Experiment Designer agent, which ran without a human interview (source: knowledge-docs/business-case.md section 5) |
| Status | Draft for review — not approved. Business case status: Approved for discovery. Not yet approved for build. |
| Experiment status | **Designed — not executed. No result is claimed.** Nothing is built, deployed or tagged (source: ES-27) |
| Revision | 0.1 draft, 2026-11-25: "reused" rows ASM-02, ASM-09, ASM-12, OPN-05, OPN-06 and OPN-10 aligned to the README master register wording; a research-file path removed from the OPN-10 origin cell. MVE-NET-01 gate, tests and results unchanged. |
| Revision history | Version 0.1 draft, 2026-11-25: first version. One gate wording (ASM-202); SQL-level scoping desk review added as M11; NFR-03 citation corrected to NFR-04; research-note identifiers removed |
| Scope | BA-02 only (source: BA-02) |
| Sources read | `knowledge-docs/business-case.md`, `knowledge-docs/current-state.md`, `knowledge-docs/engineering-standards.md`; code and database files under `src/` and `database/` named in each statement; the research notes of this run (working files outside `docs/`) |

Minimum Viable Experiment (MVE): the smallest test that can prove an assumption wrong before the team commits to build. Acronyms are spelled at first use (source: ES-01).

### In short

* **The question.** Can the existing `Core` code (domain, pricing, order service) move to `net10.0` and serve a customer-only portal, with pricing unchanged and one company never seeing another company's orders? (source: C-05, CS-20, ES-14, BR-01)
* **Why now.** Every Must portal feature (BR-01 to BR-06, BR-10, BR-12) stands on this answer. The business case is not yet approved for build, so this is the cheapest moment to find out (source: BR-01..BR-06, BR-10, BR-12, business case status).
* **How.** On one developer's Mac, in a scratch copy outside `src/`. No server, no database, no cloud resource, no customer (source: ES-27).
* **Pass or fail.** All 28 existing tests pass with unchanged assertions, pricing code untouched, and a new company-scoping test and a server-set channel test pass, and a desk review of the SQL queries finds every order-reading query filtered by customer id (or listed). A pricing assertion that must change, or a second order store, is a fail (source: ES-18, CS-20, C-05).
* **Time box.** 5 working days, no cloud cost (**ASSUMPTION**, ASM-401 and ASM-402) (source: ASM-401, ASM-402, ES-27).
* **What it drives.** A go, adjust or stop recommendation to the product owner. MVE-NET-01 rehearses the `dotnet-r1` modernisation. A PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` content is revisited before `dotnet-r2` is approved. It is a gate inside the .NET track and never a wait on another track (**ASSUMPTION**, ASM-202) (source: ASM-202, ASM-09).

## 2. Business area and sources

| Item | What it says | Source |
|---|---|---|
| BA-02 Ordering and customer self-service | The Customer Portal and the Order Desk application that serves it, plus the upgrade of Order Desk that the portal depends on. Delivered on the .NET track; code changes go to this track (**ASSUMPTION**, ASM-02). | BA-02, ASM-02 |
| BR-01 | A customer user signs in and sees only the orders of their own company. Must. | BR-01 |
| BR-06 | A submitted portal order appears in Order Desk without re-keying, with status Received. Must. | BR-06 |
| BR-10 | Staff can see whether an order came through the portal or was entered by staff. Must. | BR-10 |
| BR-12 | The portal shows each customer's negotiated price, not the list price. Must. | BR-12 |
| C-05 | The portal reuses Order Desk as the single source of truth. No second order database. | C-05 |
| NFR-08 | Every order change (who, what, when, channel) is recorded for 7 years. | NFR-08 |
| CS-01, CS-02 | Order Desk runs on .NET Framework 4.8. The three projects (`Core`, `Web`, `Tests`) use the old non-SDK project format. | CS-01, CS-02 |
| CS-18 | The unit tests use MSTest v1 taken from the Visual Studio installation, so they only run inside Visual Studio on the build machine. | CS-18 |
| CS-20 | Pricing rules live in `PricingService.cs`, are covered by unit tests, and must not change during the move. | CS-20 |
| ES-14, ES-18, ES-19 | Use SDK-style projects on `net10.0`. All tests run with `dotnet test src/Northwind.OrderDesk.sln`; a test may be adapted to a new framework but its assertions must not be weakened. Modernise in place. | ES-14, ES-18, ES-19 |
| ES-27 | Nothing is deployed from this workshop. | ES-27 |

Facts read in the code:

* `Core` still targets `v4.8` with explicit `<Compile Include>` lines and a `System.Configuration` reference (source: src/Northwind.OrderDesk.Core/Northwind.OrderDesk.Core.csproj).
* `SqlOrderDeskStore` and the default `InvoiceStore` constructor read `ConfigurationManager` (source: src/Northwind.OrderDesk.Core/Data/SqlOrderDeskStore.cs, src/Northwind.OrderDesk.Core/Invoices/InvoiceStore.cs, CS-17).
* `EventLogErrorLogger` writes to the Windows Event Log (source: src/Northwind.OrderDesk.Core/Logging/EventLogErrorLogger.cs, CS-15).
* The web action `Orders/Index(int customerId)` takes the company from the request, and `Web.config` only denies anonymous users (`<deny users="?" />`). No company check exists (source: src/Northwind.OrderDesk.Web/Controllers/OrdersController.cs, src/Northwind.OrderDesk.Web/Web.config, BR-01).
* The order channel is bound from the form field `Channel` (source: src/Northwind.OrderDesk.Web/Models/DraftOrderInput.cs, src/Northwind.OrderDesk.Web/Controllers/OrdersController.cs, BR-10). `OrderChannel.Portal` already exists (source: src/Northwind.OrderDesk.Core/Domain/OrderChannel.cs).
* `OrderService.CopyOrder` already refuses an order of another customer, and `PricingService.PriceOrder` already refuses an order that does not belong to the given customer. `GetOrder(orderId)` has no company check (source: src/Northwind.OrderDesk.Core/Services/OrderService.cs, src/Northwind.OrderDesk.Core/Pricing/PricingService.cs, src/Northwind.OrderDesk.Core/Data/IOrderRepository.cs).

## 3. Why this is the riskiest assumption

### The assumption

**ASSUMPTION (ASM-12):** the riskiest assumption of BA-02 is technical reuse. The existing `Core` code can be moved to `net10.0` and made portal-ready: all 28 existing tests pass with unchanged assertions (source: CS-18, CS-20, ES-18), pricing is unchanged (source: CS-20), and a one-company access scoping test passes, backed by a desk review that every order-reading SQL query filters by company (source: BR-01, C-05).

### What breaks if it is false

| If this turns out false | What breaks | Source |
|---|---|---|
| A pricing assertion has to change to make the tests pass on `net10.0` | Customers would see a different price from the one Order Desk charges. The rule "pricing must not change" is broken, and BR-12 cannot be trusted. | CS-20, BR-12, ES-18 |
| `Core` cannot be modernised in place | The modernisation release (`dotnet-r1`) must be re-planned. Every Must portal story waits, because the portal reuses `Core` on `net10.0`. | ES-14, ES-19, BR-01..BR-06, BR-10, BR-12, ASM-09 |
| Company scoping needs a second order store | C-05 is broken. A copy of orders is a second source of truth. | C-05, BR-01 |
| Company scoping cannot be enforced on the server | Today any signed-in user can read any company's data by changing an id. A portal with this flaw leaks customer data (**privacy risk**, NFR-04, BR-01). | BR-01, NFR-04, C-05, src/Northwind.OrderDesk.Web/Controllers/OrdersController.cs |
| The channel cannot be set on the server | Staff cannot trust the "portal or staff" flag, and the audit record of the channel is wrong. SM-01 (35 % of orders through the portal) cannot be measured. | BR-10, NFR-08, SM-01, src/Northwind.OrderDesk.Web/Models/DraftOrderInput.cs |

### Why it ranks first

* It sits under all eight Must business requirements of BA-02: BR-01 to BR-06, BR-10 and BR-12 (source: BR-01..BR-06, BR-10, BR-12, ASM-09).
* It can be tested with no customer, no server and no database, so it follows ES-27 (source: ES-27, src/Northwind.OrderDesk.Tests/Fakes/InMemoryOrderDesk.cs).
* Finding a failure now costs days. Finding it after the portal is half built costs a release (source: ASM-09).

### The alternate risk that was not chosen

The alternate risk is **customer adoption and identity**: will customers use portal reorder at the scale of SM-01, and which identity provider will they sign in with (source: SM-01, OQ-01, NFR-04)?

It was not chosen for three reasons.

1. It cannot be tested without customer access. A clickable-prototype test needs 5 to 8 customer users (an author's estimate, ASM-408), and access to customers is not confirmed (**OPEN**, OPN-05) (source: SM-01, OPN-05).
2. The identity provider is a decision, not an experiment: the options are Microsoft Entra External ID or invitations into the Northwind tenant, and nobody has decided (source: OQ-01, OPN-06).
3. Which of the two risks is the primary MVE is a choice made by the author, not a source fact. The product owner can overrule it (**ASSUMPTION**, ASM-12) (source: ASM-12).

The result of this MVE stays valid whatever OQ-01 decides, because the test supplies the signed-in company as a plain input and does not depend on an identity provider (**ASSUMPTION**, ASM-406) (source: ASM-406, OQ-01).

## 4. Hypothesis

> We believe that the existing `Northwind.OrderDesk.Core` code can move to `net10.0` and serve a customer-scoped portal as the single source of truth (C-05), without changing pricing behaviour (CS-20) or weakening any test assertion (ES-18), and that the portal can enforce one-company access (BR-01) and set the `Portal` channel on the server (BR-10).
> We will test this by moving `Core` and `Tests` to `net10.0` in a scratch copy, running the 28 existing tests, and adding scoping, channel and price-parity tests over `InMemoryOrderDesk`.
> We will know we are right when all 28 tests pass with unchanged assertions, no pricing code or pricing assertion changed, and every added test passes. We will know we are wrong when a pricing assertion must change, or `Core` needs a second order store.
> (source: C-05, CS-20, ES-14, ES-18, BR-01, BR-10, src/Northwind.OrderDesk.Tests/Fakes/InMemoryOrderDesk.cs)

| Component | Content | Source |
|---|---|---|
| What (expected outcome) | `Core` runs on `net10.0` with the same behaviour and a server-side company scope | ES-14, ES-19, BR-01 |
| Who (target system) | `Core` domain, pricing and order service; the future portal as its caller | C-05 |
| Which (variable under test) | Target framework, the three configuration and logging seams, one scoping layer, one fixed channel | CS-15, CS-17, BR-10 |
| How much | 28 of 28 tests, 0 changed pricing lines, 9 scoping checks, 4 channel inputs and 2 price-parity customers all passing (thresholds in section 7) | CS-18, CS-20 |
| Why | Every Must portal story stands on this answer | BR-01..BR-06, BR-10, BR-12 |

## 5. Vetting, red flags and risks

### Vetting

| Question | Answer | Source |
|---|---|---|
| Does it make business sense? | Yes. It protects the pilot with 20 customers in Q2 2027 and the "pricing must not change" rule. The sponsor is Marc Dubois, COO; the backlog owner is Lena Varga. | business case section 8 (timeline), CS-20, business case section 5 |
| Is the problem statement crisp? | Yes. One yes-or-no question with one test per claim. | section 4 |
| Responsible AI and privacy | No AI model is involved. The privacy risk is one customer seeing another customer's orders, which is what the scoping test targets. The test uses only the synthetic customers and orders in `InMemoryOrderDesk`. No real customer data and no secret is used (source: NFR-05, NFR-04, src/Northwind.OrderDesk.Tests/Fakes/InMemoryOrderDesk.cs). | BR-01, NFR-04, NFR-05 |
| Are the next steps clear? | Yes. Pass, pivot and fail each lead to a named decision (section 9). The IT team of 6 knows .NET and SQL Server, so it can act on the result (source: C-06). | C-06 |

### Red flag check

| Red flag | Present? | Note |
|---|---|---|
| Demo or prototype | No | The scratch code is thrown away. It is a test, not a demo. |
| Production code expected | No | Scratch code is not production code. The real change is the backlog work of `dotnet-r1` (source: ES-19). |
| Skipping ahead | No | The experiment runs before build approval, not after. |
| Solved problem | Partly | .NET upgrades are common, but this code base has a pricing rule that must not change and no company scoping, so the answer is not known (source: CS-20, src/Northwind.OrderDesk.Web/Controllers/OrdersController.cs). |
| Mini-MVP | No | There is no user interface and no deployment. |
| No end users | **Yes, accepted** | This is a technical-feasibility MVE, so the end users are not part of it. The customer-adoption alternate covers end users and waits for customer access (OPN-05). |
| Low commitment, no next steps, no follow-through | No | Section 9 names the decision and its owner. The IT team named in C-06 acts on it. |
| Show without teach | No | The IT team runs it with a second reviewer, so more than one person can repeat it (**ASSUMPTION**, ASM-403). |

### Risks

| Risk | Effect | Handling | Source |
|---|---|---|---|
| The tests cannot be run on a Mac with the old framework reference | The baseline cannot be proven locally | Run on the new framework. The baseline on the build machine is checked separately (OPN-405). | CS-18 |
| Some of the 7 `[ExpectedException]` attributes have no direct equivalent in the new framework | Edits to the test files that look like weakening | Each such change is listed one by one and judged against the whitelist in section 7. | src/Northwind.OrderDesk.Tests/OrderServiceTests.cs, src/Northwind.OrderDesk.Tests/OrderStatusRulesTests.cs, src/Northwind.OrderDesk.Tests/PricingServiceTests.cs, ES-18 |
| Package download is blocked on the runner's machine | The experiment cannot start | Check before day 1 (OPN-401). | ES-14 |
| A pass is mistaken for proof of the whole move | False confidence | Section 6 lists what the MVE does not prove. | ES-27 |
| Criteria drift after seeing results | Rationalised pass | Section 7 is agreed before the run. A change after the run starts is recorded as divergence, never a silent replacement. | ES-18 |

## 6. Method (local only, nothing deployed)

**Environment.** One macOS machine with the .NET software development kit (SDK) 10.0.403, the version that `dotnet --list-sdks` listed on the author's machine on 2026-11-25 (derived). `tools/ready.sh` checks only that some 10.x SDK is present (source: tools/ready.sh, ES-14). The `Web` project uses `System.Web` and cannot build on macOS, so the MVE tests only `Core` and `Tests` (source: src/Northwind.OrderDesk.Web/Northwind.OrderDesk.Web.csproj, CS-01, CS-02). Nothing is deployed, and no connection string or secret is used (source: ES-27, NFR-05).

**Baseline to record before changing anything (read only).**

| Test class | Tests | Source |
|---|---:|---|
| `OrderServiceTests` | 9 | src/Northwind.OrderDesk.Tests/OrderServiceTests.cs |
| `OrderStatusRulesTests` | 4 | src/Northwind.OrderDesk.Tests/OrderStatusRulesTests.cs |
| `PricingServiceTests` | 15 | src/Northwind.OrderDesk.Tests/PricingServiceTests.cs |
| **Total `[TestMethod]`** | **28** | CS-18, CS-20 |

* `OrderServiceTests`: `CopyOrderCopiesProductsAndQuantitiesButNotPrices`, `CopyOrderRefusesAnotherCustomersOrder`, `SubmitPricesNumbersAndSavesTheOrder`, `SubmitRemovesZeroQuantityLinesAndRenumbers`, `SubmitUsesDefaultDeliveryAddressWhenNoneIsGiven`, `SubmitRejectsAnOrderWithoutQuantities`, `SubmitRejectsInactiveCustomers`, `SubmitLogsAndRethrowsWhenSavingFails`, `ChangeStatusRecordsWhoChangedIt` (source: src/Northwind.OrderDesk.Tests/OrderServiceTests.cs).
* `OrderStatusRulesTests`: `NormalLifecycleIsAllowed`, `CancellationIsOnlyAllowedBeforePicking`, `StepsCannotBeSkippedOrReversed`, `OrderRejectsAnInvalidTransition` (source: src/Northwind.OrderDesk.Tests/OrderStatusRulesTests.cs).
* `PricingServiceTests` (15): `ListPriceIsUsedWhenNoAgreementExists`, `NegotiatedPriceReplacesListPrice`, `BelowFiftyUnitsHasNoVolumeDiscount`, `FiftyUnitsGetFivePercent`, `HundredUnitsGetEightPercent`, `VolumeDiscountTierBoundaries`, `AgreementCanExcludeVolumeDiscount`, `LineTotalsRoundHalfAwayFromZero`, `GoldCustomerBelowThresholdHasNoOrderDiscount`, `GoldCustomerAtThresholdGetsTwoPercent`, `GoldOrderDiscountIsRoundedOnTheTotal`, `StandardCustomerNeverGetsOrderDiscount`, `InactiveProductCannotBeOrdered`, `ZeroQuantityIsRejected`, `OrderMustBelongToTheCustomer` (source: src/Northwind.OrderDesk.Tests/PricingServiceTests.cs).
* Also count the lines that contain `Assert.` in the three test files (24, 12 and 32, so 68 lines when this document was written, derived by a text search) and the `[ExpectedException]` attributes (7: 3 in `OrderServiceTests`, 1 in `OrderStatusRulesTests`, 3 in `PricingServiceTests`). Record a SHA-256 checksum of every file under `src/` (source: src/Northwind.OrderDesk.Tests/*.cs, ES-18). **Note on a count difference:** the research notes of this run counted 5 `[ExpectedException]` uses. A text search of the three test files on 2026-11-25 finds 7 (3 + 1 + 3, derived), so this document uses 7. The research figure of 5 is not used.

**Steps.**

1. **Scratch copy.** Copy `Core` and `Tests` (not `Web`) to a folder outside `src/` and outside `docs/`. Never edit the real `src/` (source: ES-12, ES-27).
2. **Retarget.** Make both projects SDK-style on `net10.0`, keeping namespaces, the three-project layout and the file names (source: ES-13, ES-14, ES-19, ASM-16). Use a current MSTest package for the tests, so edits stay small (**ASSUMPTION**, ASM-405). Add the packages needed for the test framework, SQL client, configuration and event log, and record each package name and version actually used (the sources name no version, so none is assumed here).
3. **Run the baseline tests.** Run `dotnet test` on the scratch solution on macOS. Record the exact command and its output (source: ES-18).
4. **Show the seams.** Show that Core can leave `System.Configuration` and the Event Log behind existing seams:
   * `IErrorLogger`: provide an implementation that writes through `Microsoft.Extensions.Logging` and does not touch the Event Log (source: ES-16, src/Northwind.OrderDesk.Core/Logging/IErrorLogger.cs).
   * `IOrderRepository`: `SqlOrderDeskStore` takes its connection string by constructor instead of `ConfigurationManager` (compile check only; see "not proven" below) (source: ES-15, src/Northwind.OrderDesk.Core/Data/IOrderRepository.cs, src/Northwind.OrderDesk.Core/Data/SqlOrderDeskStore.cs).
   * `InvoiceStore(string sharePath)`: use the existing constructor; remove the default one that reads configuration (source: ES-15, src/Northwind.OrderDesk.Core/Invoices/InvoiceStore.cs).
5. **Add the scoping tests** as a separate test class (the 28 stay as they are). A scoping layer in the scratch copy wraps `IOrderRepository`. It takes the signed-in company as an input from the caller, not from the request (**ASSUMPTION**, ASM-406). It uses `InMemoryOrderDesk` with customers 100 (Gold) and 200 (Standard) (source: BR-01, C-05, src/Northwind.OrderDesk.Tests/Fakes/InMemoryOrderDesk.cs):

   | Test | User of company | Action | Expected |
   |---|---|---|---|
   | S1 | A (100) | Read an order of B (200) | Refused |
   | S2 | A | Copy an order of B | Refused |
   | S3 | A | Price an order of B | Refused |
   | S4 | A | Read, copy, price an order of A (positive control) | Allowed, 3 checks |
   | S5 | A | List orders | Only orders of A |
   | S6 | A | Read an id that does not exist, and read an order of B | Same refusal, so existence of B's orders is not revealed |
   | S7 | A | Supply B's id as a "customer id" parameter | Ignored; the signed-in company is used |

   The positive control is needed so that "refused" cannot be a side effect of everything failing (source: BR-01, ASM-404).
6. **Add the channel and price-parity tests.** A thin portal-facing call submits through `OrderService.Submit` with `OrderChannel.Portal` fixed on the server (source: BR-10, BR-06, src/Northwind.OrderDesk.Core/Services/OrderService.cs, src/Northwind.OrderDesk.Core/Domain/OrderChannel.cs).
   * C1: whichever of the four channel values (`Phone`, `Email`, `OrderForm`, `Portal`) a client supplies, the saved order has channel `Portal` and status `Received` (4 inputs).
   * P1: the same lines priced through the staff path and the portal path give the same totals for the Gold and the Standard customer (BR-12, CS-20).
7. **Desk-review the SQL-level scoping (M11).** The scoping tests above run on `InMemoryOrderDesk`, so they cannot show a leak in the SQL itself. Read, as text, every query in `src/Northwind.OrderDesk.Core/Data/SqlOrderDeskStore.cs` and the scripts in `database/` (`001-schema.sql`, `002-sample-data.sql`, `003-stockpilot-exchange.sql`) that reads orders or order lines. For each, record whether it filters by the company (customer) id. A query that reads orders by order id only (for example by `Id` or `OrderId`) is recorded as a gap, and so is any script or procedure that reads orders for all customers; each is listed with the layer or condition that would enforce the company filter. This is a desk review: nothing is deployed, no SQL Server is assumed, and the queries are **not run against SQL Server** (**ASSUMPTION**, ASM-409). The real-database check stays **OPEN** under OPN-402 (source: BR-01, C-05, src/Northwind.OrderDesk.Core/Data/SqlOrderDeskStore.cs, database/001-schema.sql, database/003-stockpilot-exchange.sql).
8. **Verify `src/` is untouched.** Compare checksums of `src/` before and after (source: ES-27).
9. **Record the result** in the result record in section 10, with the raw output stored outside `docs/`. A person or a run adds the result later; this document claims none (source: ES-27).

**What this MVE does not prove.** These stay with later work:

| Not proven | Why | Where it goes |
|---|---|---|
| The `Web` project port to ASP.NET Core, including model binding of `Channel` | `System.Web` cannot build on macOS, and the `Web` project is a port, not a retarget (CS-01, CS-02) | `dotnet-r1` and `dotnet-r2` stories |
| `SqlOrderDeskStore` on a real database, including date and time handling, because the audit insert uses `GETUTCDATE()` while NFR-01 is stated in CET (derived) | No SQL Server is available and nothing is deployed (ES-27). The store has no unit tests (src/Northwind.OrderDesk.Tests) | **OPEN** OPN-402 |
| The SQL-level company filter on a real database (M11 is a text review only; the queries are not run against SQL Server) | No SQL Server is available and nothing is deployed (ES-27). A filter that reads correctly can still behave differently on real data | **OPEN** OPN-402 |
| Response time (NFR-02), draft-order state (CS-16), hosting, identity, e-mail and invoices | They need a server, a database or customers | Other backlog items and the alternate risk |
| Test runs on Windows and Linux (ES-18) | The MVE runs on one Mac | Continuous-integration stories of `dotnet-r1` |

## 7. Measures and thresholds

All thresholds are fixed before the run (source: ES-18). A number that is not in `knowledge-docs` is marked **ASSUMPTION**.

| # | Measure | PASS | PIVOT | FAIL | Source |
|---|---|---|---|---|---|
| M1 | `Core` and `Tests` build on `net10.0` | 0 build errors | Builds only after a change to a type in `Core/Domain` | Does not build after the time box | ES-14, ES-19 |
| M2 | Existing tests passing | 28 of 28 | 28 of 28 but only after a whitelisted change that needs a decision record | Fewer than 28 of 28 and the cause is a pricing rule | CS-18, ES-18 |
| M3 | Changed assertions | 0 changed lines containing `Assert.` among the 68 counted. Allowed adaptations: `using` lines, test-framework attribute names, and the 7 `[ExpectedException]` conversions, each to a check of the same exception type on the same call | 1 or more changed assertion lines in `OrderServiceTests` or `OrderStatusRulesTests` that keep the same expected value | Any changed assertion in `PricingServiceTests` | ES-18, CS-20 |
| M4 | Pricing code unchanged | `Pricing/PricingService.cs` SHA-256 identical to baseline | Not applicable | Any change to the file or to a pricing expected value | CS-20 |
| M5 | Behaviour code unchanged | `Domain/*` and `Services/OrderService.cs` identical to baseline, and at most 4 `Core` files changed (project file, `SqlOrderDeskStore`, `InvoiceStore`, `EventLogErrorLogger`) (**ASSUMPTION**, ASM-407) | 1 to 2 more `Core` files changed, or a member added to `IOrderRepository` | `Core` needs a second order store, or a pricing rule edit | ES-19, C-05 |
| M6 | Seams | 0 `ConfigurationManager` or `EventLog` references in the `Core` files on the portal path (`Services`, `Pricing`, `Domain`, `Invoices`, `Data`), and `Core` has no `System.Configuration` project reference | Seam works but needs a new interface | Seam needs a change to `PricingService` | ES-15, ES-16, CS-15, CS-17 |
| M7 | Scoping tests S1 to S7 | 9 of 9 checks pass (S1, S2, S3, S5, S6 and S7 count one each; S4 counts three; the layer needs no second order store) (**ASSUMPTION**, ASM-404) | Pass, but only with a new member on a `Core` interface | Any cross-company read, copy or price succeeds, or a second order store is needed | BR-01, C-05 |
| M8 | Channel test C1 | 4 of 4 inputs saved as `Portal` and `Received` | Pass, but only with a change to `OrderService` | Any input saved as another channel | BR-10, BR-06 |
| M9 | Price parity P1 | Difference 0.00 EUR for both customers | Not applicable | Any difference | BR-12, CS-20 |
| M10 | `src/` untouched | 0 files differ by SHA-256 | Not applicable | Any difference | ES-27 |
| M11 | SQL-level scoping, by desk review (not run against SQL Server) of every order-reading query in `src/Northwind.OrderDesk.Core/Data/SqlOrderDeskStore.cs` and the `database/` scripts (**ASSUMPTION**, ASM-409) | Every order-reading query filters by customer id, or is listed with the layer that enforces the filter, and the list has no query that can return another company's orders to a portal caller | One or more listed gaps (for example a query by order id only); each gap gets a precondition story in `dotnet-r2` | A query can return another company's orders to a portal caller and no enforcing layer in `Core` can close it without a second order store | BR-01, C-05, NFR-04 |

**Overall result.**

* **PASS** (hypothesis validated): M1 to M11 all PASS (source: ES-18).
* **PIVOT** (mixed): no FAIL, and at least one PIVOT. Each PIVOT item is recorded as an **OPEN** decision with its owner (OPN-403) (source: OPN-403, ES-19).
* **FAIL** (hypothesis invalidated): any FAIL. A conformant run that fails is a successful MVE result, because it stops the team building on a false assumption (source: ES-18).
* **Inconclusive:** a measure not finished inside the time box counts as not met and the result is recorded as inconclusive, never as a pass (source: ASM-401, ES-18).

A PASS needs all eleven. One measure is not enough (source: ES-18, CS-20).

## 8. Effort, time box and who runs it

| Item | Value | Source |
|---|---|---|
| Time box | 5 working days. If `Core` and `Tests` do not build on `net10.0` by the end of day 3, stop and record M1 (**ASSUMPTION**, ASM-401) | ES-14 |
| Effort | About 3.5 person-days for one .NET developer (3 for the build and tests, 0.5 for the SQL desk review) and 1 person-day for a second reviewer (**ASSUMPTION**, ASM-402, ASM-409) | C-06 |
| Cloud and licence cost | EUR 0. Nothing is deployed and no paid service is used (source: ES-27). Labour is internal and not priced, because no rate is in `knowledge-docs` (**ASSUMPTION**, ASM-402) | ES-27 |
| Owner | Ahmed Benali, IT Manager, whose 6-person team knows .NET and SQL Server (**ASSUMPTION**, ASM-403) | business case section 5, C-06 |
| Runner and reviewer | Two developers from the IT team; names and start date are not known (**OPEN**, OPN-404) | C-06 |
| Decision owner | Lena Varga (owns the backlog). Sponsor: Marc Dubois | business case section 5 |
| Start date | Not set (**OPEN**, OPN-404). The pilot is planned for Q2 2027 and dates are indicative (ASM-19) | business case section 8 (timeline), ASM-19 |

## 9. Decision it feeds

| Result | Recommendation to the product owner | Release affected |
|---|---|---|
| PASS | **Go.** Informs the approval of `dotnet-r1` (modernised Order Desk, behaviour preserved) with the retarget approach shown, and of `dotnet-r2`. The scoping layer becomes the design basis of the customer-scoping stories of `dotnet-r2`. Release approval is a human decision, not this document's. | Informs `dotnet-r1` and `dotnet-r2` (ASM-202, ASM-09) |
| PIVOT | **Adjust.** Decide each PIVOT item before approving. A change to a domain type or a `Core` interface needs a decision record under ES-19, with Ahmed Benali answering design and Lena Varga answering scope (OPN-403). A gap listed by the SQL desk review (M11) becomes a precondition story in `dotnet-r2`. Re-plan `dotnet-r1` content before `dotnet-r2` is approved. | `dotnet-r1` content, then `dotnet-r2` |
| FAIL | **Stop** the plan as written. Do not weaken a test and do not add a second order store (source: ES-18, C-05). `dotnet-r1` content is revisited before `dotnet-r2` is approved. Re-plan how Order Desk is modernised and ask Marc Dubois whether the pilot date still holds (source: business case section 8, ASM-19). | `dotnet-r1` content, and `dotnet-r2` and everything above it |

MVE-NET-01 rehearses the `dotnet-r1` modernisation. A PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` content is revisited before `dotnet-r2` is approved. It is a gate inside the .NET track and never a wait on another track (**ASSUMPTION**, ASM-202) (source: business case section 4, ASM-09, ASM-202).

## 10. Status and readiness

**Designed — not executed. No result is claimed.** (source: ES-27)

### Readiness checklist (all open; nothing is ticked)

- [ ] Product owner and IT Manager agree the thresholds in section 7 before the run (Lena Varga, Ahmed Benali).
- [ ] Runner and second reviewer named, start date set (OPN-404).
- [ ] .NET SDK 10 present on the runner's machine (`dotnet --list-sdks`; `tools/ready.sh` checks this) (source: tools/ready.sh).
- [ ] Package download from the package source is allowed on that machine (OPN-401).
- [ ] Scratch folder chosen outside `src/` and outside `docs/`.
- [ ] Baseline recorded: 28 tests by name, 68 `Assert.` lines, 7 `[ExpectedException]`, SHA-256 of every file under `src/`.
- [ ] It is known whether the 28 tests pass today on the build machine (OPN-405).
- [ ] No connection string, password or other secret is copied into the scratch folder (source: NFR-05, ES-17).
- [ ] The SQL desk review (M11) has a named reviewer, and it is agreed that the queries are not run against SQL Server in this MVE (OPN-402 stays OPEN).
- [ ] The result record below is ready, and raw output goes outside `docs/`.

### Result record (to be filled by a later run; blank on purpose)

| Measure | Result | Evidence location | Date | Recorded by |
|---|---|---|---|---|
| M1 to M11 | not run | none | none | none |

## 11. Alternates (not additional MVEs, not designed in full)

| Alternate | What it would test | Why it ranks lower | Source |
|---|---|---|---|
| Customer adoption of portal reorder | A clickable prototype with 5 to 8 customer users. An idea for a pass: at least 4 of 5 complete a reorder unaided in under 3 minutes (**ASSUMPTION**, ASM-408). | Needs customer contact through Sofie Peeters or Lena Varga, and access is not confirmed (OPN-05). It tests demand, not whether the build is possible. | SM-01, P-04, OPN-05, ASM-12 |
| Customer identity provider | Which provider fits NFR-04: Microsoft Entra External ID or invitations. | A decision for Ahmed Benali, not an experiment. The scoping result does not depend on it (ASM-406, OPN-06). Where the user-to-company mapping lives is also open (OPN-10). | OQ-01, NFR-04, OPN-06, OPN-10 |
| Invoice folder year | Does the finance system's year match the order year the code uses? | A question to Julien Moreau, not an experiment. It affects BR-07 (Should), not the Must items. | BR-07, src/Northwind.OrderDesk.Web/Controllers/OrdersController.cs, src/Northwind.OrderDesk.Core/Invoices/InvoiceStore.cs |
| Response time (NFR-02) | Order list and detail under 2 seconds for 95 % of requests. | Needs a real database and realistic data. The sample data has 4 customers and 6 products. Local data cannot show it. | NFR-02, database/002-sample-data.sql |

## 12. Assumptions and OPEN items

Rows marked "reused" are copied from the research notes, with abbreviations spelled out. Rows from ASM-401 and OPN-401 on are new in this document. ASM-202 comes from the product requirements document.

### Assumptions

| ID | Assumption | Origin | Owner |
|---|---|---|---|
| ASM-02 (reused) | Code changes go to `track-dotnet`; hosting, data, network and IaC go to `track-azure`; shared needs are split per ES-30. | G-02 | Ahmed Benali |
| ASM-09 (reused) | Release split: three per track; the intake's pilot at `dotnet-r1` is replaced by pilot at `dotnet-r2`; general availability at `dotnet-r3`; dates to be confirmed. | G-09 | Lena Varga |
| ASM-12 (reused) | The "riskiest assumptions" chosen for the MVEs are chosen by the authors; desk and local tests only. | G-12 | Lena Varga |
| ASM-16 (reused) | The portal lives inside the existing `Web` project (ES-13); a new project only with a decision record. | ES-13, X-13 | Ahmed Benali |
| ASM-19 (reused) | Release dates are indicative. | BC §8 | Marc Dubois, Lena Varga |
| ASM-401 (new) | Time box is 5 working days; stop and record M1 if `Core` and `Tests` do not build on `net10.0` by day 3. | Author's estimate | Ahmed Benali |
| ASM-402 (new) | Effort is about 3.5 person-days (developer, including 0.5 for the SQL desk review M11) plus 1 (reviewer). Cloud and licence cost is EUR 0; labour is not priced. The 5-working-day time box is unchanged. | Author's estimate; ES-27 | Ahmed Benali |
| ASM-403 (new) | Ahmed Benali owns the MVE; two IT-team developers run and review it. | business case section 5; C-06 | Ahmed Benali |
| ASM-404 (new) | The test counts in section 7 (9 scoping checks, 4 channel inputs, 2 parity customers) are the author's design, enough to cover read, copy, price, list, unknown id and spoofed id. | Author's design | Ahmed Benali |
| ASM-405 (new) | The test framework in the scratch copy is a current MSTest package so edits stay small. Any other framework is allowed if the section 7 whitelist holds. | ES-18 | Ahmed Benali |
| ASM-406 (new) | The scoping layer receives the signed-in company as a plain input and gives the same refusal for another company's order and for an id that does not exist. This keeps the result independent of OQ-01. | BR-01; OQ-01 | Ahmed Benali |
| ASM-407 (new) | At most 4 `Core` files may change for a PASS (project file, `SqlOrderDeskStore`, `InvoiceStore`, `EventLogErrorLogger`). | ES-19 | Ahmed Benali |
| ASM-408 (new) | An adoption pass idea: at least 4 of 5 customer users complete a reorder unaided in under 3 minutes. The test group of 5 to 8 customer users is also an author's estimate. Alternate only; not designed in full. | Author's estimate; SM-01 | Lena Varga |
| ASM-409 (new) | M11 is a text review of the order-reading SQL, about 0.5 person-day, inside the existing 5-day time box. It does not need SQL Server and is not run against one; it checks the filter by reading, not by behaviour. | Author's design; BR-01, C-05 | Ahmed Benali |
| ASM-202 | An MVE outcome is an input to approving the release it rehearses and the release built on it. MVE-AZ-01 informs `azure-r1`. MVE-NET-01 rehearses `dotnet-r1`: a PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. An MVE is a gate inside its own track and never a wait on another track. | Product requirements document, section 16 (ASM-202) | Lena Varga |

### Open items

| ID | OPEN question | Origin | Owner |
|---|---|---|---|
| OPN-05 (reused) | What are "portal launch" and general availability (dates)? Are SM-01 to SM-04 measured from the pilot or from general availability? | Q5, G-09 | Lena Varga |
| OPN-06 (reused) | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | Q6, OQ-01..03 | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) |
| OPN-10 (reused) | Where does the user-to-company mapping live without a second order database (C-05): Order Desk database tables or the identity provider? | Research notes; C-05 | Ahmed Benali |
| OPN-401 (new) | Can the runner's machine restore packages (test framework, SQL client, configuration, event log) from a package source? | ES-14 | Ahmed Benali |
| OPN-402 (new) | Who checks `SqlOrderDeskStore` against a real SQL Server on `net10.0`, including date and time handling (the audit insert uses `GETUTCDATE()`, while NFR-01 is stated in CET), and in which release? It is not tested here. | ES-27; CS-07; src/Northwind.OrderDesk.Core/Data/SqlOrderDeskStore.cs | Ahmed Benali |
| OPN-403 (new) | Who approves a PIVOT outcome that needs a change to a domain type or a `Core` interface (a decision record under ES-19)? | ES-19 | Ahmed Benali (design), Lena Varga (scope) |
| OPN-404 (new) | Which two IT-team developers run the MVE, and when does it start? | C-06 | Ahmed Benali |
| OPN-405 (new) | Do the 28 tests pass today on the build machine with the old framework (they run only inside Visual Studio there)? | CS-18 | Ahmed Benali |
