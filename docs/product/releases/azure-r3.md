# Release `azure-r3`: Production cutover and exit

> **Release approved on 2026-11-26 by the requesting user. Business case status: Approved for discovery. Not yet approved for build.**
> The release is approved and tagged `product/azure-r3` in the local Git repository (not pushed). Nothing described here has been built or deployed. The open items OPN-02 and OPN-12 must still be answered before this release is built. (source: ES-27, ES-31)

## 1. Header

| Field | Value |
|---|---|
| Release tag | `azure-r3` |
| Track tag | `track-azure` (BA-01 Platform and data-centre exit) |
| Theme | Production cutover and exit |
| Indicative timing | **ASSUMPTION (ASM-19, ASM-22):** cutover no later than the Sunday window of 30 May 2027, with Sundays 13, 20 and 27 June 2027 as fallbacks (30 June 2027 is a Wednesday). Release dates are indicative. Owners: Marc Dubois, Ahmed Benali and Lena Varga. |
| Status | approved on 2026-11-26 |
| Document version | 0.1 draft, 2026-11-25. Product owner: Lena Varga (the author is the dispatched Functional Planner agent). |
| Revision history | Version 0.1 draft, 2026-11-25: first draft of the release. Aligned the assumption and open-item tables with the master register, renamed section 6 and stated the conditional dependency on OPN-02 and OPN-12. Corrected figures and release dependency wording after independent review. |
| Source of the story list | [backlog-azure.md](../backlog-azure.md). This file lists exactly the stories that carry the tag `azure-r3` there. |
| Related documents | [PRD section 9.4](../product-requirements.md), [mve-azure.md](../mve-azure.md), [backlog.md](../backlog.md), [traceability.md](../traceability.md), [azure-r1](./azure-r1.md), [azure-r2](./azure-r2.md) |

(source: ES-31, C-01)

## 2. Release status and Git tag

| Field | Value |
|---|---|
| Git tag name | `product/azure-r3` |
| Status | approved on 2026-11-26 |
| Tag created | yes, `product/azure-r3`, local only (not pushed) |
| Reason | approved by the requesting user; a local Git repository was created at approval (ASM-14 is resolved) |
| Approver | the requesting user; product owner of record: Lena Varga |

At approval, a local Git repository was created, the product documents were committed, and the tag `product/azure-r3` was created on that commit. Nothing was pushed. (source: ES-31)

## 3. Stories in this release

22 stories in 8 features: 20 Must and 2 Should. By type: 14 Enabler and 8 Feature. Features of this release: FT-AZ-17 to FT-AZ-24 (ranks 17 to 24). The stories are listed in build order. Each story and its feature carry the tags `nw-workshop, track-azure, azure-r3`. (source: ES-30, ES-31)

| Story | Title | Type | MoSCoW | Epic | Source | Tags |
|---|---|---|---|---|---|---|
| US-AZ-047 | Create the `prd` network and the VPN to Lyon | Enabler | Must | EP-AZ-02 | BR-13, NFR-05; CS-09, CS-07, CS-08, ES-25 | nw-workshop, track-azure, azure-r3 |
| US-AZ-048 | Keep the Antwerp path for production independent of Lyon and alert on a down tunnel | Enabler | Must | EP-AZ-02 | BR-13; CS-10, C-03, C-01, ES-26 | nw-workshop, track-azure, azure-r3 |
| US-AZ-049 | Create the `prd` hosting plan and web app | Enabler | Must | EP-AZ-03 | NFR-01, NFR-03; ES-21, ES-23, CS-06 | nw-workshop, track-azure, azure-r3 |
| US-AZ-050 | Serve `prd` over HTTPS and plan the DNS switch for the cutover | Enabler | Must | EP-AZ-03 | BR-13; ES-21, CS-21 | nw-workshop, track-azure, azure-r3 |
| US-AZ-051 | Check the `prd` hosting size against today's load | Enabler | Must | EP-AZ-03 | NFR-01; CS-03, CS-06, ASM-10 | nw-workshop, track-azure, azure-r3 |
| US-AZ-052 | Create the `prd` Key Vault and managed identity | Enabler | Must | EP-AZ-07 | NFR-05; ES-17, ES-25 | nw-workshop, track-azure, azure-r3 |
| US-AZ-053 | Connect the `prd` database to the web app without a password | Enabler | Must | EP-AZ-07 | NFR-05; CS-13, ES-25, ES-17 | nw-workshop, track-azure, azure-r3 |
| US-AZ-054 | Set the `prd` staff sign-in settings | Enabler | Must | EP-AZ-07 | NFR-04 (Azure side, partly); CS-04 | nw-workshop, track-azure, azure-r3 |
| US-AZ-055 | Create the `prd` Log Analytics workspace and Application Insights | Enabler | Must | EP-AZ-08 | none; ES-26 | nw-workshop, track-azure, azure-r3 |
| US-AZ-056 | Alert on downtime and measure availability against 99.5 % in production | Enabler | Must | EP-AZ-08 | NFR-01; CS-21, ES-26 | nw-workshop, track-azure, azure-r3 |
| US-AZ-057 | Add the operations workbook and extra alerts | Enabler | Should | EP-AZ-08 | none; CS-22, ES-26 | nw-workshop, track-azure, azure-r3 |
| US-AZ-058 | Configure `prd` backup and retention from the design | Enabler | Must | EP-AZ-09 | NFR-06, NFR-08 (retention); CS-07 | nw-workshop, track-azure, azure-r3 |
| US-AZ-059 | Write the disaster-recovery runbook and verify one restore in production | Enabler | Must | EP-AZ-09 | NFR-06; CS-23, ES-20 | nw-workshop, track-azure, azure-r3 |
| US-AZ-060 | Set budgets and alerts for `prd` and `tst` | Enabler | Should | EP-AZ-10 | none; C-04, ES-24 | nw-workshop, track-azure, azure-r3 |
| US-AZ-061 | Announce the freeze and the window to everyone affected | Feature | Must | EP-AZ-12 | BR-13; CS-21, CS-03, CS-28 | nw-workshop, track-azure, azure-r3 |
| US-AZ-062 | Execute the production cutover inside the Sunday window | Feature | Must | EP-AZ-12 | BR-13; C-01, CS-21, NFR-01 | nw-workshop, track-azure, azure-r3 |
| US-AZ-063 | Verify the first StockPilot night run after the cutover | Feature | Must | EP-AZ-12 | BR-13; C-03, CS-10 | nw-workshop, track-azure, azure-r3 |
| US-AZ-064 | Set the rules for using a fallback window | Feature | Must | EP-AZ-12 | BR-13; C-01, CS-21 | nw-workshop, track-azure, azure-r3 |
| US-AZ-065 | Support production after go-live | Feature | Must | EP-AZ-12 | BR-13; NFR-01, CS-10, CS-22 | nw-workshop, track-azure, azure-r3 |
| US-AZ-066 | Check that nothing still depends on Lyon and remove the VPN | Feature | Must | EP-AZ-12 | BR-13; C-01, CS-09, CS-10, CS-11, CS-12 | nw-workshop, track-azure, azure-r3 |
| US-AZ-067 | Switch off `NWWEB01` and `NWSQL01` and confirm SM-07 is 0 | Feature | Must | EP-AZ-12 | SM-07, C-02, NFR-08, NFR-03; C-01, CS-06, CS-07 | nw-workshop, track-azure, azure-r3 |
| US-AZ-068 | Record the end of the extended security update payments | Feature | Must | EP-AZ-12 | C-02, SM-07 | nw-workshop, track-azure, azure-r3 |

Epic slices in this release: EP-AZ-02, EP-AZ-03, EP-AZ-07, EP-AZ-08 and EP-AZ-09 `prd` slices; EP-AZ-10 `prd` budgets and alerts; EP-AZ-12 all. Infrastructure code in these stories is validated with `az bicep build` and reviewed, never applied (ES-27). The cutover stories (FT-AZ-23, FT-AZ-24) are accepted in this workshop when their checklists, rules and evidence templates are reviewed; the execution record is a later, human-gated step (ASM-504). (source: ES-22, ES-27)

## 4. BR and NFR covered

`full` means everything that this release's slices set out to deliver for the identifier is in the release. `partly` means a part is delivered and the rest is in another release or is unplanned. (source: ES-06, ES-31)

| Identifier | Coverage | What is covered here, and what is not | Stories |
|---|---|---|---|
| BR-13 (staff keep working through the move) | full | The production cutover inside the Sunday window of 06:00 to 12:00 CET, with rollback and fallback windows, the check of the first StockPilot night run, and support after go-live. Rehearsal is in `azure-r2`. | US-AZ-047, US-AZ-048, US-AZ-050, US-AZ-061 to US-AZ-066 |
| NFR-01 (99.5 % availability) | full | Production hosting sized against today's load, availability test, alerts and a weekly measure for Monday to Saturday 06:00 to 20:00 CET (about 25 minutes a week allowed, derived). The measurement period is OPEN (OPN-302). | US-AZ-049, US-AZ-051, US-AZ-056, US-AZ-062, US-AZ-065 |
| NFR-06 (RPO 1 hour, RTO 4 hours) | full | Production backup configuration and the disaster-recovery runbook with one restore check. A secondary EU region is unplanned and needed only if OPN-503 says so; if it does, this coverage becomes partly. | US-AZ-058, US-AZ-059 |
| NFR-05 (no secret) | full | Production Key Vault, managed identity and a password-free database connection. | US-AZ-047, US-AZ-052, US-AZ-053 |
| NFR-03 (EU data) | full | Production resources in France Central; the final backup of the old database is kept in EU storage. | US-AZ-049, US-AZ-067 |
| SM-07 (servers past end of support: 2 to 0) | full | `NWWEB01` and `NWSQL01` switched off by 30 June 2027 (ASM-11). Whether `NWFS01` and the SFTP host count is OPEN (OPN-07). | US-AZ-067, US-AZ-068 |
| C-01 (leave Lyon before 30 June 2027) | full | Cutover, fallback rules and the Lyon exit checklist. | US-AZ-048, US-AZ-062, US-AZ-064, US-AZ-066, US-AZ-067 |
| C-02 (end of support and ESU) | full | Old servers off and the end of ESU payments recorded. | US-AZ-067, US-AZ-068 |
| C-04 (EUR 1,500 a month) | full | Budgets and alerts. The cost model is in `azure-r1`. | US-AZ-060 |

Cited by stories here but not claimed as covered by this release alone: NFR-04 (US-AZ-054, tagged `azure-r3`; Azure part, partly covered, with US-AZ-016 and US-AZ-017 in `azure-r1`), NFR-08 (US-AZ-058, US-AZ-067, tagged `azure-r3`; Azure part, retention only, partly covered, with US-AZ-030, US-AZ-031, US-AZ-037 and US-AZ-046 in `azure-r2`) and C-03 (US-AZ-048, US-AZ-063, tagged `azure-r3`; the export and import are rebuilt in `azure-r2`). [traceability.md](../traceability.md) shows each of these stories under `azure-r3`. (source: NFR-04, NFR-08, C-03)

## 5. What this release leaves out, and where it goes

| Left out | Where it goes |
|---|---|
| Customer identity, the Azure side (US-AZ-069) | Unplanned: OQ-01 is not decided. It becomes an item after OPN-06 and OPN-201 are answered. |
| Outbound e-mail path (US-AZ-070) | Unplanned: OPN-04, OPN-11 and OPN-16 are open. BR-09 stays without its Azure half. |
| Secondary-region copy (US-AZ-071) | Unplanned: only if OPN-503 says it is needed. |
| Audit-gap fixes in the Order Desk SQL scripts | No owner yet: OPN-14. |
| The `.NET` code changes (sign-in, configuration, logging, draft state, invoices) | `track-dotnet`; see [backlog-dotnet.md](../backlog-dotnet.md). |

(source: NFR-04, OQ-01, BR-09)

## 6. Open items that touch another track

This release does not wait for another track: every story in it is verifiable inside the Azure track with the stand-ins named in the story. Where running it in production needs a decision or a change from the .NET track, it is recorded below as an OPEN item and not assumed. The direction wording is the wording of section 8 of [backlog.md](../backlog.md). (source: ES-31)

Production sign-in with the real application uses the .NET change in US-NET-019 to US-NET-021 (`dotnet-r1`); it needs that release and the OPN-02 and OPN-12 answers before `azure-r3` is approved.

One conditional dependency applies to production staff sign-in (US-AZ-054) and to the cutover build (US-AZ-049): OPN-02 and OPN-12 must be answered before `azure-r3` is approved (owner Ahmed Benali). The acceptance criteria of US-AZ-054 stay verifiable inside the Azure track with the Azure-side settings and a stand-in for the application. The cutover runbook is written for either build. Whether production staff can sign in with the real application depends on the answer, and it is not assumed here. (source: NFR-04, OPN-02, OPN-12)

| OPN | Direction | Need | Owner |
|---|---|---|---|
| OPN-12 | `track-azure` from `track-dotnet` | Cross-track, `track-azure` from `track-dotnet`: which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. Must be answered before `azure-r3` is approved. (US-AZ-049 fails the build if the runtime is left empty.) | Ahmed Benali |
| OPN-02 | `track-azure` and `track-dotnet` | Who owns CS-13 to CS-17 and Entra staff sign-in changes? Must `azure-r1` run the existing .NET Framework 4.8 build unmodified? Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-03 | `track-dotnet` to `track-azure` | Where does the 20-customer portal pilot (`dotnet-r2`) run: on the on-premises `NWWEB01`, in the `azure-r1` test environment, or in `azure-r3` production? May the pilot depend on the Azure test environment, and what is the Azure cutover date inside Q2 2027? The `dotnet-r2` stories need no hosting to be built and verified; the answer sets the pilot date. | Marc Dubois, Ahmed Benali |
| OPN-04 | `track-dotnet` to `track-azure` (`azure-r2`, `azure-r3`); `track-dotnet` from `track-azure` (`dotnet-r3`) | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? | Ahmed Benali, Julien Moreau |
| OPN-201 | `track-azure` from `track-dotnet` | Once OPN-06 is answered, which release carries the Azure side of customer identity? It is unplanned today. | Ahmed Benali |

Paired stories in the other track (see the pairing table in [backlog-azure.md](../backlog-azure.md)): PAIR-01 (sign-in) with US-AZ-054; PAIR-02 (secrets) with US-AZ-052 and US-AZ-053; PAIR-03 (logging) with US-AZ-055; PAIR-08 (audit retention) with US-AZ-058; PAIR-09 (StockPilot SQL) with US-AZ-063. (source: ES-30)

## 7. Intra-track gate

The verdict of [MVE-AZ-01](../mve-azure.md) (recorded in US-AZ-022 of `azure-r1`) remains the cost input; it is a gate inside the Azure track and not a wait on another track. Inside the track, the rehearsal record of US-AZ-033 (`azure-r2`) is the input to approving the cutover window. MVE-AZ-01 is designed, not executed: no result is claimed here. (source: ASM-202, C-04, ASM-22)

## 8. Assumptions and OPEN items

### 8.1 Assumptions

| ID | Assumption | Owner |
|---|---|---|
| ASM-10 | Provisional load model: portal peak of about 10 % of 1,150 active customers at once (about 115) plus the 60 internal peak users (CS-03), about 175 at once. A placeholder, not a source figure. | Ahmed Benali |
| ASM-11 | Only NWWEB01 and NWSQL01 count for SM-07 (baseline 2). | Ahmed Benali |
| ASM-14 | Git tags `product/<track>-r<n>` are written as "pending approval"; none is created (the folder is not a Git repository). | Lena Varga |
| ASM-19 | Release dates are indicative. | Marc Dubois, Lena Varga |
| ASM-22 | The cutover target is no later than the 30 May 2027 Sunday window, leaving 13, 20 and 27 June 2027 as fallbacks. | Marc Dubois, Ahmed Benali |
| ASM-202 | An MVE outcome is an input to approving the release it rehearses and the release built on it. MVE-AZ-01 informs `azure-r1`. MVE-NET-01 rehearses `dotnet-r1`: a PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. An MVE is a gate inside its own track and never a wait on another track. | Lena Varga |
| ASM-501 | The web tier runs on Azure App Service, with HTTPS only and a minimum TLS version of 1.2. Platform knowledge, not in the sources; a decision record in `docs/architecture/` confirms or changes it. | Ahmed Benali |
| ASM-503 | The planning allowance for steps inside the Sunday window is 4 hours (6 hours minus a margin of one third, derived), and the stand-in bandwidth for transfer estimates is 100 Mbit/s until OPN-305 is answered. | Ahmed Benali |
| ASM-504 | This workshop deploys nothing, so a story whose full proof would need a running Azure resource is accepted at design level: the artefact (Bicep code, runbook, test script, decision record) is reviewed and validated locally, and the criterion names its test double or stand-in value. Running it in a real `tst` environment is a later, human-gated step. | Lena Varga |
| ASM-509 | The address ranges in the Bicep parameters are placeholders: `10.250.0.0/16` for `tst` and `10.251.0.0/16` for `prd`. | Ahmed Benali |
| ASM-514 | The short-term backup retention of the target starts at 35 days, the same as today (CS-07). | Ahmed Benali |
| ASM-516 | The budget alert thresholds are 50 %, 80 % and 100 % of the budget (EUR 750, EUR 1,200 and EUR 1,500, derived), as stand-in values. | Marc Dubois |
| ASM-518 | The DNS time-to-live is lowered to 300 seconds before the cutover window, as a stand-in value. | Ahmed Benali |

### 8.2 OPEN items

| ID | Open question | Owner |
|---|---|---|
| OPN-02 | Who owns CS-13 to CS-17 and Entra staff sign-in changes? Must `azure-r1` run the existing .NET Framework 4.8 build unmodified? Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-03 | Where does the 20-customer portal pilot (`dotnet-r2`) run: on the on-premises `NWWEB01`, in the `azure-r1` test environment, or in `azure-r3` production? May the pilot depend on the Azure test environment, and what is the Azure cutover date inside Q2 2027? The `dotnet-r2` stories need no hosting to be built and verified; the answer sets the pilot date. | Marc Dubois, Ahmed Benali |
| OPN-04 | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? | Ahmed Benali, Julien Moreau |
| OPN-06 | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) |
| OPN-07 | SM-07 baseline: do `NWFS01` and the SFTP host count as servers past end of support? | Ahmed Benali |
| OPN-08 | Real peak concurrency and request profile for the portal (NFR-01 and NFR-02 tests). | Ahmed Benali |
| OPN-12 | Cross-track, `track-azure` from `track-dotnet`: which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-201 | Once OPN-06 is answered, which release carries the Azure side of customer identity? It is unplanned today. | Ahmed Benali |
| OPN-302 | What is the measurement period for NFR-01 (week, month, year), and do planned maintenance outside business hours count? | Ahmed Benali |
| OPN-305 | What is the usable bandwidth from Lyon to Azure for the cutover? Only the Lyon-to-Antwerp VPN is described. | Ahmed Benali |
| OPN-501 | Which public host names will Order Desk and, later, the portal use in `tst` and `prd`, and who manages the domain? | Ahmed Benali |
| OPN-504 | Is the live database enough to keep the 7 years of `OrderAudit`, or must backups also be kept for 7 years? | Lena Varga |
| OPN-509 | How long must hypercare last after go-live, and who staffs it? The sources give no duration. | Marc Dubois |
| OPN-510 | Do the Active Directory domain controllers and the Entra Connect server run in the Lyon data centre, and what replaces them by 30 June 2027? The sources do not say. | Ahmed Benali |
| OPN-11 | Should the Shipped e-mail (BR-09) use the existing relay or a new service? (Cited as a reason for an unplanned item.) | Ahmed Benali |
| OPN-14 | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). | Ahmed Benali |
| OPN-16 | CS-12 says order confirmations go through the SMTP relay, but no code in `src/` sends mail. Which system sends them, and does BR-09 reuse it? (Cited as a reason for an unplanned item.) | Ahmed Benali |
| OPN-503 | Is a secondary EU region needed to meet RTO 4 hours, or are in-region redundancy and backup enough? (Cited as a reason for an unplanned item.) | Ahmed Benali |

(source: ES-04)

## 9. Approval record

Decision recorded at approval. (source: ES-31)

| Field | Value |
|---|---|
| Decision (approved, changes requested, rejected) | approved |
| Approver | the requesting user, in the delivery session; product owner of record: Lena Varga, Head of Customer Operations |
| Date | 2026-11-26 |
| Conditions or comments | None given. OPN-02 and OPN-12 must be answered before this release is built, as section 6 says. The open items in section 8 stay open. |
| Git tag created (`product/azure-r3`) | yes, local only (not pushed) |
| Commit that holds the release | the commit tagged `product/azure-r3` |
