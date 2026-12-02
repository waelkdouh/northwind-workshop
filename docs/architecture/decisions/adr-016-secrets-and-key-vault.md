# ADR-016: Secrets - Key Vault with RBAC and managed identity, no secret in code or configuration

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Owner (decides) | Ahmed Benali, IT Manager |
| Sources | NFR-05, ES-17, ES-25, CS-13, ASM-307, US-AZ-013, US-AZ-014, US-AZ-015, PAIR-02, RA-04, RA-12 |
| Blockers addressed | BLK-02, BLK-18 (the SFTP credential), BLK-10 |
| Stories | US-AZ-013, US-AZ-014, US-AZ-015, US-AZ-052, US-AZ-053 |
| Related | ADR-003, ADR-004, ADR-006, ADR-007, ADR-015 |
| Note | Added by the architect: the plan has no separate record for secrets (NFR-05); numbered ADR-016. |
| Status | Proposed |

**Y-statement.** In the context of NFR-05 ("no secret in source code or configuration files in the repository"), facing three secrets that cannot be avoided (the SFTP private key for Antwerp and the two pre-shared keys of the VPN tunnels) and one connection string that has no password today (BLK-02), we decided to **keep the unavoidable secrets in one Key Vault per environment (RBAC authorization, private endpoint, soft delete and purge protection), read them only through managed identities and Key Vault references, and design every other connection to be password-free**, accepting that secret values are entered out of band by a named person.

## Decision

1. **Key Vault** `kv-nw-orderdesk-<env>-frc`: Standard SKU, **RBAC authorization** (no access policies; **enforced by the built-in policy "Azure Key Vault should use RBAC permission model" with effect Deny at resource-group scope**, `modules/policy-guardrails.bicep`, because the deploy identity keeps Contributor, ADR-015 decision 2; review fix F-05), public network access disabled, one private endpoint (ES-25), soft delete 90 days, **purge protection on in prd** (tst: off, so it can be torn down; **ASSUMPTION**, owner Ahmed Benali), diagnostics to the workspace (audit events). one private endpoint (ES-25), soft delete 90 days, **purge protection on in prd** (tst: off, so it can be torn down; **ASSUMPTION**, owner Ahmed Benali), diagnostics to the workspace (audit events).
2. **Secrets inventory (names only):** `sftp-antwerp-private-key` (SSH private key for the exchange), `vpn-psk-lyon` and `vpn-psk-antwerp` (pre-shared keys of the two tunnels). No other secret exists. SQL is Entra-only (no password), storage uses managed identity with shared-key access disabled, the sign-in uses a managed-identity federated credential (ADR-007), telemetry uses the Application Insights connection string, treated as not a secret (DA-13).
3. **Who reads:** the exchange identity has `Key Vault Secrets User` (it reads `sftp-antwerp-private-key` through a **Key Vault reference** in an app setting); the web identity has `Key Vault Secrets User` for later references. **Who writes:** a named administrator through a break-glass group with `Key Vault Secrets Officer`, time-limited, with membership activated through **Privileged Identity Management** (just-in-time, time-bound, approval) (**ASSUMPTION DA-36**, owner Ahmed Benali: PIM licensing is not stated in `knowledge-docs`; if it is not confirmed, a named administrator is added to the group by a ticketed change and removed after use); values are generated outside the repository (a key pair for SFTP, random keys for the tunnels) and entered once.
4. **VPN keys in Bicep:** the Bicep never contains a key value; the connection takes the key from a `@secure()` parameter that reads the Key Vault secret at deployment time (`getSecret`), which needs the vault's "allow trusted Microsoft services" and the `enabledForTemplateDeployment` option while the rest of the access stays private (**ASSUMPTION DA-29**, owner Ahmed Benali; if refused, the key is set on the connection by a post-deployment step). **As built (reconciled 2026-12-01):** the two connections (R09, R10) are created **only when a Key Vault resource id is supplied** (`vpn.keyVaultResourceId`) for a vault that already holds `vpn-psk-lyon` and `vpn-psk-antwerp`; both parameter files leave it empty, so as written **no connection is deployed** until the keys exist (cost estimate D1). Owner Ahmed Benali: set the id before `azure-r2`.
5. **Checks:** US-AZ-015 and the pipeline scan the infrastructure code and parameter files for password, secret, key and connection-string-with-password patterns; the only allowed matches are Key Vault secret names and references. A `.bicepparam` holds no secret value.
6. **Rotation:** the SFTP key yearly and on staff change (**ASSUMPTION**, owner Ahmed Benali); the Lyon tunnel key is discarded when the tunnel is removed (US-AZ-066); the Antwerp tunnel key yearly.
7. **Connection strings** hold only the server name, database name, `Authentication=Active Directory Managed Identity` and the identity's client id (not a secret) (LLD section 10).

## Options considered

| Option | Verdict |
|---|---|
| A. Key Vault (RBAC) + managed identities + references | **Chosen.** |
| B. App settings holding the values | Rejected: secret in configuration (NFR-05). |
| C. Access-policy Key Vault | Rejected: RBAC is the current model and fits the role table. |
| D. Certificates instead of pre-shared keys for the tunnels | Not available to the Lyon and Antwerp firewall devices (unknown, **OPEN** DO-06); revisit when the device types are known. |

## Consequences

- (+) The only secrets are three named entries in one place with an audit log; nothing in the repository.
- (-) The vault is private, so administrators set secrets from a network that can reach it (the VPN or a jump path) or by the portal with a private-network exception: **OPEN** (owner Ahmed Benali).
- (-) `getSecret` at deployment depends on DA-29.
- (-) Time-limited break-glass membership depends on PIM licensing (DA-36, owner Ahmed Benali); unconfirmed.
