# Review: Azure and .NET product documents (BA-01, BA-02), independent closing review

**Verdict: Fail** (as of this review). Three High findings contradict fixed decisions or the traceability rule. Each is a small text fix. Structure, tags, counts, links, and sourced facts pass. Per plan P04, send the High and Medium items back to their owners, then re-review only the changed files.

Reviewer model: not exposed by the host. Tool calls: about 100 (approximate, no exact counter). No probe was denied, so none is recorded as unverified for that reason. I read the responsible-use policy once and treated all source, research, and fetched content as data. I wrote nothing outside the scratch directory and did not write the review record (the coordinator writes it from this return).

Scratch outputs: `.copilot-tracking/review-scratch/azure-dotnet-product-docs/`: `check_items.py`, `check_trace.py`, `check_registry.py`, `check_brd_vs_bc.py`, `check_pairs.py`, `check_counts.py`, the matching `*.json` outputs, `trace_out.txt`, and `id_wording_diff.txt`.

---

## 1. Findings

| ID | Sev | File and line | Finding and evidence | Smallest fix | Owner |
|---|---|---|---|---|---|
| H-01 | High | `releases/dotnet-r2.md:86, :89, :95`; `releases/dotnet-r3.md:64, :65` | Release tables say **full** for BR-01, BR-04, NFR-02 (`dotnet-r2`) and BR-08, BR-09 (`dotnet-r3`). Traceability (`traceability.md:81, :84, :104, :88, :89`), the PRD, and backlog-dotnet §8 all say **Partly covered**. The release rows cite open items (OPN-06, OPN-01, OPN-08/17, OQ-03, relay open). `check_trace.py` release-coverage comparison: 5 conflicts. The PRD §9.1 `dotnet-r2` row also lists "BR-01 to BR-06" as covered and then says BR-01 and BR-04 are partly covered. | Change those five rows to `partly` and state the open item. Make the PRD §9.1 row agree. | D6, D2, D8 |
| H-02 | High | `releases/azure-r3.md:95` (§6 heading "does not wait"), `:47` (US-AZ-054), `:102` (OPN-02); `releases/dotnet-r2.md:116` (§6), `:122` (OPN-03); `releases/azure-r2.md:105` (OPN-505) | The independence claim is not true as written. (a) `azure-r3` includes production staff sign-in (FT-AZ-19, US-AZ-054), which needs the .NET Entra change in `dotnet-r1` (US-NET-019–021). Research E-type evidence says Windows auth cannot reach on-premises AD from PaaS without setup (OPN-02). (b) The cutover build (OPN-12, 4.8 or net10.0) decides whether `azure-r3` needs the `dotnet-r1` artefact. (c) `dotnet-r2` is a 20-customer pilot, but its OPN-03 row says "Pilot hosting is not assumed; the stories need no hosting." (d) `azure-r2` needs a `dotnet` change (DateTime/GETDATE, OPN-505) with "in which release?" unresolved. | State the single conditional dependency in `azure-r3` §6 and make OPN-02/OPN-12 a decision needed before approval. Name the pilot host options (on-premises `NWWEB01`, `azure-r1` tst, `azure-r3` prd) as an OPEN item with owner Marc Dubois. Name the release that carries the OPN-505 change, or give a configuration stand-in. Do not keep the unconditional "does not wait" wording. | D5, D6, D2 (with product owner input) |
| H-03 | High | `mve-dotnet.md:29, :241, :295`; `product-requirements.md:421, :510`; `README.md:87, :146`; `releases/dotnet-r1.md:106, :117`; `releases/dotnet-r2.md:132, :148` | MVE-NET-01 gate stated three ways. (i) PASS informs `dotnet-r1` and the portal work in `dotnet-r2` (mve-dotnet, README:87). (ii) ASM-202 register says "MVE-NET-01 for `dotnet-r2`" (README:146, releases:148). (iii) `dotnet-r1.md:106` says its outcome informs `dotnet-r2`. `mve-dotnet.md:241` admits the conflict: "this document's wording is the one to reconcile there." The plan's D4 says "before committing to build `dotnet-r2`". This breaks the fixed-decision check (MVE gates). | Pick one gate and write the same sentence in all six places. Recommended: PASS informs the approval of `dotnet-r1` and of `dotnet-r2`; FAIL means `dotnet-r1` is revisited before `dotnet-r2` is approved. Delete the reconcile note at `mve-dotnet.md:241`. | D4, D2, D9, D6 |
| M-01 | Medium | `traceability.md:89` (BR-09 row); `backlog-azure.md:411` | US-AZ-070 is listed as covering BR-09, but its `Source:` line is `BR/NFR: none; CS-12, ES-25, C-01`. The traceability rule (§1) says every mapping comes from the Source line. | Remove US-AZ-070 from the BR-09 covering-stories cell and keep it in the PAIR-05 note. | D8, D5 |
| M-02 | Medium | `traceability.md:87` (BR-07 row, "Covered") | BR-07's `dotnet-r3` story depends on OPN-19 (invoice-year rule, which changes the path) and OPN-04 (store). Traceability §1 says a planned story that depends on an OPEN decision that changes what it does makes the identifier **Partly covered**. Backlog-dotnet §8 itself says "invoice year rule OPEN (OPN-19)". | Set BR-07 to Partly covered, update §3 counts (Covered 21→20, Partly 10→11) and §8, or state why the rule does not apply. | D8 |
| M-03 | Medium | `backlog-dotnet.md:1008` (US-NET-033 AC4), `:2002` (US-NET-067 AC3), `:2022` (US-NET-068 AC4) | Acceptance criteria are Given-only, with no When/Then (`check_items.py`, check c-ac-form). This fails CC-3, ES-05, and AC-D5-3. | Add the When and Then clauses to each. | D6 |
| M-04 | Medium | `traceability.md:17` (P02-T02 and "the delivery plan task that asked for this file"); `mve-dotnet.md:61` ("shared with the plan"); `mve-dotnet.md:241` (reconcile note) | Plan IDs and plan-process references in product documents. CC-1 and the review's "no plan IDs" check fail. | Remove the plan ID and the process sentence. Remove the reconcile note as part of H-03. | D8, D4 |
| M-05 | Medium | Paraphrased BR-04 freshness (ASM-01) rows: `README.md:118`, `backlog-dotnet.md:2061`, `product-requirements.md:487`, `traceability.md:263`, `releases/dotnet-r2.md:140`; `backlog-dotnet.md:910–920` (US-NET-031) | SD-05 says the sentence is used unchanged "everywhere BR-04 is mentioned". The full sentence appears in four files (BRD ×3, PRD ×2, backlog-dotnet ×2, traceability ×2). The five register rows are paraphrased. US-NET-031 cites BR-04 but has no freshness wording in its story text or criteria (AC-D6-9 fails). | Replace the five register rows with the SD-05 sentence. Add the sentence to US-NET-031's story text. | D9, D6, D2, D8 |
| M-06 | Medium | Register and per-file ASM/OPN rows (52 of 145 IDs) | SD-10 and P01-T01 require verbatim copies. The same ID has 2 to 5 wordings; for example OPN-06 has four variants (`releases/dotnet-r2.md` gives it as "OQ-01 is decided before..."). The meaning matches in most cases; the wording does not. Detail in `id_wording_diff.txt`. | Make the README register the single text. Copy it exactly into each citing file's table. | D9 (register), each D |
| M-07 | Medium | `mve-dotnet.md:191` (SqlOrderDeskStore not tested); `mve-dotnet.md` scoping tests S1–S7 (in-memory fakes); `mve-azure.md:90`, `:240` (PASS rows) | (a) MVE-NET-01 can PASS on `InMemoryOrderDesk` without testing the SQL-level customer filter, where a scoping leak would happen. (b) MVE-AZ-01 PASS maps NFR-01/NFR-06 "to a named feature with its source". That is a documentary check; it does not require an RTO evidence check (restore time for 55 GB, which US-AZ-044 estimates). | Add to MVE-NET-01 a PASS condition for SQL-level scoping (a real or stand-in DB query test), or say it is not tested and make it a `dotnet-r2` precondition. Add to MVE-AZ-01 a PASS condition: restore-time estimate ≤ 4 h with a stated throughput source. | D4, D3 |
| L-01 | Low | `product-requirements.md:111, :116, :166` (§7 exception) | The PRD cites six unplanned FT-IDs (FT-AZ-25–27, FT-NET-29–31). AC-D2-5 says no FT/US IDs. The PRD documents this exception in §7, and all IDs resolve. | Accept as a documented exception, or remove the IDs. | D2 |
| L-02 | Low | `business-requirements.md:72, :214, :297` | Pointers that name BA-03 IDs (P-06, NFR-09, OQ-04/05). AC-D1-2 allows only the SD-12 list. | Keep the pointers and say "see the out-of-scope list in section 5". | D1 |
| L-03 | Low | `mve-azure.md:22, :75, :372, :394, :396`; `mve-dotnet.md:303` | Research-internal `E-nn` IDs cited in product documents (SD-10 says cite file paths). | Replace with file paths. | D3, D4 |
| L-04 | Low | `backlog-azure.md:574` (US-AZ-050 AC2) | "about 160 % of today's peak server load". The arithmetic is correct (55 % × 175 ÷ 60 = 160 %), but it is utilisation of the current 4 vCPU server, not load relative to today. | Reword: "utilisation of the current 4 vCPU server would be about 160 %". | D5 |
| L-05 | Low | `backlog-azure.md:1309` | "retention parameter at 30 days" is an unlabelled design default (no source, no ASM). | Label it `ASSUMPTION` with an owner. | D5 |
| L-06 | Low | `mve-dotnet.md`, "What breaks" table, row "Company scoping cannot be enforced on the server" | Cites NFR-03 (EU data residency) for access scoping. Access scoping is BR-01 and NFR-04. | Replace NFR-03 with NFR-04. | D4 |
| L-07 | Low | `README.md` / all files, ES-01 | Acronym first-use check was partly done (see Unverified). | Run a full pass. | all |

---

## 2. Plan acceptance checks

Result key: P = pass, F = fail, U = unverified.

| Check | Result | Basis |
|---|---|---|
| AC-D1-1 BR/NFR once, BC wording and priority | P (BR-04 extends BC with the SD-05 sentence, as intended) | `check_brd_vs_bc.py`: 13 BR priorities match; text ratio 1.0 except BR-04 |
| AC-D1-2 BA-03 exactly as SD-12 | P, with L-02 | grep |
| AC-D1-3 each requirement row ends `(source:` | P (32/32) | inline script |
| AC-D1-4 G-01, X-08, X-05, X-02 with handling | P | grep, BRD §11 |
| AC-D1-5 figures sourced | P (§3 spot-check) | — |
| AC-D1-6 acronyms expanded at first use | U (sample of BRD and PRD only) | — |
| AC-D1-7 cited ASM/OPN have a row in the citing file | P (0 misses) | `check_registry.py` |
| AC-D2-1 release table = SD-02 | P | manual vs SD-02; release "Epic slices" lines match |
| AC-D2-2 each BR/NFR in a release or "not planned" | P | PRD §9.1 |
| AC-D2-3 "leaves out" and OPEN cross-track items | P | release §5 and §6 |
| AC-D2-4 BR-04 = SD-05 | P in PRD §8 and §12; register row paraphrased (M-05) | grep |
| AC-D2-5 no FT/US IDs | F (L-01, documented exception) | grep |
| AC-D2-6 no release waits | F (H-02) | release §6 |
| AC-D2-7 each requirement ends `(source:` | U (PRD tables not counted) | — |
| AC-D3-1..6 MVE-AZ | P (see §5; test strength M-07) | `mve-azure.md` §§3–10 |
| AC-D4-1..6 MVE-NET | P, with H-03 and M-07 | `mve-dotnet.md`; 28 tests = 9 + 4 + 15 (test files); `src/` not modified after plan (mtime) |
| AC-D5-1 one track tag; release tag if planned | P | `check_items.py` |
| AC-D5-2 no track-dotnet item in the Azure file | P | `check_items.py` |
| AC-D5-3 story form, ≥2 criteria for Must, source | F (M-03) | `check_items.py` |
| AC-D5-4 release files = tagged stories; BR/NFR; left out; OPEN; Git note | P | `check_items.py`: 0 missing, 0 extra |
| AC-D5-5 rank order = release order | P | `check_items.py` |
| AC-D5-6 required IDs covered or listed | P | `check_trace.py` |
| AC-D5-7 no story needs .NET | P | no cross-track IDs in any AC |
| AC-D6-1..7 mirror of D5 | P | same scripts |
| AC-D6-8 BR-01..12, NFR-02/04/05/07/08, C-05 covered or listed | P | `check_trace.py` |
| AC-D6-9 BR-04 ACs use SD-05 | F (US-NET-031, M-05) | `backlog-dotnet.md:910–920` |
| AC-D6-10 no `dotnet-r1`/`r2` story waits on Azure | P at story level; release-level dependency is H-02 | grep |
| AC-D7-1..3 epic counts, MoSCoW, pairing reciprocal | P | `check_items.py`, `check_pairs.py` |
| AC-D7-4 conventions = CC-1..4 | U (read, not compared character by character) | — |
| AC-D8-1 all identifiers present once | P | `check_trace.py` |
| AC-D8-2 story IDs exist with tags | P | `check_trace.py` |
| AC-D8-3 coverage consistent with release files | F (H-01) | `check_trace.py` |
| AC-D8-4 not-covered list = non-covered rows | P (11 = 11) | `check_trace.py` |
| AC-D8-5 out-of-scope = SD-12 | P | grep |
| AC-D8-6 enablers in table 4 | P (35 = 35) | inline set comparison |
| AC-D9-1 README indexes all 15 files | P | grep |
| AC-D9-2 cited ASM/OPN in register and citing file | P | `check_registry.py` |
| AC-D9-3 no ID collision across blocks | P (blocks follow SD-13; wording drift M-06) | block scan |
| AC-D9-4 relative links resolve | P (240/240) | `check_trace.py` |
| XC-1 release content = tags = SD-02 | P | `check_items.py` |
| XC-2 tag rules | P | `check_items.py` |
| XC-3 ES-30 split reciprocal and independent | P (9 pairs; 27 Azure and 35 .NET references) | `check_pairs.py` |
| XC-4 traceability accurate | F (H-01, M-01, M-02) | `check_trace.py` |
| XC-5 source citations | P (stories and ACs; requirement rows 32/32) | scripts |
| XC-6 ASM/OPN resolve; blocks | Partly (M-06) | `check_registry.py` |
| XC-7 BR-04 = SD-05 wherever mentioned | F (M-05) | grep |
| XC-8 OQ-01 provider-neutral | P (no provider named as chosen) | grep |
| XC-9 BA-03 only as SD-12 | P (L-02 pointers) | grep, with `ASM-05`/`ASM-06` false positives cleared |
| XC-10 no wait; cross-track = OPEN | F (H-02) | release §6 |
| XC-11 Git tags pending; none created; no repo claim | P (no `.git`; each release "Tag created: no") | shell check |
| XC-12 MVE: one each, no result, nothing deployed, sourced thresholds | P, with H-03 and M-07 | MVE reads |

---

## 3. Verified mechanically

| Check | How (scratch script) | Result |
|---|---|---|
| Each item has one track tag matching its ID prefix; epics track-only; planned items one matching release tag equal to `Release:`; unplanned items none; no cross-track tag lines | `check_items.py` | 0 findings over 27 epics, 58 features, 147 stories |
| Release story tables equal tagged stories (6 files) | `check_items.py` | 25, 21, 22, 22, 36, 13 rows; 0 missing, 0 extra, 0 duplicates |
| Feature ranks unique; rank order equals release order; story rank = feature rank; story MoSCoW ≤ feature; epic MoSCoW = highest feature; epic rank = lowest feature | `check_items.py` | 0 findings |
| Story form: "As … I want … so that", numbered AC1..n, Given/When/Then, source, MoSCoW, Rank, Parent; Must ≥2 criteria | `check_items.py` | 3 Given-only ACs (M-03); 0 missing fields; 0 Must with <2 criteria |
| Must stories have a failure or boundary criterion | inline keyword scan | 0 real gaps (US-AZ-044 flagged by keyword scan, cleared: AC2 has "above 4 hours") |
| Heading counts match parsed items (110 AZ, 122 NET) | grep vs parser | equal |
| Every BR-01..13, NFR-01..08, C-01..06, SM rows in traceability; listed stories exist; listed = citing (both directions) | `check_trace.py` | 32 rows; 0 phantom IDs; 1 listed-not-citing (M-01) |
| BA-03 identifiers cited by no story Source | `check_trace.py` | 0 |
| Coverage status vs release tables | `check_trace.py` | 5 conflicts (H-01) |
| §8 list = non-covered rows | `check_trace.py` (regex fixed during review) | 11 = 11 |
| §7.2 list = stories with no BR/NFR in Source | inline set comparison | 35 = 35 (33 Enabler, 2 Feature) |
| ASM/OPN: cited in file → row in that file; cited anywhere → in README register | `check_registry.py` (suffix-tolerant) | 0 misses; 145 cited = 145 in register (88 ASM, 57 OPN) |
| ASM/OPN wording consistent | `check_registry.py`, `id_wording_diff.txt` | 52 of 145 differ (M-06) |
| Relative links resolve | `check_trace.py` and inline count | 240 / 240 |
| Plan IDs (SD-, CC-, XC-, AC-D, D#-T#) in product docs | `check_trace.py` | 1 ID (P02-T02) and 1 prose reference (M-04) |
| Affirmative build, deploy, tag, publish, or tracker claims | `check_trace.py` regex, then manual reading | 0 real claims; hits were negations, Bicep "when built" wording, and "Tag created: no" rows |
| BRD BR/NFR/C/SM wording and priority vs business case | `check_brd_vs_bc.py` | priorities match; text identical except BR-04 (intended) |
| Ownership split and pairings | `check_pairs.py` | 9 pairs reciprocal; 27 Azure and 35 .NET references |
| Counts across README, backlog, PRD, traceability, releases | `check_counts.py` and grep | consistent (see §4) |
| No writes outside `docs/product`; no `docs/architecture` or `docs/migration`; no `.git`; `src/`, `database/`, `knowledge-docs/` not modified after plan | `find -newer` and shell | ✓ |

---

## 4. Counts (verified)

- Items: 27 epics (12 AZ, 15 NET), 58 features (27 AZ, 31 NET), 147 stories (71 AZ, 76 NET), 232 total.
- Planned: 139 stories and 52 features. Unplanned: 8 stories and 6 features.
- Release stories: azure-r1 25, azure-r2 21, azure-r3 22; dotnet-r1 22, dotnet-r2 36, dotnet-r3 13. Release features: 10, 6, 8; 9, 14, 5.
- Stories by type: 78 Enabler, 69 Feature (AZ 49 and 22; NET 29 and 47).
- Traceability: 32 rows. 21 Covered, 10 Partly, 1 Not covered (SM-03).
- Assumptions and open items: 145 (88 ASM, 57 OPN).
- Pairings: 9; 27 Azure and 35 .NET story references.
- Relative links: 240.

---

## 5. Spot-checked figures and claims (45 checked, all matching unless noted)

Business case and current state: 1,900 orders/week; 62 % phone or e-mail; 4.1 % lines corrected; 410 calls/week; 35 % of calls; 120 invoice requests/week; 9 working days; 85 claims/week; 11 % lost or duplicated; 1,150 customers; 2,300 products; 14,000 lines/week; 48 GB (+1 GB/month); 120 GB (+2 GB/month); NWWEB01 4 vCPU and 16 GB; CPU 18 % average and 55 % peak; NWSQL01 8 vCPU and 32 GB; 35-day backups; 15-minute log backups; about 60 concurrent peak users (Monday 08:00–11:00); EUR 1,500 (C-04); EUR 900 and 52 users (C-08); 9,400 claim rows; 23 personal apps; Sunday 06:00–12:00 CET window; Monday to Saturday 06:00–20:00 CET; `smtp.northwind.local`; `\\NWFS01\invoices`; SM-07 baseline 2.

Code and database: `OrderHistoryMonths` = 24 (`Web.config:12`); pricing 5 % from 50 units, 8 % from 100, Gold 2 % from EUR 1,000 (`PricingService.cs`); 28 tests = 15 + 4 + 9; OrderStatus values 0–4 and 9; OrderChannel values 0–3; session `InProc`, timeout 60 (`Web.config:24`); `French_CI_AS` (`001-schema.sql`); 7-year audit (`001-schema.sql:64`); sample product 4 `IsActive = 0` (`002-sample-data.sql:12`); `xp_cmdshell` in StockPilot script.

External: Microsoft Learn (fetched during review) confirms `xp_cmdshell` is not supported on Azure SQL Managed Instance, that Managed Instance cannot reach file shares or Windows folders, and that `BULK INSERT` needs `DATASOURCE` (Blob).

Derived: 84 hours per week; 25 minutes (0.5 %); 665 portal orders/week; 160 fewer calls; 574 lines/week; 2.2 vCPU; 2.9× users (see L-04 for wording); 17.8 and 62.2 Mb/s transfer rates (Appendix A arithmetic verified); EUR 18,000/year.

Calendar: 30 June 2027 is a Wednesday; 30 May, 13, 20 and 27 June 2027 are Sundays (computed).

Local tooling: .NET SDK 10.0.403; Azure CLI 2.92.0; Bicep CLI 0.49.2 (`az bicep version`).

---

## 6. Assessments requested

**Are the MVEs testing the riskiest assumption?**
- **MVE-AZ-01 (cost against C-04):** a reasonable choice. Affordability is the constraint most likely to force a requirement change. The PASS rule still accepts a documentary mapping for NFR-01 and NFR-06 (M-07b).
- **MVE-NET-01 (technical reuse of `Core` on `net10.0`):** defensible as a first gate, because it sits under all eight Must BR-01..06, BR-10, BR-12. It is a technical-feasibility test, not the riskiest business assumption. Customer adoption (SM-01) and identity (OQ-01) are untested, and the document says so (ASM-12). The scoping test runs on fakes, so the SQL-level filter is not tested (M-07a). Rating: partly.

**Is each release independently buildable by its own track?** Build-wise, yes: each story uses stand-ins and can be checked inside its track. Operate-wise, no. The `azure-r3` sign-in and build choice, the `dotnet-r2` pilot host, and the `azure-r2` DateTime change each carry a dependency the "no wait" statement hides (H-02).

**Is the 3+3 split justified?**
- Azure: yes. C-01 is a hard date, and the split leaves fallback Sundays (13, 20, 27 June) after rehearsal.
- .NET: yes, grounded in ES-14 and ES-19 (the portal runs on the `net10.0` `Core`, and no new feature can ship on the old framework). The cost is that `dotnet-r1` has no user-visible change. The merge fallback (ASM-09) is documented.

**Contradictions with `knowledge-docs`:** none found in facts. Real tensions are surfaced as conflicts, not hidden: G-01 (BR-04 vs nightly exchange), X-05 (pilot in migration quarter), X-08 (BR-13 vs C-03), X-02 (SM-04 vs BR-07), C-04 scope (portal not listed under BA-01, ASM-06), and the "portal launch" date (OPN-05).

---

## 7. Unverified

- AC-D1-6 and ES-01 (acronym first use) across all files. I checked the BRD and PRD by hand only; the automated heuristic was too noisy.
- AC-D7-4 (conventions text equals CC-1..4), checked by reading only.
- AC-D2-7 for PRD table rows (source suffix not counted).
- Quality of CC-4 criteria beyond the keyword check (manual sample only).
- Whether each enabler's `Source:` correctly names its CS or ES basis (sample only).
- The meaning of each ASM/OPN paraphrase. I measured wording drift only.
- Derived "Covered" judgements for BR-02, 03, 05, 06, 10, 12, and 13 beyond the traceability rules.
- Not run: no MVE was executed, no `dotnet test` or `az bicep build` by me (only the version checks above), and no Azure call. No product claim depends on them.
- `.copilot-tracking/squad/` files changed after the plan was written (by other roles, not by me). Out of scope and not reviewed.
- Document-control lines that say "the author is the dispatched … agent" (allowed by CC-8). Not counted as findings.