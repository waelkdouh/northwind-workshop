# Order Desk infrastructure (Bicep)

Bicep for the Order Desk and `NorthwindOrders` on Azure, release `azure-r1` (source: ES-10, ES-22, ADR-012, LLD section 8).
**Nothing here is deployed** (ES-27). `tst` is the r1 environment; `prd` is a **build-validated preview** (plan conflict 1), built in `azure-r3`.

```
infra/azure/orderdesk/
  tst/  main.bicep  tst.bicepparam  resource-group.bicep  resource-group.bicepparam
  prd/  main.bicep  prd.bicepparam  resource-group.bicep  resource-group.bicepparam
  modules/  types, naming, roles, orderdesk-stack, monitoring, identities, network, keyvault, sql, storage,
            vpn-gateway, vpn-connections, web, alerts, budget, rbac-rg, policy-guardrails
```

* `main.bicep` (one per environment, resource-group scope) calls `modules/orderdesk-stack.bicep`; all values come from the `.bicepparam` file.
* `resource-group.bicep` (subscription scope, run once by an administrator) creates R01 and assigns two Azure Policy guardrails on it: allowed locations (EU only) and "Key Vault must use the RBAC permission model". The pipeline identity has no subscription role and cannot write policy assignments (ADR-015).
* Names and tags come from `modules/naming.bicep` (exported functions): `<abbr>-nw-<workload>-<env>-<region code>` (ES-23), tags `workload`, `environment`, `owner`, `costCenter` (ES-24).
* The EU-only region list is `euLocation` in `modules/types.bicep` (compile-time guard) plus the allowed-locations policy (ES-20, NFR-03).

## Placeholders to replace before any deployment

`TBD-owner`, `TBD-costCenter` (OPN-502); tenant id, client id and Entra group object ids (all-zero GUIDs); VPN gateway and Lyon/Antwerp prefixes (RFC 5737 documentation ranges, OPN-507, DO-06); `TBD-*` exchange settings; alert e-mail (`.invalid`, DO-18); deploy-identity subject (DO-15).
`antwerpSftpHostIp` and `migrationHostPrefixes` are empty on purpose: a placeholder must never become a network rule (NSG rule 120 and the two migration rules are generated only when these are set).

**Budget amounts are placeholders pending OPEN CE-O14** (owner Marc Dubois): whether the budget is one EUR 1,500 total or one amount per environment. `docs/migration/cost-estimate.md` (section 6, "Budget basis") sets the three bases side by side: basis 1 one total (ASM-516), basis 2 per environment (`tst` 300, `prd` 1200 in the `.bicepparam` files), basis 3 the thresholds derived from basis 2. `modules/budget.bicep` takes the amount from the parameters and does not choose a basis.

**Availability-test locations (OPEN-R08, owner Ahmed Benali):** `prd` uses three test locations as the LLD says, while Microsoft Learn recommends at least five. This is a monitoring-quality note, not a template fault; add locations in `prd.bicepparam` (and revisit `availabilityFailedLocationCount`) if the owner decides so.

## VPN connections and secrets

No secret is in this folder (NFR-05, ES-17). The gateway is created when `vpn.deployGateway` is true (`prd`: true, `tst`: false).
**The two VPN connections are priced in the cost estimate but are not deployed by default.** They are created only when the parameter `vpn.keyVaultResourceId` is set to the resource id of a Key Vault that already holds the secrets `vpn-psk-lyon` and `vpn-psk-antwerp`; both `.bicepparam` files leave it empty. The keys are read with `getSecret` at deployment time (ADR-016). **Decision gate before `azure-r2` (owner Ahmed Benali):** agree who enters the pre-shared keys and when `vpn.keyVaultResourceId` is set, because the tunnels are needed for the copy rehearsals and the Antwerp exchange. Contained database users are created by a T-SQL step, not by Bicep (LLD section 11).

## Validate locally

```
az bicep build        --file tst/main.bicep --stdout > /dev/null     # same for prd
az bicep lint         --file tst/main.bicep
az bicep build-params --file tst/tst.bicepparam --stdout > /dev/null # same for prd
```

Azure Verified Modules (pinned, compiled 2026-12-01): `resources/resource-group` 0.4.4, `operational-insights/workspace` 0.16.2, `insights/component` 0.8.0, `managed-identity/user-assigned-identity` 0.6.0, `network/network-security-group` 0.5.4, `network/virtual-network` 0.10.2, `network/private-dns-zone` 0.8.1, `network/virtual-network-gateway` 0.12.0, `network/local-network-gateway` 0.4.0, `network/connection` 0.1.7, `key-vault/vault` 0.15.0, `sql/server` 0.23.2, `storage/storage-account` 0.33.3, `web/serverfarm` 0.7.1, `web/site` 0.24.1, `insights/action-group` 0.8.0, `insights/webtest` 0.3.2, `insights/metric-alert` 0.4.1, `insights/scheduled-query-rule` 0.6.1, `alerts-management/action-rule` 0.2.4, `consumption/budget/rg-scope` 0.1.0. The remaining plain declarations are listed in the change record, section 2.
