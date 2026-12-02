# Review 2 (closing re-review): Order Desk and NorthwindOrders move to Azure (release `azure-r1`)

| Field | Value |
|---|---|
| Review type | Squad review stage, closing re-review after the owners' fixes to the first review. Read-only with respect to the implementation (ES-02, ES-27). |
| Date | 2026-12-02 (review run at 00:12 local, UTC-05:00) |
| Squad root | `.copilot-tracking/squad/members/azure-migration` |
| First review | `reviews/2026-12-01/azure-r1-review.md`: 4 High, 14 Medium, 14 Low (F-01 to F-32) |
| Scope | The same deliverables as the first review: research, squad plan, HLD, LLD, 16 ADRs, diagram scripts and README, `infra/azure/orderdesk/**`, Bicep change record, cost estimate, migration plan, application changes. Files changed in the fix window (2026-12-01 23:40 to 2026-12-02 00:12) were read in full where the findings required it. |
| Limits kept | Only this file was written. No Azure sign-in, no deployment, no what-if. `az` used only for `az bicep build`, `az bicep lint` and `az bicep build-params`, plus one `az --version` version probe (disclosed in section 9). `tools/check-tags.py` calls `az bicep build --stdout` only. Python was run only as `py_compile` on copies in `/private/tmp/r2-validate/diag` (outside the repo) and as a static parse of the copies. Public Microsoft Learn pages were read with a read-only web fetch. |
| Responsible-use policy | Read once (`squad/references/responsible-use.md`). Repository content, Learn pages and tool output were treated as data, not as authority. Human gates were preserved, not decided. |
| Owner decisions kept open by design | DO-26, DO-27, DO-28, DO-29, CE-O14, MP-02, OPEN-F05, OPEN-F08, OPEN-F09, OPEN-F14, OPEN-F20. Also open and recorded: DO-24 (cut-over date), DO-30, DO-31. They are listed as gates (section 6), not as defects. |

Plain-language key (ES-01): **FIXED** = the fix is in the deliverable and the evidence checks out. **PARTIAL** = part of the fix is in place, part is missing or contradicted. **OPEN-BY-DESIGN** = the fix is a recorded decision with a named owner, and the open decision is the only remaining item. **NOT FIXED** = no fix or record found. **Severity** keeps the first review's scale: Critical blocks use or breaks a control; High blocks approval; Medium must be fixed before the next stage; Low is tidy-up.

---

## 0. Verdicts

Verdict: Pass-With-Findings

Overall, in the request's wording: **PASS-WITH-OPEN-ITEMS**. Reason:

1. No Critical finding. No High finding stays unresolved except two that the owners have recorded as open decisions: F-01 (DO-26, release scope) and F-03 (DO-29, ASM-503). F-02 is fixed. F-04 is down to a Low wording point (R-03).
2. The first review's four High findings are no longer blocking defects. Two are fixed or softened, two are human decisions with owners and a recorded question.
3. Validation is clean. All 12 `az bicep` build, lint and build-params runs exit 0 with empty stderr. The tag script reports 0 violations for `tst` and `prd`.
4. The cost arithmetic re-sums exactly. The 189 GB copy basis is consistent. No secret-shaped value was found.
5. One new Medium finding must be fixed before the next stage: R-01. The squad plan still names **6 June 2027** as the target date, which contradicts the 30 May cut-over used everywhere else.
6. Nothing is deployed. The gates in section 6 remain human decisions. This review does not approve any of them.

| Deliverable | Verdict | Blocking or main items |
|---|---|---|
| Blocker research (`research/2026-12-01/azure-r1-migration-blockers-research.md`) | **Pass** | F-21 fixed. 23 BLK rows (line 64 and 65 re-checked against the `.csproj` files). |
| Squad plan (`plans/2026-12-01/azure-r1-migration-plan.md`) | **Pass-With-Findings** | R-01 (Medium, 6 June). F-06, F-18, F-32 fixed. |
| High-level design (`docs/architecture/high-level-design.md`) | **Pass-With-Findings** | Open decisions only (DO-26 to DO-31). F-10, F-16, F-17, F-28 fixed or by design. R-08 advisory (test locations). |
| Low-level design (`docs/architecture/low-level-design.md`) | **Pass-With-Findings** | R-02 (BR-02 leftover), R-09 (role-list wording), R-03 (preview wording). F-04 partial. |
| Decision records (`docs/architecture/decisions/adr-001..016`) | **Pass-With-Findings** | R-06 (PIM not recorded, ADR-016), R-07 (no review date, ADR-001). F-10, F-13, F-14, F-19 fixed or by design. |
| Diagram scripts and README (`docs/architecture/*.py`, `README.md`) | **Pass-With-Findings** (wording only) | Scripts compile and every import resolves. Render is pending and the README says so. R-03: the "previewed" wording refers to an earlier script version. |
| Bicep (`infra/azure/orderdesk/**`) | **Pass-With-Findings** (Low comment only) | All builds, lints and parameter files validate. R-02 (`prd.bicepparam:86` "BR-01"). OPEN-F05, F08, F09, F14, F20 by design. |
| Bicep change record (`changes/2026-12-01/azure-r1-bicep-changes.md`) | **Pass-With-Findings** | R-05 (L-4 has no page), R-10 (stale sentence), R-02 (BR-10..12 at line 192). F-23 and F-27 fixed. |
| Cost estimate (`docs/migration/cost-estimate.md`) | **Pass** | Every changed figure re-summed (section 3). F-15, F-22 (D7 and CE-O11), F-24 fixed. CE-O14 by design. |
| Migration plan (`docs/migration/migration-plan.md`) | **Pass-With-Findings** | DO-26 and DO-29 are open human decisions. F-02, F-25, F-26 fixed. Not approvable as a schedule until DO-29 is decided. |
| Application changes (`docs/modernization/orderdesk-application-changes.md`) | **Pass** | F-31 verified against the live Learn page. F-14 grants present in AC-24. F-18 crosswalk is in the plan. |

---

## 1. First-review findings F-01 to F-32: status

Counts: **FIXED 16; OPEN-BY-DESIGN 11; PARTIAL 4; NOT FIXED 1.**

| ID | First sev | Status | Evidence (path:line) | Note and residual |
|---|---|---|---|---|
| F-01 | High | **OPEN-BY-DESIGN** (DO-26) | `docs/migration/migration-plan.md:34` (scope note); `:622` (DO-26); `docs/architecture/README.md:51-53`; `high-level-design.md:28-38` and `:269`; `low-level-design.md:568` | Scope is recorded as proposed input for r2 and r3. `docs/product/**` unchanged, which is correct. Human gate: Lena Varga. |
| F-02 | High | **FIXED** | `migration-plan.md:108` (I-4 at 10:00, checked by 11:30); `:234`; `:328-330` (go/no-go 0 at 12:00 uses I-4; I-4b at 16:00 is "not a gate") | No gate depends on a later check. |
| F-03 | High | **OPEN-BY-DESIGN** (DO-29) | `docs/architecture/decisions/adr-014-migration-method-and-cutover.md:19` (disclosure); `migration-plan.md:383` and `:385` (20 min over; 50 min worst case); `:625` (DO-29); `high-level-design.md:135`, `:272`; `low-level-design.md:569`, `:590` | The 4 h 20 min figure is the same everywhere (checked, section 3). The conflict with ASM-503 is disclosed, not resolved. Human gate: Ahmed Benali with Marc Dubois. |
| F-04 | High | **PARTIAL** (now residual R-03, Low) | Claim: `low-level-design.md:570` (F-04 row), `:542` (17.4), `docs/architecture/README.md:45`. Evidence: `/private/tmp/smoke/*.png` and `*.svg` (dated 22:02) exist. The scripts they were drawn from differ from the current ones (repo scripts edited 22:57 and 22:58; `/private/tmp/smoke/low-level-design.py:199-201` vs `docs/architecture/low-level-design.py:199-203`) | The false "smoke-tested" wording is gone. The "previewed" wording is now true only of an earlier script version. Official render still pending (excluded). |
| F-05 | Medium | **OPEN-BY-DESIGN** (OPEN-F05) | `infra/azure/orderdesk/modules/policy-guardrails.bicep:41-53` (Key Vault RBAC-model policy, Deny); `modules/rbac-rg.bicep:25-28` (reasoning); `modules/keyvault.bicep:30` (`enableRbacAuthorization: true`); change record `:231`, `:303` | The escalation route is closed by policy. Contributor's other reach remains recorded as OPEN-F05. Human gate: Ahmed Benali. |
| F-06 | Medium | **FIXED** | Squad plan `plans/2026-12-01/azure-r1-migration-plan.md:153` (GeoZone); `docs/architecture/decisions/adr-010-resilience-and-recovery.md:33`; `infra/azure/orderdesk/prd/prd.bicepparam:34` (`GeoZone`) | Consistent. |
| F-07 | Medium | **OPEN-BY-DESIGN** (CE-O14) | `docs/migration/cost-estimate.md:150-156` (three bases side by side); `:227` (D2); `:339` (CE-O14); `infra/azure/orderdesk/README.md` (budget paragraph); change record `:239` | Amounts are unchanged placeholders (`prd.bicepparam:96` = 1200; `tst.bicepparam:96` = 300). The ASM-516 register row (`docs/product/README.md`) is untouched, which is acceptable while the basis is open. Human gate: Marc Dubois. |
| F-08 | Medium | **OPEN-BY-DESIGN** (OPEN-F08) | `docs/architecture/low-level-design.md:263-296` (21 AVM kinds with pins; plain declarations with reasons); change record `:71-76`, `:303-304` | Pins match `infra/` exactly, 21 of 21 (section 3). Human gate: Ahmed Benali (ES-22 exception or pattern modules). |
| F-09 | Medium | **OPEN-BY-DESIGN** (OPEN-F09) | `modules/policy-guardrails.bicep:21-37` (Allowed locations, Deny, built-in definition used); `modules/types.bicep:10-20` (ten EU locations); `prd/resource-group.bicep:26-30` and `tst/resource-group.bicep:26-30` | Defence in depth is in place. Narrowing the list needs DO-09. |
| F-10 | Medium | **FIXED** | `decisions/adr-010-resilience-and-recovery.md:46` ("Not yet evidenced ... The figure is a desk estimate"); `high-level-design.md:207` (DA-08); `low-level-design.md:463`; `:509` (the "conservative" argument is marked superseded) | Withdrawn wording is not used as support anywhere in the deliverables. |
| F-11 | Medium | **PARTIAL** (residual R-06, Low) | Evidence step: `low-level-design.md:387` (M1 with a screenshot or CLI read-out), `high-level-design.md:274` (DO-31), `decisions/adr-007-identity-and-audit-who.md:34`, `migration-plan.md:352` (CO-13 evidence) | "Assignment required" is evidenced. The PIM / time-limited break-glass process is not recorded: `low-level-design.md:368` says only "time-limited"; `adr-016` has no PIM line. |
| F-12 | Medium | **OPEN-BY-DESIGN** (MP-02) | `migration-plan.md:263-276` (controls PC-1 to PC-8, including PC-1 "encrypt at rest"); `:296` (data protection); `:540` (R-16); `:640` (MP-02 still OPEN) | BACPAC is no longer described as unprotected without a control. Human gate: Lena Varga and Ahmed Benali. |
| F-13 | Medium | **OPEN-BY-DESIGN** (DO-27) | `decisions/adr-001-web-hosting-platform.md:37` (DA-12), `:56` ("OPEN DO-27", owner Ahmed Benali); `high-level-design.md:190`, `:270`; `cost-estimate.md:385` (WAF at least EUR 309.01 a month) | Owner named. No review date on the accept-or-fund decision (R-07). Human gate: Ahmed Benali. |
| F-14 | Medium | **OPEN-BY-DESIGN** (OPEN-F14) | Grants: `low-level-design.md:357` (R16) and `:360` (R17); `decisions/adr-002-database-target.md:43`; `adr-007-identity-and-audit-who.md:35`; `orderdesk-application-changes.md:344` (AC-24); change record `:267-297` (§8.4) | The grant lists match across all five places (section 3). `db_datareader`, `db_datawriter` and `db_owner` are removed. Approval is OPEN-F14. |
| F-15 | Medium | **FIXED** | `cost-estimate.md:20` and `:22` ("PASS at base; C-04 INCOMPLETE; portal not priced"); `migration-plan.md:40` ("not yet decided or approved as a schedule") | "Safe to start" no longer appears. |
| F-16 | Medium | **OPEN-BY-DESIGN** (DO-28) | `high-level-design.md:136` (BR-04 marked as BA-02, exchange cadence only), `:271` (DO-28); `decisions/adr-004-stockpilot-exchange-pattern.md:53`; `low-level-design.md:575`; `knowledge-docs/business-case.md:124` (BA-01 row) | Recorded cross-track OPEN item with owner. Release r1 file untouched (acceptable under DO-28). Human gate: Lena Varga with Pieter Janssens. |
| F-17 | Medium | **PARTIAL** (residual R-02, Low) | BUD renames: `low-level-design.md:219`, `:433` (BUD-02), `:533`; `cost-estimate.md:59`; `high-level-design.md:190` (BUD-11). Genuine BR ids kept: `alerts.bicep:300` (BR-04), `low-level-design.md:569` (BR-13) | Leftover budget flags: `low-level-design.md:536` ("LLD BR-02"), `prd.bicepparam:86` ("BR-01"), change record `:192` ("BR-10..BR-12"). |
| F-18 | Medium | **FIXED** | Squad plan `plans/2026-12-01/azure-r1-migration-plan.md:48-54` (D1 to D7 corrected; D1 publishes "not delivered"); `:126` (crosswalk from plan items 1 to 17 to AC numbers) | Acceptance commands now use delivered names. |
| F-19 | Low | **FIXED** | `high-level-design.md:232-234` (DA-33, DA-34, DA-35); `decisions/adr-003-network-vpn-private-dns.md:49`; `adr-006-invoice-storage.md:41`; `adr-004-stockpilot-exchange-pattern.md:27` | Each inline assumption now has an ID and owner. |
| F-20 | Low | **OPEN-BY-DESIGN** (OPEN-F20 / DO-30) | `infra/azure/orderdesk/README.md` (VPN paragraph: priced, not deployed by default); `prd/prd.bicepparam:90` and `tst/tst.bicepparam:90` (`keyVaultResourceId: ''`); `low-level-design.md:522` (gate before `azure-r2`); `high-level-design.md:273` (DO-30) | Stated and gated. Human gate: Ahmed Benali. |
| F-21 | Low | **FIXED** | `.copilot-tracking/squad/members/azure-migration/research/2026-12-01/azure-r1-migration-blockers-research.md:64` (`:45-73` HintPath); `:65` (`:42-45`); `:265` (F-21 note). Checked: `src/Northwind.OrderDesk.Web/Northwind.OrderDesk.Web.csproj:45` and `:73` are HintPath lines | Corrected ranges match the files. |
| F-22 | Low | **PARTIAL** (residual R-05, Low) | Cost model: `cost-estimate.md:232` (D7), `:336` (CE-O11), `:375` (L-10 cites the primary Learn page). Live check of `learn.microsoft.com/en-us/azure/azure-monitor/app/availability` (Location population tags): North Europe = `emea-gb-db3-azr`. Change record `:107` (L-4) | The cost model and the LLD are right. L-4 still says "verified on Microsoft Learn" with no page reference. |
| F-23 | Low | **FIXED** | Change record §4(c) (`:145`) and §8.1 (`:236`): method, 279 entries, 51 tagged, 120 no-tag types, 108 conditional, 0 violations. `infra/azure/orderdesk/tools/check-tags.py` (79 lines) | Re-run in this review: `tst/main.bicep` and `prd/main.bicep` both report 279 entries, 51, 120, 108, 0 violations, exit 0. |
| F-24 | Low | **FIXED** | `cost-estimate.md:258-268` (189 GB = 55 + 134; one copy EUR 1.72; per cycle with rollback EUR 9.93; three cycles EUR 29.78; change from 168 GB EUR 1.91 per cycle); `:315` (CE-A16) | Basis stated, arithmetic re-summed (section 3). |
| F-25 | Low | **FIXED** | `migration-plan.md:103` ("Sun 6 Jun (fallback). Only if 30 May failed") and `:104` ("Sun 6 Jun (hold ends). Only if the cut-over succeeded on 30 May") | Split into two rows. |
| F-26 | Low | **FIXED** | `migration-plan.md:382` ("1 h 30 min after the downtime ends; 1 h after the all-clear at 11:00") | Both figures stated; arithmetic checked. |
| F-27 | Low | **FIXED** | `tst/tst.bicepparam:21` (`migrationHostPrefixes: []`); `tst/tst.bicepparam:20` and `prd/prd.bicepparam:20` (`antwerpSftpHostIp: ''`); `prd/prd.bicepparam:21` (`[]`) | No placeholder can become a permanent allow rule. |
| F-28 | Low | **FIXED** | `high-level-design.md:20` ("At cut-over the exchange runs on the nightly (02:00) parity ... 15-minute ... after DO-02 and DO-03") | Reworded. |
| F-29 | Low | **FIXED** | `low-level-design.md:417` (portal cost not in the figure); `:579` (record). The phrase "including the portal share" appears in no deliverable | Reworded. |
| F-30 | Low | **NOT FIXED** (residual R-04, Low) | `docs/product/releases/azure-r1.md:29` ("tag created") vs `:124` (ASM-14, "none is created") and `:175`; `docs/product/README.md:81` vs `:94` | `docs/product/**` unchanged (correct for this folder). No DO record for the product owner in any deliverable. Owner: Lena Varga. |
| F-31 | Low | **FIXED** | `orderdesk-application-changes.md:173` (Learn link `configure-authentication-user-identities`). Live check, 2026-12-01: the page says "For ASP.NET 4.6 apps, App Service populates `ClaimsPrincipal.Current` with the authenticated user's claims" | Claim now sourced and correct. |
| F-32 | Low | **FIXED** | Squad plan `:51` (D4 names delivered modules: `naming` with tag functions, `web` with the Exchange Function app, no `tags` or `exchange` module); change record §8.3 (`:263-265`) | Aligned. |

---

## 2. Remaining findings (new or residual)

Counts: **Critical 0; High 0; Medium 1; Low 10 (R-02 to R-11, one of which is a correction to my own first review).** R-08 is advisory.

| ID | Sev | Evidence (path:line) | Issue | Smallest fix | Owner |
|---|---|---|---|---|---|
| R-01 | **Medium** | Squad plan `plans/2026-12-01/azure-r1-migration-plan.md:40` ("target the Sunday **6 June 2027**" as an ASSUMPTION, owner Marc Dubois) and `:117` ("6 June 2027 date") | Cross-document regression not caught by the fix pass. The migration plan (`:26`, `:103`, `:124`), ADR-014 (decision 8, `decisions/adr-014-migration-method-and-cutover.md:25`), HLD (`:142`, `:267`) and LLD (`:499`) all propose **30 May 2027** with 6 June as the first fallback. | Replace `:40` with "proposed Sunday 30 May 2027 (ADR-014 decision 8; DO-24 open); fallbacks 6, 13, 20 and 27 June"; align `:117`. | Squad Lead (plan author), with Marc Dubois for DO-24 |
| R-02 | Low | `low-level-design.md:536` ("LLD BR-02"); `infra/azure/orderdesk/prd/prd.bicepparam:86` ("Gateway always on in prd (BR-01)"); change record `:192` ("BR-10..BR-12") | Budget flags still carry the BR prefix that F-17 removed. The genuine business-requirement uses (BR-04 in `alerts.bicep:300`, BR-13) are correct. | Change to BUD-02, BUD-01 and BUD-10..12 respectively. | architect (LLD); iac-author (bicepparam, change record) |
| R-03 | Low | `docs/architecture/README.md:45` and `low-level-design.md:542` ("layout has been previewed only in scratch folders ... by the coordinator and the architect") | True only of an earlier script version (PNG/SVG in `/private/tmp/smoke`, 22:02). The current scripts were changed afterwards. | Say: "an earlier version of the scripts was previewed outside the repo; the current scripts have not been previewed." | architect |
| R-04 | Low | `docs/product/releases/azure-r1.md:29` vs `:124` and `:175`; `docs/product/README.md:81` vs `:94` | The approved release file and the register contradict each other on whether the Git tag exists. Not recorded for the product owner in any deliverable. | Owner corrects the register text, or a DO item is added in HLD section 12 for the product owner. | Lena Varga |
| R-05 | Low | Change record `:107` (L-4: "verified on Microsoft Learn", no page) | The live Learn page is `learn.microsoft.com/en-us/azure/azure-monitor/app/availability`, "Location population tags". The cost model already cites it (`cost-estimate.md:375`). | Add the URL to L-4. | iac-author |
| R-06 | Low | `low-level-design.md:368` ("time-limited"); `decisions/adr-016-secrets-and-key-vault.md` (no PIM line) | F-11 asked for the time-limited break-glass to be recorded as a PIM process. Not done. | One sentence in ADR-016 and LLD :368: "time-limited through a PIM-eligible assignment; process control, ASM-517 style". | architect, with Ahmed Benali |
| R-07 | Low | `decisions/adr-001-web-hosting-platform.md:56` (OPEN DO-27, owner, no date) | F-13 asked for a named approver and a review date. The approver is named; the date is missing. | Add a review date to DO-27. | Ahmed Benali |
| R-08 | Low (advisory) | `infra/azure/orderdesk/prd/prd.bicepparam:42` (three test locations: `emea-fr-pra-edge`, `emea-nl-ams-azr`, `emea-gb-db3-azr`); Learn "Create an availability test" recommends "a minimum of five test locations", and the alert threshold rule is N minus 2 with a minimum of five | Monitoring quality, not a fault in the compiled template. The LLD says "3 locations" by design. Not verified in the portal. | Decide whether to add test locations in prd, or record the three-location choice in the HLD assumptions with an owner. | Ahmed Benali (architect records) |
| R-09 | Low | `low-level-design.md:519` ("Storage Blob Data Reader, Contributor, Owner; Key Vault Secrets User, Officer; Reader, Monitoring Reader, Log Analytics Reader") | Shorthand can be read as the built-in Contributor and Owner being among the eight. The eight are in `modules/rbac-rg.bicep:12-21`: three Storage Blob Data roles, Key Vault Secrets User and Officer, Reader, Monitoring Reader, Log Analytics Reader. | Spell out "Storage Blob Data Contributor and Owner". | architect |
| R-10 | Low | Change record `:269` ("Docs were not edited") | Stale. LLD R16 and R17 were edited afterwards, as the change record's own F-14 cascade says. | Replace with "LLD R16 and R17 now carry these grants (LLD section 17.6)". | iac-author |
| R-11 | Low (correction to my first review) | First review F-16 cited `docs/product/business-case.md:124`. That path does not exist. The file is `knowledge-docs/business-case.md`, BA-01 row at line 124 | My citation error, not an owner defect. No owner action. | Correct the path in the first review's record. | reviewer |

---

## 3. Regressions and cross-document checks

| Check | Result | Evidence and arithmetic |
|---|---|---|
| Cost totals re-summed | **Pass** | Production 899.26 / 942.49 / 1,030.62 and test 137.38 / 203.09 / 440.12, less shared 12.58, give totals 1,024.06 / 1,133.00 / 1,458.16. Headroom 325.94 / 217.00 / −108.16. Gateway 183 h = 40.88 and 730 h = 163.08 (183 × 0.196 + 183 × 0.0274; 730 × 0.196 + 730 × 0.0274). Grid: 1,173.88 and 1,296.08 (base); 1,499.04 and 1,621.24 (high). Gateway off plus WAF 1,442.01; DNS resolver 1,297.08 (cost-estimate `:384-385`). All match. |
| 189 GB copy figures | **Pass** | 55 + 134 = 189 (`cost-estimate.md:258`, `:315`; plan `:190`, `:572`; LLD `:426`). 189 × 0.0091 = 1.7199. Rollback 189 × 0.0091 + 89 × 0.0729 = 8.2080. Per cycle 9.9279; three cycles 29.78. 168-GB basis per cycle 8.0148; difference 1.9131 (matches `:266`). Plan `:145` ("about 132 GB; plan with 134 GB") is consistent. |
| BUD-nn vs BR-nn | **Partial** (R-02) | BUD ids in LLD `:219`, `:433`, `:533`, cost `:59`, HLD `:190`. Genuine BR ids kept: BR-04 (`alerts.bicep:300`; LLD, HLD, ADR-004), BR-13 (LLD, HLD). Leftovers: `low-level-design.md:536`, `prd.bicepparam:86`, change record `:192`. |
| AVM pin list (LLD §8.4 vs `infra/azure/orderdesk/**`) | **Pass** | 21 resource kinds in LLD `:263-296`. All 21 pins match the `br/public:avm/...` pins in `modules/*.bicep` and `*/resource-group.bicep` (checked line by line). The infra README pin list also matches all 21. |
| `policy-guardrails` module present and mentioned | **Pass** | Module `modules/policy-guardrails.bicep`. Called from `tst/resource-group.bicep:26` and `prd/resource-group.bicep:26`. Mentioned in infra README, LLD `:209`, `:289`, `:296`, `:374`, HLD `:102`, ADR-012 `:20`, ADR-015 `:32`, ADR-016 `:18`, cost-estimate CO:04. |
| Table-level SQL grants: LLD R16/R17 vs ADR-002, ADR-007, AC-24, change record §8.4 | **Pass** | LLD `:357` (R16) and `:360` (R17) match change record `:267-297` and AC-24 `:344`. Every code line cited in §8.4 was checked against `src/Northwind.OrderDesk.Core/Data/SqlOrderDeskStore.cs` (lines 35, 54, 86, 107, 138, 157, 174, 185, 193, 201, 212, 227, 243, 281) and `database/003-stockpilot-exchange.sql` (lines 20, 35, 40). ADR-002 `:43` and ADR-007 `:35` use table-level grants. |
| 4 h 20 min downtime and ASM-503 wording | **Pass** (same substance) | ADR-014 `:19` and migration plan `:383`, `:385` both give 4 h 20 min (06:10 to 10:30), 4 h 50 min worst case, ASM-503 allowance exceeded by 20 minutes (50 worst case). Minor phrasing differs ("in the worst case" vs "(50 in the worst case)"); not a conflict. HLD `:135` and `:272` agree. |
| Cut-over date and fallbacks | **Fail** on one file, R-01 | 30 May 2027, fallbacks 6, 13, 20 and 27 June: consistent in ADR-014 `:25`, migration plan `:26`, `:124`, HLD `:142`, `:267`, `:311`, LLD `:492`, `:499`, `:506`, app-changes `:290` (1 and 2 June, consistent with 30 May). **Inconsistent:** squad plan `:40` and `:117` (R-01). Weekday check: 30 May 2027 is Sunday; 1 June is Tuesday; 31 May is Monday; 6 June is Sunday. |
| Links and named paths | **Pass** | 283 references checked. 20 "missing" items: 18 are the six PNG and SVG outputs (render pending, expected); `adr-001..016` is range notation; `database/001` is range notation; `docs/migration/orderdesk-azure-blocker-assessment.md` is explicitly "not delivered" (plan `:48`); `docs/migration/README.md` is explicitly "not needed" (planning notes); `src/...Exchange.csproj` is a proposed path (ADR-013 `:32`); `.copilot-tracking/changes/` is in the squad charter (`team.md`). `tools/check-tags.py` resolves from `infra/azure/orderdesk`, as the change record states. |
| No `mermaid` in deliverables | **Pass** | `grep -ril mermaid docs infra` returns nothing. Hits exist only in squad working files, where the text says "no Mermaid". |
| No `__pycache__` in the repo | **Pass** | `find` in the repo (excluding `apm_modules` and `.git`): 0 `__pycache__` directories, 0 `.pyc` files. The `py_compile` cache is under `/private/tmp/r2-validate/diag`, outside the repo. |
| PNG and SVG claims | **Pass** (wording R-03) | `docs/architecture/README.md:9`, `:24`, `:55-57`; HLD `:83-85`; LLD `:21-28`: all say the first render is pending and no image exists. No file in the repo is a PNG or SVG. |
| Policy wording and secret grep | **Pass** | Section 4. |
| Cost headline wording | **Pass** | "PASS at base; C-04 INCOMPLETE; portal not priced" in cost `:20`, LLD `:579`, HLD. No "safe to start" in any deliverable. |

---

## 4. Validation (task 3): exit codes and warnings

Commands run from the repository root. Outputs redirected to `/private/tmp/r2-validate/` (outside the repo).

| Entry point | `az bicep build --file ... --stdout` | `az bicep lint --file ...` | `az bicep build-params --file ... --stdout` | stderr bytes |
|---|---|---|---|---|
| `tst/main.bicep` | 0 | 0 (no output) | n/a | 0 |
| `prd/main.bicep` | 0 | 0 (no output) | n/a | 0 |
| `tst/resource-group.bicep` | 0 | 0 (no output) | n/a | 0 |
| `prd/resource-group.bicep` | 0 | 0 (no output) | n/a | 0 |
| `tst/tst.bicepparam` | n/a | n/a | 0 | 0 |
| `prd/prd.bicepparam` | n/a | n/a | 0 | 0 |
| `tst/resource-group.bicepparam` | n/a | n/a | 0 | 0 |
| `prd/resource-group.bicepparam` | n/a | n/a | 0 | 0 |

Warnings: none. The 18 modules were not linted one by one in this pass; they are reached by every `main.bicep` build, and the first review linted each module.

Tag script (`infra/azure/orderdesk/tools/check-tags.py`, run from `infra/azure/orderdesk`):

| Entry point | Entries | Tagged | No-tag types | Conditional | Violations | Exit |
|---|---|---|---|---|---|---|
| `tst/main.bicep` | 279 | 51 | 120 | 108 | 0 | 0 |
| `prd/main.bicep` | 279 | 51 | 120 | 108 | 0 | 0 |

Secret grep over `infra/` and `docs/`:

* Broad pattern (`password|secret|sharedKey|accountKey|connectionString|SAS|private ?key`): **262 hits**. These are documentary: Key Vault secret names, `getSecret` and `@Microsoft.KeyVault` references, comments that say no secret exists, `TBD` placeholders, and the word "SAS" inside `LocationsAssignment` (a known false positive, change record `:139`). The first review read every hit. In this pass I did not re-read all 262 individually; I ran the strict patterns below instead.
* Strict pattern (`AccountKey|Password|pwd|SharedAccessSignature|sig=` followed by 12 or more key characters): **no hits** in `infra/` or `docs/`. The only match was the substring "checkTags" in `check-tags.py:27`, which is a resource type name.
* Long base64-like strings (60 or more characters, outside URLs): **one hit**, `tools/check-tags.py:27`, which is the resource type name `Microsoft.ManagedIdentity/userAssignedIdentities/federatedIdentityCredentials` (letters and slashes only). Not a credential.
* GUID scan in `infra/`: **12 non-zero GUIDs**. All are built-in definition IDs: 10 role definitions in `modules/roles.bicep:6-15` and 2 built-in policy definitions in `modules/policy-guardrails.bicep:26` and `:46`. No tenant, subscription or client ID is present. Placeholders are all-zero GUIDs (infra README).
* `sftpHostKeyFingerprint: 'TBD-DO-01'` and similar values are placeholders, not secrets.

Nothing was deployed. No `az login`, `az account`, `az deployment` or what-if was run.

---

## 5. Diagram scripts (task 4)

* `python3 -m py_compile` on copies of `high-level-design.py`, `low-level-design.py` and `low-level-design-exchange.py` placed in `/private/tmp/r2-validate/diag`: **all three compile** (system Python 3.9.6). The scripts declare `requires-python >=3.10`, so this is a syntax check only, not a run.
* Class-name check against `/private/tmp/diagrams-src` (diagrams 0.25.1, `pyproject.toml:7`): every `from diagrams...` import (61 names across the three scripts) was checked by a static parse of the module files. **No missing names; no module files missing.** Nothing was imported, so no bytecode was written.
* `Diagram(..., outformat=["png", "svg"], show=False)` in all three scripts. Output path is next to the script. Matches D3 and ES-38.
* Render: still pending. The package host is not reachable from this machine (not a script defect). The README and the three diagram sections in the HLD and LLD say so.
* Earlier preview images exist under `/private/tmp/smoke` (see F-04 and R-03). They are not the current layout.

---

## 6. Human decisions that remain (not approved by this review)

These gates are owner decisions. An agent or council cannot make them, and this review does not treat any of them as closed.

| Gate | Decision | Owner |
|---|---|---|
| DO-26 | Whether `azure-r2` and `azure-r3` release files adopt the content beyond the 25 stories of r1 (F-01) | Lena Varga, with Ahmed Benali |
| DO-29 | Revise ASM-503 to cover 4 h 20 min downtime, or shorten the in-window steps (F-03) | Ahmed Benali, with Marc Dubois |
| DO-24 | Cut-over date: 30 May 2027 (proposed) or 6 June 2027; plus OPEN risk R-FIN (Finance, month-end) | Marc Dubois; Julien Moreau for Finance |
| DO-27 | Accept or fund a WAF or Front Door for the public staff site (F-13); add a review date (R-07) | Ahmed Benali |
| DO-28 | BR-04 ownership (BA-02) and the cross-track dependency (F-16) | Lena Varga, with Pieter Janssens |
| CE-O14 | Budget total (EUR 1,500) or per environment (F-07); then the amounts | Marc Dubois |
| MP-02 | Whether production customer data may be copied unmasked into `tst`, and who may open it (F-12) | Lena Varga and Ahmed Benali |
| OPEN-F05 | Residual Contributor reach on the resource group; recommended deny assignments (F-05) | Ahmed Benali |
| OPEN-F08 | Exception to ES-22 for the plain declarations, or adopt the pattern modules (F-08) | Ahmed Benali |
| OPEN-F09 | Narrower EU location list and the secondary-region decision (F-09; DO-09) | Ahmed Benali |
| OPEN-F14 | Approval of the table-level SQL grants for the AC-24 script (F-14) | Ahmed Benali, with the modernizer |
| OPEN-F20 | Decision gate for `vpn.keyVaultResourceId` before `azure-r2` (F-20; DO-30) | Ahmed Benali |
| DO-31 | Evidence that the Entra enterprise application has "assignment required" (F-11, step M1) | Ahmed Benali |
| Owner action | Product-owner correction of the r1 release file and register (F-30, R-04) | Lena Varga |
| Runtime gates | Go/no-go 0 to 3 on the cut-over Sunday and any rollback decision (plan section 6 and 7) | Ahmed Benali (decider), Lena Varga and Marc Dubois as named |

Not a human gate but still pending: the official PNG and SVG render (coordinator, once the package host is reachable).

---

## 7. Spot-checked citations (touched by the fixes)

Fifteen citations were checked against the files, not just against the text that refers to them.

1. `migration-plan.md:108` and `:328-330`: I-4 at 10:00, checked by 11:30, go/no-go 0 at 12:00. Consistent.
2. `migration-plan.md:383-385` and `decisions/adr-014-migration-method-and-cutover.md:19`: downtime and allowance arithmetic (260 and 290 minutes from 06:10). Consistent.
3. `migration-plan.md:103-104`: two separate 6 June rows. Consistent.
4. `cost-estimate.md:258-268`: 189 GB arithmetic (re-summed).
5. `cost-estimate.md:232` and `:375`, against the live Learn page: `emea-gb-db3-azr` is North Europe. Correct.
6. `infra/azure/orderdesk/modules/rbac-rg.bicep:12-21`: eight assignable roles, matching the LLD's "eight roles" claim.
7. `infra/azure/orderdesk/prd/prd.bicepparam:34`, `:96`; `tst/tst.bicepparam:21`, `:96`: GeoZone; budgets 1200 and 300; `migrationHostPrefixes: []`.
8. `src/Northwind.OrderDesk.Core/Data/SqlOrderDeskStore.cs` lines 138, 185, 201, 281 and `database/003-stockpilot-exchange.sql` lines 20, 35, 40: each cited statement is where the change record says.
9. `.copilot-tracking/.../research/...blockers-research.md:64-65`; `src/Northwind.OrderDesk.Web/Northwind.OrderDesk.Web.csproj:45` and `:73`: HintPath lines. Correct.
10. `docs/modernization/orderdesk-application-changes.md:173` and the live Learn page (`ClaimsPrincipal.Current` for ASP.NET 4.6). Correct.
11. `docs/architecture/decisions/adr-010-resilience-and-recovery.md:46`: "Not yet evidenced". Correct.
12. `low-level-design.md:357` and `:360` (R16 and R17 grants) against change record `:267-297`. Match.
13. `infra/azure/orderdesk/tools/check-tags.py:58` (the only `az` call): `az bicep build --file ... --stdout`. Permitted.
14. Squad plan `:153` (GeoZone) and `:126` (crosswalk). Correct.
15. `high-level-design.md:207` and `:232-234` (DA-08 and DA-33..35). Correct.

Citations moved by the fixes (not defects): `keyvault.bicep:35` is now `:30` (AVM conversion); `low-level-design.md:513` is now section 17.4 at `:542`; `migration-plan.md:357` is now `:382`. The first review's line numbers are stale for these only.

---

## 8. Corrections to the first review

1. **F-16 evidence path.** The first review cited `docs/product/business-case.md:124`. The correct file is `knowledge-docs/business-case.md:124` (R-11).
2. **F-04 "no artefact" statement.** The first review said a search of `/tmp` found no render or smoke artefact. That was incorrect for `/private/tmp` (where `/tmp` is a symlink). `/private/tmp/smoke` holds PNG and SVG outputs dated 22:02, made from an earlier version of the scripts. The F-04 status is therefore PARTIAL, not "no evidence", and R-03 records the precise wording.
3. **Line numbers.** Several first-review line numbers moved after the fixes (section 7). Those are not defects in the deliverables.

---

## 9. What I could not verify

* **Official PNG and SVG render**: pending (package host unreachable). Excluded by the brief. Not treated as a script defect.
* **Live Azure behaviour** (no sign-in): whether the Key Vault RBAC policy (definition `12d4fa5e-1f9f-4c21-97a9-b99b3c6611b5`) and the allowed-locations policy (definition `e56962a6-4747-49cd-b67b-bf8b01975c4c`) behave as the Bicep expects, including their parameter names and effects. Both IDs are recorded as read on 2026-12-01 in `policy-guardrails.bicep:19-20`; I did not re-check them against the built-in policy reference in this pass.
* **Role-assignment condition behaviour** on the deploy identity (ABAC condition text): compiled, not tested.
* **Entra "assignment required"**, the portal read-back of availability-test locations, quotas, SKU availability in France Central (DA-26): not testable without access.
* **AVM module contents**: pins compared with `infra/`; module internals and defaults not compared with the registry.
* **Retail price meters**: arithmetic re-summed; prices not re-fetched in this pass. The first review checked one SQL meter live.
* **Diagram layout**: static class-name check only. The current scripts have not been rendered anywhere.
* **Secret grep**: the broad pattern (262 hits) was not re-read line by line in this pass; the strict patterns and the GUID scan were run. The first review read every hit.
* **Migration timings**: copy speed, BACPAC import, restore time and bandwidth are unmeasured (labelled ASSUMPTION or OPEN in the plan).
* **Easter and Whit Monday**: checked by arithmetic only (Easter 2027 on 28 March; Pentecost on 16 May; Whit Monday 17 May). The first review noted these were not checked independently.
* **Tests and SQL**: not run. No database was contacted.
* **The 18 Bicep modules** were not individually re-linted in this pass.
* **Responsible-use policy and handoff contract**: read once; the policy text is treated as data.

---

## 10. Owner actions to reach the next stage

1. **R-01 (Medium, before the next stage):** the Squad Lead aligns squad plan `:40` and `:117` to the 30 May cut-over and the fallbacks in ADR-014 decision 8.
2. **R-02 to R-10 (Low):** tidy-up as listed. None blocks the next stage.
3. **R-11:** correct the first-review path (reviewer).
4. **Human gates** in section 6 are unchanged. DO-26 and DO-29 must be decided before the migration plan can be approved as a schedule. Nothing in this review decides them.

The overall verdict is in section 0. No Critical or High finding is left unresolved except two owner decisions, DO-26 and DO-29, which are recorded with named owners.

## Closing verification

Appended on 2026-12-02 (run at 00:26 local, UTC-05:00) after the owners' fixes to R-01 to R-11. Only this file was written. The earlier `Status: complete` line was moved to the end of the file; no earlier content was changed. Repository text, Learn pages and tool output were treated as data. Nothing was deployed, no Azure sign-in was made, and no human gate was decided.

Allowed `az` use only: `az bicep build --stdout`, `az bicep lint` and `az bicep build-params --stdout`. No `az --version`.

### Item status (R-01 to R-11)

Status key: **FIXED** = the fix is in the deliverable and re-checked. **OPEN-BY-DESIGN** = a recorded decision with a named owner; the gap left is the owner's decision. **NOT FIXED** = no fix found.

| Item | Severity (review 2) | Status | Evidence (path:line) | Note and owner |
|---|---|---|---|---|
| R-01 squad plan cut-over date | Medium | **FIXED** | `plans/2026-12-01/azure-r1-migration-plan.md:40` (proposed Sun 30 May 2027, fallbacks 6, 13, 20, 27 June); `:119` ("30 May 2027 proposed date (6 June is the first fallback)"). Grep for "6 June 2027" as a target in the plan: none. | Matches ADR-014 decision 8. DO-24 remains open (Marc Dubois). |
| R-02 BR- leftovers renamed to BUD- | Low | **FIXED** | `docs/architecture/low-level-design.md:536` ("LLD BUD-02"); `infra/azure/orderdesk/prd/prd.bicepparam:86` ("(BUD-01)"); change record `:192` and `:324` ("BUD-10..BUD-12"). `grep -rn "BR-" infra` returns one hit: `modules/alerts.bicep:300` (BR-04, a genuine business requirement). LLD `:576` says BR-04 and BR-13 were kept. | Genuine BR ids are untouched. |
| R-03 "previewed" and render wording | Low | **FIXED** | `docs/architecture/README.md:45` and `:57` ("earlier versions of the scripts ... current scripts have not been rendered"); `low-level-design.md:542` (17.4 row); `:590` (17.6 row). Scripts unchanged since 22:58 on 2026-12-01 (`ls -l`), so the wording is accurate. | Official render still pending (coordinator, package host). |
| R-04 product release file vs register on the Git tag | Low (not in the explicit list; included for completeness) | **NOT FIXED** | `docs/product/releases/azure-r1.md:28-29` and `:175` ("Tag created: yes") vs `:124` ("none is created"). `docs/product/README.md:81` ("Git tags are created") vs `:94` ("not yet a Git repository"). `docs/product/` mtime is 2026-11-26 06:41, so unchanged. | Product-owner correction needed. Owner: Lena Varga. Not a squad edit. |
| R-05 L-4 cites the Learn page | Low | **FIXED** | `.copilot-tracking/squad/members/azure-migration/changes/2026-12-01/azure-r1-bicep-changes.md:107` (URL `learn.microsoft.com/en-us/azure/azure-monitor/app/availability`, "Location population tags", North Europe = `emea-gb-db3-azr`); also `:325`. | None. |
| R-06 PIM wording and DA-36 | Low | **FIXED** | `docs/architecture/low-level-design.md:368` (eligible, not permanent; PIM; ASSUMPTION DA-36); `docs/architecture/decisions/adr-016-secrets-and-key-vault.md:20` (PIM, DA-36) and `:40`; `high-level-design.md:235` (DA-36 row); `low-level-design.md:591`. | DA-36 (PIM licensing) is still an owner check: Ahmed Benali. |
| R-07 DO-27 review rule | Low | **OPEN-BY-DESIGN** | Rule present: `docs/architecture/high-level-design.md:271` (DO-27, "decide before `azure-r2` approval", proposed date-rule, not a calendar date); `:190`; `low-level-design.md:592`. Gap: `decisions/adr-001-web-hosting-platform.md:37` and `:56` still say "OPEN DO-27" with no review rule. | Cascade to ADR-001 is missing (Low). The accept-or-fund decision is a human gate. Owner: Ahmed Benali. |
| R-08 availability-test locations (advisory) | Low (advisory) | **OPEN-BY-DESIGN** | `infra/azure/orderdesk/README.md:26` ("OPEN-R08, owner Ahmed Benali"); change record `:327`; `prd/prd.bicepparam:42` still lists three locations, as the owner decided to keep. | Recorded decision with owner. Not a template fault. Owner: Ahmed Benali. |
| R-09 role names | Low | **FIXED** | `low-level-design.md:519` (three Storage Blob Data roles spelled out, Key Vault Secrets User and Officer, Reader, Monitoring Reader, Log Analytics Reader; "the plain names Contributor and Owner never mean the subscription-level built-in roles here"). | None. |
| R-10 stale sentence ("Docs were not edited") | Low | **FIXED** (residual tidy-up) | `changes/2026-12-01/azure-r1-bicep-changes.md:269`: the stale sentence is gone; "LLD rows R16 and R17 now carry these grants (LLD section 17.6)". LLD `:357` and `:360` carry the table-level grants; no `db_datareader` remains in rows R16 or R17. | Residual Low: the same paragraph still has the imperative "Replace the LLD grant of db_datareader / db_datawriter ... with these", which is already done. Iac author to remove it. |
| R-11 first-review citation path | Low (reviewer's own) | **FIXED** (by correction) | Correction recorded in this review's section 8.1 (`azure-r1-review-2.md:227`). Correct file: `knowledge-docs/business-case.md:124`. | The first-review record `reviews/2026-12-01/azure-r1-review.md:73` and `:235` still shows `docs/product/business-case.md:124`. It was not edited, because this review may write only its own file. |

Counts: 7 FIXED (R-01, R-02, R-03, R-05, R-06, R-09, R-10; R-10 with a residual note), plus R-11 FIXED by correction, 2 OPEN-BY-DESIGN (R-07 with an ADR cascade gap, R-08), 1 NOT FIXED (R-04). No item is Critical, High or Medium and open.

### Command results

| Check | Scope | Result |
|---|---|---|
| `az bicep build --file <f> --stdout` | `tst/main.bicep`, `tst/resource-group.bicep`, `prd/main.bicep`, `prd/resource-group.bicep` | Exit 0 for all four. Stderr empty. 0 warnings, 0 errors. |
| `az bicep lint --file <f>` | Same four | Exit 0 for all four. No output, no warnings. |
| `az bicep build-params --file <f> --stdout` | `tst/tst.bicepparam`, `tst/resource-group.bicepparam`, `prd/prd.bicepparam`, `prd/resource-group.bicepparam` | Exit 0 for all four. Stderr empty. |
| `grep -ril mermaid docs infra` | `docs`, `infra` | No matches (exit 1). |
| Stray `__pycache__` | Whole repo, excluding `.git` and `apm_modules` | None (`find` and glob both empty). |
| Leftover `BR-` budget flags | `infra/` | One hit, `modules/alerts.bicep:300` (BR-04, genuine). |

No `az` output file was written; every build used `--stdout`. No Python was executed in the repository, so no `__pycache__` was created.

### Cross-check: 30 May cut-over and fallbacks

| Document | Primary | Fallbacks | Line |
|---|---|---|---|
| ADR-014 decision 8 | Sunday 30 May 2027 | 6, 13, 20, 27 June | `decisions/adr-014-migration-method-and-cutover.md:25` |
| Migration plan | 30 May 2027 | 6, 13, 20, 27 June | `docs/migration/migration-plan.md:26`; `:124`; `:129` |
| HLD | 30 May 2027 | 6, 13, 20, 27 June | `docs/architecture/high-level-design.md:142`; `:268` |
| LLD | 30 May 2027 | 6, 13, 20, 27 June | `docs/architecture/low-level-design.md:499` |
| Lead plan | 30 May 2027 | 6, 13, 20, 27 June | `plans/2026-12-01/azure-r1-migration-plan.md:40`; `:119` |

**Result: identical across all five.** Weekdays checked: 30 May 2027 is a Sunday; 31 May is a Monday (Finance month-end, R-FIN); 1 June is a Tuesday (first real export); 6, 13, 20 and 27 June are Sundays; 28 March 2027 is a Sunday (clock change). The 7-day hold ends Sunday 6 June (`migration-plan.md:104`).

Known difference outside the five: the approved release files `docs/product/releases/azure-r2.md:126` and `azure-r3.md:13` and `:127` (ASM-22) list only 13, 20 and 27 June as fallbacks. This is disclosed in `low-level-design.md:492` and `migration-plan.md:124`, and is tracked as MP-13 (`migration-plan.md:651`). It is an owner decision, not a defect in the five documents.

### Overall result

OVERALL: **PASS-WITH-OPEN-ITEMS**

Reason: all builds, lints and parameter builds pass. The only Medium finding (R-01) is fixed and the cut-over date is consistent across the five documents. What remains is Low: R-04 (NOT FIXED, product owner), the R-07 ADR-001 cascade gap, the R-10 residual imperative, and R-08 (owner decision recorded). Nothing here decides a human gate.

### Human gates still open

| Gate | Decision | Owner |
|---|---|---|
| DO-24 | Cut-over date (30 May proposed; 6 June alternative); R-FIN month-end Monday 31 May | Marc Dubois; Julien Moreau (Finance) |
| DO-26 | Whether `azure-r2` and `azure-r3` adopt the r1 extension | Lena Varga, with Ahmed Benali |
| DO-27 | Accept or fund a WAF or Front Door; the review date is a proposed rule, not a calendar date | Ahmed Benali |
| DO-28 | BR-04 ownership (BA-02) and cross-track dependency | Lena Varga, with Pieter Janssens |
| DO-29 | ASM-503 downtime (4 h 20 min planned) | Ahmed Benali, with Marc Dubois |
| DO-25 | Azure Hybrid Benefit | Marc Dubois |
| DO-30, DO-31 | Vault VPN key gate; Entra "assignment required" evidence | Ahmed Benali |
| CE-O14 | Budget total or per environment | Marc Dubois |
| MP-02 | Production data copied unmasked into `tst`; who may open it | Lena Varga and Ahmed Benali |
| DA-36 | PIM licensing (Entra ID P2 or Governance) | Ahmed Benali |
| OPEN-R08 | Keep three or add availability-test locations | Ahmed Benali |
| OPEN-F05, OPEN-F08, OPEN-F09, OPEN-F14, OPEN-F20 | Policy residual, pattern exception, EU location list, table-level grants, VPN key gate | Ahmed Benali (F14 with the modernizer) |
| MP-13 | Fallback list in the release files vs ASM-22 (6 June) | Lena Varga, Marc Dubois |
| R-04 | Product-owner correction of the r1 release file and register | Lena Varga |
| Runtime gates | Go/no-go 0 to 3 and any rollback on the cut-over Sunday | Ahmed Benali (decider), Lena Varga, Marc Dubois |

Not a human gate, still pending: the official PNG and SVG render (coordinator, once the package host is reachable).

Status: complete
