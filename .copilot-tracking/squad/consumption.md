---
description: "Squad consumption ledger: members, models, estimated tokens, cost, and AI credits"
---

# Squad Consumption Ledger (Run: run-01)

## Attribution

| Role | Member | Agent | Model | Model Source | Priced As | Tier |
| ---- | ------ | ----- | ----- | ------------ | --------- | ---- |
| researcher |  | Squad Researcher | claude-sonnet-5.5 | host-reported | native credits | default |
| lead |  | Squad Lead | claude-sonnet-5.5 | host-reported | native credits | default |
| tester |  | Squad Reviewer | claude-haiku-5.5 | host-reported | native credits | fast |
| analyst |  | BRD Builder | claude-sonnet-5.5 | host-reported | native credits | default |
| analyst |  | PRD Builder | claude-sonnet-5.5 | host-reported | native credits | default |
| product-owner |  | Functional Planner | claude-sonnet-5.5 | host-reported | native credits | default |
| technical-writer |  | Squad Technical Writer | claude-haiku-5.5 | host-reported | native credits | fast |
| experimenter |  | Experiment Designer | claude-sonnet-5.5 | host-reported | native credits | default |
| intake-validator |  | PRD Quality Reviewer | claude-sonnet-5.5 | host-reported | native credits | default |
| orchestration |  | Coordinator+Scribe | claude-sonnet-5.5 | host-reported | native credits | mixed |

## Usage & Cost

| Role | Requests | In Tokens | Cached | Cache Wr | Out Tokens | Exact Cost (USD) | Exact Credits | Basis |
| ---- | -------- | --------- | ------ | -------- | ---------- | ---------------- | ------------- | ----- |
| researcher | 16 | 34 | 1,389,978 | 148,087 | 46,213 | 0.9714 | 97.14 | exact-native |
| lead | 13 | 30 | 1,200,206 | 138,992 | 59,831 | 1.0659 | 106.59 | exact-native |
| tester | 146 | 296 | 31,300,763 | 672,531 | 275,071 | 2.5374 | 253.74 | exact-native |
| analyst | 38 | 80 | 3,689,799 | 208,411 | 68,563 | 1.5758 | 157.58 | exact-native |
| analyst | 84 | 176 | 10,181,766 | 577,951 | 143,752 | 3.9009 | 390.09 | exact-native |
| product-owner | 292 | 610 | 37,007,514 | 1,508,468 | 611,726 | 13.5904 | 1359.04 | exact-native |
| technical-writer | 341 | 690 | 80,185,818 | 1,584,623 | 817,779 | 6.6135 | 661.35 | exact-native |
| experimenter | 112 | 240 | 8,910,513 | 592,266 | 161,466 | 3.9869 | 398.69 | exact-native |
| intake-validator | 3 | 8 | 28,234 | 29,692 | 16,332 | 0.2404 | 24.04 | exact-native |
| orchestration | 83 | 174 | 10,433,672 | 2,696,242 | 101,737 | 8.8017 | 880.17 | exact-native |
| **Total** | **1,128** | **2,338** | **184,328,263** | **8,157,263** | **2,302,470** | **43.2842** | **4328.42** | **exact-native** |

### Derivation

```text
BRD Builder.md — 1 block(s) — identities: 8ee4d656
Experiment Designer.md — 5 block(s) — identities: 5198d0a7,cb2fd270,09256975,e028083c,2e7ed14c
Functional Planner.md — 10 block(s) — identities: 03a94c44,3c3e837a,f98d6a4a,d0ccaa79,d9ecd1c2,ece638bb,a7022bf1,ebba76e3,125d6c6b,9346ca20
PRD Builder.md — 4 block(s) — identities: cb4519b0,8293d5a5,8d67aec9,184de05a
PRD Quality Reviewer.md — 1 block(s) — identities: 756905a2
Squad Lead.md — 1 block(s) — identities: f2cc959c
Squad Researcher.md — 1 block(s) — identities: ab6dbd9e
Squad Reviewer.md — 1 block(s) — identities: c47251ae
Squad Scribe.md — 29 block(s) — identities: 2b860461,135d2723,b823f003,8049f279,915f8f8b,f529caf8,1b436a4d,375d9582,edc0e429,438751d8,8e77995a,22818869,d85e2068,dd84894a,aeca59a4,4f1ac340,ba3573d6,d51303d2,52a7c78e,6ae61da4,03dbfc78,201e74b5,f26f732f,7ee70fc0,c80c1667,9947727e,1c09a47f,1e6d4a3b,97a61bbc
Squad Technical Writer.md — 4 block(s) — identities: d51d84da,c4c43936,814b4f1d,f2bb03d9
Native usage snapshots — sessions: 2; records: 1128; through: 2026-11-26T04:55:50.300Z; digest: D7D19A55B8E9E0BF3B6E81004A205DA25BFB1A900D1AB0155DAA6548BDF72B31
researcher         requests 16     input 34         cached 1389978    cache-write 148087     output 46213      nano-AIU 97141330000 = 97.14 credits / 0.9714 USD
lead               requests 13     input 30         cached 1200206    cache-write 138992     output 59831      nano-AIU 106587060000 = 106.59 credits / 1.0659 USD
tester             requests 146    input 296        cached 31300763   cache-write 672531     output 275071     nano-AIU 253735150500 = 253.74 credits / 2.5374 USD
analyst            requests 38     input 80         cached 3689799    cache-write 208411     output 68563      nano-AIU 157579740000 = 157.58 credits / 1.5758 USD
analyst            requests 84     input 176        cached 10181766   cache-write 577951     output 143752     nano-AIU 390092610000 = 390.09 credits / 3.9009 USD
product-owner      requests 292    input 610        cached 37007514   cache-write 1508468    output 611726     nano-AIU 1359040140000 = 1359.04 credits / 13.5904 USD
technical-writer   requests 341    input 690        cached 80185818   cache-write 1584623    output 817779     nano-AIU 661350809500 = 661.35 credits / 6.6135 USD
experimenter       requests 112    input 240        cached 8910513    cache-write 592266     output 161466     nano-AIU 398685630000 = 398.69 credits / 3.9869 USD
intake-validator   requests 3      input 8          cached 28234      cache-write 29692      output 16332      nano-AIU 24038940000 = 24.04 credits / 0.2404 USD
orchestration      requests 83     input 174        cached 10433672   cache-write 2696242    output 101737     nano-AIU 880169020000 = 880.17 credits / 8.8017 USD
total nano-AIU 4328420430000 = 4328.42 credits / 43.2842 USD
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
| Deliverables produced | 12 | derived |
| Accepted by an independent review | 0 | derived |
| Rejected | 0 | derived |
| Unreviewed | 12 | derived |
| Dispatches (excluding Scribe) | 28 | derived |
| Rework dispatches | 15 | derived |
| First-pass yield | n/a | derived |
| Exact credits per accepted deliverable | n/a | measured |
| Rework share of exact credits | n/a | unavailable without per-history-run identity |
| Orchestration share of exact credits | 20.3% | measured |

Value is counted only for deliverables an independent review-class verdict accepted; a produced but unaccepted deliverable adds cost and no value. A review that names deliverables covers only those it names. Rework counts a repeat of the same agent and deliverable path only: a fix by a different agent, to a different file, or with no deliverable path is not counted, so the rework figures are a floor. Compare runs only for like work, using medians of several runs. Source: FinOps Foundation unit-economics KPIs (cost per unit of value, error and retry waste).

## Cost Comparison (exact native actual)

| Scenario | Basis | AI Credits | USD |
| -------- | ----- | ----------: | --: |
| With HVE Squad through 2026-11-26T04:55:50.300Z | complete deduplicated native records; coordinator and descendants included | 4328.42 | 43.2842 |
| Without HVE Squad: same exact role-request token categories on `claude-sonnet-5.5`, no coordinator or Scribe | calculated counterfactual from exact request tokens | 5305.37 | 53.0537 |

HVE Squad is **9.7695 USD (18.4%) lower** than the same exact role traffic on `claude-sonnet-5.5`.

> The HVE Squad row is exact as of 2 accumulated native session snapshots: 1128 complete accounting records, cumulative digest `D7D19A55B8E9E0BF3B6E81004A205DA25BFB1A900D1AB0155DAA6548BDF72B31`. The without-Squad row is not an observed alternate run; it holds every exact role request's uncached input, cache read, cache write, and output counts constant, reprices them on one model, and excludes coordinator/Scribe overhead. It therefore measures routing savings on identical traffic and does not invent context growth, rework, or behavioral differences for a hypothetical manual run.
