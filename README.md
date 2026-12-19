# Reno 137 · Home renovation

**Stage: brief and concept exploration · Not for construction**

We're exploring how to add a primary suite, separate the bathroom and laundry, and connect cooking, dining and outdoor space without losing what works in the house. These are **draft goals**. The first decision is what the renovation must achieve, not where to put the walls.

## Start here

1. [Review the purpose and brief](docs/01-brief.md). Mark the priorities and identify what we would trade to stay within budget.
2. [Compare the three approaches](docs/03-concepts.md). Open [the schematic plans](visualization/viewer/layouts/index.html) and [the 3D house studies](visualization/viewer/Reno.html) locally in a browser. GitHub displays the HTML source, not the interactive views.
3. [Check what we actually know](docs/02-existing.md) and [record decisions](docs/decisions.md). The study favours B; no option is recorded as approved.
4. [Track the path to construction](docs/04-delivery.md). The eventual deliverable is a coordinated, reviewed set of documents and data, not just a model.

## Where things live

| Location | Purpose |
| --- | --- |
| [docs/](docs/) | Working brief, evidence, option comparison, decisions and delivery plan. Update these as the project changes. |
| [reference/](reference/) | Original [plans](reference/floorplans/), [photos](reference/photos/) and [map](reference/maps/). See the [source index](docs/02-existing.md) before relying on them. |
| [visualization/viewer/](visualization/viewer/) | 2D and 3D concept studies. The [archived ZIP](visualization/viewer/archive/Reno.html.zip) is a snapshot, not the working copy. |
| [cad/sketchup/](cad/sketchup/) | Original models, [street preview](cad/sketchup/preview-detailed-street.png), [Option B cutaway](cad/sketchup/preview-detailed-cutaway-option-b.png) and historical backups. |
| [AGENTS.md](AGENTS.md) | Instructions for assistants working on the project. |

To open both studies on macOS from the repository root:

```sh
open visualization/viewer/layouts/index.html visualization/viewer/Reno.html
```

## Companion website

Run `make preview-pages` and open [the local website](http://127.0.0.1:8137/) to review the curated E03 drawings, perspectives and interactive house model. This works from the checked-in snapshot without installing CAD software. [GitHub Pages setup and publication checklist](docs/website.md). Publishing is a separate, manual action.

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
