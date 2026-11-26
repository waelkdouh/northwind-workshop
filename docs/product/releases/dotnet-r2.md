# Release `dotnet-r2`: Portal pilot, 20 customers

> **Release approved on 2026-11-26 by the requesting user. Business case status: Approved for discovery. Not yet approved for build.**
> The release is approved and tagged `product/dotnet-r2` in the local Git repository (not pushed). Nothing described here has been built or deployed. (source: ES-27, ES-31)

## 1. Header

| Field | Value |
|---|---|
| Release tag | `dotnet-r2` |
| Track tag | `track-dotnet` (BA-02 Ordering and customer self-service) |
| Theme | Portal pilot, 20 customers |
| Indicative timing | **ASSUMPTION (ASM-19):** Q2 2027 (the business case plans a pilot with 20 customers in Q2 2027). Dates are indicative. |
| Status | approved on 2026-11-26 |
| Document version | 0.1 draft, 2026-11-25. Product owner: Lena Varga (the author is the dispatched Functional Planner agent). |
| Revision history | Version 0.1 draft, 2026-11-25: first draft of the release. |
| Revision | 0.1 draft, 2026-11-25: assumption and open-question wording aligned with the register (ASM-01, OPN-01, OPN-06, OPN-14, OPN-201 and OPN-03); BR-01, BR-04 and NFR-02 changed from `full` to `partly` to match traceability; pilot hosting recorded as OPEN (OPN-03); MVE-NET-01 gate and ASM-202 reworded. |
| Revision | 0.1 draft, 2026-11-25: Corrected release dependency and business-decision wording after independent review. |
| Features | FT-NET-10 to FT-NET-23 (ranks 10 to 23) in [backlog-dotnet.md](../backlog-dotnet.md) |
| Epics | EP-NET-07 (customer identity and company scoping, provider-neutral part), EP-NET-08, EP-NET-09, EP-NET-12 (French, English and WCAG), EP-NET-14 (audit slice) and EP-NET-15 (epics carry the track tag only) |
| Companion documents | Backlog: [backlog-dotnet.md](../backlog-dotnet.md). Product requirements (release plan): [product-requirements.md](../product-requirements.md), section 9. Experiment: [mve-dotnet.md](../mve-dotnet.md). Index: [backlog.md](../backlog.md). Traceability: [traceability.md](../traceability.md). Previous release: [dotnet-r1](./dotnet-r1.md). Next release: [dotnet-r3](./dotnet-r3.md). |

The pilot falls in the quarter of the Azure migration, because the data-centre lease ends on 30 June 2027 (a Wednesday). That is a risk that the product owner weighs when approving the release. Building and verifying the stories does not wait on the Azure track; where the pilot runs is OPEN (OPN-03, see section 6). (source: BC section 8, C-01, ES-31, ASM-09, ASM-19)

## 2. Release status and Git tag

| Field | Value |
|---|---|
| Git tag name | `product/dotnet-r2` |
| Status | approved on 2026-11-26 |
| Tag created | yes, `product/dotnet-r2`, local only (not pushed) |
| Reason | approved by the requesting user; a local Git repository was created at approval (ASM-14 is resolved) |
| Approver | the requesting user; product owner of record: Lena Varga |

At approval, a local Git repository was created, the product documents were committed, and the tag `product/dotnet-r2` was created on that commit. Nothing was pushed. (source: ES-31)

## 3. Stories in this release

36 stories, all tagged `dotnet-r2`. The set equals the stories tagged `dotnet-r2` in [backlog-dotnet.md](../backlog-dotnet.md). Each story's tag line is `Tags: nw-workshop, track-dotnet, dotnet-r2`. The `Source` column shows `BR/NFR` first (`none` for a pure enabler) and then CS, ES, C or OQ items. (source: ES-31, ASM-13)

| Story | Title | Type | MoSCoW | Epic | Source | Tags |
|---|---|---|---|---|---|---|
| US-NET-023 | Record the decision on the customer identity provider | Enabler | Must | EP-NET-07 | NFR-04; OQ-01, ES-08, C-05 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-024 | Add a customer area to the existing `Web` project | Enabler | Must | EP-NET-07 | none; C-05, ES-13 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-025 | Sign in a customer user with an identity managed outside the application | Feature | Must | EP-NET-07 | BR-01, NFR-04; OQ-01 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-026 | Keep staff identities and customer identities apart | Feature | Must | EP-NET-07 | BR-01, NFR-04 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-027 | Map each customer user to exactly one company | Feature | Must | EP-NET-07 | BR-01, NFR-04; C-05 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-028 | Show only the signed-in company's orders in the list and the detail | Feature | Must | EP-NET-07 | BR-01 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-029 | Refuse an order of another company in a way that does not reveal it | Feature | Must | EP-NET-07 | BR-01 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-030 | Scope copy, pricing and submit to the signed-in company | Feature | Must | EP-NET-07 | BR-01, BR-05; C-05 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-031 | Keep the staff-only actions away from customer users | Feature | Must | EP-NET-07 | BR-01, BR-04; CS-04 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-032 | List the company's orders of the last 24 months | Feature | Must | EP-NET-08 | BR-02; CS-05 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-033 | Page the list | Feature | Must | EP-NET-08 | BR-02, NFR-02 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-034 | Open an order and see its lines, prices, address and status | Feature | Must | EP-NET-08 | BR-03, BR-12 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-035 | Keep staff-only data off the customer page | Feature | Must | EP-NET-08 | BR-03, BR-10; CS-04 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-036 | Show the status as one of six values | Feature | Must | EP-NET-08 | BR-04; CS-10 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-037 | Show the status as it is in Order Desk now, with a note about the nightly update | Feature | Must | EP-NET-08 | BR-04; CS-10, C-03 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-038 | Copy a previous order into a draft | Feature | Must | EP-NET-09 | BR-05 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-039 | Change quantities and remove lines before submitting | Feature | Must | EP-NET-09 | BR-05 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-040 | Handle a product that is no longer active, line by line | Feature | Must | EP-NET-09 | BR-05; CS-20 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-041 | Show the customer's own price on each draft line | Feature | Must | EP-NET-09 | BR-12; CS-20 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-042 | Make the saved order match the preview | Feature | Must | EP-NET-09 | BR-12; CS-20 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-043 | Submit the draft as an order with status Received | Feature | Must | EP-NET-09 | BR-06; C-05 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-044 | Set the channel Portal on the server | Feature | Must | EP-NET-09 | BR-10, NFR-08; CS-20 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-045 | Refuse a submit that breaks an order rule, with a clear message | Feature | Must | EP-NET-09 | BR-06 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-046 | Show the channel of every order to staff | Feature | Must | EP-NET-09 | BR-10; CS-05 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-047 | Stop staff from entering an order with the channel Portal | Feature | Must | EP-NET-09 | BR-10 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-048 | Record the channel on every status change | Feature | Must | EP-NET-14 | NFR-08; CS-10 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-049 | Prove that every order change from the code is audited | Feature | Must | EP-NET-14 | NFR-08, BR-10 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-050 | Make sure no code removes audit rows | Feature | Must | EP-NET-14 | NFR-08 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-051 | Keep all portal text in French and English resource files | Feature | Should | EP-NET-12 | BR-11; OQ-02 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-052 | Let the user choose the language and remember it | Feature | Should | EP-NET-12 | BR-11 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-053 | Show statuses, dates and amounts in the chosen language | Feature | Should | EP-NET-12 | BR-11, BR-04 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-054 | Make the list and detail pages meet WCAG 2.2 level AA | Feature | Must | EP-NET-12 | NFR-07 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-055 | Make the order form and the messages accessible | Feature | Must | EP-NET-12 | NFR-07 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-056 | Put the accessibility check in the definition of done | Feature | Must | EP-NET-12 | NFR-07 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-057 | Generate repeatable load data | Enabler | Must | EP-NET-15 | NFR-02; CS-05 | `nw-workshop, track-dotnet, dotnet-r2` |
| US-NET-058 | Prove the 2-second response time for 95 % of list and detail requests | Enabler | Must | EP-NET-15 | NFR-02; CS-03 | `nw-workshop, track-dotnet, dotnet-r2` |

Counts: 36 stories; Enabler 4, Feature 32; Must 33, Should 3. (source: ES-29)

## 4. BR and NFR covered

This release covers BR-02, BR-03, BR-05, BR-06, BR-10 and BR-12 in full; BR-01, BR-04, BR-11 and NFR-02 partly, because of the open items named in each row (BR-01: OPN-06, OPN-201; BR-04: OPN-01; BR-11: OPN-06; NFR-02: OPN-08, OPN-605); and NFR-04, NFR-07, NFR-08 and C-05. Pricing rules do not change (CS-20): the pricing code is called as it is. `full` means everything that this release's slices set out to deliver for the identifier is in the release. `partly` means a part is delivered and the rest is in another release, is unplanned, or waits on an open decision. The coverage in this table equals the status in [traceability.md](../traceability.md). (source: BC section 3.1, CS-20, C-05, ES-06)

| Identifier | Coverage | What part is covered | Stories |
|---|---|---|---|
| BR-01 | partly | Customer sign-in (provider-neutral) and company scoping on the server: a user sees, copies, prices and submits only their own company's orders. Partial because the identity provider is not chosen (OQ-01, OPN-06) and the Azure side of customer identity is unplanned (OPN-201). | US-NET-025 to US-NET-031 |
| BR-02 | full | List of the last 24 months (`OrderHistoryMonths` = 24) with order date, status and total, newest first, paged. | US-NET-032, US-NET-033 |
| BR-03 | full | Order detail with lines, quantities, prices, delivery address and status; staff identity hidden. | US-NET-034, US-NET-035 |
| BR-04 | partly | Six statuses: Received, Confirmed, Picking, Shipped, Delivered, Cancelled. Freshness is stated by ASM-01; not real time. Partial because whether a nightly delay is acceptable, and what sets Delivered, is open (OPN-01). | US-NET-031, US-NET-036, US-NET-037, US-NET-053 |
| BR-05 | full | Copy a previous order, change quantities, remove lines; inactive products handled line by line (ASM-614). | US-NET-030, US-NET-038, US-NET-039, US-NET-040 |
| BR-06 | full | Submitted portal order appears in Order Desk with status Received, no re-keying. | US-NET-043, US-NET-045 |
| BR-10 | full | The server sets the channel Portal (value 3); staff see the channel; staff cannot enter Portal. | US-NET-035, US-NET-044, US-NET-046, US-NET-047, US-NET-049 |
| BR-11 | partly | French and English only. Dutch is unplanned (OQ-02, OPN-06). | US-NET-051, US-NET-052, US-NET-053 |
| BR-12 | full | The customer sees their negotiated price (or the list price when no agreement exists), not another price. | US-NET-034, US-NET-041, US-NET-042 |
| NFR-02 | partly | 95th percentile under 2 seconds for list and detail under the provisional load (ASM-10), proved for application code. Partial because database time needs a real SQL Server (OPN-605) and the real load is not known (OPN-08). | US-NET-033, US-NET-057, US-NET-058 |
| NFR-04 | partly | Customer sign-in provider-neutral; the decision record for OQ-01. Staff sign-in is in `dotnet-r1`. The Azure side and provider-specific configuration are unplanned (PAIR-01, OPN-201). | US-NET-023, US-NET-025, US-NET-026, US-NET-027 |
| NFR-07 | full | WCAG 2.2 level AA for list, detail, order form and messages; the check is part of the definition of done. | US-NET-054, US-NET-055, US-NET-056 |
| NFR-08 | partly | Audit coverage in code: channel on every status change, a test for every code path, no code removes audit rows. The StockPilot SQL gaps are unplanned (OPN-14) and the channel for StockPilot changes is open (OPN-608). Retention is the Azure side (PAIR-08). | US-NET-044, US-NET-048, US-NET-049, US-NET-050 |
| C-05 | full | One order store; the draft is not an order; no second order database. | US-NET-023, US-NET-024, US-NET-027, US-NET-030, US-NET-043 |

(source: BR-01 to BR-12, NFR-02, NFR-04, NFR-07, NFR-08, C-05, ASM-23)

## 5. What this release leaves out, and where it goes

| Left out | Where it goes |
|---|---|
| BR-07 invoices (download), BR-08 customer administration, BR-09 Shipped e-mail | `dotnet-r3` |
| Success-measure figures for SM-01 to SM-04 | `dotnet-r3` |
| Dutch (BR-11) | Unplanned (OQ-02, OPN-06) |
| Provider-specific customer identity configuration | Unplanned (OQ-01, OPN-06, OPN-201) |
| Audit fixes in the StockPilot SQL scripts | Unplanned (OPN-14) |
| Azure side of customer identity and hosting of the pilot | `track-azure` (unplanned or its own releases; see [backlog-azure.md](../backlog-azure.md)) |

(source: BR-07, BR-08, BR-09, BR-11, NFR-08, ES-31)

## 6. Open items that touch another track

This release does not wait for another track: every story in it is verifiable inside the .NET track with the stand-ins named in the story. Where running the pilot needs a decision or a change from the Azure track, it is recorded below as an OPEN item and not assumed. The stand-ins are a test authentication handler, an in-memory fake store or a configuration value (ASM-602). The direction wording is the wording of section 8 of [backlog.md](../backlog.md). (source: ES-31, ASM-602)

| OPN | Direction | Need | Owner | Stand-in used here |
|---|---|---|---|---|
| OPN-03 | `track-dotnet` to `track-azure` | Where does the 20-customer portal pilot (`dotnet-r2`) run: on the on-premises `NWWEB01`, in the `azure-r1` test environment, or in `azure-r3` production? May the pilot depend on the Azure test environment, and what is the Azure cutover date inside Q2 2027? The `dotnet-r2` stories need no hosting to be built and verified; the answer sets the pilot date. | Marc Dubois, Ahmed Benali | None needed to build and verify; the stories use the stand-ins above. The answer sets the pilot date. |
| OPN-06 | `track-azure` and `track-dotnet` | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) | A provider-neutral sign-in with a test authentication handler (US-NET-025). |
| OPN-201 | `track-azure` from `track-dotnet` | Once OPN-06 is answered, which release carries the Azure side of customer identity? It is unplanned today. | Ahmed Benali | None needed. |
| OPN-14 | `track-azure` and `track-dotnet` | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). | Ahmed Benali | The audit stories cover Order Desk code only (US-NET-048 to US-NET-050). |

**Business decisions that affect this release (not cross-track items)**

| OPN | Direction | Need | Owner | Stand-in used here |
|---|---|---|---|---|
| OPN-01 | business decision (Lena Varga) | **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | Lena Varga | The status stories state the ASM-01 freshness and add a note about the nightly update. |

(source: OPN-01, OPN-03, OPN-06, OPN-14, OPN-201, ES-31)

## 7. Intra-track gate

The result of MVE-NET-01 (see [mve-dotnet.md](../mve-dotnet.md)) is an input to approving this release and the one it rehearses (ASM-202). MVE-NET-01 rehearses the `dotnet-r1` modernisation. A PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` content is revisited before `dotnet-r2` is approved. It is a gate inside the .NET track and never a wait on another track. It tests that `Core` on `net10.0` serves a customer-scoped portal as the single source of truth (C-05) without changing pricing behaviour (CS-20) or weakening a test assertion (ES-18), and that the server sets the `Portal` channel (BR-10). MVE-NET-01 is designed and not executed; no result is claimed here. (source: ASM-202, C-05, CS-20, ES-18, BR-01, BR-10)

## 8. Assumptions and OPEN tables

Items below are those cited in this file. IDs up to 24 and 202 are reused unchanged; IDs 601 and above are new in [backlog-dotnet.md](../backlog-dotnet.md). (source: ES-03, ES-04)

| ID | Assumption | Owner |
|---|---|---|
| ASM-01 | **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | Lena Varga |
| ASM-09 | Release split: three per track; the intake's pilot at `dotnet-r1` is replaced by pilot at `dotnet-r2`; general availability at `dotnet-r3`; dates to be confirmed. | Lena Varga |
| ASM-10 | Provisional load model: portal peak of about 10 % of 1,150 active customers at once (about 115) plus the 60 internal peak users (CS-03), about 175 at once. A placeholder, not a source figure. | Ahmed Benali |
| ASM-13 | Enabler stories trace to CS and ES items; the traceability table shows "no BR/NFR" for them. | Lena Varga |
| ASM-14 | Git tags `product/<track>-r<n>` are written as "pending approval"; none is created (the folder is not a Git repository). | Lena Varga |
| ASM-15 | NFR-08 "channel" means the channel of the change source (Portal, staff channel or StockPilot) on every status change, not only at creation. | Lena Varga |
| ASM-19 | Release dates are indicative. | Marc Dubois, Lena Varga |
| ASM-23 | NFR are Must in the release that first exposes them (the business case gives NFR no priority). | Lena Varga |
| ASM-202 | An MVE outcome is an input to approving the release it rehearses and the release built on it. MVE-AZ-01 informs `azure-r1`. MVE-NET-01 rehearses `dotnet-r1`: a PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. An MVE is a gate inside its own track and never a wait on another track. | Lena Varga |
| ASM-602 | Acceptance criteria are checked with stand-ins: in-memory fakes (`InMemoryOrderDesk`, `RecordingLogger`), an in-process test host, test authentication handlers, configuration values, temporary folders, fake mail and invoice sources, and a text check of SQL scripts. A local SQL Server container is not assumed and nothing is deployed (ES-27). | Ahmed Benali |
| ASM-614 | A product that is inactive is left out when an order is copied in the portal, with a notice. If it becomes inactive before submit, the submit is refused for that line and nothing is saved. The pricing rule that throws for an inactive product is not changed (CS-20). | Lena Varga |

| ID | Open question | Owner |
|---|---|---|
| OPN-01 | **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | Lena Varga |
| OPN-03 | Where does the 20-customer portal pilot (`dotnet-r2`) run: on the on-premises `NWWEB01`, in the `azure-r1` test environment, or in `azure-r3` production? May the pilot depend on the Azure test environment, and what is the Azure cutover date inside Q2 2027? The `dotnet-r2` stories need no hosting to be built and verified; the answer sets the pilot date. | Marc Dubois, Ahmed Benali |
| OPN-06 | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) |
| OPN-14 | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). | Ahmed Benali |
| OPN-201 | Once OPN-06 is answered, which release carries the Azure side of customer identity? It is unplanned today. | Ahmed Benali |
| OPN-605 | Where can the response-time test (NFR-02) run against a real SQL Server instance? A local SQL Server container is not assumed. | Ahmed Benali |
| OPN-608 | How is a status change made by StockPilot recorded in the audit `Channel` column, since no `OrderChannel` value exists for StockPilot (ASM-15)? | Lena Varga, Ahmed Benali |
| OPN-08 | Real peak concurrency and request profile for the portal (NFR-01 and NFR-02 tests). | Ahmed Benali |

## 9. Approval record

Decision recorded at approval. (source: ES-31)

| Field | Value |
|---|---|
| Decision (approved, changes requested, rejected) | approved |
| Approver | the requesting user, in the delivery session; product owner of record: Lena Varga, Head of Customer Operations |
| Date | 2026-11-26 |
| Conditions or comments | None given. The open items in section 8, including the pilot host (OPN-03), stay open. |
| Git tag created (`product/dotnet-r2`) | yes, local only (not pushed) |
| Commit that holds the release | the commit tagged `product/dotnet-r2` |
