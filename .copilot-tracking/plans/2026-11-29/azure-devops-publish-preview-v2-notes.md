<!-- markdownlint-disable-file -->
# Notes for `items-v2.json`: escaped angle-bracket tokens (decision record)

> **PREVIEW ONLY. Nothing is applied to any tracker by this file or by the script.** All source, ledger and tool content was read as data. The plan is not edited except for one appended, dated remediation entry.

* v2 payload: `azure-devops-publish-preview-items-v2.json`, sha256 `c08ea70a483d15626557a0f712f7c4017790c3ccf50b0455bd4d883be700ade7`
* v1 payload (kept untouched for audit, superseded for publishing): `azure-devops-publish-preview-items.json`, sha256 `62e5839537569b9e0e176d8cd9769aa324802f611aece8b71916979dd04fea2f`
* Checks: `azure-devops-publish-preview-checks-v2.md` (all C-01 to C-18 with C-08a/b, plus V2-01 to V2-09).

## 1. Decision record

* **Situation.** The v1 payload (sha256 `62e583953756`) was partly published: B0 (3 items) and 8 Epics of B1 exist, 11 items in all per the executor ledger (IDs 112 to 122; the situation brief said 9). Azure DevOps strips angle-bracket tokens such as `<yyyymmdd>` and `<T>` from descriptions and acceptance criteria, even inside backtick code spans, so EP-AZ-05 (ADO id 122) stored `orders_.csv` instead of `orders_<yyyymmdd>.csv`. The executor stopped and applied no fix.
* **User answer (2026-11-29, live conversation): escape.** Write `<` and `>` as `&lt;` and `&gt;` in the affected fields, correct the stored item 122, and re-issue the payload with a new hash recorded as approved by that answer.
* **Implemented as.** A deterministic companion script (`azure-devops-publish-build-v2.py`) rebuilds the v1 model, leaves the docs untouched, and writes the v2 payload. Titles, tags, ordering, batches, links and meta are unchanged (checks V2-02, V2-03).

## 2. Escaping rule and why this is the minimal safe set

**Rule.** In `descriptionMarkdown` and `acceptanceCriteriaMarkdown` only, every match of `<(?=[A-Za-z_/])[^<>\n]*>` (a `<` immediately followed by a letter, underscore or slash, up to the next `>` on the same line) is written as `&lt;`, the inner text, `&gt;`. Nothing else changes.

* **Why only tag-like tokens.** The behaviour seen on item 122 is sanitiser stripping of HTML-tag-like tokens. Every `<` in section 4 of both backlog files starts such a token (`<yyyymmdd>`, `<T>`, `<number>`, `<Compile Include>`, `</TargetFramework>`, `<deny users="?"/>`, and so on); there is no `<` followed by a digit, a space or `=`. The scan of both files found no other form.
* **Inside backticks too.** Item 122 proves the service strips tokens inside code spans, so code spans are escaped as well.
* **A lone `>` is left alone.** The only one is `>=` in US-NET-058 AC4 (`OrderDate >= @fromDate`). It does not start a tag, so the sanitiser has no reason to remove it; escaping it would go beyond the user's rule and enlarge the diff. `ASSUMPTION:` it survives; it is a read-back watch item (section 6). Check V2-07 pins it as the only remaining `>`.
* **`&` is not escaped, on purpose.** No v1 description or criterion contains `&` (check V2-04 asserts 0, and the build stops if that ever changes). So nothing already in the text can be mistaken for an entity, the new `&lt;` and `&gt;` are unambiguous, and the change is reversible (V2-04 un-escapes every field back to the v1 text). `&amp;` would only be needed if a literal `&` existed.
* **Titles are not changed** (the decision covers descriptions and criteria). FT-NET-06 has `<T>` in its title (`wk-FT-NET-06 — Logging through `ILogger<T>``). A title is a plain-text field and the sanitiser behaviour seen was in the rich-text fields, so `ASSUMPTION:` it is kept; the executor reads that title back right after the create (section 6) and stops if `<T>` is gone.
* **Rendering caveat (for your information).** In strict CommonMark, text inside a backtick code span is shown literally, so a stored `orders_&lt;yyyymmdd&gt;.csv` inside backticks may display as `&lt;yyyymmdd&gt;` rather than `<yyyymmdd>`. The probe in section 5 records what the Markdown view really shows; if it shows the entity text, you decide whether that is acceptable (nothing is changed automatically).

## 3. New hash binding and approval sentence (DEC-14)

* v2 sha256 (approval binding): `c08ea70a483d15626557a0f712f7c4017790c3ccf50b0455bd4d883be700ade7`
* The six fingerprinted documents are unchanged (C-17); a change to any of them, or to `items-v2.json`, voids this approval.

Recorded as approved by the user's answer ("escape", 2026-11-29) in the live conversation, as the user instructed. The Functional Planner records it; the Scribe persists it; no other approval was elicited.

> Approve publishing `azure-devops-publish-preview-items-v2.json` (sha256 `c08ea70a483d`) to waelconsulting / northwind-workshop, with the defaults in DEC-01 to DEC-20 and DEC-21 option A, except: none.

* DEC-21 option A: the 57 descriptions with no BR-/NFR- identifier are published as written (C-08b stays FLAGGED, accepted by this approval). No overrides.
* Not covered (as in v1): a hard delete, a push to the ADO repository, a wiki write, attachments, Related links for pairings.
* Observation, not a DEC change: the executor ledger notes that Priority = 2 and Value Area = Business were set by process defaults on the created items, while DEC-05 expected them empty. This remediation does not touch that.

## 4. Affected items (scan of every description and acceptance criterion)

**Real count: 22 items** (24 fields, 36 tokens): 5 with the token in the description only, 15 in the acceptance criteria only, 2 in both (US-NET-013, US-NET-040). The scan covers all 232 descriptions and all 465 criteria for `<`, `>` and `&`.

| Batch | Executor reported | Scan found | Items |
|---|---|---|---|
| B1 | 2 | 2 | EP-AZ-05, EP-NET-03 |
| B2 | 4 | 3 | US-AZ-003, US-AZ-014, US-AZ-018 |
| B3 | 2 | 2 | US-AZ-034, US-AZ-038 |
| B4 | 1 | 1 | US-AZ-063 |
| B5 | 8 | 7 | US-NET-001, US-NET-006, US-NET-008, US-NET-009, US-NET-013, US-NET-019, US-NET-022 |
| B6 | 6 | 6 | US-NET-031, US-NET-040, US-NET-043, US-NET-048, US-NET-049, US-NET-054 |
| B8 | 1 | 1 | US-NET-075 |
| **Total** | **24** | **22** | |

Two further items carry an angle bracket outside the scope of the rule and are listed so nothing is hidden: FT-NET-06 (the `<T>` is in the title only, not changed) and US-NET-058 (a lone `>` in `>=`, not a token, not changed). They are the two items that make the v1 special-character register 24 (C-14).

| Batch | seq | Item | ADO id | Field | Distinct token (before → after) x count |
|---|---|---|---|---|---|
| B1 | 11 | EP-AZ-05 | **122** | description | ` <yyyymmdd> ` → ` &lt;yyyymmdd&gt; ` x1 |
| B1 | 18 | EP-NET-03 | not created | description | ` <T> ` → ` &lt;T&gt; ` x1 |
| B2 | 32 | US-AZ-003 | not created | description | ` <resource-abbreviation> ` → ` &lt;resource-abbreviation&gt; ` x1; ` <workload> ` → ` &lt;workload&gt; ` x1; ` <environment> ` → ` &lt;environment&gt; ` x1; ` <region> ` → ` &lt;region&gt; ` x1 |
| B2 | 47 | US-AZ-014 | not created | acceptance criteria | ` <server> ` → ` &lt;server&gt; ` x1 |
| B2 | 53 | US-AZ-018 | not created | description | ` <T> ` → ` &lt;T&gt; ` x1 |
| B3 | 74 | US-AZ-034 | not created | acceptance criteria | ` <yyyymmdd> ` → ` &lt;yyyymmdd&gt; ` x1 |
| B3 | 79 | US-AZ-038 | not created | acceptance criteria | ` <yyyymmdd> ` → ` &lt;yyyymmdd&gt; ` x1 |
| B4 | 113 | US-AZ-063 | not created | acceptance criteria | ` <yyyymmdd> ` → ` &lt;yyyymmdd&gt; ` x1 |
| B5 | 121 | US-NET-001 | not created | acceptance criteria | ` <Compile Include> ` → ` &lt;Compile Include&gt; ` x2; ` <TargetFramework> ` → ` &lt;TargetFramework&gt; ` x1; ` </TargetFramework> ` → ` &lt;/TargetFramework&gt; ` x1 |
| B5 | 128 | US-NET-006 | not created | acceptance criteria | ` <folder> ` → ` &lt;folder&gt; ` x1 |
| B5 | 131 | US-NET-008 | not created | acceptance criteria | ` <number> ` → ` &lt;number&gt; ` x1 |
| B5 | 132 | US-NET-009 | not created | acceptance criteria | ` <deny users="?"/> ` → ` &lt;deny users="?"/&gt; ` x1 |
| B5 | 138 | US-NET-013 | not created | acceptance criteria | ` <number> ` → ` &lt;number&gt; ` x2; ` <user> ` → ` &lt;user&gt; ` x1; ` <channel> ` → ` &lt;channel&gt; ` x1 |
| B5 | 138 | US-NET-013 | not created | description | ` <T> ` → ` &lt;T&gt; ` x1 |
| B5 | 146 | US-NET-019 | not created | acceptance criteria | ` <authentication mode="Windows" /> ` → ` &lt;authentication mode="Windows" /&gt; ` x1 |
| B5 | 150 | US-NET-022 | not created | acceptance criteria | ` <DateTime> ` → ` &lt;DateTime&gt; ` x1 |
| B6 | 162 | US-NET-031 | not created | acceptance criteria | ` <number> ` → ` &lt;number&gt; ` x1 |
| B6 | 175 | US-NET-040 | not created | acceptance criteria | ` <SKU> ` → ` &lt;SKU&gt; ` x2; ` <name> ` → ` &lt;name&gt; ` x1 |
| B6 | 175 | US-NET-040 | not created | description | ` <id> ` → ` &lt;id&gt; ` x1 |
| B6 | 180 | US-NET-043 | not created | acceptance criteria | ` <number> ` → ` &lt;number&gt; ` x2 |
| B6 | 187 | US-NET-048 | not created | description | ` <x> ` → ` &lt;x&gt; ` x1 |
| B6 | 188 | US-NET-049 | not created | acceptance criteria | ` <new status> ` → ` &lt;new status&gt; ` x1 |
| B6 | 195 | US-NET-054 | not created | acceptance criteria | ` <title> ` → ` &lt;title&gt; ` x1 |
| B8 | 231 | US-NET-075 | not created | acceptance criteria | ` <yyyymmdd> ` → ` &lt;yyyymmdd&gt; ` x1 |

Created items among the affected: EP-AZ-05 (id 122). These need the correction step below; every other affected item is created later from v2, so it is created correct the first time.

## 5. Correction of item 122 and the pre-flight probe

**Order.** Run this probe first, before any further create. It is the only write the executor makes before the probe result is recorded. Use `items-v2.json` (check its sha256 equals `c08ea70a483d15626557a0f712f7c4017790c3ccf50b0455bd4d883be700ade7` first).

1. **Read before (read only).** Read item 122. Confirm: title `wk-EP-AZ-05 — StockPilot exchange in Azure`; description holds `orders_.csv` (the stripped form) and no `<yyyymmdd>`; no parent; state New; record the revision number and the tags.
2. **One update.** With the same update tool and the same Markdown format used for the B0 and B1 creates, update **only the description of item 122** to the text below (`descriptionMarkdown` of EP-AZ-05 in v2, sha256 `2c5f8cb9920a57de4154c306b47bf7c1ee1a78352a3466e1d82c6876d9500304`; the v1 text had `195fe2fa819b57598bc3cd156b713134169361511f241426647bdf62fb88a87c`). Do not touch title, tags, area, state, parent or links. Make exactly one update call and do not retry with a variation.

```text
Backlog ID: EP-AZ-05  
Backlog source: docs/product/backlog-azure.md, heading EP-AZ-05  

Type: Feature  
MoSCoW: Must  
Rank: 13 (best feature rank, FT-AZ-13)  
Parent: none  
Source: BR-13, C-03, CS-10, CS-09  
Release: features land in `azure-r2`  

Keep the nightly exchange with StockPilot working from Azure without changing StockPilot. Every night at 02:00 Order Desk writes a CSV file of confirmed orders for the warehouse and reads a CSV file of shipments back. Staff must keep working through the move (BR-13), and StockPilot stays on premises in Antwerp until at least 2028 (C-03). The file contract below must not change. (source: CS-10, C-03, BR-13)

The contract today (source: `database/003-stockpilot-exchange.sql`):

* Outbound file `orders_&lt;yyyymmdd&gt;.csv`, field separator `;`, columns in this order: `OrderNumber`, `LineNumber`, `Sku`, `Quantity`, `DeliveryAddress`. It holds one row per line of every order with `Status = 1` (Confirmed) and `ExportedToStockPilot` empty. After the export those orders get `Status = 2` (Picking) and `ExportedToStockPilot` set.
* Inbound file `shipments.csv`, field separator `;`, header row skipped, columns `OrderNumber`, `ShippedAt`, `Carrier`. Each order in the file that is in `Status = 2` (Picking) becomes `Status = 3` (Shipped).
* The job runs at 02:00 on `NWSQL01`. A Windows scheduled task copies the folder to the Antwerp SFTP server.

**ASSUMPTION (ASM-506):** the current export file has no header row, because `bcp ... queryout` writes none. This is not verified against a real file. Owner: Ahmed Benali, with Pieter Janssens as warehouse contact. (source: `database/003-stockpilot-exchange.sql`)
```

3. **Read back (read only).** Read item 122 again and compare.

| # | Criterion | PASS | FAIL (stop and report; do nothing further) |
|---|---|---|---|
| A | Entities stored | The read-back description contains `orders_&lt;yyyymmdd&gt;.csv` exactly as written (or, if the tool returns an HTML form, the same text with only the uniform wrapper ADO adds; record the raw string verbatim either way). | Contains `orders_.csv` (still stripped), `orders_<yyyymmdd>.csv` (ADO decoded the entities), `orders_&amp;lt;yyyymmdd&amp;gt;.csv` (double-encoded) or anything else. |
| B | Whole text | After normalising line endings and trailing spaces, every line equals the v2 description (all lines, not only the filename line). | Any other line differs. |
| C | Nothing else changed | Title, tags, state New, area path, no parent, links and the other fields are as before the update; exactly one new revision. | Any other field changed, or more than one revision. |
| D | Markdown view (only if the tool exposes a rendered or HTML view) | The code span shows `orders_<yyyymmdd>.csv`. | Shows `orders_.csv` (stripped). |
| D′ | Same, literal case | Not a failure: the view shows the entity text `orders_&lt;yyyymmdd&gt;.csv` (a code span does not decode entities). Record it and report; **the user decides** before the remaining affected items are published. | |

**Outcome rules.**

* A, B and C pass and D is either not exposed or passes: PASS. Record the raw read-back in the ledger. The executor may resume B1 at EP-AZ-06 from `items-v2.json`, under the proceed already recorded in the ledger for B1 to B8.
* A, B and C pass and D′ shows literal entity text: PASS-STORAGE, WARN-RENDER. Stop after recording; report the rendering to the user and wait for a decision. Do not edit anything.
* **If ADO also rewrites the entities** (A fails: decoded, double-encoded or stripped): STOP. Report the raw stored string, the revision, and that the escaping approach does not round-trip. Do not try another escaping, do not edit 122 again, and do not create any further item. The user chooses the next approach; the v2 hash then needs a new approval.
* If the update call itself is rejected: STOP and report the exact error; no retry with a changed text.
* Any pre-flight mismatch (v2 hash, document fingerprints, item 122 not as read): STOP and report.

## 6. Read-backs for the remaining affected items (additions to the plan P05 read-backs)

* **First create with a token in the criteria field: US-AZ-014 (B2).** Apply criteria A and B to the acceptance-criteria field (its AC3 holds `<server>`), because the sanitiser may treat the criteria field differently from the description. Stop on any mismatch.
* **FT-NET-06 (B5):** read the title back right after the create; it must contain `ILogger<T>`. Stop if `<T>` is gone (titles are not escaped by this decision).
* **US-NET-058 (B6):** read AC4 back; `>=` must be present. It is the only remaining `>` in the payload.
* **US-NET-008 (B5, first token outside code spans) and EP-NET-03 (B1):** keep the read-backs the plan already asks for, now against v2 text.
* Every other affected item: compare the stored text of the affected field with the v2 field (criteria A and B) when its batch is verified (P06).

## 7. Rollback and audit

* The v1 `items.json` and its checks and summary stay as they are (superseded for publishing; the v1 hash `62e583953756` no longer binds any further write).
* The v2 correction of 122 is a description-only update; the previous text is in the revision history. No delete, no state change.
* ID map: the executor ledger holds the 11 created items; the v2 run extends the same map, it does not restart it.
