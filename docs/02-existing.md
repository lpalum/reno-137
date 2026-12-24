# 02 · Existing conditions and evidence

## Source index

| ID | Source | Use and limits |
| --- | --- | --- |
| S01 | [2009 plan](../reference/floorplans/floorplan1-2009.png) | Historical reference. Check for later alterations. |
| S02 | [Other floor plan](../reference/floorplans/floorplan1.jpg) | Compare room relationships with S01. Date and accuracy unverified. |
| S03 | [Main photo](../reference/photos/main.jpg), [photo set](../reference/photos/), [map](../reference/maps/staticmap.jpeg) | Visual context only. Confirm location, direction and date before relying on an image. |
| S04 | [Layout study](../visualization/viewer/layouts/index.html) | Interpretation of the plans. Not a measured survey. |
| S05 | [3D house studies](../visualization/viewer/Reno.html), Existing scene only | Geometry source, not independent evidence of room sizes. |
| S06 | [S06 exchange DXF](../reference/cad/S06.dxf) from owner-supplied private AutoCAD LT DWG (revision unconfirmed) | Model space in mm: existing, demo - budget, demo, budget and proposed. Verify blocks in native CAD. Not a survey; reconcile with S07–S08. See [D004](decisions.md). |
| S07 | [Annotated floor plan · redacted](../reference/field-notes/S07-plan.jpg) | Owner confirms the handwritten measurements describe the existing house. The printed red alterations are proposals, not evidence of existing walls or fixtures. |
| S08 | [Roof and elevation sketches · metadata removed](../reference/field-notes/S08-elevations.jpg) | Rear elevation from the backyard (top), side profile and front gable (bottom). Exterior heights measured from local ground, not finished floor. Confirm individual endpoints. |

Do not assume `demo` shows removals from Budget. It appears to start from existing conditions. Overlay Budget and Proposed before defining second-stage demolition. E03 and the earlier option models have not been reconciled with S06.

## Handwritten field notes · S07–S08

[Transcription CSV](../data/field-notes.csv) · All entries are unverified estimates. `clear` and `tentative` describe legibility, not accuracy. Lengths assumed mm and angles degrees. Measurement date, method, observer, checker and datum unknown. Original photos remain private with GPS metadata; repository copies have metadata removed and handwritten personal names masked. Some marginal notes are unresolved. No lengths scaled from images. The S07 note appears to include frames and mouldings in door/window dimensions; confirm before comparing with clear openings.

- Rear chains: 848 + 1,930 + 715 = 3,493 mm and 2,090 + 1,025 + 2,345 = 5,460 mm. Side chain: 6,690 + 7,850 + 1,300 = 15,840 mm. Arithmetic supports the readings, not the endpoints. The rear faces may be offset; do not combine as one building width.
- P30–P32 total 5,152 mm vs P23 at 5,140 mm. Check finishes and endpoints before reconciling the 12 mm difference. P01 at 5,410 mm and E07 at a possible 5,460 mm are on different faces. Check against the working plan separately.
- **Owner clarification 2026-12-24:** The S07 cross/circle marks floor-to-ceiling heights (P04, P13, P15, P25, P28, P35, P40). The upper S08 elevation looks at the rear from the backyard; the lower sketch shows the front gable. This confirms meanings, not individual readings. P04 and P25 remain tentative. Room heights do not establish wall heads or a common floor level.
- **Owner clarification 2026-12-24:** S07 measures the existing house. E31 is a 600 mm eave overhang at the illustrated detail only. S08 exterior heights use local ground level. E28 is a relative roof rise, not a ground-to-ridge height. For the longitudinal section, tie ground at the front and rear measurement points to one finished floor benchmark and record any internal floor steps. Do not assume level ground.
- Resolve competing pitch notes by roof plane. Do not apply 30° universally or use E14 as window height without a head/sill check. EX01 is an internal review, not validation of these readings.

## EX01 · Existing house review

**2026-12-24 / [review snapshot](../drawings/review/EX01/) / not for construction.** This is the working comparison for the existing house, not an update to the E03 publication. `make ex01` writes disposable files to `build/ex01/`. Preserve markup separately. Open `existing.pdf`, one of the five sheet-numbered DXFs (flattened annotated model space, not LT layouts), `existing.html`, `spaces.ifc` or `reconciliation.csv`. No issue or approval is implied by the study code in the [register](../schedules/drawings.csv).

- **Inputs and authority:** S06 remains the working plan; do not edit generated files as masters. The private DWG and raw LibreDWG 0.15 conversion contain identifying metadata. `scripts/cad_exchange.py` → `clean_conversion()` transferred geometry only to a fresh R2013 mm DXF, discarding external dependencies, raw metadata and two REGION entities. The reviewed S06 file retains the five groups at their original offsets. Rebuilds check its digest; EX01 also checks the original if present. The DWG remains the editing authority. A different conversion or revision requires reviewing the existing-group bounds, picks, room profiles and elevations, not just replacing the hashes. Geometry is hand-selected from S06; blocks are decomposed, curves flattened and REGION omitted. Verify native blocks, side windows and kitchen fittings in LT. Do not assume missing geometry means absence on site.
- **Coordinates:** S06 front-left outside wall corner is the local plan origin; +X right looking in from the street, +Y to lane, +Z up. North and survey coordinates unknown. Model units mm. Local floors aligned at zero for comparison only. S08 ground references remain independent. The E03 origin was different. Do not overlay by world coordinates.
- **A-100:** 41 paired comparisons, 26 equal numerically and 15 different. Recheck frontage P01 (+60.5 mm CAD minus note; verandah vs wall), second bedroom depth P12 (+57 mm), study width P26 (−16 mm) and E26 (+72 mm assuming street to study rear). E07 closes overall but E09/E10 exchange 20 mm. Resolve frame conventions, finishes and endpoints before moving walls. Unpaired lengths are listed separately in the same CSV; angles remain in the field register.
- **A-300 and IFC4:** three longitudinal cuts show clear heights, not structural sections. Seven generated IfcSpace volumes use selected clear faces and S07 heights. RM01–RM05 follow the room names, not E03 element identity. WET includes internal subdivisions and WING extends the kitchen height across dining as a visual proxy. No rear passage volume, wall solids, roof, foundations or quantities. IDs are stable within this separate space study. The browser cutaway lifts S06 wall lines to an illustrative 1,100 mm only. The viewer is not an IFC editor.
- **A-200 / A-201 / A-101:** partial front, rear and side controls and roof evidence, not complete elevations or roof design. Front gable rise is detached from uncertain supports. Neither recorded angle pair projects E15–E16 to the 3,493 mm rear wall width under the full-slope interpretation. Check which planes the readings describe, eave endpoints, pitch reference and actual ridge position. Tie front and rear ground observations to finished floors, check floor steps, side openings, roof junctions, stacks and drainage before closing the envelope. V01, V02 and V06 remain open.

E03 sheets, IFC, website views and quantities have not been reconciled to EX01. Budget and Proposed are excluded. Do not transfer this geometry to pricing, demolition or proposed work without resolving discrepancies and technical review.

## E03 · Existing house and site study

Run `make existing` from the root. Open `build/existing/existing.pdf` for seven A3 sheets (floor plan, site and roof, elevations, photo record, field worksheet, two sections and a palette), `existing.html` for the existing-only interactive view, `existing.ifc` for the BIM study, `existing.dxf` for the layered plan and `rooms.csv` for the nine floor zones. Regeneration replaces these local files. Keep annotated copies separately.

- **Owner review of E01:** The arrangement is accurate with one correction: the RM05 door swings into the study, not into RM06. The study was partitioned from the hall after the 2009 plan and is now a distinct room. E01a corrects the generated IFC, DXF and PDF, leaving the original S05 viewer unchanged.
- **RM07 correction after E03 publication:** Owner confirms the WC backs onto the same wall as the tub, beyond the bath. The pan faces across the room parallel to the rear window wall, 90° clockwise from S05. Verify the centreline offset and fixture dimensions on site.
- **Still to measure:** S02 labels the study 2.1 × 4.1 m; S05 has a 2.4 × 4.3 m floor patch. The owner confirmed the illustrated hinge at the living-room end in E01a. Check finished dimensions, partition position, leaf width and clear opening. Other swings remain indicative.
- **Coordinates:** Local assumed origin at the front-left floor patch corner, finished floor level zero. +X right on sheet, +Y toward lane, +Z up. North appears approximately left on S02; true bearing, boundaries and levels are not surveyed. DXF units mm. Listing labels are not used to rescale the scene.
- **Scope:** S05 floor patches are not clear room areas. Walls are separate overlapping segments, door leaves and glass are indications, and lintel boxes do not establish actual structure. E02 adds schematic fixtures, window trim, roof solids, chimneys, verandah and site context. Elevations are simplified projections of S05, not measured façades. The interactive view retains S05 furniture, vehicles and landscaping for context only. No surveyed boundaries, concealed structure or services. Do not use for quantities or set-out. IFC IDs follow source names and instance order; reconcile IDs before reordering source parts.

### E03 review guide

Run `make perspectives` to rebuild the package and capture eight views in `build/existing/views/` and a two-page `perspectives.pdf`. This optional target uses installed Google Chrome and an isolated Playwright package via uv. In `existing.html`, choose Street, Bedroom, Living, Dining, Kitchen or Bath. Cutaway restores the exterior orbit. Trees and the front fence are hidden in the street preset to expose the façade. Loose furniture, weatherboard courses and individual surface details are visual aids, not scheduled BIM components.

- **Section A:** X = 3,000 mm from the local origin through both bedrooms, living and rear hall. **Section B:** Y = 13,500 mm through study, rear hall, bath and dining. Both use the S05 wall head of +2,700 mm above assumed FFL, **not a measured ceiling height**. No roof framing or footing details are represented.
- **Detail sources:** S02 floor-plan symbols and S03 photos inform the two diagonal fireplace studies, selected trim profiles, kitchen return, vanity opposite the bath, shower screen and colour key. Added geometry, material names, section heights and all finish colours are provisional. Original files are unchanged.

### Reconcile before detailing

- S02 and `image2.jpg` / `image6.jpg` indicate fireplaces. Record hearths and chimney breasts separately; the roof stacks in S05 do not establish flue routes or fireplace locations.
- S02 shows a robe alongside the entry in the front bedroom; S05 places it on the dividing wall. The E03 plan retains S05 robe positions for review, not as verified joinery.
- `image3.jpg` shows cabinetry on both sides of the kitchen. E03 adds the opposing return to S05. Check the return bench, fridge, sink, appliance positions and clearances. Confirm the relocated vanity against the actual bathroom.
- `main.jpg` supports a street gable, paired chimneys and a verandah. S05 pitches, rear roof intersections, eaves and verandah profile require additional views and measurements.

## Site checks

All open. For each result record **value and units, endpoints or datum, source ID, date, method, who checked it and status** (estimated / measured / verified). Link a marked-up sketch. Keep conflicting readings until reconciled.

| ID | Evidence needed | Decision affected |
| --- | --- | --- |
| V06 | Partial notes received (S07–S08). Verify wall offsets, ground, eaves and ridge heights relative to a common floor datum, overhangs, opening heads and sills. | Roof plan and elevations |
| V01 | Confirm boundaries, orientation, levels, yard depth and buildable area with an appropriate survey. S04 flags 7.1 m as yard depth, not lot width. Do not use either interpretation for set-out. | Whether an addition fits |
| V02 | Measure rear rooms, wall thicknesses, living–dining opening, courtyard wall and doors from common reference points. | Kitchen, furniture and circulation |
| V03 | Plot parked car, lane access, clearances and proposed rear threshold levels. | Parking versus outdoor living |
| V04 | Locate drains, water, power and existing structure; have relevant specialists assess reuse and alterations. | Wet-area costs and openings |
| V05 | Confirm jurisdiction, planning controls, easements, approval pathway and any required investigations with the project team. | Scope and programme |

Use millimetres for dimensions and square metres for areas. Never scale the agent plans, viewer or screenshots for construction.
