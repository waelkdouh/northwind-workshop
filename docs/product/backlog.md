# Backlog index: conventions, ranked epics and pairings for the Azure and .NET tracks

> **Draft for review — not approved. Business case status: Approved for discovery. Not yet approved for build.**
> Nothing described here has been built, deployed, committed, tagged or published to any tool. (source: ES-27, ES-31, ES-39)

## 1. Document control and status

| Field | Value |
|---|---|
| Title | Backlog index: conventions, prioritisation, ranked epic index, release summary and cross-track pairings for BA-01 (`track-azure`) and BA-02 (`track-dotnet`) |
| Version | 0.1 draft |
| Date | 2026-11-25 |
| Owner | Lena Varga, Head of Customer Operations (product owner). The author of this draft is the dispatched Functional Planner agent. |
| Status | Draft for review — not approved. Business case (BC) status: Approved for discovery. Not yet approved for build. |
| Scope | Business area BA-01 "Platform and data-centre exit" (`track-azure`) and BA-02 "Ordering and customer self-service" (`track-dotnet`). BA-03 appears only as an out-of-scope list (section 3.6). |
| Sources read | [backlog-azure.md](./backlog-azure.md), [backlog-dotnet.md](./backlog-dotnet.md), the six release files in [releases/](./releases/), [product-requirements.md](./product-requirements.md), [traceability.md](./traceability.md), `knowledge-docs/engineering-standards.md` (ES-28 to ES-31 and ES-39). |
| Companion documents | Stories of the Azure track: [backlog-azure.md](./backlog-azure.md). Stories of the .NET track: [backlog-dotnet.md](./backlog-dotnet.md). Releases: [azure-r1](./releases/azure-r1.md), [azure-r2](./releases/azure-r2.md), [azure-r3](./releases/azure-r3.md), [dotnet-r1](./releases/dotnet-r1.md), [dotnet-r2](./releases/dotnet-r2.md), [dotnet-r3](./releases/dotnet-r3.md). Product requirements: [product-requirements.md](./product-requirements.md). Business requirements: [business-requirements.md](./business-requirements.md). Experiments: [mve-azure.md](./mve-azure.md), [mve-dotnet.md](./mve-dotnet.md). Traceability table: [traceability.md](./traceability.md). |
| Revision history | Version 0.1 draft, 2026-11-25: aligned with the two track backlogs, the six release files, traceability and the PRD. |
| Revision | 0.1 draft, 2026-11-25: ASM and OPN rows aligned to the README master register wording (ASM-202, OPN-01 to OPN-03, OPN-12, OPN-505, OPN-601 and the other rows); coverage counts corrected to 20 covered, 11 partly covered and 1 not covered, with BR-07 partly covered (OPN-19 and OPN-04 OPEN). |

Status of every release in this file: approved on 2026-11-26 by the requesting user. Git tags are created locally and not pushed (see section 6). (source: ES-31, ASM-14)

## 2. Purpose and how to read the backlog

This file is the entry point to the backlog and the single place where the backlog conventions are written down. It holds the ID scheme, the tag scheme, the prioritisation scheme, the ranked epic index of both tracks, the release summary, the pairing table for needs that span both tracks, the cross-track dependencies, and the assumptions and OPEN items of the index. It does not repeat any story. (source: ES-30, ES-31)

The full stories are in two files, one per track, so that each team builds only from its own track, the two files can be written and reviewed in parallel, and no single file holds all 147 stories (derived, section 5.3). (source: ES-30, ES-31)

| If you are | Read first | Then |
|---|---|---|
| Product owner (Lena Varga) | This file, sections 5 to 8 | The release file you are asked to approve, then the stories it lists |
| Azure team | [backlog-azure.md](./backlog-azure.md) | [azure-r1](./releases/azure-r1.md), [azure-r2](./releases/azure-r2.md), [azure-r3](./releases/azure-r3.md) |
| .NET team | [backlog-dotnet.md](./backlog-dotnet.md) | [dotnet-r1](./releases/dotnet-r1.md), [dotnet-r2](./releases/dotnet-r2.md), [dotnet-r3](./releases/dotnet-r3.md) |
| Reviewer | Section 3 (conventions) | Section 7 (pairings) and section 8 (cross-track dependencies) |

How the pieces fit:

* An **epic** is a large theme of work. It is a container and carries the track tag only. Its text lists the releases its features land in. (source: ES-30, ES-31)
* A **feature** is a slice of an epic that lies wholly in one release (or in none yet). A **story** is the smallest item a developer builds, written as *As a … I want … so that …* with acceptance criteria in Given / When / Then form. (source: ES-05, ES-31)
* A **release** is the set of features and stories that carry one release tag. Each release has its own file with its stories, the `BR-` and `NFR-` identifiers it covers, what it leaves out, and its dependencies on the other track. (source: ES-31)
* No release waits for another track. A need that spans both tracks is split into one story per track, and the link between the two halves is an OPEN item, not a condition. (source: ES-30, ES-31)

Every count, rank and pairing in this file was computed by reading the two track files and the six release files with a read-only script, and is marked (derived) where it first appears. The two track files are the source of truth; if one changes, this file is refreshed (ASM-703). (source: ES-02)

## 3. Conventions

These conventions apply to both tracks. The two track files apply them and repeat only a short summary. (source: ES-30, ES-31, ES-39)

### 3.1 ID scheme

| Level | ID form | Example | Rule |
|---|---|---|---|
| Epic | `EP-AZ-nn`, `EP-NET-nn` | EP-AZ-01 | The epic list is fixed for this draft: 12 Azure epics and 15 .NET epics (derived). A new epic is a product-owner decision. |
| Feature | `FT-AZ-nn`, `FT-NET-nn` | FT-NET-13 | Numbered in initial rank order. In both track files the feature number equals the rank today (derived). |
| Story | `US-AZ-nnn`, `US-NET-nnn` | US-AZ-001 | Numbered by feature rank, so the stories of one feature have consecutive numbers in build order (derived). The track files list stories under their epic, so numbers do not run in file order across epics. |
| Experiment | `MVE-AZ-01`, `MVE-NET-01` | MVE-AZ-01 | One Minimum Viable Experiment (MVE) per track, held in the two `mve-` files. |
| Pairing key | `PAIR-01` to `PAIR-09` | PAIR-04 | Names one need that spans both tracks (section 7). |

IDs are stable once assigned: never reuse or renumber one. Source identifiers keep the forms of the documents they come from: `BR-`, `NFR-`, `C-`, `SM-`, `OQ-` (business case), `CS-` (current state), `ES-` (engineering standards), `ASM-` (assumption) and `OPN-` (open item). New assumptions and open items of this file use the block `ASM-701` and `OPN-701` onwards; the research and earlier IDs are reused with their meaning unchanged. (source: ES-02, ES-03, ES-04)

### 3.2 Item block

Each epic, feature and story begins with a heading `EP-/FT-/US-… — title`, followed by these lines in this order: (source: ES-02, ES-29, ES-30, ES-31)

| Line | Content |
|---|---|
| `Tags:` | `nw-workshop`, the track tag and, for a planned feature or story, the release tag (section 3.3). |
| `Type:` | `Feature` (delivers a business requirement) or `Enabler` (work that other work needs). |
| `MoSCoW:` | `Must`, `Should` or `Could` (section 3.4). |
| `Rank:` | The feature's rank. A story shows the rank of its feature. An epic shows its best feature rank. |
| `Parent:` | The epic ID for a feature, the feature ID for a story, `none` for an epic. |
| `Source:` | The identifiers the item answers to: `BR-` and `NFR-` for features, `CS-`, `ES-` and `C-` for enablers, `BR/NFR: none` for a pure enabler. |
| `Release:` | The release name, or `unplanned`. An epic lists the releases of its features instead. |
| `Paired story (other track):` | Only where a need spans both tracks (section 7). |

A story then has the sentence *As a … I want … so that …* and `Acceptance criteria` as numbered `AC1…` lines in Given / When / Then form. A developer who has not read the business case must be able to build the story from its text alone, so each story repeats the key facts it needs (status names, field names, the 24-month window, EUR thresholds, file names). Every Must story has at least one normal and one boundary or failure criterion. Acceptance criteria can be checked inside the story's own track, using a stand-in value or a test double that the criterion names. (source: ES-05)

Every requirement, story, decision and plan sentence ends with `(source: …)`. A fact that is not in `knowledge-docs`, `src/` or `database/` is written `**ASSUMPTION (ASM-nn):** text`. A question for a person is written `**OPEN (OPN-nn, owner <name>):** text`. A figure worked out from source figures is marked `(derived)`. (source: ES-02, ES-03, ES-04)

### 3.3 Tag scheme (ES-30 and ES-31)

Tags are lowercase, with hyphens, spelled exactly as in this table. (source: ES-30, ES-31, ES-39)

| Tag | Meaning | Carried by | Items carrying it (derived) |
|---|---|---|---|
| `nw-workshop` | Workshop tag (ES-28) | Every epic, feature and story | 232 (27 epics, 58 features, 147 stories) |
| `track-azure` | Delivered by the Azure team (BA-01) | Every Azure epic, feature and story, exactly one track tag each | 110 (12 epics, 27 features, 71 stories) |
| `track-dotnet` | Delivered by the .NET team (BA-02) | Every .NET epic, feature and story, exactly one track tag each | 122 (15 epics, 31 features, 76 stories) |
| `azure-r1` | Release 1 of the Azure track | Planned Azure features and stories only | 35 (10 features, 25 stories) |
| `azure-r2` | Release 2 of the Azure track | Planned Azure features and stories only | 27 (6 features, 21 stories) |
| `azure-r3` | Release 3 of the Azure track | Planned Azure features and stories only | 30 (8 features, 22 stories) |
| `dotnet-r1` | Release 1 of the .NET track | Planned .NET features and stories only | 31 (9 features, 22 stories) |
| `dotnet-r2` | Release 2 of the .NET track | Planned .NET features and stories only | 50 (14 features, 36 stories) |
| `dotnet-r3` | Release 3 of the .NET track | Planned .NET features and stories only | 18 (5 features, 13 stories) |

The tag line is written `Tags: nw-workshop, track-azure, azure-r1` for a planned item, `Tags: nw-workshop, track-azure` for an epic or an unplanned item, and `Tags: nw-workshop, track-dotnet, dotnet-r1` and `Tags: nw-workshop, track-dotnet` for the .NET equivalents. (source: ES-30, ES-31)

Rules:

* **One track tag (ES-30).** Every epic, feature and story carries exactly one track tag: `track-azure` (BA-01) or `track-dotnet` (BA-02). A story that needs two tracks is split into one story per track. A new delivery track gets a new tag of the same form; `track-power-platform` (BA-03) is out of scope and no item carries it (derived). No Azure item carries a .NET tag and no .NET item carries an Azure tag (derived). (source: ES-30)
* **One release tag (ES-31).** A planned feature and each of its stories carry exactly one release tag in addition to the track tag, and the release tag matches the track (`azure-r*` with `track-azure`, `dotnet-r*` with `track-dotnet`). An item belongs to at most one release. An item not yet planned carries only the track tag. (source: ES-31)
* **Epics are containers.** An epic carries the track tag only, because its features can land in different releases and an item can belong to at most one release. (source: ES-31)
* **A feature lies wholly in one release.** A capability that crosses releases is split into one feature per release. A story carries the release tag of its feature. (source: ES-31)
* **Participant prefix.** ES-28 asks for a participant prefix agreed with the facilitator. The prefix is not known, so it is not invented here. **OPEN (OPN-09, owner Lena Varga):** which tool receives the published backlog (Azure DevOps, GitHub or Jira, ES-39) and which participant prefix applies (ES-28)? (source: ES-28, ES-39)
* **Git tags are separate.** The Git tag `product/<track>-r<n>` (for example `product/azure-r1`) is created only after the product owner approves the release. It is not a backlog tag. (source: ES-31, ASM-14)

### 3.4 Prioritisation: MoSCoW and Rank

MoSCoW (Must, Should, Could, Won't) says how important an item is. Rank says the order in which features are built. No item carries Won't today (derived). The word "priority" is not used for any other scheme, and `P-` is a problem ID in the business case. (source: BC section 3.1)

**MoSCoW rules.**

* A business requirement keeps the priority of the business case: Must for BR-01 to BR-06, BR-10, BR-12 and BR-13; Should for BR-07, BR-08 and BR-11; Could for BR-09. (source: BC section 3.1)
* The business case gives no priority to a non-functional requirement. **ASSUMPTION (ASM-23):** each NFR is Must in the release that first exposes it. (source: BC section 3.2)
* An enabler is Must when it gates a Must business requirement or the lease-end date (C-01): landing zone, connectivity, database migration, StockPilot exchange, the `net10.0` upgrade, CI and tests, staff sign-in. Otherwise it is Should: cost budgets and extra alerts, pipeline design, performance polish. (source: C-01, ES-30)
* Epic MoSCoW is the highest of its features. (source: ES-31)
* A story's MoSCoW is its own and is never higher than its feature's (ASM-701). In `backlog-dotnet.md` every story equals its feature (derived); in `backlog-azure.md` three stories are one step lower than their Must feature (derived, see ASM-701 in section 9). (source: ES-31)

**Rank rules.**

* Rank is one whole number per feature, 1 is first, and it is unique inside a track. The ranks of the two tracks are independent. (source: ES-31)
* The order is value and risk: enablers that unblock everything, then the migration critical path to C-01, then the Must portal features, then Should, then Could, then unplanned. (source: C-01, BC section 3.1)
* Rank order equals release order: every `r1` feature ranks before every `r2` feature, then `r3`, then unplanned (verified in both files, derived). (source: ES-31)
* A story inherits the Rank of its feature. Stories are listed in build order. Epic rank is the best (lowest) rank of its features. (source: ES-31)

### 3.5 Story-level scope rules

* Code changes go to `track-dotnet`; hosting, data, network and infrastructure as code (IaC) go to `track-azure`; a shared need is split into one story per track. **ASSUMPTION (ASM-02, ASM-04, ASM-05):** this split is an assumption. Owner: Ahmed Benali, and Julien Moreau for invoices and e-mail. (source: ES-30)
* Nothing is built, deployed or published from this workshop. IaC is validated locally and reviewed, not applied. (source: ES-27)

### 3.6 Out of scope

* **BA-03 Delivery claims and credit notes (`track-power-platform`):** BR-14, BR-15, BR-16, BR-17, BR-18, BR-19; NFR-09; C-07, C-08; SM-05, SM-06; OQ-04, OQ-05; P-06; Power Platform standards ES-32 to ES-37. NFR-03 and NFR-04 apply to BA-03 as well but are covered here only for BA-01 and BA-02 stories. (source: BC section 4, ES-30, product-requirements.md section 4.2)
* **First-release exclusions of the business case:** online payment; a native mobile app; changes to StockPilot, the warehouse system in Antwerp (C-03); replacing the finance system that produces invoices and credit notes; customers recording claims themselves in the portal. (source: BC section 6, C-03)

## 4. Publishing mapping (ES-39)

This section documents how the backlog would be published. **Nothing is published.** Publishing writes to an external tool, so it needs the explicit approval of the product owner and is done in a separate, reviewed pass by the Backlog Manager. No tracker was read while writing this section, so no type, label, milestone, version or field below is validated; each stays `needs_review` until a read-only check on the chosen tool (ASM-702). **OPEN (OPN-09, owner Lena Varga):** which tool receives the published backlog (Azure DevOps, GitHub or Jira, ES-39) and which participant prefix applies (ES-28)? (source: ES-28, ES-39)

| Backlog element | Azure DevOps | GitHub | Jira |
|---|---|---|---|
| Track tag (`track-azure` or `track-dotnet`), on every item | Work-item tag | Issue label | Label |
| Workshop tag `nw-workshop` (ES-28), on every item | Work-item tag | Issue label | Label |
| Release tag (`azure-r1` to `dotnet-r3`), on planned features and stories | Work-item tag, for example `azure-r1` | Issue label with the release name, **plus one milestone per release** named after it, for example `azure-r1` | Label with the release name, **plus one fix version per release** named after it, for example `azure-r1` |
| Release container | None beyond the tag | 6 milestones (derived): `azure-r1`, `azure-r2`, `azure-r3`, `dotnet-r1`, `dotnet-r2`, `dotnet-r3` | 6 fix versions (derived), with the same six names |
| Epics and unplanned items | Track tag and workshop tag only; no release tag | Same, and no milestone | Same, and no fix version |
| Title | Backlog title with the backlog ID (for example `US-AZ-001`), so the item traces back; the participant prefix is added once agreed (OPN-09) | Same | Same |
| Description | The *As a … I want … so that …* sentence, the acceptance criteria, the `Source:` line with its `BR-` and `NFR-` identifiers (ES-29), `Release:`, `Parent:` and any `Paired story (other track):` | Same | Same |
| Acceptance criteria | Field `Microsoft.VSTS.Common.AcceptanceCriteria` (`needs_review`) | Checklist in the issue body | Block in the description (`needs_review`) |
| Level mapping (Epic, Feature, Story) | Epic, Feature, User Story (`needs_review` against the project's process) | Tracking issue, sub-issue, nested sub-issue (three levels, the maximum the planning rules allow); issue type only if the organisation's types are confirmed (`needs_review`) | Epic and Story; the planning rules list no Feature type, so how a Feature maps is `needs_review` (OPN-702) |
| MoSCoW, Rank, `Type:` (Feature or Enabler) | In the description, unless a validated native field exists (`needs_review`) | In the description, unless a validated label or field exists (`needs_review`) | In the description, unless a validated field exists (`needs_review`) |

Counts that a publishing pass would create (derived): 232 items (27 epics, 58 features, 147 stories); 9 distinct tags or labels (`nw-workshop`, 2 track tags, 6 release tags); 6 milestones or fix versions, only on GitHub and Jira. Titles, descriptions and source identifiers follow ES-28 and ES-29 in every tool. Before items are created, the labels, milestones or versions have to exist; this ordering is for the later publishing pass to confirm. (source: ES-28, ES-29, ES-39)

## 5. Ranked epic index

Epics are listed by rank, which is the best rank of their features. The columns "Features" and "Stories" count the items under the epic. "Stories by release" uses `r1`, `r2`, `r3` for the releases of the track and "unpl." for unplanned stories. The full text of each epic is in the track file. (source: ES-30, ES-31; counts derived)

### 5.1 Azure track (`track-azure`, BA-01): [backlog-azure.md](./backlog-azure.md)

| Rank | Epic | Title | Type | MoSCoW | Releases its features land in | Features | Stories | Stories by release |
|---|---|---|---|---|---|---|---|---|
| 1 | EP-AZ-01 | Landing zone and governance | Enabler | Must | `azure-r1` | 3 | 6 | r1 6 |
| 4 | EP-AZ-02 | Hybrid connectivity to Lyon and Antwerp | Enabler | Must | `azure-r1`, `azure-r3`, unplanned | 3 | 6 | r1 3, r3 2, unpl. 1 |
| 5 | EP-AZ-03 | Application hosting | Enabler | Must | `azure-r1`, `azure-r3` | 2 | 6 | r1 3, r3 3 |
| 6 | EP-AZ-07 | Identity, secrets and access | Enabler | Must | `azure-r1`, `azure-r3`, unplanned | 4 | 9 | r1 5, r3 3, unpl. 1 |
| 8 | EP-AZ-08 | Observability and operations | Enabler | Must | `azure-r1`, `azure-r3` | 2 | 6 | r1 3, r3 3 |
| 9 | EP-AZ-10 | Cost control | Enabler | Must | `azure-r1`, `azure-r3` | 2 | 4 | r1 3, r3 1 |
| 10 | EP-AZ-11 | Deployment pipeline (design) | Enabler | Should | `azure-r1` | 1 | 2 | r1 2 |
| 11 | EP-AZ-04 | Database migration | Feature | Must | `azure-r2` | 2 | 8 | r2 8 |
| 13 | EP-AZ-05 | StockPilot exchange in Azure | Feature | Must | `azure-r2` | 2 | 6 | r2 6 |
| 15 | EP-AZ-06 | Invoice storage and access | Enabler | Must | `azure-r2` | 1 | 4 | r2 4 |
| 16 | EP-AZ-09 | Backup, recovery and disaster recovery | Enabler | Must | `azure-r2`, `azure-r3`, unplanned | 3 | 6 | r2 3, r3 2, unpl. 1 |
| 23 | EP-AZ-12 | Cutover and decommission | Feature | Must | `azure-r3` | 2 | 8 | r3 8 |

Totals (derived): 12 epics, 27 features, 71 stories. Every epic carries only `nw-workshop` and `track-azure`. (source: ES-30, ES-31)

### 5.2 .NET track (`track-dotnet`, BA-02): [backlog-dotnet.md](./backlog-dotnet.md)

| Rank | Epic | Title | Type | MoSCoW | Releases its features land in | Features | Stories | Stories by release |
|---|---|---|---|---|---|---|---|---|
| 1 | EP-NET-01 | Modernise Order Desk to .NET 10 | Enabler | Must | `dotnet-r1` | 3 | 6 | r1 6 |
| 2 | EP-NET-05 | Tests and CI build | Enabler | Must | `dotnet-r1` | 2 | 4 | r1 4 |
| 5 | EP-NET-02 | Configuration and secrets | Enabler | Must | `dotnet-r1` | 1 | 3 | r1 3 |
| 6 | EP-NET-03 | Logging | Enabler | Must | `dotnet-r1` | 1 | 3 | r1 3 |
| 7 | EP-NET-04 | Draft-order state | Enabler | Must | `dotnet-r1` | 1 | 3 | r1 3 |
| 8 | EP-NET-06 | Staff sign-in with Entra ID | Enabler | Must | `dotnet-r1` | 1 | 3 | r1 3 |
| 10 | EP-NET-07 | Customer identity and company scoping | Feature | Must | `dotnet-r2`, unplanned | 4 | 10 | r2 9, unpl. 1 |
| 13 | EP-NET-08 | Orders: list, detail and status | Feature | Must | `dotnet-r2` | 3 | 6 | r2 6 |
| 16 | EP-NET-09 | Reorder and submit | Feature | Must | `dotnet-r2` | 4 | 10 | r2 10 |
| 20 | EP-NET-14 | Audit and measures | Feature | Must | `dotnet-r2`, `dotnet-r3`, unplanned | 3 | 7 | r2 3, r3 2, unpl. 2 |
| 21 | EP-NET-12 | Language and accessibility | Feature | Must | `dotnet-r2`, unplanned | 3 | 8 | r2 6, unpl. 2 |
| 23 | EP-NET-15 | Performance proof | Enabler | Must | `dotnet-r2` | 1 | 2 | r2 2 |
| 24 | EP-NET-10 | Invoices | Feature | Should | `dotnet-r3` | 2 | 4 | r3 4 |
| 26 | EP-NET-11 | Customer administration | Feature | Should | `dotnet-r3` | 1 | 4 | r3 4 |
| 27 | EP-NET-13 | Shipped e-mail | Feature | Could | `dotnet-r3` | 1 | 3 | r3 3 |

Totals (derived): 15 epics, 31 features, 76 stories. Every epic carries only `nw-workshop` and `track-dotnet`. (source: ES-30, ES-31)

### 5.3 Counts for both tracks (derived)

| Measure | Azure | .NET | Both |
|---|---|---|---|
| Epics | 12 | 15 | 27 |
| Epics by type (Enabler / Feature) | 9 / 3 | 7 / 8 | 16 / 11 |
| Features | 27 | 31 | 58 |
| Features planned in a release / unplanned | 24 / 3 | 28 / 3 | 52 / 6 |
| Features by MoSCoW (Must / Should / Could) | 23 / 3 / 1 | 23 / 7 / 1 | 46 / 10 / 2 |
| Features by type (Enabler / Feature) | 21 / 6 | 13 / 18 | 34 / 24 |
| Stories | 71 | 76 | 147 |
| Stories planned in a release / unplanned | 68 / 3 | 71 / 5 | 139 / 8 |
| Stories by MoSCoW (Must / Should / Could) | 63 / 7 / 1 | 57 / 16 / 3 | 120 / 23 / 4 |
| Stories by type (Enabler / Feature) | 49 / 22 | 29 / 47 | 78 / 69 |
| Items in all (epics, features, stories) | 110 | 122 | 232 |

(source: ES-30, ES-31)

### 5.4 Items not yet planned (derived)

These six features (eight stories) carry only the track tag. They stay unplanned until the question that blocks them is answered. (source: ES-31)

| Feature | Stories | Epic | MoSCoW | Rank | What plans it |
|---|---|---|---|---|---|
| FT-AZ-25 Azure side of customer identity | US-AZ-069 | EP-AZ-07 | Must | 25 | OPN-06 and OPN-201 answered, then a release is assigned |
| FT-AZ-26 Outbound e-mail path from Azure | US-AZ-070 | EP-AZ-02 | Could | 26 | OPN-04, OPN-11 and OPN-16 answered |
| FT-AZ-27 Secondary-region copy (conditional) | US-AZ-071 | EP-AZ-09 | Should | 27 | OPN-503 answered "yes" (an Azure-file item, not repeated here) |
| FT-NET-29 Provider-specific identity configuration | US-NET-072 | EP-NET-07 | Must | 29 | OPN-06 answered, then a release is assigned |
| FT-NET-30 Dutch language | US-NET-073, US-NET-074 | EP-NET-12 | Should | 30 | OPN-06 answered for OQ-02, then a release is assigned |
| FT-NET-31 Audit gaps in the StockPilot SQL scripts | US-NET-075, US-NET-076 | EP-NET-14 | Must | 31 | OPN-14 answered |

### 5.5 Coverage status of the requirements (summary)

The coverage status of each business requirement (BR), non-functional requirement (NFR), constraint (C) and success measure (SM) of the two tracks is held in [traceability.md](./traceability.md). It is set from the per-story `Source:` lines with the words **Covered**, **Partly covered** and **Not covered** (traceability.md section 1). This index repeats only the summary of traceability.md section 3; the owner confirms or changes each status. (source: ES-06; counts as in traceability.md)

| Identifier group | In scope | Covered | Partly covered | Not covered |
|---|---|---|---|---|
| BR-01 to BR-13 | 13 | 7 | 6 | 0 |
| NFR-01 to NFR-08 | 8 | 5 | 3 | 0 |
| C-01 to C-06 | 6 | 6 | 0 | 0 |
| SM-01 to SM-04 and SM-07 | 5 | 2 | 2 | 1 |
| Total | 32 | 20 | 11 | 1 |

* Partly covered: BR-01, BR-04, BR-07, BR-08, BR-09, BR-11; NFR-02, NFR-04, NFR-08; SM-02, SM-04. Each is partly covered because a part has no planned story or because a planned story depends on an unplanned story or an OPEN decision (for example OPN-06, OPN-201, OPN-14, OPN-19).
* Not covered: SM-03. No story in either track cites it. **OPEN (OPN-802, owner Lena Varga):** should a story be added, or is SM-03 measured outside the product (see also OPN-203)? (source: ES-06)

## 6. Release summary

Six releases, three per track. Content is fixed by epic slice; dates are indicative. **ASSUMPTION (ASM-19):** release dates are indicative. Owners: Marc Dubois and Lena Varga. **ASSUMPTION (ASM-09):** the release split is three per track; the pilot is `dotnet-r2` and general availability is `dotnet-r3`. (source: ES-31, BC section 8)

| Release | Theme | Epics with features in it | Features | Stories | Stories by MoSCoW (Must / Should / Could) | Indicative timing (ASM-19) | Status |
|---|---|---|---|---|---|---|---|
| [`azure-r1`](./releases/azure-r1.md) | Foundation and test environment | EP-AZ-01, 02, 03, 07, 08, 10, 11 | 10 | 25 | 21 / 4 / 0 | Q1 2027, early | approved 2026-11-26 |
| [`azure-r2`](./releases/azure-r2.md) | Data and integration proven in `tst` | EP-AZ-04, 05, 06, 09 | 6 | 21 | 21 / 0 / 0 | February to April 2027 | approved 2026-11-26 |
| [`azure-r3`](./releases/azure-r3.md) | Production cutover and exit | EP-AZ-02, 03, 07, 08, 09, 10, 12 | 8 | 22 | 20 / 2 / 0 | Cutover no later than the Sunday window of 30 May 2027, with 13, 20 and 27 June 2027 as fallbacks (ASM-22) | approved 2026-11-26 |
| [`dotnet-r1`](./releases/dotnet-r1.md) | Modernised Order Desk for staff, behaviour preserved | EP-NET-01 to 06 | 9 | 22 | 21 / 1 / 0 | Q1 2027 | approved 2026-11-26 |
| [`dotnet-r2`](./releases/dotnet-r2.md) | Portal pilot, 20 customers | EP-NET-07, 08, 09, 12, 14, 15 | 14 | 36 | 33 / 3 / 0 | Q2 2027 | approved 2026-11-26 |
| [`dotnet-r3`](./releases/dotnet-r3.md) | General availability and Should and Could features | EP-NET-10, 11, 13, 14 | 5 | 13 | 0 / 10 / 3 | Second half of 2027, to be confirmed | approved 2026-11-26 |

Totals of the six releases (derived): 52 features and 139 stories, which are the planned items of section 5.3. (source: ES-31)

| Release | Git tag name (once approved) | Tag status |
|---|---|---|
| `azure-r1` | `product/azure-r1` | created, local only; see the release file |
| `azure-r2` | `product/azure-r2` | created, local only; see the release file |
| `azure-r3` | `product/azure-r3` | created, local only; see the release file |
| `dotnet-r1` | `product/dotnet-r1` | created, local only; see the release file |
| `dotnet-r2` | `product/dotnet-r2` | created, local only; see the release file |
| `dotnet-r3` | `product/dotnet-r3` | created, local only; see the release file |

ASM-14 (no repository, tags pending) described the draft state. It was resolved at approval on 2026-11-26: a local repository was created and each release was tagged. Each release file holds the detailed note. (source: ES-31)

## 7. Cross-track pairing table (ES-30 split)

Nine needs span both tracks. Each is split into one story per track. The Azure story IDs and the .NET story IDs below are the same in [backlog-azure.md](./backlog-azure.md) (section 2) and [backlog-dotnet.md](./backlog-dotnet.md) (section 2): the key, the need, the Azure stories and the OPEN items match in both files, and the .NET stories are those named in the .NET file (verified, derived). The link is an OPEN item, not a condition: neither half needs the other to be finished. (source: ES-30, ES-31)

| Key | Need | `track-azure` stories | `track-dotnet` stories | OPEN item that records the link |
|---|---|---|---|---|
| PAIR-01 | Staff and customer sign-in (NFR-04) | US-AZ-016, US-AZ-017, US-AZ-054, US-AZ-069 (unplanned) | Staff: US-NET-019, US-NET-020, US-NET-021 (EP-NET-06). Customer: US-NET-023, US-NET-025, US-NET-026, US-NET-027, US-NET-028, US-NET-029, US-NET-030, US-NET-031 (EP-NET-07), US-NET-072 (unplanned) | OPN-02, OPN-12 (staff); OPN-06, OPN-201 (customer) |
| PAIR-02 | Secrets and database access (NFR-05, CS-13) | US-AZ-014, US-AZ-052, US-AZ-053 | US-NET-010, US-NET-011, US-NET-012 (EP-NET-02) | OPN-02 |
| PAIR-03 | Logging (CS-15, ES-26) | US-AZ-018, US-AZ-019, US-AZ-055 | US-NET-013, US-NET-014, US-NET-015 (EP-NET-03) | OPN-02 |
| PAIR-04 | Invoice PDFs (CS-14, BR-07) | US-AZ-040, US-AZ-041, US-AZ-042, US-AZ-043 | US-NET-059, US-NET-060, US-NET-061, US-NET-062 (EP-NET-10) | OPN-04, OPN-19 |
| PAIR-05 | E-mail (CS-12, BR-09) | US-AZ-070 (unplanned) | US-NET-067, US-NET-068, US-NET-069 (EP-NET-13) | OPN-04, OPN-11, OPN-16 |
| PAIR-06 | Build versus deploy (CS-19) | US-AZ-024, US-AZ-025 | US-NET-005, US-NET-006 (EP-NET-05) | OPN-506 |
| PAIR-07 | Draft and session state (CS-16) | US-AZ-012 | US-NET-016, US-NET-017, US-NET-018 (EP-NET-04) | OPN-02 |
| PAIR-08 | Audit retention (NFR-08) | US-AZ-046, US-AZ-058 | US-NET-048, US-NET-049, US-NET-050 (EP-NET-14) | OPN-14 |
| PAIR-09 | StockPilot SQL (CS-10) | US-AZ-034, US-AZ-035, US-AZ-036, US-AZ-037, US-AZ-038, US-AZ-039, US-AZ-063 | None for Order Desk code. The audit-gap fix has no owner yet; if the owner is the .NET track, US-NET-075 and US-NET-076 (unplanned) | OPN-14, OPN-18 |

Counts (derived): 27 Azure stories and 35 .NET stories are named in the table; 2 of the 35 (US-NET-075, US-NET-076) are conditional on OPN-14. (source: ES-30, CS-10, CS-12, CS-13, CS-14, CS-15, CS-16, CS-19, NFR-04, NFR-05, NFR-08, BR-07, BR-09)

### 7.1 OPEN-only links between the tracks

Some links have no `PAIR-` key. They exist only as OPEN items cited in the stories of one or both tracks. (source: ES-30, ES-31)

| OPEN item | `track-azure` side | `track-dotnet` side | State of the link |
|---|---|---|---|
| OPN-505 (Azure) and OPN-601 (.NET): time handling around `DateTime.Now` and `GETDATE()` | US-AZ-031 (`azure-r2`, EP-AZ-04) records the Azure check and routes a code change to OPN-505 | US-NET-022 (`dotnet-r1`, EP-NET-01), acceptance criterion AC4, records OPN-601 and changes neither the validity check nor the audit time | Cross-referenced on both sides: the text of OPN-505 (US-AZ-031 and the Azure files) and of OPN-601 (US-NET-022 AC4 and the .NET files) each ends with a "See also" that names the other and OPN-701. **OPEN (OPN-701)** asks whether to merge them into one item with one owner. |
| OPN-08: real peak concurrency and request profile of the portal | US-AZ-051 (`azure-r3`, EP-AZ-03) cites it | US-NET-058 (`dotnet-r2`, EP-NET-15) cites it | Both track files cite OPN-08 and hold its text; no pairing key. |

## 8. Cross-track dependencies (OPEN items)

These OPEN items are collected from section 6 of the six release files, each headed "This release does not wait for another track" (6 of 6, derived). They are open items, not conditions: each release names a stand-in value or a test double in its own stories, so it can be built and checked inside its own track. No release waits for another release or another track. (source: ES-31, ASM-602)

Reading the direction as the releases write it: "`track-X` to `track-Y`" and "`track-X` from `track-Y`" both mean that track X needs the answer that track Y holds; "both" means each track needs the other. (source: ES-31)

| OPN | Need | Direction, as written in the releases | Owner | Listed in |
|---|---|---|---|---|
| OPN-02 | Who owns CS-13 to CS-17 and Entra staff sign-in changes? Must `azure-r1` run the existing .NET Framework 4.8 build unmodified? Must be answered before `azure-r3` is approved. | `track-azure` and `track-dotnet` | Ahmed Benali | `azure-r1`, `azure-r3`, `dotnet-r1` |
| OPN-03 | Where does the 20-customer portal pilot (`dotnet-r2`) run: on the on-premises `NWWEB01`, in the `azure-r1` test environment, or in `azure-r3` production? May the pilot depend on the Azure test environment, and what is the Azure cutover date inside Q2 2027? The `dotnet-r2` stories need no hosting to be built and verified; the answer sets the pilot date. | `track-dotnet` to `track-azure` | Marc Dubois, Ahmed Benali | `azure-r1`, `azure-r3`, `dotnet-r2` |
| OPN-04 | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? | `track-dotnet` to `track-azure` (`azure-r2`, `azure-r3`); `track-dotnet` from `track-azure` (`dotnet-r3`) | Ahmed Benali, Julien Moreau | `azure-r2`, `azure-r3`, `dotnet-r3` |
| OPN-06 | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | `track-azure` and `track-dotnet` | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) | `azure-r2`, `dotnet-r2`, `dotnet-r3` |
| OPN-11 | Should the Shipped e-mail (BR-09) use the existing relay or a new service? | `track-dotnet` from `track-azure` | Ahmed Benali | `dotnet-r3` |
| OPN-12 | Cross-track, `track-azure` from `track-dotnet`: which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. Must be answered before `azure-r3` is approved. | `track-azure` from `track-dotnet` | Ahmed Benali | `azure-r1`, `azure-r3`, `dotnet-r1` |
| OPN-14 | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). | `track-azure` and `track-dotnet` | Ahmed Benali | `azure-r2`, `dotnet-r2` |
| OPN-16 | CS-12 says order confirmations go through the SMTP relay, but no code in `src/` sends mail. Which system sends them, and does BR-09 reuse it? | `track-dotnet` from `track-azure` | Ahmed Benali | `dotnet-r3` |
| OPN-18 | Hosting of the Antwerp-side SFTP and sync after the SQL host disappears (the sync is a Windows task on `NWSQL01` today), and the owner of the exact file contract. | `track-azure` (Azure only, listed for information) | Ahmed Benali (with Pieter Janssens as warehouse contact) | `azure-r2` |
| OPN-19 | The invoice-year rule (see ASM-20), and whether the finance system can write to Azure storage. | `track-dotnet` to `track-azure` (`azure-r2`); `track-dotnet` and `track-azure` (`dotnet-r3`) | Julien Moreau | `azure-r2`, `dotnet-r3` |
| OPN-201 | Once OPN-06 is answered, which release carries the Azure side of customer identity? It is unplanned today. | `track-azure` from `track-dotnet` | Ahmed Benali | `azure-r3`, `dotnet-r2` |
| OPN-505 | If the target database stays in UTC, who changes the code that uses `DateTime.Now` and `GETDATE()` (a `track-dotnet` change), and in which release? See also OPN-601 (track-dotnet, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. | `track-azure` to `track-dotnet` | Ahmed Benali | `azure-r2` |
| OPN-506 | What does the `.NET` build hand to the deploy pipeline (artefact name and format)? | `track-azure` and `track-dotnet` (`azure-r1`); `track-azure` from `track-dotnet` (`dotnet-r1`) | Ahmed Benali | `azure-r1`, `dotnet-r1` |

That is 13 OPEN items in the table (derived), the same 13 that the track files count as cross-track items; OPN-18 is Azure only and is listed for information, as in `azure-r2`. Two more items sit in the same release tables but are business decisions, not cross-track items: OPN-01 (freshness of BR-04, listed in `dotnet-r2`) and OPN-05 (the meaning of "portal launch", listed in `dotnet-r3`), both owned by Lena Varga. (source: ES-31, BR-04, SM-01 to SM-04)

## 9. Assumptions

Owner can confirm each one. IDs 02 to 23, 202 and 602 are reused with their meaning unchanged, copied from the research artifact and the track files; IDs 701 to 703 are new in this file. (source: ES-03)

| ID | Assumption | Owner |
|---|---|---|
| ASM-01 | **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | Lena Varga |
| ASM-02 | Code changes go to `track-dotnet`; hosting, data, network and IaC go to `track-azure`; shared needs are split per ES-30. | Ahmed Benali |
| ASM-04 | Staff Entra sign-in is a `track-dotnet` story; the Azure-side prerequisites are `track-azure` stories. | Ahmed Benali |
| ASM-05 | `track-azure` owns invoice and SMTP connectivity and storage; `track-dotnet` owns code. | Ahmed Benali, Julien Moreau |
| ASM-09 | Release split: three per track; the intake's pilot at `dotnet-r1` is replaced by pilot at `dotnet-r2`; general availability at `dotnet-r3`; dates to be confirmed. | Lena Varga |
| ASM-13 | Enabler stories trace to CS and ES items; the traceability table shows "no BR/NFR" for them. | Lena Varga |
| ASM-14 | Git tags `product/<track>-r<n>` are written as "pending approval"; none is created (the folder is not a Git repository). | Lena Varga |
| ASM-19 | Release dates are indicative. | Marc Dubois, Lena Varga |
| ASM-20 | The folder year in `\\NWFS01\invoices\{year}` is the invoice year; the code uses the order year. | Julien Moreau |
| ASM-22 | The cutover target is no later than the 30 May 2027 Sunday window, leaving 13, 20 and 27 June 2027 as fallbacks. | Marc Dubois, Ahmed Benali |
| ASM-23 | NFR are Must in the release that first exposes them (the business case gives NFR no priority). | Lena Varga |
| ASM-202 | An MVE outcome is an input to approving the release it rehearses and the release built on it. MVE-AZ-01 informs `azure-r1`. MVE-NET-01 rehearses `dotnet-r1`: a PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. An MVE is a gate inside its own track and never a wait on another track. | Lena Varga |
| ASM-602 | Acceptance criteria are checked with stand-ins: in-memory fakes (`InMemoryOrderDesk`, `RecordingLogger`), an in-process test host, test authentication handlers, configuration values, temporary folders, fake mail and invoice sources, and a text check of SQL scripts. A local SQL Server container is not assumed and nothing is deployed (ES-27). | Ahmed Benali |
| ASM-701 | A story carries its own MoSCoW line, which is never higher than its feature's. In `backlog-dotnet.md` every story equals its feature (76 of 76); in `backlog-azure.md` three stories are one step lower (US-AZ-012, US-AZ-023, US-AZ-057, each Should under a Must feature). This index reads both files as they are. | Lena Varga |
| ASM-702 | The publishing mapping in section 4 is written from ES-28, ES-29, ES-39 and the hierarchy rules of the planning skill. No tracker was read, so no type, label, milestone, version or field is validated; each is `needs_review` until a read-only check on the chosen tool. | Lena Varga |
| ASM-703 | Every count, rank and pairing in this file is derived from `backlog-azure.md`, `backlog-dotnet.md` and the six release files as they stood on 2026-11-25. The track files are the source of truth; if one changes, this file is refreshed. | Lena Varga |

## 10. OPEN items

Each question has the person who can answer it. IDs up to 19, 201, 203, 503, 505, 506, 601 and 802 are reused with their meaning unchanged, copied from the research artifact, the track files and [traceability.md](./traceability.md) (the wording follows the PRD and the track files, which spell out abbreviations); IDs 701 and 702 are new in this file. (source: ES-04)

| ID | Open question | Owner |
|---|---|---|
| OPN-01 | **ASSUMPTION (ASM-01):** the status shown is the current status held in Order Desk; Confirmed and Delivered are set by Order Desk staff; Picking and Shipped arrive through the nightly StockPilot exchange (02:00), so they can be up to one night late. **OPEN (OPN-01, owner Lena Varga):** is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered? | Lena Varga |
| OPN-02 | Who owns CS-13 to CS-17 and Entra staff sign-in changes? Must `azure-r1` run the existing .NET Framework 4.8 build unmodified? Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-03 | Where does the 20-customer portal pilot (`dotnet-r2`) run: on the on-premises `NWWEB01`, in the `azure-r1` test environment, or in `azure-r3` production? May the pilot depend on the Azure test environment, and what is the Azure cutover date inside Q2 2027? The `dotnet-r2` stories need no hosting to be built and verified; the answer sets the pilot date. | Marc Dubois, Ahmed Benali |
| OPN-04 | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? | Ahmed Benali, Julien Moreau |
| OPN-05 | What are "portal launch" and general availability (dates)? Are SM-01 to SM-04 measured from the pilot or from general availability? | Lena Varga |
| OPN-06 | OQ-01 identity provider (Microsoft Entra External ID or invitations); OQ-02 Dutch in the first release; OQ-03 customer administrators for all customers: answered before `dotnet-r2` or `dotnet-r3` approval, or kept open? | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) |
| OPN-08 | Real peak concurrency and request profile for the portal (NFR-01 and NFR-02 tests). | Ahmed Benali |
| OPN-09 | Which tool receives the published backlog (Azure DevOps, GitHub or Jira, ES-39) and which participant prefix applies (ES-28)? | Lena Varga |
| OPN-11 | Should the Shipped e-mail (BR-09) use the existing relay or a new service? | Ahmed Benali |
| OPN-12 | Cross-track, `track-azure` from `track-dotnet`: which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. Must be answered before `azure-r3` is approved. | Ahmed Benali |
| OPN-14 | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). | Ahmed Benali |
| OPN-16 | CS-12 says order confirmations go through the SMTP relay, but no code in `src/` sends mail. Which system sends them, and does BR-09 reuse it? | Ahmed Benali |
| OPN-18 | Hosting of the Antwerp-side SFTP and sync after the SQL host disappears (the sync is a Windows task on `NWSQL01` today), and the owner of the exact file contract. | Ahmed Benali (with Pieter Janssens as warehouse contact) |
| OPN-19 | The invoice-year rule (see ASM-20), and whether the finance system can write to Azure storage. | Julien Moreau |
| OPN-201 | Once OPN-06 is answered, which release carries the Azure side of customer identity? It is unplanned today. | Ahmed Benali |
| OPN-203 | How are SM-02, SM-03 and SM-04 counted (call log, correction log, invoice-request log), and who records them? The business case gives baselines but no counting method. | Lena Varga |
| OPN-503 | Is a secondary EU region needed to meet RTO 4 hours, or are in-region redundancy and backup enough? | Ahmed Benali |
| OPN-505 | If the target database stays in UTC, who changes the code that uses `DateTime.Now` and `GETDATE()` (a `track-dotnet` change), and in which release? See also OPN-601 (track-dotnet, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. | Ahmed Benali |
| OPN-506 | What does the `.NET` build hand to the deploy pipeline (artefact name and format)? | Ahmed Benali |
| OPN-601 | Does the price-agreement validity check (the database function `GETDATE()` in `SqlOrderDeskStore`) stay on database time, or does the application supply "today", and who changes it? Pricing results must not change (CS-20). See also OPN-505 (track-azure, same question; OPN-701 asks whether to merge them). Proposed carrier: US-NET-022 (`dotnet-r1`), a track-dotnet decision. | Ahmed Benali |
| OPN-701 | OPN-505 and OPN-601 ask the same question and now cross-refer; should they be merged into one item with one owner? | Ahmed Benali |
| OPN-702 | Once the tool is chosen (OPN-09), which native item types carry the Epic, Feature and Story levels (the planning rules list no Feature type for Jira), and is the participant prefix written in the title or as a tag? | Lena Varga |
| OPN-802 | No story cites SM-03 (order lines needing correction). Should a story be added in `dotnet-r3` to count corrected lines, or is SM-03 measured outside the product? OPN-203 separately asks how it is counted. | Lena Varga |

## 11. How the figures in this file were checked

A read-only script read the item blocks of [backlog-azure.md](./backlog-azure.md) (110 items) and [backlog-dotnet.md](./backlog-dotnet.md) (122 items), and the story tables of the six release files, on 2026-11-25. It checked that: (source: ES-02)

* every item has exactly one track tag, the right one for its file, and `nw-workshop`; no epic has a release tag; no item has more than one release tag; every planned feature and story has a release tag of its own track; every story has the release tag of its feature (derived);
* feature ranks are unique and run from 1 to 27 (Azure) and from 1 to 31 (.NET), the feature number equals its rank, and rank order never goes against release order (derived);
* the MoSCoW of every epic is the highest of its features, and the rank of every epic is the lowest rank of its features (derived);
* each release file lists exactly the stories that carry its tag in the track file, with the same title, type, MoSCoW, epic and tags (derived);
* the nine pairings have the same key, need, Azure stories and OPEN items in both track files, and the "Paired story (other track)" line of each paired story names the same `PAIR-` key: 27 of 27 Azure stories and 35 of 35 .NET stories do, US-NET-012 included (derived);
* every direction string and "Listed in" entry of section 8 equals the one in the release files, and OPN-18 is Azure only, listed for information, as in `azure-r2` (derived);
* the coverage summary of section 5.5 equals traceability.md section 3 (derived);
* every `ASM-` and `OPN-` ID cited in this file has a row in section 9 or 10. (source: ES-03, ES-04)
