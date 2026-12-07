# Executive readiness brief: Order Desk move to Azure and Customer Portal

| Field | Value |
|---|---|
| For | Marc Dubois, Chief Operating Officer (sponsor); Ahmed Benali, IT Manager |
| Date | 2026-12-06 |
| Scope | Business areas BA-01 (Azure track) and BA-02 (.NET track). BA-03 (Power Platform, delivery claims) has no release and no sub-squad yet, so it is not covered. (source: business-case section 4) |
| Basis | The federation state in `.copilot-tracking/squad/` (three sub-squads: `product`, `azure-migration`, `dotnet-modernization`), the six release files, the decision records, the two track reviews and the cost estimate. |
| Status | Draft for your reading. It decides nothing. |

Terms used (ES-01): a **release** is a numbered slice of one track, for example `azure-r1`. A **track** is the team delivering one business area. **OPEN** marks a question nobody has answered yet, with the person who can answer it (ES-04). **ASSUMPTION** marks anything not stated in `knowledge-docs` (ES-03). An **ADR** is an architecture decision record.

## 1. The answer in short

1. **The plan is approved; the build is not.** Six releases are approved and tagged (three per track). The business case still reads "Approved for discovery. Not yet approved for build." (source: business-case header, ES-31)
2. **Nothing is deployed to Azure.** Azure work so far is design, Bicep that compiles, a cost estimate and a migration plan. This is by rule (ES-27) and is unchanged.
3. **One release has been built: `dotnet-r1`.** Order Desk now builds on .NET 10 and its 100 tests pass (I re-ran them today; 0 failed). Review verdict: Pass-With-Findings, no Critical or High finding. It has never run against a real database or a real Entra sign-in.
4. **The Azure design fits the budget on paper.** Base case about **EUR 1,133 a month** for production plus test, against the EUR 1,500 ceiling (C-04). The customer portal is not priced, so C-04 is not yet proven as a whole. (source: cost-estimate section 1)
5. **No decision record is approved.** All 21 ADRs are **Proposed**. Several decisions on the cut-over (date, downtime, release scope) are waiting for you two and Lena Varga.
6. **Main schedule exposure:** the lease ends **30 June 2027** (C-01). The proposed cut-over is Sunday **30 May 2027**, with four fallback Sundays (6, 13, 20, 27 June). The Customer Portal pilot (`dotnet-r2`, Q2 2027) falls in the same quarter.

## 2. Approved releases

All six were approved by the requesting user on 2026-11-26 and tagged in Git as `product/<track>-r<n>`. The tags are local only (not pushed). Dates are indicative (ASM-19). (source: release files section 2, ES-31)

| Release | Track | Theme | Stories | Indicative timing | Build state |
|---|---|---|---|---|---|
| [azure-r1](./product/releases/azure-r1.md) | `track-azure` | Foundation and test environment | 25 | Q1 2027, early | Design, Bicep, cost and plan written and reviewed; not deployed |
| [azure-r2](./product/releases/azure-r2.md) | `track-azure` | Data and integration proven in `tst` | 21 | Feb to Apr 2027 | Not started (planned inside the azure-r1 migration plan, see DO-26) |
| [azure-r3](./product/releases/azure-r3.md) | `track-azure` | Production cut-over and exit | 22 | Cut-over by 30 May 2027 (ASM-22) | Not started |
| [dotnet-r1](./product/releases/dotnet-r1.md) | `track-dotnet` | Modernised Order Desk for staff, behaviour preserved | 22 | Q1 2027 | **Built locally**: 13 stories Enabled, 9 Partly, 0 Not met |
| [dotnet-r2](./product/releases/dotnet-r2.md) | `track-dotnet` | Portal pilot, 20 customers | 36 | Q2 2027 | Not started |
| [dotnet-r3](./product/releases/dotnet-r3.md) | `track-dotnet` | General availability, Should and Could features | 13 | Second half of 2027 | Not started |

Why this matters for the schedule: the business case wants Order Desk in Azure "before 30 June 2027" and the portal pilot in Q2 2027. Neither release waits for the other track (ES-31), but both depend on the same few answers in section 4. (source: C-01, business-case section 8)

**Closing verdicts from the squads**

* `azure-migration`: **PASS-WITH-OPEN-ITEMS** (turn 17). The first review failed with 4 High findings. The owners fixed them and the closing check found no Critical, High or Medium item open. All 12 Bicep build, lint and parameter checks exit 0. (source: azure-migration decisions, review 2)
* `dotnet-modernization`: **Pass-With-Findings** (turn 12). 0 Critical, 0 High, 3 Medium, 6 new Low, 9 Low carried. The architecture council voted Go-With-Conditions (10 conditions). (source: dotnet-r1 review 2, federation decisions turn 6)

## 3. Key architecture and product decisions

None of these is approved. Each names who decides. (source: `docs/architecture/decisions/README.md`)

### 3.1 Azure track (ADR-001 to ADR-016)

| Topic | Proposed decision | Decides |
|---|---|---|
| Web hosting (ADR-001) | Azure App Service for Windows, one instance. prd Premium v3 P1v3, tst Basic B1. No Kubernetes (ES-21, C-06). | Ahmed Benali |
| Database (ADR-002) | Azure SQL Database, not Managed Instance. prd General Purpose, 2 vCores, zone-redundant. Entra-only sign-in, private endpoint. | Ahmed Benali |
| Network (ADR-003) | One virtual network and VPN gateway per environment. Temporary Lyon link, removed after cut-over. Dedicated Antwerp tunnel for StockPilot. The test gateway is off outside rehearsals (the cost lever). | Ahmed Benali; cost: Marc Dubois |
| StockPilot exchange (ADR-004, 005) | Two timer jobs (Azure Functions) over SFTP, every 15 minutes. File contract unchanged. Defects fixed: audit gap and double export. | Ahmed Benali; behaviour: Lena Varga |
| Invoices (ADR-006) | Blob storage, one-way copy from the file share. How Finance writes to it is OPEN. | Ahmed Benali; Julien Moreau |
| Identity and secrets (ADR-007, 015, 016) | Entra ID for staff, managed identities for data, OIDC for the pipeline, Key Vault. No stored secret (NFR-05, ES-17). | Ahmed Benali |
| Recovery (ADR-010) | RPO 1 hour, RTO 4 hours met by zone-redundant database, 35-day point-in-time restore. **No second region in release 1.** | Ahmed Benali |
| Cut-over (ADR-014) | Offline database copy (BACPAC) inside the Sunday 06:00 to 12:00 window, after two timed rehearsals. Old servers kept read-only as the way back. Contingency: replication. | Ahmed Benali; date: Marc Dubois |
| Environments (ADR-012) | `tst` and `prd`, France Central, ES-23 naming, ES-24 tags. | Ahmed Benali |

Four decisions are architecturally significant and should go through the ADR Creator: no landing-zone hub-and-spoke (ADR-003), no secondary region (ADR-010), no web application firewall (ADR-001), and a change to exchange behaviour (ADR-005). (source: ADR README)

### 3.2 .NET track (ADR-017 to ADR-021, built in `dotnet-r1`)

| Topic | Decision as built | Source |
|---|---|---|
| Baseline (ADR-017) | Modernised in place to `net10.0`. Still one solution and three projects (ES-13). **No pricing rule and no domain type changed** (CS-20, ES-18). | ES-13, ES-14, ES-19 |
| Configuration and database (ADR-018) | Options pattern. No credentials in code; Azure SQL access by token. | ES-15, ES-17 |
| Logging (ADR-019) | `ILogger<T>`; Windows Event Log removed. | ES-16, CS-15 |
| Staff sign-in (ADR-020) | In-code OpenID Connect with Entra ID, deny by default, no client secret. The user name is the audit "who". | NFR-04, NFR-08 |
| Drafts, invoices, clock (ADR-021) | Drafts kept in memory (lost on restart; cap of 1,000 is an **ASSUMPTION**, owner Ahmed Benali). Business clock `Europe/Paris`. | CS-16, CS-14 |

These records adopt or refine the Azure ADRs without editing them. They differ on the audit "who" format and sign-in mechanism (ADR-020) and on the time zone (ADR-021 against ADR-011). Where an approved `dotnet-r1` story and a Proposed Azure record disagreed, the story was followed. (source: ADR README, dotnet-r1 notes)

### 3.3 Product decisions

* Track split: code changes belong to `track-dotnet`; hosting, data, network and IaC belong to `track-azure`. Dependencies are written as OPEN items, never assumed. (source: intake verdict, ES-30, ES-31)
* `dotnet-r1` is the staff pilot of the modernised application. Portal pilot is `dotnet-r2`; general availability is `dotnet-r3`. Dates need confirmation (OPN-05).
* "BR-04 status always up to date" is read as: current status in Order Desk, with Picking and Shipped up to one nightly sync late. **ASSUMPTION (ASM-01), owner Lena Varga.** (source: BR-04, CS-10)
* Azure DevOps publication was approved on 2026-11-30 and **stopped part-way** (section 5, risk K-05).

## 4. OPEN cross-track dependencies

No release waits for another track. Each has a stand-in so it can be built and tested alone, and each OPEN item below is the answer that sets the real date. 13 items are cross-track; two more (OPN-01, OPN-05) are business decisions. (source: backlog.md section 8, release files section 6, ES-31)

**Needed before `azure-r3` is approved (cut-over gate)**

| OPEN | Question | Between | Owner |
|---|---|---|---|
| OPN-02 | Who owns CS-13 to CS-17 and the Entra staff sign-in changes? Must `azure-r1` run the unmodified 4.8 build? | azure and dotnet | Ahmed Benali |
| OPN-12 | Which build does `azure-r3` cut over (4.8 or `net10.0`)? Which Entra tenant and app registration? | azure from dotnet | Ahmed Benali |
| OPN-506 | What does the .NET build hand to the deploy pipeline (artefact name and format)? `orderdesk-web.zip` is a stand-in. | azure and dotnet | Ahmed Benali |

**Sets the portal pilot and later releases**

| OPEN | Question | Between | Owner |
|---|---|---|---|
| OPN-03 | Where does the 20-customer pilot run: on-premises `NWWEB01`, Azure `tst`, or Azure `prd`? What is the cut-over date inside Q2 2027? | dotnet to azure | Marc Dubois, Ahmed Benali |
| OPN-06 | OQ-01 customer identity provider; OQ-02 Dutch in first release; OQ-03 customer administrators. | both | Ahmed Benali (OQ-01); Lena Varga (OQ-02, OQ-03) |
| OPN-201 | Which release carries the Azure side of customer identity? Unplanned today. | azure from dotnet | Ahmed Benali |
| OPN-04 | Invoice PDFs moved to Azure or read over VPN? Is `smtp.northwind.local` reachable from Azure? | dotnet to azure | Ahmed Benali, Julien Moreau |
| OPN-19 | Invoice-year rule, and can the finance system write to Azure storage? | dotnet to azure | Julien Moreau |
| OPN-11, OPN-16 | Shipped e-mail (BR-09): reuse the relay or a new service? Which system sends order confirmations today (no code in `src/` does)? | dotnet from azure | Ahmed Benali |

**Data and exchange**

| OPEN | Question | Between | Owner |
|---|---|---|---|
| OPN-14 | Who fixes the audit gaps in the export and import procedures (Order Desk SQL, not StockPilot)? | both | Ahmed Benali |
| OPN-505 | If the target database stays in UTC, who changes `DateTime.Now` and `GETDATE()` code, and in which release? Proposed carrier: US-NET-022 (`dotnet-r1`). ADR-021 kept `GETDATE()` unchanged. | azure to dotnet | Ahmed Benali |
| OPN-18 | Hosting of the Antwerp SFTP and sync once `NWSQL01` goes (Azure only). | azure | Ahmed Benali; contact Pieter Janssens |

**Business decisions (not cross-track):** OPN-01 (is a nightly delay acceptable for BR-04 and SM-02, and what sets Delivered?) and OPN-05 (what "portal launch" and GA mean), both Lena Varga.

**New handoff gaps from the `dotnet-r1` review (Azure side, read-only).** The current Bicep (`infra/azure/orderdesk/modules/web.bicep`) would not start the new build. It sets `OrderHistoryMonths` under a name that does not bind and omits `OrderDesk__InvoiceSharePath`, `AllowedHosts`, `Authentication__Staff__Authority`, `Authentication__Staff__ClientId` and `ASPNETCORE_ENVIRONMENT`. It also turns on App Service built-in authentication alongside the in-code sign-in, which is untested. Owner: Ahmed Benali (OPEN-19, OPEN-21, review R2-03, R2-09). (source: dotnet-r1 review 2)

## 5. Remaining risks

Severity is my reading of the squads' own findings. Owners are as named in those records.

| ID | Risk | Why it matters | Owner | Source |
|---|---|---|---|---|
| K-01 | **Cut-over downtime exceeds the allowance.** Planned downtime is 4 h 20 min (06:10 to 10:30) against the ASM-503 allowance. Either the assumption is revised or in-window steps are shortened. | BR-13 and the Sunday window (CS-21). Blocks approving the plan as a schedule. | Ahmed Benali with Marc Dubois (DO-29) | azure review 2 |
| K-02 | **Cut-over date not decided.** 30 May 2027 proposed; Finance month-end risk (R-FIN) is OPEN. | C-01. Leaves four fallback Sundays before 30 June (a Wednesday). | Marc Dubois; Julien Moreau (DO-24) | migration plan |
| K-03 | **Pilot and migration collide in Q2 2027.** The portal pilot and the Azure cut-over fall in the same quarter; hosting for the pilot is undecided. | SM-01 to SM-04 timing; team of 6 (C-06). | Marc Dubois, Ahmed Benali (OPN-03) | dotnet-r2 release |
| K-04 | **Release scope gap (DO-26).** The migration plan covers data copy, rehearsals and cut-over, which belong to r2 and r3. The approved `azure-r1` holds only 25 `tst` foundation stories. Do the r2 and r3 files adopt the plan's content? | Approved scope and plan disagree. | Lena Varga with Ahmed Benali | migration plan section 1 |
| K-05 | **Backlog in Azure DevOps is incomplete.** Last recorded state (2026-11-30): batch B6 partial (18 of 36 `dotnet-r2` stories created, no tags or acceptance criteria set), B7 and B8 not started after the MCP server failed. ES-39 needs track and release tags on every item. I did not query Azure DevOps. | The tool may not show each release. | Product squad, on your go-ahead | product history |
| K-06 | **Cost not proven as a whole.** Portal running cost is not priced (CE-O1). High case is MIXED at EUR 1,458; an always-on test gateway makes the high case FAIL (EUR 1,621). Budget amounts are placeholders; one EUR 1,500 total or one per environment (CE-O14, CE-O8). Retail list prices, no discount, no VAT, no migration cost, no ESU saving (ASM-303). | C-04. | Marc Dubois | cost estimate |
| K-07 | **Timings unmeasured.** Copy speed, bandwidth from Lyon (OPN-305), restore time and DR are ASSUMPTIONs until the rehearsals. The restore estimate is "not yet evidenced". Last DR test: never (CS-23). | NFR-06 (RPO 1 h, RTO 4 h) and BR-13. | Ahmed Benali | ADR-010, ADR-014 |
| K-08 | **No second Azure region.** A regional loss is an accepted risk with no named owner (OPN-503). | NFR-01, NFR-06. | Ahmed Benali | ADR-010 |
| K-09 | **No web application firewall** on the public staff site; accept or fund (DO-27). Review date not set. | Security posture; Ahmed's concern. | Ahmed Benali | ADR-001, azure review 2 |
| K-10 | **Real sign-in and database never exercised in `dotnet-r1`.** Only macOS was run; no CI file exists (OPEN-4, OPEN-12, OPEN-1). | NFR-04. Risk is found late, in `tst`. | Ahmed Benali | dotnet-r1 review 2 |
| K-11 | **Three Medium findings open in `dotnet-r1`.** R2-02: setting the environment to `Development` on App Service would show stack traces and drop HTTPS protections (OPEN-18). R2-03: Bicep mismatch (section 4). R2-07 and R2-08: a tenant check gap and a missing test, both small code fixes still open (OPEN-20). | NFR-05, security. | Squad Implementor; Ahmed Benali | dotnet-r1 review 2 |
| K-12 | **Order Desk has no role check.** Any signed-in staff member can view any order and change its status (OPEN-13). Copying another customer's order returns 500 (legacy behaviour, no owner). | Portal depends on this application (C-05). | Ahmed Benali | dotnet-r1 review 2 |
| K-13 | **Draft orders are lost on restart** (in-memory, one instance). Acceptance by Lena Varga is not recorded. Silent eviction at 1,000 drafts. | BR-05, BR-06. | Lena Varga; Ahmed Benali | ADR-009, ADR-021 |
| K-14 | **Production data copied to `tst`.** May unmasked customer data go into `tst`, and who may open it (MP-02)? | NFR-03, privacy. | Lena Varga, Ahmed Benali | azure review 2 |
| K-15 | **Release record contradicts itself.** `azure-r1.md` says in one place a Git tag exists and in another that none does (R-04). `dotnet-r1.md` claims full NFR-05 cover while US-NET-012 is Partly (L-11). | Approval record quality. | Lena Varga | reviews |
| K-16 | **Diagram render is pending.** The three scripts compile but have not been rendered (the `diagrams` package could not be downloaded). PNG and SVG in `docs/architecture/` are not current output. ES-38 asks for the official render. | Architecture review pack. | Architect, once the package host is reachable | azure review 2 |
| K-17 | **Squad cost records are approximate.** Federation root total is 136.27 USD (estimated, not billed). The root was repaired by hand twice because the scripted writer refused. The product member's gap (154.01 against 78.77 USD) is for the coordinator to review. | AI spend reporting only, not the Azure run cost. | Coordinator | federation decisions turns 4 and 6 |

Smaller open items: other Azure human gates (OPEN-F05 contributor reach, OPEN-F08 ES-22 exception, OPEN-F09 EU location list, OPEN-F14 SQL grants, OPEN-F20 VPN key vault gate, DO-31 Entra "assignment required"), ADR-005 needing the product owner, and the carried Low findings, are listed in `azure-r1-review-2.md` section 6 and `dotnet-r1-review-2.md` section 6.

## 6. Decisions requested

| Who | Decision | Needed by |
|---|---|---|
| Marc Dubois | Cut-over date (DO-24); budget as one total or per environment (CE-O14); pilot date and hosting with Ahmed (OPN-03); cut-over downtime with Ahmed (DO-29) | Before the `azure-r2` plan is accepted |
| Ahmed Benali | OPN-02, OPN-12, OPN-506 | **Before `azure-r3` approval** |
| Ahmed Benali | Fix or hand over the Bicep settings for the new build (R2-03, R2-09); accept or fund the WAF (DO-27); name an owner for the second-region risk (OPN-503) | Before `azure-r2` approval (DO-27; OPEN-F20 gate) |
| Lena Varga | DO-26 release scope; OPN-01, OPN-05, OPN-06; ADR-005 exchange behaviour; correct the release record (R-04, L-11) | Before `dotnet-r2` and `azure-r2` approval (OPN-06) |
| Julien Moreau | OPN-04 and OPN-19 (invoices), R-FIN (month-end) | Before `azure-r2` |

## 7. What I did not verify

* I re-ran `dotnet test src/Northwind.OrderDesk.sln` only (100 passed, macOS, 7 MSTEST0006 warnings). I did not re-run the Bicep checks or the reviews' other commands.
* I did not read Azure DevOps. K-05 is the last recorded state.
* The six tags are described as local-only from the release files; I did not check the remote.
* I did not read every ADR in full. Decision summaries come from the ADR index and the first decision items of each record.
* No Azure, Power Platform or Azure DevOps change was made for this brief (ES-27, ES-37).
