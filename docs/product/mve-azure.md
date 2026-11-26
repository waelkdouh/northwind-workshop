<!-- markdownlint-disable-file -->
# MVE-AZ-01: Can Order Desk run on Azure within the cost target and still meet the platform requirements?

Minimum Viable Experiment (MVE) for business area BA-01, Platform and data-centre exit. Track: `track-azure`. (source: BA-01, ES-30)

## 1. Document control

| Field | Value |
|---|---|
| Title | MVE-AZ-01, Azure cost and requirements feasibility (source: backlog.md section 3.1) |
| Experiment ID | `MVE-AZ-01` (source: backlog.md section 3.1) |
| Track label | `track-azure`. An MVE is not a backlog item and carries no release tag. (source: ES-30, backlog.md section 3.3) |
| Version | 0.1 draft (source: document metadata) |
| Date | 2026-11-25 (source: document metadata) |
| Revision history | 0.1 draft, 2026-11-25: First draft checked for IDs, consistency, acronyms and tables. 0.1 draft, 2026-11-25: Added a restore-time estimate against the 4-hour RTO (M9) and a restore-point check against the 1-hour RPO (M10) to the PASS rule (ASM-309, ASM-310, OPN-306). 0.1 draft, 2026-11-25: Aligned assumption and open-decision wording with the README master register. 0.1 draft, 2026-11-25: Corrected recovery-point wording and sources after independent review. (source: document metadata) |
| Owner | Lena Varga, Head of Customer Operations and product owner (the document author is the dispatched Experiment Designer agent). (source: business-case.md header, section 5) |
| Experiment owner and runner | Ahmed Benali, information technology (IT) Manager. **ASSUMPTION (ASM-304):** see section 8. |
| Status of this document | Draft for review — not approved. Business case status: Approved for discovery. Not yet approved for build. (source: backlog.md section 1) |
| Status of the experiment | Designed — not executed. No result is claimed. (source: ES-27) |
| Scope | BA-01 only. The .NET experiment is in [mve-dotnet.md](mve-dotnet.md). (source: BA-01, product-requirements.md section 4.1) |
| Reference codes | `ASM-` assumption and `OPN-` open item (tables in the appendices); `G-` gap in the intake review; `X-` conflict found in research; `EP-AZ-` epic (see the Azure backlog); `ES-` engineering standard; `CS-` current-state fact; `C-` constraint; `BR-` business requirement; `NFR-` non-functional requirement (NFR), a quality target such as availability; `BA-` business area; `M1` to `M10` measures (section 7.1); `R-` risk (section 11). Code evidence is cited by file path and published Azure facts by Microsoft Learn link. (source: ES-02, ES-03, ES-04) |
| Sources read | `knowledge-docs/business-case.md`, `knowledge-docs/current-state.md`, `knowledge-docs/engineering-standards.md`, `database/001-schema.sql`, `database/003-stockpilot-exchange.sql`, the `src/` tree (read for facts only), the research artifact and the intake review. (source: ES-02, ES-03) |

## 2. Business area and sources

**What this is, in plain words.** Northwind must move Order Desk into Microsoft Azure before the data-centre lease ends on 30 June 2027. The business also set a ceiling of EUR 1,500 per month for running it there. This experiment checks, on paper and on a laptop, whether both can be true at once. It deploys nothing. (source: C-01, C-04, ES-27)

| Item | What it says | Source |
|---|---|---|
| BA-01 | Run Order Desk and its database in Azure before the lease ends, keep the StockPilot exchange working, meet the availability, recovery and cost targets. Track: Azure. | business-case.md section 4 |
| C-01 | The lease ends on 30 June 2027. Order Desk must run in Azure before that date. | business-case.md 3.3 |
| C-02 | The web server runs Windows Server 2012 R2 and the database SQL Server 2014. Both are past end of support. Northwind pays for Extended Security Updates (ESU) and wants to stop. | business-case.md 3.3 |
| C-03 | StockPilot, the warehouse system in Antwerp, stays on premises until at least 2028. | business-case.md 3.3 |
| C-04 | Target run cost of the Azure platform (Order Desk and portal, production and one test environment) is at most EUR 1,500 per month. | business-case.md 3.3 |
| C-06 | The IT team has 6 people. It knows .NET and SQL Server well and has limited experience with containers and Kubernetes. | business-case.md 3.3 |
| NFR-01 | Availability of 99.5 % during business hours, Monday to Saturday 06:00–20:00 CET (Central European Time). | business-case.md 3.2 |
| NFR-03 | Customer data and order data stay in the European Union (EU). | business-case.md 3.2 |
| NFR-06 | Recovery point objective (RPO) of 1 hour and recovery time objective (RTO) of 4 hours for order data. | business-case.md 3.2 |
| ES-20 | Primary region France Central. Any secondary region must also be in the European Union. | engineering-standards.md section 4 |
| ES-21 | Prefer platform services (PaaS, platform as a service) that a small .NET team can operate. No Kubernetes. | engineering-standards.md section 4 |
| ES-22 to ES-24 | Infrastructure as code (IaC) in Bicep, using Azure Verified Modules (AVM) where one exists; names and tags follow fixed patterns; environments are `tst` and `prd` only. | engineering-standards.md section 4 |
| ES-25 | Data services (database, storage, Key Vault) are reached through private endpoints. Applications use managed identities, never passwords. | engineering-standards.md section 4 |
| ES-26 | Diagnostics from every resource go to one Log Analytics workspace per environment. Applications use Application Insights. | engineering-standards.md section 4 |
| ES-27 | Nothing is deployed from this workshop. IaC is validated locally (for example `az bicep build`) and reviewed, not applied. | engineering-standards.md section 4 |
| CS-07, CS-08 | Database `NorthwindOrders`: 48 gigabytes (GB), growing about 1 GB per month; nightly full backup, log backup every 15 minutes, kept 35 days. Invoice share: about 120 GB, growing about 2 GB per month. | current-state.md section 2 |
| CS-21, CS-23 | Planned maintenance window: Sunday 06:00–12:00 CET. Last disaster-recovery (DR) test: never. | current-state.md section 5 |
| G-07 | Intake finding: the availability, recovery, private-endpoint and observability targets pull against EUR 1,500 per month. It is recorded as an unvalidated assumption and as the Azure MVE candidate. | intake review G-07 |

(source: as listed in each row)

## 3. Why this is the riskiest assumption

### 3.1 The assumption

**ASSUMPTION (ASM-07):** the availability/recovery/private-endpoint/observability set is affordable within C-04 (unvalidated; MVE-AZ-01). (source: ASM-07, G-07, C-04)

### 3.2 Why it ranks first: what breaks if it is false

* **Six requirements compete for one budget.** C-04 limits the spend. NFR-01 (99.5 %), NFR-06 (1 hour RPO, 4 hours RTO), ES-25 (private endpoints), ES-26 (Log Analytics and Application Insights per environment), two environments (C-04, ES-23) and the link to Antwerp (CS-09, C-03) each add cost. Nothing in the sources shows they fit together. (source: C-04, NFR-01, NFR-06, ES-23, ES-25, ES-26, CS-09, C-03, X-03)
* **The cheap ways out are closed.** ES-21 and C-06 rule out Kubernetes. ES-23 allows only `tst` and `prd`, so there is no cheaper extra environment to drop. ES-20 and NFR-03 keep every region in the European Union. (source: ES-21, C-06, ES-23, ES-20, NFR-03)
* **The date leaves no time to find out late.** The lease ends on 30 June 2027 and the cutover target is the Sunday window of 30 May 2027, with 13, 20 and 27 June as fallbacks. If the cost problem is found after `azure-r2` has moved data, there is no slack to re-plan. (source: C-01, ASM-22, backlog.md section 6)
* **Recovery has never been proven.** The last DR test was never; backups were restored by hand twice in five years. NFR-06 cannot be assumed from today's practice. (source: CS-23, NFR-06)
* **Money is the sponsor's concern.** Marc Dubois, the sponsor, wants to exit the data centre on time and within budget. (source: business-case.md section 5, C-01, C-04)
* **The first release locks in choices.** `azure-r1` builds the landing zone, hosting and the test environment. Those choices set the shape and the price of everything after. (source: backlog.md section 6, EP-AZ-01, EP-AZ-03)
* **A fail is cheap to learn and dear to learn late.** If the assumption is false, one of three things must give: the EUR 1,500 target (C-04), a requirement (NFR-01, NFR-06), or a standard (ES-25, ES-26). That is a decision for the sponsor and the IT Manager, and it is better taken before the build. (source: C-04, NFR-01, NFR-06, ES-25, ES-26, business-case.md section 5)

A yearly ceiling of EUR 18,000 is the monthly target multiplied by 12 (derived). (source: C-04)

### 3.3 Why the alternates rank lower

| Alternate | What it asks | Why it ranks lower | Source |
|---|---|---|---|
| Cutover window (G-08) | Does the move of the 48 GB database (and perhaps the 120 GB invoice share) fit the Sunday 06:00–12:00 CET window? | A late finding costs one window, not the design. Three fallback Sundays exist. It can be rehearsed in `azure-r2`, where the database migration is planned. A simple calculation (appendix A) already shows the data volume needs only a modest sustained transfer rate. | G-08, CS-21, CS-07, CS-08, ASM-08, ASM-22, backlog.md section 6 |
| StockPilot exchange portability (X-08) | Can the nightly exchange script run on Azure? | The answer is already known: `xp_cmdshell` and file-share access are not supported on Azure SQL Managed Instance ([Microsoft Learn, T-SQL differences between SQL Server and Azure SQL Managed Instance](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/transact-sql-tsql-differences-sql-server?view=azuresql), retrieved 2026-11-25). So it is a design task, not an experiment. It is folded into this MVE as a pass condition (section 7). | X-08, `database/003-stockpilot-exchange.sql`, C-03, BR-13 |
| Time handling (X-09) | Do local-time and Coordinated Universal Time (UTC) mixes change price validity after the move? | A code-level fix owned by both tracks, found by reading the code, not a feasibility risk for the budget. | X-09, `src/Northwind.OrderDesk.Core/Services/OrderService.cs`, `database/003-stockpilot-exchange.sql`, CS-20 |

(source: as listed in each row)

## 4. Hypothesis

### 4.1 Falsifiable statement

> **Order Desk production plus one test environment can run on Azure platform services in France Central for at most EUR 1,500 per month while meeting NFR-01, NFR-06, private endpoints (ES-25), Log Analytics and Application Insights (ES-26), and StockPilot and invoice access (C-03, CS-08).** (source: C-04, NFR-01, NFR-06, ES-20, ES-25, ES-26, C-03, CS-08)

In the coaching format:

* **We believe** the full set above fits in the EUR 1,500 monthly target. (source: C-04, ASM-07)
* **We will test this by** building a priced bill of materials, mapping the requirements to published service features, estimating the restore time of the order database against the RTO and checking the backup frequency against the RPO (desk calculation), compiling a minimal Bicep skeleton locally, and reviewing the StockPilot exchange script on paper. Nothing is deployed. (source: ES-27, `database/003-stockpilot-exchange.sql`, Microsoft Learn T-SQL differences page retrieved 2026-11-25)
* **We will know we are right when** the modelled total is at most EUR 1,350 (an `ASSUMPTION`, ASM-302), every item is priced and mapped, the restore-time estimate is at most 3 hours and the restore-point interval at most 30 minutes (M9, M10; ASM-310), the skeleton compiles, and a contract-preserving StockPilot path exists. **We will know we are wrong when** the total is above EUR 1,500, a requirement cannot be mapped, the restore-time estimate is above 4 hours or the restore-point interval above 1 hour, or no contract-preserving path exists. (source: ASM-302, ASM-310, NFR-06, C-04, ES-27)

### 4.2 The five components

| Component | Content | Source |
|---|---|---|
| What | A monthly run cost at or under the target with every named requirement met on paper. | C-04, NFR-01, NFR-06 |
| Who or what is tested | Order Desk (production and one test environment) with the portal's load counted, because C-04 covers both and cost is tracked under `track-azure`. | C-04, ASM-06, ASM-10 |
| Which variable | Total monthly price of the Azure services that carry the requirements. | C-04, ES-21 to ES-26 |
| How much | At most EUR 1,350 for a pass, at most EUR 1,500 for anything other than a fail. Restore-time estimate at most 3 hours for a pass and at most 4 hours otherwise; restore-point interval at most 30 minutes for a pass and at most 60 minutes otherwise. | ASM-302, ASM-310, C-04, NFR-06 |
| Why | To decide, before the build, whether `azure-r1` can start as planned, so the lease date (C-01) is not put at risk by a late cost finding. | C-01, backlog.md section 6 |

(source: as listed in each row)

## 5. Vetting and red flags

### 5.1 Vetting

| Vetting question | Finding | Source |
|---|---|---|
| Does the MVE make business sense? | Yes. The sponsor (Marc Dubois) is named in the business case. The lease date is hard. The cost target is a stated constraint. | C-01, C-04, business-case.md section 5 |
| Is the problem statement crisp? | Yes. One sentence: can Order Desk run on Azure within C-04 while meeting the listed requirements. It tests one thing: affordability. The other requirements are conditions of that test, not separate tests. | C-04, G-07 |
| Responsible artificial intelligence (AI) | Not applicable in the usual sense: no model, no personal data and no decision about people is used. The experiment uses no customer data. The one relevant principle is privacy and data location: every region considered stays in the European Union. | NFR-03, ES-20 |
| Are the next steps clear? | Yes. Go, adjust or stop for `azure-r1` approval (section 9), with an iteration path for a mixed result (section 9.3). | backlog.md section 6, ASM-302 |
| Can the customer act on the result? | Open risk: the IT team has 6 people. The effort is small (ASM-304), but the team's capacity next to its other work is not stated. | C-06, ASM-304 |

(source: as listed in each row)

### 5.2 Red-flag check

| Red flag | Verdict | Reason | Source |
|---|---|---|---|
| Demo or prototype | Clear | The Bicep skeleton is a compile check kept outside the repository. It is not the infrastructure code that `azure-r1` will deliver in `infra/`. | ES-10, ES-22, ES-27 |
| Skipping ahead | Clear | Sizing and the platform choice are inputs and candidates, not decisions. The platform decision records are later story outputs. | ASM-21, ASM-305, ES-27 |
| Solved problem | Partly. | The StockPilot incompatibility is already known (Microsoft Learn, retrieved 2026-11-25), so it is a pass condition, not a test. The cost fit is not solved by any source. | Microsoft Learn T-SQL differences page, `database/003-stockpilot-exchange.sql`, ASM-07 |
| Mini-MVP (minimum viable product, MVP) | Clear | Nothing is built or run. | ES-27 |
| Low commitment or impact | Clear | The lease date and the sponsor give high impact. | C-01, business-case.md section 5 |
| Customer lacks follow-through capacity | Watch | Six-person team, capacity unstated. | C-06, ASM-304 |
| No next steps | Clear | Section 9. | backlog.md section 6 |
| No end users | Watch | The direct users are the IT team and the sponsor. The end beneficiaries are the 38 Order Desk staff and about 45 other internal users who keep working through the move. | CS-03, BR-13 |
| Production code expectations | Clear | Section 6 says the skeleton is disposable. | ES-27 |
| Show without teach | Mitigated | The Northwind IT team runs the steps itself, so it learns to price and write Bicep. Advisers help but do not drive. | C-06, ASM-304 |

(source: as listed in each row)

## 6. Method

**Rule: nothing is deployed and no Azure resource is created (ES-27).** Every step is a desk or local step. (source: ES-27)

### 6.1 Steps

1. **Fix the inputs.** Write down, before any price is read, the volume inputs, the scenarios and the thresholds in section 7. This stops the result shaping the pass line. (source: ASM-302, ASM-306, MVE practice: set success criteria before seeing results)
   * Database: 48 GB, growing about 1 GB per month. (source: CS-07)
   * Invoice share: about 120 GB, growing about 2 GB per month. (source: CS-08)
   * Users: 38 Order Desk staff, about 45 other internal users, about 60 concurrent at peak (Monday 08:00–11:00). (source: CS-03)
   * Portal load: the provisional model of about 175 concurrent users. **ASSUMPTION (ASM-10).** (source: ASM-10, OPN-08)
   * Log Analytics ingest: three volumes (low, base, high) stated by the runner. **ASSUMPTION (ASM-301).** (source: ASM-301, ES-26)
   * Restore inputs: the order database size today (48 GB) and in 12 months (60 GB, derived: 48 + 12 × 1); the sustained restore throughput in megabits per second and the fixed allowance in hours, both stated by the runner. **ASSUMPTION (ASM-309):** stand-in values of 100 megabits per second and 1.5 hours, owner Ahmed Benali. (source: CS-07, ASM-309, NFR-06)
2. **Build the priced bill of materials** (table in 6.2) for `prd` and `tst`, from the public Azure price list or the Azure pricing calculator, in euros, with the retrieval date recorded. **ASSUMPTION (ASM-303):** price basis. (source: ASM-303, C-04)
3. **Map NFR-01 and NFR-06 to features.** For each requirement, name the published service availability figure (service level agreement, SLA) and backup or recovery feature used, with its source page and retrieval date (6.3). (source: NFR-01, NFR-06)
4. **Estimate the restore time and check the recovery point (desk calculation, M9 and M10).** Nothing is restored and nothing is run.
   * Restore time (M9): estimate = size in GB × 8,000 ÷ throughput in megabits per second ÷ 3,600, plus the fixed allowance in hours (derived; decimal units, 1 GB = 8,000 megabits). Work it for 48 GB and for 60 GB; the verdict reads the 60 GB figure. The allowance covers detection, the decision, replay of the log chain, the switch of the connection and an application check. Compare with the 4-hour RTO (NFR-06). (source: NFR-06, CS-07, ASM-309, ASM-310)
   * Throughput source: no Microsoft Learn page states a restore throughput. The Learn page on [recovery time](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/recovery-using-backups?view=azuresql) (Azure SQL Managed Instance, section "Recovery time"; read in full, retrieved 2026-11-25) lists the factors and says: "Most database restores finish in less than 12 hours." It also says that a large or very active database "might take several hours". It does not call the figure a guarantee or an SLA. The Azure SQL Database page on [restoring from a backup](https://learn.microsoft.com/en-us/azure/azure-sql/database/recovery-using-backups?view=azuresql-db) (retrieved 2026-11-25) gives no restore-time figure and refers to the RTO and RPO table in the business continuity page. That bound is above the 4-hour RTO, so it cannot support a PASS. The throughput is therefore the labelled **ASSUMPTION (ASM-309)** owned by Ahmed Benali. If the runner finds a published figure, it replaces the stand-in with its URL and retrieval date. (source: ASM-309, NFR-06)
   * Worked illustration with the stand-in inputs, not a result: at 100 megabits per second, 60 GB takes 1.33 hours (derived), and 2.83 hours with the 1.5-hour allowance (derived); 48 GB takes 1.07 hours, 2.57 hours with the allowance (derived). The throughput below which the 60 GB estimate passes 4 hours is about 53 megabits per second, and below which it passes 3 hours is about 89 megabits per second (derived). (source: ASM-309, ASM-310)
   * Recovery point (M10): state the interval between restore points that the proposed design provides (log-backup frequency or the published recovery point of the replication feature) and compare it with the 1-hour RPO (NFR-06). Today's log backups run every 15 minutes (CS-07). The [Learn page on automated backups](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/automated-backups-overview?view=azuresql) (retrieved 2026-11-25) gives transaction log backups about every 10 minutes and an RPO of about 10 minutes for Azure SQL Managed Instance. For the region-loss path (geo-restore), what Microsoft Learn says, read in full and retrieved 2026-11-25: (a) Azure SQL Managed Instance, [recovery page](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/recovery-using-backups?view=azuresql), section "Geo-restore": "the restored database can be up to one hour behind the original database", and "Recovery point objective (RPO) is up to 1 hour"; the [business continuity page](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/business-continuity-high-availability-disaster-recover-hadr-overview?view=azuresql-mi) shows geo-restore as RTO 12 hours, RPO 1 hour. Neither page calls the figure an SLA; the enterprise-class SLA on those pages covers availability, not geo-restore. (b) Azure SQL Database, [recovery page](https://learn.microsoft.com/en-us/azure/azure-sql/database/recovery-using-backups?view=azuresql-db), section "Geo-restore": "Typically, the replication latency for GRS is in the range of minutes, but it is not guaranteed to be within a specific time frame. It can take considerable time, depending on the size of each database." The [business continuity page](https://learn.microsoft.com/en-us/azure/azure-sql/database/business-continuity-high-availability-disaster-recover-hadr-overview?view=azuresql-db) gives geo-restore an RPO of "Typically minutes or hours, dependent on size of database backup". For Azure SQL Database there is therefore no fixed published recovery point. The target is not chosen (ASM-21), so M10 reads the page for the chosen target. (source: CS-07, NFR-06, ASM-21, ASM-310)
5. **Write a minimal Bicep skeleton** in a scratch folder outside the repository: one entry file per environment and a `.bicepparam` file, as ES-22 sets out, with the ES-23 names and ES-24 tags, one Log Analytics workspace per environment (ES-26), private endpoints for each data service (ES-25) and a managed identity. Then compile it with `az bicep build` (and `az bicep build-params` for the parameter files). A successful build proves the syntax and types, not that the design can be deployed. (source: ES-22, ES-23, ES-24, ES-25, ES-26, ES-27, ASM-307)
6. **Review the StockPilot exchange on paper** against the fact that `xp_cmdshell` and file-share access are not supported on Azure SQL Managed Instance (6.4). (source: `database/003-stockpilot-exchange.sql`, [Microsoft Learn T-SQL differences page](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/transact-sql-tsql-differences-sql-server?view=azuresql), C-03)
7. **Record the outcome** in the result record (section 10) using the thresholds as written. (source: ASM-302, ASM-310)

### 6.2 Bill of materials template

Candidate service categories only. **ASSUMPTION (ASM-305):** the categories below are a candidate set, not a platform decision. The choice between Azure SQL Database and Azure SQL Managed Instance is left to a decision record. (source: ASM-305, ASM-21, ES-21)

**No price is entered here.** No price is stated in the knowledge documents. The runner fills the price column from the public price list on the run date. (source: ES-03, ASM-303)

| Line | Component (candidate) | Why it is in the model | Source | `prd` | `tst` | Price input (runner fills) |
|---|---|---|---|---|---|---|
| 1 | Web application hosting. Price two variants: the existing .NET Framework 4.8 build (needs Windows hosting) and the modernised `net10.0` build. | Replaces `NWWEB01` (4 virtual central processing units (vCPU), 16 GB, average CPU 18 %, peak 55 %). The build `azure-r1` hosts is open (OPN-02, OPN-12). | CS-06, CS-03, ES-21, OPN-02, OPN-12 | yes | yes | To fill |
| 2 | Relational database service | Replaces `NWSQL01` (8 vCPU, 32 GB; 48 GB data). | CS-07, ASM-21 | yes | yes | To fill |
| 3 | Backup and point-in-time recovery storage | RPO of 1 hour and RTO of 4 hours. Today: log backups every 15 minutes, kept 35 days. | NFR-06, CS-07 | yes | yes (smaller) | To fill |
| 4 | Secondary-region copy of the data (scenario B only) | Region-loss recovery. A secondary region must be in the EU. | NFR-06, ES-20, NFR-03 | scenario B | no | To fill |
| 5 | Long-term retention for the audit table | `OrderAudit` is "kept for 7 years (NFR-08)". The table is inside the database. | NFR-08, `database/001-schema.sql` | yes | no | To fill |
| 6 | Invoice storage, 120 GB plus 2 GB per month, and the option of reading over the link instead | The share holds finance-written invoice files in portable document format (PDF). Moving versus reading over VPN (virtual private network) is open (OPN-04). Price both. | CS-08, CS-11, OPN-04 | yes | yes (small) | To fill |
| 7 | Private endpoints, one per data service per environment (database, storage, Key Vault) | Data services are reached only through private endpoints. | ES-25 | count | count | To fill |
| 8 | Key Vault and managed identities | No secret in code or configuration; managed identities, never passwords. | ES-25, NFR-05 | yes | yes | To fill |
| 9 | Hybrid connectivity to Lyon and Antwerp | StockPilot stays on premises; there is no Azure presence yet. | C-03, CS-09, CS-27 | yes | yes | To fill |
| 10 | StockPilot exchange host and the SFTP (Secure File Transfer Protocol) path to Antwerp | The nightly exchange cannot stay in the database host (6.4). Who hosts the Antwerp-side sync is open (OPN-18). | CS-10, `database/003-stockpilot-exchange.sql`, OPN-18 | yes | yes | To fill |
| 11 | Log Analytics workspace, one per environment, at the three ingest volumes | Diagnostics from every resource. | ES-26, ASM-301 | yes | yes | To fill |
| 12 | Application Insights, one per environment | Applications use Application Insights. | ES-26 | yes | yes | To fill |
| 13 | Availability alerts and checks | Monitoring today is ping checks and a weekly look at the Event Log; NFR-01 needs more. | CS-22, NFR-01 | yes | yes | To fill |
| 14 | Outbound mail path | Confirmations go through the relay `smtp.northwind.local`; its reach from Azure is open. Priced only if a new service is chosen. | CS-12, OPN-04 | if new | if new | To fill |
| 15 | Data transfer out of Azure | Network charges. | ES-21 | yes | yes | To fill |

(source: as listed in each row)

**Scenarios.** **ASSUMPTION (ASM-306):** scenario A is single region with in-region backup and recovery. Scenario B adds the secondary-region copy (line 4). The **base case** is the cheapest scenario that the runner can map to every requirement in 6.3. It uses the higher-priced hosting variant in line 1 and the base ingest volume in line 11. Low and high ingest volumes are reported as sensitivity and do not change the verdict. (source: ASM-306, ASM-301, OPN-02, OPN-12)

**Out of the model:** one-off migration costs, build and deployment tooling, support plans, VAT, any saving from stopping the ESU payments, and the ESU payments themselves. C-04 is a run-cost target. The saving against today's cost is a separate question (OPN-15). (source: C-04, C-02, OPN-15, ASM-303)

### 6.3 Requirement mapping template

| Requirement | Target | What the runner records | Limit of a desk test | Source |
|---|---|---|---|---|
| NFR-01 | 99.5 % during Monday to Saturday 06:00–20:00 CET | Each service in the request path, its published SLA, the combined figure (derived by the runner), and any feature (such as zone redundancy) that the cost model includes. | A published SLA is a promise, not a measured result. The measurement period is not stated (OPN-302). Business hours are 14 hours on six days, 84 hours per week (derived); 0.5 % of that is about 25 minutes per week (derived) if measured weekly. The Sunday window (CS-21) falls outside the business hours. | NFR-01, CS-21, OPN-302 |
| NFR-06 RPO | 1 hour | The backup or replication feature, its published recovery point, the retention setting in the model, and the restore-point interval checked in M10 (6.1 step 4). | Published figure and a desk comparison, not a test. | NFR-06, CS-07, ASM-310 |
| NFR-06 RTO | 4 hours | The restore method for 48 GB (and growth to 60 GB), the restore-time estimate in M9 with its stated throughput source (6.1 step 4), and the region-loss method in scenario B. | A desk estimate on an assumed throughput (ASM-309); a restore has never been timed (CS-23). The real timing belongs to the restore test planned in `azure-r2`. | NFR-06, CS-23, ASM-309, ASM-310, backlog.md section 6 |
| NFR-03 | EU only | Every region used by every line. | None. | NFR-03, ES-20 |
| ES-25 | Private endpoints | Count of endpoints per environment, each priced. | None. | ES-25 |
| ES-26 | One workspace per environment, Application Insights | Both items in the model, ingest volume stated. | The volume is an assumption (ASM-301). | ES-26, ASM-301 |
| C-03, CS-08 | StockPilot and invoice access | Lines 6, 9 and 10 priced. | Reachability is not tested. | C-03, CS-08, OPN-04 |

(source: as listed in each row)

### 6.4 Desk review of the StockPilot exchange

What the script does today (source: `database/003-stockpilot-exchange.sql`, CS-10):

* A SQL Server Agent job runs at 02:00 on `NWSQL01`. (source: CS-10, `database/003-stockpilot-exchange.sql`)
* The export procedure `usp_ExportConfirmedOrdersForStockPilot` runs `bcp` through `xp_cmdshell` and writes `D:\Exchange\StockPilot\out\orders_<yyyymmdd>.csv` (a comma-separated values (CSV) style text file; this one uses `;` as separator). It selects confirmed orders (Status = 1) not yet exported. Columns: `OrderNumber`, `LineNumber`, `Sku`, `Quantity`, `DeliveryAddress`. The delimiter is `;`. (source: `database/003-stockpilot-exchange.sql`, CS-10)
* The import procedure `usp_ImportShipmentsFromStockPilot` reads `D:\Exchange\StockPilot\in\shipments.csv` with `BULK INSERT`. The delimiter is `;`; the first row (header) is skipped. Columns: `OrderNumber`, `ShippedAt`, `Carrier`. (source: `database/003-stockpilot-exchange.sql`, CS-10)
* A Windows scheduled task on `NWSQL01` syncs the folder to the Antwerp SFTP server. (source: script header)

What the desk review must answer:

1. **Which statements cannot move?** `xp_cmdshell`, server-local `D:\` paths, the Windows scheduled task and a trusted connection to the same server cannot run on Azure SQL Managed Instance. `BULK INSERT` there reads from Azure Blob storage, not from folders. (source: Microsoft Learn T-SQL differences page, retrieved 2026-11-25; `database/003-stockpilot-exchange.sql`)
2. **Is there a path that keeps the file contract?** The contract is: file names, `;` delimiter, columns and their order, the header row on import, once a day at 02:00. StockPilot must not change. (source: C-03, business-case.md section 6, `database/003-stockpilot-exchange.sql`)
   * Candidate paths for the runner to assess, not decisions: (a) move the file work out of the database into a small scheduled job on a platform service, which queries the database and writes the CSV; (b) a managed-instance job step that exports to blob storage, with a transfer to the Antwerp SFTP server. A last-resort virtual machine with SQL Server would conflict with ES-21 and must be priced and flagged as such. (source: ASM-305, ES-21, Microsoft Learn T-SQL differences page)
   * The Antwerp-side SFTP and sync host after `NWSQL01` goes away is open. (source: OPN-18)
3. **Is "02:00" a local time?** The script uses the server's local time (`GETDATE()`), the time zone is not written down, and Azure hosts commonly default to UTC (platform knowledge, not verified from the sources). The code also mixes local and UTC time (`src/Northwind.OrderDesk.Core/Services/OrderService.cs`, `database/003-stockpilot-exchange.sql`). **ASSUMPTION (ASM-308):** 02:00 means Central European local time. (source: CS-10, ASM-308)
4. **What stays out of scope here?** The audit gaps in the two procedures (no audit row on export; an unfiltered audit insert on import) are Order Desk SQL, not StockPilot. They are noted, not fixed. (source: `database/003-stockpilot-exchange.sql`, OPN-14, C-03)

(source: as listed above)

## 7. Measures and thresholds

All thresholds are fixed here, before any price is read. (source: ASM-302)

### 7.1 Measures

| ID | Measure | How it is read | Source |
|---|---|---|---|
| M1 | Modelled monthly total for `prd` plus `tst`, base case, in EUR | Sum of the bill of materials (6.2) | C-04, ASM-306 |
| M2 | Share of ES-25 items priced | Priced endpoints / listed endpoints | ES-25 |
| M3 | Share of ES-26 items priced | Priced items / listed items (two workspaces, two Application Insights resources) | ES-26 |
| M4 | NFR-01 mapped to a named feature with a source | Yes or no, with the page and retrieval date | NFR-01 |
| M5 | NFR-06 (RPO and RTO) mapped to named features with a source | Yes or no for each, with the page and retrieval date. A documentary check only; it is not enough for a PASS on its own (see M9 and M10). | NFR-06 |
| M6 | Bicep build errors | Count from `az bicep build` | ES-22, ES-27 |
| M7 | StockPilot path that keeps the file contract | Documented or not | C-03, `database/003-stockpilot-exchange.sql`, Microsoft Learn T-SQL differences page |
| M8 | Sensitivity: total at low and high ingest, and at the lower-priced hosting variant | Reported, not judged | ASM-301, ASM-306 |
| M9 | Restore-time estimate for the order database against the 4-hour RTO | Hours at 60 GB: size × 8,000 ÷ throughput (megabits per second) ÷ 3,600 + allowance (6.1 step 4). Reported also for 48 GB. Throughput and allowance are the labelled ASM-309 inputs. Read as PASS, MIXED or FAIL (7.2). | NFR-06, CS-07, ASM-309, ASM-310 |
| M10 | Restore-point interval of the proposed design against the 1-hour RPO | Minutes between restore points (log-backup frequency or published recovery point), with the page and retrieval date; scenario B also states the region-loss recovery point. Learn pages read on 2026-11-25: [Managed Instance recovery](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/recovery-using-backups?view=azuresql) (geo-restore RPO "up to 1 hour", no SLA stated) and [SQL Database recovery](https://learn.microsoft.com/en-us/azure/azure-sql/database/recovery-using-backups?view=azuresql-db) (replication latency "in the range of minutes, but it is not guaranteed"). Read as PASS, MIXED or FAIL (7.2). | NFR-06, CS-07, ASM-310 |

(source: as listed in each row)

### 7.2 Thresholds

| Verdict | Condition | Outcome label | Source |
|---|---|---|---|
| **PASS** | M1 at most **EUR 1,350** (a 10 % margin on C-04; **ASSUMPTION ASM-302**, derived as 0.9 × 1,500); **and** M2 and M3 are 100 %; **and** M4 and M5 are yes; **and** M9 and M10 are PASS (the table below); **and** M6 is 0; **and** M7 is documented. | `validated` | C-04, ES-25, ES-26, NFR-01, NFR-06, C-03, ASM-302, ASM-310 |
| **MIXED** | M1 above EUR 1,350 and at most EUR 1,500 (C-04 held but with no margin); or M9 or M10 is MIXED; or a Bicep build that is still failing at the end of the time box. Record which requirement or standard to relax as an OPEN decision for Marc Dubois (cost) and Ahmed Benali (design). | `mixed` | C-04, NFR-06, ASM-302, ASM-310, OPN-303 |
| **FAIL** | M1 above **EUR 1,500**; **or** any NFR unmapped (M4 or M5 no); **or** M9 or M10 is FAIL; **or** no path that keeps the file contract (M7 not documented). | `invalidated` | C-04, NFR-01, NFR-06, C-03, ASM-310 |
| **PIVOT** | A FAIL or MIXED for which a named change gives a PASS on a re-run. The change is one of: relax a standard (ES-25 or ES-26 on `tst`, for example), relax a target (NFR-01 or NFR-06), or raise C-04. The experiment does not choose; the decision owners do. | decision, not a label | C-04, NFR-01, NFR-06, ES-25, ES-26, OPN-303 |
| Incomplete | A line is unpriced or unmapped at the end of the time box. | `inconclusive`, extended once (9.3) | ASM-304 |

(source: as listed in each row)

* A total of exactly EUR 1,350 passes. A total of exactly EUR 1,500 is mixed, not a fail. (source: C-04, ASM-302)
* **Recovery measures (M9 and M10).** **ASSUMPTION (ASM-310):** the lines below are a proposal for the owner to confirm before the run. (source: NFR-06, ASM-310)

  | Measure | PASS | MIXED | FAIL |
  |---|---|---|---|
  | M9, restore-time estimate at 60 GB | At most 3 hours (a 25 % margin on the 4-hour RTO, derived) with the throughput and allowance stated | Above 3 hours and at most 4 hours | Above 4 hours, or the throughput or allowance is not stated |
  | M10, restore-point interval | At most 30 minutes (half the 1-hour RPO, derived), with a source | Above 30 minutes and at most 60 minutes, including a region-loss (geo-restore) path read at 60 minutes. Managed Instance documents "up to 1 hour" (Learn, retrieved 2026-11-25, no SLA stated); for SQL Database Learn gives only "in the range of minutes, but it is not guaranteed", so 60 minutes is the labelled assumption in ASM-310, not an SLA | Above 60 minutes, or the frequency is not stated |

  (source: NFR-06, CS-07, ASM-309, ASM-310)
* **Scenario B.** If the region-loss method has a published restore time above 4 hours, scenario B cannot reach M9 PASS and is MIXED at best. Whether NFR-06 covers the loss of a whole region is open (OPN-306). (source: NFR-06, ES-20, OPN-306)
* **A PASS on M9 and M10 is a desk calculation on an assumed throughput.** It does not show that the restore takes under 4 hours; the timed restore test remains in `azure-r2` (US-AZ-045). (source: ASM-309, CS-23, backlog.md section 6)
* **Link to the product requirements document.** Section 12 of [product-requirements.md](product-requirements.md) states the hypothesis ceiling only: at most EUR 1,500 per month (C-04). The EUR 1,350 pass line, the mixed band from above EUR 1,350 to EUR 1,500, and the fail line above EUR 1,500 are set in this file as a proposal (ASM-302), not in the product requirements document. (source: C-04, ASM-302)
* **ASSUMPTION (ASM-302):** every threshold in this table that is not in the knowledge documents (the EUR 1,350 line, the build rule, the tie rules and the incomplete rule) is a proposal. The owner confirms or changes it before the run. A change after the run starts is a divergence, not a new criterion. (source: ASM-302)
* A pass shows that a design on paper fits. It does not show that the system works, that the requirement is met in production, or that the DR target is reached. The restore test and cutover rehearsal remain in `azure-r2`. (source: backlog.md section 6, CS-23)

## 8. Time box, effort, cost and ownership

| Item | Value | Source |
|---|---|---|
| Time box | 5 working days from the start of the run. **ASSUMPTION (ASM-304).** | ASM-304 |
| Effort | About 5 person-days: the runner about 4 (including about 0.5 for the restore-time and RPO desk calculation, M9 and M10), reviewers about 1 (derived from ASM-304). The 5-day time box is unchanged. | ASM-304, ASM-310 |
| Cost | No Azure spend, because nothing is deployed. Staff time only. Price-list and Learn pages are free to read. | ES-27, ASM-304 |
| Owner and runner | Ahmed Benali, IT Manager, with his team. Pairing support from the squad is welcome, but the Northwind team drives so it can repeat the work. | business-case.md section 5, C-06, ASM-304 |
| Cost-line reviewer | Marc Dubois, chief operating officer (COO) and sponsor, who owns the cost decision. | business-case.md section 5, C-04 |
| StockPilot contact | Pieter Janssens, Warehouse Supervisor, Antwerp, for the file contract and the SFTP side. | business-case.md section 5, OPN-18 |
| Release approver | Lena Varga, product owner. | business-case.md section 5, releases/azure-r1.md section 2 |
| Timing | The run must finish before `azure-r1` is approved. The date is not in the sources. | OPN-301, ASM-19 |

(source: as listed in each row)

## 9. The decision it feeds

### 9.1 What it gates

The result is an input to approving the release `azure-r1` ("Foundation and test environment"). **ASSUMPTION (ASM-202):** MVE-AZ-01 informs the approval of `azure-r1`; a gate inside the Azure track and never a wait on another track. The result informs the approver; it does not approve the release. (source: ASM-202, backlog.md section 6, ES-31)

| Result | Decision | What happens next | Source |
|---|---|---|---|
| PASS (`validated`) | **Go** | Lena Varga may approve `azure-r1` as planned. The bill of materials becomes the cost model evidence (EP-AZ-10) and the skeleton informs the design (EP-AZ-11). | backlog.md section 6, EP-AZ-10, EP-AZ-11, C-04 |
| MIXED (`mixed`) | **Adjust** | Marc Dubois and Ahmed Benali decide what to relax (OPN-303) and record the choice. Re-run only the affected lines. The recommendation to Lena Varga is to approve `azure-r1` only after the adjusted pass. | C-04, OPN-303, section 9.3 |
| FAIL (`invalidated`) | **Stop** for `azure-r1` | Do not approve `azure-r1` as planned. Marc Dubois and Ahmed Benali decide which of C-04, the NFR targets or the standards changes. A successful MVE can end this way, because it saved the team from building on a false assumption. | C-04, NFR-01, NFR-06, ES-25, ES-26 |

(source: as listed in each row)

### 9.2 Where the answer is recorded

* The outcome is written by a person or a later run as a result record (section 10), with the retrieval dates and links of the prices and pages used. (source: ES-27)
* `azure-r1` records this MVE as its intra-track gate. (source: ES-31)
* The product requirements document points to this file as the Azure MVE. (source: product-requirements.md section 12)

### 9.3 Iteration plan for a mixed or incomplete result

* One re-run of only the affected lines, within a further 2 working days. **ASSUMPTION (ASM-304).** (source: ASM-304)
* A second mixed result goes to Marc Dubois as a decision about C-04, not to a third run. (source: C-04, ASM-304)
* The time box does not stretch to model more detail; that would turn the experiment into the design work of `azure-r1`. (source: backlog.md section 6, ES-22)

## 10. Status and result record

**Status: Designed — not executed. No result is claimed.** (source: ES-27, backlog.md section 1)

| Item | Value |
|---|---|
| Run date | Not run |
| Runner | Not assigned (proposed: Ahmed Benali, ASM-304) |
| Price retrieval date | Not recorded |
| M1 (EUR per month, base) | Not recorded |
| M2, M3 | Not recorded |
| M4, M5 | Not recorded |
| M9 (restore-time estimate in hours at 60 GB and at 48 GB, with throughput, allowance and source) and PASS, MIXED or FAIL | Not recorded |
| M10 (restore-point interval in minutes, with source) and PASS, MIXED or FAIL | Not recorded |
| M6, with the real command and output | Not recorded |
| M7 | Not recorded |
| Verdict | None |

Local tooling check: on 2026-11-25 the command `az bicep version` printed `Bicep CLI version 0.49.2 (b34271ac51)` (Bicep command-line interface (CLI)). That shows the tool is present. No build, no price lookup and no model was run. (source: `tools/ready.sh`, ES-27)

(source: ES-27)

## 11. Risks

| ID | Risk | Effect | Mitigation | Source |
|---|---|---|---|---|
| R-1 | List prices differ from Northwind's real price (agreement discounts, licence benefits, reservations). | The model is high or low. | State the basis (ASM-303). Report that the model uses list prices. Ask whether existing licences could lower the price (OPN-304). | ASM-303, OPN-304, C-02 |
| R-2 | The ingest volume for Log Analytics is a guess. | It may move the total. | Three scenarios; report sensitivity (M8). | ASM-301, ES-26 |
| R-3 | A published SLA is read as a measured result. | False comfort on NFR-01. | The record states "promise, not result". Real proof is `azure-r2`. | NFR-01, CS-23 |
| R-4 | The runner will also build, so bias toward a pass. | Skewed result. | Thresholds are fixed before the run. The cost reviewer reads the bill of materials. | ASM-302, ASM-304 |
| R-5 | Portal load is unknown. | Sizing is a placeholder. | Use ASM-10 and say so; OPN-08 stays open. | ASM-10, OPN-08 |
| R-6 | The team has limited time. | The run slips. | The time box and effort are short; the owner confirms capacity. | C-06, ASM-304 |
| R-7 | The skeleton is treated as the real infrastructure code. | Poor-quality code reaches production. | It stays outside the repository. Experiment code is disposable. | ES-10, ES-22, ES-27 |
| R-8 | Prices change between the run and the decision. | Stale answer. | Record the retrieval date; re-read the total lines before approval. | ASM-303 |
| R-9 | Hosting the .NET Framework 4.8 build versus `net10.0` changes the price. | The base case may be wrong for the build actually hosted. | Both variants are priced. | OPN-02, OPN-12 |
| R-10 | The restore-time estimate rests on an assumed throughput and is read as a measured restore time. | False comfort on the 4-hour RTO. | The record states "desk estimate on an assumed throughput". The break-even throughput is reported. The timed restore is in `azure-r2`. | NFR-06, CS-23, ASM-309 |

(source: as listed in each row)

## 12. Readiness checklist

Every box is open, because the experiment is designed, not executed. (source: ES-27)

| # | Before the run starts | Done? | Source |
|---|---|---|---|
| 1 | The owner (Ahmed Benali) confirms the runner, the time box (5 working days) and the capacity. | No | ASM-304, C-06 |
| 2 | Marc Dubois confirms or changes the EUR 1,350 pass line and the tie rules. | No | ASM-302, C-04 |
| 3 | The runner writes the volume inputs and the three ingest volumes before reading prices. | No | ASM-301, CS-07, CS-08, CS-03 |
| 4 | The price source and the retrieval date are agreed (ASM-303). | No | ASM-303 |
| 5 | The scratch folder for the skeleton is outside the repository (not `infra/`, not `docs/`, not `src/`). | No | ES-10, ES-27 |
| 6 | `az bicep version` is checked on the runner's machine. | Checked on the author's machine only (section 10) | `tools/ready.sh`, ES-27 |
| 7 | The cost reviewer and the StockPilot contact are named. | No | OPN-18, business-case.md section 5 |
| 8 | The result record (section 10) is ready to fill. | Yes (template above) | ES-27 |
| 9 | The decision that follows a mixed result is understood (OPN-303). It need not be answered to start. | No | OPN-303 |
| 10 | Everyone agrees nothing is deployed and no customer data is used. | No | ES-27, NFR-03 |
| 11 | Ahmed Benali confirms the restore throughput and the fixed allowance (ASM-309), and Marc Dubois confirms the M9 and M10 lines (ASM-310), before any figure is read. | No | ASM-309, ASM-310, NFR-06 |

(source: as listed in each row)

## Appendix A. Alternates (listed, not designed in full)

Not additional MVEs. They are candidates for later, after this MVE is read. (source: product-requirements.md section 12, ASM-12)

1. **Cutover window (G-08).** Question: does the move fit the Sunday 06:00–12:00 CET window? The simple calculation: the window is 6 hours, 21,600 seconds (derived from CS-21). The 48 GB database is 384 gigabits (derived, decimal, 1 GB = 8 gigabits). To move it in the whole window, the sustained rate must be at least about 17.8 megabits per second (derived). With the 120 GB invoice share added (168 GB in all), about 62.2 megabits per second (derived). These figures ignore restore time, checks, rollback and growth of about 1 GB per month. The real bandwidth of the Lyon internet link is not in the sources (**OPN-305**). Differential synchronisation would lower the figure (ASM-08). (source: CS-21, CS-07, CS-08, ASM-08, G-08)
2. **StockPilot exchange portability (X-08).** Already a pass condition (M7). A separate experiment adds nothing, because the answer is known: the script must be redesigned for any Azure SQL target. (source: Microsoft Learn T-SQL differences page, X-08, C-03)
3. **Time handling (X-09).** Local time against UTC after the move. A code review and a unit test would show it, and pricing must not change. (source: `src/Northwind.OrderDesk.Core/Services/OrderService.cs`, CS-20, X-09)

## Appendix B. Assumptions

Rows with an ASM number below 300 are reused from the product requirements document (section 16, wording aligned to it); ASM-03 is not in that table and keeps the research wording. New rows use the block from 301 up. (source: ES-03, ASM-202)

| ID | Assumption | Origin | Owner |
|---|---|---|---|
| ASM-02 | Code changes go to `track-dotnet`; hosting, data, network and IaC go to `track-azure`; shared needs are split per ES-30. | G-02 | Ahmed Benali |
| ASM-03 | `azure-r1` provides an early test environment and connectivity; releases remain independent. | G-03 | Marc Dubois, Ahmed Benali |
| ASM-05 | `track-azure` owns invoice and SMTP connectivity and storage; `track-dotnet` owns code.  | G-05 | Ahmed Benali, Julien Moreau |
| ASM-06 | NFR-01, NFR-03, NFR-05 and NFR-06 also apply to the portal; cost for both is tracked under `track-azure`. | G-06 | Marc Dubois |
| ASM-07 | The availability, recovery, private-endpoint and observability set is affordable within C-04 (unvalidated; MVE-AZ-01). | G-07 | Ahmed Benali |
| ASM-08 | Cutover (48 GB database, optional 120 GB share) fits the Sunday 06:00 to 12:00 window. | G-08 | Ahmed Benali |
| ASM-10 | Provisional load model: portal peak of about 10 % of 1,150 active customers at once (about 115) plus the 60 internal peak users (CS-03), about 175 at once. A placeholder, not a source figure. | G-10 | Ahmed Benali |
| ASM-12 | The "riskiest assumptions" chosen for the MVEs are chosen by the authors; desk and local tests only. | G-12 | Lena Varga |
| ASM-19 | Release dates are indicative. | business-case.md section 8 | Marc Dubois, Lena Varga |
| ASM-21 | The Azure SQL target (Database or Managed Instance) is chosen by a decision record in `docs/architecture/`; compatibility is not proven in the sources. | [Microsoft Learn T-SQL differences page](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/transact-sql-tsql-differences-sql-server?view=azuresql) | Ahmed Benali |
| ASM-22 | The cutover target is no later than the 30 May 2027 Sunday window, leaving 13, 20 and 27 June 2027 as fallbacks. | C-01 | Marc Dubois, Ahmed Benali |
| ASM-202 | An MVE outcome is an input to approving the release it rehearses and the release built on it. MVE-AZ-01 informs `azure-r1`. MVE-NET-01 rehearses `dotnet-r1`: a PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; a FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. An MVE is a gate inside its own track and never a wait on another track. | Product requirements document section 12 | Lena Varga |
| ASM-301 | The Log Analytics ingest volume is not in any source. The runner states three volumes (low, base, high) in gigabytes per month before reading prices. | ES-26 | Ahmed Benali |
| ASM-302 | Thresholds not in the knowledge documents: the EUR 1,350 pass line (10 % margin on C-04, derived 0.9 × 1,500); exactly EUR 1,350 passes and exactly EUR 1,500 is mixed; a Bicep build still failing at the end of the time box is mixed; an unfinished line is inconclusive. The M9 and M10 lines are in ASM-310. | C-04 | Marc Dubois |
| ASM-303 | Price basis: public Azure price list or calculator, euros, list prices, on the run date, with no discount, reservation or VAT. The one-off migration cost, tooling and support plans are out of the model. | C-04 | Marc Dubois |
| ASM-304 | MVE-AZ-01 takes about 5 person-days: about 4 for the runner, including 0.5 for the restore-time and recovery-point desk calculation (M9 and M10), and about 1 for a reviewer. | G-12 | Ahmed Benali |
| ASM-305 | The service categories in the bill of materials and the starting sizes from today's servers (`NWWEB01`, `NWSQL01`) are a candidate set for pricing, not a platform or size decision. The `tst` environment is sized at the minimum that runs the same services. The bill of materials is in section 6.2. | ES-21, CS-06, CS-07 | Ahmed Benali |
| ASM-306 | The base case is the cheapest scenario that maps to every requirement, using the higher-priced hosting variant and the base ingest. Low and high ingest and the other hosting variant are sensitivity only. | OPN-02, OPN-12 | Ahmed Benali |
| ASM-307 | `az bicep build` only compiles. Fetching published modules (for example AVM) from a public registry is a read, not a deployment, and is acceptable under ES-27. If the owner disagrees, plain resource declarations are used. | ES-22, ES-27 | Ahmed Benali |
| ASM-308 | "02:00" in the StockPilot job (CS-10) means Central European local time, the time zone of the data-centre server, which the sources do not state. | CS-10, `database/003-stockpilot-exchange.sql` | Ahmed Benali |
| ASM-309 | Restore-time inputs for M9: no published restore throughput exists on the Microsoft Learn pages read (retrieved 2026-11-25), which give only factors and "Most database restores finish in less than 12 hours" (Managed Instance page; not described as an SLA; the SQL Database page gives no figure). The stand-in values are a sustained restore throughput of 100 megabits per second and a fixed allowance of 1.5 hours (detection, decision, log replay, connection switch, application check), and a size of 54 GB at the end of May 2027 (derived: 48 + 6 × 1) and 60 GB twelve months on (derived: 48 + 12 × 1). The runner may replace them before the run, not after. | CS-07, NFR-06, [Learn recovery page](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/recovery-using-backups?view=azuresql) | Ahmed Benali |
| ASM-310 | The M9 and M10 lines: restore-time estimate PASS at most 3 hours, MIXED above 3 and at most 4, FAIL above 4 or inputs unstated; restore-point interval PASS at most 30 minutes, MIXED above 30 and at most 60, FAIL above 60 or unstated. A PASS needs both, as well as the other PASS conditions. **ASSUMPTION, not an SLA:** for the region-loss (geo-restore) path the recovery point is read as 60 minutes. Microsoft Learn (read in full, retrieved 2026-11-25) says "up to 1 hour" for Azure SQL Managed Instance ([recovery page](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/recovery-using-backups?view=azuresql)) and only "in the range of minutes, but it is not guaranteed to be within a specific time frame" for Azure SQL Database ([recovery page](https://learn.microsoft.com/en-us/azure/azure-sql/database/recovery-using-backups?view=azuresql-db)); neither is labelled an SLA. The runner replaces the 60 minutes with the page for the chosen target, with its retrieval date. | NFR-06, CS-07 | Marc Dubois |
| ASM-901 | Windows authentication against the on-premises Active Directory domain `NORTHWIND` (CS-04) may not work from an Azure platform-service host without further setup, for example a change of sign-in. This is not verified. | CS-04 | Ahmed Benali |

(source: as listed in each row)

## Appendix C. OPEN items

| ID | OPEN question | Origin | Owner |
|---|---|---|---|
| OPN-02 | Who owns CS-13 to CS-17 and Entra staff sign-in changes? Must `azure-r1` run the existing .NET Framework 4.8 build unmodified? Must be answered before `azure-r3` is approved. See ASM-901. | Q2, G-02, G-04 | Ahmed Benali |
| OPN-04 | Are invoice PDFs moved to Azure or read over VPN? Is the SMTP relay `smtp.northwind.local` reachable from Azure? | Q4, G-05 | Ahmed Benali, Julien Moreau |
| OPN-08 | Real peak concurrency and request profile for the portal (NFR-01 and NFR-02 tests). | G-10 | Ahmed Benali |
| OPN-12 | Cross-track, `track-azure` from `track-dotnet`: which build (4.8 or `net10.0`) does `azure-r3` cut over? Tenant and app-registration settings for Entra sign-in. Must be answered before `azure-r3` is approved. | G-02, G-04 | Ahmed Benali |
| OPN-14 | Who fixes the audit gaps in the export and import procedures? They are Order Desk SQL, not StockPilot (C-03 is not broken). The procedures are `usp_Export...` and `usp_Import...`. | `database/003-stockpilot-exchange.sql`, NFR-08 | Ahmed Benali |
| OPN-15 | Current annual cost of the data centre, Windows and SQL licences and ESU, to show a saving against C-04. | C-02, C-04 | Marc Dubois |
| OPN-18 | Hosting of the Antwerp-side SFTP and sync after the SQL host disappears (the sync is a Windows task on `NWSQL01` today), and the owner of the exact file contract. | `database/003-stockpilot-exchange.sql` (script header), C-03 | Ahmed Benali (with Pieter Janssens as warehouse contact) |
| OPN-301 | By which date must the result be ready so that `azure-r1` can be approved in time? The sources give no approval date. | ASM-19, backlog.md section 6 | Marc Dubois |
| OPN-302 | What is the measurement period for NFR-01 (week, month, year), and do planned maintenance outside business hours count? | NFR-01, CS-21 | Ahmed Benali |
| OPN-303 | If the result is mixed or a fail, which may be relaxed or raised: C-04, NFR-01, NFR-06, ES-25 or ES-26 on `tst`? This is not answered in advance. | C-04, ES-25, ES-26 | Marc Dubois (cost), with Ahmed Benali (design) |
| OPN-304 | Does Northwind hold licences or an Azure agreement that would lower the list price (the sources show no Azure presence yet and do not describe licence entitlements)? | CS-09, C-02 | Marc Dubois |
| OPN-305 | What is the usable bandwidth from Lyon to Azure for the cutover? Only the Lyon-to-Antwerp VPN is described. See appendix A. | CS-09, G-08 | Ahmed Benali |
| OPN-306 | Does NFR-06 (RPO 1 hour, RTO 4 hours) cover the loss of a whole Azure region, or only loss or corruption of the database inside the primary region? It decides whether scenario B must reach M9 and M10 PASS by a region-loss method. | NFR-06, ES-20 | Marc Dubois (requirement), with Ahmed Benali (design) |

(source: as listed in each row)

## Appendix D. Glossary

| Term | Meaning |
|---|---|
| AVM | Azure Verified Modules, ready-made Bicep building blocks. (source: ES-22) |
| Bicep | The language used to describe Azure resources as code. (source: ES-22) |
| DR | Disaster recovery: getting the system back after a major failure. (source: CS-23) |
| ESU | Extended Security Updates, paid for old Windows and SQL Server versions. (source: C-02) |
| IaC | Infrastructure as code. (source: ES-22) |
| MVE | Minimum Viable Experiment: the smallest test of the riskiest assumption. (source: ES-07) |
| NFR | Non-functional requirement, such as availability. (source: business-case.md 3.2) |
| PaaS | Platform as a service: Azure runs the servers for you. (source: ES-21) |
| RPO / RTO | Recovery point objective (how much data may be lost) and recovery time objective (how long recovery may take). (source: NFR-06) |
| SFTP | Secure File Transfer Protocol. (source: CS-10) |
| SLA | Service level agreement: the availability a provider publishes. (source: NFR-01) |
| SMTP | Simple Mail Transfer Protocol, used for e-mail. (source: CS-12) |
| VPN | Virtual private network. (source: CS-09) |
