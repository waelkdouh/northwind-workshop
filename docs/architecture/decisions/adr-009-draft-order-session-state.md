# ADR-009: Draft-order session state - no cache in r1, single instance, loss on restart accepted

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Owner (decides) | Ahmed Benali, IT Manager; accepted loss: Lena Varga |
| Sources | CS-16, CS-06, NFR-01, NFR-06, ES-21, C-04, RA-01, RA-13, PAIR-07 |
| Blockers addressed | BLK-05 |
| Stories | US-AZ-012 |
| Related | ADR-001, ADR-010 |
| Status | Proposed |

**Y-statement.** In the context of the order-entry screen keeping the order being typed in `InProc` session (CS-16), facing draft types that cannot be serialised and so cannot move to a shared session store without a code change (BLK-05), we decided to **provide no session cache in r1 and run one web instance with client affinity**, to meet US-AZ-012 and keep cost down (C-04), accepting that a restart, platform patch or deployment **loses the draft the user was typing**.

## Context

- The draft is an `Order` object stored under `Session["DraftOrder"]` (`OrdersController.cs:13, 51, 57, 70, 90`); `Order` and `OrderLine` are not marked serialisable (`Order.cs:7`, `OrderLine.cs:3`). Session timeout is 60 minutes (`Web.config:24`).
- The draft is **not order data**: nothing is written to the database before `Submit` (`OrderService.cs:105`). **ASSUMPTION (RA-13, owner Lena Varga):** NFR-06 (RPO 1 h, RTO 4 h) covers the database, not drafts.
- Today it is one server with no load balancer (CS-06), so the behaviour is the same as now, except that Azure restarts and patches more often.

## Options considered

| Option | Verdict |
|---|---|
| A. One instance, `InProc` session, client affinity on, no cache | **Chosen** for r1. |
| B. Azure Managed Redis / Cache for Redis as session store | Rejected for r1: needs the code change first (BLK-05), adds a private endpoint and a monthly line (C-04), and US-AZ-012 keeps hosting free of a cache. |
| C. Two or more instances with `InProc` | Rejected: affinity-only sessions fail on instance loss and scale-in. |
| D. Store the draft in the database (new table) | The .NET track's decision (PAIR-07); the right long-term fix, before any scale-out. |

## Decision

1. No cache, no session-store setting; `InProc` session stays; **one instance** in `tst` and `prd`; client affinity on (ADR-001).
2. **Deploy only in the Sunday window** (and outside Monday to Saturday 06:00 to 20:00 CET), so users do not lose drafts in business hours. Platform patching times cannot be controlled fully (**ASSUMPTION**): a restart in business hours loses open drafts. **Emergency exception:** the human-gated rule in ADR-001 decision 5 (named approver Ahmed Benali; Lena Varga told first because drafts are lost).
3. The hand-off to the .NET track (change 7): keep the draft out of in-process session before any scale-out; **OPEN** (PAIR-07, owner Ahmed Benali).

## Consequences

- (+) No extra service; simplest to run; no private endpoint for a cache.
- (-) A restart during business hours loses open drafts (a user retypes, at worst a few minutes of work); no order data is lost.
- (-) No scale-out and no zone-redundant web tier until change 7 is done: the single instance is also a single point of failure inside the region (see ADR-010).
