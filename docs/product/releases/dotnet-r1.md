# Release `dotnet-r1`: Modernised Order Desk for staff, behaviour preserved

> **Release approved on 2026-11-26 by the requesting user. Business case status: Approved for discovery. Not yet approved for build.**
> The release is approved and tagged `product/dotnet-r1` in the local Git repository (not pushed). Nothing described here has been built or deployed. (source: ES-27, ES-31)

## 1. Header

| Field | Value |
|---|---|
| Release tag | `dotnet-r1` |
| Track tag | `track-dotnet` (BA-02 Ordering and customer self-service) |
| Theme | Modernised Order Desk for staff, behaviour preserved |
| Indicative timing | **ASSUMPTION (ASM-19):** Q1 2027. Dates are indicative. |
| Status | approved on 2026-11-26 |
| Document version | 0.1 draft, 2026-11-25. Product owner: Lena Varga (the author is the dispatched Functional Planner agent). |
| Revision history | Version 0.1 draft, 2026-11-25: first draft of the release. |
| Revision | 0.1 draft, 2026-11-25: assumption and open-question wording aligned with the register; "must be answered before `azure-r3`" added to OPN-02 and OPN-12; proposed carrier for OPN-505 and OPN-601 stated; MVE-NET-01 gate and ASM-202 reworded. |
| Revision | 0.1 draft, 2026-11-25: Corrected release dependency and business-decision wording after independent review. |
| Features | FT-NET-01 to FT-NET-09 (ranks 1 to 9) in [backlog-dotnet.md](../backlog-dotnet.md) |
| Epics | EP-NET-01 to EP-NET-06 (EP-NET-01, 02, 03, 04, 05 and 06; epics carry the track tag only) |
| Companion documents | Backlog: [backlog-dotnet.md](../backlog-dotnet.md). Product requirements (release plan): [product-requirements.md](../product-requirements.md), section 9. Experiment: [mve-dotnet.md](../mve-dotnet.md). Index: [backlog.md](../backlog.md). Traceability: [traceability.md](../traceability.md). Next release: [dotnet-r2](./dotnet-r2.md). |

(source: ES-31, BC section 8, ASM-09, ASM-19)

## 2. Release status and Git tag

| Field | Value |
|---|---|
| Git tag name | `product/dotnet-r1` |
| Status | approved on 2026-11-26 |
| Tag created | yes, `product/dotnet-r1`, local only (not pushed) |
| Reason | approved by the requesting user; a local Git repository was created at approval (ASM-14 is resolved) |
| Approver | the requesting user; product owner of record: Lena Varga |

At approval, a local Git repository was created, the product documents were committed, and the tag `product/dotnet-r1` was created on that commit. Nothing was pushed. (source: ES-31)

## 3. Stories in this release

22 stories, all tagged `dotnet-r1`. The set equals the stories tagged `dotnet-r1` in [backlog-dotnet.md](../backlog-dotnet.md). Each story's tag line is `Tags: nw-workshop, track-dotnet, dotnet-r1`. The `Source` column shows `BR/NFR` first (`none` for a pure enabler) and then CS, ES or C items (ASM-13). (source: ES-31, ASM-13)

| Story | Title | Type | MoSCoW | Epic | Source | Tags |
|---|---|---|---|---|---|---|
| US-NET-001 | Convert `Northwind.OrderDesk.Core` to an SDK-style project on `net10.0` | Enabler | Must | EP-NET-01 | none; CS-01, CS-02, ES-14, ES-19 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-002 | Keep one solution and the three projects | Enabler | Must | EP-NET-01 | none; ES-12, ES-13, ES-19 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-003 | Move `Tests` to `net10.0` and keep all 28 tests with unchanged assertions | Enabler | Must | EP-NET-05 | none; CS-18, CS-20, ES-18 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-004 | Pin the pricing rules with a guard test | Enabler | Must | EP-NET-05 | none; CS-20, ES-18 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-005 | Add a build that restores, builds and tests on every change | Enabler | Must | EP-NET-05 | none; CS-19, ES-18 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-006 | Publish the web build output as one named artefact, without deploying | Enabler | Must | EP-NET-05 | none; CS-19 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-007 | Host `Web` on ASP.NET Core with the same URLs | Enabler | Must | EP-NET-01 | none; CS-01, CS-02, ES-14 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-008 | Port the controllers and views and replace `ServiceFactory` with dependency injection | Enabler | Must | EP-NET-01 | none; CS-01, CS-02, CS-20, ES-19 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-009 | Keep anti-forgery checks, the sign-in default and the error page | Enabler | Must | EP-NET-01 | none; CS-02, CS-04, ES-19 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-010 | Read settings through the options pattern | Enabler | Must | EP-NET-02 | NFR-05; CS-14, CS-17, ES-15 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-011 | Connect to the database without a password in any file | Enabler | Must | EP-NET-02 | NFR-05; CS-13, ES-17 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-012 | Add a check that no secret is committed | Enabler | Must | EP-NET-02 | NFR-05; ES-17 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-013 | Implement the logger seam over `ILogger<T>` and remove the Event Log | Enabler | Must | EP-NET-03 | none; CS-15, ES-16, ES-19 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-014 | Log unhandled web errors through the same logger | Enabler | Must | EP-NET-03 | none; CS-15, ES-16 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-015 | Choose the log destination and level by configuration only | Enabler | Must | EP-NET-03 | none; CS-15, CS-22, ES-16 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-016 | Make the draft order save and restore without loss | Enabler | Must | EP-NET-04 | none; CS-16 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-017 | Keep the draft in a replaceable store that is private to the signed-in user | Enabler | Must | EP-NET-04 | none; CS-16, C-05 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-018 | Expire an idle draft after 60 minutes | Enabler | Must | EP-NET-04 | none; CS-16 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-019 | Replace Windows authentication with Microsoft Entra ID sign-in for staff | Enabler | Must | EP-NET-06 | NFR-04; CS-04 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-020 | Keep the signed-in name as the "created by" and "changed by" value | Enabler | Must | EP-NET-06 | NFR-04, NFR-08; CS-04 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-021 | Sign out and refuse an outside return address | Enabler | Must | EP-NET-06 | NFR-04; CS-04 | `nw-workshop, track-dotnet, dotnet-r1` |
| US-NET-022 | Set the order date from one clock in the business time zone | Enabler | Should | EP-NET-01 | none; CS-20, ES-19 | `nw-workshop, track-dotnet, dotnet-r1` |

Counts: 22 stories, all Enabler; Must 21, Should 1. Open items that sit inside this track and are recorded in the stories: OPN-601 (US-NET-022), OPN-602 (US-NET-005) and OPN-603 (US-NET-017). (source: ES-29)

## 4. BR and NFR covered

This release adds no new business requirement. It covers NFR-05 and NFR-04 for staff, and it protects the pricing rules (CS-20) by keeping all 28 existing tests with unchanged assertions (OrderServiceTests 9, OrderStatusRulesTests 4, PricingServiceTests 15). `full` means everything that this release's slices set out to deliver for the identifier is in the release. `partly` means a part is delivered and the rest is in another release or is unplanned. (source: NFR-04, NFR-05, CS-20, ES-18, ES-06)

| Identifier | Coverage | What part is covered | Stories |
|---|---|---|---|
| NFR-05 | full for the code side | No secret in code or repository files: settings through the options pattern, a connection without a password, a check that fails when a secret is committed. The Azure side (Key Vault, managed identity, private endpoint) is in `track-azure` (PAIR-02). | US-NET-010, US-NET-011, US-NET-012 |
| NFR-04 | partly | Staff sign in with Microsoft Entra ID; the signed-in name keeps its meaning in the audit columns. Customer sign-in is in `dotnet-r2`. The Azure prerequisites are in `track-azure` (PAIR-01). | US-NET-019, US-NET-020, US-NET-021 |
| (none) CS-20 | protected | The 28 tests keep every assertion, and a guard test pins the figures 5 % from 50 units, 8 % from 100 units, 2 % for Gold from EUR 1,000 and rounding half away from zero. No pricing rule changes. | US-NET-003, US-NET-004, US-NET-008, US-NET-022 |

Touched but not counted as coverage: NFR-08 (US-NET-020 only keeps the meaning of `CreatedBy` and `ChangedBy`; audit coverage is in `dotnet-r2`) and C-05 (US-NET-017 keeps the draft out of the order store). (source: NFR-08, C-05)

## 5. What this release leaves out, and where it goes

| Left out | Where it goes |
|---|---|
| Every portal feature (BR-01 to BR-06, BR-10, BR-12) | `dotnet-r2` |
| NFR-02 (response time), NFR-07 (WCAG 2.2 level AA), NFR-08 audit coverage | `dotnet-r2` |
| French and English (BR-11) | `dotnet-r2` |
| BR-07 invoices, BR-08 customer administration, BR-09 Shipped e-mail, success-measure figures | `dotnet-r3` |
| Dutch (BR-11), provider-specific customer identity, audit fixes in the StockPilot SQL scripts | Unplanned (OQ-02, OQ-01, OPN-14) |
| Azure work: landing zone, hosting, Key Vault, Log Analytics, deploy pipeline | `track-azure` releases ([backlog-azure.md](../backlog-azure.md)) |

(source: BR-01, BR-07, BR-11, NFR-02, NFR-07, NFR-08, ES-31)

## 6. Open items that touch another track

This release does not wait for another track: every story in it is verifiable inside the .NET track with the stand-ins named in the story. Where running this release needs a decision or a change from the Azure track, it is recorded below as an OPEN item and not assumed. The stand-ins are a configuration value, an in-memory fake or a test authentication handler (ASM-602). The direction wording is the wording of section 8 of [backlog.md](../backlog.md). (source: ES-31, ASM-602)

| OPN | Direction | Need | Owner | Stand-in used here |
|---|---|---|---|---|
| OPN-02 | `track-azure` and `track-dotnet` | Who owns CS-13 to CS-17 and Entra staff sign-in changes? Must `azure-r1` run the existing .NET Framework 4.8 build unmodified? Must be answered before `azure-r3` is approved. | Ahmed Benali | The settings come from configuration; sign-in is tested with a test handler (US-NET-010, US-NET-011, US-NET-019). |
| OPN-12 | `track-azure` from `track-dotnet` | Cross-track, `track-azure` from `track-dotnet`: which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. Must be answered before `azure-r3` is approved. | Ahmed Benali | The settings keys `Authentication:Staff:Authority` and `ClientId` take any value (US-NET-019). |
| OPN-506 | `track-azure` and `track-dotnet` (`azure-r1`); `track-azure` from `track-dotnet` (`dotnet-r1`) | What does the `.NET` build hand to the deploy pipeline (artefact name and format)? | Ahmed Benali | The artefact name `orderdesk-web` is a stand-in (US-NET-006, ASM-603). |

(source: OPN-02, OPN-12, OPN-506, ES-31)

## 7. Intra-track gate

MVE-NET-01 (see [mve-dotnet.md](../mve-dotnet.md)) tests the move that this release makes: `Core` and `Tests` on `net10.0` with 28 tests passing and unchanged assertions (ASM-202). MVE-NET-01 rehearses the `dotnet-r1` modernisation. A PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` content is revisited before `dotnet-r2` is approved. It is a gate inside the .NET track and never a wait on another track. MVE-NET-01 is designed and not executed; no result is claimed here. (source: ASM-202, CS-20, ES-18, ES-27)

## 8. Assumptions and OPEN tables

Items below are those cited in this file. IDs up to 24 and 201 and 202 are reused unchanged; IDs 601 and above are new in [backlog-dotnet.md](../backlog-dotnet.md). OPN-505 is copied from [backlog-azure.md](../backlog-azure.md) and OPN-701 from [backlog.md](../backlog.md). (source: ES-03, ES-04)

| ID | Assumption | Owner |
|---|---|---|
| ASM-13 | Enabler stories trace to CS and ES items; the traceability table shows "no BR/NFR" for them. | Lena Varga |
| ASM-14 | Git tags `product/<track>-r<n>` are written as "pending approval"; none is created (the folder is not a Git repository). | Lena Varga |
| ASM-19 | Release dates are indicative. | Marc Dubois, Lena Varga |
| ASM-202 | An MVE outcome is an input to approving the release it rehearses and the release built on it. MVE-AZ-01 informs `azure-r1`. MVE-NET-01 rehearses `dotnet-r1`: a PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. An MVE is a gate inside its own track and never a wait on another track. | Lena Varga |
| ASM-09 | Release split: three per track; the intake's pilot at `dotnet-r1` is replaced by pilot at `dotnet-r2`; general availability at `dotnet-r3`; dates to be confirmed. | Lena Varga |
| ASM-602 | Acceptance criteria are checked with stand-ins: in-memory fakes (`InMemoryOrderDesk`, `RecordingLogger`), an in-process test host, test authentication handlers, configuration values, temporary folders, fake mail and invoice sources, and a text check of SQL scripts. A local SQL Server container is not assumed and nothing is deployed (ES-27). | Ahmed Benali |
| ASM-603 | The CI build only builds, tests and publishes; it never deploys (deploy is the Azure track, CS-19). It runs on Windows, macOS and Linux runners. The artefact name `orderdesk-web` is a stand-in until OPN-506 is answered. | Ahmed Benali |

| ID | Open question | Owner |
|---|---|---|
| OPN-02 | Who owns CS-13 to CS-17 and Entra staff sign-in changes? Must `azure-r1` run the existing .NET Framework 4.8 build unmodified? Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-12 | Cross-track, `track-azure` from `track-dotnet`: which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-14 | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). | Ahmed Benali |
| OPN-505 | If the target database stays in UTC, who changes the code that uses `DateTime.Now` and `GETDATE()` (a `track-dotnet` change), and in which release? See also OPN-601 (track-dotnet, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. | Ahmed Benali |
| OPN-506 | What does the `.NET` build hand to the deploy pipeline (artefact name and format)? | Ahmed Benali |
| OPN-601 | Does the price-agreement validity check (the database function `GETDATE()` in `SqlOrderDeskStore`) stay on database time, or does the application supply "today", and who changes it? Pricing results must not change (CS-20). See also OPN-505 (track-azure, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. | Ahmed Benali |
| OPN-602 | Which continuous-integration tool and which definition syntax does the team use for the build of US-NET-005? | Ahmed Benali |
| OPN-603 | Where is the draft order kept in production (a table in `NorthwindOrders` or another place), without a second order database (C-05) and without a cache service (ES-21)? | Ahmed Benali |
| OPN-701 | OPN-505 and OPN-601 ask the same question and now cross-refer; should they be merged into one item with one owner? | Ahmed Benali |

## 9. Approval record

Decision recorded at approval. (source: ES-31)

| Field | Value |
|---|---|
| Decision (approved, changes requested, rejected) | approved |
| Approver | the requesting user, in the delivery session; product owner of record: Lena Varga, Head of Customer Operations |
| Date | 2026-11-26 |
| Conditions or comments | None given. The open items in section 8 stay open. |
| Git tag created (`product/dotnet-r1`) | yes, local only (not pushed) |
| Commit that holds the release | the commit tagged `product/dotnet-r1` |
