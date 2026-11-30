---
description: "Squad consumption ledger: members, models, estimated tokens, cost, and AI credits"
---

# Squad Consumption Ledger (Run: azure-devops-publish-preview)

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
| backlog-executor |  | Squad Backlog Executor | claude-sonnet-5.5 | host-reported | native credits | default |
| orchestration |  | Coordinator+Scribe | claude-haiku-5.5, claude-sonnet-5.5 | host-reported | native credits | mixed |

## Usage & Cost

| Role | Requests | In Tokens | Cached | Cache Wr | Out Tokens | Exact Cost (USD) | Exact Credits | Basis |
| ---- | -------- | --------- | ------ | -------- | ---------- | ---------------- | ------------- | ----- |
| researcher | 61 | 126 | 7,536,420 | 388,496 | 107,228 | 2.7974 | 279.74 | exact-native |
| lead | 23 | 52 | 2,259,461 | 271,485 | 103,577 | 1.9405 | 194.05 | exact-native |
| tester | 181 | 368 | 35,610,576 | 874,150 | 360,966 | 2.9734 | 297.34 | exact-native |
| analyst | 38 | 80 | 3,689,799 | 208,411 | 68,563 | 1.5758 | 157.58 | exact-native |
| analyst | 84 | 176 | 10,181,766 | 577,951 | 143,752 | 3.9009 | 390.09 | exact-native |
| product-owner | 384 | 802 | 48,083,174 | 2,160,175 | 796,223 | 18.1726 | 1817.26 | exact-native |
| technical-writer | 341 | 690 | 80,185,818 | 1,584,623 | 817,779 | 6.6135 | 661.35 | exact-native |
| experimenter | 112 | 240 | 8,910,513 | 592,266 | 161,466 | 3.9869 | 398.69 | exact-native |
| intake-validator | 3 | 8 | 28,234 | 29,692 | 16,332 | 0.2404 | 24.04 | exact-native |
| backlog-executor | 210 | 436 | 34,803,369 | 1,635,615 | 272,790 | 10.2981 | 1029.81 | exact-native |
| orchestration | 232 | 532 | 34,741,658 | 8,336,745 | 240,736 | 26.2705 | 2627.05 | exact-native |
| **Total** | **1,669** | **3,510** | **266,030,788** | **16,659,609** | **3,089,412** | **78.7701** | **7877.01** | **exact-native** |

### Derivation

```text
autopilot-run-azure-dotnet-product-docs.md — 0 block(s) — identities: (none)
BRD Builder.md — 1 block(s) — identities: 8ee4d656
Experiment Designer.md — 5 block(s) — identities: 5198d0a7,cb2fd270,09256975,e028083c,2e7ed14c
Functional Planner.md — 12 block(s) — identities: 03a94c44,3c3e837a,f98d6a4a,d0ccaa79,d9ecd1c2,ece638bb,a7022bf1,ebba76e3,125d6c6b,9346ca20,42666270,819a61aa
PRD Builder.md — 4 block(s) — identities: cb4519b0,8293d5a5,8d67aec9,184de05a
PRD Quality Reviewer.md — 1 block(s) — identities: 756905a2
Squad Backlog Executor.md — 8 block(s) — identities: 7a736b14,789b0daa,eb56626e,cd2e29ac,89440bea,c5a3e685,69ac448d,372464a6
Squad Lead.md — 2 block(s) — identities: f2cc959c,89e060ae
Squad Researcher.md — 2 block(s) — identities: ab6dbd9e,4c421c4e
Squad Reviewer.md — 2 block(s) — identities: c47251ae,0ec0071f
Squad Scribe.md — 42 block(s) — identities: 2b860461,135d2723,b823f003,8049f279,915f8f8b,f529caf8,1b436a4d,375d9582,edc0e429,438751d8,8e77995a,22818869,d85e2068,dd84894a,aeca59a4,4f1ac340,ba3573d6,d51303d2,52a7c78e,6ae61da4,03dbfc78,201e74b5,f26f732f,7ee70fc0,c80c1667,9947727e,1c09a47f,1e6d4a3b,97a61bbc,d038d0f8,d847c760,83e4d78a,26f26942,6dd0a3f6,c3ece098,fa729e16,62cfb29b,bd6a66c3,0520ebef,0674f8d7,3e3bab8d,65190ca8
Squad Technical Writer.md — 4 block(s) — identities: d51d84da,c4c43936,814b4f1d,f2bb03d9
Native usage snapshots — sessions: 3; records: 1669; through: 2026-11-30T01:35:05.953Z; digest: B47C4DC5D089DAA5AA8782126DB17C04C0735A0934EC59B005254B5FB73CAE4F
researcher         requests 61     input 126        cached 7536420    cache-write 388496     output 107228     nano-AIU 279741400000 = 279.74 credits / 2.7974 USD
lead               requests 23     input 52         cached 2259461    cache-write 271485     output 103577     nano-AIU 194053260000 = 194.05 credits / 1.9405 USD
tester             requests 181    input 368        cached 35610576   cache-write 874150     output 360966     nano-AIU 297341157000 = 297.34 credits / 2.9734 USD
analyst            requests 38     input 80         cached 3689799    cache-write 208411     output 68563      nano-AIU 157579740000 = 157.58 credits / 1.5758 USD
analyst            requests 84     input 176        cached 10181766   cache-write 577951     output 143752     nano-AIU 390092610000 = 390.09 credits / 3.9009 USD
product-owner      requests 384    input 802        cached 48083174   cache-write 2160175    output 796223     nano-AIU 1817258890000 = 1817.26 credits / 18.1726 USD
technical-writer   requests 341    input 690        cached 80185818   cache-write 1584623    output 817779     nano-AIU 661350809500 = 661.35 credits / 6.6135 USD
experimenter       requests 112    input 240        cached 8910513    cache-write 592266     output 161466     nano-AIU 398685630000 = 398.69 credits / 3.9869 USD
intake-validator   requests 3      input 8          cached 28234      cache-write 29692      output 16332      nano-AIU 24038940000 = 24.04 credits / 0.2404 USD
backlog-executor   requests 210    input 436        cached 34803369   cache-write 1635615    output 272790     nano-AIU 1029814640000 = 1029.81 credits / 10.2981 USD
orchestration      requests 232    input 532        cached 34741658   cache-write 8336745    output 240736     nano-AIU 2627052166000 = 2627.05 credits / 26.2705 USD
total nano-AIU 7877009242500 = 7877.01 credits / 78.7701 USD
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
| Deliverables produced | 17 | derived |
| Accepted by an independent review | 0 | derived |
| Rejected | 0 | derived |
| Unreviewed | 17 | derived |
| Dispatches (excluding Scribe) | 41 | derived |
| Rework dispatches | 22 | derived |
| First-pass yield | n/a | derived |
| Exact credits per accepted deliverable | n/a | measured |
| Rework share of exact credits | n/a | unavailable without per-history-run identity |
| Orchestration share of exact credits | 33.4% | measured |

Value is counted only for deliverables an independent review-class verdict accepted; a produced but unaccepted deliverable adds cost and no value. A review that names deliverables covers only those it names. Rework counts a repeat of the same agent and deliverable path only: a fix by a different agent, to a different file, or with no deliverable path is not counted, so the rework figures are a floor. Compare runs only for like work, using medians of several runs. Source: FinOps Foundation unit-economics KPIs (cost per unit of value, error and retry waste).

## Cost Comparison (exact native actual)

| Scenario | Basis | AI Credits | USD |
| -------- | ----- | ----------: | --: |
| With HVE Squad through 2026-11-30T01:35:05.953Z | complete deduplicated native records; coordinator and descendants included | 7877.01 | 78.7701 |
| Without HVE Squad: same exact role-request token categories on `claude-sonnet-5.5`, no coordinator or Scribe | calculated counterfactual from exact request tokens | 7242.88 | 72.4288 |

HVE Squad is **6.3413 USD (8.8%) higher** than the same exact role traffic on `claude-sonnet-5.5`.

> The HVE Squad row is exact as of 3 accumulated native session snapshots: 1669 complete accounting records, cumulative digest `B47C4DC5D089DAA5AA8782126DB17C04C0735A0934EC59B005254B5FB73CAE4F`. The without-Squad row is not an observed alternate run; it holds every exact role request's uncached input, cache read, cache write, and output counts constant, reprices them on one model, and excludes coordinator/Scribe overhead. It therefore measures routing savings on identical traffic and does not invent context growth, rework, or behavioral differences for a hypothetical manual run.
