# ADR-007: Identity - Entra ID for staff, managed identities for data, audit "who" format

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Owner (decides) | Ahmed Benali, IT Manager; audit format: Lena Varga |
| Sources | NFR-04, NFR-05, NFR-08, CS-03, CS-04, CS-09, ES-17, ES-25, ASM-517, OQ-01, RA-02, RA-04, RO-12, OPN-02, OPN-12, PAIR-01, PAIR-02 |
| Blockers addressed | BLK-01, BLK-02, BLK-07 |
| Stories | US-AZ-014, US-AZ-016, US-AZ-017, US-AZ-053, US-AZ-054 |
| Related | ADR-001, ADR-002, ADR-006, ADR-015, ADR-016 |
| Status | Proposed |

**Y-statement.** In the context of Order Desk signing staff in with Windows Integrated Authentication against `NORTHWIND` (CS-04) and storing the signed-in name as the audit "who" (BLK-01), facing an App Service app that is not in the domain (RA-02) and an Entra ID tenant already synchronised from Active Directory (CS-09), we decided to use **App Service built-in authentication with Microsoft Entra ID (assignment required, access by group)** for staff, and **user-assigned managed identities** for every connection to data, with **no secret anywhere**, to meet NFR-04 and NFR-05, accepting that the audit "who" changes format at cut-over and that the code-level sign-in belongs to the .NET track (OPN-02, OPN-12).

## Context

- Staff identities exist in Entra ID through Entra Connect (CS-09). Customer identity is **out of scope** (OQ-01, OPN-06, US-AZ-069 unplanned).
- Today any signed-in domain user can see any order and change any status (BLK-07). With Entra the audience would be "whoever the tenant lets in", so access must be restricted explicitly.
- The audit columns `CreatedBy` and `ChangedBy` are `NVARCHAR(100)` and hold `User.Identity.Name`, today `NORTHWIND\jsmith` (BLK-01, `001-schema.sql:44, 69`). Seven years of audit (NFR-08) will therefore mix two formats.
- **Verified (Microsoft Learn, "Configure Microsoft Entra authentication - App Service", 2026-04):** the app can use a managed identity as a **federated credential** instead of a client secret (app setting `OVERRIDE_USE_MI_FIC_ASSERTION_CLIENTID`, `clientSecretSettingName` set to it); available for workforce configurations.

## Options considered

| Option | Verdict |
|---|---|
| A. App Service authentication (Entra) in front of the app, code reads the identity from the injected claims | **Chosen for r1**: no code needed to start the sign-in; needs the small code change to read the user (hand-off change 1). |
| B. Sign-in in code (OWIN or MSAL) | Possible later by the .NET track (OPN-02); not required to host the app. |
| C. Entra Domain Services or a domain-joined VM to keep Windows authentication | Rejected: extra servers and cost; against ES-21, C-02. |

## Decision

1. **Staff sign-in:** App Service authentication on `app-nw-orderdesk-<env>-frc` with the Microsoft identity provider, `Require authentication`, redirect to sign-in, token store on the local file system (one instance, **ASSUMPTION DA-24**). **Excluded path:** `/health` only (the availability test and health check, ADR-008).
2. **No client secret:** the app registration trusts the **web app's user-assigned managed identity as a federated credential** (setting `OVERRIDE_USE_MI_FIC_ASSERTION_CLIENTID` holds that identity's client id, which is not a secret). The app registration and the enterprise application are created by a tenant administrator, not by the Bicep skeleton (ASM-517); tenant id and client id are deployment parameters (US-AZ-016, US-AZ-017). **OPEN:** tenant and app-registration settings (OPN-12, DO-11, owner Ahmed Benali).
3. **Who may use it:** the enterprise application has **user assignment required** and is assigned to the group `sg-nw-orderdesk-staff` (proposed name, **ASSUMPTION DA-23**). **"Assignment required" is an Entra tenant setting outside Bicep (ASM-517): nothing in the IaC sets it and nothing yet evidences it (review fix F-11).** It is on the post-deployment manual configuration list of LLD section 11, with an evidence step (screenshot or CLI read-out by Ahmed Benali, **OPEN DO-31**). A second group `sg-nw-orderdesk-staff-writers` is reserved for the status-change role once the .NET track adds roles (BLK-07, change 2). Conditional Access (multi-factor, compliant device) is **OPEN** (owner Ahmed Benali).
4. **Managed identities:** two user-assigned identities per environment: `id-nw-orderdesk-web-<env>-frc` (web app) and `id-nw-orderdesk-xchg-<env>-frc` (exchange), plus `id-nw-orderdesk-deploy-<env>-frc` for the pipeline (ADR-015). User-assigned, not system-assigned, so that role assignments and database users exist before the app is created and survive an app rebuild; separate identities keep least privilege (the web app cannot write exchange files). Roles: LLD section 11. Database access is by **table-level grants**, not `db_datareader` / `db_datawriter` (ADR-002 decision 5, LLD section 11; OPEN-F14).
5. **Database sign-in:** SQL is Entra-only; the apps connect with `Authentication=Active Directory Managed Identity` and the identity's client id, which needs `Microsoft.Data.SqlClient` 2.1 or later (RA-04; hand-off change 3). **ASSUMPTION (RA-04, first half):** the inbox provider cannot do it.
6. **Audit "who" format (BLK-01, RO-12):** new audit rows store the **user principal name in lower case** (for example `jsmith@<tenant domain>`), read from the Entra claims; **existing rows are not rewritten**. At cut-over a one-time table `dbo.AuditIdentityMap` (old `NORTHWIND\name` to user principal name) is loaded from an Active Directory export so that the 7-year trail can be joined. **ASSUMPTION DA-21 (owner Lena Varga, with Ahmed Benali):** this is acceptable; **OPEN** RO-12. A UPN can exceed 100 characters in theory: the column length is checked in the assessment.
7. **No standing human access to data:** database administrators use the Entra group, Key Vault administration is by a break-glass group (ADR-016).

## Consequences

- (+) No password or secret for sign-in, database, storage or Key Vault (NFR-05, ES-17).
- (+) Access is explicit (assignment required, once set and evidenced, DO-31) instead of "any domain user".
- (-) The stand-alone 4.8 build cannot show the user name until the code change is made (BLK-01); until then audit rows would carry an empty or wrong "who". This is a **dependency on the .NET track** and is OPEN (OPN-02, PAIR-01); the design does not wait for it.
- (-) The audit trail has two "who" formats; the mapping table is a cut-over deliverable.
- (-) The app registration needs a tenant administrator before `tst` sign-in can be tested (ASM-517).
