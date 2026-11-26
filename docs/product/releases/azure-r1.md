# Release `azure-r1`: Foundation and test environment

> **Release approved on 2026-11-26 by the requesting user. Business case status: Approved for discovery. Not yet approved for build.**
> The release is approved and tagged `product/azure-r1` in the local Git repository (not pushed). Nothing described here has been built or deployed. (source: ES-27, ES-31)

## 1. Header

| Field | Value |
|---|---|
| Release tag | `azure-r1` |
| Track tag | `track-azure` (BA-01 Platform and data-centre exit) |
| Theme | Foundation and test environment |
| Indicative timing | **ASSUMPTION (ASM-19):** Q1 2027, early. Release dates are indicative. Owners: Marc Dubois and Lena Varga. |
| Status | approved on 2026-11-26 |
| Document version | 0.1 draft, 2026-11-25. Product owner: Lena Varga (the author is the dispatched Functional Planner agent). |
| Revision history | Version 0.1 draft, 2026-11-25: first draft of the release. Aligned the assumption and open-item tables with the master register and renamed section 6. Corrected figures and release dependency wording after independent review. |
| Source of the story list | [backlog-azure.md](../backlog-azure.md). This file lists exactly the stories that carry the tag `azure-r1` there. |
| Related documents | [PRD section 9.2](../product-requirements.md), [mve-azure.md](../mve-azure.md), [backlog.md](../backlog.md), [traceability.md](../traceability.md), [azure-r2](./azure-r2.md), [azure-r3](./azure-r3.md) |

(source: ES-31)

## 2. Release status and Git tag

| Field | Value |
|---|---|
| Git tag name | `product/azure-r1` |
| Status | approved on 2026-11-26 |
| Tag created | yes, `product/azure-r1`, local only (not pushed) |
| Reason | approved by the requesting user; a local Git repository was created at approval (ASM-14 is resolved) |
| Approver | the requesting user; product owner of record: Lena Varga |

At approval, a local Git repository was created, the product documents were committed, and the tag `product/azure-r1` was created on that commit. Nothing was pushed. (source: ES-31)

## 3. Stories in this release

25 stories in 10 features: 21 Must and 4 Should, all Enabler. Features of this release: FT-AZ-01 to FT-AZ-10 (ranks 1 to 10). The stories are listed in build order. Each story and its feature carry the tags `nw-workshop, track-azure, azure-r1`. (source: ES-30, ES-31)

| Story | Title | Type | MoSCoW | Epic | Source | Tags |
|---|---|---|---|---|---|---|
| US-AZ-001 | Define the subscription and resource-group layout for `tst` and `prd` | Enabler | Must | EP-AZ-01 | NFR-03; ES-20, ES-23, ES-27, C-01 | nw-workshop, track-azure, azure-r1 |
| US-AZ-002 | Allow only EU regions for every resource | Enabler | Must | EP-AZ-01 | NFR-03; ES-20 | nw-workshop, track-azure, azure-r1 |
| US-AZ-003 | Provide one naming module for all resource names | Enabler | Must | EP-AZ-01 | none; ES-23 | nw-workshop, track-azure, azure-r1 |
| US-AZ-004 | Put the four mandatory tags on every resource | Enabler | Must | EP-AZ-01 | none; ES-24, C-04 | nw-workshop, track-azure, azure-r1 |
| US-AZ-005 | Create one `main.bicep` and one `.bicepparam` file per environment | Enabler | Must | EP-AZ-01 | none; ES-10, ES-22, ES-27 | nw-workshop, track-azure, azure-r1 |
| US-AZ-006 | Validate the infrastructure code locally and keep review evidence | Enabler | Must | EP-AZ-01 | none; ES-21, ES-27, C-06, NFR-05 | nw-workshop, track-azure, azure-r1 |
| US-AZ-007 | Create the `tst` virtual network, subnets and private DNS zones | Enabler | Must | EP-AZ-02 | none; ES-25, ES-23 | nw-workshop, track-azure, azure-r1 |
| US-AZ-008 | Connect the `tst` network to Lyon with a site-to-site VPN | Enabler | Must | EP-AZ-02 | NFR-05; CS-09, CS-07, CS-08, C-01 | nw-workshop, track-azure, azure-r1 |
| US-AZ-009 | Connect Azure to the Antwerp SFTP server without going through Lyon | Enabler | Must | EP-AZ-02 | none; CS-10, C-03, CS-09, C-01 | nw-workshop, track-azure, azure-r1 |
| US-AZ-010 | Create the `tst` hosting plan and web app | Enabler | Must | EP-AZ-03 | NFR-01 (design, partly); ES-21, ES-23, CS-06, CS-01 | nw-workshop, track-azure, azure-r1 |
| US-AZ-011 | Serve `tst` over HTTPS with a host name parameter | Enabler | Must | EP-AZ-03 | none; ES-21, ES-23, NFR-03 | nw-workshop, track-azure, azure-r1 |
| US-AZ-012 | Keep the hosting free of a session cache until the draft-order change is decided | Enabler | Should | EP-AZ-03 | NFR-01 (draft survives restart: `.NET` side); CS-16, ES-21 | nw-workshop, track-azure, azure-r1 |
| US-AZ-013 | Create the `tst` Key Vault with a private endpoint | Enabler | Must | EP-AZ-07 | NFR-05; ES-17, ES-25, ES-23 | nw-workshop, track-azure, azure-r1 |
| US-AZ-014 | Give the web app a managed identity that can read secrets and reach the database without a password | Enabler | Must | EP-AZ-07 | NFR-05; ES-25, ES-17, CS-13 | nw-workshop, track-azure, azure-r1 |
| US-AZ-015 | Check that no secret is in the infrastructure code or parameter files | Enabler | Must | EP-AZ-07 | NFR-05; ES-17 | nw-workshop, track-azure, azure-r1 |
| US-AZ-016 | List the Microsoft Entra prerequisites for staff sign-in | Enabler | Must | EP-AZ-07 | NFR-04 (partly); CS-04, CS-09, CS-03 | nw-workshop, track-azure, azure-r1 |
| US-AZ-017 | Add staff sign-in settings to the `tst` hosting as parameters | Enabler | Must | EP-AZ-07 | NFR-04 (partly), NFR-05; CS-04 | nw-workshop, track-azure, azure-r1 |
| US-AZ-018 | Create one Log Analytics workspace for `tst` and send diagnostics from every resource | Enabler | Must | EP-AZ-08 | none; ES-26, CS-22 | nw-workshop, track-azure, azure-r1 |
| US-AZ-019 | Create Application Insights for the `tst` web app | Enabler | Must | EP-AZ-08 | none; ES-26, NFR-05 | nw-workshop, track-azure, azure-r1 |
| US-AZ-020 | Alert when `tst` is down during business hours | Enabler | Must | EP-AZ-08 | NFR-01 (design, partly); ES-26, CS-21, CS-22 | nw-workshop, track-azure, azure-r1 |
| US-AZ-021 | Build the priced bill of materials for `prd` plus `tst` | Enabler | Must | EP-AZ-10 | none; C-04, ES-25, ES-26, CS-07, CS-08 | nw-workshop, track-azure, azure-r1 |
| US-AZ-022 | Record the C-04 verdict and the decision when the result is mixed or a fail | Enabler | Must | EP-AZ-10 | none; C-04, ES-25, ES-26 | nw-workshop, track-azure, azure-r1 |
| US-AZ-023 | Show the saving from stopping the old licences and ESU payments | Enabler | Should | EP-AZ-10 | none; C-02, C-04 | nw-workshop, track-azure, azure-r1 |
| US-AZ-024 | Design the deploy pipeline stages | Enabler | Should | EP-AZ-11 | none; CS-19, ES-22, ES-27, C-06 | nw-workshop, track-azure, azure-r1 |
| US-AZ-025 | Design the pipeline identity so that no secret is stored | Enabler | Should | EP-AZ-11 | NFR-05; ES-17, ES-25, ES-22 | nw-workshop, track-azure, azure-r1 |

Epic slices in this release: EP-AZ-01 all; EP-AZ-02 `tst`; EP-AZ-03 `tst`; EP-AZ-07 `tst` plus the staff sign-in prerequisites; EP-AZ-08 `tst`; EP-AZ-10 cost model; EP-AZ-11 design. Infrastructure code in these stories is validated with `az bicep build` and reviewed, never applied (ES-27). (source: ES-22, ES-27)

## 4. BR and NFR covered

`full` means everything that this release's slices set out to deliver for the identifier is in the release. `partly` means a part is delivered and the rest is in another release or is unplanned. (source: ES-06, ES-31)

| Identifier | Coverage | What is covered here, and what is not | Stories |
|---|---|---|---|
| NFR-03 (EU data) | full | EU-only layout and region guard for the shared modules and every `tst` resource, France Central primary. `prd` follows in `azure-r3`. | US-AZ-001, US-AZ-002, US-AZ-011 |
| NFR-05 (no secret) | full | Key Vault, managed identity, no-secret check and pipeline identity design for `tst`. `prd` follows in `azure-r3`. The code side is in `track-dotnet`. | US-AZ-006, US-AZ-008, US-AZ-013, US-AZ-014, US-AZ-015, US-AZ-017, US-AZ-019, US-AZ-025 |
| NFR-01 (99.5 % availability) | partly | Design only: `tst` hosting, an availability test and an alert for Monday to Saturday 06:00 to 20:00 CET. Production hosting and measurement are in `azure-r3`. | US-AZ-010, US-AZ-012, US-AZ-020 |
| NFR-04 (Azure side) | partly | Entra prerequisites and `tst` hosting settings for staff sign-in. The code change is in `track-dotnet`. Customer identity is unplanned (OQ-01). | US-AZ-016, US-AZ-017 |
| C-04 (EUR 1,500 a month) | partly | The cost model and its verdict (evidence). Budgets and alerts are in `azure-r3`. | US-AZ-004, US-AZ-021, US-AZ-022, US-AZ-023 |
| C-06 (small team, no Kubernetes) | full | Platform services only; a check that no Kubernetes resource is in the code. | US-AZ-006, US-AZ-024 |

Cited by stories here but not claimed as covered by this release: C-01 (stories US-AZ-001, US-AZ-008, US-AZ-009), C-02 (US-AZ-023) and C-03 (US-AZ-009). Stories of `azure-r2` and `azure-r3` complete them; [traceability.md](../traceability.md) shows each identifier under every release whose stories cite it. (source: C-01, C-02, C-03)

## 5. What this release leaves out, and where it goes

| Left out | Where it goes |
|---|---|
| Any data and any production environment | Data and integration in [azure-r2](./azure-r2.md); production in [azure-r3](./azure-r3.md). |
| Customer identity, the Azure side (US-AZ-069) | Unplanned: OQ-01 is not decided (OPN-06, OPN-201). |
| Outbound e-mail path (US-AZ-070) | Unplanned: OPN-04, OPN-11 and OPN-16 are open. |
| Secondary-region copy (US-AZ-071) | Unplanned: only if OPN-503 says it is needed. |

(source: BR-13, C-01, OQ-01)

## 6. Open items that touch another track

This release does not wait for another track: every story in it is verifiable inside the Azure track with the stand-ins named in the story. Where running it in production needs a decision or a change from the .NET track, it is recorded below as an OPEN item and not assumed. The direction wording is the wording of section 8 of [backlog.md](../backlog.md). (source: ES-31)

| OPN | Direction | Need | Owner |
|---|---|---|---|
| OPN-02 | `track-azure` and `track-dotnet` | Who owns CS-13 to CS-17 and Entra staff sign-in changes? Must `azure-r1` run the existing .NET Framework 4.8 build unmodified? Must be answered before `azure-r3` is approved. (US-AZ-010 takes the runtime as a parameter.) | Ahmed Benali |
| OPN-03 | `track-dotnet` to `track-azure` | Where does the 20-customer portal pilot (`dotnet-r2`) run: on the on-premises `NWWEB01`, in the `azure-r1` test environment, or in `azure-r3` production? May the pilot depend on the Azure test environment, and what is the Azure cutover date inside Q2 2027? The `dotnet-r2` stories need no hosting to be built and verified; the answer sets the pilot date. | Marc Dubois, Ahmed Benali |
| OPN-12 | `track-azure` from `track-dotnet` | Cross-track, `track-azure` from `track-dotnet`: which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. Must be answered before `azure-r3` is approved. (US-AZ-016 and US-AZ-017 use stand-in values.) | Ahmed Benali |
| OPN-506 | `track-azure` and `track-dotnet` (`azure-r1`); `track-azure` from `track-dotnet` (`dotnet-r1`) | What does the `.NET` build hand to the deploy pipeline (artefact name and format)? (US-AZ-024 uses the stand-in `orderdesk-web.zip`.) | Ahmed Benali |

Paired stories in the other track (see the pairing table in [backlog-azure.md](../backlog-azure.md)): PAIR-01 (sign-in) with US-AZ-016 and US-AZ-017; PAIR-02 (secrets) with US-AZ-014; PAIR-03 (logging) with US-AZ-018 and US-AZ-019; PAIR-06 (build versus deploy) with US-AZ-024 and US-AZ-025; PAIR-07 (draft state) with US-AZ-012. (source: ES-30)

## 7. Intra-track gate

The result of the experiment [MVE-AZ-01](../mve-azure.md) informs the approval of `azure-r1`. It is a gate inside the Azure track and not a wait on another track. The cost verdict is recorded in US-AZ-022. MVE-AZ-01 is designed, not executed: no result is claimed here. (source: ASM-202, C-04)

**ASSUMPTION (ASM-202):** An MVE outcome is an input to approving the release it rehearses and the release built on it. MVE-AZ-01 informs `azure-r1`. MVE-NET-01 rehearses `dotnet-r1`: a PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. An MVE is a gate inside its own track and never a wait on another track. Owner: Lena Varga. (source: ES-27, ES-31)

**OPEN (OPN-301, owner Marc Dubois):** by which date must the result be ready so that `azure-r1` can be approved in time? The sources give no approval date. (source: ASM-19)

**OPEN (OPN-202, owner Marc Dubois):** when does the business case move from "Approved for discovery" to approved for build, and by when must that happen so `azure-r1` can start in Q1 2027? (source: BC header)

## 8. Assumptions and OPEN items

### 8.1 Assumptions

| ID | Assumption | Owner |
|---|---|---|
| ASM-07 | The availability, recovery, private-endpoint and observability set is affordable within C-04 (unvalidated; MVE-AZ-01). | Ahmed Benali |
| ASM-14 | Git tags `product/<track>-r<n>` are written as "pending approval"; none is created (the folder is not a Git repository). | Lena Varga |
| ASM-19 | Release dates are indicative. | Marc Dubois, Lena Varga |
| ASM-202 | An MVE outcome is an input to approving the release it rehearses and the release built on it. MVE-AZ-01 informs `azure-r1`. MVE-NET-01 rehearses `dotnet-r1`: a PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. An MVE is a gate inside its own track and never a wait on another track. | Lena Varga |
| ASM-301 | The Log Analytics ingest volume is not in any source. The runner states three volumes (low, base, high) in gigabytes per month before reading prices. | Ahmed Benali |
| ASM-302 | Thresholds not in the knowledge documents: the EUR 1,350 pass line (10 % margin on C-04, derived 0.9 × 1,500); exactly EUR 1,350 passes and exactly EUR 1,500 is mixed; a Bicep build still failing at the end of the time box is mixed; an unfinished line is inconclusive. | Marc Dubois |
| ASM-303 | Price basis: public Azure price list or calculator, euros, list prices, on the run date, with no discount, reservation or VAT. The one-off migration cost, tooling and support plans are out of the model. | Marc Dubois |
| ASM-305 | The service categories in the bill of materials and the starting sizes from today's servers (`NWWEB01`, `NWSQL01`) are a candidate set for pricing, not a platform or size decision. The `tst` environment is sized at the minimum that runs the same services. | Ahmed Benali |
| ASM-307 | `az bicep build` only compiles. Fetching published modules (for example AVM) from a public registry is a read, not a deployment, and is acceptable under ES-27. If the owner disagrees, plain resource declarations are used. | Ahmed Benali |
| ASM-501 | The web tier runs on Azure App Service, with HTTPS only and a minimum TLS version of 1.2. Platform knowledge, not in the sources; a decision record in `docs/architecture/` confirms or changes it. | Ahmed Benali |
| ASM-504 | This workshop deploys nothing, so a story whose full proof would need a running Azure resource is accepted at design level: the artefact (Bicep code, runbook, test script, decision record) is reviewed and validated locally, and the criterion names its test double or stand-in value. Running it in a real `tst` environment is a later, human-gated step. | Lena Varga |
| ASM-509 | The address ranges in the Bicep parameters are placeholders: `10.250.0.0/16` for `tst` and `10.251.0.0/16` for `prd`. | Ahmed Benali |
| ASM-513 | Resource abbreviations other than `app` (given in ES-23) follow the abbreviation list published by Microsoft, and platform naming limits apply (for example, a storage account name has only lowercase letters and digits and 3 to 24 characters). Platform knowledge, not in the sources. | Ahmed Benali |
| ASM-515 | The Log Analytics retention is 30 days, as a stand-in parameter. | Ahmed Benali |
| ASM-517 | App registrations are created in the Entra tenant by a tenant administrator (the portal or Microsoft Graph), not by the Bicep skeleton. | Ahmed Benali |

### 8.2 OPEN items

| ID | Open question | Owner |
|---|---|---|
| OPN-02 | Who owns CS-13 to CS-17 and Entra staff sign-in changes? Must `azure-r1` run the existing .NET Framework 4.8 build unmodified? Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-03 | Where does the 20-customer portal pilot (`dotnet-r2`) run: on the on-premises `NWWEB01`, in the `azure-r1` test environment, or in `azure-r3` production? May the pilot depend on the Azure test environment, and what is the Azure cutover date inside Q2 2027? The `dotnet-r2` stories need no hosting to be built and verified; the answer sets the pilot date. | Marc Dubois, Ahmed Benali |
| OPN-12 | Cross-track, `track-azure` from `track-dotnet`: which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-15 | Current annual cost of the data centre, Windows and SQL licences and ESU, to show a saving against C-04. | Marc Dubois |
| OPN-18 | Hosting of the Antwerp-side SFTP and sync after the SQL host disappears (the sync is a Windows task on `NWSQL01` today), and the owner of the exact file contract. | Ahmed Benali (with Pieter Janssens as warehouse contact) |
| OPN-202 | When does the business case move from "Approved for discovery" to approved for build, and by when must that happen so `azure-r1` can start in Q1 2027? | Marc Dubois |
| OPN-301 | By which date must the result be ready so that `azure-r1` can be approved in time? The sources give no approval date. This is the MVE-AZ-01 result. | Marc Dubois |
| OPN-302 | What is the measurement period for NFR-01 (week, month, year), and do planned maintenance outside business hours count? | Ahmed Benali |
| OPN-303 | If the result is mixed or a fail, which may be relaxed or raised: C-04, NFR-01, NFR-06, ES-25 or ES-26 on `tst`? This is not answered in advance. | Marc Dubois (cost), with Ahmed Benali (design) |
| OPN-501 | Which public host names will Order Desk and, later, the portal use in `tst` and `prd`, and who manages the domain? | Ahmed Benali |
| OPN-502 | What are the values of the tags `owner` and `costCenter`? The sources name the tags but not the values. | Ahmed Benali (`owner`); Marc Dubois (`costCenter`) |
| OPN-503 | Is a secondary EU region needed to meet RTO 4 hours, or are in-region redundancy and backup enough? | Ahmed Benali |
| OPN-506 | What does the `.NET` build hand to the deploy pipeline (artefact name and format)? | Ahmed Benali |
| OPN-507 | Which address ranges do Lyon and Antwerp use, so the Azure ranges do not overlap them? | Ahmed Benali |
| OPN-04 | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? (Cited as a reason for an unplanned item.) | Ahmed Benali, Julien Moreau |
| OPN-06 | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? (Cited as a reason for an unplanned item.) | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) |
| OPN-11 | Should the Shipped e-mail (BR-09) use the existing relay or a new service? (Cited as a reason for an unplanned item.) | Ahmed Benali |
| OPN-16 | CS-12 says order confirmations go through the SMTP relay, but no code in `src/` sends mail. Which system sends them, and does BR-09 reuse it? (Cited as a reason for an unplanned item.) | Ahmed Benali |
| OPN-201 | Once OPN-06 is answered, which release carries the Azure side of customer identity? It is unplanned today. (Cited as a reason for an unplanned item.) | Ahmed Benali |

(source: ES-04)

## 9. Approval record

Decision recorded at approval. (source: ES-31)

| Field | Value |
|---|---|
| Decision (approved, changes requested, rejected) | approved |
| Approver | the requesting user, in the delivery session; product owner of record: Lena Varga, Head of Customer Operations |
| Date | 2026-11-26 |
| Conditions or comments | None given. The open items in section 8 stay open. |
| Git tag created (`product/azure-r1`) | yes, local only (not pushed) |
| Commit that holds the release | the commit tagged `product/azure-r1` |
