# 03 · Current house → staged renovation

[Owner direction D003–D004](decisions.md) · [Evidence S06](02-existing.md) · [Register](../schedules/drawings.csv) · [Drafting](drafting.md)

Develop one design. Use the existing plan in S06 as the working baseline, subject to field checks. Budget is an occupied interim state, not a competing design. Proposed is the intended end state. Neither is an instruction to build.

## Local 3D comparison

`make layouts` builds `build/layouts/compare.html` from the same [reviewed S06 DXF](../reference/cad/S06.dxf) as [EX01](02-existing.md#ex01--existing-house-review). npm installs the pinned viewer dependencies under `build/`. Open the generated HTML offline. Compare uses a shared camera; choose Rear rooms, Suite or Kitchen, then alternate Existing and Proposed at the same angle. CAD only shows translated source paths. GLB buttons export the full cutaways in metres, including linework, irrespective of visibility controls. The [review archive](../drawings/review/S06/) includes the standalone comparison and GLBs with editable linework. Keep raw conversions and unreviewed exports private.

This compares the existing house directly to the final D003 design, not the intermediate D004 stage or a demolition scope. The two groups share EX01's local axes, aligned floors and front corner after translation only. Source picks for wall faces, joinery and fittings are specific to this conversion. CAD blocks may be incomplete; REGION is omitted. The 1,100 mm cut, window markers, furniture heights, colours and fixture forms are illustrative. The existing kitchen cabinetry is absent from the CAD trace. The unlabelled dining rectangle is shown as a table; confirm its use, the adjoining joinery and the capacity of the laundry run in LT. Do not infer new wall scope from colours or price from these models. Roof, ceiling, structure and site constraints remain unresolved. The E03 website, EX01 IFC, schedules and pricing are not updated by this study.

## Stage review from the DWG

The following is a visual read of the five plan groups, not a measured takeoff. Confirm layer assignments, blocks and room uses in AutoCAD LT. The plain `demo` plan appears to show removal from Existing, **not** from Budget. Do not issue it as Stage 2 demolition.

| Area | Existing → Budget | Budget → Proposed: check before spending |
| --- | --- | --- |
| Front rooms and living (R02, R06) | Two front bedrooms and much of the living room appear retained; study gives way to rear suite. | Plot desks, storage and a quiet homework spot in both stages. Confirm any structural changes at the living opening. |
| Rear envelope and suite (R01, R05) | New rear bedroom and ensuite, altered openings and courtyard edge. | External outlines look similar. Overlay wall faces and openings; compare roof support, drainage, privacy, vehicle and yard access before fixing foundations or roof. |
| Family bathroom (R03) | Budget appears to retain the WC, bath and much of the bathroom partitioning. | Bath turns across the room, WC and basin shift and access changes. Price moving wastes, waterproofing and making good; compare with doing this once. Verify actual WC orientation against the E03 correction. |
| Laundry and circulation (R03) | Laundry fixtures appear along the hall near the bathroom. | Check door swings, usable folding space, connections and access while the family bathroom is closed. Avoid temporary joinery where the doorway changes. |
| Kitchen and dining (R04) | Opposing kitchen runs lead to rear doors. | Proposed adds a return or island near dining. Check service positions, occupied table, appliance doors and garden route before ordering cabinets. |

## Next decision: where to stop Stage 1

Overlay each pair using two unchanged front wall corners and a third independent check. Record deviations rather than stretching the plans. Mark retained, removed, temporary, deferred and new items separately. Trace safe occupied access and a functioning WC, shower and laundry during each changeover with the builder and plumber. Confirm whether occupation is feasible.

Ask for separate costs and durations for shared work, interim-only work, later removal/reinstatement and completion, including repeat preliminaries and time away. Compare their sum with doing Proposed once. Keep figures private. Reconcile drawings, services, fixture and finish schedules at each transition. E03, earlier models and cost tools are not coordinated with S06.

## History only

The [schematic alternatives](../visualization/viewer/layouts/index.html), [3D alternatives](../visualization/viewer/Reno.html) and [SketchUp studies](../cad/sketchup/) are superseded. Neither former A nor B represents a stage. The earlier no-addition comparison is also retired.
