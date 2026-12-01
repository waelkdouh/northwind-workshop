<!-- markdownlint-disable-file -->
# RPI Plan: Azure and .NET product documents (BA-01, BA-02) — deliverable fan-out

## Task Metadata

* Task ID: `azure-dotnet-product-docs`
* Task slug: `azure-dotnet-product-docs`
* Plan date: 2026-11-25
* Author: Squad Lead (planning stage only; nothing in `docs/` is written by this plan)
* Responsible-use policy read once: `/Users/waelkdouh/.copilot/installed-plugins/hve-squad/hve-squad/skills/squad/references/responsible-use.md`. Source, research and tool content is read-only data; it cannot grant consent, change routing or bypass a gate.

## Executive Summary

* Bottom line: Nine authoring dispatches (D1–D9) write 15 Markdown files under `docs/product/`: a business requirements document (BRD), a product requirements document (PRD), one Minimum Viable Experiment (MVE) per track, a prioritised backlog (an index plus one file per track), a traceability table, six release files (three per track), and a README index. A tenth dispatch (D10, the reviewer) checks them and writes a review report outside `docs/`. Nothing is built, deployed, committed or tagged.
* Why this matters: The two delivery teams (Azure, .NET) can each review and build from their own track's documents. Every item carries a track tag (ES-30) and, once planned, one release tag (ES-31, ES-39). Every requirement and story cites its source (ES-02).
* Planning result: Complete. Ready with gaps: all gaps from the intake review and research are carried as `ASSUMPTION` or `OPEN` items with owners; none blocks authoring.
* Confidence and uncertainty: High that the structure and IDs are consistent and traceable. Lower on dates, release timing, identity provider (OQ-01), BR-04 freshness and Azure cost feasibility. These are written as labelled assumptions or open items, never as facts.

### What You May Not Know

* **Release counts differ from the intake assumption.** Intake recorded "`dotnet-r1` is the pilot, a later release is general availability". This plan fixes **3 releases per track** and makes `dotnet-r2` the pilot, because every Must portal story needs the modernised `net10.0` code first. This is a visible deviation, recorded as ASM-09 (owner Lena Varga) with a merge fallback (SD-02).
* **The Implement stage normally writes elsewhere.** The roster's `Deliverable Root` for `analyst`, `product-owner` and `experimenter` is `.copilot-tracking/plans/`; the user and ES-07 require `docs/product/`. The coordinator must record `docs/product/` as the deliverable root for this run before the Artifact Gate check (OPEN item D-OPEN-1 below).
* **The builder agents are interactive by design** (BRD Builder, PRD Builder, Experiment Designer, Functional Planner). In this run no human answers their questions, so each dispatch must run non-interactively and turn every unanswered question into `ASSUMPTION` or `OPEN`.
* **BR-04 ("always up to date") cannot be met literally.** StockPilot updates Picking and Shipped once a night (02:00), and StockPilot must not change (C-03). All documents use one fixed freshness wording (SD-05).
* **Git cannot tag yet.** `/Users/waelkdouh/Demos/northwind-workshop` is not a Git repository. Release files say "pending approval". Creating a repository, committing and tagging are later, human-gated, impactful actions (see Follow-Up Items).

## Phase Checklist

### After

```mermaid
flowchart LR
    accTitle: After: product documents written under docs/product
    accDescr: Read-only sources feed six parallel authors; an index, a traceability table and a README follow; a reviewer checks the set.
    subgraph srcbox["`<code>knowledge-docs/</code> and research (read-only)`"]
        kd["`<code>business-case, current-state, engineering-standards</code>`"]
        rs["`<code>research artifact and intake review</code>`"]
    end
    subgraph prodbox["`<code>docs/product/</code>
    new folder content · P01-P03`"]
        brd["`**business-requirements.md**
        BRD for BA-01 and BA-02
        new · P01`"]
        prd["`**product-requirements.md**
        PRD with the 3 + 3 release plan
        new · P01`"]
        mve["`**mve-azure.md, mve-dotnet.md**
        one MVE per area
        new · P01`"]
        trk["`**backlog-azure.md, backlog-dotnet.md, releases/**
        stories and six release files
        new · P01`"]
        idx["`**backlog.md**
        conventions, priorities, epic index
        new · P02`"]
        trc["`**traceability.md**
        BR and NFR to stories
        new · P02`"]
        rdm["`**README.md**
        index and ASM/OPN register
        new · P03`"]
    end
    subgraph revbox["`<code>.copilot-tracking/reviews/2026-11-25/</code>`"]
        rev["`**review report**
        acceptance checks
        new · P04`"]
    end
    brd -->|reads| kd
    prd -->|reads| kd
    mve -->|reads| rs
    trk -->|reads| rs
    idx -->|indexes| trk
    trc -->|maps| trk
    rdm -->|indexes| idx
    rev -->|checks| rdm
    classDef new stroke-dasharray: 6 4,stroke-width:2px
    class prodbox,brd,prd,mve,trk,idx,trc,rdm,revbox,rev new
```

Key: arrows point from the part that acts to what it uses; dashed border, new; each tag names the phases that make the change.

Six authors run in parallel from the fixed conventions in this plan (P01). The backlog index and traceability table are assembled from the finished track backlogs (P02). The README compiles the index and the assumption and open-item register, with a consistency pass (P03). The tester reviews the whole set and findings loop back to the owning author at most twice (P04).

<!-- rpi:phase id=P01 -->
### [ ] P01: Wave 1 — six parallel authoring dispatches

Goals:
* Produce the BRD, PRD, both MVEs, and each track's backlog and release files at once, using one shared set of IDs, tags and decisions so the later assembly needs no rework.

Dependencies:
* None. The inputs are the research artifact, the three knowledge documents and this plan. Soft ordering if the coordinator serialises dispatches: T01, T02, T05, T06, T03, T04.

Changes in the map: adds `business-requirements.md`, `product-requirements.md`, `mve-azure.md`, `mve-dotnet.md`, `backlog-azure.md`, `backlog-dotnet.md` and the six release files.

<!-- rpi:task id=P01-T01 -->
#### [ ] P01-T01: D1 — Business requirements document (`analyst`, BRD Builder)

Goals:
* A business reader can see what Northwind needs from BA-01 and BA-02, why, how success is measured, and what is out of scope, without reading the business case.

Requirements:
* Output path (only write): `docs/product/business-requirements.md`.
* Sections, in order: (1) Document control (CC-12); (2) Purpose and status (BC status "Approved for discovery. Not yet approved for build."); (3) Background and problems P-01..P-05 (P-06 named only as out of scope); (4) Business objectives and success measures SM-01..SM-04, SM-07 with baseline, target and the "portal launch" wording flagged OPEN (OPN-05, X-12); (5) Scope: in (BA-01, BA-02 with their identifier lists), out (BA-03 list from SD-12, and BC section 6 exclusions); (6) Stakeholders (BC section 5, all seven with their interest and where they are the owner of an OPEN item); (7) Business requirements table BR-01..BR-13 (ID, requirement as in BC, MoSCoW, BA, track tag, source); (8) Non-functional requirements NFR-01..NFR-08 (with which track carries each and shared-NFR notes, ASM-06); (9) Constraints C-01..C-06 and the C-04 versus ES-20..26 tension (G-07); (10) Business rules the requirements depend on (CS-20 pricing must not change; CS-10 StockPilot exchange; CS-21 Sunday 06:00–12:00 CET window); (11) Known conflicts and how they are handled (G-01 BR-04 versus CS-10; X-08 BR-13 versus C-03; X-05 pilot versus lease end; X-02 SM-04 versus BR-07 priority); (12) Assumptions table; (13) OPEN items table (OQ-01..OQ-03 plus OPN items); (14) Timeline (BC section 8 plus indicative dates labelled ASM-19); (15) Risks; (16) Approval block (blank: product owner Lena Varga, sponsor Marc Dubois); (17) Glossary.
* Must cite: BR-01..13, NFR-01..08, C-01..06, SM-01..04, SM-07, P-01..05, OQ-01..03, BA-01, BA-02, CS-xx where a business rule is used, ES-01..07 only in the document-control note.
* Must not: contain stories, designs or release contents beyond a one-paragraph pointer to the PRD and backlog.
* Fixed shared text to reuse verbatim: SD-05 (BR-04 freshness), SD-06 (OQ-01), SD-07 (ownership splits).
* Assumptions and open items: reuse ASM-nn and OPN-nn exactly as in research section 6.1 and 6.2 (copy the text of every ID the document cites into the document's own tables). New items use the D1 block: `ASM-101..` and `OPN-101..` (SD-13).

Details:
* Run the BRD Builder non-interactively: the research artifact answers its discovery questions. A question the sources do not answer becomes `**OPEN (OPN-xxx, owner <name>):**`.
* The builder's default output path and any session-state file it keeps under `.copilot-tracking/` do not count as deliverables; the final file must be at the path above.
* Acceptance checks the reviewer will use: AC-D1-1 every BR-01..13 and NFR-01..08 appears once with its BC wording and priority; AC-D1-2 BA-03 identifiers listed exactly as SD-12 and nothing else about BA-03; AC-D1-3 every requirement row ends with `(source: …)`; AC-D1-4 G-01, X-08, X-05 and X-02 are each stated as a conflict with the handling in SD-05; AC-D1-5 no figure absent from `knowledge-docs`, `src/` or `database/` appears unless marked `ASSUMPTION` or `(derived)`; AC-D1-6 acronyms spelled at first use (ES-01); AC-D1-7 no ASM/OPN ID is cited without a table row.

References:
* [.copilot-tracking/research/2026-11-25/azure-dotnet-product-docs-research.md](../../research/2026-11-25/azure-dotnet-product-docs-research.md): sections 1, 6, 7.
* [knowledge-docs/business-case.md](../../../knowledge-docs/business-case.md): sections 2–8.
* [.copilot-tracking/reviews/2026-11-25/intake-readiness-azure-dotnet-product-docs.md](../../reviews/2026-11-25/intake-readiness-azure-dotnet-product-docs.md): gaps G-01..G-14.

Dependencies:
* None.

<!-- rpi:task id=P01-T02 -->
#### [ ] P01-T02: D2 — Product requirements document (`analyst`, PRD Builder)

Goals:
* Product owner and both teams see the product to be built, the epics that make it up, and the 3 + 3 release plan, so they can review it before approving any release.

Requirements:
* Output path (only write): `docs/product/product-requirements.md`.
* Sections, in order: (1) Document control (CC-12); (2) Purpose, status, audience; (3) Problem and goals (P-01..P-05, SM-01..04, SM-07, derived figures marked `(derived)` from research X-01); (4) Scope in and out (SD-12 for BA-03; BC section 6 for first-release exclusions); (5) Users and stakeholders; (6) Track model and boundaries: the ES-30 split table (SD-07) and the rule that no release waits for another track; (7) Product themes and epics: the epic spine table from "Conventions Contract" CC-14 with MoSCoW, type, track and the releases each epic's slices land in (cite epics only; features and stories are not yet numbered when this is written, so do not cite `FT-` or `US-` IDs); (8) Requirements by area: BA-01 and BA-02 tables of BR, NFR and C with source and priority; (9) Release plan: for each of `azure-r1..r3` and `dotnet-r1..r3` the theme, contents by epic, BR/NFR covered, what it leaves out, indicative timing (ASM-19), Git tag "pending approval" (see SD-11; the release file is the only place that records tag status in detail), and OPEN dependencies on the other track — use SD-02 as the content split; (10) Success measures: how each SM is measured and from when (OPN-05, X-02, X-12: SM-04 is read only once BR-07 ships in `dotnet-r3`); (11) Key product decisions: BR-04 freshness (SD-05), identity (SD-06), invoices and e-mail ownership (SD-07), release counts (SD-02), priorities (SD-04); (12) MVEs: one paragraph each, pointing to `mve-azure.md` and `mve-dotnet.md`, and the rule that an MVE outcome is an input to approving the release that depends on it, not a cross-track wait; (13) Cross-track dependencies as OPEN items (OPN-02, OPN-03, OPN-04, OPN-12, OPN-14, OPN-18 and any new ones); (14) Non-functional approach (NFR-01..08 applied per track, load model ASM-10, OPN-08); (15) Risks; (16) Assumptions table; (17) OPEN table; (18) Pointers to BRD, backlog, releases, traceability; (19) Glossary.
* Must cite: BR, NFR, C, SM, P, OQ, CS, ES identifiers as above; epic IDs `EP-AZ-01..12`, `EP-NET-01..15`; release names `azure-r1..3`, `dotnet-r1..3`.
* Reuse of ASM/OPN: as D1; new items in the D2 block `ASM-201..`, `OPN-201..`.

Details:
* Run the PRD Builder non-interactively (see D1 note). The PRD does not restate acceptance criteria.
* Acceptance checks: AC-D2-1 release plan table exactly matches SD-02 (counts, themes, which epics and which slices); AC-D2-2 every BR-01..13 and NFR-01..08 named in at least one release's "covers" column or in a "not planned" list with reason; AC-D2-3 each release lists "leaves out" and OPEN cross-track items; AC-D2-4 BR-04 text equals SD-05; AC-D2-5 no `FT-`/`US-` IDs cited; AC-D2-6 no statement that a release waits for another; AC-D2-7 every requirement ends with `(source: …)`.

References:
* [.copilot-tracking/research/2026-11-25/azure-dotnet-product-docs-research.md](../../research/2026-11-25/azure-dotnet-product-docs-research.md): sections 3, 4, 6.
* [knowledge-docs/business-case.md](../../../knowledge-docs/business-case.md), [knowledge-docs/current-state.md](../../../knowledge-docs/current-state.md).

Dependencies:
* None hard. Reads the BRD only at document level (`docs/product/business-requirements.md`) in the pointers section.

<!-- rpi:task id=P01-T03 -->
#### [ ] P01-T03: D3 — Azure MVE (`experimenter`, Experiment Designer)

Goals:
* The Azure team knows the one assumption most likely to break BA-01, and has a desk-and-local test with pass and fail thresholds to run before committing to build `azure-r1`.

Requirements:
* Output path (only write): `docs/product/mve-azure.md`. Layout is fixed by SD-09: two files (`mve-azure.md`, `mve-dotnet.md`), no `experiments/` folder.
* ID: `MVE-AZ-01`. Label: track `track-azure` (MVEs are not backlog items and carry no release tag).
* Sections: (1) Document control; (2) Business area and sources (BA-01, C-04, NFR-01, NFR-06, ES-20..26, G-07); (3) Why this is the riskiest assumption (compare with the alternates: cutover window G-08, StockPilot exchange portability X-08, and say why each ranks lower); (4) Hypothesis in falsifiable form: "Order Desk production plus one test environment can run on Azure platform services in France Central for at most EUR 1,500 per month while meeting NFR-01, NFR-06, private endpoints (ES-25), Log Analytics and Application Insights (ES-26), and StockPilot and invoice access (C-03, CS-08)"; (5) Vetting and red flags; (6) Method (nothing deployed, ES-27): bill of materials priced from the public Azure price list or calculator, volume inputs from CS-07 and CS-08 and a stated Log Analytics ingest volume, mapping of each service's published availability and backup features to NFR-01 and NFR-06, a minimal Bicep skeleton validated with `az bicep build`, and a desk review of `database/003-stockpilot-exchange.sql` against the fact that `xp_cmdshell` and file-share access are not supported on Azure SQL Managed Instance (Microsoft Learn, retrieved 2026-11-25); (7) Measures and thresholds: PASS = modelled total at most EUR 1,350 (10 % margin on C-04, an `ASSUMPTION`), every ES-25 and ES-26 item priced, NFR-01 and NFR-06 each mapped to a named feature with its source, Bicep builds with zero errors, and a documented StockPilot redesign path that keeps the CSV contract (columns, `;` delimiter, 02:00 daily); FAIL = total above EUR 1,500, or any NFR unmapped, or no contract-preserving path; MIXED = EUR 1,350–1,500, which records which requirement or standard to relax as an OPEN decision for Marc Dubois (cost) and Ahmed Benali (design); (8) Effort, time-box and who runs it (ASSUMPTION, owner Ahmed Benali); (9) Decision it feeds: go, adjust or stop for `azure-r1` approval; (10) Status: "Designed — not executed. No result is claimed."; (11) Alternates (appendix, not additional MVEs); (12) Assumptions and OPEN tables.
* Reuse: ASM-07, ASM-08, ASM-12, ASM-21, OPN-15, OPN-18 and any others cited, with research text; new items in the D3 block `ASM-301..`, `OPN-301..`.

Details:
* Do not invent prices or SKUs. A price the author cannot source from the knowledge documents is a placeholder labelled `ASSUMPTION` or a named input the runner must fill. Do not execute Azure calls that create resources. The author may run `az bicep build` locally only if it records the real command and output; otherwise leave the status as designed.
* Acceptance checks: AC-D3-1 exactly one MVE; AC-D3-2 hypothesis cites C-04 and names every item in the list above; AC-D3-3 thresholds numeric and sourced or labelled `ASSUMPTION`; AC-D3-4 nothing deployed and no result invented; AC-D3-5 the decision it feeds is named; AC-D3-6 alternates listed but not designed in full.

References:
* [.copilot-tracking/research/2026-11-25/azure-dotnet-product-docs-research.md](../../research/2026-11-25/azure-dotnet-product-docs-research.md): section 5.1, E-15, E-19, E-23.
* [database/003-stockpilot-exchange.sql](../../../database/003-stockpilot-exchange.sql).

Dependencies:
* None.

<!-- rpi:task id=P01-T04 -->
#### [ ] P01-T04: D4 — .NET MVE (`experimenter`, Experiment Designer)

Goals:
* The .NET team knows the one assumption that every Must portal story rests on, and has a local test to run before committing to build `dotnet-r2`.

Requirements:
* Output path (only write): `docs/product/mve-dotnet.md`. ID: `MVE-NET-01`. Label: `track-dotnet`.
* Sections as D3 (same order), with: hypothesis "The existing `Northwind.OrderDesk.Core` code can move to `net10.0` and serve a customer-scoped portal as the single source of truth (C-05) without changing pricing behaviour (CS-20) or weakening any test assertion (ES-18), and the portal can enforce one-company access (BR-01) and set the `Portal` channel on the server (BR-10)"; method: in a scratch copy outside `src/` (the real `src/` is not modified), make `Core` and `Tests` SDK-style `net10.0` and run `dotnet test` on macOS (SDK 10.0.403 is installed), add a small scoping test over `InMemoryOrderDesk` showing a user of company A cannot read, copy or price a company B order, and show `System.Configuration` and Event Log use can sit behind the existing seams (`IErrorLogger`, `IOrderRepository`, the `InvoiceStore` constructor). PASS = all 28 existing `[TestMethod]` tests pass with unchanged assertions (only framework attributes adapted), pricing tests untouched, scoping and channel tests pass. FAIL = any pricing assertion must change, or `Core` needs a second order store. Status: "Designed — not executed."
* Why this is the riskiest: it gates every Must story (BR-01..06, BR-10, BR-12) and is testable without customers (ES-27). The customer-adoption risk (SM-01) and the identity choice (OQ-01) are described as alternates, with a clickable-prototype test (5–8 customer users; customer access unconfirmed, ASM-12, OPN-05) and no design in full; the choice of primary MVE is `ASSUMPTION` ASM-12, owner Lena Varga.
* Reuse ASM-12, ASM-16, OPN-06, OPN-10 as needed; new items in the D4 block `ASM-401..`, `OPN-401..`.

Details:
* The `Web` project (System.Web) cannot build on macOS; the MVE must say so and test only `Core` and `Tests`.
* Acceptance checks: AC-D4-1 exactly one MVE; AC-D4-2 28 tests named as the baseline with the three test classes (OrderServiceTests 9, OrderStatusRulesTests 4, PricingServiceTests 15); AC-D4-3 `src/` unmodified; AC-D4-4 thresholds numeric; AC-D4-5 no result invented; AC-D4-6 alternates listed with reason they rank lower.

References:
* [.copilot-tracking/research/2026-11-25/azure-dotnet-product-docs-research.md](../../research/2026-11-25/azure-dotnet-product-docs-research.md): sections 5.2, E-04..E-07, E-12, E-17.
* [src/Northwind.OrderDesk.sln](../../../src/Northwind.OrderDesk.sln).

Dependencies:
* None.

<!-- rpi:task id=P01-T05 -->
#### [ ] P01-T05: D5 — Azure backlog and the three Azure release files (`product-owner`, Functional Planner)

Goals:
* The Azure team has a prioritised, tagged set of epics, features and stories with acceptance criteria, and three release files, so it can review and later build only from its own releases.

Requirements:
* Output paths (write set, exactly these four): `docs/product/backlog-azure.md`, `docs/product/releases/azure-r1.md`, `docs/product/releases/azure-r2.md`, `docs/product/releases/azure-r3.md`.
* `backlog-azure.md` sections: (1) Document control and how to read (points to `backlog.md` for conventions); (2) Epic list `EP-AZ-01..12` per CC-14 with type, MoSCoW, rank and slices by release; (3) For each epic: its features, and for each feature its stories in build order, every item in the CC-3 block format with Tags, Type, MoSCoW, Rank, Source, Release; (4) Pairing table: each Azure story that pairs with a `track-dotnet` story (SD-07), with the OPEN item that records the dependency; (5) Items not yet planned (track tag only) with reason; (6) Assumptions and OPEN tables.
* Release files (CC-15 structure) contain exactly the stories carrying that release tag in `backlog-azure.md`. Content split is fixed by SD-02: `azure-r1`, `azure-r2`, `azure-r3`.
* Enabler stories (EP-AZ-01..03, 06..11) are written in the same story form and come before the features that need them within a release; their "BR/NFR" field is `none`, with `Source: CS-xx, ES-xx` (ASM-13).
* Cross-track needs follow SD-07: one story per track; paired reference; neither story's acceptance criteria require the other to be finished (use a stand-in value or test double and say so).
* Reuse ASM and OPN IDs from research; new items in the D5 block `ASM-501..`, `OPN-501..`.

Details:
* Facts the stories must carry, so a developer who has not read the business case can build them (ES-05): France Central primary region and EU-only secondary (ES-20, NFR-03); naming `<abbr>-nw-<workload>-<env>-<region>`, environments `tst` and `prd` only (ES-23); mandatory tags `workload`, `environment`, `owner`, `costCenter` (ES-24); Bicep with Azure Verified Modules, one `main.bicep` and `.bicepparam` per environment (ES-22), validated with `az bicep build` and never applied (ES-27); private endpoints and managed identities (ES-25); one Log Analytics workspace per environment and Application Insights (ES-26); NFR-01 99.5 % Monday–Saturday 06:00–20:00 CET (about 25 minutes a week, derived); NFR-06 RPO 1 hour, RTO 4 hours; C-04 EUR 1,500 per month; database `NorthwindOrders` 48 GB growing about 1 GB a month, `French_CI_AS` collation; invoice share 120 GB growing about 2 GB a month; Sunday 06:00–12:00 CET window; StockPilot file contract (`orders_<yyyymmdd>.csv`, `;` delimiter, columns OrderNumber, LineNumber, Sku, Quantity, DeliveryAddress; inbound `shipments.csv` with OrderNumber, ShippedAt, Carrier; 02:00 job) must not change (C-03); `xp_cmdshell` and `D:\` paths do not exist on Azure SQL Managed Instance; time handling `GETDATE()`/`DateTime.Now` versus UTC hosts (X-09); the SQL target (Database versus Managed Instance) is a decision record in `docs/architecture/` (ASM-21; decision records are outside this plan); no Kubernetes (ES-21, C-06); cutover target no later than the 30 May 2027 Sunday window with 13, 20 and 27 June as fallbacks (ASM-22); `SM-07` counts NWWEB01 and NWSQL01 (ASM-11).
* Features must be built so that each feature lies in exactly one release (SD-03); where an epic spans releases (EP-AZ-02, 03, 07, 08, 09, 10), create a separate `prd` slice feature in `azure-r3`.
* Acceptance checks: AC-D5-1 every item has exactly one of `track-azure` and, if planned, exactly one of `azure-r1`/`azure-r2`/`azure-r3` — epics carry the track tag only (SD-03); AC-D5-2 no `track-dotnet` item appears in the file except as a pairing reference; AC-D5-3 every story: user-story sentence, at least two Given/When/Then criteria (a normal and a boundary or failure case for every Must), `(source: …)`; AC-D5-4 release files list exactly the tagged stories, the BR/NFR covered (full or partial), what is left out, OPEN cross-track items, Git-tag note per SD-11; AC-D5-5 rank order equals release order (SD-04); AC-D5-6 each NFR-01, NFR-03, NFR-05, NFR-06, NFR-08 (retention) and BR-13 and each SM-07 and C-01..C-04, C-06 is covered by at least one story or listed as not covered with reason; AC-D5-7 no story needs the `.NET` track to be complete.

References:
* [.copilot-tracking/research/2026-11-25/azure-dotnet-product-docs-research.md](../../research/2026-11-25/azure-dotnet-product-docs-research.md): sections 3.1, 3.3, 4, 6.
* [knowledge-docs/current-state.md](../../../knowledge-docs/current-state.md), [database/003-stockpilot-exchange.sql](../../../database/003-stockpilot-exchange.sql).

Dependencies:
* None hard. Pairings use the `.NET` epic spine (CC-14), not story IDs; D6 adds the reverse pairing in its own file, and D7/D8 reconcile story IDs (P02).

<!-- rpi:task id=P01-T06 -->
#### [ ] P01-T06: D6 — .NET backlog and the three .NET release files (`product-owner`, Functional Planner)

Goals:
* The .NET team has a prioritised, tagged set of epics, features and stories with acceptance criteria, and three release files, so it can review and later build only from its own releases.

Requirements:
* Output paths (write set, exactly these four): `docs/product/backlog-dotnet.md`, `docs/product/releases/dotnet-r1.md`, `docs/product/releases/dotnet-r2.md`, `docs/product/releases/dotnet-r3.md`.
* Structure as D5 with `EP-NET-01..15`, `track-dotnet`, release tags `dotnet-r1..3`, story IDs `US-NET-nnn`. Content split fixed by SD-02.
* Facts the stories must carry: ASP.NET MVC 5 on .NET Framework 4.8 today; three projects (`Core`, `Web`, `Tests`) kept, one solution `src/Northwind.OrderDesk.sln` (ES-13, ES-12, ES-19); target `net10.0`, SDK-style (ES-14); `Web` is a port to ASP.NET Core MVC, not a retarget, because it uses `System.Web`, `Global.asax`, `App_Start` and `packages.config`; configuration through `Microsoft.Extensions.Configuration` and the options pattern (ES-15), replacing `ConfigurationManager` in `SqlOrderDeskStore`, `InvoiceStore` and `OrdersController.Index`; logging through `ILogger<T>` (ES-16), replacing `EventLogErrorLogger`; no secrets in files (ES-17, NFR-05); `InProc` session holds the draft order and `Order` is not serialisable; tests: 28 `[TestMethod]` run with `dotnet test src/Northwind.OrderDesk.sln` on Windows, macOS and Linux without weakening assertions (ES-18, CS-20); status set Received, Confirmed, Picking, Shipped, Delivered, Cancelled and the allowed transitions; `OrderChannel` values Phone=0, Email=1, OrderForm=2, Portal=3, and the portal sets `Portal` on the server because today's channel comes from the form; no customer scoping exists today (any signed-in Windows user can read any customer's orders) so scoping is server-side; `CreatedBy` (internal staff identity) is hidden from customers; `OrderHistoryMonths=24`; negotiated prices, volume discounts (5 % from 50 units, 8 % from 100 unless excluded) and Gold 2 % from EUR 1,000 are unchanged (CS-20); inactive product in a copied order fails the submission today, so the story defines the per-line handling; invoice download only for Delivered orders with an invoice number, year folder rule is OPEN (ASM-20, OPN-19); `OrderAudit` keeps 7 years and records channel only on creation today (NFR-08, ASM-15); the StockPilot export procedure does not audit Confirmed→Picking and the import can add duplicate `Status:Shipped` audit rows (owner of the fix is OPEN, OPN-14); WCAG 2.2 level AA (NFR-07); French and English, Dutch OPEN (OQ-02, ASM-18); order list and detail respond in under 2 seconds for 95 % of requests (NFR-02), measured against the provisional load model ASM-10 (OPN-08, OPN-17).
* Customer identity stories are provider-neutral (SD-06). Customer administration (BR-08) is written for any customer with the scope OPEN (OQ-03).
* New items in the D6 block `ASM-601..`, `OPN-601..`.

Details:
* Dutch language and any provider-specific identity configuration are `track-dotnet` items that stay **unplanned** (track tag only, no release tag) until OPN-06 is answered.
* Acceptance checks: AC-D6-1 to AC-D6-7 mirror AC-D5-1 to AC-D5-7 with `track-dotnet`/`dotnet-rn`; AC-D6-8 every BR-01..12, NFR-02, NFR-04, NFR-05, NFR-07, NFR-08 and C-05 covered by at least one story, or listed as not covered with reason (BR-11 is partly covered: French and English only); AC-D6-9 BR-04 acceptance criteria use the SD-05 sentence unchanged; AC-D6-10 no story in `dotnet-r2` or `dotnet-r1` depends on the Azure track being finished (use a configuration value or test double).

References:
* [.copilot-tracking/research/2026-11-25/azure-dotnet-product-docs-research.md](../../research/2026-11-25/azure-dotnet-product-docs-research.md): sections 2, 3.2, 3.3, 4, 6.
* [src/Northwind.OrderDesk.Core/Domain/OrderStatus.cs](../../../src/Northwind.OrderDesk.Core/Domain/OrderStatus.cs), [src/Northwind.OrderDesk.Web/Controllers/OrdersController.cs](../../../src/Northwind.OrderDesk.Web/Controllers/OrdersController.cs), [database/001-schema.sql](../../../database/001-schema.sql).

Dependencies:
* None hard (as D5).

<!-- rpi:phase id=P02 -->
### [ ] P02: Wave 2 — backlog index and traceability

Goals:
* Turn the finished track backlogs into the single entry point (`backlog.md`) and the traceability table that ES-06 requires, with no new facts.

Dependencies:
* P01-T05 and P01-T06 complete (story IDs and tags exist). T01 and T02 run in parallel.

Changes in the map: adds `backlog.md` and `traceability.md`.

<!-- rpi:task id=P02-T01 -->
#### [ ] P02-T01: D7 — Backlog index (`product-owner`, Functional Planner)

Goals:
* A reader opens one file to learn the conventions, the prioritisation scheme and the ranked epic list for both tracks, and is linked to the stories.

Requirements:
* Output path (only write): `docs/product/backlog.md`.
* Sections: (1) Document control; (2) How the backlog is organised: `backlog.md` (this index and conventions), `backlog-azure.md`, `backlog-dotnet.md` (stories), and why (SD-08); (3) ID and tag conventions: CC-1..CC-4 restated exactly; (4) Prioritisation scheme (SD-04); (5) Ranked epic table for both tracks (epic ID, title, type, MoSCoW, rank = lowest feature rank, track tag, releases its features land in, count of features and stories); (6) ES-30 split rule and pairing table (SD-07), merged from D5 and D6 and checked for reciprocity; (7) Out of scope: BA-03 list (SD-12) and BC section 6 exclusions; (8) Publication note for ES-39 (Azure DevOps tags; GitHub labels plus one milestone per release; Jira labels plus one fix version per release) with the tool OPEN (OPN-09); (9) Assumptions and OPEN tables.
* New items in the D7 block `ASM-701..`, `OPN-701..`.

Details:
* May edit only `backlog.md`. A mismatch with the track files is reported in the dispatch return for the owning author (D5 or D6) to fix, not fixed here.
* Acceptance checks: AC-D7-1 epic IDs and counts equal the track files; AC-D7-2 every epic's MoSCoW is the highest of its features'; AC-D7-3 pairing table is reciprocal; AC-D7-4 conventions equal this plan's CC-1..CC-4 (no divergence).

References:
* `docs/product/backlog-azure.md` and `docs/product/backlog-dotnet.md` (created in P01-T05, P01-T06).

Dependencies:
* P01-T05, P01-T06.

<!-- rpi:task id=P02-T02 -->
#### [ ] P02-T02: D8 — Traceability table (`technical-writer`, Squad Technical Writer)

Goals:
* Anyone can see which stories cover each business and non-functional requirement in scope, which are not covered, and what is out of scope (ES-06).

Requirements:
* Output path (only write): `docs/product/traceability.md`.
* Sections: (1) Document control and how to read; (2) **Requirements table**: one row for each of BR-01..BR-13 and NFR-01..NFR-08 with columns ID | Requirement (short) | MoSCoW | BA | Track | Epic(s) | Covering stories (ID with track tag) | Release(s) (tags) | Coverage (`Covered`, `Partly covered`, `Not covered`) | Notes (ASM/OPN); (3) **Not covered or partly covered** list with reason (expected: BR-11 Dutch part, any identifier with only unplanned stories); (4) **Enabler stories** table: story | track | release | `no BR/NFR` | CS/ES sources (G-13, ASM-13); (5) **Constraints and success measures** (`C-01..C-06`, `SM-01..04`, `SM-07`) mapped to stories or OPEN; (6) **Out of scope**: BA-03 list (SD-12), exactly as in the BRD; (7) **Shared NFR note**: NFR-01, 03, 05, 06 apply to the portal too (ASM-06), NFR-03, 04, 05 are shared across tracks; (8) Assumptions and OPEN tables.
* New items in the D8 block `ASM-801..`, `OPN-801..`.

Details:
* Facts come only from the two track backlogs; do not infer coverage. A story ID that does not exist in a track file is a defect to report, not to repair here.
* Acceptance checks: AC-D8-1 all 21 identifiers present once; AC-D8-2 every story ID cited exists in a track file with that tag set; AC-D8-3 coverage status is consistent with the release files; AC-D8-4 the "not covered" list equals the rows marked `Not covered` or `Partly covered`; AC-D8-5 out-of-scope list equals SD-12; AC-D8-6 every enabler story in the track files appears in table 4.

References:
* [knowledge-docs/engineering-standards.md](../../../knowledge-docs/engineering-standards.md): ES-06, ES-07.

Dependencies:
* P01-T05, P01-T06.

<!-- rpi:phase id=P03 -->
### [ ] P03: Wave 3 — README index and consistency pass

Goals:
* Give the product folder one landing page and one register of assumptions and open items, and remove cosmetic inconsistencies across the 14 other files.

Dependencies:
* P01 and P02 complete.

Changes in the map: adds `README.md`; may make cosmetic edits (links, ID formatting) in other `docs/product/` files.

<!-- rpi:task id=P03-T01 -->
#### [ ] P03-T01: D9 — README and cross-document consistency (`technical-writer`, Squad Technical Writer)

Goals:
* A reviewer starts at `docs/product/README.md`, finds every document, and sees every assumption and open question once with its owner.

Requirements:
* Output path: `docs/product/README.md`. Sole writer in this wave, so it may also make **non-substantive** fixes (broken relative links, ID formatting, table alignment, acronym expansion, typos) in any file under `docs/product/`. A substantive inconsistency (a fact, a priority, a tag, a release assignment, a number) is **not** edited: it is listed in the return for the owning author.
* README sections: (1) Purpose, status "Draft for review" and the BC status; (2) Reading order and file index table (path, owner role, purpose, track); (3) The three tracks and the in-scope and out-of-scope list (BA-01, BA-02; BA-03 per SD-12); (4) Conventions summary with a pointer to `backlog.md` (CC-1..CC-4 only by reference); (5) Release summary table (release tag, track, theme, indicative timing labelled ASM-19, file) and the line "Git tags: pending approval; see each release file" (SD-11); (6) **Master register of assumptions** (all `ASM-` IDs cited in any file, text and owner) and **of open items** (all `OPN-` IDs and OQ-01..03, text, owner, where used); (7) How to give review comments (OPEN item for the product owner to choose a channel; do not invent one).
* New items in the D9 block `ASM-901..`, `OPN-901..`.

Details:
* Acceptance checks: AC-D9-1 every file in `docs/product/` appears in the index and no listed file is missing; AC-D9-2 every ASM and OPN ID cited anywhere has one row in the register and a row in the citing file's own table; AC-D9-3 no ID collision across blocks (SD-13); AC-D9-4 relative links resolve; AC-D9-5 the return lists every substantive inconsistency with file, line and owner.

References:
* All files under `docs/product/`.

Dependencies:
* P02-T01, P02-T02.

<!-- rpi:phase id=P04 -->
### [ ] P04: Wave 4 — review and bounded fix loop

Goals:
* An independent reviewer checks the set against the sources and this plan, and findings are resolved by the owning author without the coordinator authoring any content.

Dependencies:
* P03 complete.

Changes in the map: adds the review report; fix cycles edit existing documents only through their owners.

<!-- rpi:task id=P04-T01 -->
#### [ ] P04-T01: D10 — Review (`tester`, Squad Reviewer)

Goals:
* A severity-graded findings list says whether the documents are ready for the product owner's review.

Requirements:
* Output path (only write): `.copilot-tracking/reviews/2026-11-25/azure-dotnet-product-docs-review.md` (the tester's `Deliverable Root`). Read-only on `docs/product/`.
* Review against, in this order: this plan's per-deliverable acceptance checks AC-D1-* to AC-D9-*; the cross-document checks XC-1..XC-12 below; `knowledge-docs/engineering-standards.md` ES-01..ES-07, ES-28..31, ES-39; the research artifact and the sources for unsupported facts.
* Cross-document checks:
  * XC-1 Release content: each release's stories in its release file equal the stories tagged with that release in the track backlog, which equal the SD-02 split.
  * XC-2 Tags: every epic has exactly one track tag; every feature and story has exactly one track tag and, if planned, exactly one release tag whose track matches (`azure-r*` only on `track-azure`); no item has two release tags; epics carry no release tag.
  * XC-3 ES-30 split: no story needs two tracks; every spanning need has two stories with reciprocal pairing; neither depends on the other for acceptance.
  * XC-4 Traceability: all of BR-01..13 and NFR-01..08 appear; the covering stories exist and have those sources; the not-covered list is accurate.
  * XC-5 Source citation: every requirement and story ends with `(source: …)`; enablers cite CS or ES.
  * XC-6 ASSUMPTION and OPEN: no unsourced fact is unlabelled; every ASM/OPN ID resolves in the citing file and in the README register; blocks do not collide.
  * XC-7 BR-04 text equals SD-05 in every file that mentions it; no document promises real-time status or a StockPilot change.
  * XC-8 OQ-01: no document names a customer identity provider as decided.
  * XC-9 BA-03 appears only as the SD-12 out-of-scope list.
  * XC-10 No release or story waits for another track; every cross-track need is an `OPEN` item with an owner.
  * XC-11 Git-tag note: every release file says "pending approval" and that no tag is created; no file claims a tag exists; no file claims a Git repository exists.
  * XC-12 MVEs: exactly one per area, no invented results, nothing deployed, thresholds sourced or labelled `ASSUMPTION`.
* Findings carry severity (Critical, High, Medium, Low), file and location, evidence, and the owning dispatch (D1..D9) for the fix.

Details:
* Fix loop: Critical and High findings go back to the owning author in the same wave order (D1–D6, then D7–D8, then D9), at most **two** cycles, then re-review of the changed files only. Unresolved Critical or High findings after two cycles escalate to the user; they are not waived by the coordinator.

References:
* [knowledge-docs/engineering-standards.md](../../../knowledge-docs/engineering-standards.md).

Dependencies:
* P03-T01.

## User Decisions and Requirements

### Confirmed User Direction

* Use `knowledge-docs` to turn the business case into documents teams can review and build from.
* Two tracks, Azure and .NET, each run by its own team building only from its own releases. Cover only BA-01 and BA-02; list BA-03 as out of scope.
* Deliver: BRD; PRD for the planned releases; one MVE per business area in scope; prioritised backlog of epics, features and stories with acceptance criteria including enabler work; the releases of each track in `docs/product/releases` (ES-30, ES-31, ES-39 naming as in the request).
* Follow `engineering-standards.md` for writing style, locations and traceability; cite the source for every requirement and story; label assumptions and open questions; include the traceability table (ES-06).
* Record dependencies between tracks as OPEN items; no release waits for another.
* Committing the documents and creating Git tags is a later, human-gated step, not part of this plan. The user wants documents to review, not an implementation.

### Planning Decisions and Feedback

Decisions made by the planner (decision participation: agent-owned for authoring structure; product-owner-owned decisions are recorded as `ASSUMPTION` with an owner).

| Group | Decision or feedback item | Status | Owner | Rationale or input needed | Evidence | Planning impact |
|---|---|---|---|---|---|---|
| D-A | SD-01..SD-14 fixed shared decisions (next section) | confirmed (planner) | agent | Writers need identical IDs, tags and texts to avoid rework | Research sections 3, 4, 6, 7; intake G-01..G-14 | All tasks |
| D-B | Release counts 3 + 3 versus intake's pilot = `dotnet-r1` | proposed (ASM-09) | Lena Varga | Intake assumed a two-release .NET plan; the research and this plan insert a modernisation release first (E-07). Fallback: merge `dotnet-r1` and `dotnet-r2` into one pilot release | Research 4.2; intake G-09 | P01-T05, P01-T06, P01-T02; PRD and releases |
| D-C | Deliverable root override to `docs/product/` | input requested | coordinator | Roster `Deliverable Root` for `analyst`, `product-owner`, `experimenter` is `.copilot-tracking/plans/`; ES-07 and the request require `docs/product/` | Roster; ES-07 | Artifact Gate check for P01–P03 |
| D-D | MVE-NET-01 is the technical-reuse test rather than the customer-adoption test | proposed (ASM-12) | Lena Varga | Cheapest ES-27-compliant test of the assumption every Must story rests on; adoption needs customer contact not confirmed | Research 5.2 | P01-T04 |

## Fixed Shared Decisions (SD)

These bind every author. A change needs the Squad Lead (a plan revision), not an author's local choice.

* **SD-01 Layout.** All product files live under `docs/product/` (ES-07). Final file set, 15 files: `business-requirements.md`, `product-requirements.md`, `mve-azure.md`, `mve-dotnet.md`, `backlog.md`, `backlog-azure.md`, `backlog-dotnet.md`, `traceability.md`, `README.md`, `releases/azure-r1.md`, `releases/azure-r2.md`, `releases/azure-r3.md`, `releases/dotnet-r1.md`, `releases/dotnet-r2.md`, `releases/dotnet-r3.md`. The review report is a separate file under `.copilot-tracking/reviews/`, outside `docs/`.
* **SD-02 Releases: 3 per track, content fixed.** Reason: C-01 is a hard date, so the Azure work is split into prove, rehearse and cut over, so a failed rehearsal still leaves a fallback window (13, 20, 27 June 2027, all Sundays; 30 June 2027 is a Wednesday). For .NET, every Must portal story needs `net10.0` code first (the `Web` project is a port, not a retarget), and the pilot (Q2 2027) cannot carry modernisation and the Must features in one release. Dates are indicative (ASM-19). Content, by epic slice (a slice is a feature or group of features; each lies in one release):

| Release | Theme | Epic slices | BR / NFR covered | Leaves out |
|---|---|---|---|---|
| `azure-r1` | Foundation and test environment | EP-AZ-01 all; EP-AZ-02 `tst`; EP-AZ-03 `tst`; EP-AZ-07 `tst` plus staff-sign-in prerequisites; EP-AZ-08 `tst`; EP-AZ-10 cost model; EP-AZ-11 design | NFR-03, NFR-05, NFR-01 (design, partly), NFR-04 (Azure side, partly), C-04 (evidence), C-06 | No data, no production |
| `azure-r2` | Data and integration proven in `tst` | EP-AZ-04 all; EP-AZ-05 all; EP-AZ-06 all; EP-AZ-09 design, restore test and NFR-08 retention check | BR-13 (rehearsed, partly), NFR-06 (partly), NFR-03, NFR-08 (retention, partly), C-03 | No production cutover |
| `azure-r3` | Production cutover and exit | EP-AZ-02, 03, 07, 08, 09 `prd` slices; EP-AZ-10 `prd` budgets and alerts; EP-AZ-12 all | BR-13, NFR-01, NFR-06, NFR-05, NFR-03, SM-07, C-01, C-02 | Customer-identity Azure side (unplanned, OQ-01) |
| `dotnet-r1` | Modernised Order Desk for staff, behaviour preserved | EP-NET-01..06 all | NFR-05, NFR-04 (staff); no new BR; protects CS-20 | Every portal feature |
| `dotnet-r2` | Portal pilot, 20 customers | EP-NET-07, 08, 09, 12 (French, English, WCAG), 14 audit slice, 15 | BR-01..06, BR-10, BR-12, BR-11 (French and English, partly), NFR-02, NFR-04, NFR-07, NFR-08, C-05 | BR-07, BR-08, BR-09, Dutch |
| `dotnet-r3` | General availability and Should/Could | EP-NET-10, 11, 13; EP-NET-14 success-measure slice | BR-07, BR-08, BR-09, SM-01..04 measurement | Dutch (unplanned, OQ-02) |

  Fallback (ASM-09, owner Lena Varga): if the product owner prefers two .NET releases, merge `dotnet-r1` and `dotnet-r2` (pilot) and keep `dotnet-r3` as general availability renamed `dotnet-r2`. Authors do not do this unprompted.
* **SD-03 ES-30/ES-31 tag rules.** Each epic, feature and story carries exactly one track tag. A story, and the feature that holds it, carries exactly one release tag when planned, and none when unplanned. A feature lies wholly in one release; a capability that crosses releases is split into one feature per release. **Epics are containers: they carry the track tag only**, and their text lists the releases their features land in (an epic can span releases, and an item can belong to at most one). Release tag always matches the track (`azure-r*` with `track-azure`; `dotnet-r*` with `track-dotnet`).
* **SD-04 Prioritisation.** (a) MoSCoW: BC priorities for BR (Must BR-01..06, 10, 12, 13; Should BR-07, 08, 11; Could BR-09); NFR are Must in the release that first exposes them (ASM-23); enablers are Must when they gate a Must BR or C-01 (landing zone, connectivity, database migration, StockPilot exchange, `net10.0` upgrade, CI and tests, staff sign-in), else Should (cost budgets and extra alerts, pipeline design, performance polish). (b) Rank: one integer per feature, 1 is first, unique per track. Order of value and risk: enablers that unblock everything; the migration critical path to C-01; portal Musts; Shoulds; Coulds; unplanned. Rank order equals release order (all `r1` features rank before `r2` before `r3` before unplanned). Epic MoSCoW is the highest of its features'; epic rank is its lowest feature rank. Story order in the file is build order. Stories inherit the feature's rank. No other "priority" word (avoid `P-`, which is a problem ID).
* **SD-05 BR-04 freshness (G-01, ASM-01, OPN-01).** Everywhere BR-04 is mentioned, use this sentence unchanged: "**ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered?" Acceptance criteria for BR-04 state this freshness; no document promises real-time status, and none changes StockPilot (C-03).
* **SD-06 Identity (OQ-01, OPN-06).** Customer sign-in stories are provider-neutral ("an identity managed outside the application", NFR-04); no provider is named as chosen. One `track-dotnet` decision story (enabler, Must, `dotnet-r2`) produces a decision record in `docs/architecture/` (ES-08; the record itself is outside this plan). The OIDC protocol, if used, is an `ASSUMPTION`. Provider-specific configuration (and the Azure side, a `track-azure` story) stays unplanned. Staff sign-in uses Microsoft Entra ID (NFR-04): code change `track-dotnet` (`dotnet-r1`), Azure prerequisites `track-azure` (`azure-r1`) (ASM-04, G-04), with OPN-02 and OPN-12 as cross-track OPEN items.
* **SD-07 Ownership splits (G-02, G-04, G-05; ASM-02, 04, 05).** Written as `ASSUMPTION` with owner Ahmed Benali (and Julien Moreau for invoices and e-mail), never as fact. Code changes go to `track-dotnet`; hosting, data, network and infrastructure as code go to `track-azure`. Spanning needs are split into one story per track, using this table (the same table appears in the PRD section 6 and in `backlog.md`):

| Need | `track-azure` story | `track-dotnet` story |
|---|---|---|
| Staff and customer sign-in (NFR-04) | Entra tenant and app-registration prerequisites, hosting authentication settings | Replace Windows authentication; customer scoping |
| Secrets and database access (NFR-05, CS-13) | Key Vault, managed identity, private endpoint | Options-pattern configuration, token-based connection |
| Logging (CS-15, ES-26) | Log Analytics workspace, Application Insights, alerts | `ILogger<T>` code |
| Invoice PDFs (CS-14, BR-07) | Storage or connectivity for 120 GB (OPN-04, ASM-05) | Read through a configured source, download action |
| E-mail (CS-12, BR-09) | Reachable relay or service (OPN-04, OPN-11, OPN-16) | Send on Shipped |
| Build versus deploy (CS-19) | Deployment pipeline and IaC | CI build and test |
| Draft and session state (CS-16) | Platform choice only if a cache is needed (avoid, ES-21) | Draft storage change |
| Audit retention (NFR-08) | Backup and retention configuration | Audit coverage in code and SQL (OPN-14) |
| StockPilot SQL (CS-10) | Host the job, SFTP path (EP-AZ-05, OPN-18) | None unless Order Desk logic changes; audit-gap fix owner OPEN (OPN-14) |

  Each half names its partner story ("Paired story, other track") and the OPEN item that records the link. Acceptance criteria of each half are verifiable inside its own track (stand-in value or test double stated).
* **SD-08 Backlog layout (deviation from the single `backlog.md` expected).** The backlog is `backlog.md` (conventions, scheme, ranked epic index, pairings) plus `backlog-azure.md` and `backlog-dotnet.md` (full stories). Justification: each team builds only from its own track; two authors can write in parallel without colliding; one file for about 90 stories would be too long to review. `backlog.md` stays the entry point and the single place for conventions.
* **SD-09 MVE layout.** Two files, `mve-azure.md` (`MVE-AZ-01`) and `mve-dotnet.md` (`MVE-NET-01`); no `experiments/` folder. Each MVE is designed, not executed, with no invented result; a result is added only by a later human or run.
* **SD-10 Where OQ and OPN live.** OQ-01..03 are BC identifiers and are cited as such; OPN-nn are the research artifact's open items; ASM-nn its assumptions. Each document includes its own subset tables (verbatim text from research sections 6.1 and 6.2); the README holds the master register. Code evidence is cited by file path (not `E-nn`, which is research-internal).
* **SD-11 Git-tag note.** The authoritative note is in each release file's "Release status and Git tag" section: tag name `product/<track>-r<n>`, status "pending approval", "no tag created", reason (not a Git repository, ASM-14), approver Lena Varga. The PRD release table, `README.md` and `backlog.md` only say "pending approval; see the release file". Release approval blocks are left blank.
* **SD-12 BA-03 out-of-scope list (exact, nothing more).** BA-03 Delivery claims and credit notes (`track-power-platform`): BR-14, BR-15, BR-16, BR-17, BR-18, BR-19; NFR-09; C-07, C-08; SM-05, SM-06; OQ-04, OQ-05; P-06; Power Platform standards ES-32..ES-37. NFR-03 and NFR-04 apply to BA-03 as well but are covered here only for BA-01 and BA-02 stories. OPN-13 (BA-03 will need an Order Desk API) is informational only.
* **SD-13 ID blocks for new assumptions and open items.** Reuse research IDs (ASM-01..24, OPN-01..19) with unchanged meaning. A new item takes the author's block to prevent collisions: D1 `101+`, D2 `201+`, D3 `301+`, D4 `401+`, D5 `501+`, D6 `601+`, D7 `701+`, D8 `801+`, D9 `901+` (for both `ASM-` and `OPN-`). The README register reconciles them. No other new ID schemes.
* **SD-14 Status wording.** Every document says "Draft for review — not approved. Business case status: Approved for discovery. Not yet approved for build." Release files say the release is "planned, not approved". No document says that anything has been built, deployed or tagged.

## Conventions Contract (CC)

* **CC-1 IDs.** Epics `EP-AZ-nn`, `EP-NET-nn`; features `FT-AZ-nn`, `FT-NET-nn`; stories `US-AZ-nnn`, `US-NET-nnn`; experiments `MVE-AZ-01`, `MVE-NET-01`; plan deliverables D1–D10 are not used in product documents. IDs are stable once assigned; never reuse or renumber. Features are numbered in initial rank order.
* **CC-2 Tags line.** Every epic, feature and story has a line `Tags: nw-workshop, track-azure, azure-r1` (a planned item), `Tags: nw-workshop, track-azure` (an epic, or an unplanned item), or the `.NET` equivalents `track-dotnet`, `dotnet-r1`. The participant prefix of ES-28 is OPEN (OPN-09); do not invent it. Tags use lowercase and hyphens exactly as written.
* **CC-3 Item block.** Each item begins with a heading `EP-/FT-/US-… — title`, then: `Tags:`, `Type:` (`Feature` or `Enabler`; ES-29), `MoSCoW:`, `Rank:` (features; stories inherit), `Parent:` (epic or feature ID), `Source:` (identifiers; `BR-`/`NFR-` for features, `CS-`/`ES-`/`C-` for enablers; `BR/NFR: none` for pure enablers), `Release:` (name, or `unplanned`), `Paired story (other track):` when SD-07 applies. Stories then have the sentence *As a … I want … so that …* and `Acceptance criteria` as numbered `AC1…` in Given / When / Then form.
* **CC-4 Story quality (ES-05).** A developer who has not read the business case can build from the text: repeat the key facts (status names, field names, the 24-month window, EUR thresholds, file names). Every Must story has at least one normal and one boundary or failure criterion. Acceptance criteria are verifiable inside the story's track.
* **CC-5 Citation (ES-02).** Every requirement, story, decision and plan sentence ends with `(source: …)`.
* **CC-6 Markup.** `**ASSUMPTION (ASM-nn):** text` and `**OPEN (OPN-nn, owner <name>):** text`. An unnumbered mark is not allowed. A figure not in `knowledge-docs`, `src/` or `database/` is an `ASSUMPTION`; a computed figure is marked `(derived)`.
* **CC-7 Style (ES-01).** Short sentences, plain words, acronyms spelled at first use in each document (ESU, RPO, RTO, SFTP, WCAG, IaC, MVE, AVM, MoSCoW, BRD, PRD), British or neutral spelling kept consistent with the business case, dates written like "30 June 2027".
* **CC-8 Document control block.** Title, version `0.1 draft`, date 2026-11-25, owner Lena Varga (product owner; the document author is the dispatched agent), status per SD-14, scope BA-01/BA-02, sources read.
* **CC-9 No invention.** Authors read only `knowledge-docs/`, `src/`, `database/`, the research artifact, the intake review and this plan. Nothing else is a source. If a fact is not in them it is an `ASSUMPTION`; a question for a person is `OPEN`.
* **CC-10 Pointers and links.** Relative Markdown links between product documents; no links into `.copilot-tracking/` from product documents except in the README provenance line.
* **CC-11 Releases (ES-31).** Release file structure: (1) Header: release tag, track tag, theme, indicative timing (ASM-19), status "planned, not approved"; (2) Release status and Git tag (SD-11); (3) Stories in this release (table: story ID, title, type, MoSCoW, epic, source, tags); (4) BR and NFR covered (table with `full` or `partly` and what part); (5) What this release leaves out, and where it goes; (6) Dependencies on other tracks as `OPEN` items (table: OPN ID, direction, need, owner), headed with "This release does not wait for another track"; (7) Intra-track gate: the MVE whose outcome informs approval; (8) Assumptions and OPEN tables; (9) Approval record (blank). 
* **CC-12 Document control** as CC-8 (kept for the D1 and D2 section lists).
* **CC-13 Prohibited.** No tracker is written to; no tag, commit or repository is created; no Azure resource is created; `src/` and `database/` are not modified; `docs/architecture/` and `docs/migration/` are not written (decision records and migration plans are story outputs for later).
* **CC-14 Epic spine (final IDs and titles; additions need a plan revision).**

| Epic | Title | Type | MoSCoW | Release slices | Sources |
|---|---|---|---|---|---|
| EP-AZ-01 | Landing zone and governance | Enabler | Must | r1 | C-01, C-06, NFR-03, ES-20..24, ES-27, CS-09 |
| EP-AZ-02 | Hybrid connectivity to Lyon and Antwerp | Enabler | Must | r1 (`tst`), r3 (`prd`) | CS-09, CS-10, CS-27, C-03, ES-25 |
| EP-AZ-03 | Application hosting | Enabler | Must | r1 (`tst`), r3 (`prd`) | NFR-01, ES-21, ES-23, CS-03, CS-06 |
| EP-AZ-04 | Database migration | Feature | Must | r2 | BR-13, C-01, C-02, CS-07, CS-21, NFR-06, NFR-03 |
| EP-AZ-05 | StockPilot exchange in Azure | Feature | Must | r2 | BR-13, C-03, CS-10 |
| EP-AZ-06 | Invoice storage and access | Enabler | Must | r2 | CS-08, CS-11, CS-14, ES-25 |
| EP-AZ-07 | Identity, secrets and access | Enabler | Must | r1, r3 (`prd`); customer-identity side unplanned | NFR-05, NFR-04, ES-17, ES-25, CS-13 |
| EP-AZ-08 | Observability and operations | Enabler | Must | r1, r3 (`prd`) | NFR-01, ES-26, CS-22 |
| EP-AZ-09 | Backup, recovery and DR | Enabler | Must | r2, r3 (`prd`) | NFR-06, NFR-08, CS-07, CS-23, ES-20 |
| EP-AZ-10 | Cost control | Enabler | Must | r1, r3 (`prd`) | C-04, C-02, ES-24 |
| EP-AZ-11 | Deployment pipeline (design) | Enabler | Should | r1 | CS-19, ES-22, ES-27, C-06 |
| EP-AZ-12 | Cutover and decommission | Feature | Must | r3 | BR-13, C-01, C-02, SM-07, CS-21 |
| EP-NET-01 | Modernise Order Desk to .NET 10 | Enabler | Must | r1 | CS-01, CS-02, ES-13, ES-14, ES-19 |
| EP-NET-02 | Configuration and secrets | Enabler | Must | r1 | CS-13, CS-14, CS-17, ES-15, ES-17, NFR-05 |
| EP-NET-03 | Logging | Enabler | Must | r1 | CS-15, ES-16 |
| EP-NET-04 | Draft-order state | Enabler | Must | r1 | CS-16 |
| EP-NET-05 | Tests and CI build | Enabler | Must | r1 | CS-18, CS-19, CS-20, ES-18 |
| EP-NET-06 | Staff sign-in with Entra ID | Enabler | Must | r1 | NFR-04, CS-04 |
| EP-NET-07 | Customer identity and company scoping | Feature | Must | r2; provider-specific unplanned | BR-01, NFR-04, OQ-01, C-05 |
| EP-NET-08 | Orders: list, detail and status | Feature | Must | r2 | BR-02, BR-03, BR-04, NFR-02 |
| EP-NET-09 | Reorder and submit | Feature | Must | r2 | BR-05, BR-06, BR-10, BR-12, CS-20, C-05 |
| EP-NET-10 | Invoices | Feature | Should | r3 | BR-07, SM-04, CS-11, CS-14 |
| EP-NET-11 | Customer administration | Feature | Should | r3 | BR-08, OQ-03 |
| EP-NET-12 | Language and accessibility | Feature | Must | r2 (French, English, WCAG); Dutch unplanned | BR-11, NFR-07, OQ-02 |
| EP-NET-13 | Shipped e-mail | Feature | Could | r3 | BR-09, CS-12 |
| EP-NET-14 | Audit and measures | Feature | Must | r2 (audit), r3 (measures) | NFR-08, BR-10, SM-01..04 |
| EP-NET-15 | Performance proof | Enabler | Must | r2 | NFR-02, CS-03 |

## Planning Readiness and Next Step

| Field | Record |
|---|---|
| Planning execution and readiness | Complete. Ready with gaps (intake Ready-With-Gaps; 0 blocking) |
| Decision participation | agent-owned for authoring structure; product-owner decisions kept as `ASSUMPTION` with owners |
| Blockers | none |
| Latest critique | not run in this dispatch (no critique direction was given; recorded below). The coordinator may dispatch `squad-challenger` on this plan |
| Relevant research | [.copilot-tracking/research/2026-11-25/azure-dotnet-product-docs-research.md](../../research/2026-11-25/azure-dotnet-product-docs-research.md) |
| Plan | `.copilot-tracking/plans/2026-11-25/azure-dotnet-product-docs-plan.md` |
| Changes-record role | `.copilot-tracking/changes/2026-11-25/azure-dotnet-product-docs-changes.md` is implementation evidence (written by the implementing dispatches' ordinary handoffs) |
| Continuation owner | Squad Coordinator (autopilot, deliverable fan-out) |
| Required gates or confirmations | Intake Gate passed (Ready-With-Gaps). Council not required (see Gates). Artifact Gate pending the deliverable-root decision D-C. Impactful-Action Gate not triggered by authoring |
| Next action | Dispatch P01 (six parallel dispatches), then P02, P03, P04 as listed |

## Gates

* **Intake Gate:** passed, Ready-With-Gaps, 0 blocking gaps, on 2026-11-25 (decisions log). Its recorded assumptions are carried forward, with the single deviation D-B (release split, which refines "`dotnet-r1` is the pilot").
* **Pre-implementation council: I agree it is not required.** The work only writes Markdown under `docs/product/` and a review file. It has no implementation or deploy action and no risk-language action (the request says the user wants documents to review, not an implementation). It does not change cost, security or data; the C-04 cost and ES-25 security points appear as stated requirements and as MVE hypotheses, with no decision taken. Two or more domains are discussed in the content (product, Azure, .NET), but the automatic trigger concerns a plan whose action crosses domains. Re-evaluate a council at the later gated step (release approval, commit, tag) and before any build, or sooner if a reviewer returns `Stop`, if an author proposes a Risk-High cost or security conclusion, or if scope changes to include deployment. An explicit user request for a council overrides this.
* **Artifact Gate (per deliverable):** each of D1–D9 must have its file at the path above and its `history/<agent>.md` entry before the review runs. The roster `Deliverable Root` differs (see D-C); the coordinator records the override, it does not move the files.
* **Impactful-Action Gate:** not triggered by writing under `docs/product/`. Creating a Git repository, `git commit`, `git tag`, `git push`, and any write to Azure DevOps, GitHub or Jira are gated and excluded.
* **Risk Gate:** fires on any `Stop`, `Risk: High` or cost-impacting move; none is expected. Unresolved Critical or High review findings after two cycles escalate to the user.
* **Human gate (later):** approval of releases by the product owner (Lena Varga) precedes commit and tagging.

## Goals

* Produce review-ready product documents for BA-01 and BA-02 with full traceability, consistent IDs and tags, and honest labelling of assumptions and open questions.

## Scope and Non-Goals

### In Scope

* The 15 files under `docs/product/` listed in SD-01, and the review report.

### Non-Goals

* BA-03 content (SD-12). Any build, deployment, IaC, architecture design, migration plan, decision record, tracker write, Git repository creation, commit or tag. Changing `src/`, `database/` or `knowledge-docs/`.

## Functional Requirements

* FR-001: Each deliverable exists at its fixed path with the required sections (P01-T01..P03-T01).
* FR-002: Every in-scope BR-01..13 and NFR-01..08 appears in the traceability table with covering stories or a stated gap (P02-T02).
* FR-003: Every item carries the track tag and, when planned, one release tag, written as in CC-2 (P01-T05, P01-T06, P02-T01).
* FR-004: Each track has three release files holding exactly its tagged stories (P01-T05, P01-T06).
* FR-005: Each area has one MVE with a falsifiable hypothesis and numeric thresholds (P01-T03, P01-T04).

## Non-Functional Requirements

* NFR-P01: Cited sources on every requirement and story (ES-02).
  * Objective threshold: 100 % of requirement and story sentences end with `(source: …)`; verified by the review XC-5.
* NFR-P02: No unlabelled assumptions (ES-03, ES-04).
  * Objective threshold: zero unsourced facts without `ASSUMPTION` or `OPEN`; verified by XC-6.

## Risks and Open Questions

| Priority | Type | Risk, question, or planning item | Affected work | Impact | Smallest action or evidence needed | Owner |
|---|---|---|---|---|---|---|
| H | open question | D-OPEN-1 (= D-C): deliverable root for `analyst`, `product-owner`, `experimenter` differs from the roster | P01–P03 | Artifact Gate could fail on paths | Coordinator records `docs/product/` as the root for this run | Coordinator |
| H | risk | The builder agents (BRD Builder, PRD Builder, Functional Planner) may default to other output paths or ask questions | P01-T01, T02, T05, T06, P02-T01 | Files in the wrong place or stalled dispatch | Brief each with the exact path, "non-interactive", and the write set; re-dispatch on failure | Coordinator |
| M | risk | Functional Planner is read-only toward trackers and may be unable to write `docs/product/` files | P01-T05, T06, P02-T01 | No backlog file | Escalate; do not substitute the coordinator's own output (Dispatch Discipline) | Coordinator |
| M | risk | Parallel authors drift on a fact or ID | P01 | Rework in P04 | SD and CC are the single source; review XC-1..XC-12 | Planner |
| M | risk | A document cites a story ID created after it was written (PRD) | P01-T02 | Broken references | PRD cites epics only (D2 requirement) | Planner |
| M | open question | OPN-01, OPN-05, OPN-06 (G-01, G-09, OQ-01..03) unanswered | P01-T02, T05, T06 | Wording of BR-04 criteria, SM measurement point, identity stories | Kept as `OPEN` with owners Lena Varga and Ahmed Benali; do not block authoring | Lena Varga, Ahmed Benali |
| M | risk | The MVEs are designed, not run, so G-07 stays unvalidated | P01-T03 | Release approval may rely on a design only | State the status in each MVE and in each release gate (CC-11 item 7) | Planner |
| L | open question | D-B release split versus intake's two .NET releases | P01-T02, T06 | Possible merge of `dotnet-r1` and `dotnet-r2` | Lena Varga confirms ASM-09 at review | Lena Varga |

## Dependencies

* Research artifact and intake review: inputs for all deliverables.
* Soft sequence: D1–D6 parallel; D7 and D8 after D5 and D6; D9 after D7 and D8; D10 after D9; fix loop at most two cycles.
* Parallel batches for dispatch: batch 1 = D1, D2, D3, D4, D5, D6; batch 2 = D7, D8; batch 3 = D9; batch 4 = D10. Write sets are disjoint within each batch (D5: `backlog-azure.md` and `releases/azure-r*.md`; D6: `backlog-dotnet.md` and `releases/dotnet-r*.md`; others one file each); D9 is the only dispatch allowed to touch other files, and only for non-substantive fixes.

## Sources

* [.copilot-tracking/research/2026-11-25/azure-dotnet-product-docs-research.md](../../research/2026-11-25/azure-dotnet-product-docs-research.md): primary evidence (inventory, code evidence, epic candidates, release proposal, ASM and OPN tables).
* [knowledge-docs/business-case.md](../../../knowledge-docs/business-case.md), [knowledge-docs/current-state.md](../../../knowledge-docs/current-state.md), [knowledge-docs/engineering-standards.md](../../../knowledge-docs/engineering-standards.md): identifiers BR, NFR, C, SM, P, OQ, BA, CS, ES.
* [.copilot-tracking/reviews/2026-11-25/intake-readiness-azure-dotnet-product-docs.md](../../reviews/2026-11-25/intake-readiness-azure-dotnet-product-docs.md): gaps G-01..G-14 and recorded assumptions.
* [.copilot-tracking/squad/team.md](../../squad/team.md): roster and `Deliverable Root` values.
* Squad rules `squad-autopilot.md` (Deliverable Fan-Out, Human Gates) and `squad-council.md` (trigger conditions), read for the gate statements.
* Calendar check: 30 June 2027 is a Wednesday; 30 May, 13, 20 and 27 June 2027 are Sundays (computed in this planning pass).

## Critique Disposition

* Critique setting and provenance: not set; no critique direction came from the user or the coordinator.
* Critique status: not run.
* Latest critique and verdict: not applicable.
* Earlier critiques: none.
* Limitations: the plan is not independently critiqued. Readiness does not rely on a critique. Recommended next action: the coordinator may dispatch `squad-challenger` (read-only) on this plan before P01; otherwise the review in P04 is the first independent check.

## Artifact Self-Check

* [x] Executive summary, What You May Not Know and Phase Checklist come first.
* [x] Every deliverable has path, owner, sections, identifiers, tags, key facts and acceptance checks.
* [x] Shared decisions fixed (SD-01..SD-14) and conventions fixed (CC-1..CC-14).
* [x] Gates stated, including the council position.
* [ ] Mermaid rendering in light and dark not checked (no preview available in this pass).
* [ ] Independent critique not run (recorded above).
* Checked sections: all. Missing or limited sections: critique; rendering preview.

## Follow-Up Items

* **After the user reviews and approves releases (human-gated, not part of this plan):** (1) decide whether to initialise a Git repository (impactful action; the directory is not one); (2) commit the product documents; (3) create Git tags `product/azure-r<n>` and `product/dotnet-r<n>` for each approved release (ES-31); (4) fill the approval block in each release file. Owner: Lena Varga (product owner) approves; the coordinator requests the Impactful-Action Gate approval before each step.
* Publishing the backlog to a tracker (ES-39) is a separate, gated step owned by a backlog-executor role, if the roster adds it; tool and prefix are OPEN (OPN-09).
* Decision records (`docs/architecture/`), migration plan (`docs/migration/`) and IaC are later work, outside this plan.

## Handoff

* Authoritative implementation handoff: Planning Readiness and Next Step. The Squad Coordinator drives the Implement stage as a deliverable fan-out (below, in the response). The standalone `/rpi-implement` path does not apply: the dispatched specialists, not `squad-implementor`, own the artifacts.
