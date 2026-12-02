# ADR-003: Network - one virtual network and VPN gateway per environment, Lyon tunnel temporary, dedicated Antwerp tunnel, private DNS

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Owner (decides) | Ahmed Benali, IT Manager (cost consequence: Marc Dubois) |
| Sources | ES-20, ES-23, ES-25, ES-26, NFR-03, NFR-05, C-01, C-03, C-04, CS-09, CS-10, BR-13, ASM-509, OPN-507 |
| Blockers addressed | BLK-10 (names across the VPN), BLK-14 (SMTP relay reach), BLK-18 (Antwerp path), plan conflict 14 (DNS for private endpoints) |
| Stories | US-AZ-007, US-AZ-008, US-AZ-009, US-AZ-047, US-AZ-048, US-AZ-066 |
| Related | ADR-001, ADR-004, ADR-006, ADR-012, ADR-016 |
| Status | Proposed |

**Y-statement.** In the context of connecting two Azure environments to Lyon (a temporary migration path until 30 June 2027) and to the Antwerp warehouse (a permanent path while StockPilot stays on premises, C-03), facing a budget of EUR 1,500 a month for production plus test (C-04) and a rule that data services use private endpoints (ES-25), we decided on **one virtual network and one VPN gateway per environment, each gateway carrying two separate IPsec connections (Lyon and Antwerp), private DNS zones per environment, and no hub network, firewall or DNS resolver in r1**, to get isolation between `tst` and `prd` at the lowest practical cost, accepting that two gateways are the largest network cost and that the `tst` gateway should exist only while it is used.

## Context

- Today Lyon has a site-to-site VPN to Antwerp and an on-premises firewall for internet egress (CS-09). There is no Azure presence yet.
- Staff reach Order Desk over the public internet after sign-in (ADR-001, ADR-007), so no VPN is needed for users. VPN is needed for (a) the one-off copy of the database (48 GB) and invoices (120 GB) from Lyon, (b) a path to Antwerp that does **not** go through Lyon (US-AZ-009), because Lyon leaves.
- Address ranges are placeholders: `10.250.0.0/16` for `tst`, `10.251.0.0/16` for `prd` (ASM-509). The ranges Lyon and Antwerp use are **OPEN** (OPN-507, owner Ahmed Benali).
- Private endpoints (ES-25) make the database and storage unreachable from Lyon unless the private name resolves (plan conflict 14).
- **Verified (Microsoft Learn, "Gateway SKU Mappings", accessed 2026-12-01):** since 1 November 2025 new VPN gateways of the non-zone SKUs VpnGw1 to VpnGw5 can no longer be created, so the smallest creatable route-based SKU is **VpnGw1AZ** (zone-redundant, up to 30 site-to-site tunnels, 650 Mbps).

## Options considered

| Option | Verdict |
|---|---|
| A. One VNet + one VpnGw1AZ per environment; two connections on each gateway | **Chosen.** Environments are isolated; `tst` can be tested before `prd` exists (r1 builds `tst`, `prd` comes in r3). |
| B. One shared hub VNet with one gateway; `tst` and `prd` peered as spokes (landing-zone hub and spoke) | Saves one gateway but adds a third network, couples `tst` to `prd`, and `prd` would have to exist before `tst` can use the tunnels. Rejected for r1; revisit if a portal or other workloads arrive. |
| C. Antwerp SFTP over the public internet with an IP allow-list | Rejected: US-AZ-009 asks for a dedicated connection; exposes an on-premises file server. |
| D. ExpressRoute | Rejected: monthly cost and lead time far beyond C-04 and the 2027 timeline. |
| E. Route Antwerp traffic through Lyon | Rejected: Lyon is switched off (C-01); US-AZ-009. |

## Decision

1. **Virtual networks** `vnet-nw-orderdesk-tst-frc` (`10.250.0.0/16`) and `vnet-nw-orderdesk-prd-frc` (`10.251.0.0/16`), France Central, Azure-provided DNS. Subnets are `GatewaySubnet` (/27), `snet-nw-orderdesk-web-<env>-frc` (/26, delegated to App Service for outbound VNet integration) and `snet-nw-orderdesk-pe-<env>-frc` (/27, private endpoints). The rest of each /16 is reserved for later workloads. Detail: LLD sections 3 and 4.
2. **NSGs** on the web and private-endpoint subnets (none on `GatewaySubnet`; not allowed). Rules in LLD section 5.
3. **VPN:** `vgw-nw-orderdesk-<env>-frc`, route-based, **VpnGw1AZ**, Standard zone-redundant public IP, static routes (BGP off). **Two connections** on the same gateway: `vcn-nw-orderdesk-lyon-<env>-frc` (temporary, removed after cut-over, US-AZ-066) and `vcn-nw-orderdesk-antwerp-<env>-frc` (**dedicated** tunnel from Azure straight to the Antwerp firewall, not via Lyon). Shared keys are generated outside the repository and stored in Key Vault (ADR-016).
4. **`tst` gateway on demand:** a parameter `deployVpnGateway` (default `false` for `tst`, `true` for `prd`). It is switched on for rehearsal windows (r2: two timed copies, rollback drill, exchange test against a **test** SFTP folder) and deleted afterwards. **ASSUMPTION DA-10 (owners Ahmed Benali, Marc Dubois):** about 25 % of the month in r2 and r3; the cost model (D5) prices both always-on and on-demand.
5. **Private DNS zones** per environment, linked to that environment's VNet: `privatelink.database.windows.net`, `privatelink.blob.core.windows.net`, `privatelink.vaultcore.azure.net`.
6. **DNS across the VPN, without a DNS Private Resolver in r1 (ASSUMPTION DA-11, owner Ahmed Benali).** The copy is driven from one named migration workstation in Lyon and from `NWFS01`. Each gets a **hosts-file entry** that maps the SQL and Blob names to the private-endpoint IP addresses (the host name stays correct, so TLS works). Azure-to-Lyon name resolution is not needed: the Azure side uses IP addresses (`NWSQL01`, the Antwerp SFTP host) held as parameters. A **DNS Private Resolver** (an inbound endpoint is a notable monthly cost, **budget risk**) is added only if more than a handful of Lyon clients must reach the private endpoints (for example direct database readers, RO-05); the Bicep keeps `deployDnsResolver` (default `false`) and a reserved /28 `10.25x.3.0/28` for it.
7. **No hub, no Azure Firewall, no management-group redesign in r1.** This is an opt-out of the landing-zone hub-and-spoke pattern with a rationale: the budget (C-04) and two small workloads. Landing-zone alignment is `none-with-rationale`; whether Northwind's tenant already has management groups or policies to inherit is **OPEN** (DO-17).
8. **After cut-over** the Lyon connection, its local network gateway and the hosts entries are removed (US-AZ-066). The Antwerp connection stays until StockPilot leaves Antwerp (2028 at the earliest, C-03). The on-premises SMTP relay `smtp.northwind.local` is not reachable from Azure after Lyon goes (BLK-14): out of r1, **OPEN** (OPN-04, OPN-16).

## Consequences

- (+) `tst` and `prd` cannot affect each other; the Antwerp path is independent of Lyon from the first day.
- (+) Private endpoints work without extra DNS servers.
- (-) **Budget risk (largest network lines), now priced** (`docs/migration/cost-estimate.md`, base case): prd gateway EUR 139.72, two connections EUR 20.00 and public IP EUR 3.36 a month (P07 to P09); `tst` gateway on demand EUR 0 / 40.88 / 163.08 a month at 0 / 183 / 730 hours; eight private endpoints EUR 53.14 (P10 and T05). The Bicep budget placeholders (EUR 1,200 `prd`, EUR 300 `tst`) are **not derived from the cost model** and the 300 is exceeded in the base case if the `tst` gateway runs all month (366.17): **OPEN, owner Marc Dubois** (CE-O8, DO-16). If the verdict gets worse, the levers are: keep the tst gateway off outside rehearsals, then drop tst private endpoints (OPN-303: owner decision, not pre-answered). Deciders for the on-demand policy: Ahmed Benali with Marc Dubois (CE-O9).
- (-) A gateway takes time to create (assume 30 to 45 minutes, **ASSUMPTION DA-33**, owner Ahmed Benali, listed in HLD section 11), so rehearsal windows start with gateway creation.
- (-) Static routes mean the Lyon and Antwerp prefixes must be known (OPN-507) before the connections can be configured.
- (-) The Antwerp firewall must accept a second tunnel and a pre-shared key (PO-03, DO-06, owner Ahmed Benali with Pieter Janssens).
