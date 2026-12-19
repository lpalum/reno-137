# Working on Reno 137

This is a residential design record, not just a website. Help the owner move from intent to a coordinated construction package without confusing proposals with instructions to build.

## Before editing

1. Read `README.md`, `docs/01-brief.md` and `docs/decisions.md`. Check `git status --short`; preserve unrelated work.
2. For geometry, consult `docs/02-existing.md` and the referenced evidence. For options, read `docs/03-concepts.md`. For releases, read `docs/04-delivery.md`.
3. Identify the requirement, check or decision affected. If evidence conflicts, document the conflict and what would resolve it. Do not silently pick a dimension or invent an owner preference.

## Maintain the record

- Put desired outcomes in the brief, observations and measurement provenance in existing conditions, alternatives in concepts, and explicit decisions in the register. Link rather than duplicate. Update the README when stage or navigation changes.
- Keep IDs stable. Use ISO dates, mm for lengths and m² for areas. Label estimates and assumptions. Never derive construction dimensions from pixels, listing plans or rendered geometry.
- Separate owner acceptance, technical review, statutory approval and authorisation to build. Never claim any of these without evidence. Surface unresolved issues and refer specialist decisions to qualified project professionals.
- When a change affects scope, identify consequences for cost, timing, drawings, models and schedules. List stale outputs that could not be regenerated. Do not mark them coordinated.

## Protect files and privacy

- Treat the repository as public. Check filenames, metadata and content before staging. Keep sensitive records and exact financial details outside Git. Do not publish, change visibility or send files without authorisation.
- Preserve original evidence, historical backups and issued packages. Do not move existing entry points without checking links and agreeing a migration. Do not overwrite `.skp` binaries with text tools.
- Under `visualization/viewer/`, `Reno.html` contains large embedded geometry. Avoid wholesale reformatting. `archive/Reno.html.zip` is a separate snapshot; do not assume it matches after edits. Use `layouts/index.html` for the schematic comparison. Treat `cad/sketchup/` as legacy studies, not measured geometry.

## BIM and CAD workflow

- Follow `docs/workbench.md`. Use `uv run --locked` and `make check`; update `pyproject.toml` and `uv.lock` together via uv. Keep Blender and FreeCAD embedded Python environments separate.
- Use IFC4 for new studies unless the team agrees otherwise. Record origin, axes, north, levels and units before modelling real conditions. Check the API unit contract: geometry inputs may be metres even when drawing units are mm.
- For each real element choose one authority: editable IFC or a generator and its inputs. Preserve IFC GlobalIds across revisions, separate existing from proposed and never overwrite manual edits by regenerating. The synthetic fixture is disposable, not a baseline.
- Validate exports by reading them back and checking units, geometry and IDs. Keep temporary outputs under `build/`; do not issue demo data.

## Before handing back

- Check relative links, filenames and references to requirement and decision IDs. Run `git diff --check` and inspect `git status --short`, including new files.
- For viewer changes, open the affected HTML in a browser and check Existing, A and B, labels, navigation and console errors. For model changes, check exported views against the source. Report any checks you could not run.
- For schedule or issue changes, check unique IDs, cross-references, units, revisions and the manifest. Correct issued material only through a new revision.
- Summarise what changed, what remains uncertain and the next decision needed. Do not commit or push unless requested.
