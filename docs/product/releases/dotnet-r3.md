# Release `dotnet-r3`: General availability and Should and Could features

> **Release approved on 2026-11-26 by the requesting user. Business case status: Approved for discovery. Not yet approved for build.**
> The release is approved and tagged `product/dotnet-r3` in the local Git repository (not pushed). Nothing described here has been built or deployed. (source: ES-27, ES-31)

## 1. Header

| Field | Value |
|---|---|
| Release tag | `dotnet-r3` |
| Track tag | `track-dotnet` (BA-02 Ordering and customer self-service) |
| Theme | General availability and Should and Could features |
| Indicative timing | **ASSUMPTION (ASM-19):** second half of 2027, to be confirmed. Dates are indicative. |
| Status | approved on 2026-11-26 |
| Document version | 0.1 draft, 2026-11-25. Product owner: Lena Varga (the author is the dispatched Functional Planner agent). |
| Revision history | Version 0.1 draft, 2026-11-25: first draft of the release. |
| Revision | 0.1 draft, 2026-11-25: BR-07, BR-08 and BR-09 changed from `full` to `partly` to match traceability (invoice-year rule OPEN, OPN-19; store OPEN, OPN-04); MVE-NET-01 gate and ASM-202 reworded; the register rows aligned to the register wording. |
| Revision | 0.1 draft, 2026-11-25: Corrected release dependency and business-decision wording after independent review. |
| Features | FT-NET-24 to FT-NET-28 (ranks 24 to 28) in [backlog-dotnet.md](../backlog-dotnet.md) |
| Epics | EP-NET-10 (invoices), EP-NET-11 (customer administration), EP-NET-13 (Shipped e-mail) and EP-NET-14 (success-measure slice) (epics carry the track tag only) |
| Companion documents | Backlog: [backlog-dotnet.md](../backlog-dotnet.md). Product requirements (release plan): [product-requirements.md](../product-requirements.md), section 9. Experiment: [mve-dotnet.md](../mve-dotnet.md). Index: [backlog.md](../backlog.md). Traceability: [traceability.md](../traceability.md). Previous release: [dotnet-r2](./dotnet-r2.md). |

(source: ES-31, BC section 8, ASM-09, ASM-19)

## 2. Release status and Git tag

| Field | Value |
|---|---|
| Git tag name | `product/dotnet-r3` |
| Status | approved on 2026-11-26 |
| Tag created | yes, `product/dotnet-r3`, local only (not pushed) |
| Reason | approved by the requesting user; a local Git repository was created at approval (ASM-14 is resolved) |
| Approver | the requesting user; product owner of record: Lena Varga |

At approval, a local Git repository was created, the product documents were committed, and the tag `product/dotnet-r3` was created on that commit. Nothing was pushed. (source: ES-31)

## 3. Stories in this release

13 stories, all tagged `dotnet-r3`. The set equals the stories tagged `dotnet-r3` in [backlog-dotnet.md](../backlog-dotnet.md). Each story's tag line is `Tags: nw-workshop, track-dotnet, dotnet-r3`. The `Source` column shows `BR/NFR` first (`none` when no BR or NFR is cited) and then CS, SM, P or OQ items. (source: ES-31, ASM-13)

| Story | Title | Type | MoSCoW | Epic | Source | Tags |
|---|---|---|---|---|---|---|
| US-NET-059 | Read invoices through a configured invoice source | Enabler | Should | EP-NET-10 | BR-07; CS-14 | `nw-workshop, track-dotnet, dotnet-r3` |
| US-NET-060 | Make the invoice-year rule one named, tested place | Enabler | Should | EP-NET-10 | BR-07; CS-11 | `nw-workshop, track-dotnet, dotnet-r3` |
| US-NET-061 | Download the PDF invoice of a Delivered order | Feature | Should | EP-NET-10 | BR-07; SM-04, P-05 | `nw-workshop, track-dotnet, dotnet-r3` |
| US-NET-062 | Handle an invoice that is missing or cannot be read | Feature | Should | EP-NET-10 | BR-07 | `nw-workshop, track-dotnet, dotnet-r3` |
| US-NET-063 | Let staff designate a customer administrator | Feature | Should | EP-NET-11 | BR-08; OQ-03 | `nw-workshop, track-dotnet, dotnet-r3` |
| US-NET-064 | Show an administrator the users of their own company | Feature | Should | EP-NET-11 | BR-08 | `nw-workshop, track-dotnet, dotnet-r3` |
| US-NET-065 | Let an administrator invite a user of their own company | Feature | Should | EP-NET-11 | BR-08; CS-12 | `nw-workshop, track-dotnet, dotnet-r3` |
| US-NET-066 | Let an administrator remove a user of their own company | Feature | Should | EP-NET-11 | BR-08 | `nw-workshop, track-dotnet, dotnet-r3` |
| US-NET-067 | Find the orders that became Shipped | Feature | Could | EP-NET-13 | BR-09; CS-10 | `nw-workshop, track-dotnet, dotnet-r3` |
| US-NET-068 | Send the Shipped e-mail to the users of the company | Feature | Could | EP-NET-13 | BR-09; CS-12 | `nw-workshop, track-dotnet, dotnet-r3` |
| US-NET-069 | Never let a failed e-mail block the order, and send it once | Feature | Could | EP-NET-13 | BR-09 | `nw-workshop, track-dotnet, dotnet-r3` |
| US-NET-070 | Show staff the share of orders placed through the portal | Feature | Should | EP-NET-14 | none; SM-01, BR-10 | `nw-workshop, track-dotnet, dotnet-r3` |
| US-NET-071 | Count portal order views and invoice downloads as inputs for SM-02 and SM-04 | Feature | Should | EP-NET-14 | none; SM-02, SM-04 | `nw-workshop, track-dotnet, dotnet-r3` |

Counts: 13 stories; Enabler 2, Feature 11; Should 10, Could 3. (source: ES-29)

## 4. BR and NFR covered

This release covers BR-07, BR-08 and BR-09 partly (open items named in each row), and the portal's part of the measurement of SM-01 to SM-04. It builds on the customer sign-in and company scoping of `dotnet-r2` (intra-track). `full` means everything that this release's slices set out to deliver for the identifier is in the release. `partly` means a part is delivered and the rest is in another release, is unplanned, or waits on an open decision. The coverage in this table equals the status in [traceability.md](../traceability.md). (source: BR-07, BR-08, BR-09, SM-01, SM-02, SM-04, ES-06)

| Identifier | Coverage | What part is covered | Stories |
|---|---|---|---|
| BR-07 | partly | Download of the PDF invoice of a Delivered order through a configured invoice source; missing or unreadable invoice handled. Partial because the invoice-year rule is OPEN (OPN-19) and can change the download path; the invoice-year rule sits in one tested place. The store in Azure is the Azure decision (OPN-04). | US-NET-059, US-NET-060, US-NET-061, US-NET-062 |
| BR-08 | partly | Staff designate an administrator; the administrator lists, invites and removes users of their own company. Written for any customer. Partial because whether administrators exist for every customer or only for large ones is open and may change the stories (OQ-03, OPN-06). | US-NET-063, US-NET-064, US-NET-065, US-NET-066 |
| BR-09 | partly | E-mail on Shipped: find the orders, send once, never block an order. Partial because the e-mail relay or service is unplanned (OPN-04, OPN-11, OPN-16) and the recipients and the detection method are open (OPN-607, OPN-606). | US-NET-067, US-NET-068, US-NET-069 |
| BR-10 | supporting | The share of orders with the channel Portal is shown to staff. BR-10 itself is covered in `dotnet-r2`. | US-NET-070 |
| SM-01 | full for the portal's figure | Share of orders with `Channel` = 3 per month. The start of the six-month period is open (OPN-05, ASM-201). | US-NET-070 |
| SM-02 | partly | Portal view events only; the number of "where is my order?" calls is kept outside the application (OPN-203). | US-NET-071 |
| SM-03 | not covered | No story cites SM-03. The counting method of corrected order lines is not defined (OPN-203); whether a story is needed is open (OPN-802). | none |
| SM-04 | partly | Invoice download events only; the staff-handled request count is kept outside the application (OPN-203). SM-04 is read only once BR-07 ships in this release (ASM-201). | US-NET-061, US-NET-071 |

(source: BC section 3.1, BC section 3.4, ASM-201, OPN-203)

## 5. What this release leaves out, and where it goes

| Left out | Where it goes |
|---|---|
| Dutch (BR-11) | Unplanned (OQ-02, OPN-06) |
| Provider-specific customer identity configuration | Unplanned (OQ-01, OPN-06, OPN-201) |
| Audit fixes in the StockPilot SQL scripts | Unplanned (OPN-14) |
| The counts of calls, corrected lines and staff-handled invoice requests (SM-02, SM-03, SM-04 baselines) | Kept outside the application; counting method open (OPN-203) |
| Azure work: invoice storage, e-mail relay, production hosting | `track-azure` ([backlog-azure.md](../backlog-azure.md)) |

(source: BR-11, SM-02, SM-03, SM-04, ES-31)

## 6. Open items that touch another track

This release does not wait for another track: every story in it is verifiable inside the .NET track with the stand-ins named in the story. Where running this release needs a decision or a change from the Azure track, it is recorded below as an OPEN item and not assumed. The stand-ins are a temporary folder, a fake invoice source, a fake mail sender or an in-memory fake store (ASM-602). The direction wording is the wording of section 8 of [backlog.md](../backlog.md). (source: ES-31, ASM-602)

| OPN | Direction | Need | Owner | Stand-in used here |
|---|---|---|---|---|
| OPN-04 | `track-dotnet` to `track-azure` (`azure-r2`, `azure-r3`); `track-dotnet` from `track-azure` (`dotnet-r3`) | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? | Ahmed Benali, Julien Moreau | A temporary folder and a fake in-memory invoice source (US-NET-059); a fake mail sender (US-NET-068). |
| OPN-11 | `track-dotnet` from `track-azure` | Should the Shipped e-mail (BR-09) use the existing relay or a new service? | Ahmed Benali | The mail settings `SmtpHost`, `SmtpPort`, `OrderConfirmationFrom` and a fake sender (US-NET-068). |
| OPN-16 | `track-dotnet` from `track-azure` | CS-12 says order confirmations go through the SMTP relay, but no code in `src/` sends mail. Which system sends them, and does BR-09 reuse it? | Ahmed Benali | No confirmation e-mail is added (US-NET-069 AC3). |
| OPN-19 | `track-dotnet` to `track-azure` (`azure-r2`); `track-dotnet` and `track-azure` (`dotnet-r3`) | The invoice-year rule (see ASM-20), and whether the finance system can write to Azure storage. | Julien Moreau | The year rule is one tested method (US-NET-060). |
| OPN-06 | `track-azure` and `track-dotnet` | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | Lena Varga (OQ-02, OQ-03); Ahmed Benali (OQ-01) | The administrator stories accept 0 or more administrators per company (US-NET-063). |

**Business decisions that affect this release (not cross-track items)**

| OPN | Direction | Need | Owner | Stand-in used here |
|---|---|---|---|---|
| OPN-05 | business decision (Lena Varga) | What are "portal launch" and general availability (dates)? Are SM-01 to SM-04 measured from the pilot or from general availability? | Lena Varga | The measures page takes a start and end month from the user (US-NET-070). |

(source: OPN-04, OPN-05, OPN-06, OPN-11, OPN-16, OPN-19, ES-31)

## 7. Intra-track gate

No MVE gates the approval of this release directly. MVE-NET-01 (see [mve-dotnet.md](../mve-dotnet.md)) rehearses the `dotnet-r1` modernisation. A PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` content is revisited before `dotnet-r2` is approved. It is a gate inside the .NET track and never a wait on another track (ASM-202). This release builds on `dotnet-r2` (the customer sign-in, the company scoping and the audit coverage), which is a dependency inside the track. MVE-NET-01 is designed and not executed; no result is claimed here. (source: ASM-202, ES-31)

## 8. Assumptions and OPEN tables

Items below are those cited in this file. IDs up to 24 and 201 and 202 are reused unchanged; IDs 601 and above are new in [backlog-dotnet.md](../backlog-dotnet.md). OPN-802 is copied from [traceability.md](../traceability.md). (source: ES-03, ES-04)

| ID | Assumption | Owner |
|---|---|---|
| ASM-09 | Release split: three per track; the intake's pilot at `dotnet-r1` is replaced by pilot at `dotnet-r2`; general availability at `dotnet-r3`; dates to be confirmed. | Lena Varga |
| ASM-13 | Enabler stories trace to CS and ES items; the traceability table shows "no BR/NFR" for them. | Lena Varga |
| ASM-14 | Git tags `product/<track>-r<n>` are written as "pending approval"; none is created (the folder is not a Git repository). | Lena Varga |
| ASM-19 | Release dates are indicative. | Marc Dubois, Lena Varga |
| ASM-20 | The folder year in `\\NWFS01\invoices\{year}` is the invoice year; the code uses the order year. | Julien Moreau |
| ASM-201 | The six-month period of SM-01 to SM-04 starts at the general-availability date of `dotnet-r3`, not at the pilot. SM-04 is read only once BR-07 ships in `dotnet-r3`. | Lena Varga |
| ASM-202 | An MVE outcome is an input to approving the release it rehearses and the release built on it. MVE-AZ-01 informs `azure-r1`. MVE-NET-01 rehearses `dotnet-r1`: a PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. An MVE is a gate inside its own track and never a wait on another track. | Lena Varga |
| ASM-602 | Acceptance criteria are checked with stand-ins: in-memory fakes (`InMemoryOrderDesk`, `RecordingLogger`), an in-process test host, test authentication handlers, configuration values, temporary folders, fake mail and invoice sources, and a text check of SQL scripts. A local SQL Server container is not assumed and nothing is deployed (ES-27). | Ahmed Benali |

| ID | Open question | Owner |
|---|---|---|
| OPN-04 | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? | Ahmed Benali, Julien Moreau |
| OPN-05 | What are "portal launch" and general availability (dates)? Are SM-01 to SM-04 measured from the pilot or from general availability? | Lena Varga |
| OPN-06 | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) |
| OPN-11 | Should the Shipped e-mail (BR-09) use the existing relay or a new service? | Ahmed Benali |
| OPN-14 | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). | Ahmed Benali |
| OPN-16 | CS-12 says order confirmations go through the SMTP relay, but no code in `src/` sends mail. Which system sends them, and does BR-09 reuse it? | Ahmed Benali |
| OPN-19 | The invoice-year rule (see ASM-20), and whether the finance system can write to Azure storage. | Julien Moreau |
| OPN-201 | Once OPN-06 is answered, which release carries the Azure side of customer identity? It is unplanned today. | Ahmed Benali |
| OPN-203 | How are SM-02, SM-03 and SM-04 counted (call log, correction log, invoice-request log), and who records them? The business case gives baselines but no counting method. | Lena Varga |
| OPN-606 | How does Order Desk learn that an order became Shipped (polling the table or the audit rows, or a change in the SQL), and where is the "already notified" marker kept without a second order database (C-05)? | Ahmed Benali |
| OPN-607 | Which users of a company receive the Shipped e-mail (BR-09): the user who placed the order, all users of the company, or those who chose it? | Lena Varga |
| OPN-802 | No story cites SM-03 (order lines needing correction). Should a story be added in `dotnet-r3` to count corrected lines, or is SM-03 measured outside the product? OPN-203 separately asks how it is counted. | Lena Varga |

## 9. Approval record

Decision recorded at approval. (source: ES-31)

| Field | Value |
|---|---|
| Decision (approved, changes requested, rejected) | approved |
| Approver | the requesting user, in the delivery session; product owner of record: Lena Varga, Head of Customer Operations |
| Date | 2026-11-26 |
| Conditions or comments | None given. The open items in section 8 stay open. |
| Git tag created (`product/dotnet-r3`) | yes, local only (not pushed) |
| Commit that holds the release | the commit tagged `product/dotnet-r3` |
