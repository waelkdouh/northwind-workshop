---
description: "Append-only log of squad federation routing decisions and their rationale"
---

# Squad Federation Decisions

Entries are appended below in chronological order.

## 2026-12-01T19:37:17.9411180+00:00 Promote single squad as product

* Turn: 1
* Rationale: Adopt the existing single squad without rebuilding its roster, history, or deliverables.
* Profile: product
* Prefix mapping: `.copilot-tracking/squad/` → `.copilot-tracking/squad/members/product/`
* Prefix mapping: `.copilot-tracking/plans/` → `.copilot-tracking/squad/members/product/plans/`
* Prefix mapping: `.copilot-tracking/research/` → `.copilot-tracking/squad/members/product/research/`
* Prefix mapping: `.copilot-tracking/reviews/` → `.copilot-tracking/squad/members/product/reviews/`
* Prefix mapping: `.copilot-tracking/workitems/` → `.copilot-tracking/squad/members/product/workitems/`
* Kept at tracking root by confirmed choice: `.copilot-tracking/prd-sessions/`
* Kept at tracking root by confirmed choice: `.copilot-tracking/review-scratch/`

## 2026-12-02T01:37:16.8038540+00:00 Expand federation

* Turn: 2
* Run: add-azure-migration-20261201
* Rationale: Add the confirmed sub-squad members through the deterministic Federation Init transaction.
* Sub-squad: azure-migration; Profile: modernization +azure-cloud; Owner: Wael Kdouh; Description: Plan the move of Order Desk and its database from the Lyon data centre to Azure (BA-01; C-01 to C-04, C-06): FinOps cost, PaaS reliability, compliance, target architecture, IaC and migration plan, built from docs/product/releases/azure-rN (tags product/azure-rN), starting with azure-r1; Routes: Azure track: BA-01 Lyon data-centre exit, Order Desk and database to Azure, releases product/azure-rN, Azure FinOps cost estimate, PaaS reliability, compliance, target architecture (docs/architecture), IaC (infra/), migration plan (docs/migration); Decision Ref: .copilot-tracking/squad/members/azure-migration/decisions.md#initialization-2026-12-02t01371457193500000
