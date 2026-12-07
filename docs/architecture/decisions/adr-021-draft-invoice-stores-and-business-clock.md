# ADR-021: Draft and invoice stores and the business clock - in-memory per-user draft store, invoice store behind an interface, one clock in `Europe/Paris`

| Field | Value |
|---|---|
| Date | 2026-12-06 |
| Track and release | `track-dotnet`, `dotnet-r1` (ES-30, ES-31) |
| Owner (decides) | Ahmed Benali, IT Manager; accepted draft loss and order-date rule: Lena Varga; invoice year rule and finance write path: Julien Moreau |
| Sources | CS-08, CS-11, CS-14, CS-16, CS-20, CS-21, BR-13, NFR-01, NFR-06, NFR-08, C-05, ES-19, ES-21, ASM-601, ASM-602, ASM-605, OPN-505, OPN-601, OPN-603, OPN-701, DO-07, RA-05, RA-12, RA-13, RO-10, RO-13, PAIR-07, AC-10, AC-11, AC-14, ADR-001, ADR-006, ADR-009, ADR-011 |
| Release stories enabled | US-NET-016, US-NET-017, US-NET-018, US-NET-022, US-NET-008 (injected invoice store, AC4) |
| Relation to azure-track records | **Adopts** ADR-009 (no cache, one instance, loss on restart accepted) and ADR-011 decisions 1 and 2 in spirit (local time kept, time passed from code). **Refines** ADR-006: the interface that a Blob implementation will plug into; no Blob code in r1. **Differs from** ADR-011 decision 3 and AC-11 (`GETDATE()` kept). No azure record is edited. |
| Related | ADR-001, ADR-006, ADR-009, ADR-011, ADR-017, ADR-018, ADR-020 |
| Status | Proposed (nobody has approved this record; unattended run, `depth=quick`) |

**Y-statement.** In the context of an order-entry screen that keeps the order being typed in `InProc` session memory (CS-16), an invoice reader that opens a Windows share path (CS-08, CS-14) and a clock that is the server's local time (BLK-06), facing approved stories that ask for a replaceable per-user draft store, an injected invoice store and one business clock (US-NET-017, US-NET-008, US-NET-022) and the rule that behaviour does not change without a story (ES-19), we decided to **put three small interfaces in `Core` (`IDraftOrderStore`, `IInvoiceStore`, `IBusinessClock`), implement the draft store in process memory per signed-in user with a 60-minute idle expiry, implement the invoice store only for a file path, take the order date and the 24-month history cut-off from a clock set to `Europe/Paris`, and leave `GETDATE()` and `GETUTCDATE()` in the SQL unchanged**, to make each of the three replaceable later without a second order database or a cache service (C-05, ES-21), accepting that drafts are lost when the application restarts and that price validity still uses the database clock.

**In plain words (ES-01).** The order a clerk is typing is kept on the server for that clerk only and forgotten after an hour of silence, as today. If the application restarts, the unsaved draft is lost, as today. Invoices are still read from a folder path; moving them to Azure storage is a later release. Order dates follow Paris time wherever the server runs.

## Context

- **Draft.** Held as `Session["DraftOrder"]`, 60-minute timeout; `Order` is not serialisable. Nothing is written to the database before submit, so the draft is not order data (ADR-009 context; **ASSUMPTION RA-13, owner Lena Varga:** NFR-06 covers the database, not drafts). A production location is **OPEN** (OPN-603). (source: CS-16, ADR-009, C-05)
- **Invoices.** `\\NWFS01\invoices\{year}\{invoiceNumber}.pdf` read through `InvoiceStore` (path-safety checks). ADR-006 / AC-10 choose Blob with a managed identity, `{year}/{invoiceNumber}.pdf` kept; that work is `dotnet-r3` (US-NET-059 to US-NET-062). The `{year}` in code is the order year, not the invoice year; which is right is **OPEN** (RO-10, Julien Moreau). The finance write path after `NWFS01` leaves is **OPEN** (DO-07). (source: ADR-006, AC-10, release dotnet-r1 section 5)
- **Clock.** `DateTime.Now` for `OrderDate`, `DateTime.Today` for the 24-month filter, `GETDATE()` for "price valid today", `GETUTCDATE()` for audit `ChangedAt` (ADR-011 context). The release story US-NET-022 AC4 says SQL clock calls are **not** changed; ADR-011 decision 3 and AC-11 would replace `GETDATE()`. The approved story outranks the Proposed record (LB-05). (source: ADR-011, US-NET-022, OPN-505, OPN-601)

## Options considered

| Option | Verdict |
|---|---|
| A. Three interfaces in `Core`; in-memory draft store; file-path invoice store; clock in code; SQL clock unchanged | **Chosen.** Seams only; no behaviour change beyond the story text (DEC-3, ES-19). |
| B. Draft in a new database table now | Not chosen: the right long-term fix (ADR-009 option D, PAIR-07) but it changes the schema and needs OPN-603 answered (OPEN-6). |
| C. Distributed cache (Redis) for drafts | Rejected: ES-21, ADR-009 option B, cost (C-04). |
| D. ASP.NET Core session for the draft | Rejected: requires serialising `Order` in the session; the DTO route keeps the domain type untouched. |
| E. Blob invoice store in r1 | Rejected: `dotnet-r3`; needs the finance write path (DO-07). |
| F. Replace `GETDATE()` with an application-supplied date now (ADR-011 decision 3) | Rejected for r1: contradicts US-NET-022 AC4 (OPEN-5). |
| G. Move everything to UTC | Rejected: converts years of order dates (ADR-011 option B). |

## Decision

1. **`IDraftOrderStore` (`Get`, `Save`, `Remove` by user name).** The implementation is `InMemoryDraftOrderStore` in `Web`: a JSON data-transfer copy of the draft per signed-in name (never another user's), idle expiry set by `DraftOrder:IdleMinutes` (default 60 = the old session timeout; zero or negative stops the start-up), each access restarts the idle time, removed after a successful submit. `Order.Lines` is rebuilt through the public list, so the domain type is not edited. A refused submit saves the draft back so the edits are kept. `Session[` no longer exists in `src`. (source: US-NET-016, US-NET-017, US-NET-018, ASM-605)
2. **One instance, no cache (adopts ADR-009 decisions 1 to 3).** The in-memory store is correct only while there is one running instance and loses every open draft on restart, patch or deployment. **Recorded gap:** US-NET-017 AC2 ("a store created again over the same backing store keeps the draft") is **not met**; OPEN-6 (OPN-603, owner Ahmed Benali) decides the production store (a table in `NorthwindOrders` or another place, without a second order database, C-05) **before any second instance** (ADR-001 option E). The draft key is the signed-in name (ADR-020 open point on `oid`). Data-protection key sharing between instances is the same open point (ADR-020 decision 4). (source: ADR-009, ADR-001, OPN-603)
3. **`IInvoiceStore` (same two members as before).** `InvoiceStore` implements it with the same path-safety checks; its constructor takes the path (`OrderDesk:InvoiceSharePath`); a blank path stops the application naming the setting. `Web` receives it by injection (US-NET-008 AC4). **No Blob implementation, no new credential.** Year rule unchanged (order year). (source: US-NET-008, DEC-3, ADR-006)
4. **`IBusinessClock` (`Now`, `Today`).** `BusinessClock` converts UTC time to the zone in `OrderDesk:BusinessTimeZoneId` (default `Europe/Paris`, assumption ASM-601, owner Ahmed Benali). It is injected into `OrderService` through one added constructor (both old constructors kept) and into `OrdersController` for the 24-month history cut-off. A test: 2027-01-15 23:30 UTC gives 2027-01-16 00:30. (source: US-NET-022 AC1 to AC3, BR-13)
5. **Database clock unchanged.** `GETDATE()` in the price-agreement check and `GETUTCDATE()` in the audit insert are not edited (US-NET-022 AC4; LB-05). SQL text stays byte-identical. (source: US-NET-022, CS-20)

## Consequences

- (+) Each of the three can be replaced later (a table, Blob, `TimeProvider`) by one class and one registration; the controllers and `OrderService` do not change again.
- (+) Order dates and the 24-month window do not depend on the host's time zone; the `WEBSITE_TIME_ZONE` setting of ADR-011 decision 1 is not needed by this code.
- (-) **Drafts are lost on restart or deployment** (accepted by ADR-009; the accepting owner is Lena Varga, **not yet recorded**: OPEN, owner Lena Varga). Deploy outside business hours as ADR-009 decision 2 says.
- (-) **Difference from ADR-011 decision 3 and AC-11, recorded:** `GETDATE()` stays. **ASSUMPTION (RA-05, owner Ahmed Benali):** Azure SQL Database runs on UTC. If so, "price valid today" uses the UTC date, which can differ from the Paris date for one or two hours around midnight (pricing results must not change, CS-20). Not measured. **OPEN-5 (OPN-505, OPN-601, OPN-701, owner Ahmed Benali):** who changes it and in which release; US-NET-022 is the proposed carrier.
- (-) **Difference from ADR-006, recorded:** invoices are still read from a file path in r1; on Azure, App Service cannot use the `\\NWFS01` share without a stored credential (ADR-006 context, RA-12). **OPEN-9 (DO-07, owners Julien Moreau and Ahmed Benali):** the finance write path; the Blob store in code is `dotnet-r3` (US-NET-059 to US-NET-062), the storage side is ADR-006, and the year rule (RO-10, Julien Moreau) is open. **Invoice reading from a hosted app therefore does not work with this build alone** (ASSUMPTION: no share is reachable from the host).
- (-) `Europe/Paris` needs ICU or tzdata on the host (works on macOS; Windows and containers not verified). Order dates are ambiguous for one hour a year when clocks go back (ADR-011 consequences).
- (-) **OPEN-6 (owner Ahmed Benali):** production draft store and the cut-over schema rule (OPN-603).

## Amendment 2026-12-06 (review follow-through, D5)

* **Decision 2 amended (review H-01, council condition C11):** the in-memory store is capped by `DraftOrder:MaxDrafts` (default 1000, must be positive). When a new draft would exceed the cap, expired drafts go first, then the least recently used one. The cap is a safety limit, not a capacity plan; the right size and the production store stay OPEN-6 (owner Ahmed Benali). The decision's acceptance by Lena Varga is **not recorded**.
* **Decision 2 amended (review M-02):** `DraftOrder:IdleMinutes` has no in-code default; a missing value stops start-up naming the setting, and `appsettings.json` supplies 60.
* **ASSUMPTION (review R2-06; owner Ahmed Benali):** `DraftOrder:MaxDrafts = 1000` is a safety cap against unbounded memory use, **not a sized capacity**; it was chosen without a count of signed-in staff (notes ASM-620). At the cap the least recently used draft is dropped silently and the user's next draft request returns to Home with no message. Acceptable only while the signed-in population stays well below the cap; the production store and the right size stay OPEN-6.
* **Residual risks (owners in the notes):** the invoice-share setting is blank only in an environment named exactly `Production`; `tst` and `prd` must override `OrderDesk__InvoiceSharePath` (review R2-09, OPEN-21, owner Ahmed Benali, azure track). The Azure IaC does not set `OrderDesk__InvoiceSharePath` (review R2-03, OPEN-19, read only). `OrderHistoryMonths` is set under a name that does not bind; the value 24 comes from `appsettings.json` only.
