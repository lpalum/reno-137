# Reno 137 · AutoCAD LT exchange · S06

**Review only — not for construction.** Open a DXF directly in AutoCAD LT, run AUDIT on a working copy, use Zoom Extents in Model and Save As a new DWG. Do not overwrite the author's original DWG or these snapshots. Units are mm; model space 1:1. No xrefs, plug-ins or custom fonts required. Native LT testing and plot review pending.

| File | Purpose |
| --- | --- |
| `A-100.dxf` | Existing house, editable linework (not the annotated EX01 sheet) |
| `A-110.dxf` | Existing to Budget demolition study only |
| `A-115.dxf` | Budget interim plan |
| `A-120.dxf` | Proposed final plan — start here for the end layout |
| `SK-D.dxf` | Source labelled “demo”. Baseline unconfirmed; **not** Budget to Proposed demolition (A-118). |
| `R137-LT.dxf` | Blank A3 and A1 title block layouts, no plan |

The five plans share the same front-left outside corner at 0,0. +X right facing the house, +Y toward the lane. Overlay at 0,0, rotation 0, scale 1. Check the front window width of 1,900 mm against the existing CAD, not as a site measurement. The group captions and outer rectangles are excluded from single plans; they remain in the combined S06 source. Do not treat the outlines as surveyed boundaries.

A3 target 1:100, A1 target 1:50, both landscape. Edit title attributes; check plot device, printable margins, locked viewport, paper units, ByLayer weights and demolition dashes. Plot Layout at 1:1 without Fit. Check 10,000 model mm prints at 100 mm on A3. Confirm scale and line visibility with a test plot.

These AutoCAD 2013 ASCII DXFs are editable **derivatives**. Blocks have been exploded; dynamic actions, source metadata, two unsupported REGION entities and original sheet settings are not carried over. Compare fixtures, door swings, wall classifications and windows with the original in LT. The working DWG governs edits; none of these files establishes approved scope or verified dimensions.

In the ZIP, `source/` contains the combined five-group DXF at its original offsets, `plans/` the aligned plans and template, `EX01/` annotated model-space review diagrams (A-100 here is the check sheet), and `review/` the register, overlays and blank worksheet. The EX01 roof plan and elevations are partial evidence only. Use the CSV register to check drawing availability, not as an issue manifest.
