# Product requirements document (PRD): Azure and .NET tracks (BA-01 and BA-02)

> **Draft for review — not approved. Business case status: Approved for discovery. Not yet approved for build.**
> Nothing described here has been built, deployed, committed or tagged.

## 1. Document control

| Field | Value |
|---|---|
| Title | Product requirements document (PRD): Order Desk move to Azure (BA-01) and Customer Portal with Order Desk renewal (BA-02) |
| Version | 0.1 draft |
| Date | 2026-11-25 |
| Owner | Lena Varga, Head of Customer Operations (product owner). The author of this draft is the dispatched PRD Builder agent. |
| Status | Draft for review — not approved. Business case (BC) status: Approved for discovery. Not yet approved for build. |
| Scope | Business area (BA) BA-01 "Platform and data-centre exit" (`track-azure`) and BA-02 "Ordering and customer self-service" (`track-dotnet`). BA-03 appears only as an out-of-scope list (section 4). |
| Sources read | `knowledge-docs/business-case.md` (BC), `knowledge-docs/current-state.md` (CS), `knowledge-docs/engineering-standards.md` (ES), the source code in `src/`, the database scripts in `database/`, the research artifact, the intake review and the delivery plan for this document set. Version 0.1 was checked against the backlog files, the six release files, the two MVE files and the traceability table. |
| Companion documents | Business requirements document (BRD), backlog, Minimum Viable Experiments (MVE), traceability table and six release files. See section 18. |

**Revision history**

| Version | Date | Change |
|---|---|---|
| 0.1 draft | 2026-11-25 | First draft of the product requirements document, written against the backlog, release files, MVEs and traceability. |
| 0.1 draft | 2026-11-25 | Release coverage in sections 8 and 9 matches the release files and traceability (BR-01, BR-04, NFR-02 partly in `dotnet-r2`; BR-07, BR-08, BR-09 partly in `dotnet-r3`); one MVE gate wording (ASM-202); MVE-AZ-01 (M9, M10) and MVE-NET-01 (M11) descriptions updated; OPN-03 and the BR-04 freshness rows reworded. |
| 0.1 draft | 2026-11-25 | Register wording matches the README master register (ASM-01, OPN-01 to OPN-03, OPN-12, OPN-505, OPN-601 and the other rows); BR-07 counts and the BR-09 covering stories match traceability. |
| 0.1 draft | 2026-11-25 | Corrected release dependency wording after independent review. |

How to read identifiers (first use of each acronym is spelled out here):

* `BR-nn` is a business requirement, `NFR-nn` a non-functional requirement, `C-nn` a constraint, `SM-nn` a success measure, `P-nn` a problem, `OQ-nn` an open question in the business case. All come from the BC.
* `CS-nn` is a fact about today's system, from the current-state document. `ES-nn` is an engineering standard.
* `EP-AZ-nn` and `EP-NET-nn` are epics (large themes of work) for the Azure and .NET tracks.
* `ASM-nn` is an assumption and `OPN-nn` is an open item, each with an owner. Items numbered 201 to 203 are new in this document. OPN-503, OPN-505, OPN-506, OPN-601, OPN-701 and OPN-802 are defined in the backlog, release and traceability files and are repeated here, with the same wording, so that every item cited in this document has a row in section 17. The others come from the research artifact and keep their meaning.
* Code paths are written from the repository root. `Core` means `src/Northwind.OrderDesk.Core` and `Web` means `src/Northwind.OrderDesk.Web`.
* Every requirement ends with `(source: …)`. A fact that is not in the BC, the CS, the ES, `src/` or `database/` is marked **ASSUMPTION (ASM-nn):**. A question for a person is marked **OPEN (OPN-nn, owner name):**. A figure worked out from source figures is marked `(derived)`.

## 2. Purpose, status and audience

**Purpose.** This document describes the product that the Azure and .NET delivery teams will build, the epics that make it up, and the plan of three releases per track. The product owner and both teams can review it before approving any release. (source: BC section 4, ES-30, ES-31)

**Status.** This is a draft for review. The BC is approved for discovery only. No release is approved. No Git tag exists, because the folder is not a Git repository (ASM-14). (source: BC header, ES-31)

**Audience.** Lena Varga (product owner), Marc Dubois (sponsor), Ahmed Benali (IT manager and owner of most open items), the Azure team, the .NET team, and reviewers. (source: BC section 5)

**What this document does not contain.** It does not restate acceptance criteria, stories or features. Those live in the backlog files. It does not give designs. Decision records and migration plans are later outputs of backlog stories. (source: ES-07, ES-08, ES-09)

> [!CAUTION]
> **Disclaimer:** This agent is an assistive tool only. It does not provide product management approval, technical feasibility validation, or business sign-off and does not replace product managers, engineering leads, business stakeholders, or other qualified human reviewers. The output consists of suggested requirements, acceptance criteria, and product specifications to support a user's own product planning and decision-making. All Product Requirements Documents, functional requirements, non-functional requirements, and constraint definitions generated by this tool must be independently reviewed and validated by appropriate product and engineering reviewers before adoption. Outputs from this tool do not constitute product approval, requirements sign-off, or engineering commitment.

## 3. Problem and goals

### 3.1 The problem today

Customers order by phone, e-mail and a PDF order form. Order Desk staff re-key every order into Order Desk, an internal web application built in 2013 on ASP.NET MVC 5 and .NET Framework 4.8. It runs in Northwind's own data centre in Lyon. (source: BC section 2, CS-01)

| ID | Problem | Figure from the business case | Worked-out figure |
|---|---|---|---|
| P-01 | Orders are keyed in by hand. | About 1,900 orders per week; 62 % arrive by phone or e-mail. | About 1,178 phone or e-mail orders per week (derived). The other 38 % are assumed to arrive by the PDF form (ASM-24). |
| P-02 | Re-keying causes errors. | 4.1 % of order lines need a correction (about 14,000 lines per week, CS-05). | About 574 lines per week (derived). |
| P-03 | Customers cannot see order status. | About 410 "where is my order?" calls per week, roughly 35 % of inbound calls. | About 1,171 inbound calls per week (derived). |
| P-04 | Reordering is slow. | 70 % of orders repeat an earlier order with small changes. | Not applicable. |
| P-05 | Invoice copies are sent by hand. | About 120 requests per week. | Not applicable. |

(source: P-01, P-02, P-03, P-04, P-05, CS-05)

The move itself has no problem number. It is driven by constraints. The data-centre lease ends on 30 June 2027 (C-01). The web server runs Windows Server 2012 R2 and the database runs SQL Server 2014. Both are past end of support, and Northwind pays for Extended Security Updates (ESU) and wants to stop (C-02). (source: C-01, C-02, CS-06, CS-07)

### 3.2 Goals

| Goal | Target | Measured by |
|---|---|---|
| Customers place and follow orders themselves. | 35 % of orders through the portal, 6 months after portal launch. | SM-01 |
| Fewer status calls. | From 410 to 250 or fewer per week, 6 months after portal launch. A drop of 160 calls per week (derived), about 39 % of "where is my order?" calls and about 14 % of all inbound calls (derived). | SM-02 |
| Fewer correction errors. | From 4.1 % to 2.5 % or fewer of order lines, 6 months after portal launch. | SM-03 |
| Fewer invoice requests handled by staff. | From 120 to 40 or fewer per week, 6 months after portal launch. | SM-04 |
| Leave the data centre on time with no unsupported servers. | Production servers past end of support: from 2 to 0 by 30 June 2027. | SM-07 |

(source: SM-01, SM-02, SM-03, SM-04, SM-07, C-01)

The figures are consistent with each other. No contradiction was found (derived). The timing of the measures is a decision still open. See section 10.

## 4. Scope

### 4.1 In scope

| Area | Name | Identifiers in scope | Track |
|---|---|---|---|
| BA-01 | Platform and data-centre exit | BR-13, NFR-01, NFR-03, NFR-05, NFR-06, C-01 to C-04, C-06, SM-07 | `track-azure` |
| BA-02 | Ordering and customer self-service | BR-01 to BR-12, NFR-02, NFR-04, NFR-05, NFR-07, NFR-08, C-05, SM-01 to SM-04 | `track-dotnet` |

(source: BC section 4)

**ASSUMPTION (ASM-06):** NFR-01, NFR-03, NFR-05 and NFR-06 also apply to the portal; cost for both is tracked under `track-azure`. (source: C-04, BC section 4)

The BA-01 identifier list omits NFR-04 and NFR-08, although the move changes how staff sign in and 7 years of audit data migrate. **ASSUMPTION (ASM-04):** the staff Entra sign-in code change is a `track-dotnet` story and its Azure-side prerequisites are `track-azure` stories. **ASSUMPTION (ASM-15):** NFR-08 "channel" means the channel of the change source on every status change; the Azure side checks only backup and retention. (source: NFR-04, NFR-08, CS-04, CS-07)

### 4.2 Out of scope: BA-03

BA-03 Delivery claims and credit notes (`track-power-platform`): BR-14, BR-15, BR-16, BR-17, BR-18, BR-19; NFR-09; C-07, C-08; SM-05, SM-06; OQ-04, OQ-05; P-06; Power Platform standards ES-32 to ES-37. NFR-03 and NFR-04 apply to BA-03 as well but are covered here only for BA-01 and BA-02 stories. (source: BC section 4, ES-30)

### 4.3 Out of scope for the first release

* Online payment. Customers continue to pay by bank transfer on invoice.
* A native mobile app. A responsive web portal is enough for now.
* Changes to StockPilot, the warehouse system in Antwerp (C-03).
* Replacing the finance system that produces invoices and credit notes.
* Customers recording claims themselves in the portal.

(source: BC section 6, C-03)

### 4.4 Not planned in any release yet

* Dutch language (part of BR-11; FT-NET-30). **OPEN (OPN-06, owner Ahmed Benali for OQ-01; Lena Varga for OQ-02 and OQ-03):** OQ-01 identity provider, OQ-02 Dutch in the first release and OQ-03 customer administrators for all customers: are they answered before `dotnet-r2` or `dotnet-r3` is approved, or do they stay open? (source: BR-11, OQ-01, OQ-02, OQ-03)
* Provider-specific customer-identity configuration (FT-NET-29), and the Azure side of customer identity (FT-AZ-25). Both wait for OPN-06 and OPN-201. (source: NFR-04, OQ-01)
* Outbound e-mail path from Azure (FT-AZ-26, `track-azure`, Could). It waits for OPN-04, OPN-11 and OPN-16. Until then BR-09 has its `track-dotnet` half only. (source: BR-09, CS-12, ES-25)
* Secondary-region copy (FT-AZ-27, `track-azure`, Should, conditional). It is planned only if OPN-503 is answered "yes". (source: NFR-06, NFR-03, ES-20)
* Audit-gap fixes in the StockPilot SQL scripts (FT-NET-31, `track-dotnet`, Must). They wait for OPN-14, the decision on who owns the fix. (source: NFR-08, C-03, `database/003-stockpilot-exchange.sql`)
* Together these are six unplanned features and eight stories (FT-AZ-25, FT-AZ-26, FT-AZ-27, FT-NET-29, FT-NET-30, FT-NET-31; derived from backlog.md section 5.4). They carry only a track tag and no release tag.

## 5. Users and stakeholders

| User or stakeholder | Interest in this product | Where they own an open item |
|---|---|---|
| Customer users (grocers, chefs, purchasing staff) at about 1,150 active customers | Fast reorder, status visibility, invoice access. | Access to test with customers is not confirmed (ASM-12, OPN-05). |
| Order Desk staff (38), plus about 45 other internal users; about 60 concurrent at peak (Monday 08:00 to 11:00) | Keep working through the move (BR-13); see which orders came through the portal (BR-10). | None. |
| Lena Varga, Head of Customer Operations (product owner) | Fewer calls and errors. Owns the backlog. | OPN-01, OPN-05, OPN-06 (OQ-02, OQ-03), OPN-203, OPN-802, ASM-09, ASM-201, ASM-202 |
| Marc Dubois, Chief Operating Officer (sponsor) | Exit the data centre on time and within budget. | OPN-03, OPN-15, OPN-202, ASM-19, ASM-22 |
| Ahmed Benali, IT Manager | Platforms his 6-person team can operate; security, licences and cost. | OPN-02, OPN-04, OPN-06 (OQ-01), OPN-07, OPN-08, OPN-10, OPN-11, OPN-12, OPN-14, OPN-16, OPN-17, OPN-18, OPN-201, OPN-503, OPN-505, OPN-506 |
| Sofie Peeters, Key Account Manager (Belgium) | Dutch and mobile access for Belgian customers. | ASM-18 (with Lena Varga) |
| Julien Moreau, Finance | Invoices are produced by the finance system; other applications only show them. | OPN-04, OPN-16 (with Ahmed Benali), OPN-19, ASM-20 |
| Pieter Janssens, Warehouse Supervisor (Antwerp) | Wants to know which picking errors cause claims. | Warehouse contact for OPN-18. |

(source: BC section 5, CS-03, CS-05, C-06)

## 6. Track model and boundaries

Each delivery team works on its own track and builds only from its own releases. See section 13: no release waits for another track; conditional needs are OPEN items. (source: BC section 4, ES-31)

* **`track-azure`** (BA-01) delivers hosting, data, network, identity prerequisites, observability, backup, cost control, cutover and infrastructure as code (IaC).
* **`track-dotnet`** (BA-02) delivers code changes: the .NET 10 upgrade of Order Desk and the Customer Portal.
* Every epic, feature and story carries exactly one track tag. A need that spans both tracks is split into one story per track. (source: ES-30)
* A planned item carries one release tag that matches its track. An epic is only a container: it carries the track tag, and its text lists the releases its features land in. (source: ES-31)

**ASSUMPTION (ASM-02):** code changes go to `track-dotnet`; hosting, data, network and IaC go to `track-azure`; shared needs are split per ES-30. (source: ES-30)

### 6.1 Ownership split for needs that span both tracks

**ASSUMPTION (ASM-02, ASM-04, ASM-05):** the split below is an assumption. Owner: Ahmed Benali, and Julien Moreau for invoices and e-mail. (source: ES-30, CS-12, CS-14)

| Need | `track-azure` story | `track-dotnet` story |
|---|---|---|
| Staff and customer sign-in (NFR-04) | Entra tenant and app-registration prerequisites, hosting authentication settings | Replace Windows authentication; customer scoping |
| Secrets and database access (NFR-05, CS-13) | Key Vault, managed identity, private endpoint | Options-pattern configuration, token-based connection |
| Logging (CS-15, ES-26) | Log Analytics workspace, Application Insights, alerts | `ILogger<T>` code |
| Invoice PDFs (CS-14, BR-07) | Storage or connectivity for 120 GB (OPN-04, ASM-05) | Read through a configured source, download action |
| E-mail (CS-12, BR-09) | Reachable relay or service (OPN-04, OPN-11, OPN-16); unplanned (FT-AZ-26) | Send on Shipped |
| Build versus deploy (CS-19) | Deployment pipeline and IaC | CI build and test |
| Draft and session state (CS-16) | Platform choice only if a cache is needed (avoid, ES-21) | Draft storage change |
| Audit retention (NFR-08) | Backup and retention configuration | Audit coverage in code and SQL (OPN-14) |
| StockPilot SQL (CS-10) | Host the job, SFTP path (EP-AZ-05, OPN-18) | None unless Order Desk logic changes; audit-gap fix owner OPEN (OPN-14); unplanned (FT-NET-31) if the `track-dotnet` team owns it |

(source: NFR-04, NFR-05, NFR-08, CS-10, CS-12, CS-13, CS-14, CS-15, CS-16, CS-19, ES-21, ES-26, ES-30)

Each half is written so that its acceptance can be checked inside its own track, using a stand-in value or a test double for the other half. No story needs the other track to be finished. (source: ES-31)

## 7. Product themes and epics

The epic spine below is fixed. Features and stories are numbered in the backlog files and are not cited here, except the six unplanned features of backlog.md section 5.4 (FT-AZ-25 to FT-AZ-27 and FT-NET-29 to FT-NET-31), which are named so that what is not planned is visible. This is a documented exception: those six `FT-` identifiers are the only feature identifiers in this document, because they have no release and would otherwise be hidden. Epic priority (MoSCoW: Must, Should, Could, Won't) is the highest of its features. Ranks are held in the backlog files. (source: ES-30, ES-31)

Counts (derived from backlog.md sections 5 and 6): `track-azure` has 12 epics, 27 features and 71 stories; `track-dotnet` has 15 epics, 31 features and 76 stories; together 27 epics, 58 features and 147 stories. Of the features, 52 are planned in a release (24 Azure, 28 .NET) and 6 are unplanned. Of the stories, 139 are planned (68 Azure, 71 .NET) and 8 are unplanned (3 Azure, 5 .NET).

### 7.1 Azure track: `track-azure` (BA-01)

| Epic | Title | Type | MoSCoW | Lands in | Sources |
|---|---|---|---|---|---|
| EP-AZ-01 | Landing zone and governance | Enabler | Must | `azure-r1` | C-01, C-06, NFR-03, ES-20, ES-21, ES-22, ES-23, ES-24, ES-27, CS-09 |
| EP-AZ-02 | Hybrid connectivity to Lyon and Antwerp | Enabler | Must | `azure-r1` (`tst`), `azure-r3` (`prd`); the outbound e-mail path from Azure is unplanned (FT-AZ-26) | CS-09, CS-10, CS-27, C-03, ES-25 |
| EP-AZ-03 | Application hosting | Enabler | Must | `azure-r1` (`tst`), `azure-r3` (`prd`) | NFR-01, ES-21, ES-23, CS-03, CS-06 |
| EP-AZ-04 | Database migration | Feature | Must | `azure-r2` | BR-13, C-01, C-02, CS-07, CS-21, NFR-06, NFR-03 |
| EP-AZ-05 | StockPilot exchange in Azure | Feature | Must | `azure-r2` | BR-13, C-03, CS-10 |
| EP-AZ-06 | Invoice storage and access | Enabler | Must | `azure-r2` | CS-08, CS-11, CS-14, ES-25 |
| EP-AZ-07 | Identity, secrets and access | Enabler | Must | `azure-r1` (`tst`, with staff sign-in prerequisites), `azure-r3` (`prd`); customer-identity side unplanned (FT-AZ-25) | NFR-05, NFR-04, ES-17, ES-25, CS-13 |
| EP-AZ-08 | Observability and operations | Enabler | Must | `azure-r1` (`tst`), `azure-r3` (`prd`) | NFR-01, ES-26, CS-22 |
| EP-AZ-09 | Backup, recovery and disaster recovery | Enabler | Must | `azure-r2` (design, restore test, retention check), `azure-r3` (`prd`); conditional secondary-region copy unplanned (FT-AZ-27) | NFR-06, NFR-08, CS-07, CS-23, ES-20 |
| EP-AZ-10 | Cost control | Enabler | Must | `azure-r1` (cost model), `azure-r3` (`prd` budgets and alerts) | C-04, C-02, ES-24 |
| EP-AZ-11 | Deployment pipeline (design) | Enabler | Should | `azure-r1` | CS-19, ES-22, ES-27, C-06 |
| EP-AZ-12 | Cutover and decommission | Feature | Must | `azure-r3` | BR-13, C-01, C-02, SM-07, CS-21 |

### 7.2 .NET track: `track-dotnet` (BA-02)

| Epic | Title | Type | MoSCoW | Lands in | Sources |
|---|---|---|---|---|---|
| EP-NET-01 | Modernise Order Desk to .NET 10 | Enabler | Must | `dotnet-r1` | CS-01, CS-02, ES-13, ES-14, ES-19 |
| EP-NET-02 | Configuration and secrets | Enabler | Must | `dotnet-r1` | CS-13, CS-14, CS-17, ES-15, ES-17, NFR-05 |
| EP-NET-03 | Logging | Enabler | Must | `dotnet-r1` | CS-15, ES-16 |
| EP-NET-04 | Draft-order state | Enabler | Must | `dotnet-r1` | CS-16 |
| EP-NET-05 | Tests and CI build | Enabler | Must | `dotnet-r1` | CS-18, CS-19, CS-20, ES-18 |
| EP-NET-06 | Staff sign-in with Entra ID | Enabler | Must | `dotnet-r1` | NFR-04, CS-04 |
| EP-NET-07 | Customer identity and company scoping | Feature | Must | `dotnet-r2`; provider-specific part unplanned (FT-NET-29) | BR-01, NFR-04, OQ-01, C-05 |
| EP-NET-08 | Orders: list, detail and status | Feature | Must | `dotnet-r2` | BR-02, BR-03, BR-04, NFR-02 |
| EP-NET-09 | Reorder and submit | Feature | Must | `dotnet-r2` | BR-05, BR-06, BR-10, BR-12, CS-20, C-05 |
| EP-NET-10 | Invoices | Feature | Should | `dotnet-r3` | BR-07, SM-04, CS-11, CS-14 |
| EP-NET-11 | Customer administration | Feature | Should | `dotnet-r3` | BR-08, OQ-03 |
| EP-NET-12 | Language and accessibility | Feature | Must | `dotnet-r2` (French, English, WCAG); Dutch unplanned (FT-NET-30) | BR-11, NFR-07, OQ-02 |
| EP-NET-13 | Shipped e-mail | Feature | Could | `dotnet-r3` | BR-09, CS-12 |
| EP-NET-14 | Audit and measures | Feature | Must | `dotnet-r2` (audit slice), `dotnet-r3` (success-measure slice); audit-gap fixes in the StockPilot SQL scripts unplanned (FT-NET-31) | NFR-08, BR-10, SM-01, SM-02, SM-03, SM-04 |
| EP-NET-15 | Performance proof | Enabler | Must | `dotnet-r2` | NFR-02, CS-03 |

WCAG is the Web Content Accessibility Guidelines (version 2.2, level AA, NFR-07). Enablers are technical work that makes a feature possible. They are written in the same story form as features. (source: ES-29, NFR-07)

### 7.3 How priority is set

* BR priorities are the business case's: Must for BR-01 to BR-06, BR-10, BR-12 and BR-13; Should for BR-07, BR-08 and BR-11; Could for BR-09. (source: BC section 3.1)
* The BC gives no priority for NFR. **ASSUMPTION (ASM-23):** each NFR is Must in the release that first exposes it. (source: BC section 3.2)
* An enabler is Must when it gates a Must BR or C-01 (landing zone, connectivity, database migration, StockPilot exchange, `net10.0` upgrade, CI and tests, staff sign-in). Otherwise it is Should (cost budgets, extra alerts, pipeline design, performance polish). (source: C-01, ES-30)
* Order of value and risk: enablers that unblock everything; the migration path to C-01; portal Must features; Should; Could; unplanned work. Release order equals rank order. (source: C-01, BC section 3.1)

## 8. Requirements by area

Every row below is a product-level requirement. It carries the business-case wording, a track, the release that first delivers it, and its source. Acceptance criteria are in the backlog files. (source: ES-02)

### 8.1 BA-01 Platform and data-centre exit (`track-azure`)

| ID | Requirement | MoSCoW | Release | Source |
|---|---|---|---|---|
| BR-13 | Order Desk staff keep working through the move to Azure. Planned downtime stays inside the Sunday maintenance window, 06:00 to 12:00 CET (Central European Time). The StockPilot exchange keeps its file contract (names, `;` delimiter, columns) so that StockPilot does not change. | Must | `azure-r2` (rehearsed, partly), `azure-r3` | (source: BR-13, CS-21, C-03, CS-10, `database/003-stockpilot-exchange.sql`) |
| NFR-01 | Availability of 99.5 % during business hours, Monday to Saturday 06:00 to 20:00 CET. That is 84 hours a week, so about 25 minutes of allowed downtime a week (derived). | Must (ASM-23) | `azure-r1` (design, partly), `azure-r2` (cited by stories, not claimed), `azure-r3` | (source: NFR-01) |
| NFR-03 | Customer data and order data stay in the European Union (EU). Primary region France Central; any secondary region is also in the EU. | Must (ASM-23) | `azure-r1`, `azure-r2`, `azure-r3` | (source: NFR-03, ES-20) |
| NFR-05 | No secret (password, connection string with password, key) is stored in source code or in configuration files in the repository. Today the connection string uses `Integrated Security=SSPI` and a fixed server name. | Must (ASM-23) | `azure-r1`, `azure-r2` (cited by stories, not claimed), `azure-r3` | (source: NFR-05, CS-13, ES-17, `Web/Web.config`) |
| NFR-06 | Recovery point objective (RPO) of 1 hour and recovery time objective (RTO) of 4 hours for order data. Disaster recovery has never been tested today (CS-23). | Must (ASM-23) | `azure-r2` (partly), `azure-r3` | (source: NFR-06, CS-07, CS-23) |
| NFR-04 (Azure side) | Staff use Microsoft Entra ID accounts. The Azure side delivers tenant and app-registration prerequisites and hosting authentication settings. The code change is in `track-dotnet`. | Must (ASM-23) | `azure-r1` (partly), `azure-r3` (partly) | (source: NFR-04, CS-04, ASM-04) |
| NFR-08 (retention) | The 7-year audit data migrates with the database. Backup and retention settings are checked against it. | Must (ASM-23) | `azure-r2` (retention, partly), `azure-r3` (retention, partly) | (source: NFR-08, CS-07, ASM-06) |
| C-01 | The data-centre lease ends on 30 June 2027. Order Desk must run in Azure before that date. | Fixed | `azure-r3` (cutover); also cited by stories in `azure-r1` and `azure-r2` | (source: C-01) |
| C-02 | The web server (Windows Server 2012 R2) and the database (SQL Server 2014) are past end of support. ESU is paid and should stop. | Fixed | `azure-r3` (old servers off, ESU payments end); also cited by stories in `azure-r1` and `azure-r2` | (source: C-02, CS-06, CS-07) |
| C-03 | StockPilot stays on premises in Antwerp until at least 2028 and exchanges order and shipment data with Order Desk. The Order Desk scripts that run this exchange use `xp_cmdshell`, `bcp`, local `D:\` paths and a trusted connection. Those are not available on Azure SQL Managed Instance, so the exchange must be redesigned without changing the file contract. | Fixed | `azure-r2`; also cited by stories in `azure-r1` (SFTP connectivity) and `azure-r3` (first night run after cutover) | (source: C-03, CS-10, `database/003-stockpilot-exchange.sql`) |
| C-04 | Target run cost of the Azure platform (Order Desk and portal, production and one test environment) is at most EUR 1,500 per month. A cost model comes first; the experiment MVE-AZ-01 tests whether the platform fits (section 12). | Fixed | `azure-r1` (evidence), `azure-r2` (cost check in the target decision), `azure-r3` (budgets and alerts) | (source: C-04, ES-23, ES-25, ES-26) |
| C-06 | The IT team (6 people) knows .NET and SQL Server well and has limited container and Kubernetes experience. Use platform services (PaaS) and no Kubernetes. | Fixed | `azure-r1`; also cited by a story in `azure-r2` (platform choice for the database) | (source: C-06, ES-21) |

**ASSUMPTION (ASM-21):** the Azure SQL target (Database or Managed Instance) is chosen by a decision record in `docs/architecture/`; compatibility is not proven in the sources. (source: CS-07, `database/003-stockpilot-exchange.sql`)

### 8.2 BA-02 Ordering and customer self-service (`track-dotnet`)

| ID | Requirement | MoSCoW | Release | Source |
|---|---|---|---|---|
| BR-01 | A customer user can sign in and see only the orders of their own company. Today no customer scoping exists. Any signed-in Windows user can read any customer's orders. The portal enforces scoping on the server. | Must | `dotnet-r2` (partly: OPN-06, OPN-201) | (source: BR-01, NFR-04, CS-04, `Web/Controllers/OrdersController.cs`, `Web/Web.config`) |
| BR-02 | A customer user can see the list of their company's orders from the last 24 months with order date, status and total. Today the history window is the setting `OrderHistoryMonths=24` and the list has no paging. | Must | `dotnet-r2` | (source: BR-02, NFR-02, `Web/Web.config`, `Core/Data/SqlOrderDeskStore.cs`) |
| BR-03 | A customer user can open an order and see its lines, quantities, prices, delivery address and current status. The staff identity in `CreatedBy` is not shown to customers. | Must | `dotnet-r2` | (source: BR-03, `Web/Views/Orders/Details.cshtml`) |
| BR-04 | A customer user sees the status of an order as one of: Received, Confirmed, Picking, Shipped, Delivered, Cancelled (ASM-17: the existing six statuses unchanged). The status is always up to date. **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | Must | `dotnet-r2` (partly: OPN-01); `azure-r2` has one supporting story (alert when the nightly exchange fails) | (source: BR-04, CS-10, C-03, `Core/Domain/OrderStatus.cs`, `Core/Domain/OrderStatusRules.cs`) |
| BR-05 | A customer user can create a new order by copying a previous order and changing quantities or removing lines before submitting it. Today a copy keeps product and quantity, not price. An inactive product in the copy makes the whole submission fail, so the product defines the per-line handling. | Must | `dotnet-r2` | (source: BR-05, CS-20, `Core/Data/SqlOrderDeskStore.cs`, `Core/Services/OrderService.cs`) |
| BR-06 | A submitted portal order appears in Order Desk without being re-keyed, with the status Received. The portal reuses Order Desk as the single source of truth (C-05). | Must | `dotnet-r2` | (source: BR-06, C-05, `Core/Services/OrderService.cs`) |
| BR-07 | A customer user can download the PDF invoice of a delivered order. Only for Delivered orders with an invoice number. **ASSUMPTION (ASM-20):** the year folder in `\\NWFS01\invoices\{year}` is the invoice year, but the code uses the order year. **OPEN (OPN-19, owner Julien Moreau):** the invoice-year rule, and whether the finance system can write to Azure storage. | Should | `dotnet-r3` (partly: invoice-year rule OPEN, OPN-19) | (source: BR-07, CS-08, CS-11, CS-14, `Core/Invoices/InvoiceStore.cs`, `Web/Controllers/OrdersController.cs`) |
| BR-08 | A customer administrator can invite and remove users of their own company. The scope is open: for every customer, or only for large ones (OQ-03, OPN-06). | Should | `dotnet-r3` (partly: OQ-03, OPN-06) | (source: BR-08, OQ-03) |
| BR-09 | A customer user receives an e-mail when an order changes to Shipped. No code in `src/` sends e-mail today (OPN-16). | Could | `dotnet-r3` (partly: OPN-04, OPN-11, OPN-16) | (source: BR-09, CS-12, `Web/Web.config`) |
| BR-10 | Order Desk staff can see whether an order was placed through the portal or entered by staff. The value `Portal` (3) already exists in `OrderChannel`. Today the channel comes from the form, so the portal sets it on the server and never from input. | Must | `dotnet-r2`; `dotnet-r3` has one supporting story (staff see the share of portal orders) | (source: BR-10, `Core/Domain/OrderChannel.cs`, `Web/Models/DraftOrderInput.cs`) |
| BR-11 | The portal is available in French and English. Dutch is requested by Belgian customers. **ASSUMPTION (ASM-18):** French and English ship with the first portal release; Dutch is unplanned until OQ-02 is answered. Covered partly. | Should | `dotnet-r2` (French, English); Dutch not planned | (source: BR-11, OQ-02, ASM-18) |
| BR-12 | The portal respects each customer's negotiated prices; the customer sees their price, not the list price. Pricing rules do not change (CS-20). | Must | `dotnet-r2` | (source: BR-12, CS-20, `Core/Pricing/PricingService.cs`) |
| NFR-02 | Order list and order detail pages respond in under 2 seconds for 95 % of requests. Measured against a provisional load model (ASM-10, OPN-08, OPN-17). | Must (ASM-23) | `dotnet-r2` (partly: provisional load model, ASM-10) | (source: NFR-02, CS-03) |
| NFR-04 | Customer users authenticate with an identity managed outside the application. Northwind staff use their Microsoft Entra ID accounts. Customer sign-in stories are provider-neutral. | Must (ASM-23) | `dotnet-r1` (staff), `dotnet-r2` (customers) | (source: NFR-04, OQ-01, CS-04) |
| NFR-05 | No secret in source code or in configuration files in the repository (shared with BA-01). The code side is options-pattern configuration. | Must (ASM-23) | `dotnet-r1` (code side) | (source: NFR-05, CS-17, ES-15, ES-17) |
| NFR-07 | The portal meets WCAG 2.2 level AA. | Must (ASM-23) | `dotnet-r2` | (source: NFR-07) |
| NFR-08 | Every change to an order (who, what, when, channel) is recorded for 7 years. **ASSUMPTION (ASM-15):** "channel" means the channel of the change source (Portal, staff channel or StockPilot) on every status change, not only at creation. Today a status change records no channel, the StockPilot export procedure writes no audit row for Confirmed to Picking, and the import procedure can add duplicate `Status:Shipped` rows. **OPEN (OPN-14, owner Ahmed Benali):** who fixes the audit gaps in these Order Desk SQL scripts (they are not StockPilot, so C-03 is not broken)? | Must (ASM-23) | `dotnet-r2` (audit slice, partly); `dotnet-r1` has one story that cites it (staff names on the audit row); the audit-gap fixes in the StockPilot SQL scripts are unplanned (FT-NET-31) | (source: NFR-08, C-03, `database/001-schema.sql`, `database/003-stockpilot-exchange.sql`, `Core/Data/SqlOrderDeskStore.cs`) |
| C-05 | The portal must reuse Order Desk as the single source of truth for orders. There is no second order database. **ASSUMPTION (ASM-16):** the portal lives inside the existing `Web` project (ES-13); a new project needs a decision record. **OPEN (OPN-10, owner Ahmed Benali):** where does the user-to-company mapping live without a second order database: Order Desk database tables or the identity provider? | Fixed | `dotnet-r2`; `dotnet-r1` has one story that cites it (the draft is kept out of the order store) | (source: C-05, ES-13, CS-27) |

NFR-03 (EU data) also applies to the portal and is carried by `track-azure` (ASM-06). NFR-01 and NFR-06 apply to the portal in production and are carried by `track-azure` (ASM-06). (source: NFR-01, NFR-03, NFR-06, ASM-06)

## 9. Release plan

Each track has three releases. Release content is fixed by epic slice. A slice is a feature or a group of features, and each lies in one release. Dates are indicative. **ASSUMPTION (ASM-19):** release dates are indicative. Owners: Marc Dubois and Lena Varga. (source: ES-31, BC section 8)

**Why three per track.** The lease end is a hard date (C-01). Splitting the Azure work into prove, rehearse and cut over means a failed rehearsal still leaves fallback windows. The fallback windows are the Sundays 13, 20 and 27 June 2027. (30 June 2027 is a Wednesday.) For .NET, every Must portal feature needs `net10.0` code first, because the `Web` project is a port and not a retarget. The pilot in Q2 2027 cannot carry both the modernisation and the Must features in one release. (source: C-01, BC section 8, CS-21, `src/Northwind.OrderDesk.Web/Northwind.OrderDesk.Web.csproj`)

**ASSUMPTION (ASM-09):** the release split is three per track; the pilot is `dotnet-r2` and general availability is `dotnet-r3`. This differs from the intake note, which assumed that `dotnet-r1` is the pilot. Fallback: merge `dotnet-r1` and `dotnet-r2` into one pilot release and rename `dotnet-r3` to `dotnet-r2`. (source: BC section 8, ES-31)

### 9.1 Release table

Git tag status for every release: approved on 2026-11-26, tag created locally and not pushed; see the release file. (source: ES-31)

| Release | Theme | Epic slices | BR / NFR covered | Leaves out | Indicative timing | Git tag |
|---|---|---|---|---|---|---|
| `azure-r1` | Foundation and test environment | EP-AZ-01 all; EP-AZ-02 `tst`; EP-AZ-03 `tst`; EP-AZ-07 `tst` plus staff-sign-in prerequisites; EP-AZ-08 `tst`; EP-AZ-10 cost model; EP-AZ-11 design | NFR-03, NFR-05, NFR-01 (design, partly), NFR-04 (Azure side, partly), C-04 (evidence), C-06; cited by stories here, not claimed: C-01, C-02, C-03 | No data, no production; unplanned: customer-identity Azure side (FT-AZ-25), outbound e-mail path (FT-AZ-26), conditional secondary-region copy (FT-AZ-27) | **ASSUMPTION (ASM-19):** Q1 2027, early | pending approval; see the release file |
| `azure-r2` | Data and integration proven in `tst` | EP-AZ-04 all; EP-AZ-05 all; EP-AZ-06 all; EP-AZ-09 design, restore test and NFR-08 retention check | BR-13 (rehearsed, partly), NFR-06 (partly), NFR-03, NFR-08 (retention, partly), C-03; BR-04 (one supporting story); cited by stories here, not claimed: NFR-01, NFR-05, C-01, C-02, C-04, C-06 | No production cutover; unplanned: FT-AZ-25, FT-AZ-26, FT-AZ-27; audit-gap fixes in the StockPilot SQL scripts have no owner (OPN-14) | **ASSUMPTION (ASM-19):** February to April 2027 | pending approval; see the release file |
| `azure-r3` | Production cutover and exit | EP-AZ-02, 03, 07, 08, 09 `prd` slices; EP-AZ-10 `prd` budgets and alerts; EP-AZ-12 all | BR-13, NFR-01, NFR-06, NFR-05, NFR-03, SM-07, C-01, C-02, C-04 (budgets and alerts); NFR-04 (Azure side, partly); cited by stories here: NFR-08 (retention), C-03 (first night run after cutover) | Unplanned: FT-AZ-25, FT-AZ-26, FT-AZ-27 | **ASSUMPTION (ASM-19, ASM-22):** cutover no later than the Sunday window of 30 May 2027, with 13, 20 and 27 June 2027 as fallbacks | pending approval; see the release file |
| `dotnet-r1` | Modernised Order Desk for staff, behaviour preserved | EP-NET-01 to EP-NET-06 all | NFR-05 (code side), NFR-04 (staff, partly); no new BR; protects CS-20; cited by stories here, not claimed: NFR-08 (staff names on the audit row), C-05 (draft kept out of the order store) | Every portal feature; unplanned: FT-NET-29, FT-NET-30, FT-NET-31 | **ASSUMPTION (ASM-19):** Q1 2027 | pending approval; see the release file |
| `dotnet-r2` | Portal pilot, 20 customers | EP-NET-07, 08, 09, 12 (French, English, WCAG), 14 audit slice, 15 | BR-02, BR-03, BR-05, BR-06, BR-10 and BR-12 covered; BR-01 and BR-04 partly (OPN-06, OPN-201; OPN-01); BR-11 (French and English, partly), NFR-02 (partly: ASM-10, OPN-08), NFR-04 (customers, partly), NFR-07, NFR-08 (audit coverage in code, partly), C-05; C-03 protected (not changed) | BR-07, BR-08, BR-09, Dutch; unplanned: FT-NET-29, FT-NET-30, FT-NET-31 | **ASSUMPTION (ASM-19):** Q2 2027 (BC: pilot with 20 customers in Q2 2027) | pending approval; see the release file |
| `dotnet-r3` | General availability and Should and Could features | EP-NET-10, 11, 13; EP-NET-14 success-measure slice | BR-07 (partly: invoice-year rule OPEN, OPN-19), BR-08 (partly: OQ-03, OPN-06), BR-09 (partly: OPN-04, OPN-11, OPN-16); BR-10 (one supporting story); SM-01 (the portal's figure), SM-02 (partly) and SM-04 (partly) measurement. SM-03 has no story (OPN-802) | Dutch, provider-specific identity configuration and audit-gap fixes (unplanned: FT-NET-30, FT-NET-29, FT-NET-31) | **ASSUMPTION (ASM-19):** second half of 2027, to be confirmed | pending approval; see the release file |

(source: BC section 8, C-01, ES-31, ASM-09, ASM-19, ASM-22)

Planned stories per release (derived from backlog.md section 6): `azure-r1` 25, `azure-r2` 21, `azure-r3` 22; `dotnet-r1` 22, `dotnet-r2` 36, `dotnet-r3` 13; 139 planned stories in 52 features. The 8 unplanned stories (6 features) are in no release (section 4.4). Release counts are shown against the track totals of section 7 (Azure 68 planned plus 3 unplanned is 71; .NET 71 planned plus 5 unplanned is 76; both 147). (source: ES-31)

See section 13: no release waits for another track; conditional needs are OPEN items. (source: ES-31)

### 9.2 `azure-r1`: Foundation and test environment

* **Contents by epic.** EP-AZ-01 landing zone and governance, all of it: France Central, EU-only policy, naming `<abbreviation>-nw-<workload>-<environment>-<region>`, tags `workload`, `environment`, `owner`, `costCenter`, Bicep with Azure Verified Modules (AVM), one `main.bicep` and one `.bicepparam` per environment. EP-AZ-02, EP-AZ-03, EP-AZ-08 for `tst`. EP-AZ-07 for `tst` plus the staff-sign-in prerequisites. EP-AZ-10 cost model. EP-AZ-11 pipeline design. Infrastructure code is validated with `az bicep build` and never applied (ES-27). (source: ES-20, ES-22, ES-23, ES-24, ES-26, ES-27)
* **Covers.** NFR-03, NFR-05, NFR-01 (design, partly), NFR-04 (Azure side, partly), C-04 (evidence), C-06. Cited by stories here but not claimed as covered by this release: C-01, C-02, C-03. (source: NFR-01, NFR-03, NFR-04, NFR-05, C-04, C-06, C-01, C-02, C-03)
* **Leaves out.** No data and no production. Where each goes: data in `azure-r2`, production in `azure-r3`. Unplanned: the Azure side of customer identity (FT-AZ-25, OPN-06, OPN-201), the outbound e-mail path from Azure (FT-AZ-26, OPN-04, OPN-11, OPN-16) and the conditional secondary-region copy (FT-AZ-27, OPN-503). (source: BR-13, C-01, NFR-04, BR-09, NFR-06)
* **Open items that touch another track.** OPN-02 (does it host the unmodified .NET Framework 4.8 build), OPN-12 (Entra tenant and app-registration settings), OPN-03 (the portal pilot may use the test environment; owner Marc Dubois and Ahmed Benali), OPN-506 (what the .NET build hands to the deploy pipeline). Every story is verifiable inside the Azure track with the stand-ins named in the story. (source: OPN-02, OPN-03, OPN-12, OPN-506)
* **Gate inside the track.** The result of MVE-AZ-01 informs the approval of this release (ASM-202). (source: C-04, ASM-07)

### 9.3 `azure-r2`: Data and integration proven in `tst`

* **Contents by epic.** EP-AZ-04 database migration (assessment of the 48 GB database `NorthwindOrders`, growing about 1 GB per month; collation `French_CI_AS`; rehearsal; rollback; Sunday-window runbook). EP-AZ-05 StockPilot exchange in Azure (02:00 export and import, same file contract, SFTP path to Antwerp). EP-AZ-06 invoice storage and access (120 GB growing about 2 GB per month). EP-AZ-09 design, restore test and NFR-08 retention check. (source: BR-13, C-03, CS-07, CS-08, CS-10, CS-21, NFR-06, NFR-08, `database/001-schema.sql`)
* **Covers.** BR-13 (rehearsed, partly), NFR-06 (partly), NFR-03, NFR-08 (retention, partly), C-03. One story supports BR-04 (alert when the nightly exchange fails) without making BR-04 covered. Cited by stories here but not claimed as covered by this release: NFR-01, NFR-05, C-01, C-02, C-04, C-06. (source: BR-04, BR-13, NFR-01, NFR-03, NFR-05, NFR-06, NFR-08, C-01, C-02, C-03, C-04, C-06)
* **Leaves out.** No production cutover, which is in `azure-r3`. Unplanned: FT-AZ-25, FT-AZ-26 and FT-AZ-27 (section 4.4). The audit-gap fixes in the Order Desk SQL scripts have no owner yet (OPN-14). (source: BR-13, C-01, NFR-08)
* **Open items that touch another track.** OPN-04 (invoice PDFs moved to Azure or read over VPN, and e-mail relay reachability), OPN-06 (identity), OPN-14 (owner of the audit-gap fix in the Order Desk SQL scripts), OPN-18 (hosting of the Antwerp-side SFTP and sync once the SQL host disappears), OPN-19 (invoice year and finance-system write access), OPN-505 (who changes the `DateTime.Now` and `GETDATE()` code if the target database stays in UTC). This release does not wait for the `.NET` change behind OPN-505: the criteria of the time-handling story are verified with the UTC default of the Azure host, and the code change is tracked by OPN-505 and OPN-601. The proposed carrier is US-NET-022 in `dotnet-r1`; it is "proposed" because the release is a `track-dotnet` decision. (source: OPN-04, OPN-06, OPN-14, OPN-18, OPN-19, OPN-505, OPN-601)

### 9.4 `azure-r3`: Production cutover and exit

* **Contents by epic.** `prd` slices of EP-AZ-02, 03, 07, 08 and 09. EP-AZ-10 `prd` budgets and alerts. EP-AZ-12 cutover and decommission (freeze and communication; production cutover in a Sunday window; verify the first StockPilot night run; switch off NWWEB01 and NWSQL01; support after go-live). (source: BR-13, C-01, C-02, SM-07, CS-21)
* **Covers.** BR-13, NFR-01, NFR-06, NFR-05, NFR-03, SM-07, C-01, C-02, C-04 (budgets and alerts). One story cites NFR-04 (Azure side, partly). Stories here also cite NFR-08 (retention, covered partly in `azure-r2`) and C-03 (the first night run after cutover). SM-07 counts NWWEB01 and NWSQL01 (ASM-11, OPN-07). (source: NFR-04, NFR-08, SM-07, C-03, C-04, ASM-11)
* **Leaves out.** Unplanned: the Azure side of customer identity (FT-AZ-25), because OQ-01 is not decided (it becomes an item after OPN-06 and OPN-201 are answered), the outbound e-mail path (FT-AZ-26, OPN-04, OPN-11, OPN-16, so BR-09 stays without its Azure half) and the conditional secondary-region copy (FT-AZ-27, only if OPN-503 says it is needed; if it does, NFR-06 coverage becomes partly). The audit-gap fixes in the Order Desk SQL scripts have no owner yet (OPN-14). (source: NFR-04, OQ-01, NFR-06)
* **Open items that touch another track.** OPN-12 (which build, 4.8 or `net10.0`, is cut over), OPN-02, OPN-03 (the Azure cutover date inside Q2 2027), OPN-04, OPN-201. One conditional dependency applies to production staff sign-in and to the cutover build: OPN-02 and OPN-12 must be answered before `azure-r3` is approved (owner Ahmed Benali). The criteria of the sign-in story stay verifiable inside the Azure track with the Azure-side settings and a stand-in for the application, and the cutover runbook is written for either build; whether production staff can sign in with the real application depends on the answer, and it is not assumed. Production sign-in with the real application uses the .NET change in US-NET-019 to US-NET-021 (`dotnet-r1`); it needs that release and the OPN-02 and OPN-12 answers before `azure-r3` is approved. (source: NFR-04, OPN-02, OPN-03, OPN-04, OPN-12, OPN-201)
* **Timing.** The cutover targets a window no later than 30 May 2027 (ASM-22). (source: C-01, CS-21)

### 9.5 `dotnet-r1`: Modernised Order Desk for staff, behaviour preserved

* **Contents by epic.** EP-NET-01 to EP-NET-06: SDK-style `Core`, `Web` and `Tests` on `net10.0` (the `Web` project is ported to ASP.NET Core MVC in place and keeps the three-project solution `src/Northwind.OrderDesk.sln`); configuration through `Microsoft.Extensions.Configuration` and the options pattern; logging through `ILogger<T>`; draft-order state without in-process session; tests and a CI build; staff sign-in with Entra ID. (source: CS-01, CS-02, CS-04, CS-13 to CS-19, ES-13 to ES-19)
* **Covers.** NFR-05 (code side), NFR-04 (staff, partly). No new business requirement. It protects the pricing rules (CS-20): the 28 existing unit tests (OrderServiceTests 9, OrderStatusRulesTests 4, PricingServiceTests 15) keep their assertions. Cited by stories here but not claimed as covered by this release: NFR-08 (staff names on the audit row) and C-05 (the draft is kept out of the order store). (source: NFR-04, NFR-05, NFR-08, C-05, CS-20, ES-18, `src/Northwind.OrderDesk.Tests`)
* **Leaves out.** Every portal feature, which is in `dotnet-r2` and `dotnet-r3`. Unplanned: provider-specific identity configuration (FT-NET-29), Dutch (FT-NET-30) and the audit-gap fixes in the StockPilot SQL scripts (FT-NET-31). (source: BR-01 to BR-12, OQ-01, OQ-02, OPN-14)
* **Open items that touch another track.** OPN-02 (who owns CS-13 to CS-17 and the Entra sign-in changes), OPN-12 (Entra tenant settings, Azure side), OPN-506 (what the .NET build hands to the deploy pipeline). (source: OPN-02, OPN-12, OPN-506)
* **Gate inside the track.** MVE-NET-01 rehearses the `dotnet-r1` modernisation. A PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` content is revisited before `dotnet-r2` is approved. It is a gate inside the .NET track and never a wait on another track (ASM-202). (source: C-05, CS-20, ES-18, ASM-202)

### 9.6 `dotnet-r2`: Portal pilot, 20 customers

* **Contents by epic.** EP-NET-07 customer identity and company scoping (provider-neutral; includes a decision story for OQ-01); EP-NET-08; EP-NET-09; EP-NET-12 French, English and WCAG; the audit slice of EP-NET-14; EP-NET-15 performance proof. (source: BR-01 to BR-06, BR-10, BR-11, BR-12, NFR-02, NFR-07, NFR-08)
* **Covers.** BR-02, BR-03, BR-05, BR-06, BR-10 and BR-12 in full; BR-01 and BR-04 partly (OPN-06, OPN-201; OPN-01); BR-11 (French and English, partly), NFR-02 (partly: ASM-10, OPN-08), NFR-04 (customers, partly), NFR-07, NFR-08 (audit coverage in code, partly), C-05. C-03 is protected, not changed. (source: BC section 3.1, C-03)
* **Leaves out.** BR-07, BR-08, BR-09 (in `dotnet-r3`). Unplanned: Dutch (FT-NET-30, OQ-02), provider-specific identity configuration (FT-NET-29, OQ-01) and the audit-gap fixes in the StockPilot SQL scripts (FT-NET-31, OPN-14). (source: BR-07, BR-08, BR-09, BR-11, NFR-08)
* **Open items that touch another track.** OPN-03 (the pilot host: the on-premises `NWWEB01`, the `azure-r1` test environment or `azure-r3` production; owner Marc Dubois, Ahmed Benali), OPN-06 (OQ-01 is decided before the customer sign-in build), OPN-14 (audit gaps), OPN-201 (which release carries the Azure side of customer identity). The `dotnet-r2` stories need no hosting to be built and verified; the answer to OPN-03 sets the pilot date. (source: OPN-03, OPN-06, OPN-14, OPN-201)
* **Business decisions affecting this release.** OPN-01 (freshness wording for BR-04), owned by Lena Varga; it is a business decision and not a cross-track item. (source: OPN-01)
* **Gate inside the track.** MVE-NET-01 rehearses the `dotnet-r1` modernisation. A PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` content is revisited before `dotnet-r2` is approved. It is a gate inside the .NET track and never a wait on another track (ASM-202). (source: C-05, CS-20, ES-18, ASM-202)
* **Risk.** The pilot falls in the migration quarter (section 15). (source: BC section 8, C-01)

### 9.7 `dotnet-r3`: General availability and Should and Could features

* **Contents by epic.** EP-NET-10 invoices; EP-NET-11 customer administration; EP-NET-13 Shipped e-mail; the success-measure slice of EP-NET-14 (`Channel = Portal` counts and the other measures). (source: BR-07, BR-08, BR-09, SM-01 to SM-04)
* **Covers.** BR-07 (partly: the invoice-year rule is OPEN, OPN-19), BR-08 (partly: OQ-03, OPN-06) and BR-09 (partly: OPN-04, OPN-11, OPN-16), and measurement of SM-01 (the portal's figure), SM-02 (partly) and SM-04 (partly). One story supports BR-10, which is covered in `dotnet-r2`. No story cites SM-03, so `dotnet-r3` does not cover it: SM-03 is a measure with no story. **OPEN (OPN-802, owner Lena Varga):** should a story be added to count corrected order lines, or is SM-03 measured outside the product (see also OPN-203)? (source: SM-01, SM-02, SM-03, SM-04, BR-10, traceability.md)
* **Leaves out.** Unplanned: Dutch (FT-NET-30, OQ-02), provider-specific identity configuration (FT-NET-29) and the audit-gap fixes in the StockPilot SQL scripts (FT-NET-31, OPN-14). (source: BR-11, OQ-02, NFR-08)
* **Open items that touch another track.** OPN-04 (invoice store and e-mail relay), OPN-06 (OQ-03 scope of BR-08), OPN-11 and OPN-16 (which system sends e-mail), OPN-19 (invoice year). (source: OPN-04, OPN-06, OPN-11, OPN-16, OPN-19)
* **Business decisions affecting this release.** OPN-05 (general-availability date), owned by Lena Varga; it is a business decision and not a cross-track item. (source: OPN-05)
* **Gate inside the track.** No MVE gates the approval of this release directly. MVE-NET-01 rehearses `dotnet-r1`; it is a gate inside the .NET track and never a wait on another track (ASM-202). This release builds on `dotnet-r2`, which is a dependency inside the track. (source: ASM-202)

### 9.8 Coverage of identifiers by release

Mapping rule: every identifier is shown under each release whose stories cite it in their `Source:` line, as summarised in traceability.md (sections 4 to 6 and 10). The totals for the 32 identifiers in scope are 20 covered, 11 partly covered and 1 not covered (traceability.md section 3). A marker says how: "supporting" means a story cites the identifier but does not on its own make it covered; "cited" means a release file lists the stories but does not claim the identifier as covered by that release; "partly" follows the coverage status of traceability.md. (source: ES-06, ES-31)

| Identifier | Covered in | Not planned, and why |
|---|---|---|
| BR-01 | `dotnet-r2` (partly) | Provider settings (FT-NET-29) and the Azure side of customer identity (FT-AZ-25): unplanned until OPN-06 and OPN-201 are answered. |
| BR-02, BR-03, BR-05, BR-06, BR-12 | `dotnet-r2` | None. |
| BR-04 | `dotnet-r2` (partly); `azure-r2` (one supporting story) | The freshness of "always up to date" is OPEN (OPN-01, ASM-01); Dutch status words are unplanned (FT-NET-30). |
| BR-07 | `dotnet-r3` (partly) | The invoice-year rule is OPEN (OPN-19, ASM-20). |
| BR-08 | `dotnet-r3` (partly) | BR-08 scope is OPEN (OPN-06, OQ-03). |
| BR-09 | `dotnet-r3` (partly) | The Azure relay or service (FT-AZ-26) is unplanned until OPN-04, OPN-11 and OPN-16 are answered; recipients of the e-mail are OPEN (see traceability.md, BR-09). |
| BR-10 | `dotnet-r2`; `dotnet-r3` (one supporting story) | None. |
| BR-11 | `dotnet-r2` (French and English, partly) | Dutch (FT-NET-30): unplanned until OQ-02 is answered (OPN-06). |
| BR-13 | `azure-r2` (rehearsed, partly), `azure-r3` | None. |
| NFR-01 | `azure-r1` (design, partly), `azure-r2` (cited), `azure-r3` | None. |
| NFR-02 | `dotnet-r2` (partly) | The load model is provisional (ASM-10, OPN-08, OPN-17). |
| NFR-03 | `azure-r1`, `azure-r2`, `azure-r3` | The conditional secondary-region copy (FT-AZ-27) is unplanned until OPN-503 is answered. |
| NFR-04 | `azure-r1` (Azure side, partly), `azure-r3` (Azure side, partly), `dotnet-r1` (staff), `dotnet-r2` (customers, partly) | Provider settings (FT-NET-29) and the Azure side of customer identity (FT-AZ-25): unplanned (OQ-01, OPN-06, OPN-201). |
| NFR-05 | `azure-r1`, `azure-r2` (cited), `azure-r3`, `dotnet-r1` | None. |
| NFR-06 | `azure-r2` (partly), `azure-r3` | The conditional secondary-region copy (FT-AZ-27) is unplanned until OPN-503 is answered. |
| NFR-07 | `dotnet-r2` | None. |
| NFR-08 | `azure-r2` (retention, partly), `azure-r3` (retention, partly), `dotnet-r1` (cited: staff names on the audit row), `dotnet-r2` (audit coverage in code, partly) | The audit-gap fixes in the StockPilot SQL scripts (FT-NET-31) are unplanned until OPN-14 is answered. |
| C-01 | `azure-r1`, `azure-r2`, `azure-r3` | None. |
| C-02 | `azure-r1`, `azure-r2`, `azure-r3` | None. |
| C-03 | `azure-r1`, `azure-r2`, `azure-r3`; `dotnet-r2` (protected, not changed) | None. |
| C-04 | `azure-r1` (evidence), `azure-r2`, `azure-r3` (budgets and alerts) | None. |
| C-05 | `dotnet-r1` (cited: draft kept out of the order store), `dotnet-r2` | None. |
| C-06 | `azure-r1`, `azure-r2` | None. |
| SM-01 | `dotnet-r3` (the portal's figure, as a measure) | None. |
| SM-02 | `dotnet-r3` (partly, as a measure) | Call counts stay outside the product (OPN-203). |
| SM-03 | None. No story cites SM-03; it is a measure with no story. | Whether a story is needed is OPEN (OPN-802); how it is counted is OPEN (OPN-203). |
| SM-04 | `dotnet-r3` (partly, as a measure) | Staff request counts stay outside the product (OPN-203). |
| SM-07 | `azure-r3` | None. |

(source: BC section 3, BC section 4, ES-31)

## 10. Success measures

How and from when each measure is read. (source: BC section 3.4)

| Measure | Baseline | Target | How measured | Read from |
|---|---|---|---|---|
| SM-01 Share of orders placed through the portal | 0 % | 35 %, 6 months after portal launch | Orders with channel `Portal` (value 3) divided by all orders. The channel is stored on every order. | After the 6-month period in ASM-201. (source: SM-01, `Core/Domain/OrderChannel.cs`, `database/001-schema.sql`) |
| SM-02 "Where is my order?" calls per week | 410 | 250 or fewer, 6 months after portal launch | Counting method not defined (OPN-203). | After the 6-month period in ASM-201. (source: SM-02, P-03) |
| SM-03 Order lines needing correction after entry | 4.1 % | 2.5 % or fewer, 6 months after portal launch | Counting method not defined (OPN-203). | After the 6-month period in ASM-201. No story cites SM-03: it is a measure with no story (OPN-802). (source: SM-03, P-02) |
| SM-04 Invoice copy requests handled by staff per week | 120 | 40 or fewer, 6 months after portal launch | Counting method not defined (OPN-203). Read only once BR-07 ships in `dotnet-r3`, because the target depends on invoice download. | After BR-07 ships and the 6-month period in ASM-201. (source: SM-04, BR-07, P-05) |
| SM-07 Production servers past end of support | 2 | 0 by 30 June 2027 | Count of NWWEB01 and NWSQL01 still in production (ASM-11). | At `azure-r3` decommission. (source: SM-07, CS-06, CS-07) |

**ASSUMPTION (ASM-201):** the six-month period of SM-01 to SM-04 starts at the general-availability date of `dotnet-r3`, not at the 20-customer pilot. A pilot of 20 customers among about 1,150 cannot reach 35 %. With `dotnet-r3` in the second half of 2027, the first reading falls in 2028 (derived). (source: SM-01, BC section 8, CS-05)

**OPEN (OPN-05, owner Lena Varga):** what are "portal launch" and general availability (dates), and are SM-01 to SM-04 measured from the pilot or from general availability? (source: SM-01 to SM-04, BC section 8)

**OPEN (OPN-203, owner Lena Varga):** how are SM-02, SM-03 and SM-04 counted (call log, correction log, invoice-request log), and who records them? The business case gives baselines but not the counting method. (source: SM-02, SM-03, SM-04)

**OPEN (OPN-802, owner Lena Varga):** no story in either track cites SM-03 (order lines needing correction). Should a story be added in `dotnet-r3` to count corrected lines, or is SM-03 measured outside the product? OPN-203 separately asks how it is counted. Until it is answered, `dotnet-r3` provides measurement for SM-01 (the portal's figure), SM-02 (partly) and SM-04 (partly) only. (source: SM-03, traceability.md)

**OPEN (OPN-07, owner Ahmed Benali):** SM-07 baseline: do `NWFS01` and the SFTP host count as servers past end of support? (source: SM-07)

SM-04 depends on BR-07, which is only Should. The SM-02 target depends on BR-04 (Must), and BR-04 freshness conflicts with the nightly exchange (section 11). So the measures are read only when their features exist. (source: SM-02, SM-04, BR-04, BR-07, CS-10)

## 11. Key product decisions

| Decision | Statement | Status and owner | Source |
|---|---|---|---|
| BR-04 freshness | **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? No document promises real-time status, and none changes StockPilot (C-03). | Open. Lena Varga. | (source: BR-04, CS-10, C-03) |
| Customer identity | Customer sign-in is provider-neutral ("an identity managed outside the application"). No provider is named as chosen. One decision story in `track-dotnet` (enabler, Must, `dotnet-r2`) produces a decision record in `docs/architecture/`. If the OpenID Connect (OIDC) protocol is used, that is an assumption. Provider-specific configuration and the Azure side stay unplanned. Staff sign-in uses Microsoft Entra ID: code in `dotnet-r1`, Azure prerequisites in `azure-r1`. | Open (OPN-06, OPN-02, OPN-12, OPN-201). | (source: NFR-04, OQ-01, CS-04) |
| Invoices and e-mail ownership | Hosting, storage and connectivity go to `track-azure`; code goes to `track-dotnet` (table in section 6.1). | **ASSUMPTION (ASM-05)**, owner Ahmed Benali and Julien Moreau. | (source: CS-12, CS-14, BR-07, BR-09) |
| Release counts | Three releases per track (section 9). | **ASSUMPTION (ASM-09)**, owner Lena Varga, with the merge fallback in section 9. | (source: C-01, BC section 8) |
| Priorities | MoSCoW from the BC; NFR are Must in the release that first exposes them; enablers are Must when they gate a Must BR or C-01 (section 7.3). One rank per feature; rank order equals release order. | **ASSUMPTION (ASM-23)**, owner Lena Varga. | (source: BC section 3.1, ASM-23) |
| StockPilot contract | The file contract (`orders_<yyyymmdd>.csv` out, `shipments.csv` in, `;` delimiter, 02:00 run) does not change. The SQL that makes the files is redesigned for Azure. | Fixed by C-03; design open (OPN-18). | (source: C-03, CS-10, `database/003-stockpilot-exchange.sql`) |
| SQL target in Azure | Azure SQL Database or Managed Instance, by decision record. | **ASSUMPTION (ASM-21)**, owner Ahmed Benali. | (source: CS-07, `database/003-stockpilot-exchange.sql`) |
| Portal in the existing `Web` project | The portal is added to the `Web` project, not a new project. | **ASSUMPTION (ASM-16)**, owner Ahmed Benali. | (source: ES-13, C-05) |
| Nothing is deployed | IaC is validated locally and reviewed, not applied. | Fixed by ES-27. | (source: ES-27) |
| Publishing the backlog | The tool that receives the backlog and the participant prefix of tags are not chosen. **OPEN (OPN-09, owner Lena Varga):** which tool receives the published backlog (Azure DevOps, GitHub or Jira, ES-39) and which participant prefix applies (ES-28)? | Open. | (source: ES-28, ES-39) |

## 12. Minimum Viable Experiments (MVE)

One MVE per business area tests the assumption most likely to break it. Both are designed to be run on a desk or on a local machine. Nothing is deployed (ES-27). Both are "designed, not executed": no result is claimed. (source: ES-27)

**MVE-AZ-01 (BA-01, `track-azure`): see [mve-azure.md](mve-azure.md).** The hypothesis: Order Desk production plus one test environment can run on Azure platform services in France Central for at most EUR 1,500 per month while meeting NFR-01, NFR-06, private endpoints, Log Analytics, Application Insights, and StockPilot and invoice access. It tests the tension between C-04 and the standards ES-20 to ES-26. It also requires a desk estimate of the restore time of the order database against the 4-hour RTO (measure M9) and a check of the restore-point interval against the 1-hour RPO (measure M10). The PASS, MIXED and FAIL lines for M9 and M10 are in mve-azure.md, with the throughput and allowance labelled as assumptions there; a PASS needs both. They are a desk calculation on an assumed throughput, not a timed restore. (source: C-04, NFR-01, NFR-06, ES-25, ES-26, C-03, CS-08)

**MVE-NET-01 (BA-02, `track-dotnet`): see [mve-dotnet.md](mve-dotnet.md).** The hypothesis: the existing `Core` code can move to `net10.0` and serve a customer-scoped portal as the single source of truth without changing pricing behaviour or weakening any test assertion. It also requires a SQL-level scoping desk review (measure M11): a text review of every order-reading query in `SqlOrderDeskStore` and the `database/` scripts for a filter by customer, because the scoping tests run on an in-memory fake and cannot show a leak in the SQL itself. M11 is not run against SQL Server; the SQL-level filter on a real database stays an open item in mve-dotnet.md. The PASS line for M11 is in mve-dotnet.md, and a PASS needs all measures. **ASSUMPTION (ASM-12):** these are the riskiest assumptions; the choice was made by the author. Owner: Lena Varga. The customer-adoption test is an alternate (it needs customer access that is not confirmed, OPN-05). (source: C-05, CS-20, ES-18, BR-01)

**Rule.** An MVE outcome is an input to approving the release it rehearses and the release built on it. **ASSUMPTION (ASM-202):** MVE-AZ-01 informs `azure-r1`. MVE-NET-01 rehearses `dotnet-r1`: a PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. An MVE is a gate inside its own track and never a wait on another track. Owner: Lena Varga. (source: ES-27, ES-31, mve-dotnet.md, mve-azure.md)

## 13. Cross-track dependencies

No release waits for another track: every story is verifiable inside its own track with the stand-ins named in the story. Where running a release in production or a pilot needs a decision or change from the other track, it is an OPEN item and not an assumption. Two conditional dependencies apply:

* `azure-r3` production staff sign-in and the cutover build need OPN-02 and OPN-12 answered before `azure-r3` is approved (owner Ahmed Benali). Production sign-in with the real application uses the .NET change in US-NET-019 to US-NET-021 (`dotnet-r1`); it needs that release and the OPN-02 and OPN-12 answers before `azure-r3` is approved.
* The `dotnet-r2` pilot host is OPN-03 (owner Marc Dubois, Ahmed Benali). The `dotnet-r2` stories need no hosting to be built and verified; the answer sets the pilot date.

One change is proposed and is not a condition: the `azure-r2` time-handling change is OPN-505 and OPN-601, with US-NET-022 in `dotnet-r1` as the proposed carrier. `azure-r2` does not wait for it; it is verified with the UTC default of the Azure host.

Each release names a stand-in (a configuration value or a test double) in its own stories, so it can be built and checked inside its own track. (source: ES-31)

| OPN | Direction | Need | Owner | Releases touched |
|---|---|---|---|---|
| OPN-02 | `track-azure` and `track-dotnet` | Who owns CS-13 to CS-17 and Entra staff sign-in changes? Must `azure-r1` run the existing .NET Framework 4.8 build unmodified? Must be answered before `azure-r3` is approved. See ASM-901. | Ahmed Benali | `azure-r1`, `azure-r3`, `dotnet-r1` |
| OPN-03 | `track-dotnet` to `track-azure` | Where does the 20-customer portal pilot (`dotnet-r2`) run: on the on-premises `NWWEB01`, in the `azure-r1` test environment, or in `azure-r3` production? May the pilot depend on the Azure test environment, and what is the Azure cutover date inside Q2 2027? The `dotnet-r2` stories need no hosting to be built and verified; the answer sets the pilot date. | Marc Dubois, Ahmed Benali | `azure-r1`, `azure-r3`, `dotnet-r2` |
| OPN-04 | `track-dotnet` to `track-azure` (`azure-r2`, `azure-r3`); `track-dotnet` from `track-azure` (`dotnet-r3`) | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? | Ahmed Benali, Julien Moreau | `azure-r2`, `azure-r3`, `dotnet-r3` |
| OPN-06 | `track-azure` and `track-dotnet` | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) | `azure-r2`, `dotnet-r2`, `dotnet-r3` |
| OPN-11 | `track-dotnet` from `track-azure` | Should the Shipped e-mail (BR-09) use the existing relay or a new service? | Ahmed Benali | `dotnet-r3` |
| OPN-12 | `track-azure` from `track-dotnet` | Cross-track, `track-azure` from `track-dotnet`: which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. Must be answered before `azure-r3` is approved. | Ahmed Benali | `azure-r1`, `azure-r3`, `dotnet-r1` |
| OPN-14 | `track-azure` and `track-dotnet` | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). The scripts are in `database/003-stockpilot-exchange.sql`. | Ahmed Benali | `azure-r2`, `dotnet-r2` |
| OPN-16 | `track-dotnet` from `track-azure` | CS-12 says order confirmations go through the SMTP relay, but no code in `src/` sends mail. Which system sends them, and does BR-09 reuse it? | Ahmed Benali | `dotnet-r3` |
| OPN-18 | `track-azure` (Azure only, listed for information) | Hosting of the Antwerp-side SFTP and sync after the SQL host disappears (the sync is a Windows task on `NWSQL01` today), and the owner of the exact file contract. Warehouse contact: Pieter Janssens. | Ahmed Benali (with Pieter Janssens as warehouse contact) | `azure-r2` |
| OPN-19 | `track-dotnet` to `track-azure` (`azure-r2`); `track-dotnet` and `track-azure` (`dotnet-r3`) | The invoice-year rule (see ASM-20), and whether the finance system can write to Azure storage. | Julien Moreau | `azure-r2`, `dotnet-r3` |
| OPN-201 | `track-azure` from `track-dotnet` | Once OPN-06 is answered, which release carries the Azure side of customer identity? It is unplanned today. | Ahmed Benali | `azure-r3`, `dotnet-r2` |
| OPN-505 | `track-azure` to `track-dotnet` | If the target database stays in UTC, who changes the code that uses `DateTime.Now` and `GETDATE()` (a `track-dotnet` change), and in which release? See also OPN-601 (track-dotnet, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. | Ahmed Benali | `azure-r2` |
| OPN-506 | `track-azure` and `track-dotnet` (`azure-r1`); `track-azure` from `track-dotnet` (`dotnet-r1`) | What does the `.NET` build hand to the deploy pipeline (artefact name and format)? | Ahmed Benali | `azure-r1`, `dotnet-r1` |

That is 13 cross-track open items (derived), the same as backlog.md section 8. Two more items sit in the release tables but are business decisions, not cross-track items: OPN-01 (freshness of BR-04, listed in `dotnet-r2`) and OPN-05 (the meaning of "portal launch", listed in `dotnet-r3`), both owned by Lena Varga. Direction is read as the releases write it: "`track-X` to `track-Y`" and "`track-X` from `track-Y`" both mean that track X needs the answer that track Y holds; "and" means each track needs the other. No release waits for another release or another track; the two conditional dependencies are stated at the top of this section. (source: ES-31, BR-04, SM-01 to SM-04)

## 14. Non-functional approach

| NFR | Category | `track-azure` | `track-dotnet` | Test basis |
|---|---|---|---|---|
| NFR-01 | Reliability | Design in `azure-r1`; monitoring, availability checks and alerts; production hosting in `azure-r3`. | Draft order state must survive a restart (no in-process session, CS-16). | 99.5 %, Monday to Saturday 06:00 to 20:00 CET. (source: NFR-01, CS-16, CS-22) |
| NFR-02 | Performance | Hosting sized from CS-06 (CPU 18 % average, 55 % peak). | List and detail pages; response-time test. | **ASSUMPTION (ASM-10):** provisional load model: portal peak of 10 % of 1,150 active customers at once (about 115, derived) plus 60 internal peak users (CS-03) is about 175 at once (derived). A placeholder, not a source figure. **OPEN (OPN-08, owner Ahmed Benali):** real peak concurrency and request profile. **OPEN (OPN-17, owner Ahmed Benali):** the largest 24-month order list of one customer. (source: NFR-02, CS-03, CS-06, `Core/Data/SqlOrderDeskStore.cs`) |
| NFR-03 | Privacy and data residency | EU-only regions. | None beyond using the configured sources. | France Central primary; any secondary in the EU. (source: NFR-03, ES-20) |
| NFR-04 | Security | Entra prerequisites. | Staff and customer sign-in code. | Customer scoping verified inside `track-dotnet` with test doubles. (source: NFR-04, CS-04) |
| NFR-05 | Security | Key Vault, managed identity, private endpoint. | Options-pattern configuration, no secrets in files. | No secret in the repository. (source: NFR-05, ES-17, ES-25) |
| NFR-06 | Reliability | Backup design, restore test, secondary region in the EU if any. | None. | RPO 1 hour, RTO 4 hours; DR never tested today (CS-23). (source: NFR-06, CS-07, CS-23) |
| NFR-07 | Accessibility | None. | WCAG 2.2 AA checks in the definition of done. | WCAG 2.2 level AA. (source: NFR-07) |
| NFR-08 | Auditability | Backup and retention settings for 7 years. | Audit coverage in code and SQL. | Every order change: who, what, when, channel (ASM-15). (source: NFR-08, `database/001-schema.sql`) |

**ASSUMPTION (ASM-10)** and **ASSUMPTION (ASM-06)** apply as written above. The 25 minutes of allowed weekly downtime in NFR-01 is 0.5 % of 84 hours (derived). (source: NFR-01)

Time handling needs care in both tracks. The code uses `DateTime.Now`, the audit uses `GETUTCDATE()`, and price validity and the export file name use `GETDATE()`. Azure hosts default to UTC (not verified here), so around midnight CET the order date and price-agreement validity could shift by 1 to 2 hours. Pricing must not change (CS-20). This is a risk (section 15). (source: CS-20, `Core/Services/OrderService.cs`, `Core/Data/SqlOrderDeskStore.cs`, `database/003-stockpilot-exchange.sql`)

## 15. Risks

| # | Risk | Source | How this document handles it |
|---|---|---|---|
| 1 | The lease end is a hard date. One failed rehearsal could miss it. | C-01, CS-21 | Three Azure releases; cutover target 30 May 2027; fallbacks 13, 20 and 27 June 2027 (ASM-22). |
| 2 | Run cost: availability, recovery, private endpoints, two Log Analytics workspaces and two environments may not fit EUR 1,500 per month. Only `tst` and `prd` are allowed (ES-23). | C-04, ES-23, ES-25, ES-26, NFR-06 | MVE-AZ-01. **ASSUMPTION (ASM-07):** the availability, recovery, private-endpoint and observability set is affordable within C-04 (unvalidated). Owner: Ahmed Benali. **OPEN (OPN-15, owner Marc Dubois):** current annual cost of the data centre, Windows and SQL licences and ESU, to show a saving against C-04. |
| 3 | The StockPilot SQL does not run on Azure SQL Managed Instance (`xp_cmdshell`, file shares, `BULK INSERT` from local paths). BR-13 ("staff keep working") and C-03 ("StockPilot does not change") hold only if the file contract is kept. | C-03, BR-13, `database/003-stockpilot-exchange.sql` | EP-AZ-05; OPN-18; ASM-21. |
| 4 | The cutover (48 GB database, optionally 120 GB of invoices) may not fit the Sunday 06:00 to 12:00 window. | BR-13, CS-07, CS-08, CS-21 | **ASSUMPTION (ASM-08):** the cutover fits the Sunday window. Owner: Ahmed Benali. Rehearsal in `azure-r2`. |
| 5 | BR-04 says "always up to date", but Picking and Shipped change once a night, and StockPilot must not change. | BR-04, CS-10, C-03 | ASM-01, OPN-01. |
| 6 | The pilot (Q2 2027) falls in the migration quarter, and the lease ends 30 June 2027. | BC section 8, C-01 | OPN-03; ASM-22. |
| 7 | Today no customer scoping exists. | BR-01, `Web/Controllers/OrdersController.cs` | Scoping is on the server (EP-NET-07); MVE-NET-01. |
| 8 | The identity provider is undecided (OQ-01). | OQ-01, NFR-04 | Provider-neutral stories; OPN-06. |
| 9 | Audit gaps in the current system (NFR-08). | NFR-08, `database/003-stockpilot-exchange.sql` | ASM-15; OPN-14. |
| 10 | Time zone drift after the move changes price validity. | CS-20, `Core/Services/OrderService.cs` | A story in each track (section 14). |
| 11 | Disaster recovery has never been tested; backups were restored manually twice in five years. | CS-23, NFR-06 | EP-AZ-09 restore test in `azure-r2`. |
| 12 | The team has limited container experience. | C-06, ES-21 | Platform services only; no Kubernetes. |
| 13 | No measure can be read before 2028 unless "launch" is defined. | SM-01 to SM-04, BC section 8 | ASM-201; OPN-05. |
| 14 | The business case is approved for discovery only. | BC header | **OPEN (OPN-202, owner Marc Dubois):** when does the business case move from "Approved for discovery" to approved for build, and by when must that happen so that `azure-r1` can start in Q1 2027 (ASM-19)? |

## 16. Assumptions table

Owner can confirm each one. Items numbered 201 to 203 are new in this document; the others come from the research artifact and the companion files and keep their meaning. (source: ES-03)

| ID | Assumption | Owner |
|---|---|---|
| ASM-01 | **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | Lena Varga |
| ASM-02 | Code changes go to `track-dotnet`; hosting, data, network and IaC go to `track-azure`; shared needs are split per ES-30. | Ahmed Benali |
| ASM-04 | Staff Entra sign-in is a `track-dotnet` story; the Azure-side prerequisites are `track-azure` stories. | Ahmed Benali |
| ASM-05 | `track-azure` owns invoice and SMTP connectivity and storage; `track-dotnet` owns code. | Ahmed Benali, Julien Moreau |
| ASM-06 | NFR-01, NFR-03, NFR-05 and NFR-06 also apply to the portal; cost for both is tracked under `track-azure`. | Marc Dubois |
| ASM-07 | The availability, recovery, private-endpoint and observability set is affordable within C-04 (unvalidated; MVE-AZ-01). | Ahmed Benali |
| ASM-08 | Cutover (48 GB database, optional 120 GB share) fits the Sunday 06:00 to 12:00 window. | Ahmed Benali |
| ASM-09 | Release split: three per track; the intake's pilot at `dotnet-r1` is replaced by pilot at `dotnet-r2`; general availability at `dotnet-r3`; dates to be confirmed. | Lena Varga |
| ASM-10 | Provisional load model: portal peak of about 10 % of 1,150 active customers at once (about 115) plus the 60 internal peak users (CS-03), about 175 at once. A placeholder, not a source figure. | Ahmed Benali |
| ASM-11 | Only NWWEB01 and NWSQL01 count for SM-07 (baseline 2). | Ahmed Benali |
| ASM-12 | The "riskiest assumptions" chosen for the MVEs are chosen by the authors; desk and local tests only. | Lena Varga |
| ASM-14 | Git tags `product/<track>-r<n>` are written as "pending approval"; none is created (the folder is not a Git repository). | Lena Varga |
| ASM-15 | NFR-08 "channel" means the channel of the change source (Portal, staff channel or StockPilot) on every status change, not only at creation. | Lena Varga |
| ASM-16 | The portal lives inside the existing `Web` project (ES-13); a new project only with a decision record. | Ahmed Benali |
| ASM-17 | Portal statuses for customers use the existing six statuses unchanged. | Lena Varga |
| ASM-18 | French and English ship with the first portal release; Dutch is unplanned until OQ-02 is answered. | Lena Varga, Sofie Peeters |
| ASM-19 | Release dates are indicative. | Marc Dubois, Lena Varga |
| ASM-20 | The folder year in `\\NWFS01\invoices\{year}` is the invoice year; the code uses the order year. | Julien Moreau |
| ASM-21 | The Azure SQL target (Database or Managed Instance) is chosen by a decision record in `docs/architecture/`; compatibility is not proven in the sources. | Ahmed Benali |
| ASM-22 | The cutover target is no later than the 30 May 2027 Sunday window, leaving 13, 20 and 27 June 2027 as fallbacks. | Marc Dubois, Ahmed Benali |
| ASM-23 | NFR are Must in the release that first exposes them (the business case gives NFR no priority). | Lena Varga |
| ASM-24 | P-01 implies that the remaining 38 % of orders (not phone or e-mail) arrive by the PDF form (the three channels sum to 100 %). | Lena Varga |
| ASM-201 | The six-month period of SM-01 to SM-04 starts at the general-availability date of `dotnet-r3`, not at the pilot. SM-04 is read only once BR-07 ships in `dotnet-r3`. | Lena Varga |
| ASM-202 | An MVE outcome is an input to approving the release it rehearses and the release built on it. MVE-AZ-01 informs `azure-r1`. MVE-NET-01 rehearses `dotnet-r1`: a PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. An MVE is a gate inside its own track and never a wait on another track. | Lena Varga |
| ASM-901 | Windows authentication against the on-premises Active Directory domain `NORTHWIND` (CS-04) may not work from an Azure platform-service host without further setup, for example a change of sign-in. This is not verified. | Ahmed Benali |

## 17. OPEN table

Each question has the person who can answer it. Items numbered 201 to 203 are new in this document. OPN-503, OPN-505, OPN-506, OPN-601, OPN-701 and OPN-802 are defined in the backlog, release and traceability files and repeated here with the same wording. The wording of the other reused items follows backlog.md section 10. (source: ES-04)

| ID | Open question | Owner |
|---|---|---|
| OPN-01 | **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | Lena Varga |
| OPN-02 | Who owns CS-13 to CS-17 and Entra staff sign-in changes? Must `azure-r1` run the existing .NET Framework 4.8 build unmodified? Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-03 | Where does the 20-customer portal pilot (`dotnet-r2`) run: on the on-premises `NWWEB01`, in the `azure-r1` test environment, or in `azure-r3` production? May the pilot depend on the Azure test environment, and what is the Azure cutover date inside Q2 2027? The `dotnet-r2` stories need no hosting to be built and verified; the answer sets the pilot date. | Marc Dubois, Ahmed Benali |
| OPN-04 | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? | Ahmed Benali, Julien Moreau |
| OPN-05 | What are "portal launch" and general availability (dates)? Are SM-01 to SM-04 measured from the pilot or from general availability? | Lena Varga |
| OPN-06 | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) |
| OPN-07 | SM-07 baseline: do `NWFS01` and the SFTP host count as servers past end of support? | Ahmed Benali |
| OPN-08 | Real peak concurrency and request profile for the portal (NFR-01 and NFR-02 tests). | Ahmed Benali |
| OPN-09 | Which tool receives the published backlog (Azure DevOps, GitHub or Jira, ES-39) and which participant prefix applies (ES-28)? | Lena Varga |
| OPN-10 | Where does the user-to-company mapping live without a second order database (C-05): Order Desk database tables or the identity provider? | Ahmed Benali |
| OPN-11 | Should the Shipped e-mail (BR-09) use the existing relay or a new service? | Ahmed Benali |
| OPN-12 | Cross-track, `track-azure` from `track-dotnet`: which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-14 | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). | Ahmed Benali |
| OPN-15 | Current annual cost of the data centre, Windows and SQL licences and ESU, to show a saving against C-04. | Marc Dubois |
| OPN-16 | CS-12 says order confirmations go through the SMTP relay, but no code in `src/` sends mail. Which system sends them, and does BR-09 reuse it? | Ahmed Benali |
| OPN-17 | What is the largest 24-month order list of one customer (rows per customer), so paging and the NFR-02 test can be sized? | Ahmed Benali |
| OPN-18 | Hosting of the Antwerp-side SFTP and sync after the SQL host disappears (the sync is a Windows task on `NWSQL01` today), and the owner of the exact file contract. | Ahmed Benali (with Pieter Janssens as warehouse contact) |
| OPN-19 | The invoice-year rule (see ASM-20), and whether the finance system can write to Azure storage. | Julien Moreau |
| OPN-201 | Once OPN-06 is answered, which release carries the Azure side of customer identity? It is unplanned today. | Ahmed Benali |
| OPN-202 | When does the business case move from "Approved for discovery" to approved for build, and by when must that happen so `azure-r1` can start in Q1 2027? | Marc Dubois |
| OPN-203 | How are SM-02, SM-03 and SM-04 counted (call log, correction log, invoice-request log), and who records them? The business case gives baselines but no counting method. | Lena Varga |
| OPN-503 | Is a secondary EU region needed to meet RTO 4 hours, or are in-region redundancy and backup enough? | Ahmed Benali |
| OPN-505 | If the target database stays in UTC, who changes the code that uses `DateTime.Now` and `GETDATE()` (a `track-dotnet` change), and in which release? See also OPN-601 (track-dotnet, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. | Ahmed Benali |
| OPN-506 | What does the `.NET` build hand to the deploy pipeline (artefact name and format)? | Ahmed Benali |
| OPN-601 | Does the price-agreement validity check (the database function `GETDATE()` in `SqlOrderDeskStore`) stay on database time, or does the application supply "today", and who changes it? Pricing results must not change (CS-20). See also OPN-505 (track-azure, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. | Ahmed Benali |
| OPN-701 | OPN-505 and OPN-601 ask the same question and now cross-refer; should they be merged into one item with one owner? | Ahmed Benali |
| OPN-802 | No story cites SM-03 (order lines needing correction). Should a story be added in `dotnet-r3` to count corrected lines, or is SM-03 measured outside the product? OPN-203 separately asks how it is counted. | Lena Varga |

The business-case open questions OQ-01, OQ-02 and OQ-03 are answered through OPN-06. (source: BC section 7)

## 18. Pointers to related documents

| Document | Path |
|---|---|
| Business requirements document (BRD) | [business-requirements.md](business-requirements.md) |
| Backlog: conventions, ranked epic index, pairings | [backlog.md](backlog.md) |
| Azure backlog (epics, features, stories) | [backlog-azure.md](backlog-azure.md) |
| .NET backlog (epics, features, stories) | [backlog-dotnet.md](backlog-dotnet.md) |
| Azure MVE (MVE-AZ-01) | [mve-azure.md](mve-azure.md) |
| .NET MVE (MVE-NET-01) | [mve-dotnet.md](mve-dotnet.md) |
| Traceability table (BR and NFR to stories) | [traceability.md](traceability.md) |
| Release files (Git-tag status is recorded only here) | [azure-r1](releases/azure-r1.md), [azure-r2](releases/azure-r2.md), [azure-r3](releases/azure-r3.md), [dotnet-r1](releases/dotnet-r1.md), [dotnet-r2](releases/dotnet-r2.md), [dotnet-r3](releases/dotnet-r3.md) |
| Index and master register of assumptions and open items | [README.md](README.md) |

(source: ES-07, ES-31)

## 19. Glossary

| Term | Meaning |
|---|---|
| ASM, OPN | Assumption and open item, each with an owner (section 1). |
| AVM | Azure Verified Modules: ready-made, reviewed building blocks for Bicep. |
| BA | Business area: BA-01, BA-02 (in scope) and BA-03 (out of scope). |
| BC | The business case, `knowledge-docs/business-case.md`. |
| BR, NFR, C, SM, P, OQ | Business requirement, non-functional requirement, constraint, success measure, problem and open question in the business case. |
| BRD | Business requirements document. |
| CET | Central European Time. |
| CI | Continuous integration: an automatic build and test run. |
| CS, ES | Fact about today's system; engineering standard. |
| EU | European Union. |
| Enabler | Technical work that makes a feature possible. It has no business requirement of its own. |
| Entra ID | Microsoft Entra ID, Microsoft's sign-in service for staff accounts. |
| ESU | Extended Security Updates: paid security patches for products past end of support. |
| IaC | Infrastructure as code: Azure resources described in files (here Bicep). |
| MoSCoW | Priority scale: Must, Should, Could, Won't. |
| MVE | Minimum Viable Experiment: the cheapest test of the riskiest assumption. |
| OIDC | OpenID Connect: a standard sign-in protocol. |
| PaaS | Platform as a service: Azure runs the servers, so a small team does not. |
| `prd`, `tst` | The production and test environments (the only two, ES-23). |
| RPO, RTO | Recovery point objective (data lost at most) and recovery time objective (time to recover at most). |
| SFTP | Secure File Transfer Protocol. Used for the StockPilot file exchange. |
| StockPilot | The warehouse management system in Antwerp, which stays on premises until at least 2028 (C-03). |
| VPN | Virtual private network, here the link between sites and Azure. |
| WCAG | Web Content Accessibility Guidelines (version 2.2, level AA). |
