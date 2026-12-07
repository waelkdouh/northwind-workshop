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

## 2026-12-06T22:23:56Z Repair federation root totals from registered member ledgers

* Turn: 4
* Run: none (cold federation root accounting repair, human-approved in chat on 2026-12-06)
* Rationale: The root currentRun totals (79.1771 USD / 7917.71 credits, turn 3, updated 2026-12-02T05:34:41Z) did not include the azure-migration member total registered after turn 2 and were below the sum of the registered member totals. The root was never re-summed after azure-migration continued to turn 17, so Initialize-SquadFederation.ps1 refused with 'Prior federation totals do not cover the existing member totals.' This repair re-sums the root from the members' verified totals. No member, federation.md or meta-routing.md file was touched.
* Member totals used (members' state.json currentRun, equal to each member consumption.md Total row, basis exact-native; Measure-SquadLedger -Check PASS on both members): members/product 78.7701 USD / 7877.01 credits (turn 43); members/azure-migration 41.2139 USD / 4121.39 credits (turn 17). Sum: 119.9840 USD / 11998.40 credits.
* Root orchestration overhead kept: 0.4573 USD / 45.73 credits, the sum of the three Squad Scribe orchestration blocks recorded in history/Squad Scribe.md, priced at the root consumption-rates.md rows. Two Claude Sonnet 4.6 default-tier blocks (turn 2 expansion and turn 3 coordinator, 0.20352 USD each) were already in the old 79.1771 total, which reconciles exactly to 78.7701 + 0.40704. The turn 3 cold Scribe block (Claude Haiku 5.5 fast tier, 0.05026 USD) was recorded in history but never folded into the root total; it is folded now so the root carries every recorded root orchestration block. The overhead was not invented or made negative.
* This dispatch: estimated Scribe orchestration overhead 0.0748 USD / 7.48 credits, basis estimated (Claude Haiku 5.5, agent-pinned, 22 tool rounds, dispatch-size proxies: base 40,000 tokens, growth 4,000 per round, output 800 per round, flat base-rate pricing). It is an estimate, not measured or billed telemetry.
* Before: estCostUsd 79.1771; estCreditsTotal 7917.71; turn 3; updated 2026-12-02T05:34:41Z.
* After: estCostUsd 120.5161; estCreditsTotal 12051.61; turn 4; updated 2026-12-06T22:23:56Z. Arithmetic: 119.9840 + 0.4573 + 0.0748 = 120.5161 USD; 11998.40 + 45.73 + 7.48 = 12051.61 credits.
* Validator margin after repair: root minus member sum = 0.5321 USD / 53.21 credits, both at least zero.
* Unchanged: subSquads, activeSubSquads, mode, notify, openEscalations, currentRun.costPreflight (not-requested), sessionModel and modelOverrides.
* Open items: this repair is a hand-derived root aggregate because Measure-SquadLedger -Write rejects federation roots. The member estimate-only derivation (no session journal) differs from the persisted exact-native totals: members/product 154.0123 USD and members/azure-migration 41.2085 USD. The persisted exact totals are the validator input and passed -Check, but the coordinator should review the product gap. The dotnet-modernization member was not created; that is a separate coordinator step.

## 2026-12-06T22:27:40.5070950+00:00 Expand federation

* Turn: 5
* Run: init-dotnet-modernization-20261206
* Rationale: Add the confirmed sub-squad members through the deterministic Federation Init transaction.
* Sub-squad: dotnet-modernization; Profile: modernization +dotnet; Owner: Wael Kdouh; Description: Modernize Order Desk in src/ from .NET Framework 4.8 to .NET 10 (SDK-style projects, test-runner migration, ASP.NET Core MVC) as the enabler of the Customer Portal and Azure platform services (BA-02, ES-13 to ES-19), built from docs/product/releases/dotnet-rN (tags product/dotnet-rN), starting with dotnet-r1; Azure design, IaC, cost and migration planning stay with azure-migration; Routes: .NET track: BA-02 Order Desk from .NET Framework 4.8 to .NET 10, SDK-style projects, MSTest v1 to dotnet test, ASP.NET MVC 5 to ASP.NET Core MVC, src/, releases product/dotnet-rN, .NET modernization notes (docs/modernization) and Order Desk application changes in src/ (AC-20 to AC-23 from azure-migration are read-only input); Decision Ref: .copilot-tracking/squad/members/dotnet-modernization/decisions.md#initialization-2026-12-06t22273830075800000
