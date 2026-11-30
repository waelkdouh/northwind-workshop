---
description: "Append-only log of squad decisions and their rationale"
---

# Squad Decisions

Entries are appended below in chronological order. Each entry records the decision, its rationale, the turn it was made on, and a reference to an ADR when the decision is architecturally significant. Council Verdicts use the `## Council Verdict <timestamp> <topic-id>` heading and the schema in `skills/squad/references/rules/squad-council.md`; Discovery Verdicts and Intake Readiness Verdicts use their own headings and schemas from `skills/squad/references/rules/squad-discovery-gate.md` and `skills/squad/references/rules/squad-intake-gate.md`. Prior entries are never edited or removed.

## Initialization 2026-11-26T01:21:18.4699730+00:00

* Turn: 1
* Provenance: product
* Model routing: off

## Intake Readiness Verdict 2026-11-26T01:41:09.8245230+00:00 azure-dotnet-product-docs

* Topic: BRD, PRD, MVEs, backlog and releases for BA-01 (Azure) and BA-02 (.NET)
* Inputs Reviewed: knowledge-docs/business-case.md, knowledge-docs/current-state.md, knowledge-docs/engineering-standards.md
* Validator Dispatched: PRD Quality Reviewer
* Verdict: Ready-With-Gaps
* Remediation Cycles: 0

### Findings

| Dimension | Result | Blocking Gaps | Non-Blocking Gaps |
|-----------|--------|---------------|-------------------|
| Completeness | pass | none | G-04 staff Entra sign-in not listed under BA-01; G-05 invoice share and SMTP relay ownership; G-06 portal hosting and cost ownership; G-13 traceability table and publishing tool not named in request |
| Clarity | pass | none | G-09 'portal launch' undefined versus pilot and general availability; G-11 SM-07 baseline servers |
| Testability | pass | none | G-10 no portal load model for NFR-01 and NFR-02; G-12 MVEs must be desk or local tests under ES-27; G-07 availability, RPO/RTO and cost feasibility unvalidated; G-08 cutover inside the Sunday window unproven |
| Consistency | pass | none | G-01 BR-04 'always up to date' versus nightly StockPilot batch (CS-10); carried as ASSUMPTION and OPEN for Lena Varga |
| Scope Boundaries | pass | none | G-02 code change versus hosting ownership; G-03 cross-track timing as OPEN dependencies; G-14 Git tags only after approval; repository is not yet a Git repository |

### Clarifying Questions

* Q1 BR-04 freshness versus nightly batch and source of Delivered (Lena Varga)
* Q2 Owner of CS-13..CS-17 code changes and staff Entra sign-in (Ahmed Benali)
* Q3 Portal pilot dependence on the Azure test environment and cutover date (Marc Dubois, Ahmed Benali)
* Q4 Invoice PDFs and SMTP relay location (Ahmed Benali, Julien Moreau)
* Q5 Definition and dates of portal launch and general availability (Lena Varga)
* Q6 Timing of OQ-01, OQ-02, OQ-03 answers (Lena Varga, Ahmed Benali)

### Recorded Assumptions

* BR-04 'up to date' means current Order Desk status with Picking and Shipped latency of up to one nightly sync
* Code changes belong to track-dotnet; hosting, data, network and IaC belong to track-azure
* dotnet-r1 is the pilot and a later release is general availability, dates to be confirmed
* NFR-01, NFR-03, NFR-05 and NFR-06 apply to the portal as well as Order Desk
* MVEs are desk, local or prototype tests; nothing is deployed (ES-27)

### Intake Gate

* Permits Downstream Dispatch: yes (Ready-With-Gaps)
* Blocking Gaps Outstanding: 0

## Roster Expansion 2026-11-30T00:41:52.3788400+00:00

* Run: azure-devops-publish-preview
* Turn retained: 33
* Added packs: (none)
* Added roles: backlog-executor
* Already present: (none)
* Previous provenance: product
* Provenance: product
* Pack resources: (none)
* Rationale: User confirmed adding the Squad Backlog Executor so the approved Azure DevOps publication can run behind the Impactful-Action Gate.
* Accounting: no model or Scribe dispatch; consumption.md, consumption-sessions.json when present, state.json, rates, notifications, and history are preserved byte-for-byte.

## 2026-11-30T00:43:51Z Approve publication of items.json 62e583953756 to waelconsulting/northwind-workshop (DEC-21 option A, no overrides)

* Turn: 34
* Rationale: User approved the hash-bound preview with defaults DEC-01..DEC-20 and DEC-21 A; roster expanded with Squad Backlog Executor; approval released the Impactful-Action Gate for pilot batch B0 only, later batches wait for a proceed after the pilot read-back.

## 2026-11-30T01:03:42Z Escape angle brackets in ADO descriptions and acceptance criteria; re-issue payload as items-v2.json c08ea70a483d

* Turn: 36
* Rationale: Azure DevOps strips angle-bracket tokens even inside code spans (EP-AZ-05 id 122 lost <yyyymmdd>). User chose to escape < and > as &lt; and &gt; in 22 affected items, correct item 122 and approve the v2 hash by that answer.

## 2026-11-30T01:11:13Z Accept ADO storing double quotes as &quot; and continue all batches

* Turn: 38
* Rationale: User chose accept after item 130 showed Azure DevOps encodes double quotes (75 items, 228 quotes); tolerance rule covers quote entity, tag re-sorting, verified lt/gt entity round trip and process defaults; any other difference stops the batch.
