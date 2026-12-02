# ADR-010: Resilience and recovery - RPO 1 h, RTO 4 h, zone redundancy, backups, 7-year retention, no secondary region in r1

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Owner (decides) | Ahmed Benali, IT Manager; audit retention: Lena Varga |
| Sources | NFR-06, NFR-08, NFR-01, NFR-03, ES-20, CS-07, CS-23, ASM-309, ASM-514, ASM-515, OPN-503, RA-13, US-AZ-071 |
| Blockers addressed | BLK-19 (restore consistency), BLK-22 |
| Stories | US-AZ-044, US-AZ-045, US-AZ-046, US-AZ-058, US-AZ-059, US-AZ-071 (unplanned) |
| Related | ADR-002, ADR-005, ADR-009, ADR-014 |
| Status | Proposed - the regional-loss residual risk needs the owner's decision (OPN-503) |

**Y-statement.** In the context of an RPO of 1 hour and an RTO of 4 hours for order data (NFR-06), a 7-year audit duty (NFR-08) and a recovery process that has never been tested (CS-23), facing the open question of a second region (OPN-503), we decided on **in-region zone redundancy for the database, 35-day point-in-time restore, geo-zone-redundant backups, long-term retention for the audit data, and no second-region copy in r1**, to meet RPO and RTO for the failures that are most likely (zone failure, accidental change, corruption), accepting plainly that **a loss of the whole France Central region would not meet the 4-hour RTO**.

## Context

- On premises: full backup nightly, log backup every 15 minutes, kept 35 days on a local appliance (CS-07); restored manually twice in five years (CS-23).
- The audit trail is the `OrderAudit` table inside `NorthwindOrders` (comment at `001-schema.sql:64`; no purge or archive job in the repository), so the live database already holds the audit data; retention protects against loss or corruption.
- **Verified (Microsoft Learn, "Automated backups - Azure SQL Database", 2026-11):** new databases store backups in geo-redundant storage replicated to the paired region by default; options are locally redundant, zone-redundant, geo-redundant and **geo-zone-redundant (GZRS)**; geo-restore is available when backups are geo-redundant or geo-zone-redundant, not with zone-redundant or locally redundant only.
- **ASSUMPTION (platform knowledge, not re-verified, owner Ahmed Benali):** Microsoft's business-continuity overview lists geo-restore with an RTO of about 12 hours (and RPO about 1 hour). ASM-309 quotes "most database restores finish in less than 12 hours" for Managed Instance. Neither is a promise.

## Options considered

| Option | Verdict |
|---|---|
| A. In-region zone redundancy + PITR + geo-zone-redundant backups + long-term retention; no second region | **Chosen** for r1. |
| B. Same, with backup storage zone-redundant only (the plan's first choice) | Not chosen: it gives **no** copy outside France Central and no geo-restore. Backup storage up to the database's maximum size is included in the database price (DA-06, confirmed by Microsoft Learn in the cost estimate, L-1). **Corrected 2026-12-01:** geo-zone redundancy is **not** free beyond that allowance: per GB it costs double zone-redundant storage (0.2279 against 0.1139 EUR per GB-month); the base case adds about EUR 11.40 a month on backups and about EUR 10.83 on retention (`docs/migration/cost-estimate.md` D12, CE-O13). |
| C. Active geo-replication or a failover group to another EU region | Rejected for r1: a second database of the same size roughly doubles the largest cost line (C-04). Becomes US-AZ-071 only if OPN-503 says "yes". |
| D. Web tier in two regions | Rejected: draft state is in process (ADR-009), cost, complexity. |

## Decision

1. **Database (prd):** General Purpose, **zone-redundant**; PITR retention **35 days** (ASM-514); backup storage redundancy **GeoZone** (fallback `Geo` if the zone option is not available in France Central, **ASSUMPTION DA-06**, owner Ahmed Benali); long-term retention **monthly 12 months and yearly 7 years** (first week of the year) (**ASSUMPTION DA-07**, owners Lena Varga and Ahmed Benali: monthly and yearly full backups plus the live audit table satisfy "recorded for 7 years", checked by US-AZ-046). **tst:** PITR 7 days, locally redundant backups, no long-term retention (ASM-305).
2. **Storage (prd):** invoices account ZRS with soft delete (ADR-006); staged exchange files kept 7 years (DA-25).
3. **Web tier:** one instance (ADR-001, ADR-009): not zone-redundant. Recovery from a zone or host failure is a restart or a redeploy from IaC and the package; rehearsed in US-AZ-059.
4. **Exchange state is in the database** (`ExchangeFile`, ADR-004), so a point-in-time restore returns the order status and the exchange state together; any order restored as "not exported" is re-sent by the next run, and one restored as "exported" without its file is re-staged from blob (NFR-06, research section 4.7).
5. **Secondary region: none in r1.** If the owner wants one (OPN-503), use an EU region other than France Central (ES-20); name and cost are checked first (**ASSUMPTION**, D5). Geo-restore from the geo-zone-redundant backups is the **fallback, not a promise**.
6. **Restore proof:** US-AZ-045 (tst) and US-AZ-059 (prd) measure a real restore.
7. **First restore point at cut-over (reconciled 2026-12-01):** go/no-go 3 of the cut-over (11:00, the point of no return, ADR-014 decision 7) requires a **visible, restorable Azure automated backup (a restore point)** of the `prd` database, checked in the backup history (the migration plan names `sys.dm_database_backups`, an **ASSUMPTION**) and in the portal. Until the first restore point exists, the frozen old database is the only safety net. How long Azure takes to show the first restore point after the import is **not known**: measured in the rehearsals and recorded (**ASSUMPTION**, owner Ahmed Benali).

## What each failure costs (honest RTO and RPO)

| Failure | What happens | RPO | RTO | Meets NFR-06? |
|---|---|---|---|---|
| Zone outage in France Central | Database fails over inside the region (zone-redundant); the single web instance may be down until it restarts or is redeployed | near 0 for data | minutes for the database; **web: restart or redeploy, to be rehearsed** | Yes for data; web recovery to be proven (US-AZ-059) |
| Accidental delete or bad change; corruption | Point-in-time restore to a new database, then switch the connection | minutes (**ASSUMPTION**: log backups every few minutes) | about 2.7 hours for 55 GB (**DA-08**: ASM-309 stand-ins 100 Mbit/s and a 1.5 h allowance: 55 GB x 8 / 0.1 Gbit/s = 73 minutes + 90 minutes). **Not yet evidenced - to be measured by the rehearsal and the US-AZ-045 restore test.** The figure is a desk estimate; the earlier argument that it is "conservative" (a restore inside Azure does not cross the 100 Mbit/s link) is **withdrawn** because no measurement backs it | **Not yet evidenced** (estimate: about 1.3 hours of headroom; to be measured by the rehearsal and US-AZ-045) |
| Loss of the whole France Central region | Geo-restore from backups to another EU region, redeploy the web tier and exchange from IaC | up to about 1 hour (**ASSUMPTION**) | **more than 4 hours** (about 12 hours quoted, **ASSUMPTION**) | **No.** Residual risk, owner decision (OPN-503, **OPEN DO-09**, Ahmed Benali) |
| Lost Antwerp tunnel or SFTP | Exchange stops; status stops moving; orders still taken | n/a | alert in 60 minutes, fix depends on Antwerp | Not an NFR-06 case; BR-04 degrades |

## Consequences

- (+) The likely failures meet RPO 1 h and RTO 4 h; audit data survives deletion for 7 years.
- (-) The region-loss case does not meet RTO 4 h. The decision belongs to Ahmed Benali (and Marc Dubois for cost). Do not describe the design as "RTO 4 h" without this exception.
- (-) **Budget risk, now priced** (`docs/migration/cost-estimate.md`, base case): long-term retention EUR 21.66 and backup above the free amount EUR 22.79 a month (lines P06, P05), plus the zone-redundant premium EUR 151.91 (P03).
- (-) The restore estimate is a desk figure; it is replaced by the measurement from US-AZ-045.
