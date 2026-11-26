# Traceability: business and non-functional requirements mapped to stories (BA-01 and BA-02)

> **Draft for review — not approved. Business case status: Approved for discovery. Not yet approved for build.**
> Nothing described here has been built, deployed, committed, tagged or published. (source: ES-27, ES-31)

## 1. Document control and how to read

| Field | Value |
|---|---|
| Title | Traceability table: business requirements (BR) and non-functional requirements (NFR) in scope, mapped to the stories that cover them (business area BA-01 "Platform and data-centre exit" and BA-02 "Ordering and customer self-service") |
| Version | 0.1 draft |
| Date | 2026-11-25 |
| Revision | 0.1 draft, 2026-11-25: BR-07 set to Partly covered (invoice-year rule OPEN, OPN-19; invoice store OPEN, OPN-04) with the §3 and §8 counts (20 covered, 11 partly covered, 1 not covered); US-AZ-070 removed from the BR-09 covering stories and noted under PAIR-05; ASM and OPN rows aligned to the README master register wording; R17 and R18 added. |
| Owner | Lena Varga, Head of Customer Operations (product owner). The author of this draft is the dispatched Squad Technical Writer agent. |
| Status | Draft for review — not approved. Business case status: Approved for discovery. Not yet approved for build. The release files say "planned, not approved". Approval to build is an OPEN item (OPN-202, owner Marc Dubois). |
| Scope | BA-01 (`track-azure`) and BA-02 (`track-dotnet`). BA-03 is out of scope (section 2.2). |
| Sources read | The per-story `Source:` lines of [backlog-azure.md](./backlog-azure.md) (71 stories) and [backlog-dotnet.md](./backlog-dotnet.md) (76 stories), read by a read-only script (derived); the coverage sections (section 8) of both files; [backlog.md](./backlog.md); the six files in [releases/](./releases/); [product-requirements.md](./product-requirements.md) sections 9.8, 16 and 17; [business-requirements.md](./business-requirements.md); `knowledge-docs/business-case.md` (sections 3, 4 and 7) and `knowledge-docs/engineering-standards.md` (ES-01 to ES-07, ES-30, ES-31, ES-39). |
| Companion documents | [backlog.md](./backlog.md), [backlog-azure.md](./backlog-azure.md), [backlog-dotnet.md](./backlog-dotnet.md), [product-requirements.md](./product-requirements.md), [business-requirements.md](./business-requirements.md), [releases/](./releases/). |

**How to read this file**

* Acronyms: BR is business requirement. NFR is non-functional requirement. C is constraint. SM is success measure. BA is business area. MoSCoW is the priority scale Must, Should, Could, Won't. CET is Central European Time. RPO is recovery point objective and RTO is recovery time objective. WCAG is Web Content Accessibility Guidelines. ESU is extended security updates. MVE is minimum viable experiment. IaC is infrastructure as code. CS and ES are identifiers from the current-state and engineering-standards documents. OQ is an open question from the business case. ASM is an assumption and OPN is an open item.
* A story is written `US-AZ-nnn` (track-azure) or `US-NET-nnn` (track-dotnet). Each story is shown with its track tag and its release tag, for example `(track-dotnet, dotnet-r2)`. An unplanned story carries only its track tag and is shown as `unplanned`.
* The coverage status is set as follows. **ASM-801** applies. The owner confirms or changes each status.
  * **Covered**: planned stories cite the identifier and deliver it as written. Open items in the note do not change what the planned stories do.
  * **Partly covered**: part of the identifier, as written, has no planned story. Or a planned story depends on an unplanned story or on an OPEN decision that changes what it does.
  * **Not covered**: no planned story cites the identifier. An identifier that only unplanned stories cite is not covered.
* "Supporting" marks a story that cites the identifier but does not, on its own, make the identifier covered.
* Every mapping comes from the story's `Source:` line. Where a coverage table, the PRD or a release file disagrees with those lines, section 10 records the difference and the line that was followed.
* All counts in this file are derived by script from the two backlog files and the six release files. Dates are indicative (ASM-19). Git tags are pending approval and none exists (ASM-14). (source: ES-02, ES-31)

## 2. Scope

### 2.1 In scope

The in-scope business areas and their identifiers are those of the business case, section 4. (source: BC section 4)

| Business area | Track | Identifiers in scope (business case section 4) | Count (derived) |
|---|---|---|---|
| BA-01 Platform and data-centre exit | `track-azure` | BR-13, NFR-01, NFR-03, NFR-05, NFR-06, C-01, C-02, C-03, C-04, C-06, SM-07 | 11 |
| BA-02 Ordering and customer self-service | `track-dotnet` | BR-01 to BR-12, NFR-02, NFR-04, NFR-05, NFR-07, NFR-08, C-05, SM-01 to SM-04 | 22 |

NFR-05 is listed under both areas, so the number of unique in-scope identifiers is 32 (derived): 13 BR, 8 NFR, 6 C and 5 SM.

### 2.2 Out of scope: BA-03 only

BA-03 "Delivery claims and credit notes" (`track-power-platform`) is out of scope. This is the exact list fixed for the product set (product-requirements.md section 4.2). Nothing else about BA-03 is listed in this file.

* BR-14, BR-15, BR-16, BR-17, BR-18, BR-19.
* NFR-09.
* C-07, C-08.
* SM-05, SM-06.
* OQ-04, OQ-05.
* P-06.
* ES-32 to ES-37.

NFR-03 and NFR-04 also apply to BA-03 (business case section 4). They are in scope here, but only for the BA-01 and BA-02 stories. (source: BC section 4, ES-30)

## 3. Coverage summary (derived)

| Identifier group | In scope | Covered | Partly covered | Not covered |
|---|---|---|---|---|
| BR-01 to BR-13 | 13 | 7 | 6 | 0 |
| NFR-01 to NFR-08 | 8 | 5 | 3 | 0 |
| C-01 to C-06 | 6 | 6 | 0 | 0 |
| SM-01 to SM-04 and SM-07 | 5 | 2 | 2 | 1 |
| Total | 32 | 20 | 11 | 1 |

* Covered BR: BR-02, BR-03, BR-05, BR-06, BR-10, BR-12, BR-13.
* Partly covered BR: BR-01, BR-04, BR-07, BR-08, BR-09, BR-11.
* Covered NFR: NFR-01, NFR-03, NFR-05, NFR-06, NFR-07. Partly covered NFR: NFR-02, NFR-04, NFR-08.
* Covered SM: SM-01, SM-07. Partly covered SM: SM-02, SM-04. Not covered: SM-03.
* Section 8 lists the 12 identifiers that are partly covered or not covered, with the reason and the OPEN item for each. (source: ES-06)

## 4. Table A: BR traceability (BR-01 to BR-13)

Each row lists every story whose `Source:` line cites the BR. The business area and MoSCoW priority come from the business case, section 3.1. The short requirement wording is a paraphrase. The full wording is in [business-requirements.md](./business-requirements.md). (source: BC section 3.1, ES-06)

| ID | Requirement (short) | MoSCoW | BA | Track | Epic(s) | Covering stories (track, release) | Release(s) | Coverage | Note |
|---|---|---|---|---|---|---|---|---|---|
| BR-01 | A customer user signs in and sees only the orders of their own company | Must | BA-02 | track-dotnet | EP-NET-07 | US-NET-025 (track-dotnet, dotnet-r2); US-NET-026 (track-dotnet, dotnet-r2); US-NET-027 (track-dotnet, dotnet-r2); US-NET-028 (track-dotnet, dotnet-r2); US-NET-029 (track-dotnet, dotnet-r2); US-NET-030 (track-dotnet, dotnet-r2); US-NET-031 (track-dotnet, dotnet-r2) | dotnet-r2 | Partly covered | Scoping and sign-in code are planned in dotnet-r2, and the stories are provider-neutral. The identity provider is not chosen (OQ-01, OPN-06). The provider settings (US-NET-072) and the Azure side of customer identity (US-AZ-069) are unplanned until OPN-06 and OPN-201 are answered. Both unplanned stories cite NFR-04 and OQ-01, not BR-01. (source: BR-01, NFR-04, OQ-01) |
| BR-02 | A customer user sees the company's orders of the last 24 months, with date, status and total | Must | BA-02 | track-dotnet | EP-NET-08 | US-NET-032 (track-dotnet, dotnet-r2); US-NET-033 (track-dotnet, dotnet-r2) | dotnet-r2 | Covered | The 24-month window and paging are planned. The size of the largest customer list is OPEN (OPN-17), and it affects only the NFR-02 test. (source: BR-02, NFR-02) |
| BR-03 | A customer user opens an order and sees its lines, quantities, prices, address and status | Must | BA-02 | track-dotnet | EP-NET-08 | US-NET-034 (track-dotnet, dotnet-r2); US-NET-035 (track-dotnet, dotnet-r2) | dotnet-r2 | Covered | The staff identity in `CreatedBy` is kept off the customer page (US-NET-035). (source: BR-03, BR-10, BR-12) |
| BR-04 | A customer user sees the status as one of six values; the status is "always up to date" | Must | BA-02 | track-dotnet (supporting: track-azure) | EP-NET-07, EP-NET-08, EP-NET-12, EP-AZ-05 (supporting) | US-NET-031 (track-dotnet, dotnet-r2); US-NET-036 (track-dotnet, dotnet-r2); US-NET-037 (track-dotnet, dotnet-r2); US-NET-053 (track-dotnet, dotnet-r2); US-AZ-039 (track-azure, azure-r2, supporting). Not planned: US-NET-074 (track-dotnet, unplanned) | dotnet-r2; azure-r2 (supporting) | Partly covered | The six statuses are planned (ASM-17). "Always up to date" cannot be met as written, so the freshness statement applies: **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? US-NET-074 (Dutch status words) is unplanned. US-AZ-039 (alert when the nightly exchange fails) is counted as supporting (ASM-802). (source: BR-04, CS-10, C-03) |
| BR-05 | A customer user copies a previous order and changes it before submitting | Must | BA-02 | track-dotnet | EP-NET-07, EP-NET-09 | US-NET-030 (track-dotnet, dotnet-r2); US-NET-038 (track-dotnet, dotnet-r2); US-NET-039 (track-dotnet, dotnet-r2); US-NET-040 (track-dotnet, dotnet-r2) | dotnet-r2 | Covered | A copy keeps the product and quantity, not the price. An inactive product is handled line by line (US-NET-040; ASM-614). (source: BR-05, CS-20) |
| BR-06 | A submitted portal order appears in Order Desk without re-keying, with status Received | Must | BA-02 | track-dotnet | EP-NET-09 | US-NET-043 (track-dotnet, dotnet-r2); US-NET-045 (track-dotnet, dotnet-r2) | dotnet-r2 | Covered | The submit creates the order with status Received (US-NET-043), with no re-keying (US-NET-045). The .NET coverage table also names US-NET-044; its Source line does not (section 10, R15). (source: BR-06, C-05) |
| BR-07 | A customer user downloads the PDF invoice of a Delivered order | Should | BA-02 | track-dotnet | EP-NET-10 | US-NET-059 (track-dotnet, dotnet-r3); US-NET-060 (track-dotnet, dotnet-r3); US-NET-061 (track-dotnet, dotnet-r3); US-NET-062 (track-dotnet, dotnet-r3) | dotnet-r3 | Partly covered | The download is limited to Delivered orders with an invoice number (US-NET-061, US-NET-062). The invoice-year rule sits in one tested place (US-NET-060) and is open (ASM-20, OPN-19); the open rule can change the download path. The invoice store is OPEN (OPN-04). US-AZ-040 to US-AZ-042 (azure-r2) do not cite BR-07. (source: BR-07, CS-08, CS-14) |
| BR-08 | A customer administrator invites and removes users of their own company | Should | BA-02 | track-dotnet | EP-NET-11 | US-NET-063 (track-dotnet, dotnet-r3); US-NET-064 (track-dotnet, dotnet-r3); US-NET-065 (track-dotnet, dotnet-r3); US-NET-066 (track-dotnet, dotnet-r3) | dotnet-r3 | Partly covered | The stories are written for any customer. Whether customer administrators exist for every customer, or only for large ones, is OPEN (OQ-03, OPN-06). The answer may change these stories. (source: BR-08, OQ-03) |
| BR-09 | A customer user receives an e-mail when the order becomes Shipped | Could | BA-02 | track-dotnet (Azure relay unplanned) | EP-NET-13 | US-NET-067 (track-dotnet, dotnet-r3); US-NET-068 (track-dotnet, dotnet-r3); US-NET-069 (track-dotnet, dotnet-r3) | dotnet-r3 | Partly covered | The .NET side is planned in dotnet-r3. The e-mail relay or service is unplanned until OPN-04, OPN-11 and OPN-16 are answered. The recipients are OPEN (OPN-607). No code in `src/` sends e-mail today (OPN-16). The unplanned Azure relay story US-AZ-070 (track-azure, unplanned) carries the Azure relay need (PAIR-05); it cites CS-12, ES-25 and C-01, not BR-09, so it is not counted for BR-09. (source: BR-09, CS-12) |
| BR-10 | Staff can see whether an order was placed through the portal or entered by staff | Must | BA-02 | track-dotnet | EP-NET-08, EP-NET-09, EP-NET-14 | US-NET-035 (track-dotnet, dotnet-r2); US-NET-044 (track-dotnet, dotnet-r2); US-NET-046 (track-dotnet, dotnet-r2); US-NET-047 (track-dotnet, dotnet-r2); US-NET-049 (track-dotnet, dotnet-r2); US-NET-070 (track-dotnet, dotnet-r3, supporting) | dotnet-r2; dotnet-r3 (supporting) | Covered | The server sets the Portal channel (US-NET-044), and staff see it (US-NET-046). US-NET-070 shows staff the share of portal orders in dotnet-r3 (supporting). (source: BR-10, BC section 3.1) |
| BR-11 | The portal is available in French and English; Dutch is requested by Belgian customers | Should | BA-02 | track-dotnet | EP-NET-12 | US-NET-051 (track-dotnet, dotnet-r2); US-NET-052 (track-dotnet, dotnet-r2); US-NET-053 (track-dotnet, dotnet-r2). Not planned: US-NET-073 (track-dotnet, unplanned); US-NET-074 (track-dotnet, unplanned) | dotnet-r2 (French and English) | Partly covered | French and English are planned for the first portal release (ASM-18). Dutch is not planned until OQ-02 is answered (OPN-06). (source: BR-11, OQ-02) |
| BR-12 | The portal shows the customer's own negotiated price, not the list price | Must | BA-02 | track-dotnet | EP-NET-08, EP-NET-09 | US-NET-034 (track-dotnet, dotnet-r2); US-NET-041 (track-dotnet, dotnet-r2); US-NET-042 (track-dotnet, dotnet-r2) | dotnet-r2 | Covered | The customer's negotiated price is shown (US-NET-041). Pricing rules are unchanged and the pricing tests keep their assertions (US-NET-042). (source: BR-12, CS-20) |
| BR-13 | Staff keep working through the move to Azure; planned downtime stays in the Sunday window | Must | BA-01 | track-azure | EP-AZ-02, EP-AZ-03, EP-AZ-04, EP-AZ-05, EP-AZ-06, EP-AZ-12 | US-AZ-026 (track-azure, azure-r2); US-AZ-027 (track-azure, azure-r2); US-AZ-028 (track-azure, azure-r2); US-AZ-029 (track-azure, azure-r2); US-AZ-030 (track-azure, azure-r2); US-AZ-031 (track-azure, azure-r2); US-AZ-032 (track-azure, azure-r2); US-AZ-033 (track-azure, azure-r2); US-AZ-034 (track-azure, azure-r2); US-AZ-035 (track-azure, azure-r2); US-AZ-036 (track-azure, azure-r2); US-AZ-037 (track-azure, azure-r2); US-AZ-038 (track-azure, azure-r2); US-AZ-039 (track-azure, azure-r2); US-AZ-043 (track-azure, azure-r2); US-AZ-047 (track-azure, azure-r3); US-AZ-048 (track-azure, azure-r3); US-AZ-050 (track-azure, azure-r3); US-AZ-061 (track-azure, azure-r3); US-AZ-062 (track-azure, azure-r3); US-AZ-063 (track-azure, azure-r3); US-AZ-064 (track-azure, azure-r3); US-AZ-065 (track-azure, azure-r3); US-AZ-066 (track-azure, azure-r3) | azure-r2 (rehearsal, partly); azure-r3 | Covered | The rehearsal is in azure-r2. The production cutover is in azure-r3 (US-AZ-061 to US-AZ-066). The window is Sunday 06:00 to 12:00 CET. The target is 30 May 2027, with 13, 20 and 27 June 2027 as fallbacks (ASM-22). Whether the cutover fits the window is **ASSUMPTION (ASM-08)**. The StockPilot file contract is kept (C-03). (source: BR-13, C-01, C-03, CS-21) |

**Reading Table A.** BR-13 is covered only by Azure stories. No .NET story cites BR-13, which follows the split between the tracks. (source: ES-30)

## 5. Table B: NFR traceability (NFR-01 to NFR-08)

Each row lists every story whose `Source:` line cites the NFR. The business case gives no priority for NFRs. **ASSUMPTION (ASM-23):** each NFR is Must in the release that first exposes it. NFR-01, NFR-03, NFR-05 and NFR-06 also apply to the portal (**ASSUMPTION (ASM-06)**). NFR-03, NFR-04 and NFR-05 are shared across both tracks. NFR-09 is out of scope (section 2.2). (source: BC section 3.2, BC section 4, ES-30)

| ID | Requirement (short) | MoSCoW | BA | Track | Epic(s) | Covering stories (track, release) | Release(s) | Coverage | Note |
|---|---|---|---|---|---|---|---|---|---|
| NFR-01 | Availability of 99.5 % during business hours, Monday to Saturday 06:00 to 20:00 CET | Must (ASM-23) | BA-01; also the portal (ASM-06) | track-azure | EP-AZ-03, EP-AZ-04, EP-AZ-08, EP-AZ-12 | US-AZ-010 (track-azure, azure-r1); US-AZ-012 (track-azure, azure-r1); US-AZ-020 (track-azure, azure-r1); US-AZ-032 (track-azure, azure-r2); US-AZ-049 (track-azure, azure-r3); US-AZ-051 (track-azure, azure-r3); US-AZ-056 (track-azure, azure-r3); US-AZ-062 (track-azure, azure-r3); US-AZ-065 (track-azure, azure-r3) | azure-r1 (design, partly); azure-r2 (cutover runbook and rehearsal); azure-r3 | Covered | Design, an availability test and an alert are in azure-r1 (tst). Production hosting, the availability test and a weekly measure are in azure-r3. The measurement period is OPEN (OPN-302). US-AZ-012 cites NFR-01 for a draft that survives a restart, which is the .NET side. The PRD omits azure-r2 for this identifier (section 10, R4). (source: NFR-01, ASM-06) |
| NFR-02 | Order list and order detail pages respond in under 2 seconds for 95 % of requests | Must (ASM-23) | BA-02 | track-dotnet | EP-NET-08, EP-NET-15 | US-NET-033 (track-dotnet, dotnet-r2); US-NET-057 (track-dotnet, dotnet-r2); US-NET-058 (track-dotnet, dotnet-r2) | dotnet-r2 | Partly covered | The response-time proof and the paging are planned in dotnet-r2. The test uses a provisional load model (**ASSUMPTION (ASM-10)**; **OPEN (OPN-08)** and **OPEN (OPN-17)**). Database time needs a real SQL Server test (**OPEN (OPN-605)**). The hosting sizing story (US-AZ-051) cites NFR-01 and CS-06, not NFR-02. (source: NFR-02, CS-03) |
| NFR-03 | Customer data and order data stay in the European Union | Must (ASM-23) | BA-01; also the portal (ASM-06) | track-azure | EP-AZ-01, EP-AZ-03, EP-AZ-04, EP-AZ-06, EP-AZ-09, EP-AZ-12 | US-AZ-001 (track-azure, azure-r1); US-AZ-002 (track-azure, azure-r1); US-AZ-011 (track-azure, azure-r1); US-AZ-027 (track-azure, azure-r2); US-AZ-028 (track-azure, azure-r2); US-AZ-041 (track-azure, azure-r2); US-AZ-049 (track-azure, azure-r3); US-AZ-067 (track-azure, azure-r3). Not planned: US-AZ-071 (track-azure, unplanned) | azure-r1, azure-r2, azure-r3 | Covered | France Central is the primary region, and the EU-only policy is in place (US-AZ-002). Any secondary region must also be in the EU (ES-20). The conditional secondary copy (US-AZ-071) is unplanned until OPN-503 is answered. (source: NFR-03, ES-20) |
| NFR-04 | Customer users sign in with an identity managed outside the application; staff use Microsoft Entra ID accounts | Must (ASM-23) | BA-02; Azure side in BA-01 | track-dotnet, track-azure | EP-AZ-07, EP-NET-06, EP-NET-07 | US-NET-019 (track-dotnet, dotnet-r1); US-NET-020 (track-dotnet, dotnet-r1); US-NET-021 (track-dotnet, dotnet-r1); US-NET-023 (track-dotnet, dotnet-r2); US-NET-025 (track-dotnet, dotnet-r2); US-NET-026 (track-dotnet, dotnet-r2); US-NET-027 (track-dotnet, dotnet-r2); US-AZ-016 (track-azure, azure-r1); US-AZ-017 (track-azure, azure-r1); US-AZ-054 (track-azure, azure-r3). Not planned: US-NET-072 (track-dotnet, unplanned); US-AZ-069 (track-azure, unplanned) | dotnet-r1 (staff); dotnet-r2 (customers); azure-r1 and azure-r3 (Azure prerequisites, partly) | Partly covered | Staff sign-in code is in dotnet-r1. The Entra prerequisites and staff settings are in azure-r1 and azure-r3. Customer sign-in is provider-neutral in dotnet-r2. The provider settings (US-NET-072) and the Azure customer side (US-AZ-069) are unplanned until OPN-06 and OPN-201 are answered. Who owns the staff sign-in change, and the tenant settings, are OPEN (OPN-02, OPN-12). (source: NFR-04, OQ-01, CS-04) |
| NFR-05 | No secret (password, connection string with password, key) in source code or in configuration files | Must (ASM-23) | BA-01 and BA-02 (shared) | track-azure, track-dotnet | EP-AZ-01, EP-AZ-02, EP-AZ-04, EP-AZ-05, EP-AZ-06, EP-AZ-07, EP-AZ-08, EP-AZ-11, EP-NET-02 | US-AZ-006 (track-azure, azure-r1); US-AZ-008 (track-azure, azure-r1); US-AZ-013 (track-azure, azure-r1); US-AZ-014 (track-azure, azure-r1); US-AZ-015 (track-azure, azure-r1); US-AZ-017 (track-azure, azure-r1); US-AZ-019 (track-azure, azure-r1); US-AZ-025 (track-azure, azure-r1); US-AZ-028 (track-azure, azure-r2); US-AZ-035 (track-azure, azure-r2); US-AZ-038 (track-azure, azure-r2); US-AZ-041 (track-azure, azure-r2); US-AZ-047 (track-azure, azure-r3); US-AZ-052 (track-azure, azure-r3); US-AZ-053 (track-azure, azure-r3); US-NET-010 (track-dotnet, dotnet-r1); US-NET-011 (track-dotnet, dotnet-r1); US-NET-012 (track-dotnet, dotnet-r1). Not planned: US-AZ-069 (track-azure, unplanned) | azure-r1, azure-r2, azure-r3; dotnet-r1 | Covered | Key Vault, managed identity and private endpoints are in azure-r1 (tst), azure-r2 (database and exchange) and azure-r3 (prd). The code side (options pattern, no secret in files) is in dotnet-r1. The azure-r2 release file lists four of these stories as cited but not claimed (section 10, R6). (source: NFR-05, ES-17, ES-25) |
| NFR-06 | Recovery point objective (RPO) of 1 hour and recovery time objective (RTO) of 4 hours for order data | Must (ASM-23) | BA-01; also the portal (ASM-06) | track-azure | EP-AZ-04, EP-AZ-09 | US-AZ-027 (track-azure, azure-r2); US-AZ-044 (track-azure, azure-r2); US-AZ-045 (track-azure, azure-r2); US-AZ-058 (track-azure, azure-r3); US-AZ-059 (track-azure, azure-r3). Not planned: US-AZ-071 (track-azure, unplanned) | azure-r2 (design and restore test, partly); azure-r3 | Covered | Backup design for the two targets (US-AZ-044) and a restore test (US-AZ-045) are in azure-r2. Production backup, retention and the disaster-recovery runbook, with one verified restore in production, are in azure-r3 (US-AZ-058, US-AZ-059). Disaster recovery has never been tested (CS-23). Whether a secondary region is needed is OPEN (OPN-503). (source: NFR-06, CS-07, CS-23) |
| NFR-07 | The portal meets WCAG 2.2 level AA | Must (ASM-23) | BA-02 | track-dotnet | EP-NET-12 | US-NET-054 (track-dotnet, dotnet-r2); US-NET-055 (track-dotnet, dotnet-r2); US-NET-056 (track-dotnet, dotnet-r2) | dotnet-r2 | Covered | The accessibility stories for the order list, detail and form pages are planned, and the accessibility check is in the definition of done (US-NET-056). The automated checker and the manual review are OPEN (OPN-604). (source: NFR-07) |
| NFR-08 | Every change to an order (who, what, when, channel) is recorded for 7 years | Must (ASM-23) | BA-02; retention also BA-01 | track-dotnet, track-azure | EP-AZ-04, EP-AZ-05, EP-AZ-09, EP-AZ-12, EP-NET-06, EP-NET-09, EP-NET-14 | US-AZ-030 (track-azure, azure-r2); US-AZ-031 (track-azure, azure-r2); US-AZ-037 (track-azure, azure-r2); US-AZ-046 (track-azure, azure-r2); US-AZ-058 (track-azure, azure-r3); US-AZ-067 (track-azure, azure-r3); US-NET-020 (track-dotnet, dotnet-r1); US-NET-044 (track-dotnet, dotnet-r2); US-NET-048 (track-dotnet, dotnet-r2); US-NET-049 (track-dotnet, dotnet-r2); US-NET-050 (track-dotnet, dotnet-r2). Not planned: US-NET-075 (track-dotnet, unplanned); US-NET-076 (track-dotnet, unplanned) | azure-r2 and azure-r3 (retention); dotnet-r1 (names on the audit row); dotnet-r2 (audit coverage) | Partly covered | Audit coverage in code, including the channel on every status change (**ASSUMPTION (ASM-15)**), is planned in dotnet-r2. Retention settings and checks are in azure-r2 and azure-r3. The audit gaps in the StockPilot export and import SQL are unplanned (US-NET-075, US-NET-076) until OPN-14 is answered. The proposed fix in the Azure import job is ASM-511. The channel for StockPilot changes is OPEN (OPN-608). US-NET-020 is counted under dotnet-r1 (section 10, R7). (source: NFR-08, C-03) |

**Shared-NFR note.** NFR-03 and NFR-06 are carried by `track-azure` and also apply to the portal, so their stories are Azure stories. NFR-02 and NFR-07 are carried by `track-dotnet`. (source: ASM-06, ES-30)

## 6. Table C: constraints (C-01 to C-06) and success measures (SM-01 to SM-04, SM-07)

Each row lists every story whose `Source:` line cites the constraint or measure. A constraint is "Fixed" in the business case, section 3.3. A success measure is a target in section 3.4. For a success measure with no story, the row says "measure, no story" and gives the reason. (source: BC sections 3.3 and 3.4, ES-06)

| ID | Statement (short) | Type | BA | Track | Epic(s) | Covering stories (track, release) | Release(s) | Coverage | Note |
|---|---|---|---|---|---|---|---|---|---|
| C-01 | The data-centre lease ends on 30 June 2027; Order Desk must run in Azure before then | Fixed | BA-01 | track-azure | EP-AZ-01, EP-AZ-02, EP-AZ-04, EP-AZ-06, EP-AZ-12 | US-AZ-001 (track-azure, azure-r1); US-AZ-008 (track-azure, azure-r1); US-AZ-009 (track-azure, azure-r1); US-AZ-029 (track-azure, azure-r2); US-AZ-032 (track-azure, azure-r2); US-AZ-033 (track-azure, azure-r2); US-AZ-040 (track-azure, azure-r2); US-AZ-043 (track-azure, azure-r2); US-AZ-048 (track-azure, azure-r3); US-AZ-062 (track-azure, azure-r3); US-AZ-064 (track-azure, azure-r3); US-AZ-066 (track-azure, azure-r3); US-AZ-067 (track-azure, azure-r3). Not planned: US-AZ-070 (track-azure, unplanned) | azure-r1, azure-r2, azure-r3 | Covered | The landing zone, connectivity, the database move, the StockPilot exchange and the cutover all cite C-01. The cutover is in azure-r3. The target is 30 May 2027, with fallbacks (ASM-22). US-AZ-070 is unplanned. (source: C-01, ASM-22) |
| C-02 | The web server (Windows Server 2012 R2) and the database (SQL Server 2014) are past end of support; stop the ESU payments | Fixed | BA-01 | track-azure | EP-AZ-04, EP-AZ-10, EP-AZ-12 | US-AZ-023 (track-azure, azure-r1); US-AZ-026 (track-azure, azure-r2); US-AZ-067 (track-azure, azure-r3); US-AZ-068 (track-azure, azure-r3) | azure-r1, azure-r2, azure-r3 | Covered | The saving from stopping the old licences and ESU is shown in azure-r1 (US-AZ-023). The old servers are switched off and the ESU payments end in azure-r3 (US-AZ-067, US-AZ-068). US-AZ-068 is a Feature whose only sources are C-02 and SM-07. (source: C-02, CS-06, CS-07) |
| C-03 | StockPilot stays on premises until at least 2028, and its exchange with Order Desk keeps its file contract | Fixed | BA-01 (protected in BA-02) | track-azure; track-dotnet (protected) | EP-AZ-02, EP-AZ-05, EP-AZ-12, EP-NET-08, EP-NET-14 | US-AZ-009 (track-azure, azure-r1); US-AZ-034 (track-azure, azure-r2); US-AZ-035 (track-azure, azure-r2); US-AZ-036 (track-azure, azure-r2); US-AZ-037 (track-azure, azure-r2); US-AZ-038 (track-azure, azure-r2); US-AZ-048 (track-azure, azure-r3); US-AZ-063 (track-azure, azure-r3); US-NET-037 (track-dotnet, dotnet-r2, protected). Not planned: US-NET-075 (track-dotnet, unplanned); US-NET-076 (track-dotnet, unplanned) | azure-r1, azure-r2, azure-r3; dotnet-r2 (protected) | Covered | The export and import are rebuilt in azure-r2 with the same file contract. The first night run after cutover is checked (US-AZ-063). The unplanned audit-gap fix (US-NET-075, US-NET-076) cites C-03 and does not change StockPilot. The owner of that fix is OPEN (OPN-14). (source: C-03, CS-10) |
| C-04 | Target run cost of the Azure platform is at most EUR 1,500 a month (production and one test environment) | Fixed | BA-01 | track-azure | EP-AZ-01, EP-AZ-04, EP-AZ-06, EP-AZ-09, EP-AZ-10 | US-AZ-004 (track-azure, azure-r1); US-AZ-021 (track-azure, azure-r1); US-AZ-022 (track-azure, azure-r1); US-AZ-023 (track-azure, azure-r1); US-AZ-027 (track-azure, azure-r2); US-AZ-040 (track-azure, azure-r2); US-AZ-060 (track-azure, azure-r3). Not planned: US-AZ-071 (track-azure, unplanned) | azure-r1, azure-r2, azure-r3 | Covered | The cost model and its verdict are in azure-r1. The cost check in the target decision is in azure-r2. Budgets and alerts are in azure-r3. The figure is not yet shown to hold: MVE-AZ-01 is designed, not run. **ASSUMPTION (ASM-07)**, **OPEN (OPN-15)** and **OPEN (OPN-303)** apply. (source: C-04, ASM-07) |
| C-05 | The portal reuses Order Desk as the single source of truth; there is no second order database | Fixed | BA-02 | track-dotnet | EP-NET-04, EP-NET-07, EP-NET-09 | US-NET-017 (track-dotnet, dotnet-r1); US-NET-023 (track-dotnet, dotnet-r2); US-NET-024 (track-dotnet, dotnet-r2); US-NET-027 (track-dotnet, dotnet-r2); US-NET-030 (track-dotnet, dotnet-r2); US-NET-043 (track-dotnet, dotnet-r2) | dotnet-r1; dotnet-r2 | Covered | The draft order is kept out of the order store (US-NET-017). The portal lives in the existing `Web` project (**ASSUMPTION (ASM-16)**). Where the user-to-company mapping lives is OPEN (OPN-10). US-NET-017 is counted under dotnet-r1, which the PRD does not list (section 10, R11). (source: C-05, ES-13) |
| C-06 | The IT team is small and knows .NET and SQL Server well; platform services only, no Kubernetes | Fixed | BA-01 | track-azure | EP-AZ-01, EP-AZ-04, EP-AZ-11 | US-AZ-006 (track-azure, azure-r1); US-AZ-024 (track-azure, azure-r1); US-AZ-027 (track-azure, azure-r2) | azure-r1; azure-r2 | Covered | A check that no Kubernetes resource is in the code (US-AZ-006). US-AZ-027 records the platform choice for the database in azure-r2. (source: C-06, ES-21) |
| SM-01 | Share of orders placed through the portal: 0 % to 35 %, six months after portal launch | Target | BA-02 | track-dotnet | EP-NET-14 | US-NET-070 (track-dotnet, dotnet-r3) | dotnet-r3 | Covered (as a measure) | The share of orders with channel 3 (Portal) is shown to staff in dotnet-r3. The start date is OPEN (OPN-05), and the six-month period starts at the general-availability date (**ASSUMPTION (ASM-201)**). (source: SM-01, BC section 3.4) |
| SM-02 | "Where is my order?" calls: 410 a week to 250 or fewer, six months after portal launch | Target | BA-02 | track-dotnet | EP-NET-14 | US-NET-071 (track-dotnet, dotnet-r3) | dotnet-r3 | Partly covered | The story counts portal order views only. Call counts stay outside the product (OPEN OPN-203). The freshness of the status, which drives the target, is OPEN (OPN-01). (source: SM-02, BR-04) |
| SM-03 | Order lines needing correction after entry: 4.1 % to 2.5 % or fewer, six months after portal launch | Target | BA-02 | none | none | none | none | Not covered: measure, no story | No story in either track cites SM-03. No counting method is defined (OPEN OPN-203). Whether a story is needed is OPEN (OPN-802). (source: SM-03, P-02) |
| SM-04 | Invoice copy requests handled by staff: 120 a week to 40 or fewer, six months after portal launch | Target | BA-02 | track-dotnet | EP-NET-10, EP-NET-14 | US-NET-061 (track-dotnet, dotnet-r3); US-NET-071 (track-dotnet, dotnet-r3) | dotnet-r3 | Partly covered | The stories count invoice download events only. Staff request counts stay outside the product (OPEN OPN-203). The measure can be read only after BR-07 ships in dotnet-r3 (**ASSUMPTION (ASM-201)**). (source: SM-04, BR-07, P-05) |
| SM-07 | Production servers past end of support: 2 to 0 by 30 June 2027 | Target | BA-01 | track-azure | EP-AZ-12 | US-AZ-067 (track-azure, azure-r3); US-AZ-068 (track-azure, azure-r3) | azure-r3 | Covered | NWWEB01 and NWSQL01 are switched off and the count is confirmed (US-AZ-067). The ESU payments stop (US-AZ-068). The two servers are counted as the baseline (**ASSUMPTION (ASM-11)**). Whether NWFS01 and the SFTP host also count is **OPEN (OPN-07)**. (source: SM-07, C-02) |

## 7. Table D: enabler stories and enabler epics (no BR or NFR)

Table D covers the stories whose `Source:` line cites no BR and no NFR. Each cites CS, ES or C identifiers instead. This is the enabler case in ES-06 and **ASSUMPTION (ASM-13)**. Table D lists 35 stories (derived): 33 are Enablers and 2 are Features (US-AZ-068 and US-NET-071). The two Features are listed because they cite no BR or NFR. Section 7.1 lists the 16 enabler epics with the identifiers in each epic's `Source:` line, so each epic's source is visible. (source: ES-02, ES-06, ES-29)

### 7.1 Enabler epics and their source identifiers

| Epic | Title | Track | Releases its features land in | BR or NFR in the epic's `Source:` line | Source identifiers (epic `Source:` line) |
|---|---|---|---|---|---|
| EP-AZ-01 | Landing zone and governance | track-azure | azure-r1 | NFR-03 | C-01, C-06, ES-20, ES-21, ES-22, ES-23, ES-24, ES-27, CS-09 |
| EP-AZ-02 | Hybrid connectivity to Lyon and Antwerp | track-azure | azure-r1 (tst); azure-r3 (prd); one feature unplanned | none | CS-09, CS-10, CS-27, C-03, ES-25 |
| EP-AZ-03 | Application hosting | track-azure | azure-r1 (tst); azure-r3 (prd) | NFR-01 | ES-21, ES-23, CS-03, CS-06 |
| EP-AZ-06 | Invoice storage and access | track-azure | azure-r2 | none | CS-08, CS-11, CS-14, ES-25, C-01 |
| EP-AZ-07 | Identity, secrets and access | track-azure | azure-r1 (tst and staff sign-in prerequisites); azure-r3 (prd); one feature unplanned | NFR-05, NFR-04 (Azure side, partly) | ES-17, ES-25, CS-13, CS-04, CS-09 |
| EP-AZ-08 | Observability and operations | track-azure | azure-r1 (tst); azure-r3 (prd) | NFR-01 | ES-26, CS-22 |
| EP-AZ-09 | Backup, recovery and disaster recovery | track-azure | azure-r2 (design, restore test, retention check); azure-r3 (prd); one feature unplanned | NFR-06, NFR-08 (retention) | CS-07, CS-23, ES-20 |
| EP-AZ-10 | Cost control | track-azure | azure-r1 (cost model); azure-r3 (prd budgets and alerts) | none | C-04, C-02, ES-24 |
| EP-AZ-11 | Deployment pipeline (design) | track-azure | azure-r1 | none | CS-19, ES-22, ES-27, C-06 |
| EP-NET-01 | Modernise Order Desk to .NET 10 | track-dotnet | dotnet-r1 | none | CS-01, CS-02, ES-12, ES-13, ES-14, ES-19 |
| EP-NET-02 | Configuration and secrets | track-dotnet | dotnet-r1 | NFR-05 | CS-13, CS-14, CS-17, ES-15, ES-17 |
| EP-NET-03 | Logging | track-dotnet | dotnet-r1 | none | CS-15, ES-16 |
| EP-NET-04 | Draft-order state | track-dotnet | dotnet-r1 | none | CS-16 |
| EP-NET-05 | Tests and CI build | track-dotnet | dotnet-r1 | none | CS-18, CS-19, CS-20, ES-18 |
| EP-NET-06 | Staff sign-in with Entra ID | track-dotnet | dotnet-r1 | NFR-04 | CS-04 |
| EP-NET-15 | Performance proof | track-dotnet | dotnet-r2 | NFR-02 | CS-03, CS-05 |

### 7.2 Stories with no BR and no NFR in their `Source:` line

| Story | Title | Type | Track | Release | Epic | Source identifiers (from the story `Source:` line) |
|---|---|---|---|---|---|---|
| US-AZ-003 | Provide one naming module for all resource names | Enabler | track-azure | azure-r1 | EP-AZ-01 | ES-23 |
| US-AZ-004 | Put the four mandatory tags on every resource | Enabler | track-azure | azure-r1 | EP-AZ-01 | ES-24, C-04 |
| US-AZ-005 | Create one `main.bicep` and one `.bicepparam` file per environment | Enabler | track-azure | azure-r1 | EP-AZ-01 | ES-10, ES-22, ES-27 |
| US-AZ-007 | Create the `tst` virtual network, subnets and private DNS zones | Enabler | track-azure | azure-r1 | EP-AZ-02 | ES-25, ES-23 |
| US-AZ-009 | Connect Azure to the Antwerp SFTP server without going through Lyon | Enabler | track-azure | azure-r1 | EP-AZ-02 | CS-10, C-03, CS-09, C-01 |
| US-AZ-018 | Create one Log Analytics workspace for `tst` and send diagnostics from every resource | Enabler | track-azure | azure-r1 | EP-AZ-08 | ES-26, CS-22 |
| US-AZ-021 | Build the priced bill of materials for `prd` plus `tst` | Enabler | track-azure | azure-r1 | EP-AZ-10 | C-04, ES-25, ES-26, CS-07, CS-08 |
| US-AZ-022 | Record the C-04 verdict and the decision when the result is mixed or a fail | Enabler | track-azure | azure-r1 | EP-AZ-10 | C-04, ES-25, ES-26 |
| US-AZ-023 | Show the saving from stopping the old licences and ESU payments | Enabler | track-azure | azure-r1 | EP-AZ-10 | C-02, C-04 |
| US-AZ-024 | Design the deploy pipeline stages | Enabler | track-azure | azure-r1 | EP-AZ-11 | CS-19, ES-22, ES-27, C-06 |
| US-AZ-040 | Record the decision: invoices in Azure storage or read over the VPN | Enabler | track-azure | azure-r2 | EP-AZ-06 | CS-08, CS-11, C-01, C-04 |
| US-AZ-042 | Give the finance system a way to keep writing invoices | Enabler | track-azure | azure-r2 | EP-AZ-06 | CS-08, CS-11, ES-25 |
| US-AZ-055 | Create the `prd` Log Analytics workspace and Application Insights | Enabler | track-azure | azure-r3 | EP-AZ-08 | ES-26 |
| US-AZ-057 | Add the operations workbook and extra alerts | Enabler | track-azure | azure-r3 | EP-AZ-08 | CS-22, ES-26 |
| US-AZ-060 | Set budgets and alerts for `prd` and `tst` | Enabler | track-azure | azure-r3 | EP-AZ-10 | C-04, ES-24 |
| US-AZ-068 | Record the end of the extended security update payments | Feature | track-azure | azure-r3 | EP-AZ-12 | C-02, SM-07 |
| US-AZ-070 | Provide a reachable e-mail relay or service for Azure-hosted applications | Enabler | track-azure | unplanned | EP-AZ-02 | CS-12, ES-25, C-01 |
| US-NET-001 | Convert `Northwind.OrderDesk.Core` to an SDK-style project on `net10.0` | Enabler | track-dotnet | dotnet-r1 | EP-NET-01 | CS-01, CS-02, ES-14, ES-19 |
| US-NET-002 | Keep one solution and the three projects | Enabler | track-dotnet | dotnet-r1 | EP-NET-01 | ES-12, ES-13, ES-19 |
| US-NET-003 | Move `Tests` to `net10.0` and keep all 28 tests with unchanged assertions | Enabler | track-dotnet | dotnet-r1 | EP-NET-05 | CS-18, CS-20, ES-18 |
| US-NET-004 | Pin the pricing rules with a guard test | Enabler | track-dotnet | dotnet-r1 | EP-NET-05 | CS-20, ES-18 |
| US-NET-005 | Add a build that restores, builds and tests on every change | Enabler | track-dotnet | dotnet-r1 | EP-NET-05 | CS-19, ES-18 |
| US-NET-006 | Publish the web build output as one named artefact, without deploying | Enabler | track-dotnet | dotnet-r1 | EP-NET-05 | CS-19 |
| US-NET-007 | Host `Web` on ASP.NET Core with the same URLs | Enabler | track-dotnet | dotnet-r1 | EP-NET-01 | CS-01, CS-02, ES-14 |
| US-NET-008 | Port the controllers and views and replace `ServiceFactory` with dependency injection | Enabler | track-dotnet | dotnet-r1 | EP-NET-01 | CS-01, CS-02, CS-20, ES-19 |
| US-NET-009 | Keep anti-forgery checks, the sign-in default and the error page | Enabler | track-dotnet | dotnet-r1 | EP-NET-01 | CS-02, CS-04, ES-19 |
| US-NET-013 | Implement the logger seam over `ILogger<T>` and remove the Event Log | Enabler | track-dotnet | dotnet-r1 | EP-NET-03 | CS-15, ES-16, ES-19 |
| US-NET-014 | Log unhandled web errors through the same logger | Enabler | track-dotnet | dotnet-r1 | EP-NET-03 | CS-15, ES-16 |
| US-NET-015 | Choose the log destination and level by configuration only | Enabler | track-dotnet | dotnet-r1 | EP-NET-03 | CS-15, CS-22, ES-16 |
| US-NET-016 | Make the draft order save and restore without loss | Enabler | track-dotnet | dotnet-r1 | EP-NET-04 | CS-16 |
| US-NET-017 | Keep the draft in a replaceable store that is private to the signed-in user | Enabler | track-dotnet | dotnet-r1 | EP-NET-04 | CS-16, C-05 |
| US-NET-018 | Expire an idle draft after 60 minutes | Enabler | track-dotnet | dotnet-r1 | EP-NET-04 | CS-16 |
| US-NET-022 | Set the order date from one clock in the business time zone | Enabler | track-dotnet | dotnet-r1 | EP-NET-01 | CS-20, ES-19 (and a code path) |
| US-NET-024 | Add a customer area to the existing `Web` project | Enabler | track-dotnet | dotnet-r2 | EP-NET-07 | C-05, ES-13 |
| US-NET-071 | Count portal order views and invoice downloads as inputs for SM-02 and SM-04 | Feature | track-dotnet | dotnet-r3 | EP-NET-14 | SM-02, SM-04 |

## 8. Not covered or partly covered

Every in-scope identifier that is not fully covered is listed here, with the reason and the OPEN item that records it. Each one also appears in Table A, B or C with the same status. Twelve identifiers are listed: six BR, three NFR and three SM. (source: ES-06, ES-04)

| ID | Status | Reason | OPEN item or assumption | Unplanned stories that would close it |
|---|---|---|---|---|
| BR-01 | Partly covered | The sign-in provider is not chosen. Scoping and sign-in code are planned, but the provider settings and the Azure side are not. | OPN-06 (OQ-01); OPN-201 | US-NET-072; US-AZ-069 |
| BR-04 | Partly covered | The freshness statement is planned, and "always up to date" cannot be met as written. **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | OPN-01; ASM-01; ASM-17 | US-NET-074 (Dutch status words) |
| BR-07 | Partly covered | The invoice-year rule is OPEN and can change the download path (ASM-20); the invoice store is OPEN. | OPN-19 (ASM-20); OPN-04 | none |
| BR-08 | Partly covered | The scope of the customer administrator role is not decided: every customer, or large customers only. | OPN-06 (OQ-03) | none |
| BR-09 | Partly covered | The e-mail relay or service is not planned, and the recipients are not decided. The .NET side is planned as Could. | OPN-04; OPN-11; OPN-16; OPN-607 | none (US-AZ-070 cites no BR; see the BR-09 note in Table A) |
| BR-11 | Partly covered | Dutch is not planned until OQ-02 is answered. French and English are planned. | OPN-06 (OQ-02); ASM-18 | US-NET-073; US-NET-074 |
| NFR-02 | Partly covered | The load model is provisional. Database time has no real test environment. The hosting sizing story cites NFR-01, not NFR-02. | ASM-10; OPN-08; OPN-17; OPN-605 | none |
| NFR-04 | Partly covered | The customer identity provider is not chosen. Its settings and the Azure side are not planned. Staff sign-in is planned. | OPN-06 (OQ-01); OPN-201; OPN-02 and OPN-12 (staff side) | US-NET-072; US-AZ-069 |
| NFR-08 | Partly covered | The audit gaps in the StockPilot export and import SQL are not planned, and who fixes them is not decided. | OPN-14; ASM-511; OPN-608 | US-NET-075; US-NET-076 |
| SM-02 | Partly covered | Only portal view events are counted. Call counts are outside the product. | OPN-203; OPN-01 | none |
| SM-03 | Not covered (measure, no story) | No story in either track cites SM-03. No counting method is defined. | OPN-203; OPN-802 | none |
| SM-04 | Partly covered | Only invoice download events are counted. Staff request counts are outside the product. The measure is read only after BR-07 ships. | OPN-203; ASM-201 | none |

## 9. Reverse check: every story is in a table

This check runs in the other direction. It starts from the stories in the two backlogs and asks whether each one appears in Tables A to D. (source: ES-06)

| Check | Count (derived) | Result |
|---|---|---|
| Stories in the two backlog files | 147 (71 `track-azure`, 76 `track-dotnet`) | Checked |
| Stories in Table A (cite at least one BR) | 65 | Listed |
| Stories in Table B (cite at least one NFR) | 64 | Listed |
| Stories in Table C (cite at least one C or SM) | 43 | Listed |
| Stories in Table D (cite no BR and no NFR) | 35 (33 Enabler, 2 Feature; 17 `track-azure`, 18 `track-dotnet`) | Listed |
| Stories that cite a BR or an NFR (Table A or B) | 112 (147 minus 35) | Derived |
| Stories in none of Tables A to D | 0 | Pass |
| Story IDs in Tables A to D that are not in either backlog file | 0 | Pass |

The 147 stories in both backlogs were each matched by ID to its tags and to its release. The counts above come from a read-only script and were checked after this file was written. (source: ES-02)

## 10. Reconciliation notes

This section lists every disagreement the writer found between a summary (PRD section 9.8, a coverage section of a backlog file, or a release file) and the per-story `Source:` lines. The per-story lines were followed. The summaries were corrected where marked Resolved; no per-story `Source:` line was changed. The owners are asked to correct the documents (OPN-801). The references R1 to R18 are used in the tables above. (source: ES-06, ES-31)

| Ref | File and location | Identifier | What the summary says | What the `Source:` lines say | Treatment in this file |
|---|---|---|---|---|---|
| R1 | [product-requirements.md](./product-requirements.md) section 9.8 | SM-03 | "SM-01 to SM-04: `dotnet-r3` (measurement)" | No story cites SM-03. The .NET coverage table says "not covered". | **Resolved** in product-requirements.md section 9.8 (checked 2026-11-25): SM-03 is now shown with no story. Not covered; section 8. |
| R2 | PRD section 9.8 | BR-10 | BR-10 is covered in `dotnet-r2`, with no later release. | US-NET-070 (`dotnet-r3`) cites BR-10. The `dotnet-r3` release file says it is supporting. | **Resolved** in product-requirements.md section 9.8 (checked 2026-11-25). Covered in `dotnet-r2`; `dotnet-r3` shown as supporting. |
| R3 | PRD section 9.8; [backlog-azure.md](./backlog-azure.md) section 8 | BR-04 | PRD: `dotnet-r2` only. The Azure coverage table does not list BR-04. | US-AZ-039 (`azure-r2`) cites BR-04. | **Resolved** in backlog-azure.md section 8 (BR-04 Azure part row) and product-requirements.md section 9.8. Shown as a supporting story (ASM-802). |
| R4 | PRD section 9.8 | NFR-01 | `azure-r1` (design, partly) and `azure-r3`. | US-AZ-032 (`azure-r2`) cites NFR-01. The `azure-r2` release file says it is "cited by stories here but not claimed as covered by this release". | **Resolved** in product-requirements.md section 9.8 (NFR-01 lists `azure-r2` as cited). Shown under `azure-r2` (partly). |
| R5 | PRD section 9.8 | NFR-04 | `azure-r1` (Azure side, partly), `dotnet-r1` and `dotnet-r2`. | US-AZ-054 (`azure-r3`) cites NFR-04 (Azure side, partly). | **Resolved** in product-requirements.md section 9.8 (NFR-04 lists `azure-r3`, Azure side). Shown under `azure-r3`. |
| R6 | PRD section 9.8 | NFR-05 | `azure-r1`, `azure-r3` and `dotnet-r1`. | US-AZ-028, US-AZ-035, US-AZ-038 and US-AZ-041 (`azure-r2`) cite NFR-05. The `azure-r2` release file says NFR-05 is "cited by stories here but not claimed as covered by this release". | **Resolved** in product-requirements.md section 9.8 (NFR-05 lists `azure-r2`, cited). Shown under `azure-r2`. |
| R7 | PRD section 9.8; `dotnet-r1` and `azure-r3` release files | NFR-08 | PRD: `azure-r2` (retention, partly) and `dotnet-r2` (audit). `dotnet-r1` says US-NET-020 is "touched but not counted as coverage". `azure-r3` says US-AZ-058 and US-AZ-067 are "covered partly in azure-r2". | US-NET-020 (`dotnet-r1`) cites NFR-08. US-AZ-058 and US-AZ-067 (`azure-r3`) cite NFR-08. Both backlog coverage tables agree with the lines. | **Resolved** in product-requirements.md section 9.8 (NFR-08 lists all four releases). Shown under the release of each story. |
| R8 | PRD section 9.8 | C-01 and C-02 | `azure-r3` only. | C-01 is cited in `azure-r1` (US-AZ-001, US-AZ-008, US-AZ-009) and `azure-r2` (US-AZ-029, US-AZ-032, US-AZ-033, US-AZ-040, US-AZ-043). C-02 is cited in `azure-r1` (US-AZ-023) and `azure-r2` (US-AZ-026). The Azure coverage table agrees with the lines. | **Resolved** in product-requirements.md section 9.8 (C-01 and C-02 list all three Azure releases). Shown under every release that cites them. |
| R9 | PRD section 9.8; `azure-r3` release file | C-03 | PRD: `azure-r2` only. The `azure-r3` release file says US-AZ-048 and US-AZ-063 are "covered in azure-r2". | C-03 is cited in `azure-r1` (US-AZ-009), `azure-r2` (US-AZ-034 to US-AZ-038), `azure-r3` (US-AZ-048, US-AZ-063) and `dotnet-r2` (US-NET-037, protected). US-AZ-048 and US-AZ-063 are tagged `azure-r3`. | **Resolved** in product-requirements.md section 9.8 (C-03 lists the Azure releases and `dotnet-r2`). Shown under the release each story is tagged with. |
| R10 | PRD sections 9.8 and 9.1 | C-04 | Section 9.8: `azure-r1` (evidence) and `azure-r3`. Section 9.1 (the `azure-r3` row) does not list C-04. | C-04 is cited in `azure-r1` (US-AZ-004, US-AZ-021, US-AZ-022, US-AZ-023), `azure-r2` (US-AZ-027, US-AZ-040) and `azure-r3` (US-AZ-060). | **Resolved** in product-requirements.md sections 9.1 and 9.8 (C-04 listed for all three Azure releases). Shown under all three releases. |
| R11 | PRD section 9.8; `dotnet-r1` release file | C-05 | PRD: `dotnet-r2` only. `dotnet-r1` says US-NET-017 is "touched but not counted as coverage". | US-NET-017 (`dotnet-r1`) cites C-05. | **Resolved** in product-requirements.md section 9.8 (C-05 lists `dotnet-r1`, cited). Shown under `dotnet-r1` and `dotnet-r2`. |
| R12 | PRD section 9.8 | C-06 | `azure-r1` only. | US-AZ-027 (`azure-r2`) cites C-06. | **Resolved** in product-requirements.md section 9.8 (C-06 lists `azure-r1` and `azure-r2`). Shown under `azure-r1` and `azure-r2`. |
| R13 | [backlog-dotnet.md](./backlog-dotnet.md) section 8 (status words, not identifiers) | BR-01, BR-04, BR-08, BR-09, NFR-02, SM-01 | The coverage table says "full" for BR-01 and BR-09, "full for the portal" for BR-04, "full in `dotnet-r3`" for BR-08, "full for application code" for NFR-02, and "full for the portal's figure" for SM-01. | The story set is the same. Each status is narrower once the note is read: BR-01 has an unplanned provider story; BR-04 cannot be met as written; BR-08 scope is OPEN; BR-09 has an unplanned relay; NFR-02 has a provisional load model; SM-01 has an OPEN start date. | Partly covered for BR-01, BR-04, BR-08, BR-09 and NFR-02. SM-01 is covered as a measure. **Resolved** in backlog-dotnet.md section 8 (the status words now match this treatment). Statuses follow section 1 (ASM-801). |
| R14 | [business-requirements.md](./business-requirements.md) | all | The requirement tables carry no release column. | Not applicable. | Nothing to check against the Source lines. Its track and business area columns agree with them. |
| R15 | backlog-dotnet.md section 8, BR-06 row | BR-06 | "043, 045 (and 044 for the channel)". | US-NET-044 cites BR-10, NFR-08 and CS-20. It does not cite BR-06. | **Resolved** in backlog-dotnet.md section 8 (BR-06 row). BR-06 is US-NET-043 and US-NET-045. US-NET-044 is not listed for BR-06 (OPN-803). |
| R16 | backlog-dotnet.md sections 2 and 7 (pairing PAIR-02) | not an identifier | PAIR-02 names US-NET-012. | US-NET-012 has its `Paired story (other track)` line (PAIR-02); 35 of 35 paired .NET stories are verified (derived). | **Resolved** in backlog-dotnet.md on 2026-11-25 (the line was added; the index now reports 35 of 35). No effect on coverage. |
| R17 | [backlog-dotnet.md](./backlog-dotnet.md) section 8 and [releases/dotnet-r3.md](./releases/dotnet-r3.md) section 4 | BR-07 | backlog-dotnet section 8 says Covered; the dotnet-r3 release file says full. The invoice-year rule (OPN-19) and the invoice store (OPN-04) are OPEN. | The `Source:` lines cite BR-07 on US-NET-059 to US-NET-062 (all `dotnet-r3`); the open items can change the download path. | **Resolved**: Partly covered here; backlog-dotnet.md section 8 and releases/dotnet-r3.md section 4 now say partly, with OPN-19 and OPN-04 named. |
| R18 | Table A, BR-09 covering stories (this file) | BR-09 | The covering stories listed US-AZ-070 (track-azure, unplanned). | US-AZ-070 cites CS-12, ES-25 and C-01, not BR-09 (its `Source:` line in backlog-azure.md). | **Resolved**: US-AZ-070 removed from the covering stories and noted under BR-09 and PAIR-05; section 8 names no unplanned story for BR-09. |

**Checks that agreed.** The coverage sections of both backlog files list the same stories as the `Source:` lines for every identifier they name. R3, R15, R17 and R18 are resolved (see the Treatment column). The release-coverage comparison was re-run against all six release files: no release file marks an identifier full where this file marks it partly covered or not covered (SM-01 and SM-03 are read from their measure wording). The story lists of all six release files match the release tags, with no duplicates and no missing stories. The counts in the backlog summaries and the release files match the item blocks. (source: ES-31)

## 11. Assumptions

Each assumption cited in this file is listed with its text and owner. The text is copied from PRD section 16 where the PRD has the ID, and otherwise from the track file that reuses it. IDs ASM-801 and ASM-802 are new in this file (block 801 onwards). (source: ES-03)

| ID | Assumption | Owner | Origin |
|---|---|---|---|
| ASM-01 | **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | Lena Varga | PRD section 16 |
| ASM-06 | NFR-01, NFR-03, NFR-05 and NFR-06 also apply to the portal; cost for both is tracked under `track-azure`. | Marc Dubois | PRD section 16 |
| ASM-07 | The availability, recovery, private-endpoint and observability set is affordable within C-04 (unvalidated; MVE-AZ-01). | Ahmed Benali | PRD section 16 |
| ASM-08 | Cutover (48 GB database, optional 120 GB share) fits the Sunday 06:00 to 12:00 window. | Ahmed Benali | PRD section 16 |
| ASM-10 | Provisional load model: portal peak of about 10 % of 1,150 active customers at once (about 115) plus the 60 internal peak users (CS-03), about 175 at once. A placeholder, not a source figure. | Ahmed Benali | PRD section 16 |
| ASM-11 | Only NWWEB01 and NWSQL01 count for SM-07 (baseline 2). | Ahmed Benali | PRD section 16 |
| ASM-13 | Enabler stories trace to CS and ES items; the traceability table shows "no BR/NFR" for them. | Lena Varga | track files, section 6 |
| ASM-14 | Git tags `product/<track>-r<n>` are written as "pending approval"; none is created (the folder is not a Git repository). | Lena Varga | PRD section 16 |
| ASM-15 | NFR-08 "channel" means the channel of the change source (Portal, staff channel or StockPilot) on every status change, not only at creation. | Lena Varga | PRD section 16 |
| ASM-16 | The portal lives inside the existing `Web` project (ES-13); a new project only with a decision record. | Ahmed Benali | PRD section 16 |
| ASM-17 | Portal statuses for customers use the existing six statuses unchanged. | Lena Varga | PRD section 16 |
| ASM-18 | French and English ship with the first portal release; Dutch is unplanned until OQ-02 is answered. | Lena Varga, Sofie Peeters | PRD section 16 |
| ASM-19 | Release dates are indicative. | Marc Dubois, Lena Varga | PRD section 16 |
| ASM-20 | The folder year in `\\NWFS01\invoices\{year}` is the invoice year; the code uses the order year. | Julien Moreau | PRD section 16 |
| ASM-22 | The cutover target is no later than the 30 May 2027 Sunday window, leaving 13, 20 and 27 June 2027 as fallbacks. | Marc Dubois, Ahmed Benali | PRD section 16 |
| ASM-23 | NFR are Must in the release that first exposes them (the business case gives NFR no priority). | Lena Varga | PRD section 16 |
| ASM-201 | The six-month period of SM-01 to SM-04 starts at the general-availability date of `dotnet-r3`, not at the pilot. SM-04 is read only once BR-07 ships in `dotnet-r3`. | Lena Varga | PRD section 16 |
| ASM-511 | The Azure import job writes the audit row `Status:Shipped` only for an order whose status it changed. The current script writes one for every order in the file. The difference is a proposed fix, confirmed or reverted by OPN-14. | Ahmed Benali | backlog-azure.md section 6 |
| ASM-614 | A product that is inactive is left out when an order is copied in the portal, with a notice. If it becomes inactive before submit, the submit is refused for that line and nothing is saved. The pricing rule that throws for an inactive product is not changed (CS-20). | Lena Varga | backlog-dotnet.md section 6 |
| ASM-801 (new) | The coverage status (Covered, Partly covered, Not covered) is set by the writer from the per-story `Source:` lines and the rule in section 1. It is a judgement. The owner confirms or changes each status. | Lena Varga | this file |
| ASM-802 (new) | US-AZ-039 (alert when the nightly StockPilot exchange fails) supports the freshness of BR-04, so it is shown as a supporting story for BR-04. On its own it does not make BR-04 covered. | Ahmed Benali | this file |

## 12. OPEN items

Each open question is listed with the person who can answer it. Text is copied from PRD section 17, or from the track file that reuses it. The business case open questions (OQ) are listed as the business case states them (section 7). (source: ES-04)

| ID | Open question | Owner |
|---|---|---|
| OPN-01 | **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | Lena Varga |
| OPN-02 | Who owns CS-13 to CS-17 and Entra staff sign-in changes? Must `azure-r1` run the existing .NET Framework 4.8 build unmodified? Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-04 | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? | Ahmed Benali, Julien Moreau |
| OPN-05 | What are "portal launch" and general availability (dates)? Are SM-01 to SM-04 measured from the pilot or from general availability? | Lena Varga |
| OPN-06 | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) |
| OPN-07 | SM-07 baseline: do `NWFS01` and the SFTP host count as servers past end of support? | Ahmed Benali |
| OPN-08 | Real peak concurrency and request profile for the portal (NFR-01 and NFR-02 tests). | Ahmed Benali |
| OPN-10 | Where does the user-to-company mapping live without a second order database (C-05): Order Desk database tables or the identity provider? | Ahmed Benali |
| OPN-11 | Should the Shipped e-mail (BR-09) use the existing relay or a new service? | Ahmed Benali |
| OPN-12 | Cross-track, `track-azure` from `track-dotnet`: which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-14 | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). | Ahmed Benali |
| OPN-15 | Current annual cost of the data centre, Windows and SQL licences and ESU, to show a saving against C-04. | Marc Dubois |
| OPN-16 | CS-12 says order confirmations go through the SMTP relay, but no code in `src/` sends mail. Which system sends them, and does BR-09 reuse it? | Ahmed Benali |
| OPN-17 | What is the largest 24-month order list of one customer (rows per customer), so paging and the NFR-02 test can be sized? | Ahmed Benali |
| OPN-19 | The invoice-year rule (see ASM-20), and whether the finance system can write to Azure storage. | Julien Moreau |
| OPN-201 | Once OPN-06 is answered, which release carries the Azure side of customer identity? It is unplanned today. | Ahmed Benali |
| OPN-202 | When does the business case move from "Approved for discovery" to approved for build, and by when must that happen so `azure-r1` can start in Q1 2027? | Marc Dubois |
| OPN-203 | How are SM-02, SM-03 and SM-04 counted (call log, correction log, invoice-request log), and who records them? The business case gives baselines but no counting method. | Lena Varga |
| OPN-302 | What is the measurement period for NFR-01 (week, month, year), and do planned maintenance outside business hours count? | Ahmed Benali |
| OPN-303 | If the result is mixed or a fail, which may be relaxed or raised: C-04, NFR-01, NFR-06, ES-25 or ES-26 on `tst`? This is not answered in advance. | Marc Dubois (cost), with Ahmed Benali (design) |
| OPN-503 | Is a secondary EU region needed to meet RTO 4 hours, or are in-region redundancy and backup enough? | Ahmed Benali |
| OPN-604 | Which automated accessibility checker does the team use, and who does the manual keyboard and screen-reader review (NFR-07)? | Ahmed Benali |
| OPN-605 | Where can the response-time test (NFR-02) run against a real SQL Server instance? A local SQL Server container is not assumed. | Ahmed Benali |
| OPN-607 | Which users of a company receive the Shipped e-mail (BR-09): the user who placed the order, all users of the company, or those who chose it? | Lena Varga |
| OPN-608 | How is a status change made by StockPilot recorded in the audit `Channel` column, since no `OrderChannel` value exists for StockPilot (ASM-15)? | Lena Varga, Ahmed Benali |
| OPN-801 (new) | Which record is right where section 10 finds a disagreement: PRD section 9.8, the coverage sections of the two backlog files, the release files, or the per-story `Source:` lines? This file follows the `Source:` lines. The owners of the PRD, the backlog files and the release files are asked to make their documents agree. | Lena Varga |
| OPN-802 (new) | No story cites SM-03 (order lines needing correction). Should a story be added in `dotnet-r3` to count corrected lines, or is SM-03 measured outside the product? OPN-203 separately asks how it is counted. | Lena Varga |
| OPN-803 (new) | Does US-NET-044 (set the Portal channel on the server) also support BR-06? The .NET coverage table lists it as OPEN, but its `Source:` line cites BR-10, NFR-08 and CS-20 only. Confirm, and make the line and the table agree. | Lena Varga |

**Business case open questions (identifiers from the business case, section 7).**

| ID | Open question (as the business case states it) | Where it is answered or used |
|---|---|---|
| OQ-01 | Which identity provider should customer users use? Options discussed include Microsoft Entra External ID and invitations into our tenant. No decision yet. | OPN-06 (owner Ahmed Benali) |
| OQ-02 | Must Dutch (BR-11) be in the first release, or can it follow? | OPN-06 (owner Lena Varga) |
| OQ-03 | Do customer administrators (BR-08) exist for every customer, or only for large ones? | OPN-06 (owner Lena Varga) |
| OQ-04 | Who approves claims of EUR 500 or less (BR-15)? | Out of scope (BA-03, section 2.2) |
| OQ-05 | Must the claims already in the spreadsheet be moved to the new solution? | Out of scope (BA-03, section 2.2) |

**New identifiers in this file.** ASM-801 and ASM-802 are assumptions. OPN-801, OPN-802 and OPN-803 are open items. Each has a single owner and no other new identifier is used. (source: ES-03, ES-04)


