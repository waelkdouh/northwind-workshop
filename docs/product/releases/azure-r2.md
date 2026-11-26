# Release `azure-r2`: Data and integration proven in `tst`

> **Release approved on 2026-11-26 by the requesting user. Business case status: Approved for discovery. Not yet approved for build.**
> The release is approved and tagged `product/azure-r2` in the local Git repository (not pushed). Nothing described here has been built or deployed. (source: ES-27, ES-31)

## 1. Header

| Field | Value |
|---|---|
| Release tag | `azure-r2` |
| Track tag | `track-azure` (BA-01 Platform and data-centre exit) |
| Theme | Data and integration proven in `tst` |
| Indicative timing | **ASSUMPTION (ASM-19):** February to April 2027. Release dates are indicative. Owners: Marc Dubois and Lena Varga. |
| Status | approved on 2026-11-26 |
| Document version | 0.1 draft, 2026-11-25. Product owner: Lena Varga (the author is the dispatched Functional Planner agent). |
| Revision history | Version 0.1 draft, 2026-11-25: first draft of the release. Aligned the assumption and open-item tables with the master register, renamed section 6 and stated the OPN-505 timing. Corrected figures and release dependency wording after independent review. |
| Source of the story list | [backlog-azure.md](../backlog-azure.md). This file lists exactly the stories that carry the tag `azure-r2` there. |
| Related documents | [PRD section 9.3](../product-requirements.md), [mve-azure.md](../mve-azure.md), [backlog.md](../backlog.md), [traceability.md](../traceability.md), [azure-r1](./azure-r1.md), [azure-r3](./azure-r3.md) |

(source: ES-31)

## 2. Release status and Git tag

| Field | Value |
|---|---|
| Git tag name | `product/azure-r2` |
| Status | approved on 2026-11-26 |
| Tag created | yes, `product/azure-r2`, local only (not pushed) |
| Reason | approved by the requesting user; a local Git repository was created at approval (ASM-14 is resolved) |
| Approver | the requesting user; product owner of record: Lena Varga |

At approval, a local Git repository was created, the product documents were committed, and the tag `product/azure-r2` was created on that commit. Nothing was pushed. (source: ES-31)

## 3. Stories in this release

21 stories in 6 features, all Must: 14 of type Feature and 7 of type Enabler. Features of this release: FT-AZ-11 to FT-AZ-16 (ranks 11 to 16). The stories are listed in build order. Each story and its feature carry the tags `nw-workshop, track-azure, azure-r2`. (source: ES-30, ES-31)

| Story | Title | Type | MoSCoW | Epic | Source | Tags |
|---|---|---|---|---|---|---|
| US-AZ-026 | Assess `NorthwindOrders` for an Azure SQL target | Feature | Must | EP-AZ-04 | BR-13, C-02, CS-07, `database/001-schema.sql`, `database/003-stockpilot-exchange.sql` | nw-workshop, track-azure, azure-r2 |
| US-AZ-027 | Record the decision on the Azure SQL target | Feature | Must | EP-AZ-04 | BR-13, NFR-06, NFR-03; C-04, C-06, ES-08, ES-21, ASM-21 | nw-workshop, track-azure, azure-r2 |
| US-AZ-028 | Write the `tst` database as code | Feature | Must | EP-AZ-04 | NFR-03, NFR-05, BR-13; CS-07, ES-22, ES-25, ES-26 | nw-workshop, track-azure, azure-r2 |
| US-AZ-029 | Choose the migration method and estimate the time inside the window | Feature | Must | EP-AZ-04 | BR-13, C-01, CS-07, CS-21, ASM-08 | nw-workshop, track-azure, azure-r2 |
| US-AZ-030 | Check that the data is the same after the copy | Feature | Must | EP-AZ-04 | BR-13, NFR-08, CS-20, CS-07 | nw-workshop, track-azure, azure-r2 |
| US-AZ-031 | Check time handling on the target database and host | Feature | Must | EP-AZ-04 | CS-20, BR-13, NFR-08; `Core/Services/OrderService.cs`, `Core/Data/SqlOrderDeskStore.cs`, `database/003-stockpilot-exchange.sql` | nw-workshop, track-azure, azure-r2 |
| US-AZ-032 | Write the Sunday-window cutover runbook with go/no-go points and rollback | Feature | Must | EP-AZ-04 | BR-13, NFR-01, C-01; CS-21, CS-07 | nw-workshop, track-azure, azure-r2 |
| US-AZ-033 | Prepare the `tst` rehearsal procedure and result record | Feature | Must | EP-AZ-04 | BR-13, C-01; CS-21, ASM-22 | nw-workshop, track-azure, azure-r2 |
| US-AZ-034 | Write the export contract as a testable specification with a golden file | Feature | Must | EP-AZ-05 | BR-13, C-03, CS-10, `database/003-stockpilot-exchange.sql` | nw-workshop, track-azure, azure-r2 |
| US-AZ-035 | Build a contract-preserving export job | Feature | Must | EP-AZ-05 | BR-13, C-03, NFR-05; CS-10, ES-21, ES-25 | nw-workshop, track-azure, azure-r2 |
| US-AZ-036 | Run the export at 02:00 Central European time, also on clock-change nights | Feature | Must | EP-AZ-05 | BR-13, CS-10, C-03 | nw-workshop, track-azure, azure-r2 |
| US-AZ-037 | Build a contract-preserving import job for `shipments.csv` | Feature | Must | EP-AZ-05 | BR-13, C-03, CS-10, NFR-08 | nw-workshop, track-azure, azure-r2 |
| US-AZ-038 | Transfer the files between the Azure job and the Antwerp SFTP server | Feature | Must | EP-AZ-05 | BR-13, C-03, CS-10, NFR-05, ES-25 | nw-workshop, track-azure, azure-r2 |
| US-AZ-039 | Alert when the nightly exchange fails | Feature | Must | EP-AZ-05 | BR-13, CS-10, CS-22, ES-26, BR-04 | nw-workshop, track-azure, azure-r2 |
| US-AZ-040 | Record the decision: invoices in Azure storage or read over the VPN | Enabler | Must | EP-AZ-06 | none; CS-08, CS-11, C-01, C-04 | nw-workshop, track-azure, azure-r2 |
| US-AZ-041 | Create the invoice storage account with private access and read-only access for the web app | Enabler | Must | EP-AZ-06 | NFR-03, NFR-05; CS-08, CS-14, ES-25 | nw-workshop, track-azure, azure-r2 |
| US-AZ-042 | Give the finance system a way to keep writing invoices | Enabler | Must | EP-AZ-06 | none; CS-08, CS-11, ES-25 | nw-workshop, track-azure, azure-r2 |
| US-AZ-043 | Copy the invoice archive once and verify it | Enabler | Must | EP-AZ-06 | BR-13 (window); CS-08, C-01, ASM-08 | nw-workshop, track-azure, azure-r2 |
| US-AZ-044 | Design backup and recovery to meet RPO 1 hour and RTO 4 hours | Enabler | Must | EP-AZ-09 | NFR-06; CS-07, CS-23, ES-20 | nw-workshop, track-azure, azure-r2 |
| US-AZ-045 | Prepare the restore test and its result record | Enabler | Must | EP-AZ-09 | NFR-06; CS-23, CS-07 | nw-workshop, track-azure, azure-r2 |
| US-AZ-046 | Check retention for the 7-year order audit data | Enabler | Must | EP-AZ-09 | NFR-08 (retention, partly); CS-07, `database/001-schema.sql` | nw-workshop, track-azure, azure-r2 |

Epic slices in this release: EP-AZ-04 all; EP-AZ-05 all; EP-AZ-06 all; EP-AZ-09 design, restore test and the NFR-08 retention check. Infrastructure code in these stories is validated with `az bicep build` and reviewed, never applied (ES-27). Rehearsals and restore tests are prepared as procedures and result records; their results are filled in by a later, human-gated run (ASM-504). (source: ES-22, ES-27)

The StockPilot file contract that every story in FT-AZ-13 and FT-AZ-14 keeps (C-03): outbound `orders_<yyyymmdd>.csv`, separator `;`, columns `OrderNumber`, `LineNumber`, `Sku`, `Quantity`, `DeliveryAddress`; inbound `shipments.csv` with `OrderNumber`, `ShippedAt`, `Carrier`; the job runs at 02:00. (source: C-03, CS-10, `database/003-stockpilot-exchange.sql`)

## 4. BR and NFR covered

`full` means everything that this release's slices set out to deliver for the identifier is in the release. `partly` means a part is delivered and the rest is in another release or is unplanned. (source: ES-06, ES-31)

| Identifier | Coverage | What is covered here, and what is not | Stories |
|---|---|---|---|
| BR-13 (staff keep working through the move) | partly | Rehearsed: assessment, method, data checks, runbook with go/no-go and rollback, rehearsal procedure, and the StockPilot exchange rebuilt with its file contract. The production cutover is in `azure-r3`. | US-AZ-026 to US-AZ-039, US-AZ-043 |
| NFR-06 (RPO 1 hour, RTO 4 hours) | partly | Backup and recovery design and the restore test procedure for `tst`. Production configuration and the first production restore check are in `azure-r3`. | US-AZ-027, US-AZ-044, US-AZ-045 |
| NFR-03 (EU data) | full | EU region for the database and the invoice storage; any secondary region must be in the EU. | US-AZ-027, US-AZ-028, US-AZ-041 |
| NFR-08 (7-year audit data, retention only) | partly | Data checks keep `OrderAudit` intact and retention settings are checked. Audit coverage in code and SQL is in `track-dotnet` (OPN-14). | US-AZ-030, US-AZ-031, US-AZ-037, US-AZ-046 |
| C-03 (StockPilot unchanged) | full | The file contract is kept; the export and import are rebuilt without `xp_cmdshell`, `bcp`, `D:\` paths or a trusted connection. | US-AZ-034 to US-AZ-038 |

Cited by stories here but not claimed as covered by this release: NFR-05 (US-AZ-028, US-AZ-035, US-AZ-038, US-AZ-041), NFR-01 (US-AZ-032), C-01 (US-AZ-029, US-AZ-032, US-AZ-033, US-AZ-040, US-AZ-043), C-02 (US-AZ-026) and C-04 (US-AZ-027, US-AZ-040). (source: NFR-01, NFR-05, C-01, C-02, C-04)

## 5. What this release leaves out, and where it goes

| Left out | Where it goes |
|---|---|
| Production cutover, switching off `NWWEB01` and `NWSQL01`, support after go-live | [azure-r3](./azure-r3.md) (EP-AZ-12). |
| Every `prd` slice: network, hosting, secrets, monitoring, backup, budgets | [azure-r3](./azure-r3.md). |
| Audit-gap fixes in the Order Desk SQL scripts | No owner yet: OPN-14. Story US-AZ-037 proposes only the Azure job's own behaviour (ASM-511). |
| Customer identity, the Azure side (US-AZ-069) | Unplanned: OQ-01 is not decided (OPN-06, OPN-201). |
| Outbound e-mail path (US-AZ-070) | Unplanned: OPN-04, OPN-11 and OPN-16 are open. |
| Secondary-region copy (US-AZ-071) | Unplanned: only if OPN-503 says it is needed. |

(source: BR-13, C-01, NFR-06)

## 6. Open items that touch another track

This release does not wait for another track: every story in it is verifiable inside the Azure track with the stand-ins named in the story. Where running it in production needs a decision or a change from the .NET track, it is recorded below as an OPEN item and not assumed. The direction wording is the wording of section 8 of [backlog.md](../backlog.md). (source: ES-31)

| OPN | Direction | Need | Owner |
|---|---|---|---|
| OPN-04 | `track-dotnet` to `track-azure` (`azure-r2`, `azure-r3`); `track-dotnet` from `track-azure` (`dotnet-r3`) | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? (US-AZ-040 keeps `invoiceSource` as a parameter.) | Ahmed Benali, Julien Moreau |
| OPN-06 | `track-azure` and `track-dotnet` | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | Ahmed Benali; Lena Varga |
| OPN-14 | `track-azure` and `track-dotnet` | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). | Ahmed Benali |
| OPN-18 | `track-azure` (Azure only, listed for information) | Hosting of the Antwerp-side SFTP and sync after the SQL host disappears (the sync is a Windows task on `NWSQL01` today), and the owner of the exact file contract. Warehouse contact: Pieter Janssens. (US-AZ-038 uses a stand-in SFTP stub.) | Ahmed Benali |
| OPN-19 | `track-dotnet` to `track-azure` (`azure-r2`); `track-dotnet` and `track-azure` (`dotnet-r3`) | The invoice-year rule (see ASM-20), and whether the finance system can write to Azure storage. (US-AZ-042 has a fallback.) | Julien Moreau |
| OPN-505 | `track-azure` to `track-dotnet` | If the target database stays in UTC, who changes the code that uses `DateTime.Now` and `GETDATE()` (a `track-dotnet` change), and in which release? See also OPN-601 (track-dotnet, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. (US-AZ-031 records the Azure side without waiting.) | Ahmed Benali |

`azure-r2` does not wait for the `.NET` change behind OPN-505: the criteria of US-AZ-031 are verified with the UTC default (ASM-510), and the code change is tracked by OPN-505 and OPN-601. The proposed carrier is US-NET-022 in `dotnet-r1`; it is "proposed" because the release is a `track-dotnet` decision. (source: CS-20, ASM-510, OPN-505, OPN-601)

Paired stories in the other track (see the pairing table in [backlog-azure.md](../backlog-azure.md)): PAIR-04 (invoice PDFs) with US-AZ-040 to US-AZ-043; PAIR-08 (audit retention) with US-AZ-046; PAIR-09 (StockPilot SQL) with US-AZ-034 to US-AZ-039. (source: ES-30)

## 7. Intra-track gate

No new experiment. The verdict of [MVE-AZ-01](../mve-azure.md), recorded in US-AZ-022 of `azure-r1`, is an input to the target decision in US-AZ-027 (cost inside EUR 1,500 a month). It is a gate inside the Azure track and not a wait on another track. The `tst` rehearsal record of US-AZ-033 is the input to approving `azure-r3`. (source: ASM-202, C-04, ASM-22)

## 8. Assumptions and OPEN items

### 8.1 Assumptions

| ID | Assumption | Owner |
|---|---|---|
| ASM-05 | `track-azure` owns invoice and SMTP connectivity and storage; `track-dotnet` owns code. | Ahmed Benali, Julien Moreau |
| ASM-08 | Cutover (48 GB database, optional 120 GB share) fits the Sunday 06:00 to 12:00 window. | Ahmed Benali |
| ASM-14 | Git tags `product/<track>-r<n>` are written as "pending approval"; none is created (the folder is not a Git repository). | Lena Varga |
| ASM-19 | Release dates are indicative. | Marc Dubois, Lena Varga |
| ASM-20 | The folder year in `\\NWFS01\invoices\{year}` is the invoice year; the code uses the order year. | Julien Moreau |
| ASM-21 | The Azure SQL target (Database or Managed Instance) is chosen by a decision record in `docs/architecture/`; compatibility is not proven in the sources. | Ahmed Benali |
| ASM-22 | The cutover target is no later than the 30 May 2027 Sunday window, leaving 13, 20 and 27 June 2027 as fallbacks. | Marc Dubois, Ahmed Benali |
| ASM-202 | An MVE outcome is an input to approving the release it rehearses and the release built on it. MVE-AZ-01 informs `azure-r1`. MVE-NET-01 rehearses `dotnet-r1`: a PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. An MVE is a gate inside its own track and never a wait on another track. | Lena Varga |
| ASM-308 | "02:00" in the StockPilot job (CS-10) means Central European local time, the time zone of the data-centre server, which the sources do not state. | Ahmed Benali |
| ASM-502 | The database assessment is a desk exercise on the scripts in `database/`, plus read-only schema metadata (no row data) from `NWSQL01` if the owner allows it. | Ahmed Benali |
| ASM-503 | The planning allowance for steps inside the Sunday window is 4 hours (6 hours minus a margin of one third, derived), and the stand-in bandwidth for transfer estimates is 100 Mbit/s until OPN-305 is answered. | Ahmed Benali |
| ASM-504 | This workshop deploys nothing, so a story whose full proof would need a running Azure resource is accepted at design level: the artefact (Bicep code, runbook, test script, decision record) is reviewed and validated locally, and the criterion names its test double or stand-in value. Running it in a real `tst` environment is a later, human-gated step. | Lena Varga |
| ASM-505 | The StockPilot failure alert fires when no successful export is logged within 60 minutes after the scheduled time (stand-in value). | Ahmed Benali |
| ASM-506 | The current export file has no header row, because `bcp ... queryout` writes none. Not verified against a real file. | Ahmed Benali (with Pieter Janssens as warehouse contact) |
| ASM-507 | The file server `NWFS01` is in the Lyon data centre and leaves with it, so reading invoices over the VPN is at best a transition until 30 June 2027. The sources do not say where it stands. | Ahmed Benali |
| ASM-510 | Azure hosts and Azure SQL Database default to UTC; Azure SQL Managed Instance lets the owner set a time zone. Platform knowledge, not verified from the sources. | Ahmed Benali |
| ASM-511 | The Azure import job writes the audit row `Status:Shipped` only for an order whose status it changed. The current script writes one for every order in the file. The difference is a proposed fix, confirmed or reverted by OPN-14. | Ahmed Benali |
| ASM-512 | At least one complete rehearsal in `tst` is done before the production cutover, and a second one if the first overruns. | Ahmed Benali |
| ASM-514 | The short-term backup retention of the target starts at 35 days, the same as today (CS-07). | Ahmed Benali |

### 8.2 OPEN items

| ID | Open question | Owner |
|---|---|---|
| OPN-04 | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? | Ahmed Benali, Julien Moreau |
| OPN-06 | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) |
| OPN-14 | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). | Ahmed Benali |
| OPN-18 | Hosting of the Antwerp-side SFTP and sync after the SQL host disappears (the sync is a Windows task on `NWSQL01` today), and the owner of the exact file contract. | Ahmed Benali (with Pieter Janssens as warehouse contact) |
| OPN-19 | The invoice-year rule (see ASM-20), and whether the finance system can write to Azure storage. | Julien Moreau |
| OPN-303 | If the result is mixed or a fail, which may be relaxed or raised: C-04, NFR-01, NFR-06, ES-25 or ES-26 on `tst`? This is not answered in advance. | Marc Dubois (cost), with Ahmed Benali (design) |
| OPN-305 | What is the usable bandwidth from Lyon to Azure for the cutover? Only the Lyon-to-Antwerp VPN is described. | Ahmed Benali |
| OPN-503 | Is a secondary EU region needed to meet RTO 4 hours, or are in-region redundancy and backup enough? | Ahmed Benali |
| OPN-504 | Is the live database enough to keep the 7 years of `OrderAudit`, or must backups also be kept for 7 years? | Lena Varga |
| OPN-505 | If the target database stays in UTC, who changes the code that uses `DateTime.Now` and `GETDATE()` (a `track-dotnet` change), and in which release? See also OPN-601 (track-dotnet, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. | Ahmed Benali |
| OPN-508 | When no order qualifies for the StockPilot export, must the job still write an empty file, or no file? The reaction of StockPilot is not in the sources. | Pieter Janssens |
| OPN-601 | Does the price-agreement validity check (the database function `GETDATE()` in `SqlOrderDeskStore`) stay on database time, or does the application supply "today", and who changes it? Pricing results must not change (CS-20). See also OPN-505 (track-azure, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. | Ahmed Benali |
| OPN-701 | OPN-505 and OPN-601 ask the same question and now cross-refer; should they be merged into one item with one owner? | Ahmed Benali |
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
| Git tag created (`product/azure-r2`) | yes, local only (not pushed) |
| Commit that holds the release | the commit tagged `product/azure-r2` |
