# Execution ledger: Azure DevOps publish, batch B0 (pilot)

* Tracker: ado. Organization `waelconsulting`, project `northwind-workshop`.
* handoff_file (deviation: no `handoff.md`; the hash-bound preview file set is the approved plan): `.copilot-tracking/plans/2026-11-29/azure-devops-publish-preview-items.json`, sha256 `62e5839537569b9e0e176d8cd9769aa324802f611aece8b71916979dd04fea2f` (approved prefix `62e583953756`).
* Plan phase: P04 in `azure-devops-publish-plan.md`. Scope: B0 only. Stopped after B0; B1 to B8 not started.
* Tool path: Path B (`wit_work_item_write` `create` for the Epic; `add_child` for Feature and Story; `update` for tags and acceptance criteria). Reason: `wit_work_item_link_write` `link` documents only `related` and `hyperlink`, so a parent link was not attempted (a wrong type could create a forbidden Related link).
* Defaults: area path `northwind-workshop`, iteration not set, state New, Markdown.

## Pre-flight

* [x] items.json sha256 starts with `62e583953756`
* [x] project `northwind-workshop` present (WellFormed)
* [x] WIQL over project: 0 items before the first write
* [x] Types Epic, Feature, User Story present
* [x] Six document fingerprints equal to the summary section 12
* [x] Sanitization guard: no `.copilot-tracking/` path, no planner WI ID, no `{{TEMP-N}}` in the B0 fields; `Backlog source: docs/product/...` and backlog IDs kept as approved

## Items and ID map

* [x] EP-AZ-01 -> 112 (Epic) https://dev.azure.com/waelconsulting/northwind-workshop/_workitems/edit/112
* [x] FT-AZ-01 -> 113 (Feature, parent 112) https://dev.azure.com/waelconsulting/northwind-workshop/_workitems/edit/113
* [x] US-AZ-001 -> 114 (User Story, parent 113) https://dev.azure.com/waelconsulting/northwind-workshop/_workitems/edit/114
* [x] L-01 hyperlink BRD on 112: https://github.com/waelkdouh/northwind-workshop/blob/main/docs/product/business-requirements.md

## Remaining

* [ ] B1 to B8 (229 items, 61 links): NOT STARTED. Needs a user "proceed" (G3).

## Read-back

* Titles, descriptions, area path, state New, parent chain 112 > 113 > 114: pass.
* Tags: set equal to the preview. ADO stores tags sorted: Feature and Story read back as `azure-r1; nw-workshop; track-azure`.
* Acceptance criteria populated on 114 only, Markdown format: pass.
* Difference: Priority = 2 and Value Area = Business were set by process defaults on all three items, not by this run. Not changed (no ad hoc fix). IterationPath reads `northwind-workshop` (project root default).
* WIQL after writes: exactly 112, 113, 114.


# Batch B1 (26 Epics + 58 document hyperlinks)

* Dispatch scope: B1 only; stop after B1. Approval: user proceed for B1..B8, Priority/Value Area left to process defaults. Path B (`wit_work_item_write` create; `wit_work_item_link_write` link hyperlink).
* Pre-flight: [x] items.json sha256 starts 62e583953756; [x] WIQL returned exactly 112, 113, 114; [x] six document fingerprints unchanged.

## B1 v2 resume (dispatch: probe on 122, then rest of B1 only)

* Approved payload: `.copilot-tracking/plans/2026-11-29/azure-devops-publish-preview-items-v2.json`, sha256 `c08ea70a483d15626557a0f712f7c4017790c3ccf50b0455bd4d883be700ade7` (approved by the user's answer "escape"). Supersedes v1 for the 22 affected items.
* Pre-flight: [x] v2 sha256 recomputed = c08ea70a...ade7; [x] WIQL = exactly 112..122 (11 items, no duplicates); [x] ledger resumed; [x] item 122 as expected (rev 1, `orders_.csv` stripped form, state New, no parent).
* Probe on 122 (v2 notes section 5): one `update` (Test /rev 1 + Replace System.Description, Markdown) -> rev 2. Read back: A PASS (`orders_&lt;yyyymmdd&gt;.csv` stored verbatim, not decoded, not double-encoded); B PASS (whole description equals v2 text); C PASS (title, tags `nw-workshop; track-azure`, state New, area path, Priority 2, Value Area Business unchanged; exactly one new revision, rev 2); D not exposed (the tool returns raw Markdown, no rendered view). Result: PASS.
* [x] EP-AZ-05 -> 122 description corrected to v2 text (rev 2)

## B1 Epics

* [x] EP-AZ-02 -> 115 wk-EP-AZ-02 — Hybrid connectivity to Lyon and Antwerp
* [x] EP-AZ-03 -> 116 wk-EP-AZ-03 — Application hosting
* [x] EP-AZ-07 -> 117 wk-EP-AZ-07 — Identity, secrets and access
* [x] EP-AZ-08 -> 118 wk-EP-AZ-08 — Observability and operations
* [x] EP-AZ-10 -> 119 wk-EP-AZ-10 — Cost control
* [x] EP-AZ-11 -> 120 wk-EP-AZ-11 — Deployment pipeline (design)
* [x] EP-AZ-04 -> 121 wk-EP-AZ-04 — Database migration
* [x] EP-AZ-05 -> 122 (CREATED WITH CONTENT DIFFERENCE: the service stripped the angle-bracket token `<yyyymmdd>` from the description, stored `orders_.csv` instead of `orders_<yyyymmdd>.csv`; STOPPED here, no fix applied, awaiting user decision) wk-EP-AZ-05 — StockPilot exchange in Azure
* [x] EP-AZ-06 -> 123 wk-EP-AZ-06 — Invoice storage and access
* [x] EP-AZ-09 -> 124 wk-EP-AZ-09 — Backup, recovery and disaster recovery
* [x] EP-AZ-12 -> 125 wk-EP-AZ-12 — Cutover and decommission
* [x] EP-NET-01 -> 126 wk-EP-NET-01 — Modernise Order Desk to .NET 10
* [x] EP-NET-05 -> 127 wk-EP-NET-05 — Tests and CI build
* [x] EP-NET-02 -> 128 wk-EP-NET-02 — Configuration and secrets
* [x] EP-NET-03 -> 129 wk-EP-NET-03 — Logging (read-back: `ILogger&lt;T&gt;` stored verbatim)
* [x] EP-NET-04 -> 130 (CREATED WITH CONTENT DIFFERENCE: the service stored the two literal double quotes in `Session["DraftOrder"]` as `Session[&quot;DraftOrder&quot;]`, confirmed by a separate read-back; STOPPED here, nothing edited, awaiting user decision) wk-EP-NET-04 — Draft-order state
* [x] EP-NET-06 -> 131 wk-EP-NET-06 — Staff sign-in with Entra ID
* [x] EP-NET-07 -> 132 wk-EP-NET-07 — Customer identity and company scoping
* [x] EP-NET-08 -> 133 wk-EP-NET-08 — Orders: list, detail and status
* [x] EP-NET-09 -> 134 wk-EP-NET-09 — Reorder and submit
* [x] EP-NET-14 -> 135 wk-EP-NET-14 — Audit and measures
* [x] EP-NET-12 -> 136 wk-EP-NET-12 — Language and accessibility
* [x] EP-NET-15 -> 137 wk-EP-NET-15 — Performance proof
* [x] EP-NET-10 -> 138 wk-EP-NET-10 — Invoices
* [x] EP-NET-11 -> 139 wk-EP-NET-11 — Customer administration
* [x] EP-NET-13 -> 140 wk-EP-NET-13 — Shipped e-mail

## B1 hyperlinks (58)

* [x] L-02 PRD on EP-AZ-01 (applied -> 112)
* [x] L-03 BRD on EP-AZ-02 (applied -> 115)
* [x] L-04 PRD on EP-AZ-02 (applied -> 115)
* [x] L-05 BRD on EP-AZ-03 (applied -> 116)
* [x] L-06 PRD on EP-AZ-03 (applied -> 116)
* [x] L-07 BRD on EP-AZ-07 (applied -> 117)
* [x] L-08 PRD on EP-AZ-07 (applied -> 117)
* [x] L-09 BRD on EP-AZ-08 (applied -> 118)
* [x] L-10 PRD on EP-AZ-08 (applied -> 118)
* [x] L-11 BRD on EP-AZ-10 (applied -> 119)
* [x] L-12 PRD on EP-AZ-10 (applied -> 119)
* [x] L-13 MVE-AZ-01 on EP-AZ-10 (applied -> 119)
* [x] L-14 BRD on EP-AZ-11 (applied -> 120)
* [x] L-15 PRD on EP-AZ-11 (applied -> 120)
* [x] L-16 MVE-AZ-01 on EP-AZ-11 (applied -> 120)
* [x] L-17 BRD on EP-AZ-04 (applied -> 121)
* [x] L-18 PRD on EP-AZ-04 (applied -> 121)
* [x] L-19 BRD on EP-AZ-05 (applied -> 122)
* [x] L-20 PRD on EP-AZ-05 (applied -> 122)
* [x] L-21 BRD on EP-AZ-06 (applied -> 123)
* [x] L-22 PRD on EP-AZ-06 (applied -> 123)
* [x] L-23 BRD on EP-AZ-09 (applied -> 124)
* [x] L-24 PRD on EP-AZ-09 (applied -> 124)
* [x] L-25 BRD on EP-AZ-12 (applied -> 125)
* [x] L-26 PRD on EP-AZ-12 (applied -> 125)
* [x] L-27 BRD on EP-NET-01 (applied -> 126)
* [x] L-28 PRD on EP-NET-01 (applied -> 126)
* [x] L-29 MVE-NET-01 on EP-NET-01 (applied -> 126)
* [x] L-30 BRD on EP-NET-05 (applied -> 127)
* [x] L-31 PRD on EP-NET-05 (applied -> 127)
* [x] L-32 MVE-NET-01 on EP-NET-05 (applied -> 127)
* [x] L-33 BRD on EP-NET-02 (applied -> 128)
* [x] L-34 PRD on EP-NET-02 (applied -> 128)
* [x] L-35 BRD on EP-NET-03 (applied -> 129)
* [x] L-36 PRD on EP-NET-03 (applied -> 129)
* [x] L-37 BRD on EP-NET-04 (applied -> 130)
* [x] L-38 PRD on EP-NET-04 (applied -> 130)
* [x] L-39 BRD on EP-NET-06 (applied -> 131)
* [x] L-40 PRD on EP-NET-06 (applied -> 131)
* [x] L-41 BRD on EP-NET-07 (applied -> 132)
* [x] L-42 PRD on EP-NET-07 (applied -> 132)
* [x] L-43 MVE-NET-01 on EP-NET-07 (applied -> 132)
* [x] L-44 BRD on EP-NET-08 (applied -> 133)
* [x] L-45 PRD on EP-NET-08 (applied -> 133)
* [x] L-46 BRD on EP-NET-09 (applied -> 134)
* [x] L-47 PRD on EP-NET-09 (applied -> 134)
* [x] L-48 BRD on EP-NET-14 (applied -> 135)
* [x] L-49 PRD on EP-NET-14 (applied -> 135)
* [x] L-50 BRD on EP-NET-12 (applied -> 136)
* [x] L-51 PRD on EP-NET-12 (applied -> 136)
* [x] L-52 BRD on EP-NET-15 (applied -> 137)
* [x] L-53 PRD on EP-NET-15 (applied -> 137)
* [x] L-54 BRD on EP-NET-10 (applied -> 138)
* [x] L-55 PRD on EP-NET-10 (applied -> 138)
* [x] L-56 BRD on EP-NET-11 (applied -> 139)
* [x] L-57 PRD on EP-NET-11 (applied -> 139)
* [x] L-58 BRD on EP-NET-13 (applied -> 140)
* [x] L-59 PRD on EP-NET-13 (applied -> 140)

## B1 batch check (final)

* Pre-flight: [x] v2 sha256 c08ea70a...ade7; [x] WIQL = exactly 112..130 (19 items) before the first write.
* Epics: 26 of 26 B1 epics created (EP-NET-06..13 -> 131..140 in seq order 20..29, this dispatch; the other 16 earlier). Links: 58 of 58 B1 hyperlinks applied (plus the pilot BRD on 112 = 59 hyperlink relations across the 27 epics).
* WIQL tag nw-workshop: 29 items (112..140), as expected.
* Batched read-back (get_batch, Relations) of 112 and 115..140 against v2 payload under the tolerance rule: 0 differences (only tolerated: &quot; on 130, tag order, Priority 2 / Value Area Business / iteration path northwind-workshop). Hyperlink relation URLs per epic equal the documentLinks data exactly, no duplicates; no Related or other link types except the 112 -> 113 hierarchy child link. No duplicate titles.
* Stopped after B1. B2 to B8 not started.


# Batch B2 (azure-r1 features and stories, minus pilot pair; 9 features, 24 stories, 3 hyperlinks)

* Dispatch scope: B2 then B3, stop. Approval: DEC-21 option A, escape (v2 sha256 c08ea70a...ade7), accept (&quot;), process defaults Priority 2 / Value Area Business. Path B (`add_child` then `update` for tags and acceptance criteria).
* Pre-flight: [x] v2 sha256 recomputed = c08ea70a483d15626557a0f712f7c4017790c3ccf50b0455bd4d883be700ade7; [x] WIQL = exactly 112..140 (29 items, no duplicates).

## B2 items and ID map

* [x] US-AZ-002 -> 141 (parent 113 FT-AZ-01; tags and AC set, rev 2)
* [x] FT-AZ-02 -> 142 (Feature, parent 112; tags set)
* [x] US-AZ-003 -> 143 (parent 142 FT-AZ-02; tags and AC set)
* [x] US-AZ-004 -> 144 (parent 142 FT-AZ-02; tags and AC set)
* [x] FT-AZ-03 -> 145 (Feature, parent 112; tags set)
* [x] US-AZ-005 -> 146 (parent 145 FT-AZ-03; tags and AC set)
* [x] US-AZ-006 -> 147 (parent 145 FT-AZ-03; tags and AC set)
* [x] FT-AZ-04 -> 148 (Feature, parent 115 EP-AZ-02; tags set)
* [x] US-AZ-007 -> 149 (parent 148 FT-AZ-04; tags and AC set)
* [x] US-AZ-008 -> 150 (parent 148 FT-AZ-04; tags and AC set)
* [x] US-AZ-009 -> 151 (parent 148 FT-AZ-04; tags and AC set)
* [x] FT-AZ-05 -> 152 (Feature, parent 116 EP-AZ-03; tags set)
* [x] US-AZ-010 -> 153 (parent 152 FT-AZ-05; tags and AC set)
* [x] US-AZ-011 -> 154 (parent 152 FT-AZ-05; tags and AC set)
* [x] US-AZ-012 -> 155 (parent 152 FT-AZ-05; tags and AC set; description stored `&quot;` for the double quotes, tolerated)
* [x] FT-AZ-06 -> 156 (Feature, parent 117 EP-AZ-07; tags set)
* [x] US-AZ-013 -> 157 (parent 156 FT-AZ-06; tags and AC set)
* [x] US-AZ-014 -> 158 (parent 156 FT-AZ-06; tags and AC set; AC has `&lt;server&gt;`; description stored `&quot;`, tolerated)
* [x] US-AZ-015 -> 159 (parent 156 FT-AZ-06; tags and AC set)
* [x] FT-AZ-07 -> 160 (Feature, parent 117 EP-AZ-07; tags set)
* [x] US-AZ-016 -> 161 (parent 160 FT-AZ-07; tags and AC set; description stored `&quot;`, tolerated)
* [x] US-AZ-017 -> 162 (parent 160 FT-AZ-07; tags and AC set)
* [x] FT-AZ-08 -> 163 (Feature, parent 118 EP-AZ-08; tags set)
* [x] US-AZ-018 -> 164 (parent 163 FT-AZ-08; tags and AC set; AC and description `ILogger&lt;T&gt;` expected; description stored `&quot;`, tolerated)
* [x] US-AZ-019 -> 165 (parent 163 FT-AZ-08; tags and AC set)
* [x] US-AZ-020 -> 166 (parent 163 FT-AZ-08; tags and AC set)
* [x] FT-AZ-09 -> 167 (Feature, parent 119 EP-AZ-10; tags set)
* [x] US-AZ-021 -> 168 (parent 167 FT-AZ-09; tags and AC set)
* [x] US-AZ-022 -> 169 (parent 167 FT-AZ-09; tags and AC set)
* [x] US-AZ-023 -> 170 (parent 167 FT-AZ-09; tags and AC set)
* [x] FT-AZ-10 -> 171 (Feature, parent 120 EP-AZ-11; tags set)
* [x] US-AZ-024 -> 172 (parent 171 FT-AZ-10; tags and AC set; description stored `&quot;`, tolerated)
* [x] US-AZ-025 -> 173 (parent 171 FT-AZ-10; tags and AC set)

## B2 hyperlinks (3)

* [x] L-60 MVE-AZ-01 on FT-AZ-09 (applied -> 167)
* [x] L-61 MVE-AZ-01 on US-AZ-021 (applied -> 168)
* [x] L-62 MVE-AZ-01 on US-AZ-022 (applied -> 169)

## B2 batch check (final)

* Pre-flight: [x] v2 sha256 c08ea70a...ade7; [x] WIQL = exactly 112..140 (29 items) before the first write.
* Created: 9 features (142, 145, 148, 152, 156, 160, 163, 167, 171) and 24 stories (141, 143, 144, 146, 147, 149..151, 153..155, 157..159, 161, 162, 164..166, 168..170, 172, 173); 3 of 3 hyperlinks applied (L-60..L-62 on 167, 168, 169).
* WIQL: nw-workshop = 62 (112..173); azure-r1 = 35 (113, 114, 141..173).
* Batched read-back (get_batch fields + Relations, scripted diff against the v2 payload) of all 33 B2 items: 0 differences. Tolerated only: `&quot;` for double quotes, tag order, Priority 2 / Value Area Business, iteration path northwind-workshop. Angle-bracket tokens (US-AZ-003 description, US-AZ-014 acceptance criteria, US-AZ-018 description) read back verbatim as `&lt;` `&gt;`. Parent relation correct for all 33, state New, area path northwind-workshop, acceptance criteria on the 24 stories and none on the 9 features, hyperlink relations exactly 1 each on 167, 168, 169 and none elsewhere, no Related or other link types, no duplicate titles.
* B2 stop: B3 follows in this dispatch.

# Batch B3 (azure-r2 features and stories; 6 features, 21 stories, 0 links)

* Dispatch scope: B3 after B2, stop. Same approval and Path B as B2.
* Pre-flight: [x] v2 sha256 recomputed = c08ea70a483d15626557a0f712f7c4017790c3ccf50b0455bd4d883be700ade7; [x] WIQL nw-workshop = exactly 112..173 (62 items = ledger total after B2).

## B3 items and ID map

* [x] FT-AZ-11 -> 174 (Feature, parent 121 EP-AZ-04; tags set)
* [x] US-AZ-026 -> 175 (parent 174 FT-AZ-11; tags and AC set; AC has `&quot;`, tolerated)
* [x] US-AZ-027 -> 176 (parent 174 FT-AZ-11; tags and AC set)
* [x] US-AZ-028 -> 177 (parent 174 FT-AZ-11; tags and AC set)
* [x] FT-AZ-12 -> 178 (Feature, parent 121 EP-AZ-04; tags set)
* [x] US-AZ-029 -> 179 (parent 178 FT-AZ-12; tags and AC set)
* [x] US-AZ-030 -> 180 (parent 178 FT-AZ-12; tags and AC set)
* [x] US-AZ-031 -> 181 (parent 178 FT-AZ-12; tags and AC set; description stored `&quot;`, tolerated)
* [x] US-AZ-032 -> 182 (parent 178 FT-AZ-12; tags and AC set)
* [x] US-AZ-033 -> 183 (parent 178 FT-AZ-12; tags and AC set)
* [x] FT-AZ-13 -> 184 (Feature, parent 122 EP-AZ-05; tags set)
* [x] US-AZ-034 -> 185 (parent 184 FT-AZ-13; tags and AC set; AC has `&lt;yyyymmdd&gt;`; description stored `&quot;`, tolerated)
* [x] US-AZ-035 -> 186 (parent 184 FT-AZ-13; tags and AC set; AC stored `&quot;`)
* [x] US-AZ-036 -> 187 (parent 184 FT-AZ-13; tags and AC set; description stored `&quot;`, tolerated)
* [x] FT-AZ-14 -> 188 (Feature, parent 122 EP-AZ-05; tags set)
* [x] US-AZ-037 -> 189 (parent 188 FT-AZ-14; tags and AC set)
* [x] US-AZ-038 -> 190 (parent 188 FT-AZ-14; tags and AC set; AC has `&lt;yyyymmdd&gt;`)
* [x] US-AZ-039 -> 191 (parent 188 FT-AZ-14; tags and AC set)
* [x] FT-AZ-15 -> 192 (Feature, parent 123 EP-AZ-06; tags set)
* [x] US-AZ-040 -> 193 (parent 192 FT-AZ-15; tags and AC set; description stored `&quot;`, tolerated)
* [x] US-AZ-041 -> 194 (parent 192 FT-AZ-15; tags and AC set)
* [x] US-AZ-042 -> 195 (parent 192 FT-AZ-15; tags and AC set)
* [x] US-AZ-043 -> 196 (parent 192 FT-AZ-15; tags and AC set)
* [x] FT-AZ-16 -> 197 (Feature, parent 124 EP-AZ-09; tags set)
* [x] US-AZ-044 -> 198 (parent 197 FT-AZ-16; tags and AC set)
* [x] US-AZ-045 -> 199 (parent 197 FT-AZ-16; tags and AC set; AC stored `&quot;`)
* [x] US-AZ-046 -> 200 (parent 197 FT-AZ-16; tags and AC set; description stored `&quot;`, tolerated)

## B3 batch check (final)

* Created: 6 features (174, 178, 184, 188, 192, 197) and 21 stories (175..177, 179..183, 185..187, 189..191, 193..196, 198..200); 0 hyperlinks (none planned for B3).
* WIQL: nw-workshop = 89 (112..200); azure-r2 = 27 (174..200); azure-r1 = 35 (unchanged).
* Batched read-back (get_batch fields + Relations, scripted diff against the v2 payload) of all 27 B3 items: 0 differences. Tolerated only: `&quot;` for double quotes, tag order, Priority 2 / Value Area Business, iteration path northwind-workshop. `&lt;yyyymmdd&gt;` read back verbatim in US-AZ-034 and US-AZ-038 acceptance criteria. Parent relation correct for all 27, state New, area path northwind-workshop, acceptance criteria on the 21 stories and none on the 6 features, no hyperlink and no Related relation on any B3 item, no duplicate titles.
* Stopped after B3. B4 to B8 not started; no Related links, wiki, repo push, attachments or deletes.
* Process note: sibling stories under the same parent were created with one `add_child` call (items array, order preserved) and the parent's tag `update` ran in parallel with the next creation; the ledger line was written right after each item/group update. One initial ledger section header was appended through a shell `printf` before switching to the edit tool.
<!-- B3-DONE -->

# Batch B4 (azure-r3 features and stories; 8 features, 22 stories, 0 links)

* Dispatch scope: B4 then B5, each with its own batch check, then stop. Approval: DEC-21 option A, escape (v2 sha256 c08ea70a...ade7), accept (&quot;), process defaults Priority 2 / Value Area Business. Path B (`add_child`, then `update`/`update_batch` for tags and acceptance criteria).
* Pre-flight: [x] v2 sha256 recomputed = c08ea70a483d15626557a0f712f7c4017790c3ccf50b0455bd4d883be700ade7; [x] WIQL nw-workshop = exactly 112..200 (89 items = ledger total after B3).

## B4 items and ID map

* [x] FT-AZ-17 -> 201 (Feature, parent 115 EP-AZ-02; tags set)
* [x] US-AZ-047 -> 202 (parent 201 FT-AZ-17; tags and AC set)
* [x] US-AZ-048 -> 203 (parent 201 FT-AZ-17; tags and AC set)
* [x] FT-AZ-18 -> 204 (Feature, parent 116 EP-AZ-03; tags set)
* [x] US-AZ-049 -> 205 (parent 204 FT-AZ-18; tags and AC set)
* [x] US-AZ-050 -> 206 (parent 204 FT-AZ-18; tags and AC set; description has `**ASSUMPTION (ASM-518):**` paragraph)
* [x] US-AZ-051 -> 207 (parent 204 FT-AZ-18; tags and AC set)
* [x] FT-AZ-19 -> 208 (Feature, parent 117 EP-AZ-07; tags set)
* [x] US-AZ-052 -> 209 (parent 208 FT-AZ-19; tags and AC set)
* [x] US-AZ-053 -> 210 (parent 208 FT-AZ-19; tags and AC set; description stored `&quot;`, tolerated)
* [x] US-AZ-054 -> 211 (parent 208 FT-AZ-19; tags and AC set)
* [x] FT-AZ-20 -> 212 (Feature, parent 118 EP-AZ-08; tags set)
* [x] US-AZ-055 -> 213 (parent 212 FT-AZ-20; tags and AC set)
* [x] US-AZ-056 -> 214 (parent 212 FT-AZ-20; tags and AC set)
* [x] US-AZ-057 -> 216 (parent 212 FT-AZ-20; tags and AC set; ID 215 went to FT-AZ-21 because two creates ran in parallel)
* [x] FT-AZ-21 -> 215 (Feature, parent 124 EP-AZ-09; tags set)
* [x] US-AZ-058 -> 217 (parent 215 FT-AZ-21; tags and AC set)
* [x] US-AZ-059 -> 218 (parent 215 FT-AZ-21; tags and AC set; AC2 stored `&quot;fail&quot;`, tolerated)
* [x] FT-AZ-22 -> 219 (Feature, parent 119 EP-AZ-10; tags set)
* [x] US-AZ-060 -> 220 (parent 219 FT-AZ-22; tags and AC set)
* [x] FT-AZ-23 -> 221 (Feature, parent 125 EP-AZ-12; tags set)
* [x] FT-AZ-24 -> 222 (Feature, parent 125 EP-AZ-12; tags set)
* [x] US-AZ-061 -> 223 (parent 221 FT-AZ-23; tags and AC set)
* [x] US-AZ-062 -> 224 (parent 221 FT-AZ-23; tags and AC set)
* [x] US-AZ-063 -> 225 (parent 221 FT-AZ-23; tags and AC set; AC1 has `&lt;yyyymmdd&gt;`, AC2 `&quot;`)
* [x] US-AZ-064 -> 226 (parent 221 FT-AZ-23; tags and AC set)
* [x] US-AZ-065 -> 227 (parent 222 FT-AZ-24; tags and AC set)
* [x] US-AZ-066 -> 228 (parent 222 FT-AZ-24; tags and AC set; description has literal backslash path `\\NWFS01\invoices`)
* [x] US-AZ-067 -> 229 (parent 222 FT-AZ-24; tags and AC set)
* [x] US-AZ-068 -> 230 (parent 222 FT-AZ-24; tags and AC set)

## B4 batch check

* Created: 8 features (201, 204, 208, 212, 215, 219, 221, 222) and 22 stories (202, 203, 205..207, 209..211, 213, 214, 216, 217, 218, 220, 223..230 minus none: 223..226 under 221, 227..230 under 222); 0 hyperlinks (none planned for B4).
* WIQL: nw-workshop = 119 (112..230, contiguous; the 195..230 query returned 36 items); azure-r3 = 30 (201..230); azure-r1 and azure-r2 unchanged.
* Scripted read-back (`readback.py B4`, get_batch with Relations, 30 items vs the v2 payload): 0 differences. Tolerated only: `&quot;` for double quotes (US-AZ-053 description, US-AZ-059 AC, US-AZ-063 AC), tag order, Priority 2 / Value Area Business, iteration path northwind-workshop. `&lt;yyyymmdd&gt;` read back verbatim in US-AZ-063 AC; backslash path `\\NWFS01\invoices` in US-AZ-066 description verbatim. Parent relation correct for all 30, state New, area path northwind-workshop, acceptance criteria on the 22 stories and none on the 8 features, no non-hierarchy relation on any B4 item, no duplicate titles.
* Process note: some creates ran in parallel, so IDs interleave (US-AZ-057 -> 216 and FT-AZ-21 -> 215). Mapping above is by title read-back.
<!-- B4-DONE -->

# Batch B5 (dotnet-r1 features and stories; 9 features, 22 stories, 0 links)

* Dispatch scope: B5 after B4, then stop. Same approval and Path B as B4.
* Pre-flight: [x] v2 sha256 recomputed = c08ea70a483d15626557a0f712f7c4017790c3ccf50b0455bd4d883be700ade7; [x] WIQL nw-workshop = exactly 112..230 (119 items = ledger total after B4).
* Title note: FT-NET-06 and US-NET-013 titles contain `ILogger<T>` (unescaped in the payload); each is read back right after creation.

## B5 items and ID map

* [x] FT-NET-01 -> 233 (Feature, parent 126 EP-NET-01; tags set)
* [x] US-NET-001 -> 235 (parent 233 FT-NET-01; tags and AC set; AC1 has `&lt;Compile Include&gt;` and `&lt;TargetFramework&gt;` entities)
* [x] US-NET-002 -> 239 (parent 233 FT-NET-01; tags and AC set)
* [x] FT-NET-02 -> 231 (Feature, parent 127 EP-NET-05; tags set)
* [x] US-NET-003 -> 236 (parent 231 FT-NET-02; tags and AC set; AC has literal backslash paths `$(VsInstallRoot)\Common7\IDE\PublicAssemblies` and `D:\`)
* [x] US-NET-004 -> 240 (parent 231 FT-NET-02; tags and AC set)
* [x] FT-NET-03 -> 232 (Feature, parent 127 EP-NET-05; tags set)
* [x] US-NET-005 -> 234 (parent 232 FT-NET-03; tags and AC set; description stored `&quot;`, tolerated)
* [x] US-NET-006 -> 238 (parent 232 FT-NET-03; tags and AC set; AC1 has `&lt;folder&gt;`)
* [x] FT-NET-04 -> 237 (Feature, parent 126 EP-NET-01; tags set)
* [x] US-NET-007 -> 242 (parent 237 FT-NET-04; tags and AC set)
* [x] US-NET-008 -> 243 (parent 237 FT-NET-04; tags and AC set; AC1 has `&lt;number&gt;` and `&quot;`)
* [x] US-NET-009 -> 244 (parent 237 FT-NET-04; tags and AC set; AC2 has `&lt;deny users=&quot;?&quot;/&gt;`)
* [x] FT-NET-06 -> 241 (Feature, parent 129 EP-NET-03; tags set; title read back immediately with `ILogger<T>` intact)
* [x] US-NET-013 -> 245 (parent 241 FT-NET-06; tags and AC set; title read back with `ILogger<T>` intact; description has `ILogger&lt;T&gt;`)
* [x] US-NET-014 -> 247 (parent 241 FT-NET-06; tags and AC set)
* [x] US-NET-015 -> 249 (parent 241 FT-NET-06; tags and AC set)
* [x] FT-NET-05 -> 246 (Feature, parent 128 EP-NET-02; tags set)
* [x] FT-NET-07 -> 248 (Feature, parent 130 EP-NET-04; tags set)
* [x] US-NET-010 -> 250 (parent 246 FT-NET-05; tags and AC set; description and AC3 stored `&quot;`, tolerated)
* [x] US-NET-011 -> 251 (parent 246 FT-NET-05; tags and AC set)
* [x] US-NET-012 -> 252 (parent 246 FT-NET-05; tags and AC set)
* [x] US-NET-016 -> 255 (parent 248 FT-NET-07; tags and AC set; description stored `&quot;`, tolerated)
* [x] US-NET-017 -> 256 (parent 248 FT-NET-07; tags and AC set; description stored `Session[&quot;DraftOrder&quot;]`, AC5 `&quot;`, tolerated)
* [x] US-NET-018 -> 257 (parent 248 FT-NET-07; tags and AC set)
* [x] FT-NET-08 -> 253 (Feature, parent 131 EP-NET-06; tags set)
* [x] FT-NET-09 -> 254 (Feature, parent 126 EP-NET-01; tags set)
* [x] US-NET-019 -> 259 (parent 253 FT-NET-08; tags and AC set; description stored `&quot;`, AC1 has `&lt;authentication mode=&quot;Windows&quot; /&gt;`, tolerated)
* [x] US-NET-020 -> 260 (parent 253 FT-NET-08; tags and AC set; title with literal double quotes stored as typed; AC2 `&quot;`)
* [x] US-NET-021 -> 261 (parent 253 FT-NET-08; tags and AC set)
* [x] US-NET-022 -> 258 (parent 254 FT-NET-09; tags and AC set; AC1 has `Func&lt;DateTime&gt;`, AC4 `&quot;today&quot;`)

## B5 batch check (final)

* Created: 9 features (231, 232, 233, 237, 241, 246, 248, 253, 254) and 22 stories (234..236, 238..240, 242..245, 247, 249..252, 255..261 minus feature ids; see the map above); 0 hyperlinks (none planned for B5).
* WIQL: nw-workshop = 150 (112..261 contiguous; the 225..261 query returned 37 items, 112..224 verified at the B4 check); dotnet-r1 = 31 (231..261); azure-r1/r2/r3 unchanged (35, 27, 30).
* Titles with angle brackets: FT-NET-06 (241) and US-NET-013 (245) kept `ILogger<T>` in the title (read back immediately after creation, and again in the batch read-back).
* Scripted read-back (`readback.py B5`, get_batch with Relations, 31 items vs the v2 payload): 0 differences. Tolerated only: `&quot;` for double quotes in 15 description/AC fields, tag order, Priority 2 / Value Area Business, iteration path northwind-workshop. `&lt;`/`&gt;` entities read back verbatim (US-NET-001, 006, 008, 009, 013, 019, 022 and others); literal backslash paths read back verbatim (US-NET-003 `$(VsInstallRoot)\Common7\IDE\PublicAssemblies` and `D:\`). Parent relation correct for all 31, state New, area path northwind-workshop, acceptance criteria on the 22 stories and none on the 9 features, no non-hierarchy relation on any B5 item, no duplicate titles.
* Process note: creates for different parents ran in parallel, so IDs interleave. Mapping is by title read-back.
* Stopped after B5. B6 to B8 not started; no Related links, wiki, repo push, attachments or deletes.
<!-- B5-DONE -->

# Batch B6 (dotnet-r2 features and stories; 14 features, 36 stories, 0 links)

* Dispatch scope: B6 only, then stop. Approval: DEC-21 option A, escape (v2 sha256 c08ea70a...ade7), accept (&quot;), process defaults Priority 2 / Value Area Business. Path B (`add_child`, then `update`/`update_batch` for tags and acceptance criteria).
* Pre-flight: [x] v2 sha256 recomputed = c08ea70a483d15626557a0f712f7c4017790c3ccf50b0455bd4d883be700ade7; [x] WIQL nw-workshop = exactly 112..261 (150 items = ledger total after B5).
* Process note: features were created per parent epic (one `add_child` call per epic, 6 calls in parallel), so IDs interleave; mapping is by the returned title.

## B6 items and ID map

Features created (tags not yet set):

* [x] FT-NET-10 -> 265 (Feature, parent 132 EP-NET-07)
* [x] FT-NET-11 -> 268 (Feature, parent 132 EP-NET-07)
* [x] FT-NET-12 -> 271 (Feature, parent 132 EP-NET-07)
* [x] FT-NET-13 -> 264 (Feature, parent 133 EP-NET-08)
* [x] FT-NET-14 -> 266 (Feature, parent 133 EP-NET-08)
* [x] FT-NET-15 -> 269 (Feature, parent 133 EP-NET-08)
* [x] FT-NET-16 -> 272 (Feature, parent 134 EP-NET-09)
* [x] FT-NET-17 -> 273 (Feature, parent 134 EP-NET-09)
* [x] FT-NET-18 -> 274 (Feature, parent 134 EP-NET-09)
* [x] FT-NET-19 -> 275 (Feature, parent 134 EP-NET-09)
* [x] FT-NET-20 -> 262 (Feature, parent 135 EP-NET-14)
* [x] FT-NET-21 -> 267 (Feature, parent 136 EP-NET-12)
* [x] FT-NET-22 -> 270 (Feature, parent 136 EP-NET-12)
* [x] FT-NET-23 -> 263 (Feature, parent 137 EP-NET-15)

Stories created (round 1, 7 parallel `add_child` calls succeeded; tags and AC NOT yet set on any B6 item):

* [x] US-NET-023 -> 277 (parent 265 FT-NET-10)
* [x] US-NET-024 -> 283 (parent 265 FT-NET-10)
* [x] US-NET-025 -> 276 (parent 268 FT-NET-11)
* [x] US-NET-026 -> 281 (parent 268 FT-NET-11)
* [x] US-NET-027 -> 280 (parent 271 FT-NET-12)
* [x] US-NET-028 -> 287 (parent 271 FT-NET-12)
* [x] US-NET-029 -> 290 (parent 271 FT-NET-12)
* [x] US-NET-030 -> 292 (parent 271 FT-NET-12)
* [x] US-NET-031 -> 293 (parent 271 FT-NET-12)
* [x] US-NET-032 -> 284 (parent 264 FT-NET-13)
* [x] US-NET-033 -> 289 (parent 264 FT-NET-13)
* [x] US-NET-034 -> 282 (parent 266 FT-NET-14)
* [x] US-NET-035 -> 288 (parent 266 FT-NET-14)
* [x] US-NET-036 -> 278 (parent 269 FT-NET-15)
* [x] US-NET-037 -> 285 (parent 269 FT-NET-15)
* [x] US-NET-038 -> 279 (parent 272 FT-NET-16)
* [x] US-NET-039 -> 286 (parent 272 FT-NET-16)
* [x] US-NET-040 -> 291 (parent 272 FT-NET-16; description stored `&quot;` and `&lt;id&gt;`, tolerated)

Stories NOT confirmed (round 2: 7 parallel `add_child` calls, ALL returned "MCP server 'ado-remote-mcp': An error occurred invoking 'wit_work_item_write'." with no result body):

* [ ] US-NET-041, US-NET-042 (parent 273 FT-NET-17): state UNKNOWN
* [ ] US-NET-043, US-NET-044, US-NET-045 (parent 274 FT-NET-18): state UNKNOWN
* [ ] US-NET-046, US-NET-047 (parent 275 FT-NET-19): state UNKNOWN
* [ ] US-NET-048, US-NET-049, US-NET-050 (parent 262 FT-NET-20): state UNKNOWN
* [ ] US-NET-051, US-NET-052, US-NET-053 (parent 267 FT-NET-21): state UNKNOWN
* [ ] US-NET-054, US-NET-055, US-NET-056 (parent 270 FT-NET-22): state UNKNOWN
* [ ] US-NET-057, US-NET-058 (parent 263 FT-NET-23): state UNKNOWN

## B6 FAILURE (stopped, no retry, no rollback)

* Failed step: round 2 story creation (18 stories under 273, 274, 275, 262, 267, 270, 263). All 7 calls errored with a generic MCP invocation error, no ADO message.
* Follow-up diagnostics, read-only: one WIQL (`System.Id > 261`) and one `wit_work_item get` of 263 both also failed with the same MCP invocation error. The ADO MCP server is returning errors for reads as well as writes, so created-or-not for the 18 round-2 stories could not be verified.
* Partial state: 14 features (262..275) and 18 stories created (round 1). The ID range 262..293 is 32 items; 276..293 are the 18 round-1 stories. Round-2 stories, if created, would be IDs 294 or higher (unverified).
* Not done: System.Tags on all 14 features and 18 created stories; AcceptanceCriteria on all 36 stories; batch check; read-back script. B6 is NOT complete. Nothing from B7 onward was touched.
* Resume rule: run WIQL for ID > 261 first (and title search `wk-US-NET-04` to `wk-US-NET-058`), create only the stories that do not exist, then set tags and AC, then run `readback.py B6`.

## B6 resume attempt 1 (2026-11-29 ~20:35, STOPPED at reconcile; no writes made)

* Reconcile reads, all failed with `MCP server 'ado-remote-mcp': An error occurred invoking '<tool>'.` and no ADO message: WIQL `Id > 261` (4 attempts, with 20 s and ~60 s waits between), plus one `wit_work_item get_batch` of ids 293..295 (fields Id, Title). The title search was not run (`search_workitem` needs the same server; reads still failing, rule: stop after 3 retries).
* True state of the 18 stories US-NET-041..058 is still UNKNOWN. Per the rule, no create was issued, so no duplicate risk was added. No tag or acceptance-criteria update was issued either (tags/AC on the 14 features and 18 stories remain unset).
* Ledger counts for B6 unchanged: 14 features + 18 stories created (32 of 50), 18 stories unconfirmed, 0 of 50 tagged, 0 of 36 with AC. Nothing from B7 onward touched.
* Resume rule unchanged: when reads recover, WIQL `Id > 261` first, then create only missing stories (max 2 writes in flight), then tags and AC, then `readback.py B6`.

<!-- B2-NEXT -->

