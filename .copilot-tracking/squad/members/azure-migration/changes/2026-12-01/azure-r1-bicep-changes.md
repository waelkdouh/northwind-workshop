# Change record: azure-r1 Bicep (D4, IMPLEMENT stage)

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Author | Squad IaC Author, `depth=quick` |
| Plan | `plans/2026-12-01/azure-r1-migration-plan.md` deliverable D4, conflicts 1, 12, 13 |
| Design read | `knowledge-docs/engineering-standards.md` (ES-10, ES-20..ES-27), `docs/architecture/low-level-design.md` (section 8 tables, 11, 12, 14, 15), HLD, ADR-001..016 (decision sections of ADR-003, 007, 012, 015, 016 in detail), `docs/product/releases/azure-r1.md` |
| Hard limits kept | Nothing deployed. No `az login`, `az account`, `az deployment`, `what-if` or resource command was run. Only `az bicep build / lint / build-params` and local text checks. The only network reads were public: the MCR AVM registry (module fetch while compiling, ASM-307), `learn.microsoft.com` (role ids, availability-test location ids) and the public AVM README. |
| `prd` status | **Build-validated preview** in azure-r1 (plan conflict 1); azure-r3 builds production. No `prd` deployment text. |

## 1. Files created

Root: `infra/azure/orderdesk/` (see deviation D-1).

| Path | Purpose |
|---|---|
| `infra/azure/orderdesk/README.md` | Layout, placeholders, VPN key handling, validation commands |
| `tst/main.bicep`, `tst/tst.bicepparam` | `tst` entry point (resource-group scope) and its parameters |
| `prd/main.bicep`, `prd/prd.bicepparam` | `prd` entry point (preview) and its parameters |
| `tst/resource-group.bicep`, `tst/resource-group.bicepparam` | R01 for `tst` (subscription scope, one-time step) |
| `prd/resource-group.bicep`, `prd/resource-group.bicepparam` | R01 for `prd` (subscription scope, one-time step) |
| `modules/types.bicep` | Exported types, including the **EU-only region guard** `euLocation` and `environmentName` |
| `modules/naming.bicep` | Exported functions `buildNames`, `buildTags`; `regionCodes`, `privateDnsZones`, `secretNames` (names only) |
| `modules/roles.bicep` | Built-in role ids (checked on Microsoft Learn) |
| `modules/orderdesk-stack.bicep` | Composition of everything inside the resource group, shared by both environments |
| `modules/monitoring.bicep` | R14 workspace (AVM), R15 Application Insights, workspace self-diagnostics |
| `modules/identities.bicep` | R16, R17, R18 (AVM user-assigned identities, federated credential on R18) |
| `modules/network.bicep` | R02 virtual network, R03/R04 NSGs (AVM), R11-R13 private DNS zones and links (AVM), diagnostics |
| `modules/keyvault.bicep` | R19 vault (AVM), vault role assignments, diagnostics, R20 private endpoint |
| `modules/policy-guardrails.bicep` | Two built-in Azure Policy assignments at resource-group scope: allowed locations (EU) and Key Vault RBAC model (F-05, F-09); deployed by `<env>/resource-group.bicep` |
| `tools/check-tags.py` | Reproducible tag check of the compiled template (F-23) |
| `modules/sql.bicep` | R21 server (Entra-only), R22 database, PITR and LTR, auditing, diagnostics, R25 |
| `modules/storage.bicep` | R23 and R24 (called twice): containers, lifecycle, container and account role assignments, diagnostics, R26 / R27 |
| `modules/vpn-gateway.bicep` | R05, R06, R07, R08, diagnostics (conditional on `vpn.deployGateway`) |
| `modules/vpn-connections.bicep` | R09, R10 (conditional; keys are `@secure()` parameters filled with `getSecret`) |
| `modules/web.bicep` | R28 plan, R29 web app + `authsettingsV2`, R30 function app, publishing-credential policies, diagnostics |
| `modules/alerts.bicep` | R31 availability test, R32 action group, R33 alerts, R34 processing rule |
| `modules/budget.bicep` | R35 budget with 50 / 80 / 100 % notifications |
| `modules/rbac-rg.bicep` | R18 Contributor + conditional RBAC Administrator on the resource group; operators group roles |

No generated ARM JSON is in the repository (compiled to `/tmp/nwout`, outside the repo).

## 2. Modules chosen: AVM or plain, pinned versions

Versions were read from the MCR registry tag list (latest semantic version) and **verified by compiling** on 2026-12-01 with Bicep CLI 0.49.2.

| LLD row | Module | Choice | Pin |
|---|---|---|---|
| R01 | `br/public:avm/res/resources/resource-group` | AVM | 0.4.4 |
| R02 | `br/public:avm/res/network/virtual-network` | AVM (second pass, F-08) | 0.10.2 |
| R03, R04 | `br/public:avm/res/network/network-security-group` | AVM | 0.5.4 |
| R05, R06 | `br/public:avm/res/network/virtual-network-gateway` (creates R05 itself, named by `primaryPublicIPName`) | AVM (F-08) | 0.12.0 |
| R07, R08 | `br/public:avm/res/network/local-network-gateway` | AVM (F-08) | 0.4.0 |
| R09, R10 | `br/public:avm/res/network/connection` (key through `vpnSharedKey`, a secure parameter) | AVM (F-08) | 0.1.7 |
| R11-R13 | `br/public:avm/res/network/private-dns-zone` | AVM | 0.8.1 |
| R14 | `br/public:avm/res/operational-insights/workspace` | AVM | 0.16.2 |
| R15 | `br/public:avm/res/insights/component` | AVM (F-08) | 0.8.0 |
| R16-R18 | `br/public:avm/res/managed-identity/user-assigned-identity` | AVM | 0.6.0 |
| R19, R20 | `br/public:avm/res/key-vault/vault` (private endpoint, diagnostics, roles inside the module) | AVM (F-08) | 0.15.0 |
| R21, R22, R25 | `br/public:avm/res/sql/server` (database, backups, auditing, endpoint inside the module) | AVM (F-08) | 0.23.2 |
| R23, R24, R26, R27 | `br/public:avm/res/storage/storage-account` | AVM (F-08) | 0.33.3 |
| R28 | `br/public:avm/res/web/serverfarm` | AVM (F-08) | 0.7.1 |
| R29, R30 | `br/public:avm/res/web/site` (app settings, connection strings and `authsettingsV2` through `configs`) | AVM (F-08) | 0.24.1 |
| R31 | `br/public:avm/res/insights/webtest` | AVM (F-08) | 0.3.2 |
| R32 | `br/public:avm/res/insights/action-group` | AVM (F-08) | 0.8.0 |
| R33 | `br/public:avm/res/insights/metric-alert`, `br/public:avm/res/insights/scheduled-query-rule` | AVM (F-08) | 0.4.1, 0.6.1 |
| R34 | `br/public:avm/res/alerts-management/action-rule` | AVM (F-08) | 0.2.4 |
| R35 | `br/public:avm/res/consumption/budget/rg-scope` | AVM (F-08) | 0.1.0 |

**Plain declarations that remain (F-08), each with its technical reason; OPEN item for the owner's exception: Ahmed Benali (see section 8):**

| Plain resource | Technical reason |
|---|---|
| Role assignments in `rbac-rg.bicep` (deploy identity, operators group) | The catalog has no `res` module for a role assignment (`avm/res/authorization/role-assignment` returns no tags in the registry); only a pattern module (`ptn`) exists, which is not a resource module. All other role assignments go through the AVM modules' `roleAssignments` parameter |
| Policy assignments in `policy-guardrails.bicep` | Same: only a pattern module exists for policy assignments |
| Private-endpoint metric diagnostic settings (KV, SQL, blob; `peDiag`) | The `key-vault/vault`, `sql/server` and `storage/storage-account` modules create the endpoint but expose no diagnostic setting for it (checked in their parameter lists, 2026-12-01). ES-26 asks diagnostics for every resource, so an `existing` reference plus a diagnostic setting is declared next to the module |
| Connection diagnostic settings (`vpn-connections.bicep`) | `network/connection` 0.1.7 has no `diagnosticSettings` parameter |
| Workspace self-diagnostic setting (`monitoring.bicep`) | A module cannot reference its own resource id as its diagnostic destination in the same call; declared as an `existing` reference |
| `existing` references used only to read ids or scope extension resources | Not deployments |

Earlier versions of this record gave "depth=quick" as the reason for plain resources. That was an effort reason, not a technical one, and is withdrawn: all modules the review named now use AVM.

## 3. Deviations from the LLD, ADRs and the request

| # | Deviation | Reason |
|---|---|---|
| D-1 | Root is `infra/azure/orderdesk/` instead of `infra/tst`, `infra/prd`, `infra/modules` | Plan D4, conflict 12 and ADR-012 item 7 name this path; ES-10 (`infra/`) is satisfied |
| D-2 | `main.bicep` is at **resource-group scope**; R01 is created by an extra `<env>/resource-group.bicep` (subscription scope) | ADR-012 item 2 (resource-group scope) and ADR-015 (pipeline has no subscription role). Adds 2 files per environment |
| D-3 | Both `main.bicep` files are thin and call `modules/orderdesk-stack.bicep` | Keeps one entry point per environment (ES-22) without duplicating 300 lines; per-environment differences are only `.bicepparam` values |
| D-4 | Naming and tags are exported **functions** in `naming.bicep`, not a deployed module | Module outputs cannot be used in role-assignment names (BCP120); functions keep "one naming module" (US-AZ-003) |
| D-5 | Compatibility level 120 (DA-27) is **not** set | No ARM property exists; set by T-SQL after the copy (same step as contained users, LLD section 11) |
| D-6 | Contained database users and the `nw_exchange` role are not created | LLD section 11 says Bicep cannot (ADR-002, ADR-015) |
| D-7 | Activity log diagnostic setting of the resource group (LLD 8.3, rows R31-R35, marked ASSUMPTION) is not authored | A subscription-level setting; outside the resource-group scope of `main.bicep`. Open point for the architect |
| D-8 | `exchangeEnabled=false` also disables the three exchange log alerts | tst timers are off until a rehearsal (LLD section 15); otherwise the heartbeat alert would fire constantly. prd also starts `false` (enabled at 11:30 on cut-over Sunday, LLD section 7) |
| D-9 | Both environments use the cut-over **parity** schedules and file name as the default | Plan conflict 8: intraday only after RO-07 / RO-09 are answered |
| D-10 | NSG rules 120 (Antwerp SFTP) and PE-NSG rules 120 / 130 (migration hosts) are generated only when their parameters are non-empty | Rules need a real address; `tst` carries RFC 5737 placeholders so the rules compile, `prd` has no migration hosts by default (ADR-014: copy windows only) |
| D-11 | `vnetRouteAllEnabled=false` on both apps | LLD R29 "private traffic routed"; route-all is the DO-06 fallback |

### LLD points that are unverifiable or inconsistent (for the architect; `docs/architecture/` was not edited)

| # | Discrepancy | Handling |
|---|---|---|
| L-1 | LLD 8.2 R22 "compatibility level" has no ARM property | See D-5 |
| L-2 | LLD section 12 `vpnTunnel` alert says "tunnel status down", but there is no gateway metric of that name; a log query on `TunnelDiagnosticLog` is used instead. The column `status_s` must be confirmed on the first deployed gateway | Marked in the alert description |
| L-3 | LLD section 12 event names `ExchangeExportSucceeded`, `ExchangeImportSucceeded` are in the LLD; the rejected-file event name (`ExchangeFileRejected`) is **not** and is an assumption | Confirm with the .NET track |
| L-4 | LLD R31 says availability locations "ids verified at Bicep time". Verified against the primary page: Microsoft Learn, Application Insights availability tests, section "Location population tags" (<https://learn.microsoft.com/en-us/azure/azure-monitor/app/availability>; read 2026-12-01): France Central `emea-fr-pra-edge`, West Europe `emea-nl-ams-azr`, North Europe `emea-gb-db3-azr`. Not checked in the portal. See also R-08 in section 8.7 (three locations in `prd`) | Used in `prd.bicepparam`; `tst` uses France Central |
| L-5 | LLD section 11 lists the deploy identity's RBAC Administrator limited to "the roles in this table"; ADR-015 lists fewer roles. The condition uses the full set that the Bicep assigns (8 roles) | `rbac-rg.bicep` |
| L-6 | Diagnostic category names (for example SQL database metrics `Basic`, `InstanceAndAppAdvanced`, `WorkloadManagement`) follow Microsoft Learn but cannot be checked against a subscription (no Azure access) | Residual risk, check at first deployment |

## 4. Validation (exact commands and results)

Run from `infra/azure/orderdesk`, Bicep CLI 0.49.2.

| Command | Result |
|---|---|
| `az bicep build --file tst/main.bicep --stdout > /dev/null` | exit 0, no output |
| `az bicep lint --file tst/main.bicep` | exit 0, **no warnings** |
| `az bicep build-params --file tst/tst.bicepparam --stdout > /dev/null` | exit 0 |
| `az bicep build --file prd/main.bicep --stdout > /dev/null` | exit 0, no output |
| `az bicep lint --file prd/main.bicep` | exit 0, **no warnings** |
| `az bicep build-params --file prd/prd.bicepparam --stdout > /dev/null` | exit 0 |
| same three commands for `tst/resource-group.bicep`, `tst/resource-group.bicepparam`, `prd/resource-group.bicep`, `prd/resource-group.bicepparam` | all exit 0, no warnings |

Earlier compile runs produced warnings that were fixed: `no-hardcoded-env-urls` (DNS zone names now use `environment().suffixes`), `BCP422` on `getSecret` (fixed with `!`), `no-unnecessary-dependson` (removed twice).

**Negative tests** (temporary files in `/tmp`, not in the repo): `location = 'eastus'` -> `BCP033: Expected a value of type 'francecentral' | ...` (build-params exit 1); `environment = 'prd'` against `tst/main.bicep` -> `BCP033: Expected a value of type 'tst'` (exit 1); `location = 'westeurope'` -> exit 0.

**Local text checks**

(a) `grep -rniE 'password|secret|sharedKey|accountKey|connectionString=|sas|BEGIN .*PRIVATE' infra/` -> 43 matching lines (second pass, final tree), all justified:
* comments saying "non-secret", "no client secret", "None of these is a secret";
* `secretNames` / `getSecret` / `SecretName=`: Key Vault secret **names** (`sftp-antwerp-private-key`, `vpn-psk-lyon`, `vpn-psk-antwerp`) and the app-setting reference `@Microsoft.KeyVault(VaultName=...;SecretName=...)`, no value;
* `Key Vault Secrets User` / `Key Vault Secrets Officer` role names and `roleIds.keyVaultSecrets*`;
* `lyonSharedKey` / `antwerpSharedKey` / `sharedKey:` in `vpn-connections.bicep`: `@secure()` parameters with **no default**; the compiled ARM shows the value comes from `reference.keyVault` + `secretName` (the `getSecret` pattern);
* `allowSharedKeyAccess: false` (storage: shared key **disabled**);
* `clientSecretSettingName: 'OVERRIDE_USE_MI_FIC_ASSERTION_CLIENTID'`: the NAME of an app setting that holds a managed-identity client id (federated credential, ADR-007), not a secret;
* `connectionString:` / `value:` of the `connectionstrings` config in `web.bicep`: SQL string with `Authentication=Active Directory Managed Identity;User Id=<client id>` and no password; `appInsightsConnectionString` holds an instrumentation key (DA-13: not a secret);
* `policyAssignments` / `allowedLocationsAssignment` in `policy-guardrails.bicep`: the pattern `sas` matches inside "Locations**As**signment" (false positive, no SAS token);
* README sentences "No secret is in this folder" and the heading "VPN connections and secrets" (text only).
No `password=`, no account key, no SAS token, no private key block, no SQL administrator login exists. `sas` produced no match outside the lines above.

(b) `grep -riE 'managedClusters|Microsoft.ContainerService|aks' infra/` -> **empty** (exit 1).

(c) Tags on every resource: **reproducible method** (second pass, F-23): `python3 tools/check-tags.py <env>/main.bicep` from `infra/azure/orderdesk`. The script compiles the entry point with `az bicep build --stdout`, walks every resource including all nested module templates, ignores `existing` references, and sorts each entry into `tagged`, `no-tag-type` (types with no `tags` property, a fixed list in the script), `conditional` (the resource or a nested deployment above it has `condition` or `copy`; not evaluated, mostly optional children inside Azure Verified Modules that stay empty) or `VIOLATION` (unconditional, taggable, no `tags`; exit code 1). The earlier record gave 106 / 34 / 72 from a throw-away script that was not committed and mixed these groups; those numbers are withdrawn. Real counts from the final tree (exit code 0, `VIOLATION: 0`):

| Entry point | Entries in expanded template | tagged | no-tag-type | conditional | VIOLATION |
|---|---|---|---|---|---|
| `tst/main.bicep` | 279 | 51 | 120 | 108 | 0 |
| `prd/main.bicep` | 279 | 51 | 120 | 108 | 0 |
| `tst/resource-group.bicep` | 5 | 1 | 3 | 1 | 0 |
| `prd/resource-group.bicep` | 5 | 1 | 3 | 1 | 0 |

`tagged` includes some conditional AVM children that carry `tags` (for example site slots, certificates). The `conditional` group holds 40 AVM lock resources, DNS record sets, storage queue/table/file children, SQL keys and firewall rules, and similar items that are created only when the module's optional input is set; none is set here. In-repo code: every `resource` of a taggable type has `tags: tags` and every AVM call passes `tags`. The tag keys come from one function (`buildTags`), printed in (e). Limit: conditions are not evaluated, so a conditional resource that is switched on later is not covered by this check.

(d) Allowed locations: the only region literals are in `types.bicep` (`euLocation`: francecentral, francesouth, germanywestcentral, germanynorth, northeurope, westeurope, swedencentral, polandcentral, italynorth, spaincentral; Norway, Switzerland and the UK are excluded because they are not EU member states) and in `naming.bicep` (codes for the same list); every resource `location` is the parameter, except `global` for action groups, metric alerts, processing rule (global services). Negative test above shows `eastus` is rejected.

(e) Names, produced by evaluating `buildNames` in a temporary `.bicepparam` (all match LLD 8.1 and ES-23; lengths in brackets):

| Resource | `tst` | `prd` |
|---|---|---|
| R01 | `rg-nw-orderdesk-tst-frc` (23) | `rg-nw-orderdesk-prd-frc` (23) |
| R02 | `vnet-nw-orderdesk-tst-frc` | `vnet-nw-orderdesk-prd-frc` |
| R03, R04 | `nsg-nw-orderdesk-web-tst-frc`, `nsg-nw-orderdesk-pe-tst-frc` | same with `prd` |
| subnets | `snet-nw-orderdesk-web-tst-frc`, `snet-nw-orderdesk-pe-tst-frc`, `GatewaySubnet` | same with `prd` |
| R05, R06 | `pip-nw-orderdesk-vgw-tst-frc`, `vgw-nw-orderdesk-tst-frc` | same with `prd` |
| R07-R10 | `lgw-nw-orderdesk-lyon-...`, `lgw-nw-orderdesk-antwerp-...`, `vcn-nw-orderdesk-lyon-...`, `vcn-nw-orderdesk-antwerp-...` | same with `prd` |
| R14, R15 | `log-nw-orderdesk-tst-frc`, `appi-nw-orderdesk-tst-frc` | same with `prd` |
| R16-R18 | `id-nw-orderdesk-web-tst-frc`, `id-nw-orderdesk-xchg-tst-frc`, `id-nw-orderdesk-deploy-tst-frc` | same with `prd` |
| R19 Key Vault | `kv-nw-orderdesk-tst-frc` (23 <= 24) | `kv-nw-orderdesk-prd-frc` (23) |
| R21, R22 | `sql-nw-orderdesk-tst-frc`, `NorthwindOrders` | `sql-nw-orderdesk-prd-frc`, `NorthwindOrders` |
| R23 storage | `stnworderdesktstfrc` (19, lowercase alphanumeric) | `stnworderdeskprdfrc` (19) |
| R24 storage | `stnwfnhosttstfrc` (16) | `stnwfnhostprdfrc` (16) |
| R20, R25-R27 | `pep-nw-orderdesk-{kv,sql,blob,fnhost}-tst-frc` | same with `prd` |
| R28-R30 | `asp-nw-orderdesk-tst-frc`, `app-nw-orderdesk-tst-frc`, `func-nw-orderdesk-xchg-tst-frc` | same with `prd` |
| R31-R35 | `avail-`, `ag-`, `apr-nw-orderdesk-bizhours-`, `bud-` ... `-tst-frc`; 14 `alert-nw-orderdesk-<name>-tst-frc` | same with `prd` |

The longest region code is 3 characters, so every storage name stays at most 19 and Key Vault at most 23 for any allowed region.

Tags printed by `buildTags('tst','TBD-owner','TBD-costCenter')`: `{workload: orderdesk, environment: tst, owner: TBD-owner, costCenter: TBD-costCenter}`.

## 5. Residual warnings

None from `az bicep build` or `az bicep lint`. Residual risks that the compiler cannot see: (1) diagnostic category names and some property values were written from Microsoft Learn without a subscription to confirm (L-6); (2) the `vpnTunnel` and exchange alert queries use assumed column and event names (L-2, L-3); (3) Key Vault `getSecret` from a vault with public access disabled depends on the "trusted services" bypass (DA-29), as the LLD already notes; (4) the availability of the SKUs and zones in France Central is not checked (DA-26).

## 6. Known gaps (open, not blockers for r1)

* **Placeholders** (must be replaced before any deployment): `TBD-owner`, `TBD-costCenter` (OPN-502); tenant id, client id, Entra group object ids (all-zero GUIDs, DA-23); VPN and SFTP addresses (RFC 5737 ranges, OPN-507, DO-01, DO-06); `TBD-DO-01` and `TBD-RO-03` exchange settings; alert e-mail `tbd-team-alerts@example.invalid` (DO-18); budget amounts 300 (`tst`) and 1200 (`prd`) (DO-16); deploy-identity subject `repo:TBD-org/TBD-repo:environment:<env>` (DO-15). Finance writer principal is empty (DO-07) so its assignment is skipped.
* No custom host name or certificate binding (OPN-501): the default `azurewebsites.net` name is used; the `signIn.hostName` parameter only changes the availability-test URL.
* VPN connections are off until `vpn.keyVaultResourceId` is set to a vault that holds `vpn-psk-lyon` and `vpn-psk-antwerp` (ADR-016).
* No DNS Private Resolver (`deployDnsResolver` not authored): DA-11 uses hosts-file entries; add only if DO-10 requires it.
* No Defender plans, no DDoS plan, no WAF (BUD-10..BUD-12).
* AVM coverage: see section 2 and the OPEN exception request in section 8 (F-08).
* Activity-log diagnostic setting (D-7).
* Pricing: the SKU list for `cost-manager` is the `sizing` object in each `.bicepparam`.

## 7. Mapping: stories to files (azure-r1, US-AZ-001..025)

| Story | Realised by |
|---|---|
| US-AZ-001 | `tst/resource-group.bicep`, `tst/main.bicep` (and the `prd` preview) |
| US-AZ-002 | `modules/types.bicep` (`euLocation`), `*/main.bicep`, `*/resource-group.bicep` |
| US-AZ-003 | `modules/naming.bicep` |
| US-AZ-004 | `modules/naming.bicep` (`buildTags`), every module (`tags`) |
| US-AZ-005 | `tst/` and `prd/` entry points + `.bicepparam`, `modules/orderdesk-stack.bicep` |
| US-AZ-006 | Section 4 of this record (local validation, no deployment) |
| US-AZ-007 | `modules/network.bicep`; private endpoints inside `keyvault.bicep`, `sql.bicep`, `storage.bicep` |
| US-AZ-008, US-AZ-009 | `modules/vpn-gateway.bicep`, `modules/vpn-connections.bicep`, NSG rule 120 in `network.bicep` |
| US-AZ-010 | `modules/web.bicep` (plan, web app, runtime parameter) |
| US-AZ-011 | `signIn.hostName` parameter, `modules/web.bicep`, `modules/alerts.bicep` (default host name stand-in, OPN-501) |
| US-AZ-012 | `modules/web.bicep` (one instance, no cache resource) |
| US-AZ-013 | `modules/keyvault.bicep` (vault and private endpoint) |
| US-AZ-014 | `modules/identities.bicep`, `modules/keyvault.bicep`, `modules/storage.bicep` (role assignments) |
| US-AZ-015 | Section 4 (a): no-secret scan (design of the pipeline scan is ADR-015) |
| US-AZ-016, US-AZ-017 | `modules/web.bicep` (`authsettingsV2`, `OVERRIDE_USE_MI_FIC_ASSERTION_CLIENTID`, excluded path `/health`) |
| US-AZ-018 | `modules/monitoring.bicep` and the diagnostic setting in every module |
| US-AZ-019 | `modules/monitoring.bicep` (workspace-based Application Insights), connection string setting in `web.bicep` |
| US-AZ-020 | `modules/alerts.bicep` (availability test, action group, alerts, processing rule) |
| US-AZ-021, US-AZ-022, US-AZ-023 | Not IaC (cost model D5); `sizing` objects in the `.bicepparam` files are the input |
| US-AZ-024 | Not authored here (pipeline stages, ADR-015); the validation commands of section 4 are the build stage |
| US-AZ-025 | `modules/identities.bicep` (federated credential), `modules/rbac-rg.bicep` (Contributor + conditional RBAC Administrator) |

## 8. Review follow-up (second pass, 2026-12-01): findings F-05, F-07, F-08, F-09, F-14, F-20, F-23, F-27, F-32

Source: `reviews/2026-12-01/azure-r1-review.md`. Same limits as the first pass: nothing deployed, no sign-in, only `az bicep build`, `lint`, `build-params` and local text checks. **No live test was run**; every statement about Azure behaviour below is reasoned from Microsoft Learn and the compiled output.

### 8.1 Edits per finding

| Finding | Decision and edits |
|---|---|
| **F-05** Contributor can switch a vault to access policies | **Kept Contributor, closed the route with Azure Policy** (the choice I can justify): a custom role cannot deny only the dangerous property, because the pipeline must still be able to `PUT` the vault (`Microsoft.KeyVault/vaults/write`); removing that action would stop vault redeployment. New `modules/policy-guardrails.bicep` assigns the built-in policy "Azure Key Vault should use RBAC permission model" (id `12d4fa5e-1f9f-4c21-97a9-b99b3c6611b5`, effects Audit, Deny, Disabled; read on Microsoft Learn and in the Azure policy repository; parameter `effect` = `Deny`) at resource-group scope. It is deployed by `<env>/resource-group.bicep` (administrator step): Contributor excludes `Microsoft.Authorization/*/write`, and the conditional RBAC Administrator only allows role assignments, so the pipeline identity cannot remove the assignment. `rbac-rg.bicep` carries a comment that explains the decision. `keyvault.bicep` keeps `enableRbacAuthorization: true` (checked in the compiled output). Compile-validated only. |
| **F-08** AVM coverage (ES-22) | Registry catalog read on 2026-12-01 (MCR tag lists and the public module READMEs, read-only). **Adopted AVM, pinned, compiled:** `virtual-network` 0.10.2, `key-vault/vault` 0.15.0, `sql/server` 0.23.2, `storage/storage-account` 0.33.3, `web/serverfarm` 0.7.1, `web/site` 0.24.1 (two apps), `network/virtual-network-gateway` 0.12.0, `local-network-gateway` 0.4.0, `network/connection` 0.1.7, `insights/component` 0.8.0, `insights/action-group` 0.8.0, `insights/webtest` 0.3.2, `insights/metric-alert` 0.4.1, `insights/scheduled-query-rule` 0.6.1, `alerts-management/action-rule` 0.2.4, `consumption/budget/rg-scope` 0.1.0. Names and outputs kept (the resource names, `outputs` used by other modules, private-endpoint names `pep-nw-orderdesk-*`). `private-endpoint.bicep` was deleted because the three data modules now create their own endpoints. Security properties were re-read from the compiled output after the change: Key Vault `enableRbacAuthorization=true`, `publicNetworkAccess=Disabled`; storage `allowSharedKeyAccess=false`, `publicNetworkAccess=Disabled`; SQL `azureADOnlyAuthentication=true`, `publicNetworkAccess=Disabled`; function app `ipSecurityRestrictionsDefaultAction=Deny`; plan `zoneRedundant=false`. **Still plain, with technical reasons:** see the table in section 2 (role assignments and policy assignments: no `res` module exists, only `ptn` pattern modules; private-endpoint and connection diagnostic settings: no module parameter; workspace self-diagnostics). **OPEN (owner Ahmed Benali):** approve these residual plain declarations as an exception to ES-22, or ask for the pattern modules `ptn/authorization/policy-assignment` and `ptn/authorization/resource-role-assignment`. Module-level differences to watch at first deployment (not testable here): the metric-alert module property is spelled `allof`; the gateway module creates the public IP itself. |
| **F-09** EU guard only compile-time | **Added defense in depth.** `policy-guardrails.bicep` also assigns the built-in "Allowed locations" policy (id `e56962a6-4747-49cd-b67b-bf8b01975c4c`, effect `Deny`; excludes resource groups and `global` resources by its own rule) with `listOfAllowedLocations = objectKeys(regionCodes)`, the same ten EU regions as the type `euLocation`, so there is one list of codes. Both `<env>/resource-group.bicep` files call the module with `scope: resourceGroup(<name>)` after the resource group (`dependsOn`). Compile-validated, not deployed. **OPEN (Ahmed Benali):** the policy lists all ten EU regions and cannot say "France Central primary"; France Central stays the default of `location`. A second region is still OPEN (DO-09). If the tenant already has a management-group allowed-locations policy (DO-17), the two assignments do not conflict. The administrator who runs `resource-group.bicep` needs Resource Policy Contributor or Owner. |
| **F-14** table-level SQL grants | Record only, no Bicep: see section 8.4. |
| **F-20** VPN connections priced, not deployed | `README.md` now states in one sentence that the two connections are priced but not deployed by default, names the parameter `vpn.keyVaultResourceId`, and sets the decision gate before `azure-r2` (owner Ahmed Benali). |
| **F-23** tag counts | Section 4(c) replaced: committed script `tools/check-tags.py`, method, real counts (279 entries per environment: 51 tagged, 120 no-tag-type, 108 conditional, 0 violations). The earlier 106 / 34 / 72 are withdrawn. |
| **F-27** placeholder becomes a rule | `tst.bicepparam`: `migrationHostPrefixes: []`. Checked the same pattern everywhere: `antwerpSftpHostIp` was `'203.0.113.10'` in both files and compiled NSG rule 120 plus the setting `Exchange__SftpHost`; it is now `''` in `tst` and `prd` (rule 120 is not generated; the host is OPEN DO-01). `prd.bicepparam` already had `migrationHostPrefixes: []`. |
| **F-32** plan module names | See section 8.3. Nothing to change in `infra/`. |
| **F-07** budget basis (cross-owner) | Amounts unchanged (`tst` 300, `prd` 1200). Note added to `README.md` and to the header of `modules/budget.bicep`: placeholders pending OPEN CE-O14 (owner Marc Dubois), three bases in `docs/migration/cost-estimate.md` (section 6, "Budget basis"). |

Unrequested but required by the changes: `webPlanSkuTier` (type `sizingSettings` and both `.bicepparam` files) is no longer passed to a module because `web/serverfarm` derives the tier from `skuName`; the field stays in the type and in the parameter files as documentation of the LLD and is unused (no warning from `bicep lint`). It can be removed together with the next parameter change.

### 8.2 Validation, second pass (exit codes)

Run from `infra/azure/orderdesk`, Bicep CLI 0.49.2, after the last edit.

| Command | Exit code | Warnings |
|---|---|---|
| `az bicep build --file tst/main.bicep --stdout > /dev/null` | 0 | none |
| `az bicep lint --file tst/main.bicep` | 0 | none (empty output) |
| `az bicep build-params --file tst/tst.bicepparam --stdout > /dev/null` | 0 | none |
| `az bicep build --file prd/main.bicep --stdout > /dev/null` | 0 | none |
| `az bicep lint --file prd/main.bicep` | 0 | none |
| `az bicep build-params --file prd/prd.bicepparam --stdout > /dev/null` | 0 | none |
| `az bicep build` and `az bicep lint` on `tst/resource-group.bicep` and `prd/resource-group.bicep` | 0 and 0 | none |
| `az bicep build-params` on `tst/resource-group.bicepparam` and `prd/resource-group.bicepparam` | 0 and 0 | none |
| `python3 tools/check-tags.py tst/main.bicep`, `prd/main.bicep`, both `resource-group.bicep` | 0 | `VIOLATION: 0` |
| `grep -riE 'managedClusters|Microsoft.ContainerService|aks' infra/` | no match | - |
| secret scan (section 4(a)) | 43 lines, all justified | - |

Warnings met while editing and fixed: `BCP035` missing `availabilityZone` (SQL database, set to -1 = no preference), `BCP089/BCP035` property `allOf` must be `allof` for the AVM metric-alert, `no-unnecessary-dependson` on the workspace diagnostic setting. Residual warnings: none.

### 8.3 Actual module names (F-32), for the plan

Plan D4 names modules `naming`, `tags`, `network`, `web`, `sql`, `storage`, `keyvault`, `monitoring`, `exchange`. Delivered in `infra/azure/orderdesk/modules/`: `types`, `naming` (names **and** tags, as exported functions), `roles`, `orderdesk-stack` (composition), `monitoring`, `identities`, `network`, `keyvault`, `sql`, `storage`, `vpn-gateway`, `vpn-connections`, `web` (plan, web app **and** the exchange function app), `alerts`, `budget`, `rbac-rg`, `policy-guardrails`. There is no `tags` module (tags are `buildTags` in `naming`) and no `exchange` module (the exchange function is `func` in `web.bicep`). Per environment: `main.bicep`, `<env>.bicepparam`, `resource-group.bicep`, `resource-group.bicepparam`. Tool: `tools/check-tags.py`.

### 8.4 Table-level SQL grants for the post-deployment script (F-14, input for AC-24)

Derived from the statements in `src/Northwind.OrderDesk.Core/Data/SqlOrderDeskStore.cs` and `database/003-stockpilot-exchange.sql`; line numbers are of the current code. The architect and the modernizer have since aligned their documents to this list: LLD rows R16 and R17 now carry these grants (LLD section 17.6, F-14 cascade); the approval stays OPEN-F14. Replace the LLD grant of `db_datareader` / `db_datawriter` (LLD section 11, row R16) with these; `db_owner`, `db_datareader` and `db_datawriter` are not granted to either identity.

**Web identity `id-nw-orderdesk-web-<env>-frc`** (create as a contained user `FROM EXTERNAL PROVIDER`, put in a role such as `nw_orderdesk_web`):

| Object | Permission | Statement in the code |
|---|---|---|
| `dbo.Orders` | `SELECT` | lines 35, 86 |
| `dbo.Orders` | `INSERT` | line 138 |
| `dbo.Orders` | `UPDATE` on column `Status` only (`GRANT UPDATE ON dbo.Orders(Status)`) | line 185 (`UPDATE dbo.Orders SET Status = @status WHERE Id = @id`) |
| `dbo.OrderLines` | `SELECT`, `INSERT` | lines 54, 157 |
| `dbo.OrderAudit` | `INSERT` only (the store never reads it) | line 281 |
| `dbo.Customers` | `SELECT` | line 107 |
| `dbo.Products` | `SELECT` | lines 212, 227 |
| `dbo.PriceAgreements` | `SELECT` | line 243 |
| `dbo.OrderNumberSequence` | `UPDATE` (needed for `NEXT VALUE FOR`) | line 201 |

No `DELETE`, no `EXECUTE`, no schema-level or database-level permission. If the modernizer's rewrite of the store adds a statement (for example a read of `OrderAudit` for a history page), re-derive this list.

**Exchange identity `id-nw-orderdesk-xchg-<env>-frc`** (role `nw_exchange`, LLD section 11; inputs: `003-stockpilot-exchange.sql` lines 12-20 and 29-45 for the current behaviour, LLD section 7 for the new jobs):

| Object | Permission | Source |
|---|---|---|
| `dbo.Orders` | `SELECT`; `UPDATE` on columns `Status` and `ExportedToStockPilot` only | export: `SELECT ... WHERE Status = 1 AND ExportedToStockPilot IS NULL` and `UPDATE ... SET ExportedToStockPilot, Status` (003 lines 13-20); import: `UPDATE ... SET Status = 3` (003 line 35); LLD E2, E6, I5 |
| `dbo.OrderLines` | `SELECT` | 003 line 13; LLD E2 |
| `dbo.OrderAudit` | `INSERT` only | 003 line 40; LLD E6, I5 |
| `dbo.ExchangeFile` (new table, not yet in `database/`) | `SELECT`, `INSERT`, `UPDATE` | LLD sections 7 and 11 (ADR-004); confirm the column list when the table script exists |
| application lock (`sp_getapplock`) | none expected: the procedure is executable by `public`; confirm at first run (LLD section 11 lists an `EXECUTE` grant) | LLD E0, I0 |

Not derived from code: `dbo.AuditIdentityMap` (ADR-007) needs no grant for either identity unless a later story reads it at run time.

### 8.5 OPEN items raised by this pass

| ID | Item | Owner |
|---|---|---|
| OPEN-F05 | Residual risk after the Key Vault policy: Contributor can still change other protective settings on the resource group (for example re-enable storage shared-key access, open a vault or storage firewall, change SQL public access). Recommended: assign built-in Deny policies for the same three settings (storage shared-key access, Key Vault public network access, SQL public network access; exact built-in names to be looked up when this is done) at the same scope in `policy-guardrails.bicep`, and evaluate Azure Deployment Stacks `denySettings` for the pipeline. Customer-authored deny assignments are not available in Bicep. Needs a live test in `tst` (not possible here). | Ahmed Benali |
| OPEN-F08 | Exception request to ES-22 for the plain declarations listed in section 2 (role assignments, policy assignments, three diagnostic-setting extras). | Ahmed Benali |
| OPEN-F09 | The allowed-locations policy lists ten EU regions; a narrower list (France Central plus one named secondary) needs the secondary-region decision (DO-09). The administrator step needs policy-write rights. | Ahmed Benali |
| OPEN-F14 | Approve the table-level grants of section 8.4 for the AC-24 script. | Ahmed Benali with the modernizer |
| OPEN-F20 | Decision gate for `vpn.keyVaultResourceId` before `azure-r2`. | Ahmed Benali |
| OPEN-F07 | Budget basis CE-O14; amounts stay placeholders. | Marc Dubois |

### 8.6 Not done, and why

* No live test of the policies, the AVM module behaviour or the role set (no Azure access, ES-27); results are compile-validated only.
* No custom role for the deploy identity (F-05): it cannot express the restriction without blocking vault redeployment; policy was chosen instead.
* No deny assignment (not authorable in Bicep outside Blueprints, managed applications and Deployment Stacks); recorded as OPEN-F05.
* AVM was not adopted for role assignments and policy assignments (no `res` module in the catalog); recorded as OPEN-F08.
* Budget amounts, `docs/`, the plan and the review were not edited. The plan's module names are for the Squad Lead to align (section 8.3).
* The AC-24 grants are a record only; no T-SQL file was created.
* The AVM-converted modules were compiled, but I could not compare the deployed JSON with the earlier plain version; differences in defaults inside the modules (for example how the public IP of the gateway is created) are a first-deployment check.

### 8.7 Closing re-review (`reviews/2026-12-01/azure-r1-review-2.md`), items for the iac-author

| Item | Edit |
|---|---|
| **R-02** budget flags | `prd/prd.bicepparam` line 86 "BR-01" is now "BUD-01"; section 6 "BR-10..BR-12" is now "BUD-10..BUD-12". The genuine business requirement `BR-04` in `modules/alerts.bicep` (heartbeat alert description) is unchanged. No other `BR-` text exists in `infra/azure/orderdesk/` (grep). |
| **R-05 / F-22** L-4 source | L-4 (section 3) now cites the primary page: Microsoft Learn, Application Insights availability tests, "Location population tags", <https://learn.microsoft.com/en-us/azure/azure-monitor/app/availability>; North Europe = `emea-gb-db3-azr`. |
| **R-10** stale sentence | Section 8.4: "Docs were not edited" replaced by the statement that LLD rows R16 and R17 now carry the grants (LLD section 17.6); approval stays OPEN-F14. |
| **R-08** test locations (advisory, no behaviour change) | `prd` uses three availability-test locations (`emea-fr-pra-edge`, `emea-nl-ams-azr`, `emea-gb-db3-azr`), as the LLD says; Microsoft Learn ("Create an availability test") recommends at least five. Recorded as a note in `README.md`. **OPEN-R08 (owner Ahmed Benali):** keep three, or add locations (and revisit `availabilityFailedLocationCount`, now 2) in `prd.bicepparam`; a cost and noise trade-off, not verified in the portal. |

Validation after these edits (from `infra/azure/orderdesk`, Bicep CLI 0.49.2): see the exit codes in the reply of this pass; all were 0 with no warnings.

Status: complete
