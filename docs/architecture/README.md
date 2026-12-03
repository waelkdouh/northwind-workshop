# Architecture - Order Desk on Azure

| Field | Value |
|---|---|
| Scope | Target architecture of the move of Order Desk and `NorthwindOrders` to Azure, release `azure-r1` (`docs/product/releases/azure-r1.md`) |
| Location | `docs/architecture/` (ES-08) |
| Date / stage | 2026-12-01, target architecture (high-level and low-level design, decision records, diagram scripts), `depth=quick`; reconciled 2026-12-01 (LLD section 17); review fixes 2026-12-01 (LLD section 17.6) |
| Rules applied | ES-02 (sources), ES-03 (assumptions), ES-04 (open items), ES-20 to ES-26 (Azure), ES-38 (diagrams) |
| Status | Draft for review - decision records are Proposed; diagrams rendered 2026-12-03 (see below) |

## Files

(source: ES-08, ES-38, ES-02)

| File | What it is |
|---|---|
| [high-level-design.md](high-level-design.md) | Business-reader-first design: context, chosen platform, components, data flows including the StockPilot exchange, environments, how BR-13, BR-04, NFR-01/03/05/06/08 and C-01 to C-06 are met, blocker coverage, risks, assumptions, open items, traceability, steps and success criteria |
| [low-level-design.md](low-level-design.md) | Resource table for Bicep and for pricing (names, SKUs, settings, private endpoints, roles, diagnostics, modules, stories), address plan, subnets, NSG rules, DNS flow, the exchange sequence step by step and the cut-over `ExchangeFile` steps, secrets (names only), app settings, RBAC matrix, alerts, sizing and **priced** budget-risk lines, backup matrix, `tst` versus `prd`, and **section 17 "Reconciliation 2026-12-01"** (what changed after the migration plan, the Bicep and the cost estimate; new OPEN items with owners) |
| [decisions/README.md](decisions/README.md) | Index of the decision records ADR-001 to ADR-016 (all Proposed) |
| [decisions/adr-001-web-hosting-platform.md](decisions/adr-001-web-hosting-platform.md) to [decisions/adr-016-secrets-and-key-vault.md](decisions/adr-016-secrets-and-key-vault.md) | One decision record per decision (16 files, `adr-001` to `adr-016`) |
| [high-level-design.py](high-level-design.py) | Generator for the high-level diagram (edge labels moved off the cluster titles, 2026-12-01) |
| [embed_svg_icons.py](embed_svg_icons.py) | Helper the three scripts call after rendering: embeds the icon PNGs in each SVG as base64 so the SVG is self-contained (2026-12-03) |
| [low-level-design.py](low-level-design.py) | Generator for the low-level diagram (network, private endpoints, identities, both VPN connections) |
| [low-level-design-exchange.py](low-level-design-exchange.py) | Generator for the StockPilot exchange sequence diagram |
| `high-level-design.png`, `.svg`, `low-level-design.png`, `.svg`, `low-level-design-exchange.png`, `.svg` | Generated outputs, committed next to the scripts (ES-38). **Not present yet** (see below) |

**Related documents written by other roles (read-only for this folder):** [../migration/migration-plan.md](../migration/migration-plan.md), [../modernization/orderdesk-application-changes.md](../modernization/orderdesk-application-changes.md), [../migration/cost-estimate.md](../migration/cost-estimate.md), and the Bicep under `infra/azure/orderdesk/` (`tst/`, `prd/`, `modules/`).

## How to regenerate the diagrams

The scripts use the Python `diagrams` library (version 0.25.1 or later, so the diagrams carry the latest official Azure icons) and Graphviz. Every Azure service is drawn with its `diagrams.azure` node; the Lyon data centre and the Antwerp warehouse use on-premises and generic nodes. Each script carries its own dependency block, so no separate installation is needed besides Graphviz.

```bash
brew install graphviz
uv run --with "diagrams>=0.25.1" python docs/architecture/high-level-design.py
uv run --with "diagrams>=0.25.1" python docs/architecture/low-level-design.py
uv run --with "diagrams>=0.25.1" python docs/architecture/low-level-design-exchange.py
```

Each command writes a PNG and an SVG next to the script, from any working directory.

**Generated outputs are committed (ES-38).** The PNG and SVG files are generated outputs: change the script, rerun it, and commit the script and both images together. The diagrams are not drawn by hand.

## Reconciliation 2026-12-01

The design was reconciled with the migration plan, the application-changes list, the Bicep and the cost estimate (`depth=quick`; ADRs stay Proposed). The table of items, sources, resolutions and files changed is **LLD section 17**. The headline changes: BACPAC is the copy method (DMS dropped unless a temporary SQL login is accepted, OPEN); the copy-time gate uses the slowest rehearsal copy; the cut-over target is Sunday 30 May 2027 (decision: Marc Dubois); `dbo.ExchangeFile` is created and seeded at cut-over; a visible Azure restore point is required before the 11:00 point of no return; rollback keeps order numbers; serverless in prd (option A2) is struck; `/health` must not query the database in `tst`; the HLD carries the priced verdict (base EUR 1,133, low 1,024, high 1,458 a month, PASS / PASS / MIXED against 1,350, portal cost not included). Three label collisions in the diagram scripts were removed. **Verification status (review fix F-04):** the scripts were syntax-checked and their class names checked against the library source 0.25.1; layout previews were made in scratch folders outside the repository from earlier versions of the scripts; the scripts were then rendered on 2026-12-03 (see "Render status"). See also "Review fixes 2026-12-01" below.

## Review fixes 2026-12-01

The review `azure-r1-review.md` was answered finding by finding; the table (finding, resolution, files) is **LLD section 17.6**. No content was removed and every ADR stays Proposed.

### Scope note (review fix F-01)

The request behind this folder was a **full-move plan for the release tagged `azure-r1`**, so the design covers the whole move. **`azure-r1` itself delivers the `tst` foundation (stories `US-AZ-001` to `US-AZ-025`, `docs/product/releases/azure-r1.md`).** The design **carries forward** data and integration to `azure-r2` and the `prd` build and cut-over to `azure-r3`. **That extension beyond the approved r1 is PROPOSED input for r2 and r3; it is not an approved change to the r1 release file** (`docs/product/` was not edited). **OPEN DO-26** (owner Lena Varga, with Ahmed Benali): decide whether the r2 and r3 release files adopt it (HLD sections 1 and 12).

## Render status

**Rendered on 2026-12-03.** The three scripts were run with `python3` from a virtual environment (Python 3.14, `pip install "diagrams>=0.25.1"`, which installed diagrams 0.25.1 and graphviz 0.20.3; Graphviz 16.1.1 `dot` on the PATH). Each wrote its PNG and SVG next to itself: `high-level-design`, `low-level-design` and `low-level-design-exchange`. The earlier `uv` route failed because `files.pythonhosted.org` was unreachable.

To regenerate (Graphviz installed, for example `brew install graphviz`):

```
python3 -m venv .venv-diagrams
.venv-diagrams/bin/pip install "diagrams>=0.25.1"
.venv-diagrams/bin/python docs/architecture/high-level-design.py
.venv-diagrams/bin/python docs/architecture/low-level-design.py
.venv-diagrams/bin/python docs/architecture/low-level-design-exchange.py
```

Do not commit the virtual environment. The SVG files embed their icons (the scripts call `embed_svg_icons.py` after rendering); without that step Graphviz links each icon by an absolute path inside the Python environment, and the SVG shows no icons once that environment is gone. Known cosmetic point: in the low-level picture a few edges pass close to node text. The earlier syntax and class-name checks (61 imported names, none missing against release 0.25.1) were not re-run separately; the successful render confirms every import resolves.

## Naming and folder conventions (differences from the plan, with reason)

- The plan (section 3) names the design files `orderdesk-azure-hld.md` and `orderdesk-azure-lld.md` and the diagram scripts `orderdesk-azure-hld.py` and `orderdesk-azure-lld.py`. **The request for this stage named `high-level-design.md`, `low-level-design.md`, `high-level-design.py` and `low-level-design.py`; those names are used.** The plan's validation commands for deliverables D2 and D3 must use the new names.
- The plan names decision records `docs/architecture/adr-nnn-<kebab-title>.md`. The request asked for the folder `docs/architecture/decisions/` with an index there. **The file-name pattern follows the plan; the folder follows the request** (see [decisions/README.md](decisions/README.md)).
- A second low-level script, `low-level-design-exchange.py`, was added because the network picture and the step-by-step exchange sequence do not fit one readable picture.
- The plan's list ADR-001 to ADR-014 is complete; **ADR-015** (CI/CD identity) and **ADR-016** (secrets and Key Vault) were added.
- The word "diagram" in this folder means the generated pictures only; no text-based diagram language is used (ES-38).

## What this stage did not do

Nothing was deployed, no command touched Azure, no resource was created (ES-27). Prices come from the cost manager's `docs/migration/cost-estimate.md`; this folder states none of its own except one arithmetic derivation labelled as such (ADR-002 decision 3). No Bicep was written here; the LLD is Bicep-friendly, not Bicep.
