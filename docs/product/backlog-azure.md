# Backlog: Azure track (`track-azure`, BA-01 Platform and data-centre exit)

> **Draft for review — not approved. Business case status: Approved for discovery. Not yet approved for build.**
> Nothing described here has been built, deployed, committed or tagged. (source: ES-27, ES-31)

## 1. Document control and how to read

| Field | Value |
|---|---|
| Title | Backlog for the Azure track: epics, features and stories for BA-01 "Platform and data-centre exit" |
| Version | 0.1 draft |
| Date | 2026-11-25 |
| Owner | Lena Varga, Head of Customer Operations (product owner). The author of this draft is the dispatched Functional Planner agent. |
| Status | Draft for review — not approved. Business case (BC) status: Approved for discovery. Not yet approved for build. |
| Scope | Business area BA-01 (`track-azure`) only: BR-13, NFR-01, NFR-03, NFR-05, NFR-06, C-01 to C-04, C-06, SM-07, plus the Azure halves of NFR-04 and NFR-08 and of the needs that span both tracks. BA-02 is in [backlog-dotnet.md](./backlog-dotnet.md). BA-03 is out of scope. |
| Sources read | `knowledge-docs/business-case.md` (BC), `current-state.md` (CS), `engineering-standards.md` (ES), `src/`, `database/`, the research artifact, the intake review, the delivery plan, [product-requirements.md](./product-requirements.md) and [mve-azure.md](./mve-azure.md). |
| Companion documents | Conventions and ranked index of both tracks: [backlog.md](./backlog.md). Product requirements: [product-requirements.md](./product-requirements.md). Experiment: [mve-azure.md](./mve-azure.md). Traceability: [traceability.md](./traceability.md). Other track: [backlog-dotnet.md](./backlog-dotnet.md). Release files: [azure-r1](./releases/azure-r1.md), [azure-r2](./releases/azure-r2.md), [azure-r3](./releases/azure-r3.md). |
| Revision history | Version 0.1 draft, 2026-11-25: first draft of the Azure backlog. Aligned the assumption and open-item tables with the master register, clarified the MVE gate wording, and corrected stories after review. Corrected figures and release dependency wording after independent review. |

**Conventions.** The ID scheme, tag rules, MoSCoW (Must, Should, Could, Won't) and rank rules, the item block and the story rules are held in [backlog.md](./backlog.md). This file applies them. In short: (source: ES-30, ES-31, ES-39)

* Every epic, feature and story carries exactly one track tag, `track-azure`. A planned feature and each of its stories also carry exactly one release tag (`azure-r1`, `azure-r2` or `azure-r3`). Epics are containers: they carry the track tag only and list the releases their features land in. Items not yet planned carry only the track tag.
* The tag line is written `Tags: nw-workshop, track-azure, azure-r1`. The participant prefix of ES-28 is **OPEN (OPN-09, owner Lena Varga):** which tool receives the published backlog (Azure DevOps, GitHub or Jira) and which participant prefix applies. (source: ES-28, ES-39)
* `Type: Enabler` is work that other work needs (landing zone, connectivity, identity, observability). `Type: Feature` is work that delivers a business requirement (database migration, StockPilot exchange, cutover). (source: ES-29)
* **Rank** is one whole number per feature, 1 first, unique in this track. Rank order equals release order: every `azure-r1` feature ranks before every `azure-r2` feature, then `azure-r3`, then unplanned. A story inherits the Rank of its feature. A story's MoSCoW is its own and is never higher than its feature's (ASM-701). Stories are listed in build order. Epic MoSCoW is the highest of its features. Epic rank is the best (lowest) rank of its features. (source: ES-31)
* A story from another track is never needed to finish an Azure story. Where one need spans both tracks, this file holds the Azure half and names the other half as "Paired story (other track)". The acceptance criteria of each half can be checked inside its own track with a stand-in value or a test double that the criterion names. (source: ES-30, ES-31)
* Nothing is deployed from this workshop (ES-27). A story that creates infrastructure as code (IaC) is accepted when the Bicep code is validated locally with `az bicep build` (and `az bicep build-params` for `.bicepparam` files) and reviewed. It is not applied. (source: ES-22, ES-27)
* Azure facts every story relies on: primary region France Central and any secondary region in the European Union (EU) (ES-20, NFR-03); platform services (PaaS) and no Kubernetes (ES-21, C-06); IaC in Bicep with Azure Verified Modules (AVM), one `main.bicep` and one `.bicepparam` file per environment (ES-22); naming `<resource-abbreviation>-nw-<workload>-<environment>-<region>`, for example `app-nw-orderdesk-prd-frc`, with environments `tst` and `prd` only (ES-23); tags `workload`, `environment`, `owner`, `costCenter` on every resource (ES-24); data services reached through private endpoints and applications using managed identities, never passwords (ES-25); one Log Analytics workspace per environment and Application Insights for applications (ES-26). (source: ES-20 to ES-27)

**ASSUMPTION (ASM-504):** this workshop deploys nothing, so a story whose full proof would need a running Azure resource is accepted at design level. The artefact (Bicep code, runbook, test script, decision record) is reviewed and validated locally, and the criterion names the test double or stand-in value. Running it in a real `tst` environment is a later, human-gated step. Owner: Lena Varga. (source: ES-27)

**ASSUMPTION (ASM-508):** an enabler story that directly realises a non-functional requirement lists that NFR in its `Source:` line (ES-06 needs the mapping). An enabler that realises no BR or NFR shows `BR/NFR: none` and cites CS, ES or C items (ASM-13). Owner: Lena Varga. (source: ES-06, ES-29)

**ASSUMPTION (ASM-513):** resource abbreviations other than `app` (given in ES-23), such as `rg`, `vnet`, `kv`, `log`, `appi`, follow the abbreviation list published by Microsoft, and platform naming limits (for example, a storage account name has only lowercase letters and digits and 3 to 24 characters) apply. Both are platform knowledge that is not in the sources. Owner: Ahmed Benali. (source: ES-23)

Dates are indicative (ASM-19). Release status is "planned, not approved". The Git-tag note is in each release file. (source: ES-31, ASM-14)

## 2. Pairing table (needs that span both tracks)

Nine needs span both tracks. Each has an Azure half in this file and a paired half in [backlog-dotnet.md](./backlog-dotnet.md). The pairing key lets the .NET author and the reviewer find the other half. The split is an assumption (ASM-02, ASM-04, ASM-05; owner Ahmed Benali, and Julien Moreau for invoices and e-mail). The link is recorded as an OPEN item, not as a condition: neither half needs the other to be finished. (source: ES-30, ES-31)

| Key | Need | Azure story IDs (this file) | Paired story (other track): expected `.NET` need | OPEN item that records the link |
|---|---|---|---|---|
| PAIR-01 | Staff and customer sign-in (NFR-04) | US-AZ-016, US-AZ-017, US-AZ-054, US-AZ-069 (unplanned) | Replace Windows authentication with Microsoft Entra ID for staff (EP-NET-06); customer sign-in and company scoping (EP-NET-07) | OPN-02, OPN-12 (staff); OPN-06, OPN-201 (customer) |
| PAIR-02 | Secrets and database access (NFR-05, CS-13) | US-AZ-014, US-AZ-052, US-AZ-053 | Options-pattern configuration and token-based database connection (EP-NET-02) | OPN-02 |
| PAIR-03 | Logging (CS-15, ES-26) | US-AZ-018, US-AZ-019, US-AZ-055 | `ILogger<T>` logging code in place of the Windows Event Log (EP-NET-03) | OPN-02 |
| PAIR-04 | Invoice PDFs (CS-14, BR-07) | US-AZ-040, US-AZ-041, US-AZ-042, US-AZ-043 | Read invoices through a configured source and the download action (EP-NET-10) | OPN-04, OPN-19 |
| PAIR-05 | E-mail (CS-12, BR-09) | US-AZ-070 (unplanned) | Send an e-mail on Shipped (EP-NET-13) | OPN-04, OPN-11, OPN-16 |
| PAIR-06 | Build versus deploy (CS-19) | US-AZ-024, US-AZ-025 | Continuous-integration build and test (EP-NET-05) | OPN-506 |
| PAIR-07 | Draft and session state (CS-16) | US-AZ-012 | Replace the in-process session for the draft order (EP-NET-04) | OPN-02 |
| PAIR-08 | Audit retention (NFR-08) | US-AZ-046, US-AZ-058 | Audit coverage in code and SQL (EP-NET-14) | OPN-14 |
| PAIR-09 | StockPilot SQL (CS-10) | US-AZ-034 to US-AZ-039, US-AZ-063 | None unless Order Desk logic changes; the audit-gap fix has no owner yet | OPN-14, OPN-18 |

(source: ES-30, CS-10, CS-12, CS-13, CS-14, CS-15, CS-16, CS-19, NFR-04, NFR-05, NFR-08, BR-07, BR-09)

## 3. Ranked epic list

Order: best feature rank first. The epic spine is fixed. Epics carry the track tag only; the releases are those of their features. (source: ES-30, ES-31)

| Rank | Epic | Title | Type | MoSCoW | Features | Releases of its features |
|---|---|---|---|---|---|---|
| 1 | EP-AZ-01 | Landing zone and governance | Enabler | Must | FT-AZ-01, FT-AZ-02, FT-AZ-03 | `azure-r1` |
| 4 | EP-AZ-02 | Hybrid connectivity to Lyon and Antwerp | Enabler | Must | FT-AZ-04, FT-AZ-17, FT-AZ-26 | `azure-r1` (`tst`), `azure-r3` (`prd`), unplanned (outbound e-mail) |
| 5 | EP-AZ-03 | Application hosting | Enabler | Must | FT-AZ-05, FT-AZ-18 | `azure-r1` (`tst`), `azure-r3` (`prd`) |
| 6 | EP-AZ-07 | Identity, secrets and access | Enabler | Must | FT-AZ-06, FT-AZ-07, FT-AZ-19, FT-AZ-25 | `azure-r1` (`tst` and staff sign-in prerequisites), `azure-r3` (`prd`), unplanned (customer identity) |
| 8 | EP-AZ-08 | Observability and operations | Enabler | Must | FT-AZ-08, FT-AZ-20 | `azure-r1` (`tst`), `azure-r3` (`prd`) |
| 9 | EP-AZ-10 | Cost control | Enabler | Must | FT-AZ-09, FT-AZ-22 | `azure-r1` (cost model), `azure-r3` (budgets and alerts) |
| 10 | EP-AZ-11 | Deployment pipeline (design) | Enabler | Should | FT-AZ-10 | `azure-r1` |
| 11 | EP-AZ-04 | Database migration | Feature | Must | FT-AZ-11, FT-AZ-12 | `azure-r2` |
| 13 | EP-AZ-05 | StockPilot exchange in Azure | Feature | Must | FT-AZ-13, FT-AZ-14 | `azure-r2` |
| 15 | EP-AZ-06 | Invoice storage and access | Enabler | Must | FT-AZ-15 | `azure-r2` |
| 16 | EP-AZ-09 | Backup, recovery and disaster recovery | Enabler | Must | FT-AZ-16, FT-AZ-21, FT-AZ-27 | `azure-r2` (design, restore test, retention check), `azure-r3` (`prd`), unplanned (secondary region, conditional) |
| 23 | EP-AZ-12 | Cutover and decommission | Feature | Must | FT-AZ-23, FT-AZ-24 | `azure-r3` |

Feature index in rank order (1 = first):

| Rank | Feature | Title | Epic | Type | MoSCoW | Release |
|---|---|---|---|---|---|---|
| 1 | FT-AZ-01 | Subscription layout, region and EU-only guard | EP-AZ-01 | Enabler | Must | `azure-r1` |
| 2 | FT-AZ-02 | Naming and tagging standard as code | EP-AZ-01 | Enabler | Must | `azure-r1` |
| 3 | FT-AZ-03 | Bicep skeleton with AVM and local validation | EP-AZ-01 | Enabler | Must | `azure-r1` |
| 4 | FT-AZ-04 | Test-environment network, private DNS and links to Lyon and Antwerp | EP-AZ-02 | Enabler | Must | `azure-r1` |
| 5 | FT-AZ-05 | Test-environment web hosting | EP-AZ-03 | Enabler | Must | `azure-r1` |
| 6 | FT-AZ-06 | Secrets store and managed identity for `tst` | EP-AZ-07 | Enabler | Must | `azure-r1` |
| 7 | FT-AZ-07 | Staff sign-in prerequisites | EP-AZ-07 | Enabler | Must | `azure-r1` |
| 8 | FT-AZ-08 | Monitoring and availability alerts for `tst` | EP-AZ-08 | Enabler | Must | `azure-r1` |
| 9 | FT-AZ-09 | Cost model and C-04 evidence | EP-AZ-10 | Enabler | Must | `azure-r1` |
| 10 | FT-AZ-10 | Deployment pipeline design | EP-AZ-11 | Enabler | Should | `azure-r1` |
| 11 | FT-AZ-11 | Database assessment, target decision and `tst` database | EP-AZ-04 | Feature | Must | `azure-r2` |
| 12 | FT-AZ-12 | Migration method, checks and Sunday-window runbook | EP-AZ-04 | Feature | Must | `azure-r2` |
| 13 | FT-AZ-13 | StockPilot export in Azure | EP-AZ-05 | Feature | Must | `azure-r2` |
| 14 | FT-AZ-14 | StockPilot import, Antwerp transfer and failure alerts | EP-AZ-05 | Feature | Must | `azure-r2` |
| 15 | FT-AZ-15 | Invoice storage and access | EP-AZ-06 | Enabler | Must | `azure-r2` |
| 16 | FT-AZ-16 | Backup and recovery design, restore test and retention check | EP-AZ-09 | Enabler | Must | `azure-r2` |
| 17 | FT-AZ-17 | Production network and connectivity | EP-AZ-02 | Enabler | Must | `azure-r3` |
| 18 | FT-AZ-18 | Production web hosting | EP-AZ-03 | Enabler | Must | `azure-r3` |
| 19 | FT-AZ-19 | Production secrets, database identity and staff sign-in | EP-AZ-07 | Enabler | Must | `azure-r3` |
| 20 | FT-AZ-20 | Production monitoring and availability alerts | EP-AZ-08 | Enabler | Must | `azure-r3` |
| 21 | FT-AZ-21 | Production backup and recovery | EP-AZ-09 | Enabler | Must | `azure-r3` |
| 22 | FT-AZ-22 | Budgets and cost alerts | EP-AZ-10 | Enabler | Should | `azure-r3` |
| 23 | FT-AZ-23 | Production cutover | EP-AZ-12 | Feature | Must | `azure-r3` |
| 24 | FT-AZ-24 | Decommission and exit from Lyon | EP-AZ-12 | Feature | Must | `azure-r3` |
| 25 | FT-AZ-25 | Azure side of customer identity | EP-AZ-07 | Enabler | Must | unplanned |
| 26 | FT-AZ-26 | Outbound e-mail path from Azure | EP-AZ-02 | Enabler | Could | unplanned |
| 27 | FT-AZ-27 | Secondary-region copy (conditional) | EP-AZ-09 | Enabler | Should | unplanned |

(source: ES-30, ES-31, C-01, BC section 3.1)

## 4. Epics, features and stories

### EP-AZ-01 — Landing zone and governance

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Must  
Rank: 1 (best feature rank, FT-AZ-01)  
Parent: none  
Source: BR/NFR: NFR-03 (EU data); C-01, C-06, ES-20, ES-21, ES-22, ES-23, ES-24, ES-27, CS-09  
Release: features land in `azure-r1` (an epic carries the track tag only)  

The base every other Azure item builds on: where resources live, what they are called, how they are tagged and how the Bicep code is laid out and checked. It is all in `azure-r1`. (source: C-01, ES-20, ES-22, ES-23, ES-24, ES-27)

#### FT-AZ-01 — Subscription layout, region and EU-only guard

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 1  
Parent: EP-AZ-01  
Source: BR/NFR: NFR-03; C-01, ES-20, ES-23, ES-27  
Release: azure-r1  

##### US-AZ-001 — Define the subscription and resource-group layout for `tst` and `prd`

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 1 (from FT-AZ-01)  
Parent: FT-AZ-01  
Source: BR/NFR: NFR-03; ES-20, ES-23, ES-27, C-01  
Release: azure-r1  

As an Azure platform engineer, I want one written and coded layout of resource groups for the two environments `tst` and `prd` in France Central, so that every later resource has a place and a name and cost can be read per environment. (source: ES-20, ES-23, C-04)

Acceptance criteria:

* AC1. Given the environments `tst` and `prd` and the region France Central (abbreviation `frc`), when the layout is written as Bicep scope parameters, then each environment has its own resource groups named by the ES-23 pattern (for example `rg-nw-orderdesk-prd-frc`) and every resource group is in France Central. (source: ES-20, ES-23)
* AC2. Given a request for a third environment such as `dev` or `load`, when the parameter is reviewed, then the declared allowed list holds only `tst` and `prd` and a review check fails the change, because ES-23 allows no other environment. (source: ES-23)
* AC3. Given the layout is written, when the module is built with `az bicep build`, then it compiles with zero errors and is reviewed but not applied. (source: ES-22, ES-27)

##### US-AZ-002 — Allow only EU regions for every resource

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 1 (from FT-AZ-01)  
Parent: FT-AZ-01  
Source: BR/NFR: NFR-03; ES-20  
Release: azure-r1  

As the IT Manager, I want a policy that allows only France Central and, later, named EU regions, so that customer and order data cannot be placed outside the EU by mistake. (source: NFR-03, ES-20)

Acceptance criteria:

* AC1. Given the policy parameter `allowedLocations`, when the policy assignment is written in Bicep, then the list holds only `francecentral` for now, and a secondary EU region is added only after the secondary-region question is answered (OPN-503). `az bicep build` compiles it with zero errors. (source: NFR-03, ES-20, ES-27)
* AC2. Given a template or parameter file in the repository with a location outside the EU (stand-in test file with `eastus`), when the review checklist item "every location is in the allowed list" is run, then it fails and names the file. (source: NFR-03)
* AC3. Given the policy is only validated and not applied, when the story is reviewed, then the review note says that no Azure Policy was assigned. (source: ES-27)

#### FT-AZ-02 — Naming and tagging standard as code

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 2  
Parent: EP-AZ-01  
Source: BR/NFR: none; ES-23, ES-24, C-04  
Release: azure-r1  

##### US-AZ-003 — Provide one naming module for all resource names

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 2 (from FT-AZ-02)  
Parent: FT-AZ-02  
Source: BR/NFR: none; ES-23  
Release: azure-r1  

As an Azure platform engineer, I want a Bicep module that builds every resource name as `<resource-abbreviation>-nw-<workload>-<environment>-<region>`, so that names are the same in every file and a reviewer can check them at a glance. (source: ES-23)

Acceptance criteria:

* AC1. Given abbreviation `app`, workload `orderdesk`, environment `prd` and region `frc`, when the module is evaluated, then the name is `app-nw-orderdesk-prd-frc`. (source: ES-23)
* AC2. Given environment `dev`, when the module is called, then it is rejected, because only `tst` and `prd` exist. (source: ES-23)
* AC3. Given a resource type whose names cannot contain hyphens or are limited in length (a storage account is the known case), when the module is called for it, then a documented exception rule builds a compliant name from the same parts (for example `stnworderdeskprdfrc`) and the exception is listed in the module's README. (source: ES-23, ASM-513)

##### US-AZ-004 — Put the four mandatory tags on every resource

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 2 (from FT-AZ-02)  
Parent: FT-AZ-02  
Source: BR/NFR: none; ES-24, C-04  
Release: azure-r1  

As the IT Manager, I want every resource to carry the tags `workload`, `environment`, `owner` and `costCenter`, so that cost can be read per workload and environment and every resource has a named owner. (source: ES-24, C-04)

Acceptance criteria:

* AC1. Given a shared `tags` parameter object with the four required keys, when any module in the skeleton is built, then it passes `tags` to its resource and the `environment` value equals `tst` or `prd`. (source: ES-24)
* AC2. Given a parameter file that omits `costCenter`, when `az bicep build-params` runs, then the build reports an error, because the parameter is declared as a required key. (source: ES-24)
* AC3. Given the `owner` and `costCenter` values are not in the sources, when the parameter files are written, then they hold stand-in values marked `TBD` and the story's review note points to OPN-502. (source: ES-24, ES-03)

#### FT-AZ-03 — Bicep skeleton with AVM and local validation

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 3  
Parent: EP-AZ-01  
Source: BR/NFR: none; ES-21, ES-22, ES-27, C-06  
Release: azure-r1  

##### US-AZ-005 — Create one `main.bicep` and one `.bicepparam` file per environment

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 3 (from FT-AZ-03)  
Parent: FT-AZ-03  
Source: BR/NFR: none; ES-10, ES-22, ES-27  
Release: azure-r1  

As an Azure platform engineer, I want an entry file `main.bicep` and a parameter file `main.bicepparam` for `tst` and for `prd`, with shared modules from Azure Verified Modules (AVM) where one exists, so that the two environments are built from the same code and differ only in parameters. (source: ES-22)

Proposed layout under `infra/` (ES-10): `infra/tst/main.bicep`, `infra/tst/main.bicepparam`, `infra/prd/main.bicep`, `infra/prd/main.bicepparam`, and `infra/modules/` for shared modules. The layout is a proposal; the reviewer may change it. (source: ES-10, ES-22)

Acceptance criteria:

* AC1. Given the layout above, when both entry files are built with `az bicep build` and both parameter files with `az bicep build-params`, then all four builds finish with zero errors and nothing is applied. (source: ES-22, ES-27)
* AC2. Given a resource type for which an AVM module exists, when it is used, then it comes from AVM. Given a resource type with no AVM module, when it is used, then it is listed with its reason in an exceptions table in `infra/README.md`, and is not written by hand without a note. (source: ES-22)
* AC3. Given the `tst` and `prd` parameter files, when they are compared, then they differ only in values such as environment, names, sizes and addresses, not in structure. (source: ES-22)

**ASSUMPTION (ASM-307):** `az bicep build` only compiles. Fetching published modules (for example AVM) from a public registry is a read, not a deployment, and is acceptable under ES-27. If the owner disagrees, plain resource declarations are used. Owner: Ahmed Benali. (source: ES-22, ES-27)

##### US-AZ-006 — Validate the infrastructure code locally and keep review evidence

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 3 (from FT-AZ-03)  
Parent: FT-AZ-03  
Source: BR/NFR: none; ES-21, ES-27, C-06, NFR-05  
Release: azure-r1  

As the IT Manager, I want a short, repeatable local check list for the Bicep code (build, parameter build, naming, tags, region, no secret, no Kubernetes), so that code is reviewed before anyone could apply it and nothing is deployed by accident. (source: ES-21, ES-27, NFR-05)

Acceptance criteria:

* AC1. Given the skeleton from US-AZ-005, when the check list is run, then the commands `az bicep build --file infra/tst/main.bicep` and `az bicep build-params --file infra/tst/main.bicepparam` (and the `prd` equivalents) finish with zero errors and the result is written in a review record. (source: ES-22, ES-27)
* AC2. Given a stand-in template that contains `Microsoft.ContainerService/managedClusters`, when the check list text search runs, then it fails the item "no Kubernetes", because ES-21 and C-06 exclude it. (source: ES-21, C-06)
* AC3. Given the repository files and the documentation of this story, when searched, then no step tells a reader to run a deployment command as part of this workshop. A deployment is mentioned only as "later, human-gated" (ES-27). (source: ES-27)

### EP-AZ-02 — Hybrid connectivity to Lyon and Antwerp

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Must  
Rank: 4 (best feature rank, FT-AZ-04)  
Parent: none  
Source: BR/NFR: none; CS-09, CS-10, CS-27, C-03, ES-25  
Release: features land in `azure-r1` (`tst`), `azure-r3` (`prd`) and one stays unplanned (outbound e-mail path)  

The network that lets Azure reach the Lyon data centre while it still exists (for the database and the invoice share) and the Antwerp warehouse (StockPilot and its SFTP server), which stays on premises until at least 2028. (source: CS-09, CS-10, C-03)

#### FT-AZ-04 — Test-environment network, private DNS and links to Lyon and Antwerp

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 4  
Parent: EP-AZ-02  
Source: BR/NFR: none; CS-09, CS-10, C-03, ES-25  
Release: azure-r1  

##### US-AZ-007 — Create the `tst` virtual network, subnets and private DNS zones

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 4 (from FT-AZ-04)  
Parent: FT-AZ-04  
Source: BR/NFR: none; ES-25, ES-23  
Release: azure-r1  

As an Azure platform engineer, I want a `tst` virtual network with a subnet for the web app and a subnet for private endpoints, and private DNS zones for the data services, so that database, storage and Key Vault can be reached only through private endpoints. (source: ES-25)

**ASSUMPTION (ASM-509):** the address ranges in the Bicep parameters are placeholders (`10.250.0.0/16` for `tst`, `10.251.0.0/16` for `prd`). The sources do not state the Lyon or Antwerp ranges. Owner: Ahmed Benali. **OPEN (OPN-507, owner Ahmed Benali):** which address ranges do Lyon and Antwerp use, so the Azure ranges do not overlap them? (source: CS-09)

Acceptance criteria:

* AC1. Given the stand-in range for `tst`, when the module is built, then it has an app-integration subnet and a private-endpoint subnet, and private DNS zones for the database, blob storage and Key Vault services linked to the network. `az bicep build` finishes with zero errors. (source: ES-25, ES-27)
* AC2. Given a parameter file in which the `tst` and `prd` ranges overlap, when the parameter check runs, then it fails with a message naming both ranges. (source: ES-25)
* AC3. Given the resource names, when they are inspected, then they follow ES-23 (for example `vnet-nw-network-tst-frc`) and carry the four tags of ES-24. (source: ES-23, ES-24)

##### US-AZ-008 — Connect the `tst` network to Lyon with a site-to-site VPN

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 4 (from FT-AZ-04)  
Parent: FT-AZ-04  
Source: BR/NFR: NFR-05; CS-09, CS-07, CS-08, C-01  
Release: azure-r1  

As the IT Manager, I want a site-to-site VPN between the `tst` network and the Lyon data centre, so that Azure can read the database server `NWSQL01` and the invoice share `\\NWFS01\invoices` while they still exist. (source: CS-09, CS-07, CS-08)

Acceptance criteria:

* AC1. Given a stand-in Lyon gateway address from the documentation range `203.0.113.10`, when the VPN gateway, local network gateway and connection are written in Bicep, then `az bicep build` finishes with zero errors. (source: CS-09, ES-27)
* AC2. Given the shared key of the VPN, when the template is read, then the key is a secure parameter taken from Key Vault and never a literal in a file. Given a parameter file with a literal key, when the no-secret check runs, then it fails. (source: NFR-05, ES-17)
* AC3. Given the Lyon lease ends on 30 June 2027, when the story is reviewed, then the connection is marked "removed at decommission" and is traced to US-AZ-066. (source: C-01)

##### US-AZ-009 — Connect Azure to the Antwerp SFTP server without going through Lyon

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 4 (from FT-AZ-04)  
Parent: FT-AZ-04  
Source: BR/NFR: none; CS-10, C-03, CS-09, C-01  
Release: azure-r1  

As the IT Manager, I want a network path from Azure to the Antwerp SFTP server that does not depend on the Lyon connection, so that the StockPilot exchange keeps working after Lyon is gone (StockPilot stays in Antwerp until at least 2028). (source: C-03, CS-10, C-01)

**OPEN (OPN-18, owner Ahmed Benali, with Pieter Janssens as warehouse contact):** hosting of the Antwerp-side SFTP and sync after the SQL host disappears (the sync is a Windows task on NWSQL01 today), and the owner of the exact file contract. (source: `database/003-stockpilot-exchange.sql`, C-03)

Acceptance criteria:

* AC1. Given a stand-in Antwerp gateway address `203.0.113.20`, when the second local network gateway, connection and route for the SFTP server address prefix are written in Bicep, then `az bicep build` finishes with zero errors. (source: CS-10, ES-27)
* AC2. Given the Lyon connection is removed from the template, when the template is built again, then the Antwerp connection and its routes still compile and do not reference any Lyon resource. (source: C-01, C-03)
* AC3. Given the `tst` environment, when the design is reviewed, then `tst` uses a test folder or a stand-in SFTP server and never the folder that StockPilot reads in production, so that test orders cannot reach the warehouse. (source: C-03, CS-10)

#### FT-AZ-17 — Production network and connectivity

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 17  
Parent: EP-AZ-02  
Source: BR/NFR: BR-13; CS-09, CS-10, C-03, C-01, ES-25  
Release: azure-r3  

##### US-AZ-047 — Create the `prd` network and the VPN to Lyon

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 17 (from FT-AZ-17)  
Parent: FT-AZ-17  
Source: BR/NFR: BR-13, NFR-05; CS-09, CS-07, CS-08, ES-25  
Release: azure-r3  

As an Azure platform engineer, I want the `prd` virtual network, private DNS zones and a site-to-site VPN to Lyon built from the same modules as `tst`, so that the production database can be copied from `NWSQL01` and the invoices read until the cutover. (source: CS-09, ES-22, BR-13)

Acceptance criteria:

* AC1. Given the stand-in `prd` range (ASM-509) and the same modules as `tst`, when the template is built, then it has the two subnets, the private DNS zones and the VPN gateway, with names such as `vnet-nw-network-prd-frc` and the four ES-24 tags. `az bicep build` finishes with zero errors and nothing is applied. (source: ES-23, ES-24, ES-27)
* AC2. Given the gateway size is a parameter, when the parameter file is written, then its value is set from the bandwidth answer of OPN-305 and a stand-in is marked as such. (source: OPN-305, ASM-503)
* AC3. Given the shared key of the VPN, when the files are searched, then it is a secure parameter taken from Key Vault and not a literal. (source: NFR-05)

##### US-AZ-048 — Keep the Antwerp path for production independent of Lyon and alert on a down tunnel

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 17 (from FT-AZ-17)  
Parent: FT-AZ-17  
Source: BR/NFR: BR-13; CS-10, C-03, C-01, ES-26  
Release: azure-r3  

As the IT Manager, I want the production connection to the Antwerp SFTP server to stand on its own, with an alert when it is down, so that the StockPilot exchange runs after Lyon is switched off. (source: C-03, CS-10, C-01)

Acceptance criteria:

* AC1. Given a stand-in Antwerp gateway address, when the `prd` connection and routes are written, then they build with the Lyon connection removed and reference no Lyon resource. (source: C-01, C-03)
* AC2. Given the tunnel state, when the alert rule is written, then it fires when the Antwerp tunnel is down for longer than a parameter value (stand-in 5 minutes) and goes to the action group; the alert query is tested on stand-in log rows. (source: ES-26, CS-10)
* AC3. Given `prd` transfers files, when the parameters are reviewed, then `prd` uses the production SFTP folders and `tst` never does. (source: C-03)

#### FT-AZ-26 — Outbound e-mail path from Azure

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Could  
Rank: 26  
Parent: EP-AZ-02  
Source: BR/NFR: none; CS-12, ES-25  
Release: unplanned  

Reason not planned: BR-09 (e-mail on Shipped) is a Could in `dotnet-r3`, and the answers to OPN-04, OPN-11 and OPN-16 are missing, so no release carries it. The product owner assigns a release once they are answered. This leaves BR-09 without its Azure half; it is listed in [azure-r3](./releases/azure-r3.md) under what the release leaves out. (source: BR-09, CS-12)

##### US-AZ-070 — Provide a reachable e-mail relay or service for Azure-hosted applications

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Could  
Rank: 26 (from FT-AZ-26)  
Parent: FT-AZ-26  
Source: BR/NFR: none; CS-12, ES-25, C-01  
Release: unplanned  
Paired story (other track): PAIR-05, the `.NET` need is "send an e-mail on Shipped" (EP-NET-13). The link is OPN-04, OPN-11 and OPN-16.  

As the IT Manager, I want an e-mail path that Azure-hosted applications can use, so that the Shipped e-mail (BR-09) and any order confirmation can be sent after the move. (source: CS-12, BR-09)

Today order confirmations go through the internal relay `smtp.northwind.local` on port 25 without authentication (CS-12). No code in `src/` sends mail (only the settings `SmtpHost`, `SmtpPort` and `OrderConfirmationFrom` are in `Web.config`). (source: CS-12, `src/Northwind.OrderDesk.Web/Web.config`)

**OPEN (OPN-11, owner Ahmed Benali):** should the Shipped e-mail (BR-09) use the existing relay or a new service? **OPEN (OPN-16, owner Ahmed Benali):** CS-12 says order confirmations go through the SMTP relay, but no code in `src/` sends mail. Which system sends them, and does BR-09 reuse it? (source: CS-12, BR-09)

Acceptance criteria:

* AC1. Given the decision on the relay or service (stand-in: a local mail-catcher that accepts port 25 without sign-in), when the network path and settings are written in Bicep, then a test message from the `tst` subnet reaches the stand-in and the template builds. (source: CS-12, ES-27)
* AC2. Given the relay `smtp.northwind.local` is in the Lyon data centre, when the story is reviewed, then it must state how mail is sent after 30 June 2027, and a path that ends with Lyon is rejected. (source: C-01, CS-12)

### EP-AZ-03 — Application hosting

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Must  
Rank: 5 (best feature rank, FT-AZ-05)  
Parent: none  
Source: BR/NFR: NFR-01; ES-21, ES-23, CS-03, CS-06  
Release: features land in `azure-r1` (`tst`) and `azure-r3` (`prd`)  

Where the Order Desk web application runs, on a platform service that a six-person .NET team can operate (C-06). Today it runs on one server, `NWWEB01` (Windows Server 2012 R2, IIS 8.5, 4 vCPU, 16 GB RAM, average CPU 18 %, peak 55 %), serving about 60 concurrent users at peak (Monday 08:00 to 11:00). (source: CS-06, CS-03, C-06)

**ASSUMPTION (ASM-501):** the web tier runs on Azure App Service, with HTTPS only and a minimum TLS version of 1.2. This is platform knowledge that is not in the sources. A decision record in `docs/architecture/` (ES-08) confirms or changes it. Owner: Ahmed Benali. (source: ES-21, ES-08)

#### FT-AZ-05 — Test-environment web hosting

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 5  
Parent: EP-AZ-03  
Source: BR/NFR: NFR-01 (design); ES-21, ES-23, CS-06  
Release: azure-r1  

##### US-AZ-010 — Create the `tst` hosting plan and web app

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 5 (from FT-AZ-05)  
Parent: FT-AZ-05  
Source: BR/NFR: NFR-01 (design, partly); ES-21, ES-23, CS-06, CS-01  
Release: azure-r1  

As an Azure platform engineer, I want a hosting plan and a web app for `tst` written in Bicep, with the runtime as a parameter, so that Order Desk can be hosted whichever build the team decides to run first. (source: ES-21, CS-06)

**OPEN (OPN-02, owner Ahmed Benali):** who owns CS-13 to CS-17 and Entra staff sign-in changes, and must `azure-r1` run the existing .NET Framework 4.8 build unmodified (see ASM-901)? **OPEN (OPN-12, owner Ahmed Benali):** which build (4.8 or `net10.0`) does `azure-r3` cut over? The story does not wait for either answer: it takes the runtime as a parameter. (source: CS-01, CS-04)

Acceptance criteria:

* AC1. Given the parameter `runtime` with the two allowed values `netfx48` and `net10`, when the template is built once with each value, then both builds finish with zero errors. The plan is named `asp-nw-orderdesk-tst-frc`, the app `app-nw-orderdesk-tst-frc`, both in France Central with the four ES-24 tags. (source: ES-21, ES-23, ES-24, ES-27)
* AC2. Given the sizing, when the plan size parameter is reviewed, then its default is the smallest size that runs the same services (a candidate, not a decision, ASM-305 of the MVE) and the review note records the production reference: 4 vCPU and 16 GB RAM with CPU at 18 % average and 55 % peak. (source: CS-06, ASM-07)
* AC3. Given the template, when searched, then it contains no Kubernetes resource type and no virtual machine for the web tier. (source: ES-21, C-06)

##### US-AZ-011 — Serve `tst` over HTTPS with a host name parameter

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 5 (from FT-AZ-05)  
Parent: FT-AZ-05  
Source: BR/NFR: none; ES-21, ES-23, NFR-03  
Release: azure-r1  

As an Azure platform engineer, I want the `tst` web app to accept HTTPS only and to take its public host name from a parameter, so that no one can use an unencrypted connection and the host name can follow the business decision. (source: ES-21, ASM-501)

**OPEN (OPN-501, owner Ahmed Benali):** which public host names will Order Desk and, later, the portal use in `tst` and `prd`, and who manages the domain? (source: CS-09)

Acceptance criteria:

* AC1. Given the stand-in host name `orderdesk-tst.example.invalid` (a reserved name that cannot exist), when the template is built, then HTTPS-only is on, the minimum TLS version is a parameter with the value `1.2`, and `az bicep build` finishes with zero errors. (source: ASM-501, ES-27)
* AC2. Given no host name is decided, when the parameter is left empty, then the template still builds and the web app keeps its default platform host name. (source: OPN-501)

##### US-AZ-012 — Keep the hosting free of a session cache until the draft-order change is decided

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Should  
Rank: 5 (from FT-AZ-05)  
Parent: FT-AZ-05  
Source: BR/NFR: NFR-01 (draft survives restart: `.NET` side); CS-16, ES-21  
Release: azure-r1  
Paired story (other track): PAIR-07, the `.NET` need "replace the in-process session for the draft order" (EP-NET-04). The link is recorded in OPN-02.  

As the IT Manager, I want the hosting to run one web instance and no cache service until the `.NET` track decides how drafts are stored, so that no avoidable service raises the cost (C-04) and no cache is added that the code does not use. (source: CS-16, ES-21, C-04)

Today the order being entered lives in session state `InProc` with a 60-minute timeout, so a restart or a second instance loses drafts. (source: CS-16, `src/Northwind.OrderDesk.Web/Web.config`)

Acceptance criteria:

* AC1. Given the `tst` template, when searched, then it has no cache resource, and the parameter `webInstanceCount` defaults to 1. (source: CS-16, ES-21)
* AC2. Given a change that sets `webInstanceCount` above 1 while the build still keeps drafts in process memory (stand-in: the unmodified 4.8 build), when the review checklist runs, then it flags "drafts lost on instance change" and blocks the change. (source: CS-16, NFR-01)

#### FT-AZ-18 — Production web hosting

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 18  
Parent: EP-AZ-03  
Source: BR/NFR: NFR-01; BR-13, ES-21, ES-23, CS-03, CS-06  
Release: azure-r3  

##### US-AZ-049 — Create the `prd` hosting plan and web app

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 18 (from FT-AZ-18)  
Parent: FT-AZ-18  
Source: BR/NFR: NFR-01, NFR-03; ES-21, ES-23, CS-06  
Release: azure-r3  

As an Azure platform engineer, I want the `prd` hosting plan and web app built from the same module as `tst`, so that production runs the build that the team decides to cut over. (source: ES-21, ES-22, OPN-12)

Acceptance criteria:

* AC1. Given the `prd` parameter file with `runtime` set to the value decided by OPN-12 (stand-in: `net10`), when the template is built, then the plan is `asp-nw-orderdesk-prd-frc` and the app `app-nw-orderdesk-prd-frc`, in France Central, with the four ES-24 tags, and `az bicep build` finishes with zero errors. (source: ES-23, ES-24, ES-27)
* AC2. Given the `prd` parameter file leaves `runtime` empty, when the template is built, then the build fails, so that production is never built on a silent guess about the .NET build. (source: OPN-12)
* AC3. Given `webInstanceCount` is above 1 while drafts are still held in process memory (stand-in: the unmodified 4.8 build), when the review check runs, then it blocks the change as in US-AZ-012. (source: CS-16, NFR-01)

##### US-AZ-050 — Serve `prd` over HTTPS and plan the DNS switch for the cutover

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 18 (from FT-AZ-18)  
Parent: FT-AZ-18  
Source: BR/NFR: BR-13; ES-21, CS-21  
Release: azure-r3  

As the IT Manager, I want HTTPS only on `prd` and a DNS switch step with a short time-to-live, so that staff reach the new site as soon as the cutover window ends its switch step. (source: BR-13, CS-21)

**ASSUMPTION (ASM-518):** the DNS time-to-live is lowered to 300 seconds before the window, as a stand-in value. Owner: Ahmed Benali. (source: CS-21)

Acceptance criteria:

* AC1. Given the stand-in host name (OPN-501), when the template is built, then HTTPS-only is on, the minimum TLS version is a parameter with the value `1.2` (ASM-501), and a certificate setting is present. (source: ASM-501, ES-27)
* AC2. Given the runbook of US-AZ-032, when the DNS step is read, then the time-to-live is lowered at least one old time-to-live period before the window starts, and the step is timed inside the window. (source: ASM-518, CS-21)
* AC3. Given the DNS switch fails (stand-in: wrong record), when the go/no-go point after the step is evaluated, then the rollback of US-AZ-032 applies. (source: BR-13)

##### US-AZ-051 — Check the `prd` hosting size against today's load

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 18 (from FT-AZ-18)  
Parent: FT-AZ-18  
Source: BR/NFR: NFR-01; CS-03, CS-06, ASM-10  
Release: azure-r3  

As the IT Manager, I want the chosen `prd` plan size compared with today's load and with the provisional portal load, so that the 99.5 % target is not lost to a plan that is too small. (source: NFR-01, CS-03, CS-06)

Today `NWWEB01` has 4 vCPU and 16 GB RAM, average CPU 18 % and peak 55 %, for about 60 concurrent users at peak. The provisional portal load is about 175 concurrent users (ASM-10, a placeholder). **ASSUMPTION (ASM-10):** provisional load model: portal peak of about 10 % of 1,150 active customers at once (about 115) plus the 60 internal peak users (CS-03), about 175 at once. A placeholder, not a source figure. Owner: Ahmed Benali. **OPEN (OPN-08, owner Ahmed Benali):** real peak concurrency and request profile for the portal. (source: CS-03, CS-06, CS-05)

Acceptance criteria:

* AC1. Given today's peak of 55 % of 4 vCPU (about 2.2 vCPU, derived), when the plan size is chosen, then the note shows that the plan offers at least that capacity for the 60 internal users. (source: CS-06, CS-03)
* AC2. Given the provisional 175 users (about 2.9 times the 60 users, derived) and a linear load (a stand-in method), when the load is estimated, then the utilisation of the current 4 vCPU server would be about 160 % (derived: 55 % × 175 ÷ 60), so the note must name the plan size or scale-out limit that covers it, or state that OPN-08 is still open. (source: ASM-10, OPN-08)
* AC3. Given the plan size is a parameter, when the check is reviewed, then the cost effect is passed to US-AZ-021 and C-04 is rechecked. (source: C-04)

### EP-AZ-04 — Database migration

Tags: nw-workshop, track-azure  
Type: Feature  
MoSCoW: Must  
Rank: 11 (best feature rank, FT-AZ-11)  
Parent: none  
Source: BR-13, NFR-06, NFR-03; C-01, C-02, CS-07, CS-21  
Release: features land in `azure-r2`  

Move the order database `NorthwindOrders` (SQL Server 2014 Standard on `NWSQL01`, 48 GB, growing about 1 GB a month, collation `French_CI_AS`) to a supported Azure SQL target, and prove the move in `tst` so that the production move fits the Sunday maintenance window of 06:00 to 12:00 CET. (source: CS-07, CS-21, BR-13, C-02, `database/001-schema.sql`)

**ASSUMPTION (ASM-21):** the Azure SQL target (Database or Managed Instance) is chosen by a decision record in `docs/architecture/`; compatibility is not proven in the sources. Owner: Ahmed Benali. **ASSUMPTION (ASM-08):** cutover (48 GB database, optional 120 GB share) fits the Sunday 06:00 to 12:00 window. Owner: Ahmed Benali. (source: CS-21, `database/003-stockpilot-exchange.sql`)

#### FT-AZ-11 — Database assessment, target decision and `tst` database

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 11  
Parent: EP-AZ-04  
Source: BR-13, NFR-03, NFR-05; C-02, CS-07, ES-25  
Release: azure-r2  

##### US-AZ-026 — Assess `NorthwindOrders` for an Azure SQL target

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 11 (from FT-AZ-11)  
Parent: FT-AZ-11  
Source: BR-13, C-02, CS-07, `database/001-schema.sql`, `database/003-stockpilot-exchange.sql`  
Release: azure-r2  

As the IT Manager, I want a written assessment of the database `NorthwindOrders` against the Azure SQL options, so that blockers are known before a target is chosen and before any date is promised. (source: BR-13, C-02, CS-07)

The database has six tables (`Customers`, `Products`, `PriceAgreements`, `Orders`, `OrderLines`, `OrderAudit`) plus `OrderNumberSequence`, collation `French_CI_AS`. The StockPilot procedures use `xp_cmdshell`, `bcp`, `BULK INSERT` from `D:\` paths and a SQL Server Agent job. (source: `database/001-schema.sql`, `database/003-stockpilot-exchange.sql`)

**ASSUMPTION (ASM-502):** the assessment is a desk exercise on the scripts in `database/`, plus read-only schema metadata (no row data) from `NWSQL01` if the owner allows it. Owner: Ahmed Benali. (source: ES-27, NFR-03)

Acceptance criteria:

* AC1. Given the three scripts in `database/`, when they are read, then the assessment lists every feature that an Azure SQL target may not support, at least `xp_cmdshell`, `bcp`, `BULK INSERT` from `D:\Exchange\StockPilot\in\shipments.csv`, the SQL Server Agent job "NW - StockPilot nightly", and the mix of `GETDATE()` and `GETUTCDATE()`. Each finding names the story that handles it. (source: `database/003-stockpilot-exchange.sql`, CS-10)
* AC2. Given a finding with no solution yet (stand-in: the `xp_cmdshell` call), when it is recorded, then it is listed as a blocker and routed to US-AZ-034 and US-AZ-035. It is never dropped. (source: BR-13, C-03)
* AC3. Given metadata is read from `NWSQL01`, when the assessment is run, then only schema metadata leaves the server, no customer or order rows, and the output stays in the EU. (source: NFR-03, ASM-502)

##### US-AZ-027 — Record the decision on the Azure SQL target

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 11 (from FT-AZ-11)  
Parent: FT-AZ-11  
Source: BR-13, NFR-06, NFR-03; C-04, C-06, ES-08, ES-21, ASM-21  
Release: azure-r2  

As the IT Manager, I want a decision record in `docs/architecture/` that chooses between Azure SQL Database and Azure SQL Managed Instance, so that the team builds the right target and the reasons can be reviewed later. (source: ASM-21, ES-08)

The record is written by a later step; this story defines what it must contain. (source: ES-08)

Acceptance criteria:

* AC1. Given the assessment from US-AZ-026 and the cost model from US-AZ-021, when the record is written, then it names the chosen option and the rejected option, and rates each criterion with a source: compatibility findings, collation `French_CI_AS`, private endpoint (ES-25), RPO 1 hour and RTO 4 hours (NFR-06), cost inside EUR 1,500 a month for the whole platform (C-04), EU region (NFR-03), and effort for a team of 6 with limited container experience (C-06). (source: ASM-21, NFR-06, C-04, C-06)
* AC2. Given neither option meets every criterion, when the record is written, then it names the criterion that is relaxed and sends the question to the decision owners as an OPEN item: **OPEN (OPN-303, owner Marc Dubois (cost), with Ahmed Benali (design)):** if the result is mixed or a fail, which may be relaxed or raised: C-04, NFR-01, NFR-06, ES-25 or ES-26 on `tst`? (source: C-04, ES-25)
* AC3. Given the decision is open, when the `tst` database code (US-AZ-028) is written, then it takes the target as a parameter and so does not wait for the record. (source: ASM-21)

##### US-AZ-028 — Write the `tst` database as code

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 11 (from FT-AZ-11)  
Parent: FT-AZ-11  
Source: NFR-03, NFR-05, BR-13; CS-07, ES-22, ES-25, ES-26  
Release: azure-r2  

As an Azure platform engineer, I want Bicep for the `tst` database with a private endpoint, collation `French_CI_AS`, Microsoft Entra authentication and no SQL password, so that the data service meets the security standards before data is loaded. (source: ES-25, NFR-05, CS-07)

Acceptance criteria:

* AC1. Given the parameter `sqlTarget` with the values `sqlDatabase` and `sqlManagedInstance`, when the template is built with each value, then both builds finish with zero errors and the database is named `NorthwindOrders` with collation `French_CI_AS`, in France Central, with the four ES-24 tags. The code is validated with `az bicep build` and reviewed, not applied. (source: CS-07, NFR-03, ES-24, ES-27)
* AC2. Given the template, when searched, then public network access is off, a private endpoint exists in the private-endpoint subnet, and no administrator password or connection string with a password appears. A parameter file that holds one fails the no-secret check. (source: ES-25, NFR-05)
* AC3. Given diagnostics, when the template is read, then the database sends diagnostics to the `tst` Log Analytics workspace through a workspace parameter (stand-in value until US-AZ-018 is built). (source: ES-26)

#### FT-AZ-12 — Migration method, checks and Sunday-window runbook

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 12  
Parent: EP-AZ-04  
Source: BR-13, NFR-06; C-01, CS-07, CS-21, CS-20  
Release: azure-r2  

##### US-AZ-029 — Choose the migration method and estimate the time inside the window

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 12 (from FT-AZ-12)  
Parent: FT-AZ-12  
Source: BR-13, C-01, CS-07, CS-21, ASM-08  
Release: azure-r2  

As the IT Manager, I want the migration method chosen and its time estimated against the 6-hour Sunday window, so that the cutover date is based on a calculation and not on hope. (source: BR-13, CS-21, ASM-08)

If 48 GB today grows by about 1 GB a month, the database is about 54 GB at the end of May 2027 (derived: 48 + 6 × 1, six months after the end of November 2026). The transfer time in hours is size in GB × 8,000 ÷ bandwidth in Mbit/s ÷ 3,600 (derived). (source: CS-07, ASM-22)

**ASSUMPTION (ASM-503):** the planning allowance for steps inside the window is 4 hours, which is the 6-hour window minus a margin of one third (derived: 6 × 2 ÷ 3), and the stand-in bandwidth for the estimate is 100 Mbit/s until the real figure is known. Owner: Ahmed Benali. **OPEN (OPN-305, owner Ahmed Benali):** what is the usable bandwidth from Lyon to Azure for the cutover? Only the Lyon-to-Antwerp VPN is described. (source: CS-09, CS-21)

Acceptance criteria:

* AC1. Given 54 GB and the stand-in 100 Mbit/s, when the formula is applied, then the transfer time is about 1.2 hours (derived), and the estimate adds the time of each further step (restore, checks, switch) and shows a total at or under the 4-hour allowance. (source: ASM-503, CS-21)
* AC2. Given an estimate above 4 hours (stand-in: 20 Mbit/s gives about 6.1 hours, derived), when it is evaluated, then the method must use a pre-copy before the window and a differential copy inside it, and the review note says that ASM-08 is not confirmed. (source: ASM-08, BR-13)
* AC3. Given the method, when it is chosen, then at least two methods are compared (candidates: backup and restore through storage; an online database migration service) with the reason for the choice, and the comparison names the chosen Azure SQL target. (source: ASM-21, C-06)

##### US-AZ-030 — Check that the data is the same after the copy

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 12 (from FT-AZ-12)  
Parent: FT-AZ-12  
Source: BR-13, NFR-08, CS-20, CS-07  
Release: azure-r2  

As the IT Manager, I want a data check script that compares source and target table by table, so that no order, price agreement or audit row is lost or changed by the move. (source: BR-13, NFR-08, CS-20)

Acceptance criteria:

* AC1. Given two copies of the sample data in `database/002-sample-data.sql` as source and target (stand-in: 4 customers, 6 products, 2 price agreements), when the check runs, then the row count and a checksum of the key columns match for `Customers`, `Products`, `PriceAgreements`, `Orders`, `OrderLines`, `OrderAudit` and `OrderNumberSequence`. (source: `database/001-schema.sql`, `database/002-sample-data.sql`)
* AC2. Given one row differs or is missing in any table (stand-in: delete one `OrderLines` row from the target copy), when the check runs, then it reports no-go, names the table and the count difference, and the runbook rollback (US-AZ-032) applies. (source: BR-13)
* AC3. Given the table `PriceAgreements`, when the check runs, then the columns `CustomerId`, `ProductId`, `ValidFrom`, `ValidTo` and `NegotiatedPrice` are compared value by value, because pricing must not change. (source: CS-20, `database/001-schema.sql`)

##### US-AZ-031 — Check time handling on the target database and host

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 12 (from FT-AZ-12)  
Parent: FT-AZ-12  
Source: CS-20, BR-13, NFR-08; `Core/Services/OrderService.cs`, `Core/Data/SqlOrderDeskStore.cs`, `database/003-stockpilot-exchange.sql`  
Release: azure-r2  

As the IT Manager, I want the time zone behaviour of the target checked against today's behaviour, so that order dates, price-agreement validity and export file names do not shift by 1 to 2 hours around midnight Central European time. (source: CS-20, `database/003-stockpilot-exchange.sql`)

Today the code uses `DateTime.Now` (local time), the audit uses `GETUTCDATE()`, and price validity and the export file name use `GETDATE()`. (source: `src/Northwind.OrderDesk.Core/Services/OrderService.cs`, `src/Northwind.OrderDesk.Core/Data/SqlOrderDeskStore.cs`, `database/003-stockpilot-exchange.sql`)

**ASSUMPTION (ASM-510):** Azure hosts and Azure SQL Database default to UTC, and Azure SQL Managed Instance lets the owner set a time zone. This is platform knowledge, not verified from the sources. Owner: Ahmed Benali. **OPEN (OPN-505, owner Ahmed Benali):** if the target stays in UTC, who changes the code that uses `DateTime.Now` and `GETDATE()` (a `track-dotnet` change), and in which release? See also OPN-601 (track-dotnet, same question; OPN-701 asks whether to merge them). `azure-r2` does not wait for the `.NET` change: this story's criteria are verified with the UTC default (ASM-510), and the code change is tracked by OPN-505 and OPN-601. The proposed carrier is US-NET-022 in `dotnet-r1`; it is "proposed" because the release is a `track-dotnet` decision. (source: CS-20)

Acceptance criteria:

* AC1. Given the stand-in timestamps 2027-03-14 23:30 and 2027-03-15 00:30 Central European time and a stand-in price agreement with `ValidFrom` 2027-03-15, when the price-validity query is run on the target with its time zone setting, then the result is recorded and compared with today's result (valid from 00:00 local). (source: CS-20)
* AC2. Given the target returns different results from today's, when the check ends, then the finding is written as a decision: set the time zone where the target allows it, or route a code change to OPN-505. It is not left silent, and no pricing rule is changed. (source: CS-20, ES-19)
* AC3. Given the clock change on 28 March 2027 (derived from the EU rule of the last Sunday of March; not in the sources), when the stand-in timestamp 2027-03-28 03:30 local is used, then the check records the result as well. (source: CS-20)

##### US-AZ-032 — Write the Sunday-window cutover runbook with go/no-go points and rollback

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 12 (from FT-AZ-12)  
Parent: FT-AZ-12  
Source: BR-13, NFR-01, C-01; CS-21, CS-07  
Release: azure-r2  

As the IT Manager, I want a timed runbook for the Sunday 06:00 to 12:00 CET window with a go/no-go point after each risky step and a rollback to `NWSQL01`, so that Order Desk staff can work again by Monday 06:00 whatever happens. (source: BR-13, CS-21, NFR-01)

Acceptance criteria:

* AC1. Given the method of US-AZ-029, when the runbook is written, then every step has an owner, a planned start time and duration, and the steps inside the window add up to 4 hours or less. (source: CS-21, ASM-503)
* AC2. Given a go/no-go point fails (stand-in: the data check of US-AZ-030 reports no-go), when the runbook is followed, then the step "roll back" returns `NWSQL01` as the live database, and the latest rollback decision time is 12:00 minus the rollback duration measured in the rehearsal (derived). (source: BR-13, CS-21)
* AC3. Given the work overruns the window, when the decision time has passed, then the runbook forbids the switch and states that Order Desk must be available as before on Monday at 06:00 CET, the start of the availability hours. (source: BR-13, NFR-01)

##### US-AZ-033 — Prepare the `tst` rehearsal procedure and result record

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 12 (from FT-AZ-12)  
Parent: FT-AZ-12  
Source: BR-13, C-01; CS-21, ASM-22  
Release: azure-r2  

As the IT Manager, I want a rehearsal procedure and a result record for a full dry run in `tst`, so that a failed rehearsal is found early and the fallback windows of 13, 20 and 27 June 2027 still exist. (source: C-01, ASM-22)

**ASSUMPTION (ASM-512):** at least one complete rehearsal in `tst` is done before the production cutover, and a second one if the first overruns. Owner: Ahmed Benali. (source: BR-13, ASM-504)

Acceptance criteria:

* AC1. Given the runbook of US-AZ-032, when the record template is prepared, then it has one row per step with planned duration, a blank column for actual duration, a result column and a verdict. No result is filled in by this story. (source: BR-13, ASM-504)
* AC2. Given a rehearsal whose total is above the 4-hour allowance, when the verdict is set, then it is "fail": the method of US-AZ-029 is adjusted and the rehearsal is repeated, and the cutover date is not confirmed. (source: ASM-503, ASM-22)
* AC3. Given the date plan, when the record is reviewed, then it lists the target window of 30 May 2027 and the fallback Sundays 13, 20 and 27 June 2027 (30 June 2027 is a Wednesday). (source: ASM-22, C-01)

### EP-AZ-05 — StockPilot exchange in Azure

Tags: nw-workshop, track-azure  
Type: Feature  
MoSCoW: Must  
Rank: 13 (best feature rank, FT-AZ-13)  
Parent: none  
Source: BR-13, C-03, CS-10, CS-09  
Release: features land in `azure-r2`  

Keep the nightly exchange with StockPilot working from Azure without changing StockPilot. Every night at 02:00 Order Desk writes a CSV file of confirmed orders for the warehouse and reads a CSV file of shipments back. Staff must keep working through the move (BR-13), and StockPilot stays on premises in Antwerp until at least 2028 (C-03). The file contract below must not change. (source: CS-10, C-03, BR-13)

The contract today (source: `database/003-stockpilot-exchange.sql`):

* Outbound file `orders_<yyyymmdd>.csv`, field separator `;`, columns in this order: `OrderNumber`, `LineNumber`, `Sku`, `Quantity`, `DeliveryAddress`. It holds one row per line of every order with `Status = 1` (Confirmed) and `ExportedToStockPilot` empty. After the export those orders get `Status = 2` (Picking) and `ExportedToStockPilot` set.
* Inbound file `shipments.csv`, field separator `;`, header row skipped, columns `OrderNumber`, `ShippedAt`, `Carrier`. Each order in the file that is in `Status = 2` (Picking) becomes `Status = 3` (Shipped).
* The job runs at 02:00 on `NWSQL01`. A Windows scheduled task copies the folder to the Antwerp SFTP server.

**ASSUMPTION (ASM-506):** the current export file has no header row, because `bcp ... queryout` writes none. This is not verified against a real file. Owner: Ahmed Benali, with Pieter Janssens as warehouse contact. (source: `database/003-stockpilot-exchange.sql`)

#### FT-AZ-13 — StockPilot export in Azure

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 13  
Parent: EP-AZ-05  
Source: BR-13, C-03, CS-10  
Release: azure-r2  

##### US-AZ-034 — Write the export contract as a testable specification with a golden file

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 13 (from FT-AZ-13)  
Parent: FT-AZ-13  
Source: BR-13, C-03, CS-10, `database/003-stockpilot-exchange.sql`  
Release: azure-r2  
Paired story (other track): PAIR-09. The `.NET` need is "none unless Order Desk logic changes"; the owner of the audit-gap fix in these SQL scripts is OPEN (OPN-14). The link is OPN-14 and OPN-18.  

As the IT Manager, I want the file contract written as a specification with a golden example file, so that the Azure version can be checked against it and StockPilot never has to change. (source: C-03, CS-10)

**OPEN (OPN-14, owner Ahmed Benali):** who fixes the audit gaps in `usp_ExportConfirmedOrdersForStockPilot` and `usp_ImportShipmentsFromStockPilot`? They are Order Desk SQL, not StockPilot (C-03 is not broken). (source: NFR-08, `database/003-stockpilot-exchange.sql`)

Acceptance criteria:

* AC1. Given the script `database/003-stockpilot-exchange.sql`, when the specification is written, then it states the file name pattern `orders_<yyyymmdd>.csv`, the separator `;`, the five columns in order, the selection rule (`Status = 1` and `ExportedToStockPilot` empty), the status change to 2, the 02:00 schedule, and the inbound file. Each line cites the script. (source: CS-10, C-03)
* AC2. Given the sample data in `database/002-sample-data.sql`, when the golden file is written by hand for two stand-in confirmed orders with three lines each, then it has six rows with five fields separated by `;` and no header (ASM-506). (source: ASM-506, `database/002-sample-data.sql`)
* AC3. Given a candidate file with a comma separator or a header row (stand-in test files), when the comparison script runs against the golden file, then it fails and names the first difference. (source: C-03)

##### US-AZ-035 — Build a contract-preserving export job

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 13 (from FT-AZ-13)  
Parent: FT-AZ-13  
Source: BR-13, C-03, NFR-05; CS-10, ES-21, ES-25  
Release: azure-r2  
Paired story (other track): PAIR-09 (see US-AZ-034). The link is OPN-14 and OPN-18.  

As the IT Manager, I want the export re-hosted as a scheduled job on a platform service that does not use `xp_cmdshell`, `bcp`, `D:\` paths or a trusted connection, so that the same file is produced from Azure and StockPilot does not change. (source: C-03, CS-10, ES-21)

Candidate designs, to be chosen by a decision record: (a) a small scheduled job on a platform service that reads the database and writes the CSV; (b) a managed-instance job step that exports to blob storage. A virtual machine with SQL Server conflicts with ES-21 and is not a candidate. (source: ES-21, ASM-21)

**OPEN (OPN-508, owner Pieter Janssens):** when no order qualifies, must the job still write an empty file, or no file? The reaction of StockPilot is not in the sources. (source: C-03)

Acceptance criteria:

* AC1. Given a fake repository (test double) holding two stand-in orders with `Status = 1` and `ExportedToStockPilot` empty, when the job runs, then the output equals the golden file of US-AZ-034 and both orders get `Status = 2` and `ExportedToStockPilot` set. (source: CS-10, `database/003-stockpilot-exchange.sql`)
* AC2. Given an order with `ExportedToStockPilot` set or a status other than 1 (stand-in rows), when the job runs, then it is not in the file. Given the job runs a second time the same night, then it writes no rows and changes no status. (source: `database/003-stockpilot-exchange.sql`)
* AC3. Given no order qualifies, when the job runs, then it changes no status, writes a log line "no orders to export" and follows the answer to OPN-508 (until answered, it writes no file). (source: OPN-508)
* AC4. Given the job code and its Bicep, when searched, then there is no `xp_cmdshell`, no `D:\`, no trusted-connection setting and no password: the job reaches the database through a managed identity and a private endpoint. (source: ES-25, NFR-05)

##### US-AZ-036 — Run the export at 02:00 Central European time, also on clock-change nights

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 13 (from FT-AZ-13)  
Parent: FT-AZ-13  
Source: BR-13, CS-10, C-03  
Release: azure-r2  
Paired story (other track): PAIR-09 (see US-AZ-034). The link is OPN-14 and OPN-18.  

As the IT Manager, I want the job schedule to name its time zone, so that the export runs at 02:00 Central European time on every night, whatever time zone the Azure host uses. (source: CS-10, `database/003-stockpilot-exchange.sql`)

**ASSUMPTION (ASM-308):** "02:00" in the StockPilot job (CS-10) means Central European local time, the time zone of the data-centre server, which the sources do not state. Owner: Ahmed Benali. (source: CS-10, `database/003-stockpilot-exchange.sql`)

Acceptance criteria:

* AC1. Given a host whose default time zone is UTC (stand-in), when the schedule is evaluated for the nights of 2027-03-26, 2027-03-27 and 2027-03-29, then the job fires at 02:00 Central European time each night. (source: ASM-308, CS-10)
* AC2. Given the night when clocks go forward (28 March 2027; derived from the EU rule, not in the sources), when 02:00 local time does not exist, then the job runs once, at 03:00 local time. Given the night when clocks go back (31 October 2027, derived), when 02:00 occurs twice, then the job runs once. (source: ASM-308)
* AC3. Given the file name uses the date `yyyymmdd`, when the job runs just after local midnight in a UTC host (stand-in: 2027-03-27 23:30 UTC), then the date in the name is the Central European local date, as `GETDATE()` gives today. (source: `database/003-stockpilot-exchange.sql`)

#### FT-AZ-14 — StockPilot import, Antwerp transfer and failure alerts

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 14  
Parent: EP-AZ-05  
Source: BR-13, C-03, CS-10, ES-26  
Release: azure-r2  

##### US-AZ-037 — Build a contract-preserving import job for `shipments.csv`

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 14 (from FT-AZ-14)  
Parent: FT-AZ-14  
Source: BR-13, C-03, CS-10, NFR-08  
Release: azure-r2  
Paired story (other track): PAIR-09 (see US-AZ-034). The link is OPN-14 and OPN-18.  

As the IT Manager, I want the shipment import re-hosted as a job that reads `shipments.csv` and sets the status Shipped, so that Order Desk shows Shipped again once StockPilot reports it. (source: CS-10, BR-04)

**ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered?

**ASSUMPTION (ASM-511):** the Azure job writes the audit row `Status:Shipped` (changed by `StockPilot`, channel empty) only for an order whose status it changed. The current script writes one for every order in the file, including orders not in Picking, and so adds false rows when a file is imported twice. The difference is a deliberate fix proposed here; **OPEN (OPN-14)** decides who owns it. Owner: Ahmed Benali. (source: `database/003-stockpilot-exchange.sql`, NFR-08)

Acceptance criteria:

* AC1. Given a stand-in `shipments.csv` with a header row and three rows (two orders in Picking and one in Delivered), when the job runs against a fake repository, then the two orders become Shipped, the Delivered order is unchanged, and the audit rows are written for the two changed orders only. (source: `database/003-stockpilot-exchange.sql`, ASM-511)
* AC2. Given the same file is delivered twice, when the job runs the second time, then no status changes and no audit row is added, and the first run has moved the file to a "processed" folder so it is not read again. (source: NFR-08, C-03)
* AC3. Given a malformed file (stand-in: a comma instead of `;`, or only two columns), when the job runs, then no order changes, the file goes to a "rejected" folder, the failure is logged and the alert of US-AZ-039 fires. (source: C-03, ES-26)

##### US-AZ-038 — Transfer the files between the Azure job and the Antwerp SFTP server

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 14 (from FT-AZ-14)  
Parent: FT-AZ-14  
Source: BR-13, C-03, CS-10, NFR-05, ES-25  
Release: azure-r2  
Paired story (other track): PAIR-09 (see US-AZ-034). The link is OPN-14 and OPN-18.  

As the IT Manager, I want a transfer step that puts the export file on the Antwerp SFTP server and fetches `shipments.csv`, so that the job that today relies on a Windows task on `NWSQL01` keeps working after that server is gone. (source: CS-10, `database/003-stockpilot-exchange.sql`, OPN-18)

Acceptance criteria:

* AC1. Given a stand-in SFTP stub with an `out` and an `in` folder, when the transfer runs, then `orders_<yyyymmdd>.csv` is uploaded and `shipments.csv` is downloaded, both with unchanged names. Folder names are parameters because the real ones are not in the sources (OPN-18). (source: CS-10, OPN-18)
* AC2. Given the SFTP credential, when the job is read, then the credential is a Key Vault secret read through a managed identity, and no credential is in a file. (source: NFR-05, ES-25)
* AC3. Given the upload fails (stand-in: the stub refuses the connection), when the transfer runs, then the file stays in the local `out` folder, the upload is retried, no order is exported again, and the alert of US-AZ-039 fires. (source: C-03, BR-13)
* AC4. Given the `tst` environment, when the parameters are reviewed, then `tst` uses the stub or a test folder and never the folder that StockPilot reads in production. (source: C-03)

##### US-AZ-039 — Alert when the nightly exchange fails

Tags: nw-workshop, track-azure, azure-r2  
Type: Feature  
MoSCoW: Must  
Rank: 14 (from FT-AZ-14)  
Parent: FT-AZ-14  
Source: BR-13, CS-10, CS-22, ES-26, BR-04  
Release: azure-r2  
Paired story (other track): PAIR-09 (see US-AZ-034). The link is OPN-14 and OPN-18.  

As an Order Desk team lead, I want an alert when the StockPilot export or import fails or does not run, so that late Picking and Shipped statuses are noticed the same morning and not by customers' phone calls. (source: CS-10, CS-22, BR-04)

**ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered?

**ASSUMPTION (ASM-505):** the alert fires when no successful export is logged within 60 minutes after the scheduled time. The value is a stand-in. Owner: Ahmed Benali. (source: CS-10)

Acceptance criteria:

* AC1. Given a successful run, when it ends, then it writes the log line "StockPilot export finished" with the number of orders and the file name to the Log Analytics workspace of the environment. (source: ES-26)
* AC2. Given no successful export is logged 60 minutes after the schedule time, or an import is rejected, or no `shipments.csv` is found, when the alert query is run on stand-in log rows, then the alert condition is true and the action group is called. (source: ASM-505, CS-10)
* AC3. Given the alert rule, when it is written in Bicep, then `az bicep build` finishes with zero errors and the action group recipient is a parameter with a stand-in address. (source: ES-26, ES-27)

### EP-AZ-06 — Invoice storage and access

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Must  
Rank: 15 (best feature rank, FT-AZ-15)  
Parent: none  
Source: BR/NFR: none; CS-08, CS-11, CS-14, ES-25, C-01  
Release: features land in `azure-r2`  

Where the invoice PDFs live and how Order Desk and, later, the portal read them. Today the finance system writes one PDF per invoice to `\\NWFS01\invoices\{year}\{invoiceNumber}.pdf` and Order Desk reads it. The share holds about 120 GB and grows about 2 GB a month (about 132 GB at the end of May 2027, derived: 120 + 6 × 2). (source: CS-08, CS-11, CS-14)

**ASSUMPTION (ASM-507):** the file server `NWFS01` is in the Lyon data centre and leaves with it, so reading invoices over the VPN is at best a transition until 30 June 2027. The sources do not say where `NWFS01` stands. Owner: Ahmed Benali. (source: CS-08, CS-09, C-01)

#### FT-AZ-15 — Invoice storage and access

Tags: nw-workshop, track-azure, azure-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 15  
Parent: EP-AZ-06  
Source: BR/NFR: none; CS-08, CS-11, CS-14, ES-25, C-01  
Release: azure-r2  

##### US-AZ-040 — Record the decision: invoices in Azure storage or read over the VPN

Tags: nw-workshop, track-azure, azure-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 15 (from FT-AZ-15)  
Parent: FT-AZ-15  
Source: BR/NFR: none; CS-08, CS-11, C-01, C-04  
Release: azure-r2  
Paired story (other track): PAIR-04, the `.NET` need is "read invoices through a configured source and the download action" (EP-NET-10). The link is OPN-04 and OPN-19.  

As the IT Manager, I want a decision record on where invoice PDFs live after the move, so that the finance system, Order Desk and the cost model all use the same answer. (source: CS-08, CS-11)

**OPEN (OPN-04, owner Ahmed Benali, Julien Moreau):** are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? **OPEN (OPN-19, owner Julien Moreau):** the invoice-year rule (see ASM-20), and whether the finance system can write to Azure storage. (source: CS-11, ASM-05)

Acceptance criteria:

* AC1. Given the two options (a) move to Azure storage and (b) read over the VPN from the Lyon share, when the record is written, then it compares them on the lease end of 30 June 2027 (C-01), the finance-system write path (OPN-19), the share of the EUR 1,500 monthly target (C-04) and the effect on the response time of the invoice download. (source: C-01, C-04, OPN-19)
* AC2. Given option (b) is chosen, when the record is reviewed, then it must say what happens to the share on 30 June 2027 (ASM-507). A record that does not is rejected. (source: C-01, ASM-507)
* AC3. Given the decision is open, when the Bicep is written, then the parameter `invoiceSource` takes `blob` or `share`, both build, and the `.NET` track can use a configured source (stand-in: a local folder with `2027\TEST-0001.pdf`). (source: OPN-04, ASM-05)

##### US-AZ-041 — Create the invoice storage account with private access and read-only access for the web app

Tags: nw-workshop, track-azure, azure-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 15 (from FT-AZ-15)  
Parent: FT-AZ-15  
Source: BR/NFR: NFR-03, NFR-05; CS-08, CS-14, ES-25  
Release: azure-r2  
Paired story (other track): PAIR-04 (see US-AZ-040).  

As an Azure platform engineer, I want a storage account for invoices in France Central, with a private endpoint and read-only access for the web app's managed identity, so that Order Desk can read invoices without a password or a public address. (source: ES-25, NFR-03, NFR-05)

Acceptance criteria:

* AC1. Given the template, when it is built, then there is a container `invoices` whose blobs are named `{year}/{invoiceNumber}.pdf` as on the share today, in France Central, with the four ES-24 tags and a name that follows the ES-23 exception rule (US-AZ-003). `az bicep build` finishes with zero errors. (source: CS-11, ES-23, ES-24, ES-27)
* AC2. Given the template, when searched, then public network access is off, a private endpoint exists, shared-key access is off, and the web app identity has a read-only role and no write role. (source: ES-25, NFR-05)
* AC3. Given the sizing, when the capacity parameter is reviewed, then it covers 132 GB (derived) and a growth of 2 GB a month. (source: CS-08)

##### US-AZ-042 — Give the finance system a way to keep writing invoices

Tags: nw-workshop, track-azure, azure-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 15 (from FT-AZ-15)  
Parent: FT-AZ-15  
Source: BR/NFR: none; CS-08, CS-11, ES-25  
Release: azure-r2  
Paired story (other track): PAIR-04 (see US-AZ-040).  

As Julien Moreau in Finance, I want the finance system to keep writing one PDF per invoice to `{year}\{invoiceNumber}.pdf`, so that invoices are available to Order Desk without a change to the finance system. (source: CS-11, BC section 5)

Acceptance criteria:

* AC1. Given the chosen invoice source, when the write path is designed, then it keeps the layout `{year}\{invoiceNumber}.pdf` and names how the finance system reaches it (candidates: a file share on the storage account reached over the VPN, SFTP, or a copy job from the old share). (source: CS-11, OPN-19)
* AC2. Given a stand-in writer identity, when it stores a test file `2027\TEST-0001.pdf`, then the file can be read by the web app identity and not changed by it. (source: CS-14, ES-25)
* AC3. Given the finance system cannot write to Azure storage (the answer to OPN-19 is no), when the fallback is chosen, then a copy job from the old share to storage runs with an interval parameter, and the delay between the invoice and its availability is stated for the `.NET` track. (source: OPN-19, ASM-05)

##### US-AZ-043 — Copy the invoice archive once and verify it

Tags: nw-workshop, track-azure, azure-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 15 (from FT-AZ-15)  
Parent: FT-AZ-15  
Source: BR/NFR: BR-13 (window); CS-08, C-01, ASM-08  
Release: azure-r2  
Paired story (other track): PAIR-04 (see US-AZ-040).  

As the IT Manager, I want the existing invoice files copied to Azure ahead of the cutover and verified, so that the invoice share does not have to be copied inside the Sunday window. (source: CS-08, ASM-08, CS-21)

Acceptance criteria:

* AC1. Given a source listing and a target listing (stand-in: a folder of 20 sample files), when the check runs, then the file count, the total size and a content hash per file match. (source: CS-08)
* AC2. Given 132 GB (derived) at the stand-in 100 Mbit/s, when the copy time is estimated (about 2.9 hours, derived: 132 × 8,000 ÷ 100 ÷ 3,600), then the copy is planned before the window and only files added since are copied inside it. (source: ASM-503, ASM-08)
* AC3. Given a file is missing or has a different hash in the target, when the check runs, then it reports no-go and names the file, and the cutover runbook may not proceed. (source: CS-08, BR-13)

### EP-AZ-07 — Identity, secrets and access

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Must  
Rank: 6 (best feature rank, FT-AZ-06)  
Parent: none  
Source: BR/NFR: NFR-05, NFR-04 (Azure side, partly); ES-17, ES-25, CS-13, CS-04, CS-09  
Release: features land in `azure-r1` (`tst`, with the staff sign-in prerequisites), `azure-r3` (`prd`) and one stays unplanned (customer identity)  

The Azure side of secrets, database access and sign-in. Today the connection string uses `Integrated Security=SSPI` and the fixed server name `NWSQL01`, and staff sign in with Windows Integrated Authentication against the on-premises domain `NORTHWIND`. Northwind has a Microsoft 365 tenant and Microsoft Entra ID synchronised from Active Directory with Entra Connect. The code changes belong to the `.NET` track; this epic supplies the vault, the identities and the tenant prerequisites. (source: CS-13, CS-04, CS-09, NFR-05, NFR-04, ASM-04)

#### FT-AZ-06 — Secrets store and managed identity for `tst`

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 6  
Parent: EP-AZ-07  
Source: BR/NFR: NFR-05; ES-17, ES-25, CS-13  
Release: azure-r1  

##### US-AZ-013 — Create the `tst` Key Vault with a private endpoint

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 6 (from FT-AZ-06)  
Parent: FT-AZ-06  
Source: BR/NFR: NFR-05; ES-17, ES-25, ES-23  
Release: azure-r1  

As an Azure platform engineer, I want a Key Vault for `tst` reachable only through a private endpoint, so that every secret has one protected home and none is kept in code or in configuration files. (source: NFR-05, ES-17, ES-25)

Acceptance criteria:

* AC1. Given the template, when it is built, then it creates `kv-nw-orderdesk-tst-frc` in France Central with role-based access, public network access off, a private endpoint in the private-endpoint subnet, soft delete on, and the four ES-24 tags. `az bicep build` finishes with zero errors and nothing is applied. (source: ES-23, ES-24, ES-25, ES-27)
* AC2. Given the template and its parameter file, when searched, then no secret value appears in either, and a parameter file with a stand-in `password` value fails the no-secret check of US-AZ-015. (source: NFR-05)
* AC3. Given the vault, when its diagnostics are read, then they go to the `tst` Log Analytics workspace through a parameter. (source: ES-26)

##### US-AZ-014 — Give the web app a managed identity that can read secrets and reach the database without a password

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 6 (from FT-AZ-06)  
Parent: FT-AZ-06  
Source: BR/NFR: NFR-05; ES-25, ES-17, CS-13  
Release: azure-r1  
Paired story (other track): PAIR-02, the `.NET` need is "options-pattern configuration and a token-based database connection" (EP-NET-02). The link is OPN-02.  

As the IT Manager, I want the `tst` web app to run with a managed identity, so that it reads secrets and, later, the database without any password. (source: ES-25, NFR-05)

Acceptance criteria:

* AC1. Given the template, when it is built, then the web app has a managed identity and the only role assigned on the vault is the secret-reader role. (source: ES-25, ES-27)
* AC2. Given the role assignments, when they are listed, then the identity has no administrator, officer or owner role on the vault or on the database. A change that adds one fails the review check. (source: NFR-05)
* AC3. Given the `.NET` code is not ready (stand-in: the unmodified build), when the setting for the database connection is written, then it is an app setting whose value has no password (stand-in value: `Server=tcp:<server>;Database=NorthwindOrders;Authentication=Active Directory Managed Identity`), and its name is a parameter because the `.NET` track chooses it. (source: CS-13, CS-17, OPN-02)

##### US-AZ-015 — Check that no secret is in the infrastructure code or parameter files

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 6 (from FT-AZ-06)  
Parent: FT-AZ-06  
Source: BR/NFR: NFR-05; ES-17  
Release: azure-r1  

As the IT Manager, I want a repeatable search that fails when a password, key or connection string with a password is in `infra/`, so that NFR-05 holds for the Azure code from the first commit. (source: NFR-05, ES-17)

Acceptance criteria:

* AC1. Given the `infra/` folder of the skeleton, when the search for the patterns `password`, `pwd=`, `AccountKey`, `SharedAccessKey` and `sig=` runs, then it finds no value and the review record says so. (source: NFR-05)
* AC2. Given a stand-in file with the line `Password=abc123`, when the search runs, then it fails and names the file and line. (source: NFR-05)
* AC3. Given a parameter that must hold a secret (the VPN shared key of US-AZ-008), when it is declared, then it is `@secure()` and takes its value from Key Vault at deployment time, never from the parameter file. (source: NFR-05, ES-25)

#### FT-AZ-07 — Staff sign-in prerequisites

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 7  
Parent: EP-AZ-07  
Source: BR/NFR: NFR-04 (Azure side, partly); CS-04, CS-09, CS-03  
Release: azure-r1  

##### US-AZ-016 — List the Microsoft Entra prerequisites for staff sign-in

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 7 (from FT-AZ-07)  
Parent: FT-AZ-07  
Source: BR/NFR: NFR-04 (partly); CS-04, CS-09, CS-03  
Release: azure-r1  
Paired story (other track): PAIR-01, the `.NET` need is "replace Windows authentication with Microsoft Entra ID for staff" (EP-NET-06). The link is OPN-02 and OPN-12.  

As the IT Manager, I want a written list of what the Entra tenant must provide for staff sign-in to Order Desk, so that the `.NET` team can test staff sign-in against `tst` with known values. (source: NFR-04, CS-04)

**OPEN (OPN-12, owner Ahmed Benali):** which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. (source: CS-04)

**ASSUMPTION (ASM-517):** app registrations are created in the Entra tenant by a tenant administrator (the portal or Microsoft Graph), not by the Bicep skeleton. Owner: Ahmed Benali. (source: ES-22)

Acceptance criteria:

* AC1. Given the tenant, when the list is written, then it names for each item what it is, who creates it, and which value goes into the hosting settings of US-AZ-017: one app registration per environment, its tenant ID and client ID, the redirect address built from the host name (OPN-501), and the staff group (38 Order Desk staff and about 45 other internal users, CS-03). (source: CS-03, CS-04, NFR-04)
* AC2. Given the staff already have Entra accounts synchronised from Active Directory (Entra Connect), when the list is reviewed, then it states that no new staff accounts are created. (source: CS-09, NFR-04)
* AC3. Given no `.NET` code is ready (stand-in: placeholder values and the all-zero tenant ID), when the list is reviewed, then it stands alone, and no client secret is stored in the repository (a certificate or federated credential is preferred). (source: NFR-05, OPN-02)

##### US-AZ-017 — Add staff sign-in settings to the `tst` hosting as parameters

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 7 (from FT-AZ-07)  
Parent: FT-AZ-07  
Source: BR/NFR: NFR-04 (partly), NFR-05; CS-04  
Release: azure-r1  
Paired story (other track): PAIR-01 (see US-AZ-016). The link is OPN-02 and OPN-12.  

As an Azure platform engineer, I want the `tst` web app to take the tenant ID, client ID and redirect host as parameters and to have an optional platform sign-in switch, so that whichever way the `.NET` track signs staff in, the hosting supports it. (source: NFR-04, CS-04)

Acceptance criteria:

* AC1. Given the parameters `entraTenantId`, `entraClientId` and `enablePlatformAuth` (stand-in values: all-zero IDs and `false`), when the template is built, then it builds and writes the IDs as app settings. (source: NFR-04, ES-27)
* AC2. Given `enablePlatformAuth` is `true`, when the template is read, then authentication is required and an unauthenticated request is redirected to sign-in, as a template check and not as a deployed test. (source: NFR-04, ASM-504)
* AC3. Given the settings, when searched, then there is no client secret value in the template or parameter files. (source: NFR-05)

#### FT-AZ-19 — Production secrets, database identity and staff sign-in

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 19  
Parent: EP-AZ-07  
Source: BR/NFR: NFR-05, NFR-04 (Azure side, partly); ES-17, ES-25, CS-13, CS-04  
Release: azure-r3  

##### US-AZ-052 — Create the `prd` Key Vault and managed identity

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 19 (from FT-AZ-19)  
Parent: FT-AZ-19  
Source: BR/NFR: NFR-05; ES-17, ES-25  
Release: azure-r3  
Paired story (other track): PAIR-02 (see US-AZ-014).  

As an Azure platform engineer, I want a separate Key Vault and a managed identity for `prd`, built from the `tst` modules, so that production secrets are never shared with the test environment. (source: NFR-05, ES-25)

Acceptance criteria:

* AC1. Given the `prd` parameter file, when the template is built, then `kv-nw-orderdesk-prd-frc` exists with a private endpoint, public access off, role-based access and purge protection on, and the web app identity holds only the secret-reader role. `az bicep build` finishes with zero errors. (source: ES-23, ES-25, ES-27)
* AC2. Given the `tst` identity, when the `prd` role assignments are listed, then it has no role on the `prd` vault, and the reverse. A change that adds one fails the review check. (source: NFR-05)
* AC3. Given the files, when the search of US-AZ-015 runs on `infra/prd/`, then it finds no secret. (source: NFR-05)

##### US-AZ-053 — Connect the `prd` database to the web app without a password

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 19 (from FT-AZ-19)  
Parent: FT-AZ-19  
Source: BR/NFR: NFR-05; CS-13, ES-25, ES-17  
Release: azure-r3  
Paired story (other track): PAIR-02, the `.NET` need is "options-pattern configuration and a token-based database connection" (EP-NET-02). The link is OPN-02.  

As the IT Manager, I want the production database to accept the web app's managed identity and no password, so that today's `Integrated Security=SSPI` string and fixed server name `NWSQL01` are gone. (source: CS-13, NFR-05, ES-25)

Acceptance criteria:

* AC1. Given the database script that creates the identity as a database user, when it is reviewed, then the user gets the least rights that the `.NET` track names (stand-in: `db_datareader` and `db_datawriter` and execute on the Order Desk procedures), and the script has no password. (source: ES-25, NFR-05)
* AC2. Given the role list, when it is checked, then the identity is not `db_owner` and no SQL administrator password exists: administration is by an Entra group. (source: NFR-05)
* AC3. Given the app setting for the connection, when it is read, then it has no password and no `Integrated Security=SSPI` (stand-in value as in US-AZ-014). (source: CS-13)

##### US-AZ-054 — Set the `prd` staff sign-in settings

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 19 (from FT-AZ-19)  
Parent: FT-AZ-19  
Source: BR/NFR: NFR-04 (Azure side, partly); CS-04  
Release: azure-r3  
Paired story (other track): PAIR-01 (see US-AZ-016). The link is OPN-02 and OPN-12.  

As the IT Manager, I want `prd` to have its own sign-in app registration and settings, so that test and production sign-in cannot be mixed up. (source: NFR-04, CS-04)

Acceptance criteria:

* AC1. Given the list of US-AZ-016, when the `prd` values are filled in (stand-in: placeholder IDs), then the `prd` parameter file differs from `tst` in the client ID and the redirect host and builds with zero errors. (source: NFR-04, ES-27)
* AC2. Given a `tst` redirect address in the `prd` parameter file (stand-in test file), when the review check runs, then it fails. (source: NFR-04)
* AC3. Given the build chosen for the cutover (OPN-12), when the settings are reviewed, then they match it: platform sign-in on for a build that cannot sign in by itself. (source: OPN-12)

#### FT-AZ-25 — Azure side of customer identity

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Must  
Rank: 25  
Parent: EP-AZ-07  
Source: BR/NFR: NFR-04 (customer side); OQ-01, CS-09  
Release: unplanned  

Reason not planned: the identity provider for customer users is not decided (OQ-01). The product owner assigns a release after OPN-06 and OPN-201 are answered. It is Must because it gates BR-01 in `dotnet-r2`, but it does not block that release, which uses a stand-in. (source: OQ-01, BR-01)

##### US-AZ-069 — Provide the Azure settings for the chosen customer identity provider

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Must  
Rank: 25 (from FT-AZ-25)  
Parent: FT-AZ-25  
Source: BR/NFR: NFR-04 (customer side); OQ-01, NFR-05  
Release: unplanned  
Paired story (other track): PAIR-01, the `.NET` need is "customer sign-in and company scoping" (EP-NET-07). The link is OPN-06 and OPN-201.  

As the IT Manager, I want the Azure settings for customer sign-in written once the provider is chosen, so that customer users authenticate with an identity managed outside the application. (source: NFR-04, OQ-01)

**OPEN (OPN-06, owner Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03)):** OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? **OPEN (OPN-201, owner Ahmed Benali):** once OPN-06 is answered, which release carries the Azure side of customer identity? It is unplanned today. (source: OQ-01, OQ-02, OQ-03)

Acceptance criteria:

* AC1. Given a provider-neutral set of settings (issuer address, client ID, redirect hosts, and the tenant or user-flow name, with stand-in values), when the template is built, then it builds for any provider, and no provider is named as chosen. (source: NFR-04, OQ-01, ES-27)
* AC2. Given the staff settings of US-AZ-017, when the customer settings are compared, then they are separate: a different registration and audience, so a staff setting is never used for a customer. A change that mixes them fails the review check. (source: NFR-04)
* AC3. Given a customer secret (stand-in: a client secret), when the files are searched, then none is present and the secret is read from Key Vault. (source: NFR-05)

### EP-AZ-08 — Observability and operations

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Must  
Rank: 8 (best feature rank, FT-AZ-08)  
Parent: none  
Source: BR/NFR: NFR-01; ES-26, CS-22  
Release: features land in `azure-r1` (`tst`) and `azure-r3` (`prd`)  

Replace today's monitoring, which is ping checks of the two servers and a weekly look at the Windows Event Log, with logs, metrics and alerts in Log Analytics and Application Insights, so that the availability target of NFR-01 can be seen and defended. NFR-01 is 99.5 % during business hours, Monday to Saturday 06:00 to 20:00 CET. That is 84 hours a week, so 0.5 % is about 25 minutes a week (derived). (source: CS-22, ES-26, NFR-01)

#### FT-AZ-08 — Monitoring and availability alerts for `tst`

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 8  
Parent: EP-AZ-08  
Source: BR/NFR: NFR-01 (design, partly); ES-26, CS-22  
Release: azure-r1  

##### US-AZ-018 — Create one Log Analytics workspace for `tst` and send diagnostics from every resource

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 8 (from FT-AZ-08)  
Parent: FT-AZ-08  
Source: BR/NFR: none; ES-26, CS-22  
Release: azure-r1  
Paired story (other track): PAIR-03, the `.NET` need is "`ILogger<T>` logging code in place of the Windows Event Log" (EP-NET-03). The link is OPN-02.  

As an Order Desk team lead, I want every resource in `tst` to send its diagnostics to one workspace, so that a problem can be found in one place and not by looking at an Event Log once a week. (source: ES-26, CS-22)

**ASSUMPTION (ASM-515):** the log retention in the workspace is 30 days as a stand-in parameter. The sources give no value. Owner: Ahmed Benali. (source: ES-26)

Acceptance criteria:

* AC1. Given the template, when it is built, then exactly one workspace `log-nw-orderdesk-tst-frc` exists for `tst`, in France Central, with the four ES-24 tags and the retention parameter at 30 days (the stand-in value of ASM-515). (source: ES-26, ES-23, ASM-515)
* AC2. Given every resource in the `tst` template, when the review check lists them, then each one has a diagnostic setting that points to the workspace. A resource type that cannot send diagnostics is listed with its reason. (source: ES-26)
* AC3. Given a resource added later without a diagnostic setting (stand-in test template), when the check runs, then it fails. (source: ES-26)

##### US-AZ-019 — Create Application Insights for the `tst` web app

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 8 (from FT-AZ-08)  
Parent: FT-AZ-08  
Source: BR/NFR: none; ES-26, NFR-05  
Release: azure-r1  
Paired story (other track): PAIR-03 (see US-AZ-018).  

As an Order Desk team lead, I want Application Insights connected to the `tst` workspace and the web app, so that errors, response times and failures are seen without the Event Log. (source: ES-26, CS-15)

Acceptance criteria:

* AC1. Given the template, when it is built, then `appi-nw-orderdesk-tst-frc` exists, is linked to the workspace of US-AZ-018, and the web app has its connection setting. (source: ES-26, ES-23)
* AC2. Given the connection setting, when the template is read, then the setting is a Key Vault reference and local (key) authentication is off, so that no key is in a file. (source: NFR-05)
* AC3. Given the `.NET` logging code is not ready (stand-in: the unmodified build), when the template is reviewed, then it builds without it, and the telemetry sink is a parameter. (source: OPN-02)

##### US-AZ-020 — Alert when `tst` is down during business hours

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 8 (from FT-AZ-08)  
Parent: FT-AZ-08  
Source: BR/NFR: NFR-01 (design, partly); ES-26, CS-21, CS-22  
Release: azure-r1  

As an Order Desk team lead, I want an availability test and an alert that count and report failures in Monday to Saturday 06:00 to 20:00 CET, so that downtime against the 99.5 % target is visible. (source: NFR-01, CS-22)

**OPEN (OPN-302, owner Ahmed Benali):** what is the measurement period for NFR-01 (week, month, year), and do planned maintenance outside business hours count? (source: NFR-01, CS-21)

Acceptance criteria:

* AC1. Given the availability test and the alert rule in Bicep, when they are built, then the alert notifies the action group only inside Monday to Saturday 06:00 to 20:00 CET, and the action group recipient is a parameter with a stand-in address. (source: NFR-01, ES-27)
* AC2. Given a planned maintenance on a Sunday between 06:00 and 12:00 CET, when the test fails, then no notification is sent and the failure is not counted against NFR-01, because it is outside business hours. (source: CS-21, NFR-01)
* AC3. Given the allowance, when the design note is written, then it states 84 hours a week and about 25 minutes of downtime a week (derived: 0.5 % of 84 hours) as the reference. (source: NFR-01)

#### FT-AZ-20 — Production monitoring and availability alerts

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 20  
Parent: EP-AZ-08  
Source: BR/NFR: NFR-01; ES-26, CS-22  
Release: azure-r3  

##### US-AZ-055 — Create the `prd` Log Analytics workspace and Application Insights

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 20 (from FT-AZ-20)  
Parent: FT-AZ-20  
Source: BR/NFR: none; ES-26  
Release: azure-r3  
Paired story (other track): PAIR-03 (see US-AZ-018).  

As an Order Desk team lead, I want a separate workspace and Application Insights for `prd`, so that production logs are kept apart from test logs. (source: ES-26)

Acceptance criteria:

* AC1. Given the `prd` parameter file, when the template is built, then it creates one workspace `log-nw-orderdesk-prd-frc` and `appi-nw-orderdesk-prd-frc`, linked to each other, and every `prd` resource has a diagnostic setting to that workspace. (source: ES-26, ES-23)
* AC2. Given a `prd` resource that points to the `tst` workspace (stand-in test template), when the check runs, then it fails. (source: ES-26)
* AC3. Given the Application Insights connection, when the template is read, then it is a Key Vault reference and local authentication is off. (source: NFR-05)

##### US-AZ-056 — Alert on downtime and measure availability against 99.5 % in production

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 20 (from FT-AZ-20)  
Parent: FT-AZ-20  
Source: BR/NFR: NFR-01; CS-21, ES-26  
Release: azure-r3  

As an Order Desk team lead, I want the availability test, the alert and a query that reports availability for Monday to Saturday 06:00 to 20:00 CET, so that NFR-01 can be read each week. (source: NFR-01)

Acceptance criteria:

* AC1. Given stand-in availability results with 25 minutes of downtime in one business week of 84 hours (5,040 minutes), when the query runs, then it reports 99.50 % (derived: 1 − 25 ÷ 5,040 = 99.504 %) and marks the week as met. (source: NFR-01)
* AC2. Given stand-in results with 26 minutes of downtime in the same week, when the query runs, then it reports 99.48 % (derived) and marks the week as missed. (source: NFR-01)
* AC3. Given downtime on a Sunday between 06:00 and 12:00 CET (stand-in: a planned maintenance), when the query runs, then it is not counted. The measurement period stays OPEN (OPN-302). (source: CS-21, OPN-302)

##### US-AZ-057 — Add the operations workbook and extra alerts

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Should  
Rank: 20 (from FT-AZ-20)  
Parent: FT-AZ-20  
Source: BR/NFR: none; CS-22, ES-26  
Release: azure-r3  

As an Order Desk team lead, I want one workbook and alerts on CPU, memory, database use and storage space, so that problems show before the 99.5 % target is at risk, in place of ping checks and a weekly Event Log look. (source: CS-22, ES-26)

Acceptance criteria:

* AC1. Given the alert rules, when they are written in Bicep, then thresholds are parameters with stand-in values, and `az bicep build` finishes with zero errors. (source: ES-26, ES-27)
* AC2. Given the workbook, when it is reviewed, then it shows the availability of US-AZ-056, the StockPilot exchange result of US-AZ-039 and the web app response time, with no new data source. (source: NFR-01, CS-10)

### EP-AZ-09 — Backup, recovery and disaster recovery

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Must  
Rank: 16 (best feature rank, FT-AZ-16)  
Parent: none  
Source: BR/NFR: NFR-06, NFR-08 (retention); CS-07, CS-23, ES-20  
Release: features land in `azure-r2` (design, restore test, retention check), `azure-r3` (`prd`) and one stays unplanned (secondary region, conditional)  

Meet the recovery point objective (RPO) of 1 hour and the recovery time objective (RTO) of 4 hours for order data (NFR-06), and keep the 7-year order audit data (NFR-08). Today the database is backed up in full every night and its log every 15 minutes, kept 35 days on a local backup appliance. The last disaster-recovery test was never done, and backups were restored manually twice in five years. (source: NFR-06, NFR-08, CS-07, CS-23)

**ASSUMPTION (ASM-514):** the short-term backup retention of the target starts at 35 days, the same as today. Owner: Ahmed Benali. (source: CS-07)

#### FT-AZ-16 — Backup and recovery design, restore test and retention check

Tags: nw-workshop, track-azure, azure-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 16  
Parent: EP-AZ-09  
Source: BR/NFR: NFR-06 (partly), NFR-08 (retention, partly); CS-07, CS-23, ES-20  
Release: azure-r2  

##### US-AZ-044 — Design backup and recovery to meet RPO 1 hour and RTO 4 hours

Tags: nw-workshop, track-azure, azure-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 16 (from FT-AZ-16)  
Parent: FT-AZ-16  
Source: BR/NFR: NFR-06; CS-07, CS-23, ES-20  
Release: azure-r2  

As the IT Manager, I want a backup and recovery design for the order database and the invoice storage, so that a loss of data can be undone within the RPO of 1 hour and the RTO of 4 hours. (source: NFR-06, CS-07)

**OPEN (OPN-503, owner Ahmed Benali):** is a secondary EU region needed to meet RTO 4 hours, or are in-region redundancy and backup enough? (source: NFR-06, ES-20)

Acceptance criteria:

* AC1. Given the chosen target (US-AZ-027), when the design is written, then it names the backup mechanism, the restore-point interval (at most 1 hour for the RPO), the retention (ASM-514) and the estimated restore time with its source. The size is about 54 GB at the end of May 2027 (derived) and 60 GB twelve months on (derived: 48 + 12 × 1, the figure used by MVE-AZ-01). The estimate is size in GB × 8,000 ÷ restore throughput in Mbit/s ÷ 3,600 + the fixed allowance in hours (derived, the method of M9 in `mve-azure.md`); with the stand-in 100 Mbit/s and 1.5 hours (ASM-309) it is about 2.7 hours at 54 GB (derived: 54 × 8,000 ÷ 100 ÷ 3,600 + 1.5) and about 2.8 hours at 60 GB (derived: 60 × 8,000 ÷ 100 ÷ 3,600 + 1.5). (source: NFR-06, CS-07, ASM-309, ASM-514)
* AC2. Given the estimated restore time is above 4 hours or the restore-point interval is above 1 hour, when the design is reviewed, then it names the feature that closes the gap (for example more redundancy) and sends its cost to the model of US-AZ-021. (source: NFR-06, C-04)
* AC3. Given any secondary region, when it is named, then it is in the EU and is added to the allowed list of US-AZ-002. (source: NFR-03, ES-20)

##### US-AZ-045 — Prepare the restore test and its result record

Tags: nw-workshop, track-azure, azure-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 16 (from FT-AZ-16)  
Parent: FT-AZ-16  
Source: BR/NFR: NFR-06; CS-23, CS-07  
Release: azure-r2  

As the IT Manager, I want a written restore test and a blank result record, so that recovery is proven in `tst` and not first tried in a real incident. (source: CS-23, NFR-06)

Acceptance criteria:

* AC1. Given the design of US-AZ-044, when the test is written, then it has the steps to restore the latest backup and a point in time into a new database, the measures (elapsed time against 4 hours, age of the last restorable point against 1 hour) and a blank result column. No result is invented. (source: NFR-06, ASM-504)
* AC2. Given the restore takes longer than 4 hours or the last restorable point is older than 1 hour, when the record is filled in, then the verdict is "fail" and the corrective action goes to US-AZ-044. (source: NFR-06)
* AC3. Given the data check of US-AZ-030, when the restore ends, then the same check runs between the restored copy and the source. (source: BR-13, CS-23)

##### US-AZ-046 — Check retention for the 7-year order audit data

Tags: nw-workshop, track-azure, azure-r2  
Type: Enabler  
MoSCoW: Must  
Rank: 16 (from FT-AZ-16)  
Parent: FT-AZ-16  
Source: BR/NFR: NFR-08 (retention, partly); CS-07, `database/001-schema.sql`  
Release: azure-r2  
Paired story (other track): PAIR-08, the `.NET` need is "audit coverage in code and SQL" (EP-NET-14). The link is OPN-14.  

As the IT Manager, I want the backup and retention settings checked against the 7-year audit data, so that the table `OrderAudit` (comment "kept for 7 years (NFR-08)") is not lost or purged by the move. (source: NFR-08, `database/001-schema.sql`)

**OPEN (OPN-504, owner Lena Varga):** is the live database enough to keep the 7 years of `OrderAudit`, or must backups also be kept for 7 years? (source: NFR-08)

Acceptance criteria:

* AC1. Given the target code, when searched, then it has no purge or archive job for `OrderAudit` (none exists in the repository today) and the short-term retention is at least 35 days. (source: NFR-08, ASM-514, CS-07)
* AC2. Given OPN-504 is unanswered, when the Bicep is written, then it has the parameter `longTermRetention` (stand-in value `P7Y`, off by default) and both answers build. (source: NFR-08)
* AC3. Given the audit rows of the sample data (stand-in), when the data check of US-AZ-030 runs after a restore, then every `OrderAudit` row is present. (source: NFR-08)

#### FT-AZ-21 — Production backup and recovery

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 21  
Parent: EP-AZ-09  
Source: BR/NFR: NFR-06, NFR-08 (retention); CS-07, CS-23  
Release: azure-r3  

##### US-AZ-058 — Configure `prd` backup and retention from the design

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 21 (from FT-AZ-21)  
Parent: FT-AZ-21  
Source: BR/NFR: NFR-06, NFR-08 (retention); CS-07  
Release: azure-r3  
Paired story (other track): PAIR-08 (see US-AZ-046).  

As the IT Manager, I want the `prd` database and invoice storage backed up as the design of US-AZ-044 says, so that production meets RPO 1 hour and RTO 4 hours from the first day. (source: NFR-06, CS-07)

Acceptance criteria:

* AC1. Given the `prd` parameter file, when the template is built, then the restore-point interval is at most 60 minutes, the short-term retention is at least 35 days (ASM-514), and the long-term retention follows the answer to OPN-504. `az bicep build` finishes with zero errors. (source: NFR-06, ASM-514, ES-27)
* AC2. Given a parameter value of 61 minutes or more for the restore-point interval (stand-in test file), when the parameter check runs, then it fails, because RPO is 1 hour. (source: NFR-06)
* AC3. Given the invoice storage, when the template is read, then deleted files stay recoverable for a retention parameter equal to the database retention. (source: CS-08, NFR-06)

##### US-AZ-059 — Write the disaster-recovery runbook and verify one restore in production

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Must  
Rank: 21 (from FT-AZ-21)  
Parent: FT-AZ-21  
Source: BR/NFR: NFR-06; CS-23, ES-20  
Release: azure-r3  

As the IT Manager, I want a runbook for the loss of the production database and one restore check in the first weeks after go-live, so that disaster recovery has been tried once, which it never has been at Northwind. (source: CS-23, NFR-06)

Acceptance criteria:

* AC1. Given the design of US-AZ-044, when the runbook is written, then it names who decides, the steps, the contacts and the target of 4 hours from the decision to Order Desk working again. (source: NFR-06)
* AC2. Given the first restore check ends with an elapsed time above 4 hours (stand-in result), when the verdict is set, then it is "fail" and the corrective action goes to US-AZ-044. No result is invented here. (source: NFR-06, ASM-504)
* AC3. Given the hypercare period of US-AZ-065, when the restore check is scheduled, then it is scheduled inside that period. (source: CS-23)

#### FT-AZ-27 — Secondary-region copy (conditional)

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Should  
Rank: 27  
Parent: EP-AZ-09  
Source: BR/NFR: NFR-06, NFR-03; ES-20  
Release: unplanned  

Reason not planned: it is needed only if OPN-503 says in-region redundancy and backup cannot meet RTO 4 hours. (source: NFR-06, ES-20)

##### US-AZ-071 — Add a secondary EU region copy of the order data if OPN-503 requires it

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Should  
Rank: 27 (from FT-AZ-27)  
Parent: FT-AZ-27  
Source: BR/NFR: NFR-06, NFR-03; ES-20, C-04  
Release: unplanned  

As the IT Manager, I want a secondary-region copy of the database in an EU region, so that a failure of the primary region still leaves a recovery inside 4 hours. (source: NFR-06, ES-20)

Acceptance criteria:

* AC1. Given the parameter `secondaryRegion` with an EU region (stand-in name in the test file), when the template is built, then it builds and the region is in the allowed list of US-AZ-002. (source: ES-20, NFR-03)
* AC2. Given a region outside the EU (stand-in `eastus`), when the check runs, then it fails. (source: NFR-03)
* AC3. Given the copy is added, when the cost model of US-AZ-021 is rerun, then the new total is compared with EUR 1,500 a month. (source: C-04)

### EP-AZ-10 — Cost control

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Must  
Rank: 9 (best feature rank, FT-AZ-09)  
Parent: none  
Source: BR/NFR: none; C-04, C-02, ES-24  
Release: features land in `azure-r1` (cost model) and `azure-r3` (`prd` budgets and alerts)  

Show that the platform fits the target run cost of EUR 1,500 a month for Order Desk and the portal, production plus one test environment (C-04), and keep it there. The experiment [MVE-AZ-01](./mve-azure.md) tests the fit; this epic turns its result into the cost model and the budgets. The Windows and SQL licence and Extended Security Updates (ESU) payments are not in the run-cost model; the saving is a separate question (OPN-15). (source: C-04, C-02, ES-24)

#### FT-AZ-09 — Cost model and C-04 evidence

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 9  
Parent: EP-AZ-10  
Source: BR/NFR: none; C-04, C-02, ES-23, ES-25, ES-26  
Release: azure-r1  

##### US-AZ-021 — Build the priced bill of materials for `prd` plus `tst`

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 9 (from FT-AZ-09)  
Parent: FT-AZ-09  
Source: BR/NFR: none; C-04, ES-25, ES-26, CS-07, CS-08  
Release: azure-r1  

As Marc Dubois, the sponsor, I want a priced list of every Azure service for `prd` and one `tst` environment, so that I can see whether the platform fits EUR 1,500 a month before anything is approved. (source: C-04, BC section 5)

The method and the thresholds are fixed in [mve-azure.md](./mve-azure.md) before any price is read. **ASSUMPTION (ASM-302):** thresholds not in the knowledge documents: the EUR 1,350 pass line (10 % margin on C-04, derived 0.9 × 1,500); exactly EUR 1,350 passes and exactly EUR 1,500 is mixed; a Bicep build still failing at the end of the time box is mixed; an unfinished line is inconclusive. Owner: Marc Dubois. **ASSUMPTION (ASM-303):** price basis: public Azure price list or calculator, euros, list prices, on the run date, with no discount, reservation or VAT. The one-off migration cost, tooling and support plans are out of the model. Owner: Marc Dubois. (source: C-04)

Acceptance criteria:

* AC1. Given the service categories of the bill of materials in [mve-azure.md](./mve-azure.md) and the data volumes (database 48 GB growing 1 GB a month; invoices 120 GB growing 2 GB a month), when each line is priced on a recorded date, then the model shows a total in euros a month for `prd` plus `tst`, and includes every ES-25 private endpoint and every ES-26 workspace and Application Insights item. (source: C-04, ES-25, ES-26, CS-07, CS-08)
* AC2. Given any line is unpriced or any requirement (NFR-01, NFR-06, private endpoints, StockPilot, invoice access) is unmapped, when the model is closed, then its status is "incomplete" and never "pass". (source: ASM-302, C-04)
* AC3. Given the log volume is not in any source, when the model is built, then it shows three volumes (low, base, high) as sensitivity and the base case decides the verdict (ASM-301, MVE-AZ-01). (source: ES-26)

##### US-AZ-022 — Record the C-04 verdict and the decision when the result is mixed or a fail

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Must  
Rank: 9 (from FT-AZ-09)  
Parent: FT-AZ-09  
Source: BR/NFR: none; C-04, ES-25, ES-26  
Release: azure-r1  

As Marc Dubois, I want a recorded verdict (pass, mixed or fail) against C-04 and, if needed, a decision on what to relax, so that `azure-r1` is approved on a known cost position. (source: C-04, ASM-202)

**ASSUMPTION (ASM-202):** An MVE outcome is an input to approving the release it rehearses and the release built on it. MVE-AZ-01 informs `azure-r1`. MVE-NET-01 rehearses `dotnet-r1`: a PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. An MVE is a gate inside its own track and never a wait on another track. Owner: Lena Varga. (source: ES-27, ES-31)

Acceptance criteria:

* AC1. Given the model of US-AZ-021, when the total is at or under EUR 1,350 and every requirement is mapped, then the verdict is "pass" and is written with its date. (source: ASM-302, C-04)
* AC2. Given a total above EUR 1,350 and at or under EUR 1,500, or above EUR 1,500 (stand-in totals), when the verdict is set, then it is "mixed" or "fail" and the record lists what could be relaxed (C-04, NFR-01, NFR-06, ES-25, ES-26 on `tst`) as an OPEN decision for Marc Dubois and Ahmed Benali (OPN-303). It never relaxes one itself. (source: OPN-303, C-04)
* AC3. Given the verdict, when `azure-r1` is reviewed, then the verdict is cited as an input to its approval and no other track's result is needed. (source: ASM-202, ES-31)

##### US-AZ-023 — Show the saving from stopping the old licences and ESU payments

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Should  
Rank: 9 (from FT-AZ-09)  
Parent: FT-AZ-09  
Source: BR/NFR: none; C-02, C-04  
Release: azure-r1  

As Marc Dubois, I want today's yearly cost of the data centre, the Windows and SQL licences and ESU compared with the Azure run cost, so that the business can see the saving that C-02 is about. (source: C-02, C-04)

**OPEN (OPN-15, owner Marc Dubois):** current annual cost of the data centre, Windows and SQL licences and ESU, to show a saving against C-04. (source: C-02, C-04)

Acceptance criteria:

* AC1. Given the figures of OPN-15 (stand-in: placeholders `[A]`, `[B]`), when the comparison is made, then it shows the monthly difference as `([A] ÷ 12) − Azure total` (derived) with the date of each figure. (source: C-04, C-02)
* AC2. Given OPN-15 is unanswered, when the story is reviewed, then the comparison says "not computed" and holds no number. A number from outside the sources is never entered. (source: ES-03)

#### FT-AZ-22 — Budgets and cost alerts

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Should  
Rank: 22  
Parent: EP-AZ-10  
Source: BR/NFR: none; C-04, ES-24  
Release: azure-r3  

##### US-AZ-060 — Set budgets and alerts for `prd` and `tst`

Tags: nw-workshop, track-azure, azure-r3  
Type: Enabler  
MoSCoW: Should  
Rank: 22 (from FT-AZ-22)  
Parent: FT-AZ-22  
Source: BR/NFR: none; C-04, ES-24  
Release: azure-r3  

As Marc Dubois, I want a budget of EUR 1,500 a month for the platform with alerts as it fills, so that a cost overrun is seen early. (source: C-04)

**ASSUMPTION (ASM-516):** the alert thresholds are 50 %, 80 % and 100 % of the budget, as stand-in values (EUR 750, EUR 1,200 and EUR 1,500, derived). Owner: Marc Dubois. (source: C-04)

Acceptance criteria:

* AC1. Given the budget parameter 1500 (euros a month) and the thresholds of ASM-516, when the Bicep is built, then there are three alert thresholds and the recipients are a parameter with a stand-in address. (source: C-04, ES-27)
* AC2. Given a parameter file with a budget above 1500, when the review check runs, then it fails until the product owner confirms the change, because C-04 sets the target. (source: C-04)
* AC3. Given the scope of the budget, when it is read, then it filters by the tag `costCenter` and covers `prd` plus one `tst`, the scope of C-04. (source: ES-24, C-04)

### EP-AZ-11 — Deployment pipeline (design)

Tags: nw-workshop, track-azure  
Type: Enabler  
MoSCoW: Should  
Rank: 10 (best feature rank, FT-AZ-10)  
Parent: none  
Source: BR/NFR: none; CS-19, ES-22, ES-27, C-06  
Release: features land in `azure-r1`  

Today there is no automated build or deployment: a developer publishes from Visual Studio to a file share and an administrator copies the files to `NWWEB01`. This epic designs the deploy side only (infrastructure and release), without running it. The build and test side is the `.NET` track's. (source: CS-19, ES-27)

#### FT-AZ-10 — Deployment pipeline design

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Should  
Rank: 10  
Parent: EP-AZ-11  
Source: BR/NFR: none; CS-19, ES-22, ES-27, C-06  
Release: azure-r1  

##### US-AZ-024 — Design the deploy pipeline stages

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Should  
Rank: 10 (from FT-AZ-10)  
Parent: FT-AZ-10  
Source: BR/NFR: none; CS-19, ES-22, ES-27, C-06  
Release: azure-r1  
Paired story (other track): PAIR-06, the `.NET` need is "continuous-integration build and test" (EP-NET-05). The link is OPN-506.  

As the IT Manager, I want a design for a deploy pipeline with the stages validate, review, `tst` and `prd`, so that a change to infrastructure or the application reaches an environment in a repeatable and approved way. (source: CS-19, ES-22)

**OPEN (OPN-506, owner Ahmed Benali):** what does the `.NET` build hand to the deploy pipeline (artefact name and format)? (source: CS-19)

Acceptance criteria:

* AC1. Given the design, when it is read, then each stage has an input, a check and an approver: validate (`az bicep build`, the no-secret search and the naming and tag checks), review (a human), `tst`, and `prd`. Stages that deploy are marked "later, human-gated" (ES-27). (source: ES-22, ES-27)
* AC2. Given a change that fails the validate stage (stand-in: a template with a literal password), when the design is followed, then no later stage starts. (source: NFR-05)
* AC3. Given the application artefact is not defined yet, when the design is reviewed, then the artefact is a parameter with the stand-in `orderdesk-web.zip`, and the design uses no container or Kubernetes (C-06). (source: OPN-506, C-06, ES-21)

##### US-AZ-025 — Design the pipeline identity so that no secret is stored

Tags: nw-workshop, track-azure, azure-r1  
Type: Enabler  
MoSCoW: Should  
Rank: 10 (from FT-AZ-10)  
Parent: FT-AZ-10  
Source: BR/NFR: NFR-05; ES-17, ES-25, ES-22  
Release: azure-r1  
Paired story (other track): PAIR-06 (see US-AZ-024).  

As the IT Manager, I want the pipeline to deploy with a federated identity per environment and not a stored password, so that NFR-05 holds for the pipeline as well. (source: NFR-05, ES-17)

Acceptance criteria:

* AC1. Given the design, when it is read, then the `tst` and `prd` identities are separate and neither stores a password or key. (source: NFR-05)
* AC2. Given the `tst` identity, when its permission is listed, then it has no right on `prd`. (source: ES-25)
* AC3. Given a `prd` deployment, when the design is read, then it needs a recorded human approval. (source: ES-27)

### EP-AZ-12 — Cutover and decommission

Tags: nw-workshop, track-azure  
Type: Feature  
MoSCoW: Must  
Rank: 23 (best feature rank, FT-AZ-23)  
Parent: none  
Source: BR-13, SM-07; C-01, C-02, CS-21  
Release: features land in `azure-r3`  

Move production to Azure inside a Sunday window, check the first StockPilot night run, switch off the two old servers `NWWEB01` and `NWSQL01`, and leave Lyon before the lease ends on 30 June 2027. The target window is Sunday 30 May 2027, with Sundays 13, 20 and 27 June 2027 as fallbacks (ASM-22). **ASSUMPTION (ASM-11):** only `NWWEB01` and `NWSQL01` count for SM-07 (baseline 2). Owner: Ahmed Benali. (source: BR-13, C-01, SM-07, CS-21)

#### FT-AZ-23 — Production cutover

Tags: nw-workshop, track-azure, azure-r3  
Type: Feature  
MoSCoW: Must  
Rank: 23  
Parent: EP-AZ-12  
Source: BR-13; C-01, CS-21, CS-10  
Release: azure-r3  

Acceptance of the stories in this feature is by the execution record, which is a later, human-gated step (ASM-504). In this workshop each story is accepted when its checklist, rules and evidence template are reviewed. (source: ES-27)

##### US-AZ-061 — Announce the freeze and the window to everyone affected

Tags: nw-workshop, track-azure, azure-r3  
Type: Feature  
MoSCoW: Must  
Rank: 23 (from FT-AZ-23)  
Parent: FT-AZ-23  
Source: BR-13; CS-21, CS-03, CS-28  
Release: azure-r3  

As Lena Varga, I want every affected person told about each cutover window and what they cannot do during it, so that staff keep working through the move. (source: BR-13, CS-03)

Those affected are the 38 Order Desk staff and about 45 other internal users (CS-03), the 8 warehouse supervisors in Antwerp (CS-28) and Finance. (source: CS-03, CS-28, BC section 5)

Acceptance criteria:

* AC1. Given the target window, when the notice is written, then it states the date (30 May 2027 target), the start and end times (06:00 to 12:00 CET), what is unavailable, what staff do instead, and a contact. (source: CS-21, ASM-22)
* AC2. Given the cutover moves to a fallback Sunday (13, 20 or 27 June 2027), when the notice is reissued, then it carries the new date and the same fields. (source: ASM-22)
* AC3. Given the StockPilot night run after the window, when the notice to the warehouse is written, then it names Pieter Janssens as contact and states that the file contract does not change. (source: C-03, BC section 5)

##### US-AZ-062 — Execute the production cutover inside the Sunday window

Tags: nw-workshop, track-azure, azure-r3  
Type: Feature  
MoSCoW: Must  
Rank: 23 (from FT-AZ-23)  
Parent: FT-AZ-23  
Source: BR-13; C-01, CS-21, NFR-01  
Release: azure-r3  

As the IT Manager, I want the production database, invoices and web app switched to Azure inside Sunday 06:00 to 12:00 CET, so that Order Desk staff work from Azure from Monday 06:00 and planned downtime stays inside the window. (source: BR-13, CS-21, NFR-01)

Acceptance criteria:

* AC1. Given an approved runbook (US-AZ-032), a passing rehearsal record (US-AZ-033) and the data checks (US-AZ-030 and US-AZ-043), when the window opens, then every step ends and every go/no-go point passes before 12:00 CET, and the DNS switch of US-AZ-050 is the last step. (source: BR-13, CS-21)
* AC2. Given any go/no-go point fails (stand-in: a data check mismatch), when the runbook is followed, then the rollback returns to `NWWEB01` and `NWSQL01`, staff work on them from Monday 06:00, and the next fallback Sunday is chosen under US-AZ-064. (source: BR-13, C-01)
* AC3. Given the switch is done, when the old database is checked, then `NWSQL01` is set to read-only so orders are not written in two places. (source: BR-13, CS-07)

##### US-AZ-063 — Verify the first StockPilot night run after the cutover

Tags: nw-workshop, track-azure, azure-r3  
Type: Feature  
MoSCoW: Must  
Rank: 23 (from FT-AZ-23)  
Parent: FT-AZ-23  
Source: BR-13; C-03, CS-10  
Release: azure-r3  
Paired story (other track): PAIR-09 (see US-AZ-034). The link is OPN-14 and OPN-18.  

As an Order Desk team lead, I want the first 02:00 run after the switch checked before staff start at 06:00 on Monday, so that Picking and Shipped statuses keep arriving. (source: CS-10, BR-13)

Acceptance criteria:

* AC1. Given the cutover ended on Sunday, when the 02:00 run of Monday finishes, then the file `orders_<yyyymmdd>.csv` is on the Antwerp SFTP server in the agreed format and `shipments.csv` is imported, and Pieter Janssens or the IT team confirms it before 06:00 CET. (source: CS-10, C-03)
* AC2. Given the file is missing or the import is rejected (stand-in: the alert of US-AZ-039 fires), when the check runs, then the runbook step "run the exchange by hand" is followed and no confirmed order is lost, because an order keeps `Status = 1` until it is exported. (source: `database/003-stockpilot-exchange.sql`, C-03)
* AC3. Given the old SQL Server Agent job "NW - StockPilot nightly" on `NWSQL01`, when the cutover step list is read, then the job is disabled before the switch, so that two systems never export the same orders. (source: CS-10)

##### US-AZ-064 — Set the rules for using a fallback window

Tags: nw-workshop, track-azure, azure-r3  
Type: Feature  
MoSCoW: Must  
Rank: 23 (from FT-AZ-23)  
Parent: FT-AZ-23  
Source: BR-13; C-01, CS-21  
Release: azure-r3  

As Marc Dubois, I want written rules for when to use a fallback Sunday and what happens if all of them are used, so that the lease end of 30 June 2027 is met or the risk is escalated in time. (source: C-01, ASM-22)

Acceptance criteria:

* AC1. Given a failed attempt on 30 May 2027, when the rules are followed, then the next window is Sunday 13 June 2027, then 20 June, then 27 June, and no window is on another day or inside business hours. (source: ASM-22, BR-13, NFR-01)
* AC2. Given the attempt of 27 June 2027 fails, when the rules are followed, then the matter goes to Marc Dubois at once as a decision about the lease end. The rules list no option as a fact. (source: C-01)
* AC3. Given a fallback is used, when the rehearsal evidence is checked, then it is reviewed again for what the failure showed. (source: BR-13)

#### FT-AZ-24 — Decommission and exit from Lyon

Tags: nw-workshop, track-azure, azure-r3  
Type: Feature  
MoSCoW: Must  
Rank: 24  
Parent: EP-AZ-12  
Source: BR-13, SM-07; C-01, C-02  
Release: azure-r3  

##### US-AZ-065 — Support production after go-live

Tags: nw-workshop, track-azure, azure-r3  
Type: Feature  
MoSCoW: Must  
Rank: 24 (from FT-AZ-24)  
Parent: FT-AZ-24  
Source: BR-13; NFR-01, CS-10, CS-22  
Release: azure-r3  

As an Order Desk team lead, I want a named support roster and a daily check after go-live, so that early problems are fixed before the old servers are switched off. (source: BR-13, NFR-01)

**OPEN (OPN-509, owner Marc Dubois):** how long must hypercare last after go-live, and who staffs it? The sources give no duration. (source: C-01)

Acceptance criteria:

* AC1. Given the hypercare period, when the checklist is written, then each morning it checks the availability query of US-AZ-056, the StockPilot exchange result of US-AZ-039 and open alerts, and names the owner. (source: NFR-01, CS-10)
* AC2. Given a serious problem in the period, when the runbook is read, then it says who decides, and states that the old servers stay available until the hypercare ends. (source: BR-13)
* AC3. Given the end of the period, when the story is reviewed, then it ends before the stop date of US-AZ-067, which is at the latest 30 June 2027. (source: C-01)

##### US-AZ-066 — Check that nothing still depends on Lyon and remove the VPN

Tags: nw-workshop, track-azure, azure-r3  
Type: Feature  
MoSCoW: Must  
Rank: 24 (from FT-AZ-24)  
Parent: FT-AZ-24  
Source: BR-13; C-01, CS-09, CS-10, CS-11, CS-12  
Release: azure-r3  

As the IT Manager, I want a checklist of everything that still uses the Lyon data centre, so that nothing stops working on 30 June 2027. (source: C-01, CS-09)

The list starts with: the database `NWSQL01`, its Windows task that syncs files to the Antwerp SFTP server, the file share `\\NWFS01\invoices`, the relay `smtp.northwind.local`, the VPN between Lyon and Antwerp, and the Active Directory and Entra Connect that synchronise accounts. (source: CS-07, CS-08, CS-09, CS-12, `database/003-stockpilot-exchange.sql`)

**OPEN (OPN-510, owner Ahmed Benali):** do the Active Directory domain controllers and the Entra Connect server run in the Lyon data centre, and what replaces them by 30 June 2027? The sources do not say. (source: CS-04, CS-09)

Acceptance criteria:

* AC1. Given the checklist, when it is complete, then each item has an owner, a replacement and a date before 30 June 2027. (source: C-01)
* AC2. Given an item with no replacement (stand-in: the relay `smtp.northwind.local`), when the checklist is reviewed, then the story is not accepted and the item is raised as an OPEN item. (source: C-01, OPN-04)
* AC3. Given the checklist is signed, when the Bicep is changed, then the Lyon VPN of US-AZ-008 and US-AZ-047 is removed from the code and the Antwerp connection is unchanged (US-AZ-048). (source: C-01, C-03)

##### US-AZ-067 — Switch off `NWWEB01` and `NWSQL01` and confirm SM-07 is 0

Tags: nw-workshop, track-azure, azure-r3  
Type: Feature  
MoSCoW: Must  
Rank: 24 (from FT-AZ-24)  
Parent: FT-AZ-24  
Source: SM-07, C-02, NFR-08, NFR-03; C-01, CS-06, CS-07  
Release: azure-r3  

As Marc Dubois, I want the two servers that are past end of support switched off by 30 June 2027, so that the measure SM-07 goes from 2 to 0. (source: SM-07, C-02)

**OPEN (OPN-07, owner Ahmed Benali):** SM-07 baseline: do `NWFS01` and the SFTP host count as servers past end of support? (source: SM-07)

Acceptance criteria:

* AC1. Given the hypercare has ended and the checklist of US-AZ-066 is signed, when `NWWEB01` and `NWSQL01` are switched off, then the count of production servers past end of support is 0 and the date and evidence (the two server names, state off) are recorded. (source: SM-07, ASM-11)
* AC2. Given the answer to OPN-07 is yes for `NWFS01` or the SFTP host (stand-in), when SM-07 is reported, then both counts are shown (two servers, and the larger count). (source: SM-07, OPN-07)
* AC3. Given the old database holds order data, when it is switched off, then a final full backup is kept in EU storage under the retention of OPN-504 before the server is retired. (source: NFR-08, NFR-03)

##### US-AZ-068 — Record the end of the extended security update payments

Tags: nw-workshop, track-azure, azure-r3  
Type: Feature  
MoSCoW: Must  
Rank: 24 (from FT-AZ-24)  
Parent: FT-AZ-24  
Source: C-02, SM-07  
Release: azure-r3  

As Marc Dubois, I want written evidence of the date on which the paid Extended Security Updates for Windows Server 2012 R2 and SQL Server 2014 stop, so that C-02 is shown as met. (source: C-02)

Acceptance criteria:

* AC1. Given the two servers are off, when the evidence is written, then it states the stop date of the ESU payments for both products and who confirmed it. (source: C-02)
* AC2. Given the stop date is after 30 June 2027 (stand-in), when the evidence is reviewed, then the story is not accepted, and the reason is raised as an OPEN item to Marc Dubois. (source: C-02, C-01)

## 5. Items not yet planned

These items carry only the track tag and no release tag. They stay unplanned until the question that blocks them is answered. (source: ES-31)

| Feature | Story | Epic | MoSCoW | Rank | Why it is not planned | What plans it |
|---|---|---|---|---|---|---|
| FT-AZ-25 Azure side of customer identity | US-AZ-069 | EP-AZ-07 | Must | 25 | The customer identity provider is not decided (OQ-01). It does not block `dotnet-r2`, which uses a stand-in. | OPN-06 and OPN-201 answered, then Lena Varga and Ahmed Benali assign a release. |
| FT-AZ-26 Outbound e-mail path from Azure | US-AZ-070 | EP-AZ-02 | Could | 26 | BR-09 is a Could in `dotnet-r3` and the relay and sending questions are open. | OPN-04, OPN-11 and OPN-16 answered. |
| FT-AZ-27 Secondary-region copy (conditional) | US-AZ-071 | EP-AZ-09 | Should | 27 | Needed only if in-region redundancy cannot meet RTO 4 hours. | OPN-503 answered "yes". |

Not Azure items (shown only so the reader knows where they are): BR-01 to BR-12, NFR-02, NFR-07, C-05 and SM-01 to SM-04 are in [backlog-dotnet.md](./backlog-dotnet.md). BA-03 identifiers are out of scope here. (source: BC section 4, ES-06)

## 6. Assumptions table

Owner can confirm each one. IDs up to 24 and the 200s and 300s are reused unchanged (copied from the research artifact, [product-requirements.md](./product-requirements.md) and [mve-azure.md](./mve-azure.md)). IDs 501 to 518 are new in this file. ASM-701 is copied unchanged from [backlog.md](./backlog.md). (source: ES-03)

| ID | Assumption | Owner |
|---|---|---|
| ASM-01 | **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | Lena Varga |
| ASM-02 | Code changes go to `track-dotnet`; hosting, data, network and IaC go to `track-azure`; shared needs are split per ES-30. | Ahmed Benali |
| ASM-04 | Staff Entra sign-in is a `track-dotnet` story; the Azure-side prerequisites are `track-azure` stories. | Ahmed Benali |
| ASM-05 | `track-azure` owns invoice and SMTP connectivity and storage; `track-dotnet` owns code. | Ahmed Benali, Julien Moreau |
| ASM-07 | The availability, recovery, private-endpoint and observability set is affordable within C-04 (unvalidated; MVE-AZ-01). | Ahmed Benali |
| ASM-08 | Cutover (48 GB database, optional 120 GB share) fits the Sunday 06:00 to 12:00 window. | Ahmed Benali |
| ASM-10 | Provisional load model: portal peak of about 10 % of 1,150 active customers at once (about 115) plus the 60 internal peak users (CS-03), about 175 at once. A placeholder, not a source figure. | Ahmed Benali |
| ASM-11 | Only NWWEB01 and NWSQL01 count for SM-07 (baseline 2). | Ahmed Benali |
| ASM-13 | Enabler stories trace to CS and ES items; the traceability table shows "no BR/NFR" for them. | Lena Varga |
| ASM-14 | Git tags `product/<track>-r<n>` are written as "pending approval"; none is created (the folder is not a Git repository). | Lena Varga |
| ASM-19 | Release dates are indicative. | Marc Dubois, Lena Varga |
| ASM-20 | The folder year in `\\NWFS01\invoices\{year}` is the invoice year; the code uses the order year. | Julien Moreau |
| ASM-21 | The Azure SQL target (Database or Managed Instance) is chosen by a decision record in `docs/architecture/`; compatibility is not proven in the sources. | Ahmed Benali |
| ASM-22 | The cutover target is no later than the 30 May 2027 Sunday window, leaving 13, 20 and 27 June 2027 as fallbacks. | Marc Dubois, Ahmed Benali |
| ASM-202 | An MVE outcome is an input to approving the release it rehearses and the release built on it. MVE-AZ-01 informs `azure-r1`. MVE-NET-01 rehearses `dotnet-r1`: a PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. An MVE is a gate inside its own track and never a wait on another track. | Lena Varga |
| ASM-301 | The Log Analytics ingest volume is not in any source. The runner states three volumes (low, base, high) in gigabytes per month before reading prices. | Ahmed Benali |
| ASM-302 | Thresholds not in the knowledge documents: the EUR 1,350 pass line (10 % margin on C-04, derived 0.9 × 1,500); exactly EUR 1,350 passes and exactly EUR 1,500 is mixed; a Bicep build still failing at the end of the time box is mixed; an unfinished line is inconclusive. | Marc Dubois |
| ASM-303 | Price basis: public Azure price list or calculator, euros, list prices, on the run date, with no discount, reservation or VAT. The one-off migration cost, tooling and support plans are out of the model. | Marc Dubois |
| ASM-305 | The service categories in the bill of materials and the starting sizes from today's servers (`NWWEB01`, `NWSQL01`) are a candidate set for pricing, not a platform or size decision. The `tst` environment is sized at the minimum that runs the same services. | Ahmed Benali |
| ASM-307 | `az bicep build` only compiles. Fetching published modules (for example AVM) from a public registry is a read, not a deployment, and is acceptable under ES-27. If the owner disagrees, plain resource declarations are used. | Ahmed Benali |
| ASM-308 | "02:00" in the StockPilot job (CS-10) means Central European local time, the time zone of the data-centre server, which the sources do not state. | Ahmed Benali |
| ASM-309 | Restore-time inputs for M9: no published restore throughput exists on the Microsoft Learn pages read (retrieved 2026-11-25), which give only factors and "Most database restores finish in less than 12 hours" (Managed Instance page; not described as an SLA; the SQL Database page gives no figure). The stand-in values are a sustained restore throughput of 100 megabits per second and a fixed allowance of 1.5 hours (detection, decision, log replay, connection switch, application check), and a size of 54 GB at the end of May 2027 (derived: 48 + 6 × 1) and 60 GB twelve months on (derived: 48 + 12 × 1). The runner may replace them before the run, not after. | Ahmed Benali |
| ASM-501 | The web tier runs on Azure App Service, with HTTPS only and a minimum TLS version of 1.2. Platform knowledge, not in the sources; a decision record in `docs/architecture/` confirms or changes it. | Ahmed Benali |
| ASM-502 | The database assessment is a desk exercise on the scripts in `database/`, plus read-only schema metadata (no row data) from `NWSQL01` if the owner allows it. | Ahmed Benali |
| ASM-503 | The planning allowance for steps inside the Sunday window is 4 hours (6 hours minus a margin of one third, derived), and the stand-in bandwidth for transfer estimates is 100 Mbit/s until OPN-305 is answered. | Ahmed Benali |
| ASM-504 | This workshop deploys nothing, so a story whose full proof would need a running Azure resource is accepted at design level: the artefact (Bicep code, runbook, test script, decision record) is reviewed and validated locally, and the criterion names its test double or stand-in value. Running it in a real `tst` environment is a later, human-gated step. | Lena Varga |
| ASM-505 | The StockPilot failure alert fires when no successful export is logged within 60 minutes after the scheduled time (stand-in value). | Ahmed Benali |
| ASM-506 | The current export file has no header row, because `bcp ... queryout` writes none. Not verified against a real file. | Ahmed Benali (with Pieter Janssens as warehouse contact) |
| ASM-507 | The file server `NWFS01` is in the Lyon data centre and leaves with it, so reading invoices over the VPN is at best a transition until 30 June 2027. The sources do not say where it stands. | Ahmed Benali |
| ASM-508 | An enabler story that directly realises an NFR lists that NFR in its `Source:` line. An enabler that realises no BR or NFR shows `BR/NFR: none` (ASM-13). | Lena Varga |
| ASM-509 | The address ranges in the Bicep parameters are placeholders: `10.250.0.0/16` for `tst` and `10.251.0.0/16` for `prd`. | Ahmed Benali |
| ASM-510 | Azure hosts and Azure SQL Database default to UTC; Azure SQL Managed Instance lets the owner set a time zone. Platform knowledge, not verified from the sources. | Ahmed Benali |
| ASM-511 | The Azure import job writes the audit row `Status:Shipped` only for an order whose status it changed. The current script writes one for every order in the file. The difference is a proposed fix, confirmed or reverted by OPN-14. | Ahmed Benali |
| ASM-512 | At least one complete rehearsal in `tst` is done before the production cutover, and a second one if the first overruns. | Ahmed Benali |
| ASM-513 | Resource abbreviations other than `app` (given in ES-23) follow the abbreviation list published by Microsoft, and platform naming limits apply (for example, a storage account name has only lowercase letters and digits and 3 to 24 characters). Platform knowledge, not in the sources. | Ahmed Benali |
| ASM-514 | The short-term backup retention of the target starts at 35 days, the same as today (CS-07). | Ahmed Benali |
| ASM-515 | The Log Analytics retention is 30 days, as a stand-in parameter. | Ahmed Benali |
| ASM-516 | The budget alert thresholds are 50 %, 80 % and 100 % of the budget (EUR 750, EUR 1,200 and EUR 1,500, derived), as stand-in values. | Marc Dubois |
| ASM-517 | App registrations are created in the Entra tenant by a tenant administrator (the portal or Microsoft Graph), not by the Bicep skeleton. | Ahmed Benali |
| ASM-518 | The DNS time-to-live is lowered to 300 seconds before the cutover window, as a stand-in value. | Ahmed Benali |
| ASM-701 | A story carries its own MoSCoW line, which is never higher than its feature's. In `backlog-dotnet.md` every story equals its feature (76 of 76); in `backlog-azure.md` three stories are one step lower (US-AZ-012, US-AZ-023, US-AZ-057, each Should under a Must feature). This index reads both files as they are. | Lena Varga |
| ASM-901 | Windows authentication against the on-premises Active Directory domain `NORTHWIND` (CS-04) may not work from an Azure platform-service host without further setup, for example a change of sign-in. This is not verified. | Ahmed Benali |

## 7. OPEN table

Each question has the person who can answer it. IDs up to 19, 201 and the 300s are reused unchanged. IDs 501 to 510 are new in this file. OPN-601 is copied unchanged from [backlog-dotnet.md](./backlog-dotnet.md) and OPN-701 from [backlog.md](./backlog.md); both name the time-handling question that OPN-505 also asks. (source: ES-04)

| ID | Open question | Owner |
|---|---|---|
| OPN-01 | **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | Lena Varga |
| OPN-02 | Who owns CS-13 to CS-17 and Entra staff sign-in changes? Must `azure-r1` run the existing .NET Framework 4.8 build unmodified? Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-03 | Where does the 20-customer portal pilot (`dotnet-r2`) run: on the on-premises `NWWEB01`, in the `azure-r1` test environment, or in `azure-r3` production? May the pilot depend on the Azure test environment, and what is the Azure cutover date inside Q2 2027? The `dotnet-r2` stories need no hosting to be built and verified; the answer sets the pilot date. | Marc Dubois, Ahmed Benali |
| OPN-04 | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? | Ahmed Benali, Julien Moreau |
| OPN-06 | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) |
| OPN-07 | SM-07 baseline: do `NWFS01` and the SFTP host count as servers past end of support? | Ahmed Benali |
| OPN-08 | Real peak concurrency and request profile for the portal (NFR-01 and NFR-02 tests). | Ahmed Benali |
| OPN-09 | Which tool receives the published backlog (Azure DevOps, GitHub or Jira, ES-39) and which participant prefix applies (ES-28)? | Lena Varga |
| OPN-11 | Should the Shipped e-mail (BR-09) use the existing relay or a new service? | Ahmed Benali |
| OPN-12 | Cross-track, `track-azure` from `track-dotnet`: which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-14 | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). | Ahmed Benali |
| OPN-15 | Current annual cost of the data centre, Windows and SQL licences and ESU, to show a saving against C-04. | Marc Dubois |
| OPN-16 | CS-12 says order confirmations go through the SMTP relay, but no code in `src/` sends mail. Which system sends them, and does BR-09 reuse it? | Ahmed Benali |
| OPN-18 | Hosting of the Antwerp-side SFTP and sync after the SQL host disappears (the sync is a Windows task on `NWSQL01` today), and the owner of the exact file contract. | Ahmed Benali (with Pieter Janssens as warehouse contact) |
| OPN-19 | The invoice-year rule (see ASM-20), and whether the finance system can write to Azure storage. | Julien Moreau |
| OPN-201 | Once OPN-06 is answered, which release carries the Azure side of customer identity? It is unplanned today. | Ahmed Benali |
| OPN-302 | What is the measurement period for NFR-01 (week, month, year), and do planned maintenance outside business hours count? | Ahmed Benali |
| OPN-303 | If the result is mixed or a fail, which may be relaxed or raised: C-04, NFR-01, NFR-06, ES-25 or ES-26 on `tst`? This is not answered in advance. | Marc Dubois (cost), with Ahmed Benali (design) |
| OPN-305 | What is the usable bandwidth from Lyon to Azure for the cutover? Only the Lyon-to-Antwerp VPN is described. | Ahmed Benali |
| OPN-501 | Which public host names will Order Desk and, later, the portal use in `tst` and `prd`, and who manages the domain? | Ahmed Benali |
| OPN-502 | What are the values of the tags `owner` and `costCenter`? The sources name the tags but not the values. | Ahmed Benali (`owner`); Marc Dubois (`costCenter`) |
| OPN-503 | Is a secondary EU region needed to meet RTO 4 hours, or are in-region redundancy and backup enough? | Ahmed Benali |
| OPN-504 | Is the live database enough to keep the 7 years of `OrderAudit`, or must backups also be kept for 7 years? | Lena Varga |
| OPN-505 | If the target database stays in UTC, who changes the code that uses `DateTime.Now` and `GETDATE()` (a `track-dotnet` change), and in which release? See also OPN-601 (track-dotnet, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. | Ahmed Benali |
| OPN-506 | What does the `.NET` build hand to the deploy pipeline (artefact name and format)? | Ahmed Benali |
| OPN-507 | Which address ranges do Lyon and Antwerp use, so the Azure ranges do not overlap them? | Ahmed Benali |
| OPN-508 | When no order qualifies for the StockPilot export, must the job still write an empty file, or no file? The reaction of StockPilot is not in the sources. | Pieter Janssens |
| OPN-509 | How long must hypercare last after go-live, and who staffs it? The sources give no duration. | Marc Dubois |
| OPN-510 | Do the Active Directory domain controllers and the Entra Connect server run in the Lyon data centre, and what replaces them by 30 June 2027? The sources do not say. | Ahmed Benali |
| OPN-601 | Does the price-agreement validity check (the database function `GETDATE()` in `SqlOrderDeskStore`) stay on database time, or does the application supply "today", and who changes it? Pricing results must not change (CS-20). See also OPN-505 (track-azure, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. | Ahmed Benali |
| OPN-701 | OPN-505 and OPN-601 ask the same question and now cross-refer; should they be merged into one item with one owner? | Ahmed Benali |

### 7.1 Cross-reference: direction of the cross-track OPEN items

The direction wording is the wording of section 8 of [backlog.md](./backlog.md), which lists all 13 cross-track OPEN items of both tracks; only the items that an Azure release file lists are repeated here. "`track-X` to `track-Y`" and "`track-X` from `track-Y`" both mean that track X needs the answer that track Y holds; "both" means each track needs the other. These items are not conditions: no Azure release waits for another track. (source: ES-31)

| OPN | Cross-reference: direction only, as written in backlog.md section 8 | Listed in |
|---|---|---|
| OPN-02 | `track-azure` and `track-dotnet` | `azure-r1`, `azure-r3` |
| OPN-03 | `track-dotnet` to `track-azure` | `azure-r1`, `azure-r3` |
| OPN-04 | `track-dotnet` to `track-azure` (`azure-r2`, `azure-r3`); `track-dotnet` from `track-azure` (`dotnet-r3`) | `azure-r2`, `azure-r3` |
| OPN-06 | `track-azure` and `track-dotnet` | `azure-r2` |
| OPN-12 | `track-azure` from `track-dotnet` | `azure-r1`, `azure-r3` |
| OPN-14 | `track-azure` and `track-dotnet` | `azure-r2` |
| OPN-18 | `track-azure` (Azure only, listed for information) | `azure-r2` |
| OPN-19 | `track-dotnet` to `track-azure` (`azure-r2`); `track-dotnet` and `track-azure` (`dotnet-r3`) | `azure-r2` |
| OPN-201 | `track-azure` from `track-dotnet` | `azure-r3` |
| OPN-505 | `track-azure` to `track-dotnet` | `azure-r2` |
| OPN-506 | `track-azure` and `track-dotnet` (`azure-r1`); `track-azure` from `track-dotnet` (`dotnet-r1`) | `azure-r1` |

(source: ES-31)

## 8. Coverage of identifiers by story

Input for [traceability.md](./traceability.md). Only identifiers that the Azure track covers are listed. The status words are those of [traceability.md](./traceability.md) (section 1): **Covered**, **Partly covered** and **Not covered**. A story is listed when its `Source:` line cites the identifier; the lists follow the `Source:` lines. Where this track shares an identifier with `track-dotnet`, the row says "Azure part", and the status is that of the whole identifier in traceability.md. Story numbers are `US-AZ-nnn`. (source: ES-06)

| Identifier | Planned stories | Unplanned stories | Status (as in traceability.md) | What is covered, and what is not |
|---|---|---|---|---|
| BR-04 (Azure part) | `azure-r2`: 039 (supporting) | none | Partly covered | US-AZ-039 alerts when the nightly StockPilot exchange fails. It supports the status being current but does not make BR-04 covered on its own: BR-04 is carried by `track-dotnet`; see ASM-01 and OPN-01. |
| BR-13 | `azure-r2`: 026 to 039, 043. `azure-r3`: 047, 048, 050, 061 to 066 | none | Covered | Staff keep working through the move; planned downtime inside the Sunday window; StockPilot file contract unchanged. Rehearsed in `azure-r2`; the production cutover is in `azure-r3`. |
| NFR-01 | `azure-r1`: 010, 012, 020. `azure-r2`: 032. `azure-r3`: 049, 051, 056, 062, 065 | none | Covered | 99.5 % Monday to Saturday 06:00 to 20:00 CET. Design in `azure-r1`, cutover runbook in `azure-r2`, production hosting and measure in `azure-r3`. Measurement period OPEN (OPN-302). |
| NFR-03 | `azure-r1`: 001, 002, 011. `azure-r2`: 027, 028, 041. `azure-r3`: 049, 067 | 071 | Covered | EU regions only; France Central primary. The conditional secondary region (US-AZ-071) is unplanned. |
| NFR-04 (Azure part) | `azure-r1`: 016, 017. `azure-r3`: 054 | 069 | Partly covered | Staff sign-in prerequisites and hosting settings. Customer side unplanned (OQ-01). The code is in `track-dotnet`. |
| NFR-05 (Azure part) | `azure-r1`: 006, 008, 013, 014, 015, 017, 019, 025. `azure-r2`: 028, 035, 038, 041. `azure-r3`: 047, 052, 053 | 069 | Covered | No secret in code or files; Key Vault, managed identity, private endpoint. The code side is in `track-dotnet`. |
| NFR-06 | `azure-r2`: 027, 044, 045. `azure-r3`: 058, 059 | 071 | Covered | RPO 1 hour, RTO 4 hours. Design and restore test in `azure-r2`; production backup and recovery in `azure-r3`. Secondary region conditional (OPN-503); if it is needed, this becomes Partly covered. |
| NFR-08 (Azure part: retention) | `azure-r2`: 030, 031, 037, 046. `azure-r3`: 058, 067 | none | Partly covered | Backup and retention settings for the 7-year audit data. Audit coverage in code and SQL is in `track-dotnet` (OPN-14). |
| C-01 | `azure-r1`: 001, 008, 009. `azure-r2`: 029, 032, 033, 040, 043. `azure-r3`: 048, 062, 064, 066, 067 | 070 | Covered | Order Desk in Azure before 30 June 2027. The cutover is in `azure-r3`. |
| C-02 | `azure-r1`: 023. `azure-r2`: 026. `azure-r3`: 067, 068 | none | Covered | Old servers off and ESU payments stopped. |
| C-03 (Azure part) | `azure-r1`: 009. `azure-r2`: 034, 035, 036, 037, 038. `azure-r3`: 048, 063 | none | Covered | StockPilot untouched; file contract preserved. The `track-dotnet` side only protects it (US-NET-037). |
| C-04 | `azure-r1`: 004, 021, 022, 023. `azure-r2`: 027, 040. `azure-r3`: 060 | 071 | Covered | EUR 1,500 a month; model and verdict in `azure-r1`, target decision in `azure-r2`, budgets in `azure-r3`. |
| C-06 | `azure-r1`: 006, 024. `azure-r2`: 027 | none | Covered | Platform services; no Kubernetes. |
| SM-07 | `azure-r3`: 067, 068 | none | Covered | 2 to 0 servers past end of support (ASM-11, OPN-07). |

Not covered by the Azure track, with the reason (source: BC section 4, ES-06):

* BR-01 to BR-12 (except the Azure part of BR-04 above), NFR-02, NFR-07, C-05 and SM-01 to SM-04 belong to BA-02 and are in [backlog-dotnet.md](./backlog-dotnet.md).
* BR-14 to BR-19, NFR-09, C-07, C-08, SM-05, SM-06, OQ-04, OQ-05, P-06 and ES-32 to ES-37 are BA-03 (`track-power-platform`) and out of scope.
* Not covered (only unplanned stories): the Azure part of customer sign-in (US-AZ-069), of the Shipped e-mail path (US-AZ-070) and of the secondary region (US-AZ-071). They are planned only when OPN-06, OPN-201, OPN-04, OPN-11, OPN-16 and OPN-503 are answered.

## 9. Summary counts

Counted from the item blocks above. (source: ES-31)

| Measure | Count |
|---|---|
| Epics | 12 (9 Enabler, 3 Feature). Epics carry the track tag only. |
| Features | 27: `azure-r1` 10, `azure-r2` 6, `azure-r3` 8, unplanned 3. By type: 21 Enabler, 6 Feature. By MoSCoW: Must 23, Should 3, Could 1. |
| Stories | 71: `azure-r1` 25, `azure-r2` 21, `azure-r3` 22, unplanned 3. |
| Stories by MoSCoW | Must 63, Should 7, Could 1. |
| Stories by type | Enabler 49, Feature 22. |
| Stories by release and MoSCoW | `azure-r1`: Must 21, Should 4. `azure-r2`: Must 21. `azure-r3`: Must 20, Should 2. Unplanned: Must 1, Should 1, Could 1. |

(source: ES-30, ES-31)

