# ADR-001: Web hosting platform - Windows App Service, one instance, runtime as a parameter

| Field | Value |
|---|---|
| Date | 2026-12-01 |
| Owner (decides) | Ahmed Benali, IT Manager |
| Sources | ASM-501, ES-21, ES-23, C-01, C-02, C-06, CS-01, CS-03, CS-06, BR-13, NFR-01, RA-01, RA-02, OPN-02, OPN-12 |
| Blockers addressed | BLK-01, BLK-02, BLK-03, BLK-04, BLK-10, BLK-12 (hosting side) |
| Stories | US-AZ-010, US-AZ-011, US-AZ-012, US-AZ-049, US-AZ-050, US-AZ-051 |
| Related | ADR-007, ADR-008, ADR-009, ADR-012, ADR-015 |
| Status | Proposed |

**Y-statement.** In the context of moving Order Desk (ASP.NET MVC 5 on .NET Framework 4.8) out of the Lyon data centre before 30 June 2027 (C-01) with a six-person team that knows .NET but not containers (C-06), facing a web server that is past end of support (C-02), we decided to host it on **Azure App Service for Windows, one instance, HTTPS only, with the runtime as a deployment parameter**, to get a platform Azure patches and Northwind does not operate (ES-21), accepting that the existing build cannot run end to end without a few small code changes (BLK-01 to BLK-04) and that one instance means a restart loses the draft order (ADR-009).

## Context

- Order Desk is one web application on one server (4 vCPU, 16 GB, average CPU 18 %, peak 55 %, no load balancer) used by about 83 staff, about 60 at the Monday peak (CS-01, CS-03, CS-06).
- ASM-501 assumes App Service with HTTPS only and TLS 1.2 or later; it asks for a decision record. **ASSUMPTION (RA-01, owner Ahmed Benali):** Windows App Service runs ASP.NET MVC 5 on .NET Framework 4.8, and application settings and connection strings override `Web.config` without a code change.
- **ASSUMPTION (RA-02):** a Windows App Service app is not joined to the `NORTHWIND` domain, so Windows sign-in, the `\\NWFS01` share and the Windows Event Log do not work as today.
- The research found the 4.8 build cannot run end to end unmodified even on Windows App Service: sign-in (BLK-01), the database connection (BLK-02), the logger (BLK-03) and the invoice store (BLK-04) need a change. Which team makes the change and which build (4.8 or `net10.0`) goes live is **OPEN** (OPN-02, OPN-12, RO-16); this design does not wait for the answer.

## Options considered

| Option | Verdict |
|---|---|
| A. App Service for Windows, Premium v3 (prd) / Basic (tst), 1 instance | **Chosen.** Runs 4.8 now and `net10.0` later; PaaS (ES-21); no containers (C-06). |
| B. App Service for Linux | Rejected: cannot run .NET Framework 4.8. Becomes possible only after the `net10.0` move (.NET track). |
| C. Containers (Container Apps, Kubernetes) | Rejected: ES-21 forbids Kubernetes; the team has limited container experience (C-06). |
| D. Windows virtual machine (lift and shift) | Rejected: Northwind would keep patching a server; weakens SM-07 and C-02. |
| E. App Service, 2 instances, zone-redundant | Not now: about twice the compute cost (C-04) and `InProc` session cannot be shared (BLK-05, ADR-009). Revisit after the draft-order change. |

## Decision

1. **Plan:** `asp-nw-orderdesk-<env>-frc`, Windows. prd **Premium v3 P1v3** (2 vCPU, 8 GB), tst **Basic B1**. One instance in both (ASM-305: tst is the minimum that runs the same services).
2. **Web app:** `app-nw-orderdesk-<env>-frc`; HTTPS only; minimum TLS 1.2; FTPS disabled; basic-authentication publishing credentials disabled (deployment uses OIDC, ADR-015); Always On; client affinity on (needed by `InProc` session, ADR-009); health-check path `/health`.
3. **Runtime is a parameter** `webRuntime` with the values `netframework-4.8` (stand-in, default now) and `net10.0`. The artefact name stays the stand-in `orderdesk-web.zip` until OPN-506 is answered.
4. **Outbound** goes through regional VNet integration into `snet-nw-orderdesk-web-<env>-frc` (ADR-003); inbound is public HTTPS behind Microsoft Entra sign-in (ADR-007). There is **no** inbound private endpoint, no Application Gateway or Front Door web application firewall in r1 (**ASSUMPTION DA-12, owner Ahmed Benali**: a firewall layer would add a large monthly line against C-04; Entra sign-in with assignment required, TLS 1.2 and HTTPS-only are the r1 controls). **OPEN DO-27 (review fix F-13), owner Ahmed Benali: accept the absence of a WAF, or fund an Application Gateway WAF v2 / Front Door.** Until he decides, the risk is carried by assumption, **not accepted by the owner**. **Cost note:** a WAF is **not** in `docs/migration/cost-estimate.md` (section 17, BUD-11: at least EUR 309 a month); funding it changes the C-04 verdict.
5. **No deployment slots, no deployments Monday to Saturday 06:00 to 20:00 CET** (NFR-01); deploy in the Sunday window (CS-21). A swap or restart loses `InProc` drafts anyway. **Emergency exception (reconciled 2026-12-01, human-gated; ASSUMPTION, owner Ahmed Benali, to be confirmed by Marc Dubois):** during the hypercare week after cut-over (and later only for the same kind of fault), a deployment inside that period is allowed **only** for a production-down or data-integrity fault that cannot wait for Sunday. The named approver is **Ahmed Benali**, through the approval on the `prd` environment of the pipeline (ADR-015); Lena Varga is told before it starts because open drafts are lost on restart (ADR-009); the reason, time and approver are written in the evidence pack. No agent or automatic trigger may approve it.
6. The Function app for the StockPilot exchange runs on **the same plan** (ADR-004).

**What runs unmodified and what needs a change (for the .NET track, OPEN OPN-02):**

| Runs unmodified on this platform | Needs a change first (hand-off, not done here) |
|---|---|
| Pricing, status rules, domain types (CS-20, `PricingService.cs`, `OrderStatusRules.cs`) | Sign-in and "who" (BLK-01, BLK-07): read the Entra identity |
| MVC views and controllers, `InProc` session on one instance (BLK-05) | Database provider and Entra connection (BLK-02): `Microsoft.Data.SqlClient` |
| `ConfigurationManager` reads (app settings and connection strings override `Web.config`, RA-01, BLK-10) | Logger (BLK-03) and invoice store (BLK-04) |
| | `/health` action, `debug="false"`, secure cookies, culture (BLK-11, BLK-12, BLK-13) |

## Consequences

- (+) Azure patches the operating system and web server; the 2012 R2 server and ESU can go (C-02, SM-07).
- (+) Same operating model for the web app and the exchange (one plan, one deploy surface).
- (-) One instance: a platform restart or patch interrupts users for a few minutes and drops drafts. NFR-01 (99.5 % in business hours) is met by planning deploys outside business hours; **measurement period is OPEN** (OPN-302).
- (-) P1v3 is the smallest size the research data supports: CS-06 peak of 55 % of 4 vCPU is about 2.2 vCPU-equivalents, which is at the edge of 2 vCPU. **ASSUMPTION DA-03 (owner Ahmed Benali):** faster Azure cores and lower operating-system overhead make 2 vCPU enough; US-AZ-051 checks it against real load in r3. The lever is P2v3 (about twice the plan cost): a **budget risk** (C-04).
- (-) No web application firewall (DA-12) is a security residual risk the owner must accept or fund (**OPEN DO-27**, Ahmed Benali; not in the cost estimate, BUD-11).
- The portal load (ASM-10, about 175 concurrent users) is a later sizing question (US-AZ-051), not r1.
