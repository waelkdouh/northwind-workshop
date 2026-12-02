# ADR-015: CI/CD identity - OpenID Connect federation, no stored secret (design only)

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Owner (decides) | Ahmed Benali, IT Manager |
| Sources | NFR-05, ES-17, ES-22, ES-25, ES-27, CS-19, C-06, ASM-504, OPN-506, PAIR-06 |
| Blockers addressed | BLK-08 (deploy side) |
| Stories | US-AZ-024, US-AZ-025, US-AZ-006, US-AZ-015 |
| Related | ADR-007, ADR-012, ADR-016 |
| Note | Added by the architect: the plan's ADR list has no record for the pipeline identity (US-AZ-025); numbered ADR-015 per the plan's "never reuse a number" rule. |
| Status | Proposed |

**Y-statement.** In the context of a deployment that today is "publish from Visual Studio to a file share and an administrator copies the files" (CS-19), facing a rule that no secret is stored anywhere (NFR-05, ES-17), we decided that the pipeline signs in to Azure with **OpenID Connect workload identity federation to a user-assigned managed identity per environment, scoped to that environment's resource group**, to remove any stored client secret or publish profile, accepting that the pipeline platform (GitHub Actions or Azure DevOps) is not yet chosen (**OPEN DO-15**).

## Context

- Nothing is deployed from this workshop (ES-27, ASM-504): this is a design, validated by review. The artefact name is the stand-in `orderdesk-web.zip` (OPN-506); the old project format needs a Windows build agent with Visual Studio Build Tools (BLK-08, hand-off change 15).
- Both GitHub Actions and Azure DevOps support federated credentials to Azure. The repository is hosted on GitHub; Azure DevOps work items are optional (ES-28).

## Options considered

| Option | Verdict |
|---|---|
| A. User-assigned managed identity with a federated credential (OIDC), per environment | **Chosen.** |
| B. Service principal with a client secret or certificate stored in the pipeline | Rejected: a stored secret (NFR-05). |
| C. Web app publish profile (basic authentication) | Rejected: a shared credential; basic authentication is disabled (ADR-001). |

## Decision

1. **Identity:** `id-nw-orderdesk-deploy-<env>-frc` with a **federated identity credential** whose subject is the pipeline's environment: for GitHub Actions `repo:<org>/<repo>:environment:<env>`, issuer `https://token.actions.githubusercontent.com`, audience `api://AzureADTokenExchange` (**stand-in**; Azure DevOps uses its own issuer and subject, **OPEN DO-15**).
2. **Scope and roles:** `Contributor` on the environment's resource group, plus `Role Based Access Control Administrator` on the same group **restricted by a condition** to the **eight roles the Bicep assigns** (`infra/azure/orderdesk/modules/rbac-rg.bicep`): Storage Blob Data Reader, Storage Blob Data Contributor, Storage Blob Data Owner, Key Vault Secrets User, Key Vault Secrets Officer, Reader, Monitoring Reader, Log Analytics Reader (same list as LLD section 11). No subscription-level role, so the **resource group itself (R01) is created by a one-time, subscription-scope step** (`<env>/resource-group.bicep`) run by a named administrator, not by the pipeline. **ASSUMPTION (owner Ahmed Benali):** this is enough to deploy the Bicep; checked in review. **Review follow-up (Bicep change record section 8, F-05, F-09):** the identity **keeps `Contributor`** because a custom role cannot deny only the dangerous property without blocking vault redeployment; the route to switch a vault to access policies and the route to a non-EU region are closed by two **built-in Azure Policy assignments** at resource-group scope (`modules/policy-guardrails.bicep`, LLD section 11 and ADR-012 decision 4). `Contributor` excludes `Microsoft.Authorization/*/write`, and the conditional RBAC Administrator only allows role assignments, so the pipeline cannot remove the assignments. Residual risk (Contributor can still re-enable storage shared-key access, open a firewall, or change SQL public access) is **OPEN-F05**; the exception for plain declarations is **OPEN-F08**; the ten-region list versus one named secondary is **OPEN-F09** (all owner Ahmed Benali, HLD DO-30). Compile-validated only; no live test.
3. **Database changes** (contained users, `ExchangeFile`, `AuditIdentityMap`) run as a separate, approved step using an Entra administrator; the deploy identity gets no standing database rights (**OPEN**, owner Ahmed Benali).
4. **Stages (US-AZ-024):** build (Windows agent) -> unit tests -> `az bicep build` and lint -> no-secret scan (`grep` for password, secret, key patterns, US-AZ-015) -> what-if for `prd` (preview only until r3) -> deploy `tst` after review -> deploy `prd` after manual approval inside the Sunday window (ADR-009, ADR-014). No deployment Monday to Saturday 06:00 to 20:00 CET, except the human-gated emergency exception in ADR-001 decision 5.
5. **Environment protection:** the `prd` environment requires an approver; the federated subject is bound to that environment, so only that job can use `prd`.

## Consequences

- (+) No secret to leak or rotate; access is bound to the repository and environment.
- (-) The pipeline platform choice and the tenant permission to create federated credentials are open (DO-15).
- (-) Conditional RBAC administration is more complex than `Owner`; accepted to avoid broad rights.
