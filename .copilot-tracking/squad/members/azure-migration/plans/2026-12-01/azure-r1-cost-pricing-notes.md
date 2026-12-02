# Working note: raw price lookups for the azure-r1 cost estimate (US-AZ-021)

Run date: 2026-12-01 (local time -05:00; price lookups made the same day).
Region: `francecentral` (EUR). Currency: every figure below is returned by the API with `currencyCode=EUR`; no USD-only meter was used, so no conversion was made.
Source: public Azure Retail Prices REST API, anonymous, `https://prices.azure.com/api/retail/prices?currencyCode=EUR&$filter=<filter>`. Only `type=Consumption` (list price) rows are used unless a row says otherwise. `DevTestConsumption` rows are listed for information and not used (production subscriptions are not eligible, see CE-O7).
The API returned HTTP 429 (rate limit) on some calls; each call was retried with back-off until it succeeded. No result is missing because of rate limits.
Microsoft pricing pages consulted: Private Link (`azure.microsoft.com/en-us/pricing/details/private-link/`) rendered no prices (`$-`), so Private Endpoint prices come from the API only.
No Azure resource was created. No `az` command was run. Nothing was signed in to.

## Raw lookups

| Q | Filter (after `$filter=`) | Meter name | SKU (skuName / armSkuName) | Unit | Unit price (EUR) | Type | Effective date | Used for |
|---|---|---|---|---|---|---|---|---|
| Q-01 | `armRegionName eq 'francecentral' and serviceName eq 'Azure App Service' and productName eq 'Azure App Service Premium v3 Plan' and skuName eq 'P1 v3'` | P1 v3 App | P1 v3 / Standard_P1_v3_Windows | 1 Hour | 0.3045 | Consumption | 2020-10-01 | prd web plan (R28) |
| Q-01 | same | P1 v3 App | same | 1 Hour | 0.1203 | DevTestConsumption | 2020-10-01 | not used (CE-O7) |
| Q-01 | same | P1 v3 App | same | 1 Hour (total for term) | 1996.2627 | Reservation, 1 Year | 2020-11-01 | sensitivity J1 only |
| Q-01 | same | P1 v3 App | same | 1 Hour (total for term) | 4815.6419 | Reservation, 3 Years | 2020-11-01 | sensitivity J3 only |
| Q-01b | `armRegionName eq 'francecentral' and serviceName eq 'Azure App Service' and productName eq 'Azure App Service Basic Plan' and skuName eq 'B1'` | B1 App | B1 | 1 Hour | 0.0857 | Consumption | 2017-09-01 | tst web plan (R28) |
| Q-01b | same | B1 App | B1 | 1 Hour | 0.0857 | DevTestConsumption | 2017-09-01 | not used |
| Q-02 | `armRegionName eq 'francecentral' and serviceName eq 'SQL Database'` (282 rows; filtered locally on productName / meterName) | vCore | `Single/Elastic Pool General Purpose - Compute Gen5`, skuName `2 vCore`, armSkuName `SQLDB_GP_Compute_Gen5_2` | 1 Hour | 0.3469 | Consumption | 2025-06-01 | prd SQL compute, 2 vCore, licence included (R21, R22) |
| Q-02 | same | vCore | same product, skuName `1 vCore`, `SQLDB_GP_Compute_Gen5_1` | 1 Hour | 0.1734 | Consumption | 2018-08-01 | sensitivity G and lever list |
| Q-02 | same | Zone Redundancy vCore | same product, skuName `2 vCore Zone Redundancy`, `SQLDB_GP_Compute_Gen5_2` | 1 Hour | 0.2081 | Consumption | 2025-06-01 | prd zone-redundancy add-on (R22) |
| Q-02 | same | Zone Redundancy vCore | skuName `1 vCore Zone Redundancy`, `SQLDB_GP_Compute_Gen5_1` | 1 Hour | 0.1041 | Consumption | 2025-06-01 | sensitivity G |
| Q-02 | same | vCore (reservation) | `Single/Elastic Pool General Purpose - Compute Gen5`, armSkuName `SQLDB_GP_Compute_Gen5` | per vCore, 1 Year | 987.1929 | Reservation | 2025-06-01 | sensitivity J1 (2 vCore) |
| Q-02 | same | vCore (reservation) | same | per vCore, 3 Years | 2050.9548 | Reservation | 2025-06-01 | sensitivity J3 (2 vCore) |
| Q-02 | same | Zone Redundancy vCore (reservation) | armSkuName `SQLDB_GP_Compute_Gen5_ZR` | per vCore, 1 Year | 592.4981 | Reservation | 2025-06-01 | sensitivity J1 (zone add-on) |
| Q-02 | same | Zone Redundancy vCore (reservation) | same | per vCore, 3 Years | 1230.5729 | Reservation | 2025-06-01 | sensitivity J3 (zone add-on) |
| Q-02b | `... and productName eq 'General Purpose - Serverless - Compute Gen5'` (filtered locally) | vCore | skuName `1 vCore` | 1 Hour (vCore-hour) | 0.5945 | Consumption | 2024-02-01 | tst serverless compute (R22) |
| Q-02b | same | Zone Redundancy vCore | skuName `1 vCore Zone Redundancy` | 1 Hour | 0.3567 | Consumption | 2024-02-01 | used only in the "serverless in prd" check (lever K) |
| Q-03 | `... serviceName eq 'SQL Database'` filtered | General Purpose Data Stored | `Single/Elastic Pool General Purpose - Storage`, skuName `General Purpose` | 1 GB/Month | 0.131 | Consumption | 2018-07-15 | tst storage (non zone-redundant) |
| Q-03 | same | General Purpose Zone Redundancy Data Stored | skuName `General Purpose Zone Redundancy` | 1 GB/Month | 0.2625 | Consumption | 2024-08-01 | prd storage (zone-redundant) |
| Q-04 | same | Backup RA-GZRS / RA-GZRS Data Stored | `Single/Elastic Pool PITR Backup Storage`, skuName `Backup RA-GZRS` | 1 GB/Month | 0.2279 | Consumption | 2024-11-01 | prd PITR above free amount (GeoZone = RA-GZRS) |
| Q-04 | same | Backup LRS / LRS Data Stored | skuName `Backup LRS` | 1 GB/Month | 0.1139 | Consumption | 2018-07-15 | tst PITR (local redundancy) |
| Q-04 | same | Backup ZRS / ZRS Data Stored | skuName `Backup ZRS` | 1 GB/Month | 0.1139 | Consumption | 2024-11-01 | lever E |
| Q-04 | same | Backup / Data Stored - Free | skuName `Backup` | 1 GB/Month | 0.0 | Consumption | 2023-02-01 | free amount row (confirms an included allowance) |
| Q-04 | same | General Purpose IO Rate Operations | `Single/Elastic Pool General Purpose - Storage`, skuName `General Purpose` | 1M | 0.2279 | Consumption | 2018-08-01 | IO meter: whether vCore GP bills IO is OPEN (CE-O3); not in totals |
| Q-05 | `... productName eq 'SQL Database - LTR Backup Storage'` | Backup RA-GZRS Data Stored | skuName `Backup RA-GZRS` | 1 GB/Month | 0.057 | Consumption | 2024-11-01 | prd long-term retention (GeoZone) |
| Q-05 | same | Backup ZRS Data Stored | skuName `Backup ZRS` | 1 GB/Month | 0.0285 | Consumption | 2024-11-01 | lever E |
| Q-05 | same | Backup LRS Data Stored | skuName `Backup LRS` | 1 GB/Month | 0.0285 | Consumption | 2018-12-01 | not used |
| Q-06 | `armRegionName eq 'francecentral' and serviceName eq 'VPN Gateway'` | VpnGw1AZ | productName `VPN Gateway`, skuName `VpnGw1AZ` | 1 Hour | 0.1914 | Consumption | 2025-01-01 | prd and optional tst gateway (R06) |
| Q-06 | same | S2S Connection | skuName `VpnGw1AZ` | 1 Hour per connection | 0.0137 | Consumption | 2017-06-01 | 2 connections per gateway (R09, R10) |
| Q-06 | same | VpnGw1 | skuName `VpnGw1` | 1 Hour | 0.1732 | Consumption | 2025-02-01 | not creatable for new gateways (ADR-003), not used |
| Q-07 | `armRegionName eq 'francecentral' and serviceName eq 'Virtual Network'` | Standard IPv4 Static Public IP | productName `IP Addresses`, skuName `Standard` | 1 Hour | 0.0046 | Consumption | 2018-06-01 | gateway public IP (R05) |
| Q-08 | `serviceName eq 'Virtual Network' and productName eq 'Virtual Network Private Link'` (listed under armRegionName `Global` in the API) | Standard Private Endpoint | skuName `Standard` | 1 Hour | 0.0091 | Consumption | not stated | 8 private endpoints (4 per environment) |
| Q-08 | same | Standard Data Processed - Ingress | skuName `Standard` | 1 GB (tier 0 to 1M GB) | 0.0091 | Consumption | not stated | private link data processed |
| Q-08 | same | Standard Data Processed - Egress | skuName `Standard` | 1 GB (tier 0 to 1M GB) | 0.0091 | Consumption | not stated | private link data processed |
| Q-08 | same | Fixed Private Endpoint T1 | skuName `Fixed Private Endpoint T1` | 1 Hour | 12.7615 | Consumption | not stated | not used (fixed-size option) |
| Q-08x | `productName eq 'Blob Features' ... Private Endpoint Premium` (Storage, armRegionName francecentral) | Private Endpoint Premium Hour Enabled | skuName `Private Endpoint Premium` | 1 | 0.5697 | Consumption | 2026-11-01 | not used (premium blob feature, not in design) |
| Q-09 | `serviceName eq 'Azure DNS' and productName eq 'Azure DNS' and skuName eq 'Private' and armRegionName eq ''` | Private Zone (tier 0) | skuName `Private` | 1 zone-month | 0.4558 | Consumption | 2019-12-01 | 3 private DNS zones per environment (tier 0 = first 25 zones) |
| Q-09 | same | Private Zone (tier 25) | skuName `Private` | 1 zone-month | 0.0912 | Consumption | 2019-12-01 | not reached (6 zones in total) |
| Q-09 | same | Private Queries | skuName `Private` | 1M queries | 0.3646 | Consumption | 2019-12-01 | DNS query volume (ASM-413) |
| Q-09x | `... skuName eq 'Private Resolver'` | Private Resolver Inbound Endpoint | skuName `Private Resolver` | 1 | 164.0764 | Consumption | 2026-12-01 | NOT in design (DNS Private Resolver, BUD-10 / DA-11), risk only |
| Q-10 | `armRegionName eq 'francecentral' and serviceName eq 'Storage' and productName eq 'General Block Blob v2' and skuName eq 'Hot LRS'` | Hot LRS Data Stored | Hot LRS | 1 GB/Month | 0.0175 | Consumption | not stated | tst invoices, function host storage |
| Q-10 | same | Hot LRS Write Operations | Hot LRS | 10K | 0.0538 | Consumption | not stated | write transactions (tst) |
| Q-10 | same | Hot Read Operations | Hot LRS | 10K | 0.0043 | Consumption | not stated | read transactions |
| Q-10 | same | All Other Operations | Hot LRS | 10K | 0.0043 | Consumption | not stated | other transactions |
| Q-10 | `... skuName eq 'Hot ZRS'` | Hot ZRS Data Stored | Hot ZRS | 1 GB/Month | 0.0219 | Consumption | not stated | prd invoices (ZRS, R23) |
| Q-10 | same | Hot ZRS Write Operations | Hot ZRS | 10K | 0.0672 | Consumption | not stated | prd write transactions |
| Q-10 | same | Hot ZRS Read Operations | Hot ZRS | 10K | 0.0043 | Consumption | not stated | prd read transactions |
| Q-10 | same | All Other Operations | Hot ZRS | 10K | 0.0043 | Consumption | not stated | prd other transactions |
| Q-11 | `armRegionName eq 'francecentral' and serviceName eq 'Key Vault'` | Operations | productName `Key Vault`, skuName `Standard` | 10K | 0.0273 | Consumption | 2015-08-01 | Key Vault operations (R19) |
| Q-12 | `armRegionName eq 'francecentral' and serviceName eq 'Log Analytics'` | Analytics Logs Data Ingestion (tier 0) | Analytics Logs | 1 GB | 0.0 | Consumption | not stated | first 5 GB per billing account free (tier 0 row) |
| Q-12 | same | Analytics Logs Data Ingestion (tier 5) | Analytics Logs | 1 GB (above 5 GB) | 2.5158 | Consumption | not stated | workspace ingestion (R14, R15) |
| Q-12 | same | Analytics Logs Data Retention | Analytics Logs | 1 GB/Month | 0.1094 | Consumption | not stated | not charged at 30 days retention (31 days included) |
| Q-12 | same | Analytics Logs Data Analyzed | Analytics Logs | 1 GB | 2.0965 | Consumption | not stated | not applicable to Analytics ingestion charges here (not in totals) |
| Q-13 | `armRegionName eq 'francecentral' and serviceName eq 'Azure Monitor'` | Standard Web Test Execution | productName `Standard Web Test` | 1 execution | 0.0006 | Consumption | not stated | availability test, every 5 min per location |
| Q-13 | same | Alerts Metric Monitored (tier 0) | productName `Alerts` | 1 per month | 0.0 | Consumption | not stated | first 10 metric alerts free (prd 8 metric, tst 1) |
| Q-13 | same | Alerts Metric Monitored (tier 10) | productName `Alerts` | 1 per month above 10 | 0.0912 | Consumption | not stated | not reached |
| Q-13 | same | Alerts Resource Monitored at 5 Minute Frequency | productName `Alerts` | 1 per month | 0.1367 | Consumption | not stated | log alerts at 5 min (vpn tunnel, Key Vault failures) |
| Q-13 | same | Alerts Resource Monitored at 15 Minute Frequency | productName `Alerts` | 1 per month | 0.0456 | Consumption | not stated | workspace cap alert at 60 min (lowest bucket used) |
| Q-13 | same | Alerts Resource Monitored at 1 Minute Frequency | productName `Alerts` | 1 per month | 0.2735 | Consumption | not stated | not used |
| Q-13 | same | Emails (tier 0) | productName `Emails` | 1 | 0.0 | Consumption | not stated | first 1000 e-mails free (action group) |
| Q-13 | same | Dynamic Threshold Log Alerts | productName `Dynamic Threshold Log Alerts` | 1 per month | 0.0 | Consumption | not stated | not used |
| Q-14 | `armRegionName eq 'francecentral' and serviceName eq 'Bandwidth'` | Standard Data Transfer Out (tier 0) | productName `Bandwidth - Routing Preference: Internet`, skuName `Standard` | 1 GB | 0.0 | Consumption | not stated | first 100 GB a month free |
| Q-14 | same | Standard Data Transfer Out (tier 100) | same | 1 GB (above 100 GB) | 0.0729 | Consumption | not stated | outbound above free allowance |
| Q-14 | same | Standard Data Transfer Out (tier 10100) | same | 1 GB | 0.0592 | Consumption | not stated | not reached |
| Q-14 | same | Standard Data Transfer In | productName `Rtn Preference: MGN`, skuName `Standard` | 1 GB | 0.0 | Consumption | not stated | inbound (copy into Azure) free |
| Q-16 | `armRegionName eq 'francecentral' and serviceName eq 'Application Gateway' and productName eq 'Application Gateway WAF v2'` | Standard Fixed Cost | skuName `Standard` | 1 Hour | 0.4102 | Consumption | not stated | WAF not in design (DA-12): risk only |
| Q-16 | same | Standard Capacity Units | skuName `Standard` | 1 Hour per unit | 0.0131 | Consumption | not stated | risk only |
| Q-17 | `serviceName eq 'Azure Monitor' ... productName eq 'Application Insights'` (App Insights list) | Multi-step Web Test / Enterprise rows | n/a | n/a | n/a | Consumption | n/a | not used: workspace-based Application Insights bills through the workspace (CE-A14) |
| Q-18 | `armRegionName eq 'francecentral' and priceType eq 'Reservation' and armSkuName eq 'SQLDB_GP_Compute_Gen5_2'` | none returned | n/a | n/a | n/a | n/a | n/a | first query returned no rows; the SQL rows came from Q-02 instead |

## Microsoft Learn and pricing-page statements used (read 2026-12-01)

| Ref | Source | Statement used |
|---|---|---|
| L-1 | `learn.microsoft.com/en-us/azure/azure-sql/database/service-tiers-sql-database-vcore?view=azuresql` (search excerpt) | In General Purpose and Business Critical you are charged for the maximum storage size configured. An extra 30 % of billable storage is added for the log file. A backup storage amount equal to the configured maximum data size is provided at no extra charge. |
| L-2 | `learn.microsoft.com/en-us/azure/azure-sql/database/serverless-tier-billing?view=azuresql` (search excerpt) | A paused serverless database has no compute bill. A database that is not paused bills at least max(minimum vCores, minimum memory GB / 3). Worked example: 0.5 minimum vCores with 2.1 GB minimum memory bills 0.7 vCores. |
| L-3 | `learn.microsoft.com/en-us/azure/azure-sql/database/automated-backups-overview?view=azuresql` (fetched) | The configured backup storage redundancy applies to both short-term (PITR) and long-term (LTR) backups. Geo-restore needs geo-redundant or geo-zone-redundant backup storage. Full backups weekly; differential every 12 or 24 hours; log about every 10 minutes. |
| L-4 | `learn.microsoft.com/en-us/azure/azure-monitor/logs/cost-logs` (fetched) | Analytics Logs ingestion is billed per GB and includes 31 days of analytics retention at no extra cost. Some tables are free (AzureActivity, Heartbeat, Usage, Operation). Commitment tiers apply to Analytics Logs only (not used). |
| L-5 | `azure.microsoft.com/en-in/pricing/details/monitor/` (search excerpt) | The first 5 GB per month per billing account in this tier are free. |
| L-6 | `learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/cost-usage` (search excerpt) | Features enabled by default (Activity log collection and alerting, platform metrics collection) do not incur a charge. Alerts are charged by the type and number of signals, the frequency, and the notification type. |
| L-7 | `azure.microsoft.com/en-ca/products/cost-management/` (search excerpt) | Microsoft Cost Management (budgets included) is available at no additional cost. |
| L-8 | `learn.microsoft.com/en-us/azure/app-service/overview-vnet-integration` (search excerpt) | VNet integration requires the Basic, Standard, Premium, Premium v2, Premium v3, Premium v4 or Elastic Premium tier. It has no charge beyond the plan price. B1 is therefore supported. |
| L-9 | `azure.microsoft.com/en-us/pricing/details/private-link/` (fetched) | Page shows no numbers in this render (`$-`). Not used for prices. Confirms that data processed is charged by traffic direction. |
| L-10 | `learn.microsoft.com/en-us/azure/azure-monitor/app/availability` (Application Insights availability tests, "Location population tags"), fetched 2026-12-01 (page dated 2026-09-28) | North Europe = `emea-gb-db3-azr`; France Central = `emea-fr-pra-edge`; West Europe = `emea-nl-ams-azr`. Display name from the table, not the id text (F-22). |

## Derived figures used in the model (not a price lookup)

| Item | Formula | Result (EUR) |
|---|---|---|
| P1 v3 monthly | 0.3045 x 730 | 222.29 (222.285 rounded half up) |
| B1 monthly | 0.0857 x 730 | 62.56 |
| SQL 2 vCore monthly | 0.3469 x 730 | 253.24 |
| SQL zone add-on monthly | 0.2081 x 730 | 151.91 |
| prd SQL storage | 100 GB x 1.3 = 130 GB x 0.2625 | 34.13 |
| tst SQL storage | 80 GB x 1.3 = 104 GB x 0.131 | 13.62 |
| Serverless active bill per hour | 0.7 vCore x 0.5945 | 0.4162 per hour |
| Serverless active bill at 60 / 200 / 730 h | hours x 0.41615 | 24.97 / 83.23 / 303.79 |
| Provisioned 1 vCore per month | 0.1734 x 730 | 126.58 |
| Crossover: serverless cost equals provisioned 1 vCore | 126.58 / 0.41615 (monthly provisioned 1 vCore ÷ serverless cost per active hour) | about 304 hours a month (304.2) |
| VPN gateway monthly | 0.1914 x 730 | 139.72 |
| Two connections monthly | 2 x 0.0137 x 730 | 20.00 |
| Public IP monthly | 0.0046 x 730 | 3.36 |
| Gateway set (gateway + IP + 2 connections) at 183 h / 730 h | 183 or 730 hours x rates | 40.88 / 163.08 |
| Private endpoints (4 per environment) | 4 x 730 x 0.0091 | 26.57 each environment |
| Web test prd | 3 locations x 8,760 executions x 0.0006 | 15.77 |
| Web test tst | 1 location x 8,760 x 0.0006 | 5.26 |
| LAW gross prd / tst base | 10 x 2.5158 / 3 x 2.5158 | 25.16 / 7.55 |
| LAW shared free allowance | -5 x 2.5158 | -12.58 |
| Reservation 1-year monthly, P1 v3 | 1996.2627 / 12 | 166.36 (saving 55.93) |
| Reservation 3-year monthly, P1 v3 | 4815.6419 / 36 | 133.77 (saving 88.52) |
| Reservation 1-year, SQL 2 vCore | 2 x 987.1929 / 12 | 164.53 (saving 88.71) |
| Reservation 3-year, SQL 2 vCore | 2 x 2050.9548 / 36 | 113.94 (saving 139.30) |
| Reservation 1-year, zone add-on 2 vCore | 2 x 592.4981 / 12 | 98.75 (saving 53.16) |
| Reservation 3-year, zone add-on 2 vCore | 2 x 1230.5729 / 36 | 68.37 (saving 83.55) |
| Migration copy, one-off (basis 189 GB = 55 + 134 GB, migration plan section 4.1; was 168 GB) | 189 GB x 0.0091 in; 189 GB x 0.0091 out (rollback read-out); (189 - 100) x 0.0729 egress if rolled back | 1.72 in; 8.21 rollback; 9.93 copy plus rollback; 29.78 (about 30) for three cycles |
| WAF v2 fixed (not in design) | 0.4102 x 730 + 0.0131 x 730 (1 capacity unit) | 299.45 + 9.56 = 309.01 |
| Private DNS Resolver inbound endpoint (not in design) | Q-09x | 164.08 |

## Notes

* Run-rate lines and one-off lines are kept apart. The copy cost above is one-off and outside the run-rate (ASM-303).
* Reservation figures are sensitivities only. They are outside the ASM-303 list-price basis and are not used in any verdict.
* No Dev/Test price is used for production; `tst` also uses production list prices because no Dev/Test subscription is assumed (CE-O7).
* Budget-risk flags are renamed BR-01 to BR-12 → BUD-01 to BUD-12 (same numbers, prefix only; F-17). The architect renames them in `docs/architecture/low-level-design.md` section 13 next.
