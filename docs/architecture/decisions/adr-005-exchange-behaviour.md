# ADR-005: Exchange behaviour - keep the file contract, fix the defects

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Owner (decides) | Lena Varga (product owner) with Ahmed Benali |
| Sources | NFR-08, NFR-06, BR-04, CS-10, C-03, ASM-511, ASM-506, RO-03, RO-08, RO-14, PAIR-09, OPN-14, `database/003-stockpilot-exchange.sql`, `database/001-schema.sql` |
| Blockers addressed | BLK-19, BLK-20, BLK-21, BLK-23 |
| Stories | US-AZ-034, US-AZ-035, US-AZ-037 |
| Related | ADR-004, ADR-011, ADR-013 |
| Status | Proposed - needs a product-owner decision (RO-14) |

**Y-statement.** In the context of re-platforming the StockPilot exchange (ADR-004), facing five defects in today's scripts that a "lift" would copy (BLK-19), and the 7-year audit duty (NFR-08), we decided to **keep the file contract (names, columns, delimiter, header rules) exactly as the scripts show it, and fix the defects in the new jobs**, to avoid copying silent data loss and a growing duplicate audit trail into a job that will run 96 times a day, accepting that this changes behaviour (extra audit rows for `Picking`, no repeat rows for `Shipped`) and therefore needs the product owner's sign-off.

## Context: the defects (evidence)

| # | Defect | Evidence |
|---|---|---|
| a | Orders are marked `Picking` and "exported" even if the file was never written (`NO_OUTPUT`, no return-code check, no transaction) | `003:17-20` |
| b | The `Confirmed` to `Picking` change writes **no** `OrderAudit` row (the application does, `SqlOrderDeskStore.cs:193`) | `003:19-20` |
| c | The import writes a `Status:Shipped` audit row for every order in the file, every run, and the file is never archived: at a 15-minute poll this is about 96 rows a day per shipped order | `003:31-33, 40-43` |
| d | `ShippedAt` and `Carrier` are loaded but never stored (no columns) | `003:29`; `001-schema.sql:35-48` |
| e | The update can catch an order confirmed between the bcp query and the update (it uses a predicate, not the exported set) | `003:19-20` |

Also: `Picking` is self-assigned at export (RO-08); the SQL sets statuses directly instead of using `OrderStatusRules` (BLK-20).

## Options considered

| Option | Verdict |
|---|---|
| A. Preserve exactly (copy the defects) | Rejected for intraday: (c) grows the audit trail by about 96 rows a day per shipped order and breaks the meaning of NFR-08. Acceptable only as a short stand-in at nightly parity if the owner insists (`Exchange__AuditMode=legacy`). |
| B. Keep the **file contract**, fix (a), (b), (c), (e) in the job | **Chosen.** |
| C. Redesign the contract (new columns, JSON, API) | Rejected: needs a StockPilot change, out of scope (C-03). |

## Decision (proposed)

1. **File contract unchanged:** export `OrderNumber;LineNumber;Sku;Quantity;DeliveryAddress`, no header row (ASM-506, not verified against a real file); import `OrderNumber;ShippedAt;Carrier` with a header row, fixed name `shipments.csv`. Text encoding and quoting are made **explicit parameters** (`Exchange__Encoding`, `Exchange__QuoteMode`) because today's `bcp -c` writes the server code page (RA-10) and does not quote `;`: **OPEN** (RO-03, owner Pieter Janssens).
2. **(a) and (e):** the job selects the orders, writes the file, uploads it, and only then, **in one transaction**, updates exactly the order ids that are in the file (status 1 to 2, `ExportedToStockPilot`) and inserts the audit rows.
3. **(b):** an `OrderAudit` row `Status:Picking` is written with `ChangedBy = 'OrderDesk.Exchange'`.
4. **(c):** the import updates `Status = 3` only where `Status = 2`, captures the changed ids (`OUTPUT`) and writes one `Status:Shipped` audit row per **changed** order (ASM-511, `ChangedBy = 'StockPilot'` as today). A repeated or unchanged file therefore changes nothing.
5. **(d):** not fixed in r1: `ShippedAt` and `Carrier` stay only in the staged file (retained, DA-25). Storing them needs a schema change: **OPEN** (owner Lena Varga).
6. **Status rules:** the job applies the same allowed steps as `OrderStatusRules` (only 1 to 2 and 2 to 3), not free status writes (BLK-20, ES-19). What `Picking` should mean (sent to StockPilot, as today, or picking started) is **OPEN** (RO-08, owners Pieter Janssens and Lena Varga); this design keeps today's meaning.
7. **Collation:** the status join compares order numbers with an explicit `COLLATE French_CI_AS` (BLK-23, RA-11).
8. **Switch:** `Exchange__AuditMode` = `fixed` (default in `tst`) or `legacy`; the value for `prd` is set by the owner's decision (**OPEN DO-04, RO-14**). Until then the build target is nightly parity with the fixes behind the switch (plan conflict 6). An intraday schedule in `prd` **requires** `fixed`.

## Consequences

- (+) A failed or repeated file can no longer leave orders silently "exported" or bloat the audit trail; every status change has an audit row (NFR-08).
- (+) Recovery: an unfinished run is completed from `ExchangeFile` and the staged copy, so a restore (ADR-010) returns a consistent database and exchange state (NFR-06).
- (-) Behaviour differs from today: new audit rows appear for `Picking`; owner sign-off needed, and the PAIR-09 statement "no .NET change needed for the StockPilot SQL" no longer holds because the Azure track now owns the jobs (plan conflict 6, PO-05, **OPEN DO-04**).
- (-) At-least-once delivery: if the upload succeeds but the commit fails, the next run completes the commit for the same file; StockPilot must tolerate seeing the same file name twice (**OPEN** RO-03).
- (-) **Owner of the audit-gap fix is OPEN (reconciled 2026-12-01; OPN-14, owner Ahmed Benali).** Two backlogs claim it: the new Exchange jobs of this Azure track (this record and ADR-013) and `US-NET-075` / `US-NET-076` in `docs/product/backlog-dotnet.md` (SQL procedure fix, unplanned, PAIR-09). This design builds the fix in the Exchange jobs and **does not wait** for the decision; once Ahmed Benali decides, the other pair of stories is marked superseded so the fix is not built twice.
