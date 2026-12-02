# ADR-002: Database target - Azure SQL Database (single database), not SQL Managed Instance

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Owner (decides) | Ahmed Benali, IT Manager |
| Sources | ASM-21, C-02, C-04, C-06, CS-05, CS-07, CS-27, NFR-03, NFR-05, NFR-06, NFR-08, ES-21, ES-25, RA-03, RA-04, RA-11, RA-14, `database/001-schema.sql`, `database/003-stockpilot-exchange.sql` |
| Blockers addressed | BLK-02, BLK-15, BLK-16, BLK-17, BLK-22, BLK-23 |
| Stories | US-AZ-026, US-AZ-027, US-AZ-028, US-AZ-053 |
| Related | ADR-004, ADR-010, ADR-011, ADR-014 |
| Status | Proposed |

**Y-statement.** In the context of moving `NorthwindOrders` (48 GB, growing 1 GB a month, SQL Server 2014) to Azure (C-01, C-02), facing three small SQL scripts that use only portable features plus an exchange script that no Azure target can run, we decided to use **Azure SQL Database, one General Purpose database, zone-redundant, Microsoft Entra-only sign-in, private endpoint**, to get the smallest and cheapest platform a six-person team can run (C-04, C-06), accepting that there is no native `.bak` restore (so the copy uses a different method, ADR-014) and that a full assessment of `NWSQL01` (RO-15) could still force a switch to Managed Instance.

## Context: evidence from `database/*.sql`

| Finding | Evidence | Effect on the choice |
|---|---|---|
| Schema uses tables, `IDENTITY`, `SEQUENCE`, indexes, `DATETIME`, `NVARCHAR` only; no CLR, Service Broker, linked server, `OPENROWSET`, FILESTREAM or full-text | `001-schema.sql:4-73`; search of all three files (research section 3) | Portable to SQL Database. |
| `dbo.OrderNumberSequence` | `001-schema.sql:33`; `SqlOrderDeskStore.cs:201` | Supported; restart at `MAX(order number)+1` after each copy (US-AZ-030). |
| `xp_cmdshell`, `bcp`, `BULK INSERT` from `D:\` | `003-stockpilot-exchange.sql:12-17, 31-33` | Not possible on **either** target (RA-03, verified for Managed Instance on Microsoft Learn). The exchange leaves the database (ADR-004). This does **not** favour Managed Instance. |
| SQL Server Agent job and a Windows task, not in the repository | `003:2-4` | No Agent in SQL Database (RA-03); a limited Agent in Managed Instance could not run these steps anyway (BLK-17). |
| Temp table joined to `Orders` without a collation | `003:29, 37, 43` | Collation fixed at database creation: `French_CI_AS` (BLK-23, RA-11); join collation made explicit in the new job. |
| Hard-coded `NorthwindOrders` and `NWSQL01` | `003:13-15` | The new job takes the names from settings. |
| Sizes and volumes | CS-05 (1,900 orders, 14,000 lines a week), CS-07 (48 GB), RA-14 (about 55 GB in June 2027) | Small: 2 vCores are enough as a start (DA-04). |
| Other databases, logins, jobs on `NWSQL01` | Not in the repository (BLK-22, RA-08, CS-27) | **OPEN** (RO-05, RO-15): the switch criteria below. |

## Options considered

| Option | Verdict |
|---|---|
| A. Azure SQL Database, General Purpose, provisioned 2 vCores (prd) | **Chosen.** Predictable cost; zone-redundant; PITR up to 35 days; long-term retention. |
| A2. Same, serverless (0.5 to 2 vCores, no auto-pause) for prd | **Struck 2026-12-01.** The cost estimate shows that a production database that is always awake costs more serverless than provisioned (+EUR 50.55 a month without zone redundancy, +EUR 80.91 with it; `docs/migration/cost-estimate.md` lever J, CE-O13). It is not a fallback. Auto-pause is used **only in tst**. |
| B. Azure SQL Managed Instance | Not now. Its one real advantage is a native `.bak` restore, which would simplify the Sunday copy. Cost: the smallest instance is larger than this database needs (**ASSUMPTION**, platform knowledge; D5 prices it) and the budget is EUR 1,500 for prd plus tst (C-04). |
| C. SQL Server on a virtual machine | Rejected: Northwind would patch it; ES-21; same end-of-support problem (C-02). |

## Decision

1. **Server** `sql-nw-orderdesk-<env>-frc` (logical server): Microsoft Entra-only authentication (no SQL logins, no administrator password), Entra administrator = the group `sg-nw-orderdesk-sql-admins` (**ASSUMPTION DA-23:** group name is a proposal), minimum TLS 1.2, **public network access disabled**, one private endpoint (ES-25, NFR-05). The cut-over copy imports a BACPAC into the Bicep-created database using Entra authentication by a time-limited member of that group (ADR-014 decision 1); no temporary SQL login is created unless the owner accepts one (**OPEN**, Ahmed Benali, MP-10).
2. **Database** `NorthwindOrders` in both environments. This is an exception to the ES-23 pattern because the name is a child of the server (so `tst` and `prd` cannot clash) and application code, tests and direct readers use it (BLK-23, CS-13). **ASSUMPTION DA-16, owner Ahmed Benali.**
3. **prd:** General Purpose, standard-series, **2 vCores**, zone-redundant, maximum size **100 GB**, collation `French_CI_AS`. **tst:** General Purpose **serverless**, 0.5 to 2 vCores, auto-pause after 60 minutes, maximum size 80 GB, not zone-redundant (ASM-305). **Rehearsal sizing (reconciled 2026-12-01):** the timed copy rehearsals (US-AZ-033) are not representative on 0.5 vCores. For each rehearsal window the `tst` database is **temporarily scaled to `prd`-representative compute** (the Bicep parameter `sizing.sqlMinVCores` raised from `'0.5'` to `'2'`, maximum already 2), then returned to `'0.5'` after the window; a temporary larger size is lowered outside the window, never during it. **Cost effect:** the cost estimate prices the `tst` database at 0.5945 EUR per vCore-hour while awake (line T02, `docs/migration/cost-estimate.md`); its base case (EUR 83.23 a month) assumes 200 awake hours at the 0.7 vCore billing minimum. Two vCores awake is 2 x 0.5945 = EUR 1.19 an hour, so an 8-hour rehearsal day is about EUR 9.51 (**derived here from that unit price, not a cost-manager figure; the cost manager confirms**); the steady-state totals do not change. The `tst` VPN gateway hours are already priced (EUR 40.88 at 183 hours). **ASSUMPTION (owner Ahmed Benali):** a larger temporary size for the `prd` import is decided after Rehearsal 1 (MP-08).
4. **Compatibility level** is set to the value `NWSQL01` has (SQL Server 2014 is 120) by a **post-deployment T-SQL step** after the copy (`ALTER DATABASE ... SET COMPATIBILITY_LEVEL = 120`; no ARM property exists, so the Bicep does not set it) and raised only after the rehearsal. **ASSUMPTION DA-27:** SQL Database accepts level 120; confirmed by the assessment (US-AZ-026).
5. **Application access** is by managed identity only: contained database users created from the two user-assigned identities (`CREATE USER ... FROM EXTERNAL PROVIDER`, a post-deployment T-SQL step), with **table-level grants** derived from the statements in `SqlOrderDeskStore.cs` (Bicep change record section 8.4, review fix F-14; list in LLD section 11). **`db_datareader` and `db_datawriter` are not granted to either identity** (the store reads and writes only a few tables). No `db_owner` for applications. Approval of the grant list is **OPEN-F14** (owner Ahmed Benali, with the modernizer; AC-24 script).
6. **Backups, recovery, retention** follow ADR-010. **Auditing** and diagnostics go to the Log Analytics workspace (ES-26).

**Switch to Managed Instance only if the `NWSQL01` assessment (RO-15, US-AZ-026) finds one of these and it cannot be removed:**

| Criterion | Stays on SQL Database | Moves to Managed Instance |
|---|---|---|
| Cross-database queries, linked servers, CLR, Service Broker, Database Mail or other Agent jobs that touch `NorthwindOrders` | none found | any found and not removable |
| Other systems read the database with instance-level logins (CS-27, RO-05) | can be re-created as database users or Entra principals | cannot |
| SQL code needs the server time zone to stay Lyon time (BLK-06) | the app passes the date, or uses `AT TIME ZONE` (ADR-011) | cannot be changed |
| Cost against C-04 | fits the D5 line | only if D5 still passes |

## Consequences

- (+) Lowest run cost of the two targets; nothing at instance level to operate; Entra-only and private by default (NFR-05, ES-25).
- (+) The exchange logic must leave the database anyway (ADR-004), so the choice costs nothing extra there.
- (-) No native `.bak` restore: the Sunday copy needs a schema-and-data method (BACPAC, ADR-014), which is slower and must fit 06:45 to 08:45 (ADR-014).
- (-) Server time zone is UTC (ADR-011); `GETDATE()` in SQL code changes meaning, so the application must pass local time.
- (-) **Budget risk, now priced** (`docs/migration/cost-estimate.md`, base case): prd compute EUR 253.24 plus zone-redundancy add-on EUR 151.91 a month (lines P02, P03). Sizing rationale is in LLD section 13. Option A2 is struck (above).
- (-) If RO-05 finds direct readers, they need Entra principals, DNS to the private endpoint and a decision on who may read (OPEN DO-10).
