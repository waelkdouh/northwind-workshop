---
description: "Squad consumption ledger: members, models, estimated tokens, cost, and AI credits"
---

# Squad Consumption Ledger (Run: run-azr1-01)

## Attribution

| Role | Member | Agent | Model | Model Source | Priced As | Tier |
| ---- | ------ | ----- | ----- | ------------ | --------- | ---- |
| researcher |  | Squad Researcher | claude-sonnet-5.5 | host-reported | native credits | default |
| lead |  | Squad Lead | claude-sonnet-5.5 | host-reported | native credits | default |
| tester |  | Squad Reviewer | claude-haiku-5.5 | host-reported | native credits | fast |
| modernizer |  | Squad Modernization Planner | claude-sonnet-5.5 | host-reported | native credits | default |
| azure-architect |  | Squad Azure Architect | claude-sonnet-5.5 | host-reported | native credits | default |
| iac-author |  | Squad IaC Author | claude-sonnet-5.5 | host-reported | native credits | default |
| cost-manager |  | Squad Cost Manager | claude-haiku-5.5 | host-reported | native credits | default |
| orchestration |  | Coordinator+Scribe | claude-sonnet-5.5 | host-reported | native credits | mixed |

## Usage & Cost

| Role | Requests | In Tokens | Cached | Cache Wr | Out Tokens | Exact Cost (USD) | Exact Credits | Basis |
| ---- | -------- | --------- | ------ | -------- | ---------- | ---------------- | ------------- | ----- |
| researcher | 30 | 64 | 2,826,330 | 231,206 | 59,338 | 1.4542 | 145.42 | exact-native |
| lead | 9 | 20 | 602,645 | 98,475 | 32,071 | 0.6272 | 62.72 | exact-native |
| tester | 131 | 268 | 31,010,339 | 1,020,766 | 381,985 | 2.9158 | 291.58 | exact-native |
| modernizer | 89 | 186 | 28,771,258 | 2,263,389 | 242,998 | 10.9660 | 1096.60 | exact-native |
| azure-architect | 155 | 318 | 24,964,810 | 999,686 | 303,204 | 8.0284 | 802.84 | exact-native |
| iac-author | 129 | 264 | 30,030,824 | 924,875 | 203,333 | 7.3491 | 734.91 | exact-native |
| cost-manager | 80 | 166 | 15,194,589 | 625,419 | 316,675 | 1.7618 | 176.18 | exact-native |
| orchestration | 85 | 174 | 12,817,136 | 2,438,203 | 73,392 | 8.1115 | 811.15 | exact-native |
| **Total** | **708** | **1,460** | **146,217,931** | **8,602,019** | **1,612,996** | **41.2139** | **4121.39** | **exact-native** |

### Derivation

```text
Squad Azure Architect.md — 4 block(s) — identities: 53557619,15fa89d8,7cbe953f,8f79dec5
Squad Cost Manager.md — 2 block(s) — identities: 091f7817,0129d879
Squad IaC Author.md — 3 block(s) — identities: 48ea2cf2,823e8e15,6733064c
Squad Lead.md — 1 block(s) — identities: 9b9ce89a
Squad Modernization Planner.md — 3 block(s) — identities: 5bedf7d1,14188599,0c4751e4
Squad Researcher.md — 2 block(s) — identities: 44571221,73b7921b
Squad Reviewer.md — 1 block(s) — identities: 418fc721
Squad Scribe.md — 17 block(s) — identities: ad717487,93b4b52c,218e5f18,42ea580b,853ae48b,af49e55b,1c8bc48d,eb644656,5e5e07fc,735eb3d4,a4645aab,f03b4937,294b5746,ba7160a9,6b142e20,067e916d,b930ee81
Native usage snapshot — session: 85f74bd2-e710-49f7-b95a-bf3e893df4e5; records: 708; through: 2026-12-02T05:30:16.601Z; digest: 39624D5EC32D8C0339BB03378A73A26B3F463FC636132A664804BC6B28CCC59F
researcher         requests 30     input 64         cached 2826330    cache-write 231206     output 59338      nano-AIU 145415600000 = 145.42 credits / 1.4542 USD
lead               requests 9      input 20         cached 602645     cache-write 98475      output 32071      nano-AIU 62720200000 = 62.72 credits / 0.6272 USD
tester             requests 131    input 268        cached 31010339   cache-write 1020766    output 381985     nano-AIU 291580196000 = 291.58 credits / 2.9158 USD
modernizer         requests 89     input 186        cached 28771258   cache-write 2263389    output 242998     nano-AIU 1096595030000 = 1096.60 credits / 10.9660 USD
azure-architect    requests 155    input 318        cached 24964810   cache-write 999686     output 303204     nano-AIU 802837200000 = 802.84 credits / 8.0284 USD
iac-author         requests 129    input 264        cached 30030824   cache-write 924875     output 203333     nano-AIU 734912790000 = 734.91 credits / 7.3491 USD
cost-manager       requests 80     input 166        cached 15194589   cache-write 625419     output 316675     nano-AIU 176181120500 = 176.18 credits / 1.7618 USD
orchestration      requests 85     input 174        cached 12817136   cache-write 2438203    output 73392      nano-AIU 811148910000 = 811.15 credits / 8.1115 USD
total nano-AIU 4121391046500 = 4121.39 credits / 41.2139 USD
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
| Deliverables produced | 7 | derived |
| Accepted by an independent review | 0 | derived |
| Rejected | 0 | derived |
| Unreviewed | 7 | derived |
| Dispatches (excluding Scribe) | 16 | derived |
| Rework dispatches | 8 | derived |
| First-pass yield | n/a | derived |
| Exact credits per accepted deliverable | n/a | measured (lower bound) |
| Rework share of exact credits | n/a | unavailable without per-history-run identity |
| Orchestration share of exact credits | 19.7% | measured (lower bound) |

Value is counted only for deliverables an independent review-class verdict accepted; a produced but unaccepted deliverable adds cost and no value. A review that names deliverables covers only those it names. Rework counts a repeat of the same agent and deliverable path only: a fix by a different agent, to a different file, or with no deliverable path is not counted, so the rework figures are a floor. Compare runs only for like work, using medians of several runs. Source: FinOps Foundation unit-economics KPIs (cost per unit of value, error and retry waste).

## Cost Comparison (exact native actual)

| Scenario | Basis | AI Credits | USD |
| -------- | ----- | ----------: | --: |
| With HVE Squad through 2026-12-02T05:30:16.601Z | complete deduplicated native records; coordinator and descendants included | 4121.39 | 41.2139 |
| Without HVE Squad: same exact role-request token categories on `claude-sonnet-5.5`, no coordinator or Scribe | calculated counterfactual from exact request tokens | 4414.82 | 44.1482 |

HVE Squad is **2.9343 USD (6.6%) lower** than the same exact role traffic on `claude-sonnet-5.5`.

> The HVE Squad row is exact as of the native session snapshot: 708 complete accounting records, cumulative digest `39624D5EC32D8C0339BB03378A73A26B3F463FC636132A664804BC6B28CCC59F`. The without-Squad row is not an observed alternate run; it holds every exact role request's uncached input, cache read, cache write, and output counts constant, reprices them on one model, and excludes coordinator/Scribe overhead. It therefore measures routing savings on identical traffic and does not invent context growth, rework, or behavioral differences for a hypothetical manual run.

> Lower bound: the exact total leaves out usage that no accepted native session could account for (see the `NOTE:` lines in the Derivation block). Nothing was estimated to fill the gap.
