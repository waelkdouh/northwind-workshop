# Azure run-cost estimate for Order Desk: production and one test environment

Release `azure-r1` (stories US-AZ-021 bill of materials, US-AZ-022 verdict, US-AZ-023 saving). Track `track-azure`, business area BA-01. (source: ES-31, C-04)

| Field | Value |
|---|---|
| Run date | 2026-12-01 (local time, UTC-05:00). Prices looked up the same day. |
| Currency and region | EUR, France Central. Every price used is returned by the public price list in EUR. No conversion was needed or made. |
| Price basis | Public list prices (pay as you go), no discount, no reservation, no VAT, one-off migration cost excluded. (source: ASM-303, owner Marc Dubois) |
| Budget | At most EUR 1,500 a month for Order Desk and the customer portal, production plus one test environment. (source: C-04) |
| Verdict rule | PASS at or below EUR 1,350. MIXED above EUR 1,350 up to EUR 1,500. FAIL above EUR 1,500. (source: ASM-302, owner Marc Dubois) |
| Design checked | Low-level design section 8 and section 13; Bicep under `infra/azure/orderdesk/`; ADR-002, ADR-003, ADR-008, ADR-010. |
| Owners | Marc Dubois (cost decisions). Ahmed Benali (design, sizing, log volumes). Lena Varga (audit retention, portal scope). |
| Working note with raw price lookups | `.copilot-tracking/squad/members/azure-migration/plans/2026-12-01/azure-r1-cost-pricing-notes.md` |

**Plain-words glossary.** A *vCore* is one virtual processor counted for database compute. *PITR* means point-in-time restore: the database can be rolled back to a moment in the last 35 days (production) or 7 days (test). *LTR* is long-term retention: monthly and yearly full backups kept for years. *ZRS* keeps copies in three availability zones of one region. *GZRS* (geo-zone-redundant) does the same and also keeps a copy in a second region. *LRS* keeps copies in one data centre. *VPN gateway* is the encrypted link to Lyon and Antwerp. *Private endpoint* (PE) is a private network entry point to a data service. *ESU* means Extended Security Updates, the paid support for old Windows and SQL versions. *RPO* and *RTO* are the amount of data and time you can afford to lose or wait for after a failure. *IO* is database disk input and output. *WAF* means web application firewall. *MVE* is the minimum viable experiment that tests this cost (MVE-AZ-01). *LAW* means Log Analytics workspace, where logs are kept. "ASM", "OPN", "DA", "DO" and "CE" are assumption, open-item and design-decision codes. "CE" codes are defined in this document.

## 1. The answer in plain words

* **Verdict: Azure platform (prd + tst): PASS at base; C-04 as a whole is INCOMPLETE because the portal is not priced (CE-O1).**
* The Azure platform for production plus one test environment, built exactly as the design declares it, costs **about EUR 1,133 a month** in the base case. That is **EUR 217 under the EUR 1,350 pass line** and EUR 367 under the EUR 1,500 ceiling. (source: C-04, ASM-302)
* The range is **EUR 1,024 (low) to EUR 1,458 (high)**. Scenario verdicts: PASS in the low and base cases; **MIXED in the high case**.
* The two biggest uncertainties are how many hours the test database is awake and how many hours the test VPN gateway runs. If the test gateway runs all month, the base case is still a pass, but only EUR 54 under the pass line, and the high case becomes a **FAIL** at EUR 1,621.
* **Not in this number:** the customer portal's own running cost (not sourced, see CE-O1), the one-off migration cost, today's licence and ESU costs (no figure in any source, see section 12).

**Totals by environment (base test gateway off, the design default for `azure-r1`), EUR a month**

| Line | Low | Base | High |
|---|---|---|---|
| Production (`prd`) | 899.26 | 942.49 | 1,030.62 |
| Test (`tst`), VPN gateway off all month | 137.38 | 203.09 | 440.12 |
| Shared credit: first 5 GB of logs free per billing account | -12.58 | -12.58 | -12.58 |
| **Grand total** | **1,024.06** | **1,133.00** | **1,458.16** |
| Azure platform verdict against C-04 (ASM-302) | PASS | PASS | MIXED |
| Headroom to the EUR 1,350 pass line | 325.94 | 217.00 | -108.16 |

**The test VPN gateway decides how close the base case is to the line**

| Scenario | Test gateway 0 h (design default, `azure-r1`) | Test gateway 183 h (25 % of the month, DA-10) | Test gateway 730 h (always on) |
|---|---|---|---|
| Low | 1,024.06 PASS | 1,064.94 PASS | 1,187.14 PASS |
| Base | 1,133.00 PASS (headroom 217.00) | 1,173.88 PASS (headroom 176.12) | 1,296.08 PASS (headroom 53.92) |
| High | 1,458.16 MIXED | 1,499.04 MIXED | 1,621.24 FAIL |

**What should be decided before `azure-r1` is approved**

1. Keep the test VPN gateway off outside rehearsal windows (the design). Decider: Ahmed Benali with Marc Dubois (CE-O9).
2. Confirm whether the health check keeps the test database awake. If it does, the high case applies and the cheaper test database option (lever A, section 8) should be used. Decider: Ahmed Benali (CE-O4).
3. Set the budget amounts, which are placeholders today (CE-O8), and decide whether the budget is one EUR 1,500 total or one amount per environment (CE-O14, section 6).
4. Decide whether the customer portal's running cost is sourced before C-04 is recorded as a whole-target pass (CE-O1).

## 2. Scope and method

* **Mode.** Pre-deployment estimate at public list prices, plus an optimisation review (levers in section 8). This is not an actuals lookup. Nothing is deployed and no Azure resource is created. No `az` command was run. (source: ES-27)
* **What was priced.** Every billable meter that the Bicep and the low-level design declare for the two environments (LLD section 8 resource table, rows R01 to R36). Items that cost nothing are noted under section 4 with the reason, and items left out on purpose are listed in section 17. (source: LLD section 8)
* **Price source.** The public Azure Retail Prices REST API (anonymous, no sign-in), filtered to region `francecentral`, currency EUR and price type Consumption. Reservation rows were used only as a sensitivity (section 8, lever I). Windows meters were chosen because the design runs Windows (ASP.NET MVC 5, BLK-02). Dev/Test rates were not used (CE-O7). Each lookup and its meter names are in the working note.
* **Tooling disclosure.** The cost-estimation skill was loaded during this run. Its MCP tool `get_retail_prices` was not in this run's tool list, so the documented fallback, the public Retail Prices API, was used. The public REST responses were parsed locally; no MCP response was parsed by an interpreter. No negotiated (Enterprise Agreement or Microsoft Customer Agreement) price was used, because no billing scope was supplied and no sign-in is permitted. Retail values are estimates, not bills. (source: cost-estimation skill, pricing-estimate and tool-fallback references)
* **Arithmetic.** Monthly cost = unit price × quantity. Always-on items use 730 hours a month (CE-A2). Totals are calculated before rounding, so a column can differ from its lines by 0.01.
* **Budget-risk flag ids.** The budget-risk flags are renamed **BR-01 to BR-12 → BUD-01 to BUD-12** (same numbers, prefix only), because `BR-` is the business-requirement scheme. The architect renames the same flags in `docs/architecture/low-level-design.md` section 13 in the next step.
* **Microsoft Learn rules used.** L-1 to L-10 in section 16. The two rules that change numbers most are that General Purpose storage is billed on the configured maximum size plus 30 % for the log, and that a backup allowance equal to the maximum size is free.

## 3. What Low, Base and High mean

Each scenario sets every uncertain input to its low, base or high value together. The base case decides the verdict. (source: ASM-306, ASM-301)

| Input | Low | Base | High | Source and owner |
|---|---|---|---|---|
| Log Analytics ingestion, production / test (GB a month) | 5 / 1 | 10 / 3 | 30 / 8 | ASM-301 = DA-14 (CE-A3). Owner Ahmed Benali. |
| Test database active hours a month (not paused) | 60 | 200 | 730 | CE-A7. Owner Ahmed Benali. |
| Production backup above the free amount (GB) | 0 | 100 | 200 | CE-A5. Owner Ahmed Benali. |
| Test backup above the free amount (GB) | 0 | 0 | 20 | CE-A5. Owner Ahmed Benali. |
| Production long-term retention (GB stored) | 260 | 380 | 570 | CE-A6. Owner Ahmed Benali with Lena Varga. |
| Invoice store, production / test (GB) | 120 / 0 | 144 / 120 | 168 / 144 | CS-08 (120 GB, +2 GB a month). CE-A8. Owner Ahmed Benali. |
| Outbound data above the free 100 GB, production (GB) | 5 (none billed) | 20 (none billed) | 120 | CE-A10. Owner Ahmed Benali. |
| Operations, private link and DNS volumes | low | base | high | CE-A9, CE-A11. Owner Ahmed Benali. |

## 4. Bill of materials: production (`prd`)

Monthly cost = quantity × unit price. Source IDs are LLD resource rows (R..), business or non-functional requirements, and ADRs. "Query" points to the price register in the working note. (source: LLD section 8, ES-25, ES-26)

| ID | Service and SKU | Quantity and basis | Unit price (EUR) | Low | Base | High | Source IDs | Query | Assumption |
|---|---|---|---|---|---|---|---|---|---|
| P01 | App Service plan, Premium v3 P1 v3, Windows, one instance | 730 h × 1 | 0.3045 per hour | 222.29 | 222.29 | 222.29 | R28, R29, R30 | Q-01 | One instance (ADR-009). The function app runs on this same plan, so there is no separate hosting line (confirmed in Bicep `web.bicep`). |
| P02 | SQL Database, General Purpose, provisioned, 2 vCore, licence included | 730 h × 1 | 0.3469 per hour | 253.24 | 253.24 | 253.24 | R21, R22, DA-04 | Q-02 | Licence included. Azure Hybrid Benefit not applied (CE-A18). |
| P03 | SQL Database zone-redundancy add-on, 2 vCore | 730 h × 1 | 0.2081 per hour | 151.91 | 151.91 | 151.91 | R22, ADR-010 | Q-02 | Zone-redundant database (ADR-010). |
| P04 | SQL Database data storage, zone-redundant | 130 GB × 1 month (100 GB maximum + 30 % log) | 0.2625 per GB-month | 34.13 | 34.13 | 34.13 | R22 | Q-03, L-1 | Billed on maximum size, not on the 48 to 60 GB in use (L-1). |
| P05 | SQL backup above the free amount, RA-GZRS (geo-zone) | 0 / 100 / 200 GB | 0.2279 per GB-month | 0.00 | 22.79 | 45.58 | R22, ADR-010 (DA-06) | Q-04, L-1, L-3 | Free amount = maximum size, 100 GB (L-1). Backup size is CE-A5 and must be measured (CE-O5). |
| P06 | SQL long-term retention (12 monthly, 7 yearly), RA-GZRS | 260 / 380 / 570 GB | 0.057 per GB-month | 14.82 | 21.66 | 32.49 | R22, ADR-010 (DA-07), NFR-08 | Q-05, L-3 | Low = 13 backups at 20 GB. Base = 19 backups at 20 GB (steady state). High = 19 backups at 30 GB. (CE-A6) |
| P07 | VPN gateway VpnGw1AZ, always on | 730 h × 1 | 0.1914 per hour | 139.72 | 139.72 | 139.72 | R06, ADR-003, BUD-01 | Q-06 | Always on in production (Bicep `deployGateway: true`). |
| P08 | VPN site-to-site connections, Lyon and Antwerp | 730 h × 2 | 0.0137 per hour each | 20.00 | 20.00 | 20.00 | R09, R10 | Q-06 | Priced as the LLD states. The Bicep does not create them as written (section 9, D1). Lyon is removed after cut-over (US-AZ-066), a saving of 10.00 a month from `azure-r3`. |
| P09 | Public IP for the gateway, Standard static | 730 h × 1 | 0.0046 per hour | 3.36 | 3.36 | 3.36 | R05 | Q-07 | Zone-redundant Standard IP (ADR-003). |
| P10 | Private endpoints ×4: Key Vault, SQL, blob (invoices and exchange), blob (function host) | 4 × 730 h | 0.0091 per hour each | 26.57 | 26.57 | 26.57 | R20, R25, R26, R27, ES-25 | Q-08 | Count taken from the Bicep: one per private-endpoint module call. |
| P11 | Private link data processed, in and out | 5 / 10 / 30 GB | 0.0091 per GB | 0.05 | 0.09 | 0.27 | ES-25 | Q-08 | Traffic volume (CE-A11). |
| P12 | Private DNS zones ×3 (sql, blob, vault) | 3 zone-months | 0.4558 per zone-month | 1.37 | 1.37 | 1.37 | R11, R12, R13 | Q-09 | Per environment (naming.bicep). |
| P13 | Private DNS queries | 0.5 / 1 / 3 million | 0.3646 per million | 0.18 | 0.36 | 1.09 | R11 to R13 | Q-09 | Query volume (CE-A11). |
| P14 | Invoice blob storage, ZRS hot | 120 / 144 / 168 GB | 0.0219 per GB-month | 2.63 | 3.15 | 3.68 | R23, CS-08, ES-25 | Q-10 | Growth of 2 GB a month (CE-A8). |
| P15 | Blob transactions, ZRS hot | Writes 0.5 / 1 / 3 × 10,000; reads 2 / 5 / 20 × 10,000; other 1 / 2 / 5 × 10,000 | 0.0672 per 10,000 writes; 0.0043 per 10,000 reads and other | 0.05 | 0.10 | 0.31 | R23 | Q-10 | Operation counts (CE-A9). |
| P16 | Function host storage account, LRS hot | 1 GB; 50 × 10,000 operations | 0.0175 per GB; 0.0043 per 10,000 | 0.23 | 0.23 | 0.23 | R24 | Q-10 | Exchange timers stay off until cut-over (LLD section 15). |
| P17 | Key Vault operations, Standard | 2 / 10 / 50 × 10,000 | 0.0273 per 10,000 | 0.05 | 0.27 | 1.37 | R19, NFR-05 | Q-11 | Operation counts (CE-A9). |
| P18 | Log Analytics ingestion, gross (before the shared 5 GB free) | 5 / 10 / 30 GB | 2.5158 per GB | 12.58 | 25.16 | 75.47 | R14, R15, ES-26, ASM-301 | Q-12, L-4 | Also carries Application Insights, which is workspace-based (CE-A14). Daily cap 2 GB (60 GB a month maximum). No retention charge: 30 days is inside the 31 days included (L-4). |
| P19 | Standard web availability test, 3 locations, every 5 minutes | 3 × 8,760 = 26,280 runs | 0.0006 per run | 15.77 | 15.77 | 15.77 | R31, NFR-01 | Q-13 | Three locations as in the Bicep. |
| P20 | Log alert rules enabled: VPN tunnel (5 min), Key Vault failures (5 min), workspace cap (60 min) | 2 × 0.1367 + 1 × 0.0456 | per rule-month | 0.32 | 0.32 | 0.32 | R33, section 12 | Q-13 | Eight metric alerts fall inside the first 10 free. The three exchange rules are deployed disabled and cost nothing (CE-A12). |
| P21 | Outbound data above the free 100 GB (internet and VPN) | 5 / 20 / 120 GB | 0.0729 per GB above 100 GB | 0.00 | 0.00 | 1.46 | NFR-02, C-03 | Q-14 | Free 100 GB a month per subscription (CE-A10). |
| | **Production subtotal** | | | **899.26** | **942.49** | **1,030.62** | | | |

Not billed in production, with the reason: managed identities, network security groups, virtual networks, private DNS links, diagnostic settings and the Activity log (no charge of their own; L-6), and Cost Management budgets (free, L-7).

## 5. Bill of materials: test (`tst`) and shared lines

The test environment runs the same services at minimum size (ASM-305). Test gateway hours are shown in section 6.

| ID | Service and SKU | Quantity and basis | Unit price (EUR) | Low | Base | High | Source IDs | Query | Assumption |
|---|---|---|---|---|---|---|---|---|---|
| T01 | App Service plan, Basic B1, Windows, one instance | 730 h × 1 | 0.0857 per hour | 62.56 | 62.56 | 62.56 | R28, R29, R30 | Q-01 | Basic supports VNet integration (L-8), so the Bicep is valid on B1. |
| T02 | SQL Database, General Purpose serverless, 0.5 to 2 vCore, auto-pause after 60 min | Active hours 60 / 200 / 730 × 0.7 vCore (billing minimum, L-2) | 0.5945 per vCore-hour | 24.97 | 83.23 | 303.79 | R21, R22, ADR-002 | Q-02b, L-2 | Paused = no compute bill. Not paused = at least 0.7 vCore (L-2, worked example). Hours are CE-A7. Whether the health check keeps the database awake is CE-O4. |
| T03 | SQL data storage, General Purpose, not zone-redundant | 104 GB (80 GB maximum + 30 %) | 0.131 per GB-month | 13.62 | 13.62 | 13.62 | R22 | Q-03, L-1 | Billed on maximum size (L-1). |
| T04 | SQL backup above the free amount, LRS | 0 / 0 / 20 GB | 0.1139 per GB-month | 0.00 | 0.00 | 2.28 | R22 | Q-04 | Free amount = maximum size, 80 GB (L-1). CE-A5. |
| T05 | Private endpoints ×4 | 4 × 730 h | 0.0091 per hour each | 26.57 | 26.57 | 26.57 | R20, R25, R26, R27 | Q-08 | Same four as production. Removing them is lever H. |
| T06 | Private link data processed | 1 / 2 / 5 GB | 0.0091 per GB | 0.01 | 0.02 | 0.05 | ES-25 | Q-08 | CE-A11. |
| T07 | Invoice blob storage, LRS hot (test copy) | 0 / 120 / 144 GB | 0.0175 per GB-month | 0.00 | 2.10 | 2.52 | R23, CS-08 | Q-10 | A full invoice copy in test from `azure-r2` is assumed (CE-A8). |
| T08 | Blob transactions, LRS hot | Writes 1 / 2 / 5 × 10,000; reads 2 / 5 / 20 × 10,000; other 1 / 2 / 5 × 10,000 | 0.0538 per 10,000 writes; 0.0043 per 10,000 reads and other | 0.07 | 0.14 | 0.38 | R23 | Q-10 | CE-A9. |
| T09 | Function host storage account, LRS hot | 1 GB; 50 × 10,000 operations | as P16 | 0.23 | 0.23 | 0.23 | R24 | Q-10 | As production. |
| T10 | Key Vault operations, Standard | 1 / 3 / 10 × 10,000 | 0.0273 per 10,000 | 0.03 | 0.08 | 0.27 | R19 | Q-11 | CE-A9. |
| T11 | Log Analytics ingestion, gross | 1 / 3 / 8 GB | 2.5158 per GB | 2.52 | 7.55 | 20.13 | R14, ES-26, ASM-301 | Q-12 | Daily cap 0.5 GB (15 GB a month maximum). |
| T12 | Standard web availability test, 1 location, every 5 minutes | 8,760 runs | 0.0006 per run | 5.26 | 5.26 | 5.26 | R31 | Q-13 | One location as in the Bicep. |
| T13 | Private DNS zones ×3 | 3 zone-months | 0.4558 per zone-month | 1.37 | 1.37 | 1.37 | R11 to R13 | Q-09 | Per environment. |
| T14 | Private DNS queries | 0.5 / 1 / 3 million | 0.3646 per million | 0.18 | 0.36 | 1.09 | R11 to R13 | Q-09 | CE-A11. |
| | **Test subtotal, gateway off** | | | **137.38** | **203.09** | **440.12** | | | |
| S01 | Shared credit: first 5 GB of logs free per billing account | −5 GB × 2.5158 | | −12.58 | −12.58 | −12.58 | ES-26 | Q-12, L-5 | Applied once across both workspaces, the higher-cost reading (CE-A4). If it applied per workspace, the total would be 12.58 lower. |
| G | Test VPN gateway, its public IP and its 2 connections (section 6 shows the hours) | 0 h (design default) / 183 h / 730 h | gateway 0.1914 + IP 0.0046 per hour, plus 2 × 0.0137 per hour | 0.00 / 40.88 / 163.08 | 0.00 / 40.88 / 163.08 | 0.00 / 40.88 / 163.08 | R05, R06, R09, R10, DA-10 | Q-06, Q-07 | On-demand use (ADR-003). The 183 h case is 25 % of the month, as DA-10 assumes for rehearsals in `azure-r2` and `azure-r3`. |

Figures that do not fit any line and are shown for completeness: the Lyon connection is 10.00 a month and is removed after cut-over; one-off copy costs are in section 11.

## 6. Totals and the C-04 verdict

**Verdict by scenario and test gateway hours** (EUR a month; ASM-302 thresholds)

| Scenario | Test gateway 0 h | Test gateway 183 h | Test gateway 730 h |
|---|---|---|---|
| Low: production 899.26; test, before gateway 137.38; shared −12.58 | 1,024.06, PASS, headroom 325.94 | 1,064.94, PASS, headroom 285.06 | 1,187.14, PASS, headroom 162.86 |
| **Base: production 942.49; test, before gateway 203.09; shared −12.58** | **1,133.00, PASS, headroom 217.00** | **1,173.88, PASS, headroom 176.12** | **1,296.08, PASS, headroom 53.92** |
| High: production 1,030.62; test, before gateway 440.12; shared −12.58 | 1,458.16, MIXED, 108.16 over the pass line | 1,499.04, MIXED, 0.96 under 1,500 | 1,621.24, FAIL, 121.24 over 1,500 |

**Reading the verdict**

* The base case decides the verdict (ASM-306). **Azure platform (prd + tst): PASS at base; C-04 as a whole is INCOMPLETE because the portal is not priced (CE-O1).** The base case is PASS with the test gateway off, as the design declares it.
* The high case is MIXED with the design default and FAIL if the test gateway runs all month. Section 8 lists which levers bring each case under the line.
* **Budget basis: three bases, not yet decided (CE-O14).** The sources state different budgets. This estimate does not pick one silently; the table sets the three side by side.

| | Basis 1: one total (ASM-516) | Basis 2: per environment (Bicep placeholders) | Basis 3: thresholds in this estimate (sections 6 and 10) |
|---|---|---|---|
| Where it is written | `docs/product/README.md`, ASM-516 row: "EUR 750, EUR 1,200 and EUR 1,500, derived", stand-in values | `prd/prd.bicepparam:96` = 1200; `tst/tst.bicepparam:96` = 300 (placeholders, DO-16) | Derived from basis 2. An earlier draft attributed these thresholds to ASM-516, which does not state them. |
| What the amount covers | Production and test together (the C-04 total of EUR 1,500) | Production EUR 1,200 and test EUR 300 (sum EUR 1,500) | Each environment's amount |
| 50 % alert | 750 (total) | prd 600; tst 150 | prd 600; tst 150 |
| 80 % alert | 1,200 (total) | prd 960; tst 240 | prd 960; tst 240 |
| 100 % alert | 1,500 (total) | prd 1,200; tst 300 | prd 1,200; tst 300 |
| Fits the IaC as written? | No: `modules/budget.bicep` is resource-group scoped, so each environment gets its own budget | Yes | Yes |

* **Which basis the remarks use.** The alert-threshold remarks in this section and in section 10 use basis 2's amounts with basis 3's thresholds, because those are what the IaC declares today. That is a choice for the remarks only; it does not decide the budget basis. The per-environment figures are before the shared −12.58 credit, which is not allocated to either environment.
* **What fires, by basis (EUR a month).**
  * Basis 1 (total 1,500): the 50 % alert (750) fires in every scenario. The 80 % alert (1,200) fires in the high case, and in the base case once the test gateway runs all month (1,296.08). The 100 % alert (1,500) fires only in the high case with the gateway on all month (1,621.24).
  * Basis 2 (per environment): production is under 1,200 in every scenario (high 1,030.62), so its 80 % alert (960) fires only in the high case. Test with the gateway off: the 50 % alert (150) fires in the base and high cases, and the 100 % alert (300) fires in the high case (440.12, because the test database then never pauses). With the gateway on all month, the 100 % alert fires in every scenario (low 300.47, base 366.17, high 603.20).
* **What this verdict is not.**
  * It is the cost measure M1 of MVE-AZ-01 only. The MVE PASS also needs the restore-time estimate (M9, at most 3 hours) and the restore-point interval (M10, at most 30 minutes), and every requirement mapped (`docs/product/mve-azure.md` section 7.2). This estimate does not test M9 or M10, and it did not run `az bicep build` (M6), because no `az` command is allowed. The MVE therefore cannot be marked validated from this document alone.
  * C-04 covers the **customer portal** too. Its running cost is not in this model (CE-O1). Under US-AZ-021 AC2, a model with an unsourced line is "incomplete", never "pass". The record for US-AZ-022 should therefore read: **Azure platform (prd + tst): PASS at base; C-04 as a whole is INCOMPLETE because the portal is not priced (CE-O1), with the test gateway and database conditions in section 1.**

## 7. Top cost drivers and what moves the total

**Top five lines, base case, test gateway off.** Together they are 75 % of the base grand total.

| Rank | Line | EUR a month | Share of base grand total |
|---|---|---|---|
| 1 | Production SQL compute, 2 vCore (P02) | 253.24 | 22 % |
| 2 | Production App Service plan, P1 v3 (P01) | 222.29 | 20 % |
| 3 | Production SQL zone-redundancy add-on (P03) | 151.91 | 13 % |
| 4 | Production VPN gateway, always on (P07) | 139.72 | 12 % |
| 5 | Test SQL serverless (T02) | 83.23 | 7 % |

If the test gateway runs all month, it moves to third place at 163.08, ahead of the SQL zone-redundancy add-on (151.91).

**What moves the total most** (swing from low to high, test gateway off)

| Driver | Low | High | Swing (EUR a month) |
|---|---|---|---|
| Test database awake hours (T02) | 24.97 | 303.79 | 278.82 |
| Test VPN gateway hours (G, not in a scenario) | 0 | 163.08 | 163.08 |
| Log Analytics volume, net of the shared 5 GB (P18, T11, S01) | 2.52 | 83.02 | 80.50 |
| Production backup above the free amount (P05) | 0.00 | 45.58 | 45.58 |
| Production long-term retention (P06) | 14.82 | 32.49 | 17.67 |

The Log Analytics line is the least certain in this model, because the volume is an assumption (ASM-301) and SQL auditing and web logs can dominate it (ADR-008 consequences).

## 8. Design levers: what each saves, what it relaxes, and who decides

**No lever is applied in the estimate, and no lever may be applied silently.** Each one that relaxes C-04, NFR-01, NFR-02, NFR-06, NFR-08, ES-25 or ES-26 needs a decision from Marc Dubois (cost) and Ahmed Benali (design), as OPN-303 requires. Savings are monthly and EUR. A negative saving is an extra cost.

| ID | Lever | Saving, base / high (low where different) | What must be relaxed | Side effects on NFR-01, NFR-06, NFR-08, ES-25, ES-26, C-06 | Decision owner |
|---|---|---|---|---|---|
| A | Test database: provisioned 1 vCore (no auto-pause) instead of serverless | Base −43.35 (costs more). High +177.21. Low −101.61. | Nothing in the standards. ADR-002's test choice changes. | No effect on NFR-01, NFR-06 or NFR-08 (test only). ES-25 and ES-26 unchanged. C-06 simpler. Useful only if the test database is awake more than about 304 hours a month (the break-even point). | Ahmed Benali (design), Marc Dubois (cost) |
| B | Test VPN gateway kept off outside rehearsal windows (design). Alternative: one gateway shared by test and production (ADR-003 option B). | 163.08 if the gateway runs all month. 40.88 at 183 h. Zero at the design default. | Off: nothing relaxed, but rehearsals need the gateway on (`azure-r2`). Shared: environment isolation (ADR-003) is relaxed, so a test change can affect production's only Antwerp link. | NFR-01: none. NFR-06: rehearsal copies wait for the gateway to start (30 to 45 minutes, ADR-003). ES-25 and ES-26: none. C-06: small. | Ahmed Benali with Marc Dubois (DA-10, ADR-003) |
| C | Drop production long-term retention | Base 21.66. High 32.49. Low 14.82. | NFR-08 relaxed: the seven-year audit trail is kept only in the live `OrderAudit` table (ADR-010). Older full backups are no longer restorable. | NFR-08 at risk for restoring history older than 35 days. NFR-06 unaffected (35-day PITR stays). ES-25 and ES-26: none. C-06: small. | Lena Varga (audit owner), Ahmed Benali (ADR-010), Marc Dubois (cost) |
| D | Production backups from geo-zone to zone-redundant (no second-region copy; long-term retention follows, L-3) | Base 22.23. High 39.05. Low 7.41. | Region-loss recovery (geo-restore) is removed. OPN-503 is still open. | NFR-06: region-loss path lost. ADR-010 already says region loss misses the 4-hour RTO. NFR-08: long-term copies in one region only. ES-20 and NFR-03 still met (EU zone). | Ahmed Benali with Marc Dubois (OPN-503) |
| E | Production database not zone-redundant | 169.01 in every scenario | Zone-redundant database (ADR-010, LLD R22). | NFR-01: a zone outage can stop the database until it is restarted elsewhere. NFR-06: zone-outage RTO no longer certain. ADR-010's zone-outage row would be wrong. ES-25 and ES-26: none. C-06: none. | Ahmed Benali with Marc Dubois (OPN-303) |
| F | Production SQL one vCore, zone-redundant, instead of two | 202.58 in every scenario | Sizing decision DA-04 (two vCore). | NFR-02 (pages under 2 seconds for 95 %) at risk on one vCore; CS-07 host had 8 vCore. Not recommended before a load test. NFR-01, NFR-06, ES-25, ES-26, C-06: none. | Ahmed Benali, after a load test (OPN-303 for NFR-02) |
| G | Production Log Analytics volume halved (categories, cap or sampling) | Base 12.58. High 37.74. Low 6.29. | ES-26 (diagnostics from every resource). | NFR-01: thinner evidence for the availability measure (US-AZ-056). NFR-08: none, because audit rows are in the database, not in logs. ES-25 and C-06: none. | Ahmed Benali (OPN-303 for ES-26) |
| H | Test private endpoints removed (4) | 26.57 in every scenario | ES-25 on the test environment. | ES-25 relaxed in test. Test no longer matches production (LLD section 15). NFR-01 and NFR-06 tests become less representative. | Marc Dubois (cost) with Ahmed Benali (OPN-303) |
| I | Reservations for 1 or 3 years on production compute (P1 v3, SQL 2 vCore, zone add-on). **Sensitivity only: outside the ASM-303 price basis.** | 1 year: 197.80. 3 years: 311.36. (Monthly equivalent of the term total ÷ 12 or ÷ 36.) | Price basis ASM-303 (list prices). A purchase commitment: payment terms and cancellation rules are not in any source. | No NFR effect. Sizing is locked for the term, so a later downsizing still pays for the term. C-06: none. | Marc Dubois (a purchase: confirm tier). Not used in any verdict. |
| J | **Not a lever:** production serverless (ADR-002 option A2) | +50.55 a month without zone redundancy, +80.91 with it, when awake all month | None | The production database never pauses, so serverless costs more than provisioned. Recommend striking option A2 from ADR-002. | Ahmed Benali |
| K | Remove the Lyon connection after cut-over (planned, US-AZ-066) | 10.00 a month from `azure-r3` | None | Already planned, so not counted as a lever. | Ahmed Benali |

**Which levers bring each case under the line**

* **High case, test gateway off (MIXED, 1,458.16):** lever A alone gives **1,280.95 (PASS)**. After lever A the base case is 1,176.35 (PASS) and the low case 1,125.67 (PASS). Lever A is therefore the robust choice, provided the test database is actually awake for a large share of the month. Decide after CE-O4 is answered.
* **High case, test gateway on all month (FAIL, 1,621.24):** lever B (gateway off) gives 1,458.16 (MIXED). Adding lever A gives **1,280.95 (PASS)**.
* **High case, test gateway at 183 h (MIXED, 1,499.04):** lever A gives 1,321.83 (PASS).
* **High case without lever A:** levers C, D and G together give 1,365.13 (MIXED, 15.13 above the line). Lever C already removes the long-term retention that lever D would re-price, so only D's backup part (22.80) is added: 1,458.16 − 32.49 − 22.80 − 37.74. This combination also needs three relaxations (NFR-08, NFR-06 and ES-26) and does not reach PASS. Not recommended without the owners' decisions.
* **Lever E alone** gives 1,289.15 (PASS) in the high case, but it relaxes NFR-01 and is not recommended without a decision.
* **Base case with the test gateway on all month (PASS, headroom 53.92):** no lever is needed. Lever A would leave headroom of 10.57 (1,339.43). Not recommended.

## 9. LLD and Bicep differences

The estimate prices the design as the LLD describes it. The table lists where the Bicep (the code as written) differs or where a design choice changes a number. (source: LLD section 8, section 13, section 15; `infra/azure/orderdesk/`)

| # | Item | LLD says | Bicep declares | Effect on this estimate | Action and owner |
|---|---|---|---|---|---|
| D1 | VPN connections (R09, R10) | Two connections per gateway: Lyon (temporary) and Antwerp (permanent). | Created only when `vpn.keyVaultResourceId` is set (`orderdesk-stack.bicep`). Both parameter files leave it empty, so as written **no connection is deployed**. | Priced as the LLD states: 20.00 a month in production. For the test environment, 20.00 is included only when its gateway runs. | Ahmed Benali: set the Key Vault id (or a deploy flag) before `azure-r2`, or record the gap. |
| D2 | Budget amounts (R35) | Amount is a parameter that this cost model sets (DO-16). | Placeholders: 1,200 (production) and 300 (test), summing to 1,500; not derived from this model. | No cost change. The test placeholder is below the base test cost once its gateway runs (366.17). | Marc Dubois to decide the basis, one total or per environment (CE-O14, section 6), then set the amounts (CE-O8). |
| D3 | Test gateway on demand (DA-10) | Off by default in test. | `deployGateway: false` for test; `true` for production. | Matches. | None. |
| D4 | Function app hosting (R30 on R28) | Runs on the web plan, no extra compute. | `serverFarmId: plan.id` in `web.bicep`. | Matches. No separate hosting line. | None. |
| D5 | SQL storage billing basis (LLD section 13) | Billed on maximum size. | Maximum size 100 GB (production) and 80 GB (test). | Matches. The estimate adds the 30 % log allowance (L-1). | None. |
| D6 | Alert set by environment (LLD section 15) | Test: availability and exchange alerts. Production: all. | Test: availability plus three disabled exchange rules. Production: seven metric alerts, three enabled log alerts, and availability. | Matches. Production alert cost 0.32 a month. | None. |
| D7 | Availability test locations (R31) | "3 European locations." | Location ids include `emea-gb-db3-azr`. The Microsoft Learn location table lists it as **North Europe** (L-10, checked 2026-12-01). An earlier draft read the `gb` prefix as a United Kingdom location; that was an inference from the id text and is withdrawn. | No cost change. Probes hold no data, so ES-20 is not breached by a probe location. | Ahmed Benali to cite the Learn table for the ids in the IaC change record (CE-O11). |
| D8 | Long-term retention (section 14) | 12 monthly and 7 yearly, production only. | Matches (`sql.bicep`, `sqlLongTermRetention: true` in production only). | Matches. | None. |
| D9 | Private endpoints (BUD-05) | Four per environment, eight in total. | Four per environment (Key Vault, SQL, two blob endpoints). | Matches. | None. |
| D10 | Log Analytics daily cap (section 8.2) | Production 2 GB a day, test 0.5 GB. | Matches. | Matches. | None. |
| D11 | Health check and database (design; ADR-008 item 5, not in Bicep) | The `/health` route performs a light database check. | `healthCheckPath: /health`, and an availability test every 5 minutes. | **Cost-relevant.** If the check touches the database, the test database never pauses. The high case (303.79) then applies instead of the base (83.23). | Ahmed Benali: confirm the check design (CE-O4). |
| D12 | ADR-010 wording on backups | "Geo-zone backups are expected to cost little extra." | RA-GZRS costs 0.2279 per GB-month against 0.1139 for ZRS, which is double per GB. The extra cost is about 11.40 a month on backups plus about 10.83 on retention in the base case. | The ADR's wording is too optimistic. Its free-allowance statement (DA-06) is now confirmed by Microsoft Learn (L-1). | Ahmed Benali to correct the ADR wording (CE-O13). |

## 10. Well-Architected cost review: items that change a number

The charter labels CO:02, CO:04, CO:05 and CO:06 are used below. The other checklist items are grouped by topic. The checklist text is not restated (charter rule); the item ids and titles are resolved at runtime by the researcher.

| Item | Applies? | Changes a number? | Finding |
|---|---|---|---|
| CO:02 cost model | Yes | **Yes** | This model. Its assumptions are in section 14. The biggest swings are the test database hours and the test gateway hours (section 7). |
| CO:04 guardrails | Yes | Budgets only | Budgets and cost alerts are free (L-7). Thresholds 50, 80 and 100 % of the budget. Section 6 sets out the three budget bases. The figures here use the per-environment placeholders (basis 2): production 600, 960 and 1,200; test 150, 240 and 300. ASM-516 gives different amounts (basis 1). The budgets are placeholders (CE-O8, CE-O14), not figures from this model. |
| CO:05 rates | Yes | **Sensitivity only** | Reservations: 197.80 a month (1 year) or 311.36 a month (3 years) on production compute (lever I). Azure Hybrid Benefit could lower the production SQL compute line, but no licence entitlement is confirmed (DO-25), so it is not quantified (CE-O6). |
| CO:06 billing increments | Yes | **Yes** | Gateway and public IP bill per hour while they exist: 40.88 at 183 h, 163.08 at 730 h. Serverless bills per second when awake, with a 0.7 vCore minimum (L-2). Logs bill per GB above the free 5 GB. Retention is free up to 31 days (L-4), so the 30-day setting adds nothing. |
| Sizing and idle capacity (topic: right-sizing, environment cost) | Yes | **Yes** | Test database pause (lever A, CE-O4) and test gateway hours (lever B). Production web plan: one instance, no scale-out; peak CPU of 55 % on four vCPU (CS-06) fits two vCPU. No change. |
| Data volume and retention (topic) | Yes | **Yes** | Log Analytics volume (ASM-301), backup and long-term retention sizes (CE-A5, CE-A6). |
| Data transfer (topic) | Yes | Small | Outbound is free up to 100 GB a month. Inbound copies are free. Private link processing is small. Largest effect 1.46 (production, high case). |
| Dev/Test pricing (topic) | Yes | Not applied | Dev/Test rates exist for some SKUs (P1 v3: 0.1203 an hour against 0.3045 production; B1 is the same either way). Production is not eligible. Whether the test subscription is eligible is open (CE-O7). |
| Governance, naming and tags (topic) | Yes | No | `costCenter` and `owner` values are open (OPN-502). They affect the budget's scope filter (US-AZ-060 AC3), not the price. |
| Other checklist items (topic) | Yes | No | No change in this release. |

## 11. One-off migration copy (outside the run-rate)

The migration copies about **189 GB** (55 GB database and 134 GB invoices at cut-over, from `docs/migration/migration-plan.md` section 4.1) into Azure over the VPN. Inbound data is free. Private endpoint processing is charged per GB. These are one-off costs and are **not** in the run-rate (ASM-303). An earlier draft used 168 GB (48 + 120); the change adds 21 GB to each copy.

| Event | Calculation | EUR |
|---|---|---|
| One copy into Azure | 189 GB × 0.0091 (private endpoint processing) = 1.7199 | 1.72 |
| Rolled-back copy (189 GB read out) | 189 GB × 0.0091 (private endpoint) + (189 − 100) GB × 0.0729 (egress above the free 100 GB) = 1.7199 + 6.4881 = 8.2080 | 1.72 + 6.49 = 8.21 |
| One copy with its rollback | 1.7199 + 8.2080 = 9.9279 | 9.93 |
| Two test rehearsals (`azure-r2`) plus one production cut-over (`azure-r3`), each with a rollback | 3 × 9.9279 = 29.78 | about 30 |
| Change from the 168 GB basis, per cycle with rollback | 9.9279 − 8.0148 = 1.9131: copy in 0.19 (21 × 0.0091), rollback read-out 0.19 (21 × 0.0091), rollback egress 1.53 (21 × 0.0729) | 1.91 |

The copy basis is 189 GB because the migration plan sizes the data at about 189 GB at cut-over (section 4.1). The migration plan's section 15.4 says the true figures are "a few cents higher". That holds for the copy in only (0.19). With the rollback it is 1.91 per cycle, because the egress rate also applies to the extra 21 GB. Rollback egress assumes the whole free 100 GB a month is available in the rollback month. The run-rate outbound in that month (base 20 GB, P21) would use part of the allowance, adding 20 × 0.0729 = 1.46 that is not included here.

The VPN gateway hours for each rehearsal are priced in section 6 (183 h case). The one-off cost of the migration tooling, people and time is out of the model (ASM-303).

## 12. US-AZ-023: saving from stopping the old licences and ESU: not quantified

* **No figure exists in any source.** The current annual cost of the data centre, Windows Server 2012 R2 and SQL Server 2014 licences and ESU is OPEN (OPN-15, owner Marc Dubois). No number has been entered (US-AZ-023 AC2, ES-03).
* **Formula (US-AZ-023 AC1).** Monthly difference = (A ÷ 12) − Azure run total. A is the annual current cost, with the date of each figure. The Azure run total is this estimate's base case: 1,133.00 with the test gateway off, or 1,296.08 with it on all month. Compare like with like: run cost only, one-off migration excluded.
* **Data needed.** (1) A split into data-centre space and power, licences, and ESU, each with its annual amount and date. (2) The date each payment stops, measured against the lease end on 30 June 2027 (C-01). (3) Whether staff time is in or out of A, stated explicitly. (4) The ESU period still to be paid, since ASM-303 excludes ESU payments from the Azure model.
* **Saving: not quantified.** The comparison must say "not computed" until OPN-15 is answered (US-AZ-023 AC2).

## 13. Requirement mapping for the cost-relevant identifiers

| Identifier | Where it is priced | Status |
|---|---|---|
| C-04 (EUR 1,500 a month) | Section 6 (verdict) | Azure platform priced. Portal not priced (CE-O1), so the whole target is incomplete. |
| NFR-01 (availability) | P19, T12 (availability tests), P20 (alerts), plan and gateway lines | Priced. The availability figure itself is not tested for cost (OPN-302). |
| NFR-06 (RPO 1 h, RTO 4 h) | P04, P05, P06 (backups and retention), P04 (zone storage), levers C to E | Priced. Restore time and restore point (M9, M10) are not tested here. |
| NFR-08 (seven-year record) | P06 (long-term retention); audit rows live in the database (ADR-010) | Priced. Audit data is in the database, not in logs (not priced separately). |
| NFR-03 (EU data) | All lines in France Central. Private link and private DNS prices are listed under region "Global" in the price list. | Met. No non-EU data location is priced. |
| ES-25 (private endpoints) | P10, T05 (eight endpoints); P11, T06 (data processed) | Priced in full (100 %). |
| ES-26 (one workspace per environment, Application Insights) | P18, T11, S01 (logs); Application Insights bills through the workspace (CE-A14) | Priced. Volumes are ASM-301 assumptions. |
| C-03 and CS-08 (StockPilot exchange and invoice access) | P07 to P09 and G (VPN), P14 and T07 (invoices), P16 and T09 (function host) | Priced. Reachability is not tested (MVE section 6.3). |
| C-06 (small team, no Kubernetes) | No container line in the bill of materials | Met on cost: platform services only. |
| C-08 (claims solution, EUR 900 a month) | Not in C-04 and not in this estimate | Out of scope (BA-03, Power Platform). |

## 14. Assumptions register (ES-03)

Every item below is an assumption: it is not in `knowledge-docs` as a number. Each has an owner who can confirm it.

| ID | Assumption | Basis | Owner |
|---|---|---|---|
| CE-A1 | Public list prices in EUR on 2026-12-01; no discount, reservation or VAT; Consumption rows; Windows meters; production list rates also used for the test environment. | ASM-303 | Marc Dubois |
| CE-A2 | 730 hours a month for always-on resources; one instance per plan. | Calendar month | Ahmed Benali |
| CE-A3 | Log volumes: production 5 / 10 / 30 GB; test 1 / 3 / 8 GB a month. | ASM-301 = DA-14 | Ahmed Benali |
| CE-A4 | The first 5 GB a month per billing account is free, applied once across both workspaces (the higher-cost reading). If it applied per workspace, the total would be 12.58 lower. | L-5; Retail price tiers (Q-12) | Ahmed Benali (billing account) |
| CE-A5 | Backup used above the free amount: production 0 / 100 / 200 GB; test 0 / 0 / 20 GB. The free amount equals the maximum size (L-1). No size figure exists in any source. | No source figure | Ahmed Benali (measure in `azure-r2`, US-AZ-045) |
| CE-A6 | Long-term retention: 20 GB compressed per full backup; 12 monthly and 7 yearly backups. Low 13 backups at 20 GB; base 19 at 20 GB; high 19 at 30 GB. | ADR-010 (DA-07); no size figure | Ahmed Benali with Lena Varga |
| CE-A7 | Test database active hours: 60 / 200 / 730 a month. Active means not paused; when active, billed at least 0.7 vCore. | L-2; no usage source | Ahmed Benali |
| CE-A8 | Invoice store: production 120 GB now, plus 2 GB a month (base 144 GB at 12 months). Test holds a full invoice copy from `azure-r2`: 120 GB in the base case. | CS-08 | Ahmed Benali |
| CE-A9 | Operation counts for blob, Key Vault and function host, as in the bill-of-materials rows. | No source figure | Ahmed Benali |
| CE-A10 | Outbound data: production 5 / 20 / 120 GB; test 1 / 2 / 5 GB a month. The first 100 GB a month is free per subscription, and each environment has its own subscription. | Q-14; the subscription split is an assumption | Ahmed Benali |
| CE-A11 | Private link data and DNS query volumes, as in the rows. | No source figure | Ahmed Benali |
| CE-A12 | Enabled alert rules are priced. Disabled exchange rules cost nothing. The alert-processing rule, action-group e-mail (under 1,000 a month) and managed identities have no price-list meter used here and cost zero. | Q-13 | Ahmed Benali |
| CE-A13 | Budgets, virtual networks, network security groups, diagnostic settings and managed identities have no charge of their own. Log ingestion is billed in the workspace. Platform metrics and Activity log collection are free. Analytics-tier queries are not charged per data scanned, so the "data analysed" meter does not apply. | L-4, L-6, L-7 | Ahmed Benali |
| CE-A14 | Workspace-based Application Insights ingestion is billed through its Log Analytics workspace, in the same GB as P18 and T11. | Bicep (`IngestionMode: LogAnalytics`); L-4 | Ahmed Benali |
| CE-A15 | Gateway connections are billed for the whole time the gateway exists. Partial hours are not modelled. | Q-06 | Ahmed Benali |
| CE-A16 | The migration copy is 189 GB (55 + 134 GB, migration plan section 4.1), one-off, and outside the run-rate. | ASM-303; migration plan section 4.1 | Marc Dubois |
| CE-A17 | Reservation sensitivity: term total divided by 12 or 36 months. Not used in any verdict. | ASM-303; price-list rules | Marc Dubois |
| CE-A18 | Azure Hybrid Benefit is not applied, because no licence entitlement is confirmed. | DO-25 | Marc Dubois |
| CE-A19 | The 30 % log allowance applies to General Purpose storage in both environments. | L-1 | Ahmed Benali |
| CE-A20 | The function app runs on the web plan, so it has no separate hosting line. | Bicep `web.bicep` | Ahmed Benali |
| CE-A21 | IO charges on the General Purpose database, if billed, are not in the totals. They are bounded at 2.28 a month per 10 million IO in production (Q-04). | Price list (CE-O3) | Ahmed Benali |

## 15. OPEN items (ES-04)

| ID | Open question | Owner |
|---|---|---|
| CE-O1 | **Customer portal running cost:** any extra hosting, the customer identity service (Entra External ID, OQ-01) and any other portal resource are not in this model. C-04 is incomplete until they are sourced. The LLD assumes the portal's load fits in the P1 v3 plan (ASM-10, DA-03). | Ahmed Benali (hosting, identity, OQ-01 and OPN-06); Lena Varga (portal scope) |
| CE-O2 | Current annual cost of the data centre, Windows and SQL licences and ESU (OPN-15). | Marc Dubois |
| CE-O3 | Does the General Purpose vCore database bill the IO meter (0.2279 per million IO)? Not in the totals. | Ahmed Benali (check Microsoft billing terms) |
| CE-O4 | Does the health check (the App Service health probe and the `/health` database check in ADR-008) keep the test database awake? This decides which row of T02 applies. | Ahmed Benali |
| CE-O5 | Measured backup storage and long-term retention size per full backup (replaces CE-A5 and CE-A6). | Ahmed Benali (US-AZ-045) |
| CE-O6 | Azure Hybrid Benefit entitlement (DO-25). | Marc Dubois |
| CE-O7 | Dev/Test subscription eligibility for the test environment. | Marc Dubois |
| CE-O8 | Budget amounts (DO-16): placeholders 1,200 (production) and 300 (test). Whether the budget is one total or per environment is CE-O14. | Marc Dubois |
| CE-O9 | Test gateway policy: hours a month (DA-10). | Ahmed Benali with Marc Dubois |
| CE-O10 | Any lever in section 8 that relaxes C-04, NFR-01, NFR-02, NFR-06, NFR-08, ES-25 or ES-26 (OPN-303). | Marc Dubois (cost) with Ahmed Benali (design) |
| CE-O11 | Availability-test location ids (section 9, D7). **Reading checked 2026-12-01:** the Microsoft Learn location table (L-10) lists `emea-gb-db3-azr` as North Europe, so the cost model's United Kingdom reading is withdrawn. No cost change. Ahmed Benali to cite that page in the IaC change record. | Ahmed Benali |
| CE-O12 | Refresh every price on the approval date. Some meters carry recent effective dates (the DNS Private Resolver shows 2026-12-01). | Ahmed Benali and Marc Dubois |
| CE-O13 | Correct the ADR-010 wording on geo-zone backup cost (section 9, D12) and the ADR-002 option A2 wording on serverless in production (lever J). | Ahmed Benali |
| CE-O14 | **Budget total or per environment.** ASM-516 (EUR 750, 1,200 and 1,500, one total of EUR 1,500) and the per-environment Bicep placeholders (EUR 1,200 `prd`, EUR 300 `tst`) disagree (section 6). Decide the basis. After the decision, the IaC author aligns `prd.bicepparam:96`, `tst.bicepparam:96`, the budget scope in `budget.bicep`, and the ASM-516 row. | Marc Dubois, with Ahmed Benali |

## 16. Price register and sources

**Price lookups.** The raw lookups are in the working note. Each row there records the filter, product name, SKU, armSkuName, meter, unit, price, price type and effective date. Summary of the filter families:

| Query | Family | Used for |
|---|---|---|
| Q-01 | App Service (P1 v3 and B1, Windows) | P01, T01 |
| Q-02, Q-02b | SQL Database General Purpose provisioned, zone add-on, serverless, reservations | P02, P03, T02, lever A, lever I, lever J |
| Q-03 | SQL storage, General Purpose and zone-redundant | P04, T03 |
| Q-04, Q-05 | SQL backup (PITR and LTR) by redundancy; IO meter | P05, P06, T04, CE-O3 |
| Q-06, Q-07 | VPN gateway, S2S connection, Standard public IP | P07 to P09, G |
| Q-08 | Virtual Network Private Link (Standard endpoint and data processed) | P10, P11, T05, T06 |
| Q-09 | Azure DNS (private zones and queries) | P12, P13, T13, T14 |
| Q-10 | Storage, General Block Blob v2, Hot LRS and Hot ZRS | P14 to P16, T07 to T09 |
| Q-11 | Key Vault operations | P17, T10 |
| Q-12 | Log Analytics ingestion and retention | P18, T11, S01 |
| Q-13 | Azure Monitor: standard web test, alerts, e-mail | P19, P20, T12 |
| Q-14 | Bandwidth data transfer out and in | P21, section 11 |
| Q-16 | Application Gateway WAF v2 (not in design) | Section 17 risk |
| Q-09x | DNS Private Resolver inbound endpoint (not in design) | Section 17 risk |

**Microsoft statements used (read 2026-12-01).**

| Ref | Source | Statement used |
|---|---|---|
| L-1 | Azure SQL Database, vCore purchasing model (`learn.microsoft.com/en-us/azure/azure-sql/database/service-tiers-sql-database-vcore?view=azuresql`), read as a search excerpt | In General Purpose and Business Critical, you pay for the maximum storage configured. An extra 30 % of billable storage is added for the log. A backup allowance equal to the configured maximum size is free of charge. |
| L-2 | Azure SQL Database, serverless billing (`learn.microsoft.com/en-us/azure/azure-sql/database/serverless-tier-billing?view=azuresql`), read as a search excerpt | A paused serverless database has no compute charge. A database that is not paused bills at least the larger of the minimum vCores and minimum memory ÷ 3. Worked example: 0.5 minimum vCores with 2.1 GB minimum memory bills 0.7 vCores. |
| L-3 | Automatic backups, Azure SQL Database (`learn.microsoft.com/en-us/azure/azure-sql/database/automated-backups-overview?view=azuresql`), fetched | The configured backup redundancy applies to both short-term and long-term backups. Geo-restore needs geo-redundant or geo-zone-redundant backups. Full backup weekly, differential every 12 or 24 hours, log about every 10 minutes. |
| L-4 | Azure Monitor Logs cost (`learn.microsoft.com/en-us/azure/azure-monitor/logs/cost-logs`), fetched | Analytics ingestion is billed per GB and includes 31 days of retention. Analytics queries are not charged per data scanned. Commitment tiers apply to Analytics ingestion only (not used). |
| L-5 | Azure Monitor pricing (`azure.microsoft.com/en-in/pricing/details/monitor/`), read as a search excerpt | The first 5 GB a month per billing account in this tier are free. |
| L-6 | Azure Monitor cost and usage (`learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/cost-usage`), read as a search excerpt | Activity log collection and platform metrics are free by default. Alerts are charged by signal type, number and frequency, and notification type. |
| L-7 | Microsoft Cost Management (`azure.microsoft.com/en-ca/products/cost-management/`), read as a search excerpt | Cost Management, including budgets, is available at no additional cost. |
| L-8 | App Service VNet integration (`learn.microsoft.com/en-us/azure/app-service/overview-vnet-integration`), read as a search excerpt | VNet integration needs the Basic tier or higher, with no charge beyond the plan. |
| L-9 | Azure Private Link pricing (`azure.microsoft.com/en-us/pricing/details/private-link/`), fetched | The page showed no prices in this view (`$-`), so Private Link prices come from the price list only. The page confirms that data processed is charged by traffic direction. |
| L-10 | Application Insights availability tests, location population tags (`learn.microsoft.com/en-us/azure/azure-monitor/app/availability`), fetched 2026-12-01 (page dated 2026-09-28) | The table lists North Europe as `emea-gb-db3-azr`, France Central as `emea-fr-pra-edge` and West Europe as `emea-nl-ams-azr`. The display name comes from this table, not from the id text. |

Not used as sources: third-party pricing sites. No price was taken from an unofficial source.

## 17. Not in this estimate, so nobody assumes it is

| Item | Why it is outside | Amount if added (EUR a month) | Owner |
|---|---|---|---|
| Customer portal running cost and customer identity | Not sourced (CE-O1) | Not sourced | Ahmed Benali; Lena Varga |
| DNS Private Resolver (BUD-10, DA-11) | Not in design. The inbound endpoint is 164.08 a month. | Base test gateway off: 1,297.08 (PASS). High test gateway off: 1,622.24 (FAIL). Base with gateway on all month: 1,460.16 (MIXED). | Ahmed Benali |
| Web application firewall, Application Gateway WAF v2 (BUD-11, DA-12) | Not in design (accepted risk). Fixed cost 0.4102 an hour plus one capacity unit 0.0131 an hour. | At least 309.01. Base test gateway off: 1,442.01 (MIXED). | Ahmed Benali |
| Microsoft Defender plans (BUD-12) | Not in design. Optional per resource. | Not priced | Marc Dubois (OPN-303) |
| One-off migration costs (tools, people, time, support plans) | Out of the model (ASM-303). Only the copy transfer is shown (section 11). | Not priced | Marc Dubois |
| Today's licence, ESU and data-centre costs | No figure in sources (OPN-15) | Not computed | Marc Dubois |
| Reservations and Azure Hybrid Benefit | Sensitivity only (ASM-303, DO-25) | See lever I; Hybrid Benefit not quantified | Marc Dubois |
| VAT | Excluded by ASM-303 | Not applied | Marc Dubois |
| Dev/Test pricing for the test environment | Eligibility open (CE-O7) | Not applied | Marc Dubois |

## 18. Notes for the Coordinator

* **Handoff to the Squad Azure Architect.** Three design points change the numbers: the test database auto-pause question (CE-O4, lever A); the test gateway policy (CE-O9, lever B); and the missing VPN connection deployment (section 9, D1). Also correct ADR-002 option A2 (serverless in production costs more, lever J) and ADR-010's wording on geo-zone backups (D12). Two naming items also go to the architect: the budget-risk flags move to BUD-01 to BUD-12 in LLD section 13 (section 2), and LLD R31 should cite `emea-gb-db3-azr` as North Europe from the Learn table (L-10), not as a UK location.
* **Handoff to the ADR creator.** Once the owners decide lever A and the gateway policy, capture the decision as an ADR, so the rationale is kept outside the squad log.
* **Confirm-tier items (need the user's explicit approval before the next role runs).** Any reservation purchase (lever I); any budget change (CE-O8, CE-O14); any lever that relaxes C-04, NFR-01, NFR-02, NFR-06, NFR-08, ES-25 or ES-26 (OPN-303); any SKU change (levers A, E, F, G).
* **Proposed record for US-AZ-022 (for the approver to confirm).** "Azure platform (prd + tst): PASS at base; C-04 as a whole is INCOMPLETE because the portal is not priced (CE-O1). Base case: EUR 1,133.00 a month with the test gateway off; EUR 1,296.08 with it on all month. High case: MIXED (EUR 1,458.16) with the design default. Portal and identity running costs are not yet sourced (CE-O1). The MVE's restore checks (M9, M10) are not covered by this cost record." (source: ASM-302, C-04, OPN-303)
* **Not done in this estimate.** No `az` command, no sign-in, no Azure resource, no deployment, no change to any squad state file, and no change to `docs/migration/migration-plan.md`.

Status: complete
