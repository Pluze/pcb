# Staged PCB work with evidence

Use this reference when a task spans design decisions, file mutation, validation,
and delivery. Derive the next phase from the requested change and existing files;
do not ask the user to maintain another manifest.

## Phase contracts

| Phase | Input and decision | Executable boundary | Evidence before advancing |
| --- | --- | --- | --- |
| Intent | Required behavior, interfaces, fabrication and assembly limits | Read design contract and changed requirements | Accepted values, source references, unresolved consequential choices |
| Components | Existing BOM and exact package candidates | Search repository, then manufacturer/distributor | Dated MPN, pin/pad/orientation, ratings and sourcing evidence |
| Schematic | Pin-level topology and placed values | `pcb_workflow.py schematic-validate --design NAME` for topology-backed designs | Connectivity, ERC, geometry and rendered review; use native ERC for other schematics |
| Layout change | Verified netlist, project rules and mechanical constraints | One discovered native mutation batch or one closed-file edit batch | Changed components/nets, routing completeness and source readback |
| PCB review | Saved board plus sibling project/custom rules | `pcb_workflow.py pcb-review --design NAME` | DRC categories, unconnected count, input hashes, source integrity, SVG/PNG paths |
| Manufacturing | Accepted board and fabrication process | `pcb_workflow.py manufacturing-refresh --apply --design NAME` | Three-format batch replacement, layer mapping and freshness |
| Delivery | Intended batch and unresolved waivers | `pcb_workflow.py release-ready`, then governance Git gates | Scope-specific evidence, complete diff, coherent commit; authorized publication separately |

Commands are relative to `tools/pcbflow/kicad/scripts/`. `plan --for-goal
pcb-review` exposes the derived phase list without KiCad execution. A single-board
review may use `headless_pcb_review.py BOARD` directly; a wrapper is useful for
selection, multi-design fail-fast behavior and a common evidence receipt.

`release-ready` checks saved-design ERC and endpoint/value/footprint agreement,
the repository contract, manufacturing freshness, whitespace and repository growth.
Add component, visual and bench checks according to the changed artifact.

## Change impact

| Change | Revisit | Reuse only if still valid |
| --- | --- | --- |
| Resistor value / exact MPN | Calculation, ratings, availability, placed values, BOM; pin/package checks when identity changes | Geometry when package and connectivity are unchanged |
| Net or pin mapping | Topology, ERC, PCB synchronization, routing, DRC, exports | Unaffected component qualification |
| Placement / routing / copper | Mechanical constraints, routing, refill, DRC, renders, manufacturing | Unchanged circuit calculations |
| Project rule or custom rule | All affected DRC evidence, then fabrication checks | Render style and source documentation |
| Export convention | Parser/target mapping, contours, drill counts and freshness | Accepted source-board geometry |
| Presentation only | File validity and visual inspection | Electrical/manufacturing evidence |

Revalidate affected downstream evidence after a requirement change. Preserve unchanged evidence and keep transient engineering analysis in temporary storage. Resolve the failed phase before continuing.

## Snapshot and receipt contract

A PCB snapshot includes the same-basename `.kicad_pcb`, `.kicad_pro`, and optional
`.kicad_dru`. The review helper refuses a missing project and creates a fresh
workspace per invocation, preventing stale rules and old reports from passing.
For variants without a sibling project, explicitly stage the intended project
rules first; the helper does not guess which parent's rules apply.

The receipt includes status, input hashes, DRC category counts, source-integrity
result, artifact locations and coverage. Nonzero exit means failure. Warnings
remain visible and require interpretation against the design's documented waivers.
Inspect the returned images for placement and appearance acceptance.

Review snapshots include saved PCB geometry, sibling project/custom rules, `fp-lib-table` and project-local `.pretty` files. Stage hierarchical schematics, custom model trees and external project resources explicitly when a check requires them. Save editor changes before verification.

Review generates fresh temporary artifacts on every invocation. Manufacturing caching uses declared source/tool inputs. Keep verbose details in temporary storage and compact evidence in the receipt.

## Small interfaces, independent acceptance

- Use native KiCad/Konnect operations for geometry and exports; retain adapters
  only for isolation, transaction boundaries, rule preservation and evidence.
- Validate negative cases: missing project, malformed report, stricter project
  rules, stale workspace, missing output, failed child process and source change.
- Measure model-visible call counts, output size and wall time separately. Include the inputs and checks required to assess the result.
- Use both A/B orders and the same coverage. Measure manufacturing and interactive-placement tasks separately.
- Evaluate external dependencies in a pinned minimal trial with independent KiCad checks.

See the [tool guide](../../../../tools/pcbflow/README.md#verification-and-reference-tools)
for repeatable verification commands and external reference tools.

For routing versus build semantics, cleanup scope and transaction limits, see the
[Freerouting/build contract](../../kicad-pcb-layout/references/freerouting-build.md).

## Public composition

Use `./pcb check` to inspect saved schematic/PCB agreement and parts fields before
layout work. Use `./pcb finish --design NAME` for the common complete workflow, or
`./pcb finish --design NAME --candidate-only` for a human routing handoff.
`./pcb build` compiles all three manufacturing formats together. The
[tool guide](../../../../tools/pcbflow/README.md) owns command usage and architecture;
this reference owns phase evidence and change-impact decisions.
