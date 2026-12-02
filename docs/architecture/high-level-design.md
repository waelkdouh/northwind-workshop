# High-level design - Order Desk and its database on Azure (release `azure-r1`)

| Field | Value |
|---|---|
| Track / release | `track-azure` (BA-01 Platform and data-centre exit), `azure-r1` (tag `product/azure-r1`); r2 and r3 are cited where the move needs them. **Scope note:** `azure-r1` itself delivers the `tst` foundation (`US-AZ-001` to `US-AZ-025`); the rest is proposed input for r2 and r3 (section 1, DO-26) |
| Date / stage | 2026-12-01, target architecture, `depth=quick`: one recommended approach, no alternatives matrix (each decision record lists its options briefly) |
| Author | Azure architect (squad) |
| Reads with | [low-level-design.md](low-level-design.md), [decision records](decisions/README.md), research `azure-r1-migration-blockers-research.md`, plan `azure-r1-migration-plan.md` |
| Hard limits | Nothing is deployed, no Azure sign-in, no resource created (ES-27); no secret appears in any file (NFR-05) |
| Landing-zone pattern | `none-with-rationale`: no hub network or firewall in r1, because of the budget (C-04) (ADR-003) |
| Status | Draft for review - every decision record is Proposed; nobody has approved this design |

(source: ES-01, ES-02, ES-08, ES-38)

## 1. The short answer (for a business reader)

Order Desk can move to Azure without Kubernetes, without virtual machines and inside the budget **only if a few things change on the way**. The recommended design:

- Runs the **web application on Azure App Service** (Microsoft patches the servers) and the **database on Azure SQL Database** (ADR-001, ADR-002).
- Replaces the **nightly StockPilot batch** with two small **timer-driven Azure Functions** that exchange the same CSV files with the Antwerp SFTP server over a **dedicated, private connection that does not go through Lyon** (ADR-004). **At cut-over the exchange runs on the nightly (02:00) parity schedule, as today; the 15-minute intraday cadence is the target and is switched on later**, after the StockPilot schedule (DO-02) and the meaning of "up to date" (DO-03) are answered (HLD section 14 step 8, LLD section 7). The 15 minutes is an **assumption**. How fresh an order status really is also depends on **how often StockPilot writes its shipment file**, which is outside this project (open item DO-02, owners Pieter Janssens and Ahmed Benali). BR-04 itself belongs to BA-02, not to this track (OPEN DO-28).
- Keeps every secret out of the code: staff sign in with **Microsoft Entra ID**, applications reach data with **managed identities**, and the few unavoidable secrets sit in **Key Vault** (ADR-007, ADR-016).
- Uses **private endpoints** for the database, storage and Key Vault, and **one monitoring workspace per environment** (ES-25, ES-26).
- Meets the recovery targets for the failures that are likely (a zone failure, a mistaken change). **It does not meet the 4-hour recovery time if the whole France Central region is lost.** That is a decision for Ahmed Benali (open item DO-09, ADR-010).
- Has been **priced** by the cost manager ([docs/migration/cost-estimate.md](../migration/cost-estimate.md), 2026-12-01, list prices, test VPN gateway off outside rehearsals): **EUR 1,133 a month in the base case, EUR 1,024 low and EUR 1,458 high, with the customer portal's own running cost not included**. Against the EUR 1,350 pass line (ASM-302) the verdicts are **PASS (base), PASS (low) and MIXED (high)**; the EUR 1,500 ceiling holds in all three. **Azure platform (prd + tst): PASS at base (EUR 1,133/month, low 1,024, high 1,458 = MIXED); C-04 as a whole is INCOMPLETE because the portal is not priced (CE-O1).** If the test gateway runs all month the base case is still a PASS (EUR 1,296) but the high case fails. The lines that move the total are listed with their prices in LLD section 13 (C-04).

**Verdict at this depth: the plan is safe to design, with gaps.** It is not "blocked". The gaps are listed in section 12 and none stops the `azure-r1` design. The research found that the existing application cannot run end to end on Azure **unmodified**: four code changes are needed (sign-in, database connection, logging, invoice reading). They belong to another track and are recorded as open items; this design does not wait for them (ES-31).

### Scope note (review fix F-01, 2026-12-01)

The request behind this folder was a **full-move plan for the release tagged `azure-r1`**, so the design describes the whole move. The approved release file `docs/product/releases/azure-r1.md` is narrower. Read the two apart:

| | What it covers | Stories |
|---|---|---|
| **`azure-r1` itself delivers** (approved release file, ES-31) | The **`tst` foundation**: resource group, region guard, naming and tags, IaC for `tst` (and a build-validated `prd` entry point), network, App Service, Key Vault, identities, monitoring, cost model, deploy identity design | `US-AZ-001` to `US-AZ-025` (25 stories) |
| **This design carries forward to `azure-r2`** | Data and integration: the database copy rehearsals, the StockPilot exchange, invoices, restore test | the stories listed in `docs/product/releases/azure-r2.md` |
| **This design carries forward to `azure-r3`** | `prd` build, cut-over, rollback and exit from Lyon | the stories listed in `docs/product/releases/azure-r3.md` |

**The content that goes beyond the 25 stories of `azure-r1` (data, exchange, cut-over, exit) is PROPOSED input for `azure-r2` and `azure-r3`. It is not an approved change to the `azure-r1` release file, and nobody has approved it.** The release files are owned by the product owner and were not edited (`docs/product/` is read-only for this folder).

**OPEN DO-26** (owner Lena Varga, with Ahmed Benali): decide whether the `azure-r2` and `azure-r3` release files adopt this proposed content, and with which stories.

## 2. Context: what moves, and what must not break

(source: C-01, C-02, C-03, C-06, CS-01 to CS-12, BR-13)

| Today (Lyon data centre) | Fact | After the move |
|---|---|---|
| Web server `NWWEB01` | Windows Server 2012 R2, IIS 8.5, ASP.NET MVC 5 on .NET Framework 4.8, one server, about 83 staff, 60 at the Monday peak (CS-01, CS-03, CS-06) | App Service for Windows, one instance |
| Database `NWSQL01` | SQL Server 2014, `NorthwindOrders` 48 GB, +1 GB a month (CS-07) | Azure SQL Database |
| File share `NWFS01` | 120 GB of invoice PDFs, +2 GB a month, written by the finance system (CS-08, CS-11) | Blob Storage (one-way copy) |
| StockPilot exchange | SQL Agent job at 02:00, `bcp`, `BULK INSERT`, plus a Windows task syncing to the Antwerp SFTP server (CS-10, BLK-15 to BLK-18) | Functions, SFTP over a dedicated tunnel |
| Sign-in | Windows Integrated Authentication on `NORTHWIND` (CS-04) | Microsoft Entra ID |
| Logs | Windows Event Log, ping checks (CS-15, CS-22) | Application Insights, Log Analytics |

Constraints that shape the design: the lease ends on **30 June 2027** (C-01); the old servers are out of support (C-02); **StockPilot stays in Antwerp until at least 2028** and may not be changed (C-03); the run cost target is **EUR 1,500 a month** for production and one test environment (C-04); a six-person team that knows .NET and SQL Server, not containers (C-06); the downtime window is **Sunday 06:00 to 12:00 CET** (BR-13, CS-21).

Out of scope for this stage: the portal (BA-02), claims (BA-03), customer identity (OQ-01), the e-mail path (OPN-16), changes to StockPilot (`business-case.md` section 6).

## 3. The chosen platform and why

(source: ES-21, ES-25, ES-26, C-04, C-06; each row links to its decision record)

| Area | Choice | Why in one line | Record |
|---|---|---|---|
| Web | App Service for Windows, P1v3 in prd and B1 in tst, one instance, runtime as a parameter | Runs .NET Framework 4.8 now and `net10.0` later; no servers to patch (ES-21, C-06) | [ADR-001](decisions/adr-001-web-hosting-platform.md) |
| Database | Azure SQL Database, General Purpose, 2 vCores, zone-redundant; Entra-only; private endpoint | Portable schema, cheapest PaaS target; the exchange has to leave the database on either target | [ADR-002](decisions/adr-002-database-target.md) |
| Network | One virtual network and one VPN gateway per environment; Lyon tunnel temporary; dedicated Antwerp tunnel; private DNS | Isolation of tst and prd without a hub; cost kept to two gateways, the tst one on demand | [ADR-003](decisions/adr-003-network-vpn-private-dns.md) |
| StockPilot exchange | Two timer Functions on the web plan, SFTP over the Antwerp tunnel, blob staging, 15-minute interval | Observable and restartable; freshness is a parameter | [ADR-004](decisions/adr-004-stockpilot-exchange-pattern.md), [ADR-005](decisions/adr-005-exchange-behaviour.md) |
| Invoices | Blob Storage, managed identity reads, one-way copy | No password; the share leaves with Lyon | [ADR-006](decisions/adr-006-invoice-storage.md) |
| Identity | Entra ID for staff (assignment required, a tenant setting set by hand and evidenced, DO-31), user-assigned managed identities for data | NFR-04, NFR-05 | [ADR-007](decisions/adr-007-identity-and-audit-who.md) |
| Secrets | Key Vault (RBAC, private), three secrets only | NFR-05, ES-17 | [ADR-016](decisions/adr-016-secrets-and-key-vault.md) |
| Monitoring | One Log Analytics workspace and Application Insights per environment; business-hours alerts | ES-26, NFR-01 | [ADR-008](decisions/adr-008-observability.md) |
| Draft order | No session cache; one instance | US-AZ-012; accepted loss on restart | [ADR-009](decisions/adr-009-draft-order-session-state.md) |
| Recovery | Zone-redundant database, PITR 35 days, geo-zone-redundant backups, long-term retention, no second region in r1 | NFR-06, NFR-08; regional loss is an owner decision | [ADR-010](decisions/adr-010-resilience-and-recovery.md) |
| Time zone | Keep Lyon local time for existing columns; hosts on `Romance Standard Time` | No jump in dates at cut-over | [ADR-011](decisions/adr-011-time-zone-and-clock.md) |
| Environments | `tst` and `prd`, France Central, ES-23 names with documented exceptions, four tags | ES-20, ES-23, ES-24 | [ADR-012](decisions/adr-012-environments-naming-tags.md) |
| Code | New `Northwind.OrderDesk.Exchange` project | ES-13 needs a record | [ADR-013](decisions/adr-013-exchange-project.md) |
| Migration | Offline copy inside the Sunday window, tool chosen by rehearsal | BR-13 | [ADR-014](decisions/adr-014-migration-method-and-cutover.md) |
| Deployment identity | OIDC federation, no stored secret (design only) | NFR-05 | [ADR-015](decisions/adr-015-cicd-identity.md) |

## 4. The picture

![High-level design: Order Desk on Azure](high-level-design.png)

*Generated from [high-level-design.py](high-level-design.py) (ES-38). The first render is pending until the environment can download the `diagrams` library; the picture appears here once the coordinator has committed the PNG and SVG (see the [README](README.md)).*

How to read it: blue arrows are staff sign-in, green arrows are data inside Azure, orange arrows are the StockPilot files, purple arrows are the one-off copy from Lyon, grey arrows are monitoring and secrets. Production names are shown; the test environment has the same shape with `tst` and smaller sizes.

## 5. Components

(source: ES-21, ES-25, ES-26, ES-23; resource ids R01 to R36 are rows of the LLD resource table, section 8)

| Component | What it does | Where (LLD) |
|---|---|---|
| Web app `app-nw-orderdesk-prd-frc` | Order Desk for staff; Entra sign-in in front of it; one instance | R28, R29 |
| Exchange Function app `func-nw-orderdesk-xchg-prd-frc` | Export and import timers; same plan as the web app | R30 |
| Database `NorthwindOrders` on `sql-nw-orderdesk-prd-frc` | Orders, lines, audit, exchange state; Entra-only; private endpoint | R21, R22 |
| Storage `stnworderdeskprdfrc` | Container `invoices` (read by the web app) and `exchange` (staged files) | R23 |
| Key Vault `kv-nw-orderdesk-prd-frc` | SFTP key and two VPN keys | R19 |
| Virtual network and VPN gateway | Subnets, NSGs, private endpoints, private DNS; two IPsec connections (Lyon, Antwerp) | R02 to R13, R20, R25 to R27 |
| Managed identities | One for the web app, one for the exchange, one for the pipeline | R16 to R18 |
| Policy guardrails | Two built-in Azure Policy assignments at resource-group scope (allowed EU locations: Deny; Key Vault RBAC model: Deny); administrator step, not the pipeline | R36 (as built `modules/policy-guardrails.bicep`) |
| Monitoring | Log Analytics workspace, Application Insights, availability test, alerts, budget | R14, R15, R31 to R35 |

## 6. Data flows

(source: BR-04, BR-13, C-03, CS-10, CS-11, NFR-05, NFR-08)

1. **Staff to Order Desk.** A user opens the site over HTTPS; App Service sends them to Entra ID to sign in; only members of the assigned group get in (ADR-007). The web app reads and writes orders, lines and audit rows in Azure SQL Database through its managed identity over a private endpoint (ADR-002).
2. **Invoices.** The web app reads `{year}/{invoiceNumber}.pdf` from Blob Storage with a read-only role (ADR-006). The finance system keeps writing to `NWFS01` until the exit; a copy job pushes new files to Blob every 15 minutes. The long-term write path is **OPEN** (DO-07).
3. **StockPilot exchange (BR-04).** Every 15 minutes the export function reads orders that are `Confirmed` and not yet sent, stages a CSV in the private `exchange` container, uploads it by SFTP to the Antwerp server over the dedicated tunnel, and only then, in one database transaction, marks those orders `Picking` with an audit row. Five minutes later the import function downloads `shipments.csv`, skips it if it has already been applied (hash check), and in one transaction marks `Picking` orders `Shipped` with exactly one audit row each (ADR-004, ADR-005; step table: LLD section 7). If anything fails, nothing is marked, the next run completes it, and an alert fires within 60 minutes (US-AZ-039).
   - **What determines how fresh a status is:** the Azure side adds at most 15 minutes. `Shipped` arrives in Order Desk at most 15 minutes after StockPilot writes `shipments.csv`; **if StockPilot writes it once a night, `Shipped` is still up to a day late**. `Picking` is set by Order Desk itself at export (today's behaviour); `Delivered` and `Confirmed` are set by staff in the screen (BLK-20). The StockPilot-side schedule is out of scope and **OPEN** (DO-02).
4. **Cut-over copy (one-off).** On the Sunday window the database is copied from `NWSQL01` through the temporary Lyon tunnel to the private endpoint, with name resolution by hosts-file entries on the copy workstation (ADR-003, ADR-014). Invoices are copied beforehand.
5. **Telemetry.** The apps send telemetry to Application Insights; every resource sends diagnostics to the environment's workspace; alerts reach the action group (ADR-008).

Trust boundaries crossed: the internet to the web app (Entra sign-in, TLS 1.2); Azure to Antwerp (IPsec tunnel plus SFTP key, one host, one port); Lyon to Azure (IPsec, temporary, restricted to named hosts).

## 7. Environments

| | `tst` | `prd` |
|---|---|---|
| Purpose | Rehearse the move twice, test the exchange against a test SFTP folder, validate the Bicep (r1 to r2) | Run Order Desk after the cut-over (r3) |
| Region | France Central, EU only (NFR-03) | France Central, EU only (NFR-03) |
| Size | Minimum that runs the same services (ASM-305) | Sized from CS-03, CS-05, CS-06, CS-07, CS-08 (LLD section 13) |
| Release | built in `azure-r1` (design), used in r2 | build-validated preview in r1, built in r3 |

Differences are listed in the LLD, section 15.

## 8. How the design meets the requirements

(source: BR-13, BR-04, NFR-01, NFR-03, NFR-05, NFR-06, NFR-08, C-01 to C-06)

| Requirement | How | Residual risk |
|---|---|---|
| **BR-13** staff keep working; downtime inside Sunday 06:00-12:00 CET | Offline copy of the database in the window, invoices beforehand, rollback until 10:30 (ADR-014); the exchange is switched over once, never both (BLK-19) | The copy must fit the 120-minute budget (assumption, rehearsal decides); a failed window moves to the next Sunday. The planned downtime is 4 h 20 min (06:10 to 10:30), inside the 6-hour window, but above the 4 h that ASM-503 allows for in-window steps (OPEN DO-29, ADR-014) |
| **BR-04** status always up to date (a **BA-02** requirement, `business-case.md` section 4) | Intraday exchange every 15 minutes (a parameter), defects fixed so a 15-minute poll is safe (ADR-004, ADR-005) | "Up to date" has no figure (DO-03); `Shipped` freshness depends on StockPilot's schedule (DO-02); **OPEN DO-28** (cross-track: BA-02 and the .NET track) |
| **NFR-01** 99.5 % Mon-Sat 06:00-20:00 CET | One instance, no deploys in business hours, availability test and business-hours alerts (ADR-001, ADR-008) | One instance means a restart interrupts users; measurement period open (DO-19); production measurement is r3 |
| **NFR-03** data in the EU | France Central; EU-only region guard; geo-redundant backups go to the paired EU region (ADR-010, ADR-012) | Availability of every SKU in France Central is not checked (DA-26, DO-21) |
| **NFR-05** no secret in code or config | Entra-only SQL, managed identities, federated sign-in, Key Vault for three secrets, no-secret check (ADR-007, ADR-016) | Secrets are entered by hand by a named person; key rotation is a process |
| **NFR-06** RPO 1 h, RTO 4 h | Zone-redundant database, PITR 35 days, exchange state in the database, tested restore (ADR-010) | **Regional loss does not meet 4 h** (DO-09); the bad-change restore time is a desk estimate of about 2.7 h (DA-08) that is **not yet evidenced - to be measured by the rehearsal and the US-AZ-045 restore test** |
| **NFR-08** 7-year audit | `OrderAudit` stays in the database; long-term backups for 7 years; the exchange now audits every status change; staged files kept 7 years (ADR-005, ADR-010) | Two formats of "who" in the trail (ADR-007); whether yearly snapshots satisfy "recorded for 7 years" needs the owner (DA-07) |
| **C-01** lease ends 30 June 2027 | Cut-over target **Sunday 30 May 2027** (ASM-22) with fallback Sundays 6, 13, 20 and 27 June; Lyon tunnel removed after (ADR-014) | The date is proposed; the decision is Marc Dubois's (DO-24); month-end Monday 31 May is an open risk for Finance (Julien Moreau) |
| **C-02** stop paying for ESU | Both servers replaced by PaaS; the old servers kept read-only for 7 days, then off (ADR-014) | Saving is not valued (DO-25) |
| **C-03** StockPilot stays | The exchange keeps the file contract; no StockPilot change (ADR-004, ADR-005) | Contract is undocumented (DO-01, DO-23); Antwerp must accept a second tunnel (DO-06) |
| **C-04** EUR 1,500 a month | Smallest sizes the evidence supports; tst gateway on demand; levers listed (LLD section 13) | **Priced:** Azure platform (prd + tst) PASS at base (EUR 1,133/month, low 1,024, high 1,458 = MIXED) against the 1,350 pass line ([cost-estimate](../migration/cost-estimate.md)); **C-04 as a whole is INCOMPLETE because the portal is not priced (CE-O1)**; verdict owner Marc Dubois (DO-16); budget basis OPEN (CE-O14, Marc Dubois) |
| **C-05** one source of truth | The portal will reuse this database; no second order database is created | .NET track |
| **C-06** small team, no Kubernetes | PaaS only, no containers, no Kubernetes (ADR-001) | Two timers and two gateways are new things to operate |

## 9. Blocker coverage

Every blocker of the research (BLK-01 to BLK-23) has a design element; where the fix is application code, the element is the hosting side and the hand-off (plan section 8). (source: research section 2)

| BLK | Design element | Record |
|---|---|---|
| 01 Windows sign-in | App Service authentication with Entra; code reads the identity (hand-off 1) | ADR-007 |
| 02 Connection string and Windows credentials | Entra-only SQL, managed identity, `Microsoft.Data.SqlClient` (hand-off 3) | ADR-002, ADR-007 |
| 03 Event Log | Application Insights and `ILogger`; no throw after commit (hand-off 4, 5) | ADR-008 |
| 04 UNC invoice share | Blob Storage, managed identity (hand-off 6) | ADR-006 |
| 05 `InProc` session | One instance, no cache, loss accepted | ADR-009 |
| 06 Local versus UTC | Local time kept, hosts on `Romance Standard Time` | ADR-011 |
| 07 No roles | Assignment required, groups; roles by the .NET track (hand-off 2) | ADR-007 |
| 08 No build or deploy | Pipeline identity and stages (design) | ADR-015 |
| 09 Tests not runnable | Not an Azure-track item; the new exchange project is tested with `dotnet test` | ADR-013 |
| 10 Hard-wired host names | Per-environment settings and connection string (LLD section 10) | ADR-012 |
| 11 No health endpoint | `/health` excluded from sign-in; availability test | ADR-008 |
| 12 Hardening | HTTPS only, TLS 1.2, FTPS and basic authentication off; code side by hand-off 9 | ADR-001 |
| 13 Culture | Code change (hand-off 11); not an Azure element | DO-12 |
| 14 No code sends e-mail | Out of r1; the relay is unreachable after Lyon | ADR-003, DO-20 |
| 15 `xp_cmdshell` / `bcp` | Export function outside the database | ADR-004 |
| 16 `BULK INSERT` | Import function outside the database | ADR-004 |
| 17 SQL Agent job | Timer triggers (parameters) | ADR-004 |
| 18 Windows sync task | SFTP in the function over the Antwerp tunnel; key in Key Vault | ADR-003, ADR-004, ADR-016 |
| 19 Unsafe exchange logic | Transaction after upload, audit rows, once-only shipped audit | ADR-005 |
| 20 Nightly cannot meet BR-04 | 15-minute interval; StockPilot side OPEN | ADR-004 |
| 21 Contract undocumented | Contract kept; golden file; OPEN items | ADR-005, DO-23 |
| 22 Unseen estate | Switch criteria to Managed Instance; assessment | ADR-002, DO-10 |
| 23 Collation and names | `French_CI_AS` at creation; explicit join collation; `NorthwindOrders` kept | ADR-002 |

## 10. Risks

| Risk | Impact | Likelihood (judgement) | Mitigation | Owner |
|---|---|---|---|---|
| StockPilot cannot write shipment files more often than nightly | BR-04 stays unmet for `Shipped` | Unknown | Ask now (DO-02); design needs no change if the answer is "no" | Pieter Janssens, Ahmed Benali |
| Cost above EUR 1,500 | C-04 failed | Low now it is priced: base EUR 1,133, high EUR 1,458 (MIXED); the test gateway left on all month or an always-awake test database are the swings | Levers in LLD section 13; `/health` without a database query in `tst`; test gateway off outside rehearsals | Marc Dubois |
| Database copy does not fit the window | Cut-over slips a week | Medium | Two timed rehearsals; contingency (ADR-014) | Ahmed Benali |
| Whole-region loss | RTO 4 h not met | Low | Owner decision (DO-09); geo-restore as fallback | Ahmed Benali |
| Antwerp cannot accept a second tunnel or key-based SFTP | The exchange cannot run from Azure | Unknown | Ask now (DO-06, DO-01); fallback is a different transport, a new decision | Ahmed Benali |
| Four application changes land late | Order Desk cannot run end to end in `tst` | Medium | Hand-off list (plan section 8); stand-ins in the IaC | Ahmed Benali |
| Unknown consumers of the database (RO-05) | A broken integration at cut-over | Medium | Full assessment in r2; switch criteria (ADR-002) | Ahmed Benali |
| No web application firewall | Exposure of a public staff site | Low to medium | Entra assignment required, TLS 1.2, Conditional Access (OPEN). **OPEN DO-27: accept or fund a WAF / Front Door** (owner Ahmed Benali; **review date, proposed date-rule: decide before `azure-r2` approval**; until he decides, the risk is carried by assumption DA-12, not accepted). Cost note: a WAF is **not** in [cost-estimate](../migration/cost-estimate.md) (section 17: at least EUR 309 a month, BUD-11) | Ahmed Benali |
| One web instance | Restart loses drafts and interrupts users | Certain at some point | No deploys in business hours; ADR-009 | Lena Varga |
| Finance write path undecided | `NWFS01` cannot be switched off | Medium | Answer before r3 (DO-07) | Julien Moreau |

## 11. Assumptions (ES-03)

Each row is **ASSUMPTION:** something not stated in `knowledge-docs`. Platform facts that were checked on Microsoft Learn are marked verified; all others are platform knowledge not re-verified in this run.

| ID | **ASSUMPTION:** | Where | Owner who can confirm |
|---|---|---|---|
| DA-01 | A 15-minute interval counts as "up to date" for BR-04, which gives no figure | ADR-004 | Lena Varga |
| DA-02 | The exchange Functions can share the web app's plan without harming the web app (small load: about 200 short runs a day) | ADR-004 | Ahmed Benali |
| DA-03 | P1v3 (2 vCPU, 8 GB) is enough for the load that CS-06 shows as about 2.2 vCPU-equivalents at peak | ADR-001 | Ahmed Benali |
| DA-04 | Two database vCores are enough for 60 users and 14,000 lines a week | ADR-002 | Ahmed Benali |
| DA-05 | The database stays under 100 GB (prd) and 80 GB (tst) to June 2027 (linear growth, RA-14) | ADR-002 | Ahmed Benali |
| DA-06 | Geo-zone-redundant backup storage is available in France Central; the backup amount up to the database's maximum size is included (confirmed by the cost estimate, L-1), but geo-zone storage above it costs double per GB against zone-redundant (cost-estimate D12) | ADR-010 | Ahmed Benali |
| DA-07 | Monthly (12) and yearly (7 years) long-term backups plus the live audit table satisfy "recorded for 7 years" | ADR-010 | Lena Varga |
| DA-08 | Restore of 55 GB takes about 2.7 hours (ASM-309 stand-ins: 100 Mbit/s and 1.5 h allowance). **Not yet evidenced - to be measured by the rehearsal and the US-AZ-045 restore test.** No measurement supports calling it conservative, so the word is withdrawn; the "Yes" for the 4-hour RTO in the bad-change case stands only as an estimate | ADR-010 | Ahmed Benali |
| DA-09 | VpnGw1AZ (650 Mbps) is enough; non-zone VPN SKUs cannot be created since 1 November 2025 (**verified**, Microsoft Learn) | ADR-003 | Ahmed Benali |
| DA-10 | The tst VPN gateway is needed for about 25 % of the month in r2 and r3 | ADR-003 | Ahmed Benali, Marc Dubois |
| DA-11 | Hosts-file entries on two Lyon hosts are acceptable instead of a DNS Private Resolver | ADR-003 | Ahmed Benali |
| DA-12 | No web application firewall in r1; Entra assignment, TLS 1.2 and HTTPS only are the controls | ADR-001 | Ahmed Benali |
| DA-13 | The Application Insights connection string is not a secret | ADR-008 | Ahmed Benali |
| DA-14 | Log Analytics ingestion in GB a month (low / base / high): prd 5 / 10 / 30, tst 1 / 3 / 8; daily caps 2 GB and 0.5 GB | ADR-008 | Ahmed Benali |
| DA-15 | A timer set for 02:00 local fires at the next valid time on the spring-forward night | ADR-011 | Ahmed Benali |
| DA-16 | The database is called `NorthwindOrders` in both environments (exception to ES-23) | ADR-002 | Ahmed Benali |
| DA-17 | Role qualifiers go after the workload in names (`snet-nw-orderdesk-web-prd-frc`) | ADR-012 | Ahmed Benali |
| DA-18 | One subscription per environment if the tenant allows, else two resource groups in one | ADR-012 | Ahmed Benali |
| DA-19 | The Antwerp SFTP server supports renaming a `.part` file | LLD 7 | Pieter Janssens |
| DA-20 | When nothing is to be exported no file is written | LLD 7 | Pieter Janssens |
| DA-21 | New audit rows hold the lower-case UPN; old rows keep `NORTHWIND\name`; a mapping table joins them | ADR-007 | Lena Varga |
| DA-22 | Adding the table `dbo.ExchangeFile` (and `dbo.AuditIdentityMap`) is an accepted schema change | ADR-004, ADR-007 | Ahmed Benali |
| DA-23 | The Entra group names `sg-nw-orderdesk-staff`, `-staff-writers`, `-sql-admins`, `-operators`, `-breakglass` are proposals | ADR-007 | Ahmed Benali |
| DA-24 | The App Service authentication token store on local disk is fine with one instance | ADR-007 | Ahmed Benali |
| DA-25 | Staged exchange files are kept 7 years; blobs and containers soft-delete for 14 days | ADR-006, ADR-010 | Lena Varga, Julien Moreau |
| DA-26 | Every chosen SKU, zone and feature is available in France Central and within quota (not checked: no Azure access) | ADR-012 | Ahmed Benali |
| DA-27 | Azure SQL Database accepts the compatibility level found on `NWSQL01` (120); set by a post-deployment T-SQL step, not by Bicep | ADR-002 | Ahmed Benali |
| DA-28 | Outbound HTTPS to the internet is allowed from the web subnet (Entra, Application Insights) | LLD 5 | Ahmed Benali |
| DA-29 | Key Vault with a private endpoint can still be read by the deployment service through the trusted-services bypass | ADR-016 | Ahmed Benali |
| DA-30 | Functions .NET 10 isolated runs on a Windows dedicated plan with identity-based host storage (.NET 10 support **verified** on Microsoft Learn; the rest to confirm in `tst`) | ADR-004 | Ahmed Benali |
| DA-31 | The alert thresholds in LLD section 12 are stand-ins | LLD 12 | Ahmed Benali |
| DA-32 | The function host needs only the blob private endpoint for timer triggers | LLD 8, 10 | Ahmed Benali |
| DA-33 | A VPN gateway takes 30 to 45 minutes to create, so rehearsal windows start with gateway creation (review fix F-19; was inline in ADR-003) | ADR-003 | Ahmed Benali |
| DA-34 | Invoice storage of about 134 GB costs a few euros a month (review fix F-19; was inline in ADR-006; the cost estimate now prices blob storage at about EUR 3.15, line P14) | ADR-006 | Marc Dubois |
| DA-35 | Functions Flex Consumption (Linux) is "plausible and near-free" as an alternative hosting model; not verified (review fix F-19; ADR-004 option B) | ADR-004 | Ahmed Benali |
| DA-36 | Time-limited break-glass membership (`sg-nw-orderdesk-breakglass`) uses Privileged Identity Management (just-in-time, time-bound, approval); PIM licensing (Entra ID P2 or Governance) is not stated in `knowledge-docs` (closing pass R-06) | ADR-016, LLD 11 | Ahmed Benali |

From the plan and research and still valid: RA-01 to RA-14 (owner Ahmed Benali unless stated), ASM-301 to ASM-307, ASM-503, ASM-505, ASM-506, ASM-509, ASM-511, ASM-513 to ASM-518, the cut-over date and the 7-day hold (ASM-22, plan section 2).

## 12. OPEN items (ES-04)

Owners are stakeholders from `business-case.md` section 5. The design does not wait for any of them; the stand-in is named in the record.

| ID | **OPEN:** question | Owner | Related |
|---|---|---|---|
| DO-01 | Antwerp SFTP: host, user, key-based login, rename support, directories, retention of old files, who owns the contract | Ahmed Benali, Pieter Janssens | RO-02, RO-03, OPN-18 |
| DO-02 | How often can StockPilot write `shipments.csv` and read the orders file, without a StockPilot change? **This decides end-to-end freshness** | Pieter Janssens, Ahmed Benali | RO-09, PO-04 |
| DO-03 | What does "always up to date" mean in minutes for BR-04? | Lena Varga | RO-07 |
| DO-04 | Preserve the exchange behaviour as is, or fix the defects (ADR-005)? | Lena Varga, Ahmed Benali | RO-14, PO-05 |
| DO-05 | Should `Picking` mean "sent to StockPilot" (today) or "picking started"? | Pieter Janssens, Lena Varga | RO-08 |
| DO-06 | Lyon and Antwerp address ranges, firewall types, can Antwerp accept a second tunnel, is there a **test** SFTP folder? | Ahmed Benali (with Pieter Janssens) | OPN-507, PO-03 |
| DO-07 | How does the finance system keep writing invoices after `NWFS01` leaves? | Julien Moreau, Ahmed Benali | PO-02, RO-11, OPN-04 |
| DO-08 | Is the invoice folder year the order year or the invoice year? | Julien Moreau | RO-10, ASM-20 |
| DO-09 | Is a second EU region needed, or is the regional-loss risk accepted? | Ahmed Benali (cost: Marc Dubois) | OPN-503 |
| DO-10 | Which other systems and jobs use `NorthwindOrders` or live on `NWSQL01`? Does anything need a DNS resolver? | Ahmed Benali, Julien Moreau, Lena Varga | RO-01, RO-05, RO-15 |
| DO-11 | Entra tenant, app registration, groups, Conditional Access; is the change of audit "who" acceptable? | Ahmed Benali, Lena Varga | OPN-12, RO-12, PAIR-01 |
| DO-12 | Which team makes the four application changes and which build goes live (4.8 or `net10.0`)? | Ahmed Benali | OPN-02, OPN-12, OPN-506, PAIR-02, PAIR-03, PAIR-06, PAIR-07 |
| DO-13 | Values of the tags `owner` and `costCenter` | Ahmed Benali (`owner`), Marc Dubois (`costCenter`) | OPN-502 |
| DO-14 | Public host names and who manages the domain | Ahmed Benali | OPN-501 |
| DO-15 | Pipeline platform: GitHub Actions or Azure DevOps? | Ahmed Benali | US-AZ-024 |
| DO-16 | Cost verdict against C-04; which constraint may be relaxed if mixed or fail? | Marc Dubois (with Ahmed Benali) | OPN-303, US-AZ-022 |
| DO-17 | Management groups, policies and subscriptions in the tenant | Ahmed Benali | ADR-003, ADR-012 |
| DO-18 | Alert recipients and who is on call | Ahmed Benali | ADR-008 |
| DO-19 | NFR-01 measurement period; do planned maintenance windows count? | Ahmed Benali | OPN-302 |
| DO-20 | Which system sends order confirmations, and how will it reach Azure (out of r1)? | Ahmed Benali | OPN-16, OPN-04, BLK-14 |
| DO-21 | Quota and regional availability of the chosen SKUs in France Central | Ahmed Benali | DA-26 |
| DO-22 | Bandwidth from Lyon to Azure for the copy | Ahmed Benali | PO-01 |
| DO-23 | File encoding, quoting of `;`, naming with time, archive rules, repeated-file behaviour | Pieter Janssens | RO-03 |
| DO-24 | Cut-over date: the release files (ASM-22) say no later than Sunday 30 May 2027, fallbacks 13, 20, 27 June; the migration plan proposes **30 May** with fallbacks 6, 13, 20, 27 June (the earlier 6 June assumption is withdrawn). **Decision owner Marc Dubois.** OPEN risk: month-end Monday 31 May for Finance (owner Julien Moreau); if not acceptable, 6 June becomes the primary | Marc Dubois | ASM-22 |
| DO-25 | Are SQL Server licences with Software Assurance available for the Azure Hybrid Benefit, and what is the saving from stopping ESU? | Marc Dubois | OPN-15, US-AZ-023 |
| DO-26 | **Scope of the release files (review fix F-01).** Does the `azure-r2` and `azure-r3` release file adopt the content this design carries forward (data, exchange, cut-over, exit; see the Scope note in section 1)? Until decided it is proposed input, not an approved change to `azure-r1` | Lena Varga (with Ahmed Benali) | ES-31, ADR-014 |
| DO-27 | **Accept or fund a WAF / Front Door** for the public staff site (review fix F-13). A WAF is not in the cost estimate (BUD-11, at least EUR 309 a month). **Review date (proposed date-rule): decide before `azure-r2` approval** | Ahmed Benali | DA-12, ADR-001 |
| DO-28 | **BR-04 is a BA-02 requirement** (`business-case.md` section 4); the Azure design provides the exchange cadence only. End-to-end freshness also depends on the StockPilot write schedule (DO-02) and on the .NET track (cross-track, review fix F-16) | Lena Varga (with Pieter Janssens) | DO-02, DO-03, ADR-004 |
| DO-29 | **Downtime versus ASM-503.** The migration plan's planned downtime is 4 h 20 min (06:10 to 10:30; worst case 4 h 50 min to 11:00). ASM-503 allows 4 h for in-window steps. BR-13's 6-hour window is met. Revise ASM-503 to cover the measured time, or shorten steps after the rehearsals (review fix F-03; ADR-014) | Ahmed Benali (with Marc Dubois) | ASM-503, BR-13 |
| DO-30 | **Infrastructure items from the Bicep change record:** OPEN-F05 (residual Contributor risk, more Deny policies, Deployment Stacks), OPEN-F08 (exception to ES-22 for the plain declarations), OPEN-F09 (allowed-locations list of ten EU regions versus one named secondary), OPEN-F14 (approve the table-level SQL grants), OPEN-F20 (gate for `vpn.keyVaultResourceId` before `azure-r2`) | Ahmed Benali (F14 with the modernizer) | ADR-012, ADR-015, ADR-016, LLD 8.4, 11 |
| DO-31 | **Entra "assignment required" and its evidence** (review fix F-11): a tenant setting outside Bicep (ASM-517); set by hand and evidenced by a screenshot or CLI read-out | Ahmed Benali | ADR-007, LLD section 11 |

## 13. Traceability: requirement to design element

(source: ES-06, ES-02; stories are the `US-AZ-` ids of the release files)

| ID | Requirement (short) | Design element | LLD / ADR | Stories |
|---|---|---|---|---|
| BR-13 | Staff keep working; downtime in the Sunday window | Offline copy, rollback, exchange single owner | ADR-014; LLD 6, 7 | US-AZ-029 to US-AZ-033, US-AZ-062 |
| BR-04 | Status always up to date (**BA-02 requirement**; this track provides the exchange cadence only, DO-28) | Intraday exchange, defects fixed | ADR-004, ADR-005; LLD 7 | US-AZ-035 to US-AZ-039 |
| NFR-01 | 99.5 % Mon-Sat 06:00-20:00 CET | One instance, availability test, business-hours alerts | ADR-001, ADR-008; LLD 12 | US-AZ-010, US-AZ-020, US-AZ-056 |
| NFR-03 | Data stays in the EU | France Central, EU guard, EU backup region | ADR-010, ADR-012; LLD 2 | US-AZ-001, US-AZ-002 |
| NFR-05 | No secret in code or configuration | Entra-only, managed identities, Key Vault, OIDC | ADR-007, ADR-015, ADR-016; LLD 9, 10, 11 | US-AZ-013 to US-AZ-015, US-AZ-025 |
| NFR-06 | RPO 1 h, RTO 4 h | Zone-redundant DB, PITR, tested restore | ADR-010; LLD 14 | US-AZ-044, US-AZ-045, US-AZ-059 |
| NFR-08 | 7-year audit of order changes | Audit table, LTR, exchange audit rows, staged files | ADR-005, ADR-010; LLD 14 | US-AZ-046, US-AZ-058 |
| NFR-04 (Azure side) | Staff use Entra ID | App Service authentication | ADR-007 | US-AZ-016, US-AZ-017 |
| C-01 | Run in Azure before 30 June 2027 | Phased plan, fallback Sundays | ADR-014 | US-AZ-062 to US-AZ-066 |
| C-02 | Stop ESU on 2012 R2 / SQL 2014 | PaaS replaces both servers | ADR-001, ADR-002 | US-AZ-067, US-AZ-068 |
| C-03 | StockPilot stays on premises | Exchange over a dedicated Antwerp tunnel | ADR-003, ADR-004 | US-AZ-009, US-AZ-048 |
| C-04 | EUR 1,500 a month | Minimum sizes, levers, flagged lines | LLD 13 | US-AZ-021, US-AZ-022, US-AZ-060 |
| C-05 | One source of truth for orders | The same database serves the portal later; no second database | ADR-002 | (BA-02) |
| C-06 | Small team, no Kubernetes | PaaS only | ADR-001 | US-AZ-006, US-AZ-024 |
| SM-07 | Servers past end of support: 0 by 30 June 2027 | Both servers switched off after cut-over | ADR-014 | US-AZ-067 |
| ES-20 to ES-26 | Region, PaaS, IaC, naming, tags, private endpoints, diagnostics | Whole resource table | LLD 2, 8, 12 | US-AZ-001 to US-AZ-007 |
| ES-38 | Diagrams with the `diagrams` library | `high-level-design.py`, `low-level-design.py`, `low-level-design-exchange.py` | [README](README.md) | - |

Not covered by this stage (out of scope, other tracks): BR-01 to BR-03, BR-05 to BR-12, BR-14 to BR-19, NFR-02 (measured by the .NET track), NFR-07, NFR-09, SM-01 to SM-06.

## 14. Steps and success criteria (one recommended approach)

| Step | Release | Outcome | Success criterion |
|---|---|---|---|
| 1 Review the design and the OPEN items | r1 | Ahmed Benali signs ADR-001, 002, 012; questions DO-01, DO-02, DO-06 asked | Records move from Proposed to Accepted by the owners |
| 2 Price the resource table | r1 | Cost estimate (D5), done 2026-12-01 | Verdict against EUR 1,350 and EUR 1,500 (ASM-302): base EUR 1,133 PASS, low 1,024 PASS, high 1,458 MIXED ([cost-estimate](../migration/cost-estimate.md)) |
| 3 Write the Bicep for `tst` and a validated `prd` entry point | r1 | `infra/azure/orderdesk/...` | `az bicep build` passes; no secret in code (US-AZ-015) |
| 4 Prove data and exchange in `tst` | r2 | Two timed copies on a temporarily `prd`-sized `tst` database, rollback drill with the carry-back script, restore test, golden-file tests | **Slowest rehearsal copy x 1.5 <= 150 min (slowest copy <= 100 min)**; restore meets RPO 1 h and RTO 4 h (US-AZ-033, US-AZ-045) |
| 5 Build `prd` and rehearse the cut-over | r3 | `prd` resources; runbook rehearsed twice | Rehearsals pass (US-AZ-061) |
| 6 Cut over in the Sunday window | r3 | Order Desk live on Azure on Sunday 30 May 2027 (date: Marc Dubois, DO-24); a visible Azure restore point exists before the 11:00 point of no return | Live inside 06:00-12:00 CET (BR-13); first Monday 02:00 export is empty by design, first real export Tuesday 1 June (US-AZ-063) |
| 7 Exit | r3 | Lyon tunnel removed, servers off | SM-07 is 0 by 30 June 2027 (US-AZ-066 to US-AZ-068) |
| 8 Switch the exchange to intraday | after DO-02 and DO-03 are answered | Every 15 minutes | Shipped status appears within 15 minutes of StockPilot's file (BR-04) |

## 15. Architecturally significant decisions (for the ADR Creator)

Landing-zone opt-out (no hub) with rationale, no secondary region, no web application firewall (open decision DO-27), exchange behaviour change, shared web and exchange plan, resource-group policy guardrails with Contributor for the deploy identity. All are already records in [decisions/](decisions/README.md).
