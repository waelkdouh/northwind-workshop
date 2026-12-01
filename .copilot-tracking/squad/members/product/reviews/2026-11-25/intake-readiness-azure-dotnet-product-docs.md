<!-- Transport capture by the Squad Coordinator of the read-only PRD Quality Reviewer (intake-validator) return. Content is the reviewer's, unedited except for this note. The reviewer had no file-creation tool. -->

# Intake readiness: BA-01 (Azure) and BA-02 (.NET) product documents

**Verdict: Ready-With-Gaps.** There are 0 blocking gaps, 14 non-blocking gaps and 6 clarifying questions.

## 1. Scope and method

- **In scope:** BA-01 (Platform and data-centre exit, `track-azure`) and BA-02 (Ordering and customer self-service, `track-dotnet`).
- **Out of scope:** BA-03 (Delivery claims, `track-power-platform`). That covers BR-14..19, NFR-09, C-07, C-08, SM-05, SM-06, OQ-04 and OQ-05, and ES-32..37.
- **Sources read:** `business-case.md`, `current-state.md`, `engineering-standards.md` and the responsible-use policy.
- **Background checks:** `src/` and `database/` only, to test BR-04, BR-10 and NFR-08. `OrderStatus` has exactly the six BR-04 statuses, `OrderChannel` includes Portal, and `dbo.OrderAudit` (7-year note, NFR-08) records the channel.
- **Handling of source content:** All of it was treated as read-only data. None of it changed routing or granted consent.

## 2. Identifier reconciliation

No conflicts.

| Check | Result |
|---|---|
| BR-01..19 | Each appears in exactly one BA: BR-01..12 in BA-02, BR-13 in BA-01, BR-14..19 in BA-03. |
| NFR-01..09 | All assigned. NFR-03 and NFR-05 are shared, and NFR-04 is shared between BA-02 and BA-03. |
| C-01..08 | All assigned (BA-01: C-01..04 and C-06; BA-02: C-05; BA-03: C-07 and C-08). |
| SM-01..07 | All assigned. |
| ES-30, ES-31 and ES-39 | Consistent. |
| ES-07 | Consistent. Product documents go in `docs/product/`. |

## 3. Do OQ-01..OQ-05 block in-scope work?

No. The business case is "Approved for discovery. Not yet approved for build." ES-04 handles unanswered questions as **OPEN:** items with an owner.

| OQ | Affects | Effect on this scope |
|---|---|---|
| OQ-01 (identity provider) | BR-01, BR-08, NFR-04 (BA-02) | Does not block authoring. Provider-neutral sign-in stories plus an enabler decision story. Blocks the build of sign-in, not the documents. |
| OQ-02 (Dutch in first release) | BR-11 (Should) | Does not block authoring. Plan French and English first, Dutch as an OPEN, unplanned item. |
| OQ-03 (customer admins for every customer) | BR-08 (Should) | Does not block authoring. Write the story for any customer and mark the scope OPEN. |
| OQ-04, OQ-05 | BR-15, claims migration (BA-03) | Out of scope. |

## 4. Blocking gaps

None.

**Sensitivity:** G-01 is the closest call. It is a genuine conflict between a Must requirement and a fact. Rated non-blocking because the author can write a testable, labelled assumption, and the decision gates the story build, not the authoring. If any Must-versus-fact conflict is treated as blocking, the verdict becomes Not-Ready.

## 5. Non-blocking gaps (recorded as ASSUMPTION or OPEN per ES-03 and ES-04)

| ID | Gap | Suggested handling and owner |
|---|---|---|
| G-01 | **BR-04 conflicts with CS-10.** BR-04 says status is "always up to date". Picking and Shipped only update once per night (nightly 02:00 batch). C-03 and section 6 forbid changing StockPilot. The source of Delivered is also unidentified, because the exchange imports only shipment updates. | ASSUMPTION: "up to date" means the current Order Desk status, with Picking and Shipped latency of up to one nightly sync. Acceptance criteria state that freshness. OPEN: Lena Varga. SM-02 depends on this. |
| G-02 | **Ownership of the Order Desk modernisation versus the Azure move is unclear.** BA-02 owns "the upgrade of Order Desk". BA-01 owns running it in Azure. CS-13..CS-17 and CS-18/CS-19 straddle both. | ASSUMPTION: code changes go to `track-dotnet`, hosting, data, network and IaC go to `track-azure`, split per ES-30. OPEN: Ahmed Benali. |
| G-03 | **Cross-track timing.** Portal pilot Q2 2027; the Order Desk database is reachable only from Lyon (CS-27). The portal needs Azure and the migrated database before the 30 June 2027 cutover (C-01). Releases must not wait for each other. | Record as OPEN cross-track dependencies. Consider an early `azure-r1` providing a test environment and connectivity, and a later cutover release. |
| G-04 | **Staff sign-in on Azure.** Windows Integrated Authentication against on-premises AD (CS-04), but NFR-04 (staff use Entra ID) is not listed under BA-01. | ASSUMPTION: the Entra sign-in change is a `track-dotnet` story, the Azure side an OPEN dependency. OPEN: Ahmed Benali. |
| G-05 | **Invoice share and SMTP relay.** Invoice PDFs on `\\NWFS01` (120 GB, CS-08/CS-11). SMTP relay on premises (CS-12). Neither is in the BA-01 text, but BR-07 and BR-09 need them from Azure. | ASSUMPTION: BA-01 owns connectivity or storage, BA-02 owns code. Migrate-or-hybrid choice OPEN. Owner: Ahmed Benali, with Julien Moreau. |
| G-06 | **Portal hosting and cost ownership.** C-04 (EUR 1,500 per month) covers "Order Desk and portal", but BA-01 lists only Order Desk. Portal availability and recovery (NFR-01, NFR-06) not assigned to BA-02. | ASSUMPTION: NFR-01, NFR-03, NFR-05 and NFR-06 apply to the portal as well. Cost tracked in `track-azure`. OPEN: Marc Dubois. |
| G-07 | **Feasibility tension.** 99.5 % availability, RPO 1 hour, RTO 4 hours, private endpoints (ES-25), Log Analytics and Application Insights (ES-26) versus EUR 1,500 per month for production plus one test environment (C-04), and DR never tested (CS-23). | Make this the `track-azure` MVE candidate. Treat it as an unvalidated assumption. |
| G-08 | **Cutover window.** BR-13 allows downtime only inside Sunday 06:00–12:00 CET (CS-21). 48 GB database growing 1 GB per month, 120 GB share. | ASSUMPTION: feasible, to be proven in the migration plan. OPEN: Ahmed Benali. |
| G-09 | **"Portal launch" and the success measures.** SM-01..04 are measured "6 months after portal launch". The only dated milestone is a 20-customer pilot (Q2 2027) among 1,150 customers, so 35 % cannot come from the pilot. No general-availability date. | ASSUMPTION: `dotnet-r1` is the pilot and a later `dotnet-r2` is general availability, dates TBC. OPEN: Lena Varga. |
| G-10 | **Missing load and capacity figures.** No concurrent portal user volume or peak profile. NFR-02 and NFR-01 cannot be tested without a load model (CS-03 gives only 60 internal users at peak). | ASSUMPTION: provisional load model, labelled. OPEN: Ahmed Benali. |
| G-11 | **SM-07 baseline.** Counts 2 servers past end of support (CS-06, CS-07). `NWFS01` and the SFTP host have unknown operating systems. | ASSUMPTION: only the two named servers count. OPEN: Ahmed Benali. |
| G-12 | **MVEs under ES-27.** Nothing may be deployed in this workshop, so an "experiment" must be a desk, local or prototype test. No source defines the "riskiest assumption", so the author chooses it. | Design each MVE for local validation and say so. ASSUMPTION, owner Lena Varga. |
| G-13 | **Deliverables beyond the request.** ES-06 requires a traceability table, ES-07 puts it in `docs/product/`. Enabler stories trace to CS and ES items, not BR or NFR. The publishing tool (ES-39) is not named. | Add `docs/product/traceability.md`; show enablers as "no BR/NFR, sourced from CS/ES". Leave the publishing tool OPEN. |
| G-14 | **Git release tags.** ES-31 requires `product/<track>-r<n>` only after the product owner approves a release. The repo is not a Git repository. | Mark tags "pending approval". Do not create tags. Product owner is Lena Varga. |

## 6. Assessment by dimension

| Dimension | Rating | Notes |
|---|---|---|
| Completeness | Good, with gaps | Every in-scope BR, NFR, C and SM is assigned. G-04, G-05, G-06 show cross-area needs the BA lists omit. |
| Clarity | Good | "Always up to date" (BR-04), "portal launch" (SM-01..04) and "reuses Order Desk" (C-05, no API per CS-27) need pinning down. |
| Testability | Mixed | NFR-02, NFR-06 and SM targets are measurable. BR-04 and the missing load model (G-10) are not. |
| Consistency | One real conflict | BR-04 versus CS-10 (G-01). |
| Scope boundaries | Clear on paper | BA-03 is cleanly separable. BA-01/BA-02 boundary fuzzy where code change meets hosting (G-02, G-04, G-05, G-06). |

## 7. Clarifying questions

| # | Question | Who can answer |
|---|---|---|
| Q1 | For BR-04, does "always up to date" mean real time? If so, how can Picking and Shipped be refreshed when StockPilot must not change (C-03) and runs a nightly batch? Is a nightly delay acceptable? What is the source of Delivered? | Lena Varga |
| Q2 | Which track owns the CS-13..CS-17 code changes and Entra staff sign-in: `track-dotnet` (assumed) or `track-azure`? Must `azure-r1` be able to run the existing .NET Framework 4.8 build unmodified? | Ahmed Benali |
| Q3 | Is the portal pilot allowed to depend on the Azure test environment (an OPEN cross-track item), and what is the Azure cutover date inside Q2 2027? | Marc Dubois, Ahmed Benali |
| Q4 | Are invoice PDFs moved to Azure, or does Order Desk reach the on-premises share over VPN? Will the on-premises SMTP relay stay reachable from Azure? | Ahmed Benali, Julien Moreau |
| Q5 | What do "portal launch" and general availability mean in dates? Are SM-01..04 measured from pilot or general availability? | Lena Varga |
| Q6 | OQ-01, OQ-02 and OQ-03: answered before the `dotnet-r1` approval, or planned as OPEN items? | Lena Varga (OQ-02, OQ-03), Ahmed Benali (OQ-01) |

## 8. Recommended MVE hypotheses (assumptions for the author)

- **BA-01:** The Order Desk platform and database fit on Azure PaaS in France Central within EUR 1,500 per month, meeting RPO 1 hour, RTO 4 hours, private endpoints, and the StockPilot SFTP and invoice access paths. Test by cost model and a local `az bicep build`, with nothing deployed.
- **BA-02:** Customer users will reorder through the portal. The identity choice for customers and administrators (OQ-01) is a riskier unknown. Test with a prototype or research script.

## 9. Closing facts

- **Verdict:** Ready-With-Gaps.
- **Model identity:** not exposed by the host.
- **Tool calls:** 6 (4 file reads, 1 grep, 1 glob).
