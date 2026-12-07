---
description: "Squad consumption ledger: members, models, estimated tokens, cost, and AI credits"
---

# Squad Consumption Ledger (Run: run-dotnet-r1-01)

## Attribution

| Role | Member | Agent | Model | Model Source | Priced As | Tier |
| ---- | ------ | ----- | ----- | ------------ | --------- | ---- |
| researcher |  | Squad Researcher | claude-haiku-5.5, claude-sonnet-5.5 | host-reported | native credits | default |
| lead |  | Squad Lead | claude-sonnet-5.5 | host-reported | native credits | default |
| developer |  | Squad Implementor | claude-sonnet-5.5 | host-reported | native credits | default |
| tester |  | Squad Reviewer | claude-haiku-5.5 | host-reported | native credits | fast |
| architect |  | ADR Creator | claude-sonnet-5.5 | host-reported | native credits | default |
| architect |  | System Architecture Reviewer | claude-sonnet-5.5 | host-reported | native credits | default |
| orchestration |  | Coordinator+Scribe | claude-sonnet-5.5 | host-reported | native credits | mixed |

## Usage & Cost

| Role | Requests | In Tokens | Cached | Cache Wr | Out Tokens | Exact Cost (USD) | Exact Credits | Basis |
| ---- | -------- | --------- | ------ | -------- | ---------- | ---------------- | ------------- | ----- |
| researcher | 58 | 124 | 7,650,058 | 808,177 | 440,313 | 2.3784 | 237.84 | exact-native |
| lead | 8 | 18 | 479,136 | 78,413 | 22,408 | 0.4681 | 46.81 | exact-native |
| developer | 174 | 358 | 22,046,815 | 630,957 | 254,211 | 6.3249 | 632.49 | exact-native |
| tester | 70 | 144 | 11,944,742 | 628,386 | 222,367 | 1.3975 | 139.75 | exact-native |
| architect | 18 | 38 | 1,712,695 | 152,371 | 33,779 | 0.8901 | 89.01 | exact-native |
| architect | 5 | 12 | 260,284 | 50,609 | 6,414 | 0.2167 | 21.67 | exact-native |
| orchestration | 51 | 106 | 5,327,144 | 891,224 | 40,296 | 3.1639 | 316.39 | exact-native |
| **Total** | **384** | **800** | **49,420,874** | **3,240,137** | **1,019,788** | **14.8396** | **1483.96** | **exact-native** |

### Derivation

```text
ADR Creator.md — 1 block(s) — identities: adb9beb7
Squad Implementor.md — 5 block(s) — identities: ef865dc2,3f6e498b,fb036191,25b4f3d1,948485f7
Squad Lead.md — 1 block(s) — identities: 45511cc8
Squad Researcher.md — 1 block(s) — identities: 4d978fea
Squad Reviewer.md — 2 block(s) — identities: 58889e95,95b76607
Squad Scribe.md — 12 block(s) — identities: c5a2c8e9,81e1ff25,a47da5f7,ad000491,6c843d21,a73f9054,0bbe727c,3928b33a,85126f09,6c0bc198,96475b50,40d897a2
System Architecture Reviewer.md — 1 block(s) — identities: 4e93e71a
Native usage snapshot — session: 13e59f95-ff62-4875-a29c-a4c83322d01b; records: 384; through: 2026-12-07T02:23:17.997Z; digest: 12F28553125D572261D5B9643FD9D977860FD0F16822ED6CAFBCA68395F4097A
researcher         requests 58     input 124        cached 7650058    cache-write 808177     output 440313     nano-AIU 237839753500 = 237.84 credits / 2.3784 USD
lead               requests 8      input 18         cached 479136     cache-write 78413      output 22408      nano-AIU 46806210000 = 46.81 credits / 0.4681 USD
developer          requests 174    input 358        cached 22046815   cache-write 630957     output 254211     nano-AIU 632490000000 = 632.49 credits / 6.3249 USD
tester             requests 70     input 144        cached 11944742   cache-write 628386     output 222367     nano-AIU 139746737000 = 139.75 credits / 1.3975 USD
architect          requests 18     input 38         cached 1712695    cache-write 152371     output 33779      nano-AIU 89006300000 = 89.01 credits / 0.8901 USD
architect          requests 5      input 12         cached 260284     cache-write 50609      output 6414       nano-AIU 21671490000 = 21.67 credits / 0.2167 USD
orchestration      requests 51     input 106        cached 5327144    cache-write 891224     output 40296      nano-AIU 316394640000 = 316.39 credits / 3.1639 USD
total nano-AIU 1483955130500 = 1483.96 credits / 14.8396 USD
NOTE: 1 metered history entry has no billed native request within 5 minutes of its time in any accepted session (Squad Scribe.md x1); usage that no accepted session recorded for it is not in the exact totals, and nothing is estimated for it.
```

> This is the initialization and fallback shape. Exact mode replaces `Turns` with
> `Requests`, `Est. Cost` / `Est. Credits` with `Exact Cost` / `Exact Credits`, and
> every row's basis with `exact-native`. Its input column is uncached billed input;
> cache read and cache write remain separate, so the four token columns are
> disjoint and reproduce native token-detail charges. The exact Attribution table
> uses `host-reported` and `native credits`; fallback Attribution preserves the
> existing model-source ladder. 1 AI credit = 0.01 USD.
>
> The `<file>.md — <n> block(s) — identities: <hash>,<hash>,...` line uses the history file's basename, without a `history/` prefix. It is the ledger's own record of which `###` entries it has already folded in, one short deterministic hash per entry in file order. The initial Scribe-only seed records an empty prefix; the first ledger write replaces it with actual identities. A rewrite that finds this run's recorded identities are not an ordered prefix of the file's current identities — same count but different hashes, or fewer current entries than recorded — means an entry was overwritten, reordered, or removed since the last rewrite rather than only appended to, and `Measure-SquadLedger.ps1 -Check` (or render mode) refuses rather than silently accepting it. A pre-existing ledger with no recorded identities at all (an older-format entry) only warns when checked plainly; it never fails on that account alone. But the Scribe's own post-write self-check always runs `-Check` together with `-ExpectedHistoryCounts` (*scribe-procedure.md*'s Write-Completeness Self-Check Step 3), and in that combination a Derivation missing identities entirely, or missing them for only some of the touched files (a partial paste), FAILS instead of warning — that call always follows a fresh write, so a missing or partial paste there is this run's own defect, never a genuinely old ledger.

## Unit Economics (value)

| Measure | Value | Label |
| ------- | ----- | ----- |
| Deliverables produced | 9 | derived |
| Accepted by an independent review | 0 | derived |
| Rejected | 0 | derived |
| Unreviewed | 9 | derived |
| Dispatches (excluding Scribe) | 11 | derived |
| Rework dispatches | 0 | derived |
| First-pass yield | n/a | derived |
| Exact credits per accepted deliverable | n/a | measured (lower bound) |
| Rework share of exact credits | n/a | unavailable without per-history-run identity |
| Orchestration share of exact credits | 21.3% | measured (lower bound) |

Value is counted only for deliverables an independent review-class verdict accepted; a produced but unaccepted deliverable adds cost and no value. A review that names deliverables covers only those it names. Rework counts a repeat of the same agent and deliverable path only: a fix by a different agent, to a different file, or with no deliverable path is not counted, so the rework figures are a floor. Compare runs only for like work, using medians of several runs. Source: FinOps Foundation unit-economics KPIs (cost per unit of value, error and retry waste).

## Cost Comparison (exact native actual)

| Scenario | Basis | AI Credits | USD |
| -------- | ----- | ----------: | --: |
| With HVE Squad through 2026-12-07T02:23:17.997Z | complete deduplicated native records; coordinator and descendants included | 1483.96 | 14.8396 |
| Without HVE Squad: same exact role-request token categories on `claude-sonnet-5.5`, no coordinator or Scribe | calculated counterfactual from exact request tokens | 2007.80 | 20.0780 |

HVE Squad is **5.2384 USD (26.1%) lower** than the same exact role traffic on `claude-sonnet-5.5`.

> The HVE Squad row is exact as of the native session snapshot: 384 complete accounting records, cumulative digest `12F28553125D572261D5B9643FD9D977860FD0F16822ED6CAFBCA68395F4097A`. The without-Squad row is not an observed alternate run; it holds every exact role request's uncached input, cache read, cache write, and output counts constant, reprices them on one model, and excludes coordinator/Scribe overhead. It therefore measures routing savings on identical traffic and does not invent context growth, rework, or behavioral differences for a hypothetical manual run.

> Lower bound: the exact total leaves out usage that no accepted native session could account for (see the `NOTE:` lines in the Derivation block). Nothing was estimated to fill the gap.
