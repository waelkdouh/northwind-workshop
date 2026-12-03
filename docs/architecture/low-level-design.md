# Low-level design - Order Desk and `NorthwindOrders` on Azure (release `azure-r1`)

| Field | Value |
|---|---|
| Track / release | `track-azure` (BA-01), `azure-r1` (tag `product/azure-r1`); `prd` is a build-validated preview (plan conflict 1). **Scope note:** `azure-r1` itself delivers the `tst` foundation (`US-AZ-001` to `US-AZ-025`); the rest is proposed input for r2 and r3 (HLD section 1, DO-26) |
| Date / stage | 2026-12-01, target architecture, `depth=quick`, one recommended design |
| Author | Azure architect (squad) |
| Reads with | [high-level-design.md](high-level-design.md), [decision records](decisions/README.md), research `azure-r1-migration-blockers-research.md` (BLK-01 to BLK-23), plan `azure-r1-migration-plan.md` |
| Consumers | iac-author (Bicep, one-to-one from section 8), cost-manager (prices section 8, flags in section 13), migration runbook author |
| Hard limits | Nothing is deployed, no Azure sign-in, no resource created (ES-27). No secret appears here (NFR-05) |
| Status | Draft for review - every ADR it relies on is Proposed (nobody has approved) |

(source: ES-02, ES-08, ES-22, ES-23, ES-24, ES-25, ES-26, ES-38)

Plain-language terms (ES-01): **Bicep** is the Azure infrastructure-as-code language; **AVM** (Azure Verified Modules) are Microsoft-published Bicep modules; **NSG** (network security group) is a subnet firewall rule list; **private endpoint (PE)** gives an Azure service a private IP address inside the virtual network; **RBAC** is Azure role-based access control; **PITR** is point-in-time restore; **LTR** is long-term retention of backups; **UAI** is a user-assigned managed identity; **UPN** is the user principal name (the sign-in name).

Rule used in every table (ES-02, ES-03, ES-04): a row ends with its sources; a value not found in `knowledge-docs` is marked **ASSUMPTION** with an id `DA-nn` (list and owners in the HLD, section 11); an unanswered question is **OPEN** with an id `DO-nn` (HLD, section 12).

## 1. Diagrams

The pictures are generated from the scripts next to this file (ES-38). Rendered 2026-12-03 with `diagrams` 0.25.1 and Graphviz (see [README](README.md)).

| Picture | Script | What it shows |
|---|---|---|
| ![Low-level design: network, private endpoints, identities](low-level-design.png) | [low-level-design.py](low-level-design.py) | Virtual network, subnets, private endpoints, private DNS, managed identities and their roles, both VPN connections (Lyon and Antwerp), monitoring |
| ![StockPilot exchange sequence](low-level-design-exchange.png) | [low-level-design-exchange.py](low-level-design-exchange.py) | The export and import steps E1 to E6 and I1 to I4 of section 7 |

The overall picture is in the HLD: ![High-level design](high-level-design.png)

## 2. Naming (ES-23), exceptions and tags (ES-24)

Pattern `<abbreviation>-nw-<workload>-<environment>-<region>`; workload `orderdesk`; environments `tst`, `prd`; region `frc` (France Central, ES-20). Role qualifiers are placed after the workload (**ASSUMPTION DA-17**, owner Ahmed Benali). One naming module builds all names (US-AZ-003). Abbreviations follow the Microsoft list (ASM-513). (source: ES-23, ASM-513, US-AZ-003)

| Platform limit that breaks the pattern | Resource | Name used | Check |
|---|---|---|---|
| Storage account: lowercase letters and digits only, 3 to 24 characters, globally unique | R23, R24 | `stnworderdeskprdfrc` (19), `stnworderdesktstfrc` (19); `stnwfnhostprdfrc` (16), `stnwfnhosttstfrc` (16) | length and characters checked |
| Key Vault: letters, digits and hyphens, 3 to 24 characters, globally unique | R19 | `kv-nw-orderdesk-prd-frc` (23), `kv-nw-orderdesk-tst-frc` (23) | 23 <= 24 |
| SQL logical server: lowercase, 1 to 63, globally unique | R21 | `sql-nw-orderdesk-prd-frc` | ok |
| SQL database name is a child of the server; code and scripts use `NorthwindOrders` (BLK-23, CS-13) | R22 | `NorthwindOrders` in both environments (**ASSUMPTION DA-16**) | exception to ES-23 |
| Private DNS zones have fixed names | R11 to R13 | `privatelink.database.windows.net`, `privatelink.blob.core.windows.net`, `privatelink.vaultcore.azure.net` | fixed by Azure |
| `GatewaySubnet` must be called exactly that | R02 | `GatewaySubnet` | fixed by Azure |
| Web and function app host names (`<name>.azurewebsites.net`) are global | R29, R30 | `app-nw-orderdesk-prd-frc`, `func-nw-orderdesk-xchg-prd-frc` | add a short suffix if taken, at first deployment |

**Tags on every resource (ES-24, US-AZ-004):** `workload=orderdesk`, `environment=tst|prd`, `owner=<OPEN OPN-502, Ahmed Benali>`, `costCenter=<OPEN OPN-502, Marc Dubois>`. The two values are parameters until answered.

## 3. Network address plan

Ranges are placeholders (ASM-509); the Lyon and Antwerp ranges are **OPEN** (OPN-507, DO-06, owner Ahmed Benali) and must not overlap these. (source: ASM-509, OPN-507, ES-25, US-AZ-007, US-AZ-047)

| Item | `tst` | `prd` | Note |
|---|---|---|---|
| Virtual network | `10.250.0.0/16` | `10.251.0.0/16` | R02; Azure-provided DNS (ADR-003) |
| Lyon prefixes | parameter | parameter | **OPEN** OPN-507; static routes (BGP off) |
| Antwerp prefixes | parameter | parameter | **OPEN** OPN-507, DO-06 |
| Antwerp SFTP host | parameter (IP address); **default empty (`antwerpSftpHostIp = ''`) in both environments** | same | **OPEN** DO-01; used by NSG rule 120 and the exchange setting `Exchange__SftpHost`; **no rule 120 exists until a real address is set** |
| Lyon migration hosts (workstation, `NWFS01`) | parameter (/32 each); **default empty (`migrationHostPrefixes = []`)** | same | used by NSG rules on the PE subnet during the copy only; **rules 120 and 130 of R04 do not exist until real values are set** |

## 4. Subnet table

| Subnet | tst range | prd range | Size rationale | Delegation | NSG | Holds | Sources |
|---|---|---|---|---|---|---|---|
| `GatewaySubnet` | `10.250.255.0/27` | `10.251.255.0/27` | /27 is the recommended minimum for a VPN gateway; no NSG is allowed on it | none | none | R06 | US-AZ-008, US-AZ-047 |
| `snet-nw-orderdesk-web-<env>-frc` | `10.250.1.0/26` | `10.251.1.0/26` | App Service regional VNet integration needs one address per instance and a /28 minimum; /26 recommended so the plan can scale (**ASSUMPTION**, platform knowledge, owner Ahmed Benali) | `Microsoft.Web/serverFarms` | R03 | outbound side of R28, R29, R30 (one integration subnet per plan) | ES-21, US-AZ-010 |
| `snet-nw-orderdesk-pe-<env>-frc` | `10.250.2.0/27` | `10.251.2.0/27` | 4 private endpoints per environment (R20, R25, R26, R27) plus growth; /27 gives 27 usable addresses | none; private-endpoint network policies **Enabled** so the NSG applies | R04 | R20, R25, R26, R27 | ES-25, US-AZ-007, US-AZ-013 |
| Reserved `10.25x.3.0/28` | not created | not created | DNS Private Resolver inbound endpoint, only if DO-10 requires (ADR-003) | - | - | - | ADR-003 |
| Reserved `10.25x.4.0/24` | not created | not created | later workloads, for example the portal (BA-02) | - | - | - | ASM-10 |

## 5. NSG rules

Default Azure rules stay. Rules are added with these priorities; `<web>` and `<pe>` are the subnet ranges of section 4. (source: ES-25, NFR-05, C-03, US-AZ-007, US-AZ-009, US-AZ-048)

**R03 `nsg-nw-orderdesk-web-<env>-frc`** (web and exchange outbound)

| Priority | Name | Direction | Action | Protocol / port | Source | Destination | Purpose and source |
|---|---|---|---|---|---|---|---|
| 100 | `Allow-Sql-To-Pe` | Out | Allow | TCP 1433 | `<web>` | `<pe>` | App and exchange to the database private endpoint (ES-25) |
| 110 | `Allow-Https-To-Pe` | Out | Allow | TCP 443 | `<web>` | `<pe>` | Blob, host storage, Key Vault private endpoints |
| 120 | `Allow-Sftp-To-Antwerp` | Out | Allow | TCP 22 | `<web>` | Antwerp SFTP host /32 | Exchange file transfer over the dedicated tunnel (US-AZ-009, CS-10) |
| 130 | `Allow-Https-To-Internet` | Out | Allow | TCP 443 | `<web>` | `Internet` | Entra sign-in, Application Insights, platform services (**ASSUMPTION DA-28**: later narrow to service tags) |
| 4000 | `Deny-Vnet-Other` | Out | Deny | any | `<web>` | `VirtualNetwork` | Blocks every other private destination, including Lyon prefixes learned over the VPN (rules 100 to 120 come first) |
| 4000 | `Deny-All-Inbound` | In | Deny | any | any | any | The integration subnet receives no inbound traffic |

**R04 `nsg-nw-orderdesk-pe-<env>-frc`** (private endpoints)

| Priority | Name | Direction | Action | Protocol / port | Source | Destination | Purpose and source |
|---|---|---|---|---|---|---|---|
| 100 | `Allow-Sql-From-Web` | In | Allow | TCP 1433 | `<web>` | `<pe>` | App and exchange to SQL |
| 110 | `Allow-Https-From-Web` | In | Allow | TCP 443 | `<web>` | `<pe>` | App and exchange to storage and Key Vault |
| 120 | `Allow-Sql-From-Lyon-Migration` | In | Allow | TCP 1433 | migration workstation /32 | `<pe>` | Database copy; **rule exists only during the copy windows** (parameter, ADR-014) |
| 130 | `Allow-Https-From-Lyon-Copy` | In | Allow | TCP 443 | migration workstation /32 and `NWFS01` /32 | `<pe>` | Invoice copy to Blob (ADR-006); same parameter |
| 4000 | `Deny-All-Inbound` | In | Deny | any | any | any | Nothing else reaches a private endpoint |

The VPN gateway subnet has no NSG. The Antwerp tunnel can carry only what these rules and the gateway routes allow: one host, one port.

**As built (review fix F-27, Bicep change record 8.1):** a rule that needs a real address is generated **only when its parameter is non-empty**. `antwerpSftpHostIp` and `migrationHostPrefixes` default to empty in `tst.bicepparam` and `prd.bicepparam`, so **rule 120 of R03 (`Allow-Sftp-To-Antwerp`) and rules 120 and 130 of R04 do not exist after a deployment with the defaults**: the exchange cannot reach Antwerp and no migration host can reach the private endpoints until real values are set (DO-01, DO-06, ADR-014: copy windows only). A placeholder address never becomes a live rule.

## 6. DNS flow, including across the VPN

(source: ES-25, ADR-003, DA-11, plan conflict 14)

| Step | Who asks | Question | Answer | Path |
|---|---|---|---|---|
| 1 | Web app or exchange (inside `snet-...-web`) | `sql-nw-orderdesk-prd-frc.database.windows.net` | CNAME to `sql-nw-orderdesk-prd-frc.privatelink.database.windows.net`, then the A record `10.251.2.x` from the private zone R11 | Azure-provided DNS of the VNet; the zone is linked to the VNet |
| 2 | Same | Blob and Key Vault names | A records in R12 and R13 (`10.251.2.y`, `10.251.2.z`) | same |
| 3 | Same, connecting | `10.251.2.x:1433` | traffic stays inside the VNet; NSG rules 100 and 110 | private link to the database |
| 4 | Exchange, connecting to Antwerp | SFTP host **IP address** from the setting | routed by the VNet integration (private traffic) to the gateway R06, then the Antwerp tunnel R10 | no DNS needed; **ASSUMPTION:** Antwerp uses private (RFC 1918) addresses, otherwise route-all is enabled (DO-06) |
| 5 | Lyon migration workstation, during the copy | the SQL and Blob names | **hosts-file entries** map each name to its private-endpoint IP (`10.251.2.x`, `10.251.2.y`); Lyon DNS is not changed | Lyon firewall, tunnel R09, gateway R06, PE subnet; NSG rules 120 and 130 |
| 6 | `NWFS01`, during the invoice copy | the Blob name | hosts-file entry on `NWFS01` | same |
| 7 | Azure to Lyon | names of Lyon hosts | not needed: Azure uses IP addresses (`NWSQL01` is only a source for the Lyon-side tool) | no resolver |

Trigger to add a **DNS Private Resolver** (reserved /28 `10.25x.3.0/28`, parameter `deployDnsResolver=false`): more than a handful of Lyon clients need the private names, for example direct database readers (**OPEN** DO-10). It is a **budget risk** line if added.

## 7. StockPilot exchange: data-flow sequence

(source: BR-04, BR-13, C-03, CS-10, NFR-05, NFR-06, NFR-08, BLK-15 to BLK-21, ADR-004, ADR-005, US-AZ-009, US-AZ-034 to US-AZ-039, US-AZ-063)

**Schedules (parameters in app settings, evaluated in `Romance Standard Time`, ADR-011):**

| Parameter | Intraday mode (target, **DA-01**) | Cut-over parity mode (first night, ASM-308) | Allowed |
|---|---|---|---|
| `Exchange__ExportSchedule` | `0 */15 * * * *` (:00 :15 :30 :45) | `0 0 2 * * *` (02:00) | any NCRONTAB; 5 to 60 minutes |
| `Exchange__ImportSchedule` | `0 5-59/15 * * * *` (:05 :20 :35 :50) | `0 30 2 * * *` (02:30, after the warehouse writes `shipments.csv`; **OPEN** with Pieter Janssens, RO-02) | same |
| `Exchange__Enabled` | `true` | `false` until 11:30 on cut-over Sunday, then `true` | boolean |
| `Exchange__ExportFileNamePattern` | `orders_{yyyyMMddHHmm}.csv` (**OPEN** RO-03) | `orders_{yyyyMMdd}.csv` (today's name) | pattern |
| `Exchange__AuditMode` | `fixed` | `fixed` (or `legacy` if the owner decides, ADR-005) | `fixed` or `legacy` |

**Default as built (reconciled 2026-12-01):** the Bicep parameter `exchangeEnabled` is **`false` by default in both environments** (`tst` until a rehearsal, `prd` until 11:30 on cut-over Sunday); `false` also disables the three exchange log alerts, otherwise the heartbeat alert would fire all day. Both environments carry the cut-over parity schedules and file name as defaults; intraday only after RO-07 and RO-09 are answered. The `ExchangeFileRejected` event name in the rejected-file alert is not defined by this design: **OPEN**, owner Ahmed Benali, to confirm with the .NET track.

**Cut-over steps for `dbo.ExchangeFile` (reconciled 2026-12-01; plan step CO-10, ADR-014 decision 6).** Run by the named DBA after the copy and before go/no-go 2, from a script, rehearsed in `tst`:

| Step | Action | Check |
|---|---|---|
| X1 | `CREATE TABLE dbo.ExchangeFile` (direction, name, SHA-256 hash, row count, status, times; DA-22) and grant the `nw_exchange` role its rights (section 11) | Table exists; contained user can `SELECT` it |
| X2 | Seed it with the **names and SHA-256 hashes of the last on-premises files**: `orders_<yyyymmdd>.csv` of the 02:00 run on cut-over Sunday (direction Out, status `Committed`) and the last `shipments.csv` read by the old job (direction In, status `Committed`) | Row count 2 (or as found); import step I2 skips the old `shipments.csv` instead of re-reading it as new |
| X3 | Leave `Exchange__Enabled=false` until 11:30 (CO-20); never both owners (ADR-014 decision 5) | Written check at 11:30 |

**First nights after cut-over (reconciled 2026-12-01; US-AZ-063).** Nobody confirms orders on the cut-over Sunday, so the **first Monday 02:00 export is empty by design** (0 rows, heartbeat event present). The **first export with real orders is Tuesday 1 June 02:00** (for a 30 May cut-over). The Monday import at 02:30 may read a real `shipments.csv`. Hypercare checks both nights; a fallback Sunday follows the same two-night rule. The parity import time (02:30) versus the on-premises single 02:00 job is **OPEN** (RO-02, owner Pieter Janssens).

**Export, step by step (function `ExportOrders`)**

| Step | Time | Action | Failure handling |
|---|---|---|---|
| E0 | each tick | Timer fires on the single instance; take the database application lock `nw-exchange-export` | If the lock is held, log and stop (another run is active) |
| E1 | +0 s | Finish any unfinished earlier run: an `ExchangeFile` row (direction Out) in status `Staged` or `Uploaded` with no commit is completed first, for its own order ids only (steps E4/E5) | Never builds a second file for the same orders |
| E2 | +1 s | Read orders with `Status = 1` (Confirmed) and `ExportedToStockPilot IS NULL`, with their lines, through the exchange identity over the SQL private endpoint | SQL error: retry 3 times, 2 minutes apart; then alert |
| E3 | +2 s | If there are none: log `ExchangeExportSucceeded` with 0 rows and stop (no empty file, **ASSUMPTION DA-20**, owner Pieter Janssens) | - |
| E4 | +3 s | Build `OrderNumber;LineNumber;Sku;Quantity;DeliveryAddress`, no header (ASM-506), explicit encoding (RO-03); compute SHA-256; write the staged copy to blob `exchange/out/<yyyy>/<MM>/<file>`; insert `ExchangeFile` (Out, name, hash, rows, `Staged`) | Blob failure: nothing is sent, nothing is marked; next tick retries |
| E5 | +5 s | Read `sftp-antwerp-private-key` through the Key Vault reference; open SFTP to the Antwerp host (host key pinned); upload `<file>.part`, rename to `<file>` (**ASSUMPTION DA-19**: the server supports rename), compare the size; set `ExchangeFile` to `Uploaded` | Connection or rename failure: file stays `.part`; status stays `Staged`; retry; alert |
| E6 | +10 s | **One SQL transaction:** `UPDATE Orders SET Status = 2, ExportedToStockPilot = <now, local, passed in> WHERE Id IN (<ids in the file>) AND Status = 1 AND ExportedToStockPilot IS NULL`; insert an `OrderAudit` row `Status:Picking` per changed order (`ChangedBy = 'OrderDesk.Exchange'`, BLK-19 b); set `ExchangeFile` to `Committed`; release the lock | Commit failure: status `Uploaded`; E1 of the next tick completes it |
| E7 | +11 s | Emit the Application Insights event `ExchangeExportSucceeded` (rows, orders, duration) | Missing event for 60 minutes raises the alert (ASM-505) |

**Import, step by step (function `ImportShipments`)**

| Step | Time | Action | Failure handling |
|---|---|---|---|
| I0 | each tick | Timer fires; take the lock `nw-exchange-import` | as E0 |
| I1 | +1 s | SFTP list `in/shipments.csv`; if absent, log `ExchangeImportSucceeded` with 0 files and stop | Connection failure: retry, alert |
| I2 | +2 s | Download; compute SHA-256; if `ExchangeFile` already holds this hash as `Committed` (direction In), skip (the file is unchanged or repeated) | The remote file is **never moved or deleted** (RO-03) |
| I3 | +3 s | Write the staged copy to blob `exchange/in/<yyyy>/<MM>/<dd>/shipments_<utc>_<hash8>.csv`; insert `ExchangeFile` (In, `Staged`) | - |
| I4 | +4 s | Validate: header row, `;` delimiter, three columns, order number format, date parses | Invalid: status `Rejected`, nothing applied, alert; the staged copy stays |
| I5 | +5 s | **One SQL transaction:** load the rows as a table-valued parameter; `UPDATE Orders SET Status = 3 OUTPUT inserted.Id ... WHERE Status = 2 AND OrderNumber COLLATE French_CI_AS IN (...)`; insert one `OrderAudit` row `Status:Shipped` (`ChangedBy = 'StockPilot'`) **per changed order only** (ASM-511, BLK-19 c); set `ExchangeFile` to `Committed` with counts (rows, changed, unknown numbers); release the lock | Failure: roll back; retry; alert |
| I6 | +6 s | Emit `ExchangeImportSucceeded` | as E7 |

**Idempotency:** E1 completes an unfinished run instead of repeating it; I2 skips a hash already committed; the status filters make a repeated file change nothing. **Failure alerts:** any failed run, the missing heartbeat (60 minutes), a rejected file, a down Antwerp tunnel, plan CPU (section 12). **What determines freshness:** the interval above plus StockPilot's own write and read schedule (**OPEN DO-02**, owners Pieter Janssens and Ahmed Benali). **Never both jobs:** the on-premises SQL Agent job and the Windows sync task are disabled before `Exchange__Enabled` is set to `true` (ADR-014).

## 8. Resource table (authoritative for the Bicep author and the cost-manager)

One row per resource, shared by `tst` and `prd`; every `<env>` is `tst` or `prd`, region `frc`. The table is split in four parts that share the resource id (R01 to R36). `tst` is the minimum that runs the same services (ASM-305). A line marked **[BUD-nn]** is a budget-risk flag listed in section 13 (renamed from BR-nn on 2026-12-01 because `BR-` is the business-requirement scheme, review fix F-17; same numbers). (source: ES-20 to ES-26, C-04, ASM-305, ASM-307, ASM-513)

### 8.1 Names and types

| ID | Name `prd` | Name `tst` | Resource type |
|---|---|---|---|
| R01 | `rg-nw-orderdesk-prd-frc` | `rg-nw-orderdesk-tst-frc` | `Microsoft.Resources/resourceGroups` |
| R02 | `vnet-nw-orderdesk-prd-frc` | `vnet-nw-orderdesk-tst-frc` | `Microsoft.Network/virtualNetworks` (with the three subnets of section 4) |
| R03 | `nsg-nw-orderdesk-web-prd-frc` | `nsg-nw-orderdesk-web-tst-frc` | `Microsoft.Network/networkSecurityGroups` |
| R04 | `nsg-nw-orderdesk-pe-prd-frc` | `nsg-nw-orderdesk-pe-tst-frc` | `Microsoft.Network/networkSecurityGroups` |
| R05 | `pip-nw-orderdesk-vgw-prd-frc` | `pip-nw-orderdesk-vgw-tst-frc` (conditional) | `Microsoft.Network/publicIPAddresses` |
| R06 | `vgw-nw-orderdesk-prd-frc` | `vgw-nw-orderdesk-tst-frc` (conditional) | `Microsoft.Network/virtualNetworkGateways` |
| R07 | `lgw-nw-orderdesk-lyon-prd-frc` | `lgw-nw-orderdesk-lyon-tst-frc` (conditional) | `Microsoft.Network/localNetworkGateways` |
| R08 | `lgw-nw-orderdesk-antwerp-prd-frc` | `lgw-nw-orderdesk-antwerp-tst-frc` (conditional) | `Microsoft.Network/localNetworkGateways` |
| R09 | `vcn-nw-orderdesk-lyon-prd-frc` | `vcn-nw-orderdesk-lyon-tst-frc` (conditional) | `Microsoft.Network/connections` |
| R10 | `vcn-nw-orderdesk-antwerp-prd-frc` | `vcn-nw-orderdesk-antwerp-tst-frc` (conditional) | `Microsoft.Network/connections` |
| R11 | `privatelink.database.windows.net` (in R01 prd) | same name (in R01 tst) | `Microsoft.Network/privateDnsZones` + `virtualNetworkLinks` |
| R12 | `privatelink.blob.core.windows.net` | same | `Microsoft.Network/privateDnsZones` + link |
| R13 | `privatelink.vaultcore.azure.net` | same | `Microsoft.Network/privateDnsZones` + link |
| R14 | `log-nw-orderdesk-prd-frc` | `log-nw-orderdesk-tst-frc` | `Microsoft.OperationalInsights/workspaces` |
| R15 | `appi-nw-orderdesk-prd-frc` | `appi-nw-orderdesk-tst-frc` | `Microsoft.Insights/components` |
| R16 | `id-nw-orderdesk-web-prd-frc` | `id-nw-orderdesk-web-tst-frc` | `Microsoft.ManagedIdentity/userAssignedIdentities` |
| R17 | `id-nw-orderdesk-xchg-prd-frc` | `id-nw-orderdesk-xchg-tst-frc` | `Microsoft.ManagedIdentity/userAssignedIdentities` |
| R18 | `id-nw-orderdesk-deploy-prd-frc` | `id-nw-orderdesk-deploy-tst-frc` | `Microsoft.ManagedIdentity/userAssignedIdentities` + `federatedIdentityCredentials` |
| R19 | `kv-nw-orderdesk-prd-frc` | `kv-nw-orderdesk-tst-frc` | `Microsoft.KeyVault/vaults` |
| R20 | `pep-nw-orderdesk-kv-prd-frc` | `pep-nw-orderdesk-kv-tst-frc` | `Microsoft.Network/privateEndpoints` (+ DNS zone group) |
| R21 | `sql-nw-orderdesk-prd-frc` | `sql-nw-orderdesk-tst-frc` | `Microsoft.Sql/servers` |
| R22 | `NorthwindOrders` (on R21 prd) | `NorthwindOrders` (on R21 tst) | `Microsoft.Sql/servers/databases` (+ backup policies) |
| R23 | `stnworderdeskprdfrc` | `stnworderdesktstfrc` | `Microsoft.Storage/storageAccounts` (+ blob service, containers `invoices`, `exchange`, lifecycle policy) |
| R24 | `stnwfnhostprdfrc` | `stnwfnhosttstfrc` | `Microsoft.Storage/storageAccounts` (function host storage) |
| R25 | `pep-nw-orderdesk-sql-prd-frc` | `pep-nw-orderdesk-sql-tst-frc` | `Microsoft.Network/privateEndpoints` (+ DNS zone group) |
| R26 | `pep-nw-orderdesk-blob-prd-frc` | `pep-nw-orderdesk-blob-tst-frc` | `Microsoft.Network/privateEndpoints` (+ DNS zone group) |
| R27 | `pep-nw-orderdesk-fnhost-prd-frc` | `pep-nw-orderdesk-fnhost-tst-frc` | `Microsoft.Network/privateEndpoints` (+ DNS zone group) |
| R28 | `asp-nw-orderdesk-prd-frc` | `asp-nw-orderdesk-tst-frc` | `Microsoft.Web/serverfarms` |
| R29 | `app-nw-orderdesk-prd-frc` | `app-nw-orderdesk-tst-frc` | `Microsoft.Web/sites` (Windows web app) + `config/authsettingsV2` |
| R30 | `func-nw-orderdesk-xchg-prd-frc` | `func-nw-orderdesk-xchg-tst-frc` | `Microsoft.Web/sites` (kind `functionapp`) |
| R31 | `avail-nw-orderdesk-prd-frc` | `avail-nw-orderdesk-tst-frc` | `Microsoft.Insights/webtests` (standard test) |
| R32 | `ag-nw-orderdesk-prd-frc` | `ag-nw-orderdesk-tst-frc` | `Microsoft.Insights/actionGroups` |
| R33 | `alert-nw-orderdesk-<name>-prd-frc` (list in section 12) | `...-tst-frc` | `Microsoft.Insights/metricAlerts`, `scheduledQueryRules` |
| R34 | `apr-nw-orderdesk-bizhours-prd-frc` | `apr-nw-orderdesk-bizhours-tst-frc` | `Microsoft.AlertsManagement/actionRules` (alert processing rule) |
| R35 | `bud-nw-orderdesk-prd-frc` | `bud-nw-orderdesk-tst-frc` | `Microsoft.Consumption/budgets` |
| R36 | role assignments (section 11), diagnostic settings (section 12) and, as built, two **policy assignments** at resource-group scope (section 11, "Governance guardrails") | same | `Microsoft.Authorization/roleAssignments`, `Microsoft.Insights/diagnosticSettings`, `Microsoft.Authorization/policyAssignments` |

### 8.2 Size, capacity and key settings

| ID | `prd` SKU / size / capacity | `tst` SKU / size / capacity | Key settings (both unless stated) | Budget |
|---|---|---|---|---|
| R01 | - | - | location `francecentral`; the four tags; **created by a one-time subscription-scope step** `infra/azure/orderdesk/<env>/resource-group.bicep`, then `main.bicep` deploys at resource-group scope (ADR-012 decision 3, ADR-015) | - |
| R02 | `10.251.0.0/16` | `10.250.0.0/16` | three subnets (section 4); no DDoS protection plan (**ASSUMPTION**, default infrastructure protection, owner Ahmed Benali) | - |
| R03, R04 | - | - | rules of section 5 | - |
| R05 | Standard, static, IPv4, zones 1, 2, 3 | same (conditional on `deployVpnGateway`) | zone-redundant because VpnGw1AZ needs it; **as built the gateway module creates this public IP itself**, named by `primaryPublicIPName` (first-deployment check) | **[BUD-07]** |
| R06 | **VpnGw1AZ**, route-based, Generation 1, active-passive, BGP off | same SKU, **conditional**: `deployVpnGateway=false` by default; on during rehearsal windows | up to 30 tunnels, 650 Mbps (Microsoft Learn); enough for the 100 Mbit/s planning stand-in (ASM-503, **DA-09**) | **[BUD-01] [BUD-02]** |
| R07, R08 | - | - | `gatewayIpAddress` and `addressPrefixes` are parameters (**OPEN** OPN-507, DO-06) | - |
| R09, R10 | - | - | IPsec, IKEv2, shared key from Key Vault secrets `vpn-psk-lyon` and `vpn-psk-antwerp` (ADR-016); **as built, the connections are created only when `vpn.keyVaultResourceId` points to a vault that holds both keys** (empty in both parameter files, so none is deployed yet; owner Ahmed Benali, before `azure-r2`); Lyon connection removed after cut-over (US-AZ-066); Antwerp connection dedicated, not via Lyon (US-AZ-009) | - |
| R11 to R13 | - | - | linked to R02, auto-registration off; one set per environment | small |
| R14 | PerGB2018, retention 30 days, daily cap 2 GB | PerGB2018, retention 30 days, daily cap 0.5 GB | ingestion assumptions **DA-14**: prd 5 / 10 / 30 GB a month (low / base / high), tst 1 / 3 / 8 | **[BUD-06]** |
| R15 | web, workspace-based to R14 | same | connection string not a secret (**DA-13**) | within R14 |
| R16 to R18 | - | - | R18 federated credential: issuer, subject, audience as parameters (ADR-015) | - |
| R19 | Standard; soft delete 90 days; **purge protection on** | Standard; soft delete 7 days; purge protection off | RBAC authorization; public access disabled; bypass AzureServices and `enabledForTemplateDeployment` (**DA-29**) | - |
| R20, R25, R26, R27 | one private endpoint each (4) | one each (4) | group ids: `vault`, `sqlServer`, `blob`, `blob`; subnet `snet-...-pe-...` | **[BUD-05]** (8 in total) |
| R21 | logical server | logical server | Entra-only authentication; Entra administrator group `sg-nw-orderdesk-sql-admins` (**DA-23**); minimum TLS 1.2; public network access Disabled; auditing to R14 | - |
| R22 | **General Purpose, standard-series, 2 vCores, zone-redundant**, max size **100 GB** | **General Purpose serverless**, 0.5 to 2 vCores, auto-pause 60 minutes, max size **80 GB**, not zone-redundant | collation `French_CI_AS`; compatibility level as found on `NWSQL01` (120, **DA-27**), **set by a post-deployment T-SQL step after the copy, not by Bicep** (no ARM property exists; same step as the contained users, section 11); backups per section 14; license type `LicenseIncluded` (Azure Hybrid Benefit **OPEN** DO-25, owner Marc Dubois) | **[BUD-03] [BUD-09]** |
| R23 | StorageV2, Standard **ZRS**, Hot | StorageV2, Standard **LRS**, Hot | shared-key access **disabled**; public network access Disabled; TLS 1.2; blob public access off; soft delete 14 days (blobs and containers, **DA-25**); containers `invoices`, `exchange`; lifecycle on `exchange`: Cool after 90 days, delete after 7 years (2,557 days, **DA-25**) | **[BUD-08]** |
| R24 | StorageV2, Standard LRS | same | function host storage; shared-key access disabled; public access Disabled | small |
| R28 | Windows **Premium v3 P1v3**, 1 instance (2 vCPU, 8 GB), not zone-redundant | Windows **Basic B1**, 1 instance (1 vCore, 1.75 GB) | ASM-305; zone redundancy needs 2 instances (ADR-009) | **[BUD-04]** |
| R29 | on R28 | on R28 | HTTPS only; min TLS 1.2; FTPS and basic publishing credentials disabled; Always On; HTTP/2; client affinity on; health check `/health`; VNet integration to `snet-...-web-...` with private traffic routed; runtime parameter `webRuntime` (`netframework-4.8` stand-in or `net10.0`); Entra authentication, require authentication, excluded path `/health`; `WEBSITE_TIME_ZONE`; settings per section 10 | in R28 |
| R30 | on R28 (no extra compute) | on R28 | `functionapp` Windows, isolated worker `net10.0` (**DA-30**); HTTPS only; Always On; no HTTP trigger exposure (default deny on the main site); same integration subnet; `Exchange__*` settings per section 10 | in R28 |
| R31 | standard test, GET `https://<host>/health`, every 5 minutes, 3 European locations, timeout 30 s | same, 1 location (minimum) | location ids as built: `emea-fr-pra-edge` (France Central), `emea-nl-ams-azr` (West Europe), `emea-gb-db3-azr` (**North Europe**, per the Microsoft Learn "Location population tags" table; cost estimate D7 reads it the same way; the earlier United Kingdom reading is withdrawn). Probes hold no data, so ES-20 is not breached by a probe location. Portal read-back of the ids on first deployment is still **OPEN** (owner Ahmed Benali) | small |
| R32 | e-mail receivers (parameter, **OPEN** DO-18) | same | common alert schema | - |
| R33 | list in section 12 | same, fewer | thresholds are stand-ins (**DA-31**) | small |
| R34 | business-hours processing rule | same | see section 12 | - |
| R35 | budget amount parameter (from D5, **OPEN** DO-16); notifications at 50 %, 80 %, 100 % (ASM-516) | same | US-AZ-060 is r3; defined now as design | - |
| R36 | - | - | see sections 11 and 12 | - |

### 8.3 Connectivity, security, diagnostics

| ID | Subnet | Private endpoint + private DNS zone | RBAC (identity to role, scope) | Diagnostics to R14 |
|---|---|---|---|---|
| R02 | holds all subnets | - | deploy identity: Contributor on R01 | `VMProtectionAlerts` not used; metrics only |
| R03, R04 | attached to `snet-...-web-...` and `snet-...-pe-...` | - | - | `NetworkSecurityGroupEvent`, `NetworkSecurityGroupRuleCounter` |
| R05 | - | - | - | all logs and metrics |
| R06 | `GatewaySubnet` | - | - | `GatewayDiagnosticLog`, `TunnelDiagnosticLog`, `RouteDiagnosticLog`, `IKEDiagnosticLog`, all metrics |
| R09, R10 | via R06 | - | - | metrics (tunnel status, bytes) |
| R11 to R13 | - | - | - | none (no diagnostics category) |
| R14, R15 | - | - | operators group: `Log Analytics Reader`, `Monitoring Reader` on R01 | R15 telemetry flows to R14 |
| R16 to R18 | - | - | see section 11 | - |
| R19 | PE in `snet-...-pe-...` (R20) | `privatelink.vaultcore.azure.net` (R13) | web and exchange identities: `Key Vault Secrets User`; break-glass group: `Key Vault Secrets Officer` | `AuditEvent`, `AzurePolicyEvaluationDetails`, all metrics |
| R21, R22 | PE R25 | `privatelink.database.windows.net` (R11) | database users from R16 and R17 (T-SQL, section 11) | server auditing (`SQLSecurityAuditEvents`), database `Errors`, `Timeouts`, `Blocks`, `Deadlocks`, `SQLInsights`, all metrics |
| R23 | PE R26 | `privatelink.blob.core.windows.net` (R12) | R16: `Storage Blob Data Reader` on container `invoices`; R17: `Storage Blob Data Contributor` on container `exchange`; finance writer: `Storage Blob Data Contributor` on `invoices` (principal **OPEN** DO-07) | blob service `StorageRead`, `StorageWrite`, `StorageDelete`, all metrics |
| R24 | PE R27 | `privatelink.blob.core.windows.net` (R12) | R17: `Storage Blob Data Owner` on R24 | blob service logs and metrics |
| R28 | - | - | - | all metrics |
| R29 | VNet integration into the web subnet | none (public inbound behind Entra sign-in, ADR-001) | identity R16 (user-assigned) | `AppServiceHTTPLogs`, `AppServiceConsoleLogs`, `AppServiceAppLogs`, `AppServiceAuditLogs`, `AppServicePlatformLogs`, `AppServiceAuthenticationLogs`, all metrics |
| R30 | same integration subnet | none (no inbound) | identity R17 | `FunctionAppLogs`, all metrics |
| R31 to R35 | - | - | - | activity log of R01 to R14: a **subscription-level** diagnostic setting, **not authored** in the resource-group Bicep (outside its scope; an administrator or a subscription-scope step adds it; **OPEN**, owner Ahmed Benali) |

### 8.4 Module and stories realised

AVM (Azure Verified Modules) **as actually pinned in `infra/azure/orderdesk/`** (Bicep change record sections 2 and 8, verified by compiling on 2026-12-01 with Bicep CLI 0.49.2; **compile-validated only, nothing deployed**). AVM is used for **21 resource kinds**; ASM-307 (owner Ahmed Benali) stays valid for versions: they are pinned by the iac-author and re-checked on each upgrade.

| ID | AVM module (`br/public:avm/...`) and pin | Stories realised | Sources |
|---|---|---|---|
| R01 | `res/resources/resource-group` 0.4.4 | US-AZ-001, US-AZ-002, US-AZ-004, US-AZ-005 | ES-20, ES-24, NFR-03 |
| R02 | `res/network/virtual-network` 0.10.2 | US-AZ-007, US-AZ-047 | ES-25 |
| R03, R04 | `res/network/network-security-group` 0.5.4 | US-AZ-007 | ES-25 |
| R05, R06 | `res/network/virtual-network-gateway` 0.12.0 (creates R05 itself) | US-AZ-008, US-AZ-009, US-AZ-047, US-AZ-048 | C-01, C-03, CS-09 |
| R07, R08 | `res/network/local-network-gateway` 0.4.0 | US-AZ-008, US-AZ-009 | CS-09, CS-10 |
| R09, R10 | `res/network/connection` 0.1.7 (key through a `@secure()` parameter) | US-AZ-008, US-AZ-009, US-AZ-048, US-AZ-066 | C-03, NFR-05 |
| R11 to R13 | `res/network/private-dns-zone` 0.8.1 | US-AZ-007 | ES-25 |
| R14 | `res/operational-insights/workspace` 0.16.2 | US-AZ-018, US-AZ-055 | ES-26 |
| R15 | `res/insights/component` 0.8.0 | US-AZ-019, US-AZ-055 | ES-26 |
| R16 to R18 | `res/managed-identity/user-assigned-identity` 0.6.0 (R18 with a federated credential) | US-AZ-014, US-AZ-052, US-AZ-053, US-AZ-038, US-AZ-025 | NFR-05, ES-17, ES-25 |
| R19, R20 | `res/key-vault/vault` 0.15.0 (private endpoint, diagnostics and roles inside the module) | US-AZ-013, US-AZ-052 | NFR-05, ES-25 |
| R21, R22, R25 | `res/sql/server` 0.23.2 (database, backups, auditing and private endpoint inside the module) | US-AZ-028, US-AZ-044, US-AZ-046, US-AZ-053, US-AZ-058 | NFR-05, NFR-06, NFR-08, ES-25 |
| R23, R24, R26, R27 | `res/storage/storage-account` 0.33.3 (private endpoints inside the module; called twice) | US-AZ-041, US-AZ-035 | NFR-05, ES-25, CS-08 |
| R28 | `res/web/serverfarm` 0.7.1 | US-AZ-010, US-AZ-049, US-AZ-051 | ES-21, CS-06 |
| R29, R30 | `res/web/site` 0.24.1 (app settings, connection strings and `authsettingsV2` through `configs`) | US-AZ-010, US-AZ-011, US-AZ-012, US-AZ-016, US-AZ-017, US-AZ-049, US-AZ-050, US-AZ-054, US-AZ-035 to US-AZ-039 | ES-21, NFR-04, BR-13, BR-04 (BA-02), C-03, CS-10 |
| R31 | `res/insights/webtest` 0.3.2 | US-AZ-020, US-AZ-056 | NFR-01 |
| R32 | `res/insights/action-group` 0.8.0 | US-AZ-020, US-AZ-039, US-AZ-056, US-AZ-057 | NFR-01, ES-26 |
| R33 | `res/insights/metric-alert` 0.4.1, `res/insights/scheduled-query-rule` 0.6.1 | US-AZ-020, US-AZ-039, US-AZ-056, US-AZ-057 | NFR-01, ES-26 |
| R34 | `res/alerts-management/action-rule` 0.2.4 | US-AZ-020, US-AZ-056 | NFR-01 |
| R35 | `res/consumption/budget/rg-scope` 0.1.0 | US-AZ-060 (design) | C-04, ES-24 |
| R36 | role assignments inside each AVM module's `roleAssignments`; **plain** in `rbac-rg.bicep` and `policy-guardrails.bicep` (see below) | US-AZ-014, US-AZ-025, US-AZ-041, US-AZ-053 | NFR-05, ES-25 |

**Plain declarations that remain, with their technical reasons** (exception request **OPEN-F08**, owner Ahmed Benali; asks either to approve them as an exception to ES-22 or to adopt the pattern modules `ptn/authorization/policy-assignment` and `ptn/authorization/resource-role-assignment`):

| Plain resource | Technical reason |
|---|---|
| Role assignments in `modules/rbac-rg.bicep` (deploy identity, operators group) | The catalog has no `res` module for a role assignment; only a pattern (`ptn`) module exists. All other role assignments go through the AVM modules' `roleAssignments` parameter |
| Policy assignments in `modules/policy-guardrails.bicep` | Same: only a pattern module exists |
| Private-endpoint metric diagnostic settings (Key Vault, SQL, blob) | The three data modules create the endpoint but expose no diagnostic setting for it; ES-26 asks diagnostics for every resource, so an `existing` reference plus a diagnostic setting is declared next to the module |
| Connection diagnostic settings (`vpn-connections.bicep`) | `network/connection` 0.1.7 has no `diagnosticSettings` parameter |
| Workspace self-diagnostic setting (`monitoring.bicep`) | A module cannot reference its own resource id as its diagnostic destination in the same call |

`modules/private-endpoint.bicep` no longer exists: R20, R25, R26 and R27 are created by the owning AVM modules. Module-level differences to check at first deployment (not testable here): the metric-alert module spells a property `allof`; the gateway module creates the public IP.

Cost and design stories without a resource row: US-AZ-006 (local validation), US-AZ-015 (no-secret check), US-AZ-021 to US-AZ-023 (cost model), US-AZ-024 (pipeline stages, ADR-015).

## 9. Secrets inventory (names only, no values; NFR-05, ES-17)

| Secret (Key Vault R19) | Purpose | Read by | Written by | Source |
|---|---|---|---|---|
| `sftp-antwerp-private-key` | SSH private key for the exchange SFTP login (BLK-18) | R17 through a Key Vault reference | named administrator, once, key generated outside the repository | NFR-05, US-AZ-038 |
| `vpn-psk-lyon` | pre-shared key of the Lyon tunnel | deployment of R09 | named administrator | NFR-05, US-AZ-008 |
| `vpn-psk-antwerp` | pre-shared key of the Antwerp tunnel | deployment of R10 | named administrator | NFR-05, US-AZ-009 |

There is **no** SQL password, **no** storage key, **no** client secret and **no** publish profile (ADR-016). The SFTP user name and the host-key fingerprint are not secrets and are app settings.

## 10. App settings and connection strings (names; values are parameters or non-secret)

Setting names for the web app code are **ASSUMPTION** (owner Ahmed Benali with the .NET track, PAIR-01 to PAIR-03): the .NET track may choose other names; the Azure side only needs the values. App settings and connection strings override `Web.config` values without a code change (RA-01, BLK-10). (source: NFR-05, ES-15, ES-17, BLK-10)

**Web app R29**

| Setting | Value or source | Secret? | Note |
|---|---|---|---|
| Connection string `OrderDesk` (type `SQLAzure`) | `Server=tcp:sql-nw-orderdesk-<env>-frc.database.windows.net,1433;Initial Catalog=NorthwindOrders;Authentication=Active Directory Managed Identity;User Id=<client id of R16>;Encrypt=True` | No (no password; a client id) | Replaces `Web.config:4`; needs `Microsoft.Data.SqlClient` (BLK-02, RA-04) |
| `Invoices__BlobEndpoint` | `https://stnworderdesk<env>frc.blob.core.windows.net` | No | Replaces `InvoiceSharePath` (`Web.config:11`, BLK-04) |
| `Invoices__Container` | `invoices` | No | |
| `AZURE_CLIENT_ID` | client id of R16 | No | Selects the user-assigned identity for the Azure SDK |
| `OVERRIDE_USE_MI_FIC_ASSERTION_CLIENTID` | client id of R16 | No | Federated credential instead of a client secret (ADR-007) |
| Authentication settings (`authsettingsV2`) | tenant id, app registration client id (parameters, **OPEN** OPN-12), `requireAuthentication`, excluded path `/health` | No | US-AZ-016, US-AZ-017 |
| `WEBSITE_TIME_ZONE` | `Romance Standard Time` | No | ADR-011 |
| `APPLICATIONINSIGHTS_CONNECTION_STRING` | from R15 | Not a secret (**DA-13**) | |
| `OrderHistoryMonths` | `24` | No | unchanged |
| `SmtpHost`, `SmtpPort`, `OrderConfirmationFrom` | not set | - | no code reads them (BLK-14); the relay is not reachable after Lyon (OPN-04, OPN-16) |
| `WEBSITE_RUN_FROM_PACKAGE` | `1` | No | deployment from the package `orderdesk-web.zip` (stand-in, OPN-506) |

**Function app R30**

| Setting | Value or source | Secret? |
|---|---|---|
| `FUNCTIONS_WORKER_RUNTIME`, `FUNCTIONS_EXTENSION_VERSION` | `dotnet-isolated`, `~4` | No |
| `AzureWebJobsStorage__accountName`, `AzureWebJobsStorage__credential`, `AzureWebJobsStorage__clientId` | `stnwfnhost<env>frc`, `managedidentity`, client id of R17 | No (identity-based, **DA-30**, **DA-32**) |
| `AZURE_CLIENT_ID` | client id of R17 | No |
| `WEBSITE_TIME_ZONE` | `Romance Standard Time` | No |
| Connection string `OrderDesk` | as the web app, with the client id of R17 | No |
| `Exchange__Enabled`, `Exchange__ExportSchedule`, `Exchange__ImportSchedule`, `Exchange__ExportFileNamePattern`, `Exchange__AuditMode`, `Exchange__Encoding`, `Exchange__QuoteMode` | section 7 | No |
| `Exchange__SftpHost`, `Exchange__SftpPort` (`22`), `Exchange__SftpUser`, `Exchange__SftpOutDir`, `Exchange__SftpInDir`, `Exchange__SftpHostKeyFingerprint` | parameters, **OPEN** DO-01 (host, user, directories, fingerprint) | No |
| `Exchange__SftpPrivateKey` | `@Microsoft.KeyVault(VaultName=kv-nw-orderdesk-<env>-frc;SecretName=sftp-antwerp-private-key)` | **A reference only; no value stored** |
| `Exchange__StagingBlobEndpoint`, `Exchange__StagingContainer` | `https://stnworderdesk<env>frc.blob.core.windows.net`, `exchange` | No |
| `APPLICATIONINSIGHTS_CONNECTION_STRING` | from R15 | Not a secret |
| App property `keyVaultReferenceIdentity` | resource id of R17 | No |

## 11. Identity and RBAC matrix

(source: NFR-05, ES-25, ES-17, ADR-007, ADR-015, ADR-016)

| Principal | Scope | Role or permission | Why | Source |
|---|---|---|---|---|
| R16 `id-nw-orderdesk-web-<env>-frc` | R22 (database) | contained user in a role such as `nw_orderdesk_web` with **table-level grants only** (review fix F-14; derived from `SqlOrderDeskStore.cs`, Bicep change record 8.4): `SELECT` and `INSERT` on `dbo.Orders`, `UPDATE` on column `Status` of `dbo.Orders` only; `SELECT`, `INSERT` on `dbo.OrderLines`; `INSERT` only on `dbo.OrderAudit`; `SELECT` on `dbo.Customers`, `dbo.Products`, `dbo.PriceAgreements`; `UPDATE` on `dbo.OrderNumberSequence` (for `NEXT VALUE FOR`). **No** `db_datareader`, `db_datawriter` or `db_owner`; no `DELETE`, no `EXECUTE`. If the .NET track's rewrite of the store adds a statement, the list is re-derived. Approval: **OPEN-F14**, owner Ahmed Benali with the modernizer (AC-24 script) | The app reads orders, lines, reference data and the sequence, and writes orders, lines and audit (`SqlOrderDeskStore.cs`) | NFR-05, US-AZ-053 |
| R16 | R23, container `invoices` | `Storage Blob Data Reader` | Read invoices only (ADR-006) | CS-14, BLK-04 |
| R16 | R19 | `Key Vault Secrets User` | Key Vault references (later) | US-AZ-014 |
| R17 `id-nw-orderdesk-xchg-<env>-frc` | R22 | contained user in the custom role `nw_exchange` with **table-level grants** (Bicep change record 8.4): `SELECT` on `dbo.Orders` and `dbo.OrderLines`; `UPDATE` on columns `Status` and `ExportedToStockPilot` of `dbo.Orders` only; `INSERT` only on `dbo.OrderAudit`; `SELECT`, `INSERT`, `UPDATE` on `dbo.ExchangeFile` (column list confirmed when the table script exists); the application lock (`sp_getapplock`) is expected to need no grant (executable by `public`, confirm at first run). No `db_datareader` or `db_datawriter` | Least privilege for the exchange (ADR-005) | NFR-05, BLK-19 |
| R17 | R23, container `exchange` | `Storage Blob Data Contributor` | Stage files | ADR-004 |
| R17 | R24 | `Storage Blob Data Owner` | Identity-based function host storage needs this role (**DA-30**) | ES-25 |
| R17 | R19 | `Key Vault Secrets User` | Read `sftp-antwerp-private-key` | NFR-05 |
| R18 `id-nw-orderdesk-deploy-<env>-frc` | R01 | built-in `Contributor` (resource-group scope only); built-in `Role Based Access Control Administrator`, **conditional**: it may only assign the listed roles, nothing else, limited by condition to **the eight roles this table assigns**: Storage Blob Data Reader, Storage Blob Data Contributor, Storage Blob Data Owner, Key Vault Secrets User, Key Vault Secrets Officer, Reader, Monitoring Reader, Log Analytics Reader (as in `infra/azure/orderdesk/modules/rbac-rg.bicep`; ADR-015 lists the same) | Pipeline deploys infrastructure and the package (design only). **Kept at `Contributor` with a policy guardrail** (see "Governance guardrails" below; OPEN-F05, OPEN-F08, OPEN-F09, owner Ahmed Benali) | ADR-015, US-AZ-025 |
| Group `sg-nw-orderdesk-sql-admins` (**DA-23**) | R21 | Entra administrator | Create contained users, run schema scripts | ADR-002 |
| Group `sg-nw-orderdesk-staff` (**DA-23**) | Entra enterprise application | assignment (assignment required) | Who may sign in | NFR-04, BLK-07 |
| Group `sg-nw-orderdesk-operators` (**DA-23**) | R01 | `Reader`, `Monitoring Reader`, `Log Analytics Reader` | Operate without write rights | ES-26 |
| Group `sg-nw-orderdesk-breakglass` (**DA-23**) | R19 | `Key Vault Secrets Officer`, time-limited: membership of the group is **eligible, not permanent**, activated just-in-time, time-bound and with approval through **Privileged Identity Management (PIM)** (**ASSUMPTION DA-36**, owner Ahmed Benali: PIM needs Entra ID P2 or Governance licensing, which `knowledge-docs` does not state for the customer's Microsoft 365 E3 / Entra licence; if PIM is not licensed, the fallback is a named administrator added to the group by a ticketed change and removed after use, which is weaker) | Enter secrets | ADR-016 |
| Finance writer (**OPEN** DO-07) | R23, container `invoices` | `Storage Blob Data Contributor` | Finance system keeps writing invoices | ADR-006, CS-11 |
| Entra enterprise application | - | none on Azure | Staff sign-in only | NFR-04 |

The role assignments are created in Bicep (R36); the contained database users and their table-level grants are created by a post-deployment T-SQL step run by the Entra administrator (`CREATE USER [id-nw-orderdesk-web-prd-frc] FROM EXTERNAL PROVIDER`, then the grants above), because Bicep cannot create database users (ADR-002, ADR-015).

**Governance guardrails (as built, `infra/azure/orderdesk/modules/policy-guardrails.bicep`; compile-validated only, not deployed, no live test).** Two **built-in** Azure Policy assignments at resource-group scope, deployed by the administrator step `<env>/resource-group.bicep` (the administrator needs Resource Policy Contributor or Owner), not by the pipeline:

| Policy (built-in) | Effect | Why | Source |
|---|---|---|---|
| Allowed locations (`e56962a6-4747-49cd-b67b-bf8b01975c4c`) with the same ten EU regions as the Bicep type `euLocation` (one list of codes) | Deny | Defence in depth for NFR-03 (review fix F-09); cannot say "France Central primary" (OPEN-F09) | ADR-012 decision 4 |
| Azure Key Vault should use RBAC permission model (`12d4fa5e-1f9f-4c21-97a9-b99b3c6611b5`) | Deny | The deploy identity keeps Contributor and could otherwise switch a vault to access policies (review fix F-05) | ADR-015 decision 2, ADR-016 decision 1 |

`Contributor` excludes `Microsoft.Authorization/*/write` and the conditional RBAC Administrator only allows role assignments, so the pipeline cannot remove the assignments. **OPEN (owner Ahmed Benali):** OPEN-F05 (residual risk: Contributor can still re-enable storage shared-key access or open a vault, storage or SQL network access; recommended further built-in Deny policies and a Deployment Stacks `denySettings` evaluation; needs a live test in `tst`), OPEN-F08 (exception to ES-22 for the plain declarations, section 8.4), OPEN-F09 (ten-region list versus one named secondary, DO-09). All three are collected in HLD item DO-30.

**Post-deployment manual configuration (not in Bicep; each step has an evidence step):**

| # | Step | Why it is manual | Evidence step (owner) |
|---|---|---|---|
| M1 | **Entra enterprise application: set "Assignment required" to Yes and assign the group `sg-nw-orderdesk-staff`** (review fix F-11; ADR-007 decision 3) | An Entra tenant setting outside Bicep (**ASM-517**); no IaC property sets it | Screenshot of the enterprise application's Properties page ("Assignment required? Yes") and of Users and groups (the group assigned), or a CLI read-out of the service principal's `appRoleAssignmentRequired` and its assignments, attached to the cut-over evidence pack. **Ahmed Benali** (**OPEN DO-31**). The migration plan's step CO-13 ("sign-in assignment correct") checks against this evidence |
| M2 | Create the contained database users and the table-level grants (this section), set compatibility level 120 (R22 row), create `dbo.ExchangeFile` (section 7) | Bicep cannot create database users or run T-SQL | Output of the reviewed script and a permission read-back, kept in the evidence pack (Entra administrator) |
| M3 | Enter the three Key Vault secrets (section 9) | Values never appear in code | Secret names present in the vault (names only), by the named administrator |
| M4 | Activity-log diagnostic setting at subscription level (section 8.3) | Outside the resource-group scope | Setting visible in the subscription (OPEN, Ahmed Benali) |

## 12. Monitoring: diagnostic categories and alert list

Diagnostic settings: every resource of section 8.3 sends the listed categories and `AllMetrics` to R14 (ES-26, US-AZ-018). Thresholds are stand-ins (**ASSUMPTION DA-31**, owner Ahmed Benali) to be tuned in `tst`. (source: ES-26, NFR-01, CS-21, US-AZ-018 to US-AZ-020, US-AZ-039, US-AZ-056, US-AZ-057)

| Alert (R33) | Signal and threshold | Window | Severity | Suppressed outside Mon-Sat 06:00-20:00 CET (R34)? | Source |
|---|---|---|---|---|---|
| `alert-nw-orderdesk-availability-<env>-frc` | R31 failed from 2 of 3 locations | 5 min | 1 | **Yes** | NFR-01, US-AZ-020 |
| `...-http5xx-...` | R29 `Http5xx` count above 10 | 15 min | 2 | **Yes** | NFR-01 |
| `...-responsetime-...` | R29 average response time above 2 s | 15 min | 3 | **Yes** | NFR-02 (.NET side measures p95) |
| `...-planCpu-...` | R28 CPU above 80 % | 15 min | 2 | **Yes** | ADR-004 (shared plan) |
| `...-planMemory-...` | R28 memory above 85 % | 15 min | 2 | **Yes** | ADR-001 |
| `...-sqlCpu-...` | R22 CPU percent above 80 % | 15 min | 2 | **Yes** | NFR-02 |
| `...-sqlStorage-...` | R22 used space above 80 % of the maximum size | 30 min | 3 | No | RA-14 |
| `...-sqlFailedConnections-...` | R22 failed connections above 5 | 15 min | 2 | **Yes** | NFR-01 |
| `...-vpnTunnel-...` | **log query** on `AzureDiagnostics` where `Category == "TunnelDiagnosticLog"` and the tunnel status is disconnected, for R10 (and R09 while it exists); no gateway metric called "tunnel status down" exists. The column `status_s` is **to be confirmed on the first deployed gateway** (owner Ahmed Benali) | 5 min | 1 | **No** | C-03, US-AZ-048 |
| `...-exchangeFailed-...` | R30 failed executions of `ExportOrders` or `ImportShipments` above 0 | 15 min | 1 | **No** | US-AZ-039 |
| `...-exchangeHeartbeat-...` | **no** `ExchangeExportSucceeded` event in 60 minutes (and none for import) | 60 min | 1 | **No** | ASM-505, BR-04 |
| `...-exchangeRejected-...` | a rejected-file event `ExchangeFileRejected` (name **OPEN**: not defined by this design; owner Ahmed Benali to confirm with the .NET track) or an `ExchangeFile` row with status `Rejected` | 15 min | 2 | No | BLK-21 |
| `...-kvFailures-...` | R19 failed requests above 5 | 15 min | 2 | No | NFR-05 |
| `...-lawCap-...` | R14 daily cap at 80 % | 1 day | 3 | No | C-04 |

**R34 processing rule:** suppression applied to the rules marked "Yes", on a recurring schedule in `Romance Standard Time`: every day 20:00 to 06:00 plus all day Sunday. R35 budget notifications at 50 %, 80 % and 100 % of the budget (ASM-516).

## 13. Sizing rationale (for the cost-manager) and budget-risk lines

The cost manager has priced section 8 in [docs/migration/cost-estimate.md](../migration/cost-estimate.md) (run 2026-12-01, list prices, base case unless stated; the customer portal's own cost is **not** included, CE-O1). **Verdict against C-04 (pass line EUR 1,350, ceiling EUR 1,500, ASM-302): Azure platform (prd + tst): PASS at base (EUR 1,133/month, low 1,024, high 1,458 = MIXED); C-04 as a whole is INCOMPLETE because the portal is not priced (CE-O1)**, with the `tst` VPN gateway off outside rehearsals (the design default). **Sizing is chosen with C-04 in mind:** EUR 1,500 a month is the target for production plus one test environment (ASM-302: pass line EUR 1,350); the portal share is **not** in the priced figure and has no row in section 8 (review fix F-29). **Budget bases differ: OPEN CE-O14, owner Marc Dubois, with Ahmed Benali.** ASM-516 states one EUR 1,500 total (alerts at 750, 1,200, 1,500), the Bicep placeholders are per environment (EUR 1,200 `prd`, EUR 300 `tst`); the cost estimate section 6 sets the three bases side by side. (source: C-04, CS-03, CS-05, CS-06, CS-07, CS-08, ASM-305, ASM-10, cost-estimate sections 1 and 6)

| Resource | Sizing evidence | Choice | Risk if wrong |
|---|---|---|---|
| R28/R29 web | CS-03: 38 staff plus about 45 other users, 60 concurrent at the Monday peak 08:00-11:00; CS-06: 4 vCPU, 16 GB, average CPU 18 %, peak 55 % (about 2.2 vCPU-equivalents at peak) | P1v3 (2 vCPU, 8 GB) one instance (**DA-03**); tst B1 | At the edge at Monday peak; US-AZ-051 checks with real load in r3; lever P2v3 |
| R22 database | CS-05: 1,900 orders and 14,000 lines a week; CS-07: 8 vCPU, 32 GB host for a 48 GB database; chatty code (one connection per call, research section 4.2) | GP 2 vCores (**DA-04**); max size 100 GB (48 GB now, about 55 GB in June 2027, +1 GB a month, **DA-05**) | Pages above 2 s (NFR-02) if 2 vCores is too small; lever 4 vCores. Storage is billed on the maximum size |
| R22 tst | rehearsals copy the full database twice (US-AZ-033) | serverless 0.5 to 2 vCores, 80 GB, auto-pause | **Reconciled:** timed copies need `prd`-representative compute, so the `tst` database is temporarily scaled to 2 vCores for each rehearsal window (`sizing.sqlMinVCores` `'0.5'` to `'2'`) and returned after (ADR-002 decision 3). **`/health` must not query the database in `tst`**: otherwise the database never auto-pauses and its cost moves from EUR 83.23 to EUR 303.79 a month (cost-estimate T02, D11, CE-O4; ADR-008 decision 5; application requirement for the .NET track, **OPEN**, owner Ahmed Benali) |
| R23 storage | CS-08: 120 GB, +2 GB a month, about 134 GB in June 2027 (**ASSUMPTION**) | ZRS Hot in prd, LRS in tst | small cost |
| R14 workspace | not in any source (ASM-301) | 5 / 10 / 30 GB a month for prd (**DA-14**), caps | ingestion is the most uncertain line |
| R06 gateway | copy volume about 189 GB (55 GB database + 134 GB invoices at cut-over, the cost estimate's copy basis) over a 100 Mbit/s stand-in (ASM-503) | VpnGw1AZ (650 Mbps is far above the need) | cheapest creatable SKU already (non-zone SKUs retired for new gateways) |

**Budget-risk lines, priced by the cost manager** (flags **BUD-01 to BUD-12**, renamed from BR-01 to BR-12 with the same numbers; EUR a month, base case, `docs/migration/cost-estimate.md`; line ids in brackets):

| Flag | Line | Priced figure | Lever and status |
|---|---|---|---|
| BUD-01 | R06 prd VPN gateway, always on | Gateway 139.72, two connections 20.00, public IP 3.36 (P07 to P09) | none for prd; the permanent Antwerp path. Lyon connection (10.00) is removed after cut-over |
| BUD-02 | R06 tst VPN gateway | 0.00 off, 40.88 at 183 h, 163.08 at 730 h (line G); base total 1,133 / 1,174 / 1,296 | on demand only (`deployVpnGateway`), **DA-10**; deciders Ahmed Benali with Marc Dubois (CE-O9) |
| BUD-03 | R22 prd General Purpose 2 vCores zone-redundant, plus storage, backup and long-term retention | Compute 253.24, zone add-on 151.91, storage 34.13, backup above free 22.79, LTR 21.66 (P02 to P06) | **ADR-002 option A2 (serverless in prd) is struck: it costs more than provisioned** (+50.55 without, +80.91 with zone redundancy, lever J). Azure Hybrid Benefit **OPEN** DO-25 (not applied, Marc Dubois) |
| BUD-04 | R28 prd P1v3 Windows (and tst B1) | prd 222.29, tst 62.56 (P01, T01) | B1/S1 for tst only; P1v3 is the floor for prd |
| BUD-05 | Eight private endpoints (4 per environment) | 26.57 per environment, 53.14 in total (P10, T05) | drop the host-storage endpoint by sharing storage (weakens least privilege), or drop tst endpoints (lever H; OPN-303: owner decision) |
| BUD-06 | R14 ingestion | prd 12.58 / 25.16 / 75.47 gross, tst 2.52 / 7.55 / 20.13 (P18, T11), less the 12.58 shared credit | category selection, daily cap, sampling; the most uncertain line (ASM-301) |
| BUD-07 | Standard public IP per gateway | prd 3.36 (P09); tst only while its gateway runs (line G) | tst on demand |
| BUD-08 | R23 storage, backup storage over the included amount, LTR | Blob 3.15, backup 22.79, LTR 21.66 (P14, P05, P06); geo-zone backups cost double per GB against zone-redundant (D12) | lifecycle rules; fewer LTR points |
| BUD-09 | R22 tst serverless use | **24.97 / 83.23 / 303.79** for 60 / 200 / 730 awake hours (T02) | auto-pause; `/health` without a database query in `tst` (above); lever A (provisioned 1 vCore, no auto-pause) gives high case 1,280.95 PASS and is worth it only if the database is awake more than about 304 hours a month: **OPEN**, decide after CE-O4 (Ahmed Benali, Marc Dubois) |
| BUD-10 | Not in the table: DNS Private Resolver | Not in the estimate; inbound endpoint 164.08 a month (cost-estimate section 17) | hosts-file entries (DA-11) |
| BUD-11 | Not in the table: web application firewall | Not in the estimate; at least 309.01 a month (section 17) | open decision **DO-27** (accept or fund; owner Ahmed Benali), currently assumption **DA-12** |
| BUD-12 | Not in the table: Microsoft Defender plans | Not priced (section 17) | decision for the owner (OPN-303) |

**Budget placeholders in the Bicep (reconciled 2026-12-01):** the budget amounts in `prd.bicepparam` (EUR 1,200) and `tst.bicepparam` (EUR 300) are placeholders **not derived from the cost model**. `prd` is not exceeded in any scenario (high 1,030.62); `tst` is not exceeded with the gateway off (base 203.09) but is exceeded in the base case with the gateway on all month (366.17), so the 100 % alert would fire. **OPEN, owner Marc Dubois** (CE-O8, DO-16); the amounts are set after the verdict.

## 14. Backup and retention matrix

(source: NFR-06, NFR-08, CS-07, ASM-309, ASM-514, ASM-515, ADR-010)

| Data | prd | tst | Mechanism | Source |
|---|---|---|---|---|
| `NorthwindOrders` point-in-time restore | 35 days | 7 days | automated backups, PITR | ASM-514, NFR-06 |
| `NorthwindOrders` backup storage redundancy | GeoZone (fallback Geo) | Local | R22 setting (**DA-06**) | ADR-010 |
| `NorthwindOrders` long-term retention | monthly 12 months, yearly 7 years (week 1) | none | LTR policy (**DA-07**) | NFR-08 |
| Order audit trail (`OrderAudit`) | live in the database, never purged; protected by PITR and LTR | live | design rule; the table is not archived or purged by any job | NFR-08, `001-schema.sql:64` |
| Exchange state (`ExchangeFile`) | in the database, restored with it | same | ADR-004 | NFR-06 |
| Staged exchange files | blob soft delete 14 days; Cool after 90 days; delete after 7 years | same | lifecycle policy (**DA-25**) | NFR-08 |
| Invoice PDFs | ZRS, soft delete 14 days | LRS | R23 | CS-08, CS-11 |
| Key Vault secrets | soft delete 90 days, purge protection | 7 days, no purge protection | R19 | NFR-05 |
| Log Analytics data | 30 days | 30 days | R14 (ASM-515) | ES-26 |
| Draft orders | none (lost on restart) | none | ADR-009 | RA-13 |
| Restore estimate | about 2.7 h for 55 GB (**DA-08**), **not yet evidenced - to be measured by the rehearsal and the US-AZ-045 restore test** (the earlier "conservative" argument is withdrawn: no measurement backs it) | measured in tst | ASM-309 stand-ins | NFR-06 |
| First restore point at cut-over | visible before go/no-go 3 at 11:00 (ADR-010 decision 7) | n/a | backup history | ADR-014 |

## 15. `tst` versus `prd`: differences

`tst` runs the same services at the minimum size (ASM-305). Same shape, same names with `tst`, same private endpoints and diagnostics (ES-25, ES-26).

| Aspect | `tst` | `prd` | Reason |
|---|---|---|---|
| Address space | `10.250.0.0/16` | `10.251.0.0/16` | ASM-509 |
| VPN gateway | on demand (`deployVpnGateway=false` default) | always on | DA-10, ADR-003 |
| Web plan | Basic B1 | Premium v3 P1v3 | ASM-305, CS-06 |
| Database | serverless 0.5 to 2 vCores, auto-pause 60 min, 80 GB, no zone redundancy; **scaled to 2 vCores only for the timed rehearsal windows** (ADR-002 decision 3); `/health` does not query it | provisioned 2 vCores, zone-redundant, 100 GB | ASM-305, NFR-06 |
| Backup | PITR 7 days, local redundancy, no LTR | PITR 35 days, GeoZone, LTR 12 months and 7 years | NFR-06, NFR-08 |
| Storage redundancy | LRS | ZRS | CS-08 |
| Key Vault | soft delete 7 days, no purge protection | 90 days, purge protection | teardown vs protection |
| Log Analytics cap | 0.5 GB a day | 2 GB a day | C-04 |
| Availability test | 1 location (France Central, `emea-fr-pra-edge`) | 3 locations (France Central `emea-fr-pra-edge`, West Europe `emea-nl-ams-azr`, North Europe `emea-gb-db3-azr`, per the Microsoft Learn "Location population tags" table) | cost |
| Exchange | timers disabled until a rehearsal; test SFTP folder (**OPEN** PO-03) | enabled at cut-over, 11:30 | BLK-19, ADR-014 |
| Antwerp SFTP target | test folder | production folder | US-AZ-035 |
| Release scope | built and deployed (design) in r1 | build-validated preview in r1; built in r3 | plan conflict 1 |
| Alerts | availability and exchange; email to the team | all of section 12 | ES-26 |

## 16. Open points that this table depends on

The full lists are in the HLD (sections 11 and 12). The ones that can still change a row of section 8: DO-01 (Antwerp SFTP details, rows R30, R09/R10), DO-06 (Lyon and Antwerp ranges and devices, R07 to R10, NSG 120), DO-07 (finance write path, R23 RBAC), DO-09 (secondary region, ADR-010), DO-10 (direct database readers, DNS resolver), DO-11 (Entra tenant settings, R29), DO-13 (tag values), DO-14 (host names), DO-16 (C-04 verdict), DO-25 (Azure Hybrid Benefit).

## 17. Reconciliation 2026-12-01

(source: ES-02, ES-03, ES-04; `.copilot-tracking/squad/members/azure-migration/plans/2026-12-01/azure-r1-migration-planning-notes.md` (the 12 discrepancies), `docs/migration/migration-plan.md`, `docs/modernization/orderdesk-application-changes.md`, `.copilot-tracking/squad/members/azure-migration/changes/2026-12-01/azure-r1-bicep-changes.md`, `infra/azure/orderdesk/**`, `docs/migration/cost-estimate.md`.) Reconcile pass at `depth=quick`: minimal edits, no new alternatives, every ADR stays **Proposed**. The release files and knowledge documents were checked; **none contradicts a resolution** below (ASM-22 in `azure-r2.md` and `azure-r3.md` states 30 May 2027 with fallbacks 13, 20 and 27 June; the plan adds 6 June as the first fallback). Nothing was deployed and no `az` command was run.

### 17.1 Planner discrepancies (migration plan)

| Item | Source | Resolution | Files changed |
|---|---|---|---|
| 1 Copy-time gate | Planner d1; plan 4.3 | Gate uses the **slowest rehearsal copy** x 1.5 <= 150 min (slowest <= 100 min); no p95 from two or three runs | ADR-014 decision 2; HLD section 14 step 4 |
| 2 Cut-over date | Planner d2; ASM-22; plan 3.3 | Primary **Sunday 30 May 2027**, fallbacks 6, 13, 20, 27 June; avoid 28 March (clock change). Decision owner Marc Dubois (DO-24 stays OPEN until recorded). **OPEN risk: month-end Monday 31 May for Finance, owner Julien Moreau** | ADR-014 decision 8; HLD DO-24 and C-01 row |
| 3 ExchangeFile at cut-over | Planner d3; plan CO-10 | Post-copy steps now create `dbo.ExchangeFile` and seed it with the last on-premises file names and hashes (steps X1 to X3 in section 7) | ADR-014 decision 6; ADR-004 decision 5; LLD section 7 |
| 4 Restore point before 11:00 | Planner d4; plan CO-17, CO-18 | Go/no-go 3 requires a visible, restorable Azure automated backup; time to first restore point is an ASSUMPTION measured in rehearsal (owner Ahmed Benali) | ADR-014 decision 7; ADR-010 decision 7; LLD section 14 |
| 5 `tst` sizing vs timed rehearsals | Planner d5; plan section 5 | Rehearsal copies need `prd`-representative compute: `tst` database temporarily scaled to 2 vCores (`sizing.sqlMinVCores` `'0.5'` to `'2'`) for each window, then returned. Cost effect: unit price 0.5945 EUR per vCore-hour (cost-estimate T02) gives about EUR 9.51 for an 8-hour day, **derived here, cost manager to confirm**; the monthly totals (base EUR 1,133) are unchanged | ADR-002 decision 3; LLD sections 13, 15 |
| 6 Entra-only vs DMS and R22 | Planner d6; plan 4.2 | **BACPAC import into the Bicep-created database is the method**; run by a time-limited member of `sg-nw-orderdesk-sql-admins` with Entra authentication; DMS dropped unless a temporary SQL login is accepted (**OPEN, Ahmed Benali**, MP-10). Whether SqlPackage imports into an existing empty database is an ASSUMPTION proven in Rehearsal 1 (MP-08) | ADR-014 decision 1; ADR-002 decision 1 |
| 7 Rollback re-keying | Planner d7; plan 7.3 | Replaced by a rehearsed **carry-back script that keeps order numbers** (the Azure sequence restarts at the same base as the old one) | ADR-014 decision 7 and consequences |
| 8 Replication contingency | Planner d8; plan 4.2 (Learn: "Replication to Azure SQL Database") | Conditions recorded: SQL Server 2014 publisher at RTM CU10 (12.0.4427.24) or SP1 CU3 (12.0.2556.4); one-way push; distribution database on the source; own rehearsal 9 and 16 May; owner approval; trigger = method gate 26 April. `NWSQL01` patch level **OPEN** (Ahmed Benali, MP-07) | ADR-014 decision 3 |
| 9 First export after cut-over | Planner d9; US-AZ-063 | First Monday 02:00 export is **empty by design**; first real export **Tuesday 1 June 02:00**; US-AZ-063 checks both nights. Parity import time vs RO-02 stays OPEN (Pieter Janssens) | ADR-004 decision 2; LLD section 7 |
| 10 Audit-gap fix owner | Planner d10; `backlog-dotnet.md` US-NET-075/076, PAIR-09 | **OPEN, owner Ahmed Benali** (OPN-14); the design builds the fix in the Exchange jobs and does not wait; the losing side is marked superseded once decided | ADR-005 consequences; ADR-013 consequences |
| 11 Emergency deployment in hypercare | Planner d11 | Short human-gated exception: only for production-down or data-integrity faults; approver Ahmed Benali through the `prd` environment approval; Lena Varga told first; recorded in the evidence pack; no agent approves (ASSUMPTION, Marc Dubois to confirm) | ADR-001 decision 5; ADR-009 decision 2; ADR-015 decision 4 |
| 12 DA-08 restore estimate | Planner d12 | Stated as **conservative**: the 73-minute transfer part is network-based, a restore inside Azure does not cross that link; stand-in until US-AZ-045 and US-AZ-059. **Superseded by review fix F-10 (section 17.6): the word "conservative" is withdrawn; the figure is not yet evidenced** | ADR-010 failure table; LLD section 14 |

### 17.2 IaC author discrepancies (`infra/azure/orderdesk/`)

| Item | Source | Resolution | Files changed |
|---|---|---|---|
| Compatibility level 120 | Bicep D-5, L-1 | No ARM property: documented as a **post-deployment T-SQL step** after the copy (not in Bicep) | LLD R22 row; ADR-002 decision 4; ADR-014 decision 6 |
| Activity-log diagnostic setting | Bicep D-7 | Subscription-scope setting, **not authored** in the resource-group Bicep; OPEN, owner Ahmed Benali | LLD section 8.3 |
| VPN tunnel alert | Bicep L-2 | Log query on `TunnelDiagnosticLog`, not a "tunnel down" metric; column `status_s` to confirm on the first gateway | LLD section 12 |
| Event `ExchangeFileRejected` | Bicep L-3 | **OPEN, owner Ahmed Benali**, to confirm with the .NET track | LLD sections 7, 12; ADR-013 |
| Role list (ADR-015 vs LLD 11 vs Bicep) | Bicep L-5 | Aligned to the **eight roles** in `rbac-rg.bicep` (built-in roles `Storage Blob Data Reader`, `Storage Blob Data Contributor`, `Storage Blob Data Owner`; `Key Vault Secrets User`, `Key Vault Secrets Officer`; `Reader`, `Monitoring Reader`, `Log Analytics Reader`; the plain names Contributor and Owner never mean the subscription-level built-in roles here) | ADR-015 decision 2; LLD section 11 |
| Resource group R01 | Bicep D-2 | Created by a one-time subscription-scope `<env>/resource-group.bicep`; `main.bicep` at resource-group scope | ADR-012 decision 3; ADR-015 decision 2; LLD R01 row |
| Infra path | Bicep D-1 | `infra/azure/orderdesk/{tst,prd,modules}` (HLD step 3 already used it) | ADR-012 decision 7 |
| VPN connections gated | Bicep known gaps; cost D1 | R09 and R10 are created only when `vpn.keyVaultResourceId` points to a vault holding both keys; none deployed as written; owner Ahmed Benali, before `azure-r2` | ADR-016 decision 4; LLD R09, R10 row |
| `Exchange__Enabled=false` default | Bicep D-8 | False in both environments until a rehearsal or 11:30 on cut-over Sunday; also disables the three exchange alerts | LLD section 7 |
| Availability-test location ids | Bicep L-4; cost D7 | Ids as built; `emea-gb-db3-azr` is **North Europe** per the Microsoft Learn "Location population tags" table (cost estimate D7 now says the same; the UK reading is withdrawn); portal read-back OPEN, owner Ahmed Benali | LLD R31 row, section 15 |

### 17.3 Cost manager findings (`docs/migration/cost-estimate.md`)

| Item | Source | Resolution | Files changed |
|---|---|---|---|
| ADR-002 option A2 | Lever J, CE-O13 | **Struck**: serverless in prd costs more than provisioned (+50.55 / +80.91 a month) | ADR-002 options table |
| `/health` must not query the database in `tst` | D11, CE-O4 | Recorded as design rule and as an application requirement for the .NET track (**OPEN, Ahmed Benali**): otherwise the `tst` database never pauses, 83.23 to 303.79 a month | ADR-008 decision 5; LLD sections 13, 15 |
| Totals and verdict in the HLD | Sections 1, 6 | Base / low / high **EUR 1,133 / 1,024 / 1,458** a month (portal cost not included), **PASS / PASS / MIXED** against the 1,350 pass line, with a link | HLD section 1, C-04 row, risks, step 2 |
| LLD section 13 budget-risk lines | Sections 4 to 9 | BUD-01 to BUD-12 (renamed from BR-01 to BR-12 in the review fixes) now carry the priced figures; lever A recorded as OPEN | LLD section 13 |
| Budget placeholders in Bicep | D2, CE-O8 | EUR 1,200 (`prd`) and EUR 300 (`tst`) are **not derived from the model**: **OPEN, owner Marc Dubois**; the `tst` 300 is exceeded at 366.17 if its gateway runs all month | LLD section 13; ADR-003 consequences |
| Backup cost wording | D12, CE-O13 | ADR-010 option B corrected: geo-zone backups cost double per GB (about EUR 11.40 plus 10.83 a month, base) | ADR-010 options |
| `tst` gateway on demand policy | CE-O9, lever B | Kept as the design default (EUR 0 / 40.88 / 163.08 a month); deciders Ahmed Benali with Marc Dubois | ADR-003 consequences; LLD BUD-02 |

### 17.4 Diagram label collisions

| Item | Source | Resolution | Files changed |
|---|---|---|---|
| SFTP-key edge label collides with the VNet cluster label | Coordinator request | Removed the "SFTP key" label (the vault node text now says "SFTP key (read by the exchange)"); also removed the "telemetry, run heartbeat" label that landed on the same title (the Application Insights node text carries it); VNet and subscription cluster titles right-justified; Entra sign-in edge label shortened. In `low-level-design.py` the three identical "diagnostic settings" labels became one; in `low-level-design-exchange.py` the "IPsec tunnel" label moved into the gateway node text. **Verification status (corrected, review fix F-04):** the scripts were syntax-checked (`python3 -m py_compile`) and their `diagrams.*` class names checked against the library source, release 0.25.1; **layout previews were made in scratch folders outside the repository, from earlier versions of the scripts; the current scripts have not been rendered anywhere, and no preview output was copied into the repository; the official render is pending** (the coordinator renders it when the network allows). No layout test claim is made for the current scripts. Residual cosmetic risk: a few edge lines may pass near node text in the low-level picture | `high-level-design.py`, `low-level-design.py`, `low-level-design-exchange.py` |

**Update 2026-12-03:** the three scripts were rendered with `python3` from a virtual environment (`pip install "diagrams>=0.25.1"`, Graphviz `dot`); the six PNG and SVG files are committed next to the scripts. The "not rendered" statements in this section and in 17.6 describe the state before that date. In the low-level picture a few edges still pass close to node text (cosmetic).

### 17.5 New or changed OPEN items (ES-04)

| ID | Question | Owner |
|---|---|---|
| DO-24 | Cut-over date: 30 May 2027 proposed; decision to be recorded | Marc Dubois |
| R-FIN | Is month-end Monday 31 May acceptable to Finance? (if not: 6 June primary) | Julien Moreau |
| R-DMS | Accept a temporary SQL login so DMS can be used? (default: no, BACPAC only) | Ahmed Benali |
| R-IMP | Does SqlPackage import into the existing empty Bicep-created database with Entra authentication? (Rehearsal 1) | Ahmed Benali |
| R-PATCH | Patch level of `NWSQL01` for the replication contingency (MP-07) | Ahmed Benali |
| R-AUD | Owner of the audit-gap fix: Exchange jobs or `US-NET-075`/`076` (OPN-14) | Ahmed Benali |
| R-HLTH | `/health` must not query the database in `tst` (application requirement for the .NET track) | Ahmed Benali |
| R-EVT | Event name `ExchangeFileRejected` | Ahmed Benali (with the .NET track) |
| R-ACT | Subscription-level activity-log diagnostic setting not authored | Ahmed Benali |
| R-LOC | Availability-test location ids; `status_s` column on the first gateway | Ahmed Benali |
| R-BUD | Budget amounts (1,200 `prd`, 300 `tst`) not derived from the model (CE-O8) | Marc Dubois |
| R-REH | Cost of the temporary `tst` database scale-up (about EUR 9.51 per 8-hour window, derived) to be confirmed | Cost manager, Ahmed Benali |
| R-EMG | Emergency-deployment approver rule for hypercare | Marc Dubois (confirms), Ahmed Benali |

### 17.6 Review fixes 2026-12-01

(source: `.copilot-tracking/squad/members/azure-migration/reviews/2026-12-01/azure-r1-review.md`, findings addressed to the architect, plus cascades from the cost manager and the IaC author (`changes/2026-12-01/azure-r1-bicep-changes.md`, `infra/azure/orderdesk/`).) Minimal edits, no content removed, every ADR stays **Proposed**. Nothing was deployed, no `az` command was run, no diagram was rendered in this pass, and no test was run beyond text checks of these files. `docs/product/`, `docs/migration/`, `docs/modernization/` and `infra/` were not edited.

| Finding | Resolution | Files |
|---|---|---|
| **F-01** (High) Design covers r2 and r3 scope under an approved, tagged r1 | Content kept (the request was a full-move plan for the release tagged `azure-r1`). **Scope note** added: `azure-r1` itself delivers the `tst` foundation (`US-AZ-001` to `US-AZ-025`); data and integration go to `azure-r2`, `prd` and cut-over to `azure-r3`; the extension is **PROPOSED input for r2 and r3, not an approved change to the r1 release file**. New **OPEN DO-26** (owner Lena Varga, with Ahmed Benali): do the r2 and r3 release files adopt it? | HLD header and section 1, section 12 (DO-26); README |
| **F-03** (ADR-014 part) Planned downtime 4 h 20 min versus ASM-503 4 h | Disclosed in ADR-014 decision 2: BR-13's 6-hour window is met; ASM-503's 4 h allowance is exceeded by 20 minutes (50 in the worst case, 11:00). New **OPEN DO-29** (Ahmed Benali with Marc Dubois): revise ASM-503 or shorten steps after the rehearsals. Also cited in the HLD BR-13 row | ADR-014; HLD sections 8 and 12 |
| **F-04** (High) False "smoke-tested" claim | Rewritten truthfully (section 17.4): scripts syntax-checked and class names checked against the library source 0.25.1; layout previews were made in scratch folders outside the repository from earlier versions of the scripts; the current scripts have not been rendered; **official render pending**. Same wording in the README | LLD 17.4; README |
| **F-10** RTO "Yes" rests on an unmeasured estimate | Marked **"not yet evidenced - to be measured by the rehearsal and the US-AZ-045 restore test"**; the unsupported "conservative" argument is withdrawn everywhere (including the earlier 17.1 item 12) | ADR-010; HLD DA-08 and NFR-06 row; LLD sections 14, 17.1 |
| **F-11** "Assignment required" not in IaC, not evidenced | Added as step **M1** of the post-deployment manual configuration list (LLD section 11) with an evidence step (screenshot or CLI read-out by Ahmed Benali, **OPEN DO-31**); ADR-007 states it is an Entra tenant setting outside Bicep (ASM-517) | LLD 11; ADR-007; HLD sections 3, 12 |
| **F-13** Public site with no WAF accepted by assumption | **OPEN DO-27** "accept or fund a WAF / Front Door" (owner Ahmed Benali); cost note that a WAF is not in `docs/migration/cost-estimate.md` (BUD-11, at least EUR 309 a month); the risk is carried by assumption DA-12, not owner-accepted | ADR-001 decision 4 and consequences; HLD sections 10, 12, 15; LLD BUD-11 |
| **F-14** (cascade, IaC author) Table-level SQL grants | `db_datareader` / `db_datawriter` replaced by the table-level grants of change record 8.4 for both identities; approval **OPEN-F14** (Ahmed Benali with the modernizer) | LLD section 11 (R16, R17); ADR-002 decision 5; ADR-007 decision 4 |
| **F-16** BR-04 is a BA-02 requirement | Cross-track **OPEN DO-28** (owner Lena Varga, with Pieter Janssens): BR-04 belongs to BA-02 (`business-case.md` section 4); the Azure design provides the exchange cadence only; end-to-end freshness also depends on the StockPilot write schedule (DO-02) and the .NET track | HLD sections 1, 8, 12, 13; ADR-004 consequences |
| **F-17** Budget flags named BR-01 to BR-12 | Renamed **BUD-01 to BUD-12** (same numbers; mapping `BR-nn` to `BUD-nn`, as in `cost-estimate.md`) in LLD sections 8.2 and 13 and 17.3; the HLD risk row cites BUD-11. **Genuine business requirement ids (BR-04, BR-13) were not renamed** | LLD 8, 13, 17.3; HLD 10 |
| **F-19** Inline assumptions without an owner row | Rows added to HLD section 11: **DA-33** (gateway creation 30 to 45 minutes, ADR-003, Ahmed Benali), **DA-34** (invoice storage cost, ADR-006, Marc Dubois), **DA-35** (Flex Consumption "plausible", ADR-004 option B, Ahmed Benali); the three ADR lines now cite the ids | HLD 11; ADR-003, ADR-004, ADR-006 |
| **F-28** HLD section 1 read as a day-one 15-minute exchange | Reworded: nightly parity at cut-over, 15-minute intraday is the target and starts after DO-02 and DO-03 | HLD section 1 |
| **F-29** "including the portal share" not in the cost figure | Reworded in LLD section 13; headline now "Azure platform (prd + tst): PASS at base (EUR 1,133/month, low 1,024, high 1,458 = MIXED); C-04 as a whole is INCOMPLETE because the portal is not priced (CE-O1)" (LLD 13, HLD section 1 and C-04 row) | LLD 13; HLD 1, 8 |
| Cascade (a) cost manager | R31 row and section 15: availability-test location `emea-gb-db3-azr` is **North Europe** (Learn "Location population tags"); budget bases differ, **OPEN CE-O14** (Marc Dubois) stated in section 13; copy basis **189 GB** (55 + 134) in the R06 sizing row | LLD R31, 13, 17.2 |
| Cascade (b) IaC author | Section 8.4 rewritten to the pins actually used: AVM for **21 resource kinds** (versions listed) and the plain declarations that remain with technical reasons (OPEN-F08); policy-guardrails module (Allowed locations Deny, Key Vault RBAC-model Deny) added to the R36 row, a new "Governance guardrails" paragraph in section 11, ADR-012 decision 4, ADR-015 decision 2, ADR-016 decision 1; deploy identity keeps Contributor, OPEN-F05, OPEN-F08, OPEN-F09 (Ahmed Benali) referenced (HLD DO-30); `antwerpSftpHostIp` and `migrationHostPrefixes` default empty, so no NSG rule exists until real values are set (sections 3, 5); the R05 note that the gateway module creates the public IP. The tag-check helper is `infra/azure/orderdesk/tools/check-tags.py` (change record sections 1 and 4(c)); the LLD makes no claim about its counts | LLD 3, 5, 8, 11; ADR-002, 007, 012, 015, 016; HLD 5, 12, 15 |

#### Closing pass

(source: `.copilot-tracking/squad/members/azure-migration/reviews/2026-12-01/azure-r1-review-2.md`, architect items. Minimal edits.)

| Finding | Resolution | Files |
|---|---|---|
| **R-02** Remaining budget flag named BR-nn | The last occurrence (17.3, `tst` gateway on demand row) is now **BUD-02**; genuine business requirement ids (BR-04, BR-13) untouched | LLD 17.3 |
| **R-03** "Previewed" wording imprecise | Now: layout previews were made in scratch folders outside the repository from earlier versions of the scripts; the current scripts have not been rendered; the official render is pending | LLD 17.4, 17.6 (F-04 row); README |
| **R-06** Break-glass membership control unstated | Time-limited membership uses Privileged Identity Management (just-in-time, time-bound, approval) as **ASSUMPTION DA-36**, owner Ahmed Benali, because PIM licensing (Entra ID P2 or Governance) is not stated in `knowledge-docs`; fallback recorded | LLD section 11; ADR-016 decision 3 and consequences; HLD section 11 |
| **R-07** DO-27 has no review date | Proposed date-rule: decide before `azure-r2` approval (owner Ahmed Benali); not a calendar date | LLD 17.5; HLD 10, 12 |
| **R-09** Role-list shorthand reads as Contributor/Owner | The 17.2 role-list row spells out the Storage Blob Data roles and Key Vault Secrets roles; section 11 labels the deploy identity's `Contributor` as built-in at resource-group scope and its RBAC Administrator as conditional | LLD 11, 17.2 |

New or changed OPEN items from this pass (ES-04):

| ID | Question | Owner |
|---|---|---|
| DO-26 | Do the `azure-r2` and `azure-r3` release files adopt the proposed content beyond the 25 stories of `azure-r1`? | Lena Varga (with Ahmed Benali) |
| DO-27 | Accept or fund a WAF / Front Door for the public staff site (not in the cost estimate). **Review date (proposed date-rule, not a calendar date): decide before `azure-r2` approval**; until then DA-12 carries the risk | Ahmed Benali |
| DO-28 | BR-04 belongs to BA-02; cross-track dependency on DO-02 and the .NET track | Lena Varga (with Pieter Janssens) |
| DO-29 | Revise ASM-503 to cover 4 h 20 min planned downtime, or shorten steps after the rehearsals | Ahmed Benali (with Marc Dubois) |
| DO-30 | OPEN-F05, OPEN-F08, OPEN-F09, OPEN-F14, OPEN-F20 from the Bicep change record | Ahmed Benali |
| DO-31 | Evidence for Entra "Assignment required" (step M1) | Ahmed Benali |
| CE-O14 | Budget total or per environment | Marc Dubois (with Ahmed Benali) |
