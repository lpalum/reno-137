# AutoCAD LT · working sheets

Use the private S06 DWG for editing. Keep an untouched original. Generated layouts are blanks, not a replacement model. The [register](../schedules/drawings.csv) lists targets, not an issue set; blank revision means unissued. [Stage review](03-concepts.md) · [Delivery checks](04-delivery.md).

## Prepare a sheet

1. Run `make sheets`. Open `build/sheets/R137-LT.dxf` in LT and save a separate DWG or DWT. A3 and A1 landscape layouts share the `R137_TITLE_01` attributed block. `build/sheets/register.pdf` shows the draft A3 arrangement, not an LT plot. Regeneration replaces these local outputs.
2. In a working copy of S06, import the layout from that saved file using Layout → From Template. Duplicate and name it by sheet ID. Confirm drawing units in mm, model 1:1, no rescaling. Check for block/layer name conflicts; imported layers do not reset existing definitions.
3. Edit attributes: project, site, designer, drafter, checker, sheet, title, stage, purpose, paper, scale, ISO date, revision, change and status. Leave credits unconfirmed until agreed. Use P01 onward for internal reviews; roll earlier changes into prior rows and retain full history in the issue record. Keep NOT FOR CONSTRUCTION on review, pricing and council material. Do not use the example revision as an issued revision.
4. Make viewports on non-plot `A-VPORT`. Frame **only** the relevant plan, set the register scale and lock. With mm in both spaces use `1/100XP` for 1:100. If it does not fit, change paper or split the view. Add a scale bar per scaled view, view titles, demolition legend and verified north on plans. Mark unknown orientation explicitly during review. No inferred north arrow or scale bar on blank sheets.
5. Choose a local PDF plotter and matching landscape ISO page. Plot Layout at 1:1, no fit, monochrome with object lineweights. Check margins, attribute lengths, revision rows, viewport cropping and dash visibility. A 10,000 mm test line at 1:100 must print at 100 mm at actual size. Verify in LT before adopting a template. Confirm council-specific sheet, site, professional and submission requirements separately.

## Layer conventions

Use ByLayer. Proposed cut walls 0.50 mm; existing walls and roof 0.35; demolition dashed, doors, windows and sheet frame 0.25; fixtures, joinery, dimensions and text 0.18. Use at least 2.5 mm plotted notes. Check `PSLTSCALE=1` and regenerate. The S06 outer outlines appear on `A-WINDOWS`; isolate and verify them before treating them as site information. Never rely on colour alone. Label temporary work separately; deferred work is not included in the current price.

## Stage overlay and fieldwork

For the current five-group S06 arrangement only, run `uv run --locked python scripts/stage_review.py build/review/plan.dxf` with a local mm DXF conversion. The first review used LibreDWG 0.15; dynamic blocks may differ. `build/sheets/stage-review.pdf` compares flattened paths by translation with three front control points. The 0.1 mm rounding is for matching only, not survey accuracy. Verify changed paths in LT, especially coincident segments, omitted regions, hatch/line styles and block contents. Recheck registration on any revision. This cannot define demolition or quantities.

Print `build/sheets/V06.pdf` (four A4 faces). Keep marked copies private. Record the datum, sketch IDs, endpoints, photos and confidence per [V06](02-existing.md). Obtain safe survey observations of inaccessible ridges and hidden junctions. Reconcile plan diagonals and level closure before projecting openings and ground lines to elevations. Map roof planes, falls, valleys, chimneys, gutters and discharge points on A-101; check against both sections. Then compare roof retention and junctions at each stage with qualified structural and drainage designers. A-119 may be unnecessary if the final roof is achieved in Stage 1. Do not reuse E03 heights as measurements.
