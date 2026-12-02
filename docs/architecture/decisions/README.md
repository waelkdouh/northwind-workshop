# Decision records - Order Desk move to Azure (release `azure-r1`)

| Field | Value |
|---|---|
| Stage | Target architecture (HLD and LLD), `depth=quick`, 2026-12-01 |
| Format | Y-statement plus MADR-style sections: context with sources, options considered, decision, consequences, related records (ES-02) |
| Naming | `adr-nnn-<kebab-title>.md`, three digits, a number is never reused (plan section 5) |
| Index owner | Azure architect; ADRs are authored for the ADR Creator hand-off (`ADR Creator` can re-issue them with the `adr-author` skill) |
| Status | Proposed - nobody has approved any record; each record names the person who decides |

**Naming and folder note.** The plan (section 5) names the files `docs/architecture/adr-nnn-<kebab-title>.md`. The request for this stage asked for the records and this index in `docs/architecture/decisions/`. The **file names follow the plan**; the **folder follows the request**, because the index (`README.md`) is requested there. Reason recorded here so the reviewer and the migration plan's validation command (`grep -L "(source:" docs/architecture/*.md`) can be adjusted to `docs/architecture/decisions/*.md`.

**Reconciliation 2026-12-01.** All records stay **Proposed**. After the migration plan, the Bicep and the cost estimate were written, these records changed: ADR-001 (emergency-deployment exception), ADR-002 (option A2 struck, rehearsal sizing, compatibility level as T-SQL), ADR-003 (priced budget lines, budget placeholders OPEN), ADR-004 (first export after cut-over, `ExchangeFile` seeding), ADR-005 and ADR-013 (audit-gap owner OPEN), ADR-008 (`/health` without database query in `tst`), ADR-009 (exception), ADR-010 (restore point, restore estimate not yet evidenced, backup cost wording), ADR-012 (resource-group step, actual infra path), ADR-014 (BACPAC method, slowest-copy gate, date, replication conditions, carry-back rollback), ADR-015 (eight roles), ADR-016 (VPN connections gated). Details: LLD section 17.

**Review fixes 2026-12-01.** All records stay **Proposed**. Changed: ADR-001 (open decision on a WAF, DO-27), ADR-002 and ADR-007 (table-level SQL grants instead of `db_datareader` / `db_datawriter`; ADR-007 "assignment required" is an Entra setting outside Bicep, evidenced by hand), ADR-003 and ADR-006 and ADR-004 (inline assumptions now have ids DA-33 to DA-35), ADR-004 (BR-04 is a BA-02 requirement, cross-track DO-28), ADR-010 (restore estimate not yet evidenced), ADR-012, ADR-015 and ADR-016 (policy guardrails, Contributor kept, OPEN-F05/F08/F09, AVM for 21 resource kinds), ADR-014 (planned downtime exceeds the ASM-503 allowance, DO-29). Details: LLD section 17.6.

Added to the plan's list (ADR-001 to ADR-014): **ADR-015** (CI/CD identity, US-AZ-025) and **ADR-016** (secrets and Key Vault, NFR-05), because the request asks for both decisions and the plan has no record for them. (ADR-001 to ADR-014): **ADR-015** (CI/CD identity, US-AZ-025) and **ADR-016** (secrets and Key Vault, NFR-05), because the request asks for both decisions and the plan has no record for them.

| ADR | Title | Decides | Status | Owner (decides) |
|---|---|---|---|---|
| [ADR-001](adr-001-web-hosting-platform.md) | Web hosting: Windows App Service, one instance, runtime as a parameter | Plan sizes, runtime parameter, what runs unmodified | Proposed | Ahmed Benali |
| [ADR-002](adr-002-database-target.md) | Database target: Azure SQL Database, not Managed Instance | Tier, Entra-only, private endpoint, switch criteria | Proposed | Ahmed Benali |
| [ADR-003](adr-003-network-vpn-private-dns.md) | Network: VNet and VPN gateway per environment, Lyon temporary, dedicated Antwerp tunnel, private DNS | Address plan, gateways and their cost, DNS across the VPN | Proposed | Ahmed Benali (cost: Marc Dubois) |
| [ADR-004](adr-004-stockpilot-exchange-pattern.md) | StockPilot exchange pattern: Functions timers, SFTP over the Antwerp tunnel, 15 minutes | Pattern, interval (BR-04), what decides freshness | Proposed | Ahmed Benali (interval: Lena Varga) |
| [ADR-005](adr-005-exchange-behaviour.md) | Exchange behaviour: keep the file contract, fix the defects | Audit-gap fix, idempotency | Proposed, needs product owner | Lena Varga |
| [ADR-006](adr-006-invoice-storage.md) | Invoice storage: Blob with managed identity, one-way copy | Storage, copy, finance write path (OPEN) | Proposed | Ahmed Benali (finance: Julien Moreau) |
| [ADR-007](adr-007-identity-and-audit-who.md) | Identity: Entra ID for staff, managed identities for data, audit "who" | Sign-in, groups, identities, audit format | Proposed | Ahmed Benali (audit: Lena Varga) |
| [ADR-008](adr-008-observability.md) | Observability: workspace per environment, Application Insights, alerts | Logging, health, business-hours alerts | Proposed | Ahmed Benali |
| [ADR-009](adr-009-draft-order-session-state.md) | Draft-order session state: no cache in r1 | Single instance, loss accepted | Proposed | Ahmed Benali (loss: Lena Varga) |
| [ADR-010](adr-010-resilience-and-recovery.md) | Resilience and recovery: RPO 1 h, RTO 4 h, no second region in r1 | Zones, backups, retention, regional-loss risk | Proposed, risk needs owner (OPN-503) | Ahmed Benali |
| [ADR-011](adr-011-time-zone-and-clock.md) | Time zone and clock handling | Local time kept, hosts on Romance Standard Time | Proposed | Ahmed Benali |
| [ADR-012](adr-012-environments-naming-tags.md) | Environments, subscriptions, region, naming, tags | `tst`/`prd`, France Central, ES-23 exceptions, tags | Proposed | Ahmed Benali |
| [ADR-013](adr-013-exchange-project.md) | Add an `Exchange` project to the solution | ES-13 exception | Proposed | Ahmed Benali |
| [ADR-014](adr-014-migration-method-and-cutover.md) | Migration method and cut-over: offline BACPAC copy inside the Sunday window | Method, copy-time gate, contingency conditions, date, restore point, rollback | Proposed | Ahmed Benali (date: Marc Dubois) |
| [ADR-015](adr-015-cicd-identity.md) | CI/CD identity: OIDC federation, no stored secret | Pipeline identity and roles (design only) | Proposed | Ahmed Benali |
| [ADR-016](adr-016-secrets-and-key-vault.md) | Secrets: Key Vault, RBAC, managed identities | Secrets inventory and handling | Proposed | Ahmed Benali |

Architecturally significant triggers raised by these records (for the ADR Creator): the opt-out of the landing-zone hub-and-spoke pattern (ADR-003), the absence of a secondary region (ADR-010), the absence of a web application firewall (ADR-001), and the change of exchange behaviour (ADR-005).

Related documents: [high-level-design.md](../high-level-design.md), [low-level-design.md](../low-level-design.md), [README](../README.md).
