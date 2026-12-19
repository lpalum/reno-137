# 02 · Existing conditions and evidence

## Source index

| ID | Source | Use and limits |
| --- | --- | --- |
| S01 | [2009 plan](../reference/floorplans/floorplan1-2009.png) | Historical reference. Check for later alterations. |
| S02 | [Other floor plan](../reference/floorplans/floorplan1.jpg) | Compare room relationships with S01. Date and accuracy unverified. |
| S03 | [Main photo](../reference/photos/main.jpg), [photo set](../reference/photos/), [map](../reference/maps/staticmap.jpeg) | Visual context only. Confirm location, direction and date before relying on an image. |
| S04 | [Layout study](../visualization/viewer/layouts/index.html) | Interpretation of the plans. Not a measured survey. |
| S05 | [3D house studies](../visualization/viewer/Reno.html), Existing scene only | Geometry source, not independent evidence of room sizes. |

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
| V01 | Confirm boundaries, orientation, levels, yard depth and buildable area with an appropriate survey. S04 flags 7.1 m as yard depth, not lot width. Do not use either interpretation for set-out. | Whether an addition fits |
| V02 | Measure rear rooms, wall thicknesses, living–dining opening, courtyard wall and doors from common reference points. | Kitchen, furniture and circulation |
| V03 | Plot parked car, lane access, clearances and proposed rear threshold levels. | Parking versus outdoor living |
| V04 | Locate drains, water, power and existing structure; have relevant specialists assess reuse and alterations. | Wet-area costs and openings |
| V05 | Confirm jurisdiction, planning controls, easements, approval pathway and any required investigations with the project team. | Scope and programme |

Use millimetres for dimensions and square metres for areas. Never scale the agent plans, viewer or screenshots for construction.
