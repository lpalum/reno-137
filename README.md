# Reno 137 · Home renovation

**Stage: one selected design · feasibility and staging · Not for construction**

We're exploring how to add a primary suite, separate the bathroom and laundry, and connect cooking, dining and outdoor space without losing what works in the house. Compare the current house with one AutoCAD LT design: Budget (Stage 1) leads to Proposed (Stage 2). The working DWG is private; the scope and timing of each stage are not fixed.

## Project desk

- **AutoCAD LT:** [Download the complete ZIP](drawings/review/R137-LT.zip) or [open the DXF folder](cad/dxf/S06/). Extract first, open `plans/A-120.dxf` for Proposed, then Save As a new DWG. [LT instructions](cad/dxf/S06/README.md).
- **Library:** [Review sets and models](drawings/review/README.md) · [combined S06 DXF](reference/cad/S06.dxf) · [field sketches](reference/field-notes/) · [selections](schedules/selections.csv).
- **Portal:** run `make preview-pages` then open [Project desk](http://127.0.0.1:8137/project.html). Filter the register by stage or DXF availability. No plans are authorised for construction.

## Start here

1. [Review the purpose and brief](docs/01-brief.md). Mark the priorities and identify what we would trade to stay within budget.
2. [Review the stage transition](docs/03-concepts.md) and [drawing register](schedules/drawings.csv). Run `make sheets` for [AutoCAD LT layouts and the field worksheet](docs/drafting.md).
3. [Check the evidence](docs/02-existing.md) and [decisions D003–D004](docs/decisions.md). Initial measurements are in. Check the [EX01 existing-house review](docs/02-existing.md#ex01--existing-house-review) against site before developing the roof.
4. [Track the path to construction](docs/04-delivery.md). The eventual deliverable is a coordinated, reviewed set of documents and data, not just a model.

## Where things live

| Location | Purpose |
| --- | --- |
| [docs/](docs/) | Working brief, evidence, option comparison, decisions and delivery plan. Update these as the project changes. |
| [reference/](reference/) | Original [plans](reference/floorplans/), [photos](reference/photos/) and [map](reference/maps/). See the [source index](docs/02-existing.md) before relying on them. |
| [visualization/viewer/](visualization/viewer/) | Superseded 2D and 3D studies. The [archived ZIP](visualization/viewer/archive/Reno.html.zip) is a snapshot, not the working copy. |
| [cad/sketchup/](cad/sketchup/) | Historical models, [street preview](cad/sketchup/preview-detailed-street.png), [Option B cutaway](cad/sketchup/preview-detailed-cutaway-option-b.png) and historical backups. |
| [AGENTS.md](AGENTS.md) | Instructions for assistants working on the project. |

Historical only — open the superseded studies on macOS from the repository root:

```sh
open visualization/viewer/layouts/index.html visualization/viewer/Reno.html
```

## Compare Existing and Proposed locally

Run `make layouts` with Node/npm, uv and the [reviewed S06 exchange](docs/02-existing.md#ex01--existing-house-review). Open `build/layouts/compare.html` directly in a WebGL browser. The [layout comparison](docs/03-concepts.md#local-3d-comparison) is self-contained after generation. It is not part of Pages.

## Local existing-house review

`make ex01` reads the checked-in S06 exchange. `make lt` regenerates aligned drawing candidates under `build/lt/`. Open `build/ex01/existing.html` for the CAD cutaway and seven clear-height volumes or `build/ex01/existing.pdf` for five A3 review sheets. The roof and elevations are partial evidence diagrams. EX01 is separate from the historical E03 viewer. [Review copies](drawings/review/EX01/) are available without regeneration.

## Companion website

Run `make preview-pages` and open [the local website](http://127.0.0.1:8137/) to compare Existing and Proposed in 3D and explore the separate E03 room tour and drawings. The homepage uses simplified cutaways without raw CAD paths or export controls. The desk links to repository downloads, including editable geometry. This works from the checked-in snapshot without installing CAD software. [GitHub Pages setup and publication checklist](docs/website.md). Publishing is a separate, manual action.

## BIM workbench

Run `make check` from the repository root with [uv](https://docs.astral.sh/uv/) and Make installed. It restores the locked environment, creates the workspace, generates a synthetic IFC, DXF and CSV under `build/demo/`, and runs the tests. [Setup, desktop tools and verification](docs/workbench.md).

`make setup` creates the working directories locally. Git tracks their contents once added, not empty folders.

```text
reference/    floorplans/  photos/  maps/  surveys/  services/
data/         measurements and design parameters
bim/          existing/  concepts/  proposed/  components/
cad/          sketchup/  freecad/  dxf/  details/
drawings/     existing/  demolition/  proposed/  elevations/  sections/  details/
visualization/ blender/  renders/  glb/  viewer/
scripts/      generators and exporters; checks live in tests/
schedules/    rooms.csv  finishes.csv  fixtures.csv
reviews/      coordination/  approvals/          # review notes and references
issues/       YYYY-MM-DD-purpose-R01/            # frozen packages with a manifest
```

**Public repository.** Keep private surveys, contacts, quotes, signatures, access details and unredacted approvals in controlled storage. Reference them by neutral ID here. The directory plan applies to the private project files too; a construction package need not be public.
