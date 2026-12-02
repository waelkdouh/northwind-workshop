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

## 2026-12-02T05:34:41Z Route the Order Desk Azure migration planning to azure-migration

* Turn: 3
* Run: run-azr1-01
* Request: Plan the Order Desk and database move to Azure for release azure-r1: assessment, architecture, diagrams, Bicep, cost, migration plan, application changes
* Rationale: Request matches the Azure track meta-pattern (BA-01, Lyon exit, azure-rN release) and the explicit squad target; run at depth quick in autopilot through research, plan, architecture, IaC, cost, migration plan, review and fix loops with one stage at a time
* Route kind: targeted-autopilot (explicit squad=azure-migration; autopilot depth quick; routing=off). Untargeted federation autopilot was not run, so no federation autopilot-run summary is written.
* Sub-squad: azure-migration; Turn: 17; Outcome: Deliverables written and reviewed, closing verdict PASS-WITH-OPEN-ITEMS; diagram PNG and SVG render pending because the diagrams library could not be downloaded (files.pythonhosted.org unreachable)
* Decision Refs: .copilot-tracking/squad/members/azure-migration/decisions.md#2026-12-02t053017z-closing-review-verdict-for-the-azure-r1-migration-deliverables
* Not selected: product. No product state, history or deliverable was written; product/state.json is unchanged.
* Cost Preflight: not-requested (no ceiling configured). Root totals preserved at estCostUsd 79.1771 and estCreditsTotal 7917.71.
* Cost reconciliation: not performed. The root totals do not include the azure-migration member total of 41.2139 USD (4121.39 credits, exact-native through 2026-12-02T05:30:16.601Z). The pre-dispatch federation snapshot was not taken, so the baseline cannot be proven. The scripted writer refused with exit 2, and this cold write does not claim reconciliation.
* Orchestration: coordinator and Scribe overhead are recorded in history/Squad Scribe.md from the documented estimator floor and the Scribe agent pin. No measured or billed telemetry exists. The overhead is not folded into root totals.
* Open items: human decisions DO-24, DO-26 to DO-31, CE-O14 and MP-02 remain open in the member root; the diagram render is pending; the turn 8 Modernization Planner deliverable under docs/migration is outside its roster root and could not be proven by the verifier. No federation escalation was raised.
