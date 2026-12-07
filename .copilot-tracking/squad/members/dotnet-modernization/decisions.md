---
description: "Append-only log of squad decisions and their rationale"
---

# Squad Decisions

Entries are appended below in chronological order. Each entry records the decision, its rationale, the turn it was made on, and a reference to an ADR when the decision is architecturally significant. Council Verdicts use the `## Council Verdict <timestamp> <topic-id>` heading and the schema in `skills/squad/references/rules/squad-council.md`; Discovery Verdicts and Intake Readiness Verdicts use their own headings and schemas from `skills/squad/references/rules/squad-discovery-gate.md` and `skills/squad/references/rules/squad-intake-gate.md`. Prior entries are never edited or removed.

## Initialization 2026-12-06T22:27:38.3007580+00:00

* Turn: 1
* Provenance: modernization +dotnet
* Model routing: off
* Pack resources: migrate-dotnet8-to-dotnet9=declined; migrate-dotnet9-to-dotnet10=available; migrate-dotnet10-to-dotnet11=declined; migrate-nullable-references=declined; dotnet-aot-compat=declined; msbuild-modernization=available; convert-to-cpm=declined; migrate-vstest-to-mtp=available; test-value-evidence=available; coverage-analysis=available; dotnet-breaking-changes=available; exp-mock-usage-analysis=declined; analyzing-dotnet-performance=declined; microbenchmarking=declined; dotnet-trace-collect=declined; dotnet-webapi=declined; author-component=declined; optimizing-ef-core-queries=declined; csharp-refactoring=available; msbuild=available

## 2026-12-07T01:24:15Z Intake Waiver

* Turn: 2
* Rationale: depth=quick under mode=autopilot: the intake gate applies (inputs are docs/product/releases/dotnet-r1.md, docs/product/backlog-dotnet.md and knowledge-docs) but the roster has no intake-validator and the user cannot be asked. Waived per quick-depth Intake Waiver; intake did not run. Inputs were authored and reviewed by the product squad; open questions are carried as OPEN items in the research artifact.

## Council Verdict 2026-12-07T01:28:52.8373170+00:00 dotnet-r1-pre-implementation-council

* Topic: Pre-implementation council for the dotnet-r1 modernization plan
* Proposal Ref: .copilot-tracking/squad/members/dotnet-modernization/plans/2026-12-06/dotnet-r1-modernization-plan.md
* Council Members Dispatched: architect
* Council Members Not Proposed: security — No security role on this roster; its lens (secrets, deny-by-default auth, anti-forgery, open redirect) was covered briefly by the architect; cost-manager — No cost lens: code modernization only, cost sits with azure-migration; product-owner — No product-fit question; scope is fixed by the approved release; rai — No AI component
* Verdict: Go-With-Conditions

### Findings by Role

| Role | Verdict | Risk | Blocking Issues | Conditions | Suggested Follow-ups |
|------|---------|------|-----------------|------------|----------------------|
| architect | Conditional | Risk: Medium | none | Scope the Phase 2 secret grep to Core and Tests and fix the SqlOrderDeskStore comment; Rewrite Error.cshtml (HandleErrorInfo does not exist); no exception detail outside Development; Pin request culture explicitly and test money/date rendering; Decide SqlClient Encrypt/TrustServerCertificate by configuration and record it in an ADR; Cookie SecurePolicy Always, HSTS/HTTPS redirect, forwarded headers, explicit data-protection key decision; Sign-out as POST with anti-forgery; Url.IsLocalUrl on every return/redirect parameter; Deny-by-default test: every action challenges anonymous users; AutoValidateAntiforgeryToken globally plus a test that every POST is validated; Map the name claim explicitly (no inbound claim mapping); stable draft-store key with expiry and size cap; Credential seam: certificate or federated identity, fail-fast, never a ClientSecret setting; extend secret scan patterns | Add a Windows or Linux CI run (OPEN-4) and a database-backed smoke test (OPEN-12); Resolve LB-19..21 provenance with the product owner; Tidy plan placeholders DEC-2 and LB numbering |

### Synthesis

* Blocking Issues: none
* Conditions: (architect) Scope the Phase 2 secret grep to Core and Tests and fix the SqlOrderDeskStore comment; (architect) Rewrite Error.cshtml (HandleErrorInfo does not exist); no exception detail outside Development; (architect) Pin request culture explicitly and test money/date rendering; (architect) Decide SqlClient Encrypt/TrustServerCertificate by configuration and record it in an ADR; (architect) Cookie SecurePolicy Always, HSTS/HTTPS redirect, forwarded headers, explicit data-protection key decision; (architect) Sign-out as POST with anti-forgery; Url.IsLocalUrl on every return/redirect parameter; (architect) Deny-by-default test: every action challenges anonymous users; (architect) AutoValidateAntiforgeryToken globally plus a test that every POST is validated; (architect) Map the name claim explicitly (no inbound claim mapping); stable draft-store key with expiry and size cap; (architect) Credential seam: certificate or federated identity, fail-fast, never a ClientSecret setting; extend secret scan patterns
* Suggested Follow-ups: (architect) Add a Windows or Linux CI run (OPEN-4) and a database-backed smoke test (OPEN-12); (architect) Resolve LB-19..21 provenance with the product owner; (architect) Tidy plan placeholders DEC-2 and LB numbering

### Implementation Gate

* Permits Implementation Dispatch: yes (Go-With-Conditions)
* Conditions Outstanding: 10
