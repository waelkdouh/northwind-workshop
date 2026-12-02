# ADR-006: Invoice storage - Blob Storage with managed identity, one-way copy of the archive

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Owner (decides) | Ahmed Benali, IT Manager; finance write path: Julien Moreau |
| Sources | CS-08, CS-11, CS-14, C-01, C-04, NFR-03, NFR-05, ES-25, ASM-08, ASM-20, ASM-507, RA-12, RO-04, RO-10, RO-11, OPN-04, PO-02 |
| Blockers addressed | BLK-04 |
| Stories | US-AZ-040, US-AZ-041, US-AZ-042, US-AZ-043 |
| Related | ADR-003, ADR-007, ADR-016 |
| Status | Proposed |

**Y-statement.** In the context of Order Desk reading invoice PDFs from `\\NWFS01\invoices\{year}\{invoiceNumber}.pdf` (CS-08, CS-11, CS-14) while the finance system keeps writing them and `NWFS01` leaves with the Lyon data centre, facing a web app that cannot use a UNC share without a password (BLK-04, RA-02), we decided to store invoices in **Azure Blob Storage read through the web app's managed identity**, with the same path layout, a **one-time copy of the archive** followed by **delta copies** until the finance write path is settled, to avoid any stored credential (NFR-05, ES-25), accepting that the long-term write path for the finance system is still **OPEN**.

## Context

- 120 GB today, +2 GB a month (CS-08); about 134 GB by June 2027 (**ASSUMPTION**, linear growth, RA-14). About 120 invoice requests a week (P-05).
- The path convention maps one to one to blob names `{year}/{invoiceNumber}.pdf` (research section 4.6). The `{year}` in code is the **order** year, not the invoice year (BLK-04, ASM-20): which is right is **OPEN** (RO-10, owner Julien Moreau); the blob layout does not depend on the answer.
- **ASSUMPTION (RA-12):** mounting Azure Files in App Service needs a storage key, which conflicts with ES-25 ("never passwords"), so Azure Files is not used.
- `NWFS01` is in the Lyon data centre and leaves with it (ASM-507): reading it over the VPN is at best a transition.

## Options considered

| Option | Verdict |
|---|---|
| A. Blob Storage, private endpoint, `Storage Blob Data Reader` for the web identity | **Chosen.** No key, no password; one small code change in `InvoiceStore` (BLK-04, change 6). |
| B. Azure Files (SMB) mounted into App Service | Rejected: storage key (RA-12) conflicts with ES-25 and NFR-05. |
| C. Keep reading `\\NWFS01` over the VPN | Rejected: needs a stored credential, depends on Lyon, and fails when Lyon closes (C-01). |
| D. Storage SFTP endpoint for the finance system to write | Not chosen for r1: an enabled SFTP endpoint is billed per hour and needs a hierarchical namespace (**ASSUMPTION**, large against C-04). Listed as an option for the finance write path. |

## Decision

1. **Account** `stnworderdesk<env>frc` (StorageV2, Hot): private endpoint (blob), public network access disabled, **shared-key access disabled**, TLS 1.2, container `invoices` (and `exchange`, ADR-004). prd **ZRS**, tst LRS. Blob and container **soft delete 14 days** (**ASSUMPTION DA-25**, owners Julien Moreau and Lena Varga: after `NWFS01` leaves this account may hold the only copy of the PDFs).
2. **Web app identity** has `Storage Blob Data Reader` on the `invoices` container only. It never writes.
3. **One-way copy:** a one-time copy of the archive (about 134 GB) before the window with AzCopy from `NWFS01` over the Lyon tunnel to the private endpoint, then a **delta copy** (`azcopy sync`, every 15 minutes, parameter) from `NWFS01` until the finance write path is settled, with a final delta the Friday before the window (US-AZ-043) and a count-and-checksum verification. The copy host uses a hosts-file entry for the private blob name (ADR-003) and authenticates with a **user delegation SAS or an Entra application certificate**, never a storage key; the credential lives on the copy host, not in the repository.
4. **Finance write path after `NWFS01` leaves is OPEN** (DO-07, owners Julien Moreau and Ahmed Benali; PO-02, RO-11, US-AZ-042): the finance system today writes to a Windows share. The role `Storage Blob Data Contributor` on the `invoices` container is reserved for the finance writer identity (parameter `financeWriterPrincipalId`, empty until answered). Candidate answers: the finance export target changes to a share that can write to blob, or a small landing host; each has a cost to be priced.
5. **Order Desk change** (hand-off, change 6): read blobs by managed identity, keep the `{year}/{invoiceNumber}.pdf` layout and the path-safety checks, settle the year rule.

## Consequences

- (+) No credential for reads; storage is cheap (134 GB, a few euros a month, **ASSUMPTION DA-34**, owner Marc Dubois, HLD section 11) and zone-redundant in prd.
- (+) The copy is outside the Sunday window (US-AZ-043, BR-13).
- (-) Until the finance write path is answered, invoices written after the last delta are not visible (at most one interval).
- (-) After 30 June 2027 there is no write path unless DO-07 is answered: **this blocks the exit of `NWFS01` (US-AZ-066)**, not r1.
- (-) The copy host holds a short-lived credential: kept out of source control; renewed per run.
