# ADR-020: Staff sign-in and audit identity - in-code OpenID Connect against Entra ID, deny by default, name claim as the audit "who"

| Field | Value |
|---|---|
| Date | 2026-12-06 |
| Track and release | `track-dotnet`, `dotnet-r1` (ES-30, ES-31) |
| Owner (decides) | Ahmed Benali, IT Manager; audit format and the privacy of the name: Lena Varga |
| Sources | NFR-04, NFR-05, NFR-08, ES-17, ES-19, CS-04, CS-09, BR-13, ASM-616, ASM-619, OPN-02, OPN-12, RO-12, RO-13, RA-02, AC-04, AC-08, AC-09, ADR-007, ADR-016, ADR-009 |
| Release stories enabled | US-NET-019, US-NET-020, US-NET-021, US-NET-009 (sign-in default) |
| Relation to azure-track records | **Refines** ADR-007 decision 1 (staff sign-in: in-code OpenID Connect instead of App Service built-in authentication), decision 2 (no client secret, managed-identity federated credential: **adopted**) and decision 6 (audit "who": **differs**, below). **Leaves to the azure track** decision 3 (group, assignment required, Conditional Access) and decision 4 (identities). No azure record is edited. |
| Related | ADR-007, ADR-009, ADR-016, ADR-017, ADR-018, ADR-021 |
| Status | Proposed (nobody has approved this record; unattended run, `depth=quick`) |

**Y-statement.** In the context of Order Desk signing staff in with Windows authentication and storing `User.Identity.Name` (today `NORTHWIND\jsmith`) as `CreatedBy` and `ChangedBy` (CS-04, BLK-01), facing a hosted app that is not in the domain (RA-02) and an approved release story that asks for sign-in in code with Microsoft Entra ID (US-NET-019), we decided to **sign staff in with OpenID Connect against Entra ID inside the application (authorization-code flow with PKCE, no client secret setting), refuse every request that is not signed in, accept a return address only if it is local, and store the identity's name claim, trimmed and exactly as issued, as the audit "who" (refused when empty or longer than 100 characters)**, to keep the meaning of the audit columns and to let the build run with or without platform authentication in front of it, accepting that real sign-in was not shown (no tenant), that the format of the "who" differs from ADR-007 decision 6, and that no role check was added.

**In plain words (ES-01).** Staff sign in with their Northwind work account. Anyone who is not signed in is sent to the sign-in page, never shown an order. The name that appears on an order or a status change is the name the sign-in service gives; the application does not alter it.

## Context

- Today: Windows authentication, `deny users="?"`, name stored in two audit columns of `NVARCHAR(100)` (BLK-01; `Web.config`, `OrdersController`, `SqlOrderDeskStore`). Seven years of audit (NFR-08) will mix formats at cut-over whichever option is chosen. (source: CS-04, NFR-08, ADR-007 context)
- ADR-007 chose **App Service built-in authentication** with the identity read from injected claims, a managed identity as federated credential (no secret), assignment required by group, and a **lower-case user principal name** as the audit value with a mapping table. In-code sign-in was left "possible later by the .NET track" (ADR-007 option B, OPN-02). (source: ADR-007 decisions 1 to 3 and 6)
- The approved story US-NET-019 asks for in-code sign-in with `Authentication:Staff:Authority` and `:ClientId`; US-NET-020 and ASM-616 say the name claim is stored as issued. Approved stories outrank Proposed ADRs (plan section 1, LB-01, LB-02). (source: US-NET-019, US-NET-020, ASM-616, ASM-619)
- Tenant, app registration and credential are owned by the azure track and are **OPEN** (OPN-02, OPN-12). (source: OPN-02, OPN-12)

## Options considered

| Option | Verdict |
|---|---|
| A. In-code OpenID Connect (`Microsoft.AspNetCore.Authentication.OpenIdConnect`), cookie session, platform authentication optional on top | **Chosen.** Matches US-NET-019; works in any host. |
| B. App Service built-in authentication only (ADR-007) | Not chosen for the code: the build would depend on the platform to be secure. The azure track may still switch it on in front; the code does not depend on it. |
| C. `Microsoft.Identity.Web` | Not chosen: one more package; the plain handler suffices (assumption P1, owner Ahmed Benali). |
| D. Keep Windows authentication through a domain join | Rejected: ADR-007 option C, ES-21, C-02. |
| E. Client secret setting for the app registration | Rejected: NFR-05, ES-17; no secret setting exists. |

## Decision

1. **Sign-in.** Cookie authentication with OpenID Connect as the challenge scheme; authorization-code flow with PKCE (`S256`); `SaveTokens` off; `MapInboundClaims` off; `IdentityModelEventSource.ShowPII` off. Settings `Authentication:Staff:Authority` (absolute `https` address) and `Authentication:Staff:ClientId`; start-up stops naming the missing or invalid setting. (source: US-NET-019, ASM-619, ES-17)
2. **Credential: no secret.** `Authentication:Staff:CredentialType` is `FederatedIdentity` (default; a managed identity supplies the client assertion through `IClientAssertionProvider`, optional `Authentication:Staff:ManagedIdentityClientId`) or `None`, accepted **only** in Development and Testing and rejected at start-up otherwise. There is **no** `ClientSecret` setting. A certificate-based assertion can be added behind the same seam; **it was not written** (OPEN-1). This adopts ADR-007 decision 2 and ADR-016's "no secret". (source: NFR-05, ADR-007 decision 2, ADR-016)
3. **Deny by default.** The fallback authorization policy is `RequireAuthenticatedUser`; it also challenges addresses that match no endpoint. `[AllowAnonymous]` exists only on `Home.Error` and `Account.SignedOut` (a test enumerates every controller action and fails if another is anonymous). Missing settings stop the start-up, and an unreachable discovery document gives an error response, never anonymous access (both seen in a local Kestrel run). (source: US-NET-009, US-NET-019)
4. **Cookies and forms.** Authentication, anti-forgery, TempData, correlation and nonce cookies are secure-only (`SecurePolicy=Always`, read in tests). Anti-forgery is checked globally on every POST. Data-protection keys: `SetApplicationName("Northwind.OrderDesk")`; keys persist to `OrderDeskWeb:DataProtectionKeyPath` when set, otherwise the framework default; **production must set a persistent folder outside the repository** (single instance assumed, ADR-009); keys are **not encrypted at rest** (OPEN-6; also affects ADR-021). (source: AC-04, ADR-009)
5. **Sign-out and return addresses (US-NET-021).** `SignOut` is **POST only** with an anti-forgery token (GET gives 405); it takes no address and returns to the constant local path `/Account/SignedOut`. `SignIn(returnUrl)` accepts the address only if `Url.IsLocalUrl` is true (tested with `https://evil.example/`, `//evil.example/`, `/\evil.example`, `javascript:` and none); anything else lands on the home page. (source: US-NET-021)
6. **Audit "who" (LB-02).** `NameClaimType` is `preferred_username`; `IUserContext.UserName` is that claim trimmed, case unchanged. A name that is empty or longer than 100 characters (`CreatedBy` and `ChangedBy` are `NVARCHAR(100)`) is refused **before any save**, with the message "Your sign-in has no user name, so nothing was saved." Copying an order is refused for the same reason (no draft key, ADR-021). Existing rows are not rewritten. (source: US-NET-020, ASM-616, NFR-08)
7. **No role check added.** Any signed-in staff member can view orders and change status, exactly as today. The staff-writers group of ADR-007 decision 3 and AC-09 have no story (OPEN-13). (source: ES-19, AC-09)

## Consequences

- (+) No secret in files, no anonymous path, no open redirect, and a signed-in-only application even if the platform authentication is off.
- (+) Staff see no change in what "created by" means; the audit columns keep a person's name.
- (-) **Difference from ADR-007 decision 1, recorded:** in-code sign-in instead of platform authentication. If the azure track also switches platform authentication on, both layers run; the code does not need it. **OPEN-1 (OPN-02, OPN-12, owner Ahmed Benali):** tenant, app registration, redirect address, credential (federated identity or certificate), "assignment required" (ADR-007 decision 3, DO-31). Without these no real sign-in can be shown.
- (-) **Difference from ADR-007 decision 6, recorded:** ADR-007 stores the lower-case user principal name and loads `dbo.AuditIdentityMap` at cut-over. This record stores the claim as issued, so the same person may appear with different letter case, and a `preferred_username` claim is **assumed** (platform knowledge, not verified, no tenant) to carry the user principal name or e-mail address, which can exceed 100 characters. **OPEN-8 (RO-12, owner Lena Varga with Ahmed Benali):** confirm the final audit format; if lower case is wanted it is one line in `HttpContextUserContext`, plus the join rule of the identity map.
- (-) The draft store keys on this name (ADR-021); `preferred_username` can change or be reused. **OPEN (owner Ahmed Benali):** consider an immutable identifier such as the `oid` claim (needs an `IUserContext` change in `Core`).
- (-) **Privacy (light, ES-01):** the audit name is personal data, kept as today for seven years (NFR-08). Nothing new is collected: tokens are not stored, and no new entry about people is logged. The existing order-created log line carries the name (ADR-019). Retention and who may read the audit are not changed by this record (owner Lena Varga).
- (-) **Not proven:** real sign-in, token redemption, a real client assertion, Conditional Access. Tested only with a test-only header-driven authentication handler that exists in the test assembly and is registered only by the test factory. (source: US-NET-019 AC4, ASM-602)
- (-) Logout from Entra uses the provider's end-session endpoint (tested as a redirect); single sign-out of other apps is not designed.

## Amendment 2026-12-06 (review follow-through, D5)

* **Decision 2 amended (review M-06):** `CredentialType=None` is accepted only in the Development environment, or in an in-process test host that registers `TestHostMarker` in code. The `Testing` environment name is no longer accepted.
* **Decision 1 amended (review M-07):** start-up stops if `Authentication:Staff:Authority` is `common`, `organizations` or `consumers`; the tenant's own authority is required. `ValidateIssuer` is set explicitly, so the issuer in the tenant's discovery document is the only accepted issuer. `ValidIssuer` is not set separately (it would repeat the authority). Not verified against a real tenant (OPEN-1, owner Ahmed Benali).
* **Consequence added (review L-06):** the draft key is the name claim compared exactly (ordinal), so a change of letter case starts a new, empty draft (OPEN-14).
* **Residual risk (review R2-02, OPEN-18; owner Squad Implementor for the code, Ahmed Benali accepts until then):** the `Development` environment name still accepts `CredentialType=None` and `appsettings.Development.json` (`CredentialType: None`, `AllowedHosts: *`) ships in the publish output. **Recommended guard (not written):** refuse the Development environment when the App Service site-name variable (`WEBSITE_SITE_NAME`) is set, and keep that file out of the publish output.
* **Residual risk (review R2-07, OPEN-20; owner Squad Implementor):** the tenant check rejects the three aliases but still accepts an authority with no tenant segment (for example `https://login.microsoftonline.com`); the failure then appears at sign-in, not at start-up. Found by reading the code, not executed. Recommended: also refuse an empty tenant segment and add a test case.
* **Cross-track (review R2-03, OPEN-19; read only; owner Ahmed Benali, azure-migration track):** `infra/azure/orderdesk/modules/web.bicep` sets no `Authentication__Staff__Authority`, `Authentication__Staff__ClientId` or `ASPNETCORE_ENVIRONMENT`, and its `authsettingsV2` block turns on App Service built-in authentication that could run alongside this in-code sign-in (untested).
