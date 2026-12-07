# Change record D7: documentation fixes after closing re-review 2 for `dotnet-r1` (2026-12-06, depth=quick)

Source: `reviews/2026-12-06/dotnet-r1-review-2.md` (Pass-With-Findings: 0 Critical, 0 High, 3 Medium, 6 new Low). Written by the Squad Implementor. Text only: no file under `src/` or `infra/` was changed. Nothing was deployed, committed, pushed or tagged. Story totals unchanged: 13 Enabled, 9 Partly, 0 Not met. Test totals in the text match the real run: `dotnet test src/Northwind.OrderDesk.sln` passes 100 (from the review; not re-run in this documentation pass).

## Files changed

| File | Change |
|---|---|
| `docs/modernization/dotnet-r1-modernization.md` | Section 5 Kestrel bullet labelled D3, pre-D5, not re-run; section 7 US-NET-016 counts; section 4.1 assumption label and a closing re-review paragraph; section 3 and section 8 table markers for the 1000 cap; ASM-620 in 9.1; OPEN-18 to OPEN-21 in 9.2; new 9.3 deferred Lows |
| `docs/architecture/decisions/adr-017-dotnet-modernization-baseline.md` | Validation command now "expect 100 passed (92 was the D1b/D3 figure)"; amendment bullets for R2-05, R2-02, R2-03, R2-09 and the deferred Lows |
| `docs/architecture/decisions/adr-020-staff-sign-in-and-audit-identity.md` | Amendment bullets: residual risks R2-02, R2-07 and the cross-track note R2-03 |
| `docs/architecture/decisions/adr-021-draft-invoice-stores-and-business-clock.md` | Amendment bullets: **ASSUMPTION** for `MaxDrafts = 1000` (owner Ahmed Benali), residual risks R2-09 and R2-03 |

## Disposition per finding

| ID | Disposition | Detail |
|---|---|---|
| R2-01 | Fixed (text) | Probe labelled as run at D3, before the D5 fixes, not re-run; present-tense claim removed; a new probe must set `AllowedHosts` |
| R2-02 | Recorded, OPEN-18 | Development name relaxes credential, host, HSTS and error-page protections; recommended guard when the App Service site-name variable (`WEBSITE_SITE_NAME`) is set; owner Squad Implementor, risk accepted by Ahmed Benali until then. ADR-017 and ADR-020 |
| R2-03 | Recorded, OPEN-19 (azure-migration track) | `infra/azure/orderdesk/modules/web.bicep`: `OrderHistoryMonths` does not bind; `OrderDesk__InvoiceSharePath`, `AllowedHosts`, `Authentication__Staff__*`, `ASPNETCORE_ENVIRONMENT` not set. Read only, `infra/` not edited. Owner Ahmed Benali. ADR-017, ADR-020, ADR-021 |
| R2-04 | Fixed (text) | US-NET-016 evidence: 5 of 15 tests plus 3 option tests; other 7 cover identity, audit and OIDC |
| R2-05 | Fixed (text) | ADR-017 expects 100 passed; 92 kept as the D1b figure |
| R2-06 | Fixed (text) | `MaxDrafts = 1000` labelled **ASSUMPTION**, owner Ahmed Benali: notes ASM-620, section 4.1, ADR-021 |
| R2-07 | Recorded, OPEN-20 | Tenant check accepts an authority without a tenant segment; code fix recommended; ADR-020 |
| R2-08 | Recorded, OPEN-20 | No test for the value `abc` (US-NET-010 AC3); owner Squad Implementor |
| R2-09 | Recorded, OPEN-21 | Invoice-share fail-fast only in an environment named exactly `Production`; tst and prd must override; owner Ahmed Benali (azure track). ADR-017, ADR-021 |
| L-01 to L-05, L-07, L-09, L-10, L-11 | Deferred (notes 9.3, one line each) | L-09: squad accounting files are not git-ignored; do not run `git add -A`. L-06 and L-08 were already closed |

## Validation

* No build or test command was run in this pass (text only). The figure 100 is the closing re-review 2 result (Debug and Release).
* Text check: the three edited docs contain no remaining "expect 92" instruction and no "4 of the 11 tests".

## Pending Impactful Actions

none

## Discrepancies

none

Status: complete
