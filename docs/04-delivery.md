# 04 · From brief to construction information

Work backwards from what a builder needs to price, coordinate and build the same scope. The following is a proposed plan, not a statement that any review has occurred. Confirm deliverables, responsible professionals and local requirements for this project.

| Stage | Produce | Move on when… |
| --- | --- | --- |
| 1 · Brief | Priorities, exclusions, cost ceiling and timing constraints | Owner confirms [D001](decisions.md). |
| 2 · Feasibility | Measured base, condition checks, planning advice, options and comparable estimates | Critical [site checks](02-existing.md) are resolved and owner selects a viable direction. |
| 3 · Developed design | Dimensioned plans, elevations, sections, furniture, material choices, structure and services strategy | Team reconciles interfaces and updated cost; owner accepts scope. |
| 4 · Documentation and pricing | Coordinated drawings, specifications, schedules, approval submissions and pricing scope | Review comments and tender queries are tracked; exclusions and price differences are understood. Pricing documents are not construction instructions. |
| 5 · Construction issue | Controlled package listed below | Applicable approvals are in place, blocking conflicts are closed and responsible professionals authorise release. |
| 6 · Site and handover | Queries, authorised changes, inspection records, as-built information, manuals and warranties | Changes are reconciled and handover records delivered. |

## Construction package checklist

Track each item as **missing / draft / reviewed / authorised / not applicable (reason)**. Start with missing unless evidence is linked.

- [ ] Cover, drawing register, scope, exclusions, revision history, project datum and set-out references.
- [ ] Survey, existing conditions, demolition, protection and temporary works requirements.
- [ ] Proposed site, floor and roof plans; elevations, sections, junctions, envelope, waterproofing and joinery details.
- [ ] Coordinated structural, drainage, plumbing, electrical, lighting, ventilation and other applicable consultant documents.
- [ ] Written specifications, room finishes, doors/windows, fixtures, equipment, selections and supply/install responsibilities.
- [ ] Applicable approvals, conditions, inspection points, review sign-offs and issue transmittal.
- [ ] Agreed PDF set plus editable files and structured schedules as contracted. Identify which document governs each use and resolve discrepancies before issue.

## Keep the data connected

Use stable IDs across drawings, schedules and exports. For example, a bathroom tagged `RM-04` on plan can reference fixture `FX-03` in the following schedules. These IDs are examples, not selections.

```csv
room_id,name,floor_finish,wall_finish,ceiling_finish,drawing_ref,status
```
```csv
fixture_id,room_id,description,quantity,unit,spec_ref,supplied_by,installed_by,status
```

For each issue, create a new `issues/YYYY-MM-DD-purpose-R01/` with a `manifest.csv` and the exact files sent. Never silently replace an issued file.

```csv
document_id,title,discipline,revision,purpose,status,issue_date,authorised_by,filename,supersedes
```

**Release check:** Open every export, confirm sheet scales and units, match revisions to the manifest, check room and fixture references, reconcile dimensions across disciplines and record recipients privately. Return conflicts to the responsible designer. Reissue corrections under a new revision and notify recipients.
