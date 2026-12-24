"""EX01: local S06/S07/S08 existing-condition review. No E03 geometry."""

import csv
import hashlib
import json
import math
import uuid
from pathlib import Path

import ezdxf
from ezdxf import disassemble, path
import ifcopenshell.geom
import ifcopenshell.util.unit
from ifcopenshell.api import aggregate, context, geometry, project, root, unit
from scripts.ex01_sheets import NOTICE, sheets

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build/ex01"
SOURCE = ROOT / "reference/cad/S06.dxf"
# Picks refer to the reviewed clean exchange. Validate the private DWG too if present.
SHA = "3017ac9e1abbf64551d0c0c2857d0929fe9f088b9c0bc9ef6ecace05b34d9053"
DWG_SHA = "a887bfa6b9f05de52b51df6b7f588ff1f54fde595fb05795ad639e36ea77cad0"


def source():
    originals = list((ROOT / 'drawings').glob('*.dwg'))
    if originals and not any(hashlib.sha256(p.read_bytes()).hexdigest() == DWG_SHA for p in originals):
        raise ValueError(
            "No matching S06 original. Reconcile the new DWG before rebuilding."
        )
    if not SOURCE.exists() or hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SHA:
        raise ValueError(
            "Expected reviewed S06 conversion reference/cad/S06.dxf. Re-identify controls on any new export."
        )
    doc = ezdxf.readfile(SOURCE)
    assert doc.units == 4
    curves, picks = [], set()
    # Local front left outer corner. Round conversion noise only, not site precision.
    for e in disassemble.recursive_decompose(doc.modelspace()):
        if e.dxftype() in ("TEXT", "REGION"):
            continue
        pts = [
            (round(v.x - 0.2686427971, 2), round(v.y - 372.6217110031, 2))
            for v in path.make_path(e).flattening(1)
        ]
        if pts and all(-1 <= x <= 8954 and -1200 <= y <= 18443 for x, y in pts):
            curves.append((e.dxf.layer, pts))
            picks.update(pts)
    assert {(0, 0), (5470.5, 0), (8953, 18442), (5460, 15912), (1677.5, 147)} <= picks
    return curves, picks


def field():
    with (ROOT / "data/field-notes.csv").open() as f:
        return {r["id"]: r for r in csv.DictReader(f)}


# (annotation, description, S06 pick, S06 pick, dimension axis). Not all endpoints
# have the same finish/frame convention. A match is not independent verification.
CHECKS = [
    ("P01", "Front outside vs verandah", (0, 0), (5470.5, 0), "x"),
    ("P02", "Front bedroom width", (1677.5, 147), (5323.5, 147), "x"),
    ("P03", "Front bedroom depth", (1677.5, 147), (1677.5, 3771), "y"),
    ("P05", "Front chimney return", (1677.5, 3771), (4240.5, 3771), "x"),
    ("P06", "Front fireplace diagonal", (4240.5, 3771), (5323.5, 2700), "xy"),
    ("P07", "Front side wall", (5323.5, 147), (5323.5, 2700), "y"),
    ("P08", "Front window", (2533.5, 0), (4433.5, 0), "x"),
    ("P09", "Window to inner corner", (4433.5, 147), (5323.5, 147), "x"),
    ("P11", "Second bedroom width", (1677.5, 3891), (5323.5, 3891), "x"),
    ("P12", "Second bedroom depth", (1677.5, 3891), (1677.5, 7555), "y"),
    ("P14", "Hall width", (207.5, 147), (1557.5, 147), "x"),
    ("P16", "Hall to first door", (1557.5, 147), (1557.5, 2429), "y"),
    ("P17", "Bedroom door 1", (1557.5, 2429), (1557.5, 3379), "y"),
    ("P18", "Between doors", (1557.5, 3379), (1557.5, 6205), "y"),
    ("P19", "Bedroom door 2", (1557.5, 6205), (1557.5, 7155), "y"),
    ("P21", "Front inside to living rear", (207.5, 147), (207.5, 11325), "y"),
    ("P22", "Courtyard-side length", (5470.5, 0), (5470.5, 9960), "y"),
    ("P23", "Living width", (207.5, 11325), (5347.5, 11325), "x"),
    ("P24", "Living depth", (207.5, 7675), (207.5, 11325), "y"),
    ("P26", "Study clear width", (194.5, 11445), (2271.5, 11445), "x"),
    ("P27", "Study depth", (194.5, 11445), (194.5, 15710), "y"),
    ("P30", "Living rear first run", (207.5, 11325), (2407.5, 11325), "x"),
    ("P31", "Living rear opening", (2407.5, 11325), (3417.5, 11325), "x"),
    ("P32", "Living rear last run", (3417.5, 11325), (5347.5, 11325), "x"),
    ("P33", "Wet area overall depth", (3571.5, 11445), (3571.5, 15710), "y"),
    ("P34", "Wet area width", (3571.5, 11445), (5485.5, 11445), "x"),
    ("P37", "Kitchen vs tiled width", (5587.5, 18242), (8697.5, 18242), "x"),
    ("P41", "Dining full width", (5587.5, 18242), (8697.5, 18242), "x"),
    ("P42", "Wing inside incl. return", (5587.5, 10082), (5587.5, 18242), "y"),
    ("E01", "Rear left face", (5460, 18442), (8953, 18442), "x"),
    ("E02", "Rear left window offset", (8105, 18442), (8953, 18442), "x"),
    ("E03", "Rear left frame lines", (6175, 18442), (8105, 18442), "x"),
    ("E04", "Rear window to junction", (5460, 18442), (6175, 18442), "x"),
    ("E07", "Rear right face", (0, 15912), (5460, 15912), "x"),
    ("E08", "Junction to door", (3370, 15912), (5460, 15912), "x"),
    ("E09", "Rear door", (2365, 15912), (3370, 15912), "x"),
    ("E10", "Rear door to corner", (0, 15912), (2365, 15912), "x"),
    ("E11", "Study window", (234.5, 15912), (2176.5, 15912), "x"),
    ("E12", "Study window to corner", (0, 15912), (234.5, 15912), "x"),
    ("E22", "Rear projection", (5460, 15912), (5460, 18442), "y"),
    ("E26", "Street to study rear?", (0, 0), (0, 15912), "y"),
]


def compare(picks, rows, out):
    values = {}
    with (out / "reconciliation.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "id",
                "comparison",
                "from_xy_mm",
                "to_xy_mm",
                "axis",
                "cad_mm",
                "note_mm",
                "cad_minus_note_mm",
                "reading",
                "review",
            ]
        )
        for key, name, a, b, axis in CHECKS:
            if a not in picks or b not in picks:
                raise ValueError((key, a, b))
            assert axis == "xy" or (a[1] == b[1] if axis == "x" else a[0] == b[0])
            n = round(math.dist(a, b), 1)
            delta = round(n - float(rows[key]["value"]), 1)
            values[key] = (n, delta)
            w.writerow(
                [
                    key,
                    name,
                    a,
                    b,
                    axis,
                    n,
                    rows[key]["value"],
                    delta,
                    rows[key]["reading"],
                    "check endpoints" if delta else "same number only",
                ]
            )
        for key, r in rows.items():
            if key not in values and r["unit"] == "mm":
                w.writerow(
                    [
                        key,
                        r["location"] + " / " + r["annotation"],
                        "",
                        "",
                        "",
                        "",
                        r["value"],
                        "",
                        r["reading"],
                        "not paired",
                    ]
                )
    return values


# S06 clear-face profiles. Cross-room zones intentionally omit wall recesses.
def rect(x, y, u, v):
    return [(x, y), (u, y), (u, v), (x, v)]


def zones(rows):
    footprints = [
        ("RM01", "Hall", "P15", rect(207.5, 147, 1557.5, 7555)),
        (
            "RM02",
            "Front bedroom",
            "P04",
            [
                (1677.5, 147),
                (5323.5, 147),
                (5323.5, 2700),
                (4240.5, 3771),
                (1677.5, 3771),
            ],
        ),
        ("RM03", "Second bedroom", "P13", rect(1677.5, 3891, 5323.5, 7555)),
        (
            "RM04",
            "Living",
            "P25",
            [
                (207.5, 7675),
                (4232.5, 7675),
                (5347.5, 8937),
                (5347.5, 11325),
                (207.5, 11325),
            ],
        ),
        ("RM05", "Study", "P28", rect(194.5, 11445, 2271.5, 15710)),
        ("WET", "Wet area incl. WC", "P35", rect(3571.5, 11445, 5485.5, 15710)),
        (
            "WING",
            "Kitchen + dining proxy",
            "P40",
            [
                (5587.5, 10082),
                (8121.5, 10082),
                (8121.5, 10629),
                (8697.5, 10629),
                (8697.5, 18242),
                (5587.5, 18242),
            ],
        ),
    ]
    return [
        dict(
            id=i,
            name=name,
            ref=k,
            poly=p,
            height=int(rows[k]["value"]),
            reading=rows[k]["reading"],
        )
        for i, name, k, p in footprints
    ]


def guid(name):
    return ifcopenshell.guid.compress(
        uuid.uuid5(uuid.NAMESPACE_URL, "reno137/S06/space-study/" + name).hex
    )


def volume_model(items, out):
    f = project.create_file(version="IFC4")

    def new(kind, name):
        obj = root.create_entity(f, ifc_class=kind, name=name)
        obj.GlobalId = guid(name)
        obj.Description = NOTICE
        return obj

    parent = new("IfcProject", "S06 volume study")
    unit.assign_unit(f)
    ctx = context.add_context(f, context_type="Model")
    body = context.add_context(
        f,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=ctx,
    )
    for kind, name in [
        ("IfcSite", "Local only"),
        ("IfcBuilding", "Existing"),
        ("IfcBuildingStorey", "Assumed common floor"),
    ]:
        obj = new(kind, name)
        aggregate.assign_object(f, products=[obj], relating_object=parent)
        parent = obj
    for z in items:
        obj = new("IfcSpace", z["id"])
        obj.LongName = z["name"] + " / " + z["ref"] + " / " + z["reading"]
        obj.Description = (
            NOTICE
            + " / local floors aligned for comparison; wet and dining extensions assumed"
        )
        aggregate.assign_object(f, products=[obj], relating_object=parent)
        pts = z["poly"]
        n = len(pts)
        vertices = [
            (x / 1000, y / 1000, h / 1000) for h in (0, z["height"]) for x, y in pts
        ]
        faces = [list(reversed(range(n))), list(range(n, 2 * n))] + [
            [i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)
        ]
        rep = geometry.add_mesh_representation(
            f, context=body, vertices=[vertices], faces=[faces], force_faceted_brep=True
        )
        geometry.assign_representation(f, product=obj, representation=rep)
        geometry.edit_object_placement(f, product=obj)
    dest = out / "spaces.ifc"
    f.write(str(dest))
    check = ifcopenshell.open(str(dest))
    assert (
        check.schema == "IFC4"
        and ifcopenshell.util.unit.calculate_unit_scale(check) == 0.001
    )
    objects = check.by_type("IfcRoot")
    assert len({o.GlobalId for o in objects}) == len(objects)
    assert len(check.by_type("IfcSpace")) == len(items)
    for z in items:
        shape = ifcopenshell.geom.create_shape(
            ifcopenshell.geom.settings(), check.by_guid(guid(z["id"]))
        )
        v = shape.geometry.verts
        actual = {
            tuple(round(1000 * a, 2) for a in v[j : j + 3]) for j in range(0, len(v), 3)
        }
        assert actual == {(x, y, h) for x, y in z["poly"] for h in (0, z["height"])}


def build(out=OUT):
    curves, picks = source()
    rows = field()
    items = zones(rows)
    out.mkdir(parents=True, exist_ok=True)
    pairs = compare(picks, rows, out)
    volume_model(items, out)
    sheets(out, curves, items, rows, pairs, CHECKS)
    template = (ROOT / "scripts/ex01_view.html").read_text()
    model = json.dumps(dict(curves=curves, zones=items))
    (out / "existing.html").write_text(template.replace("__MODEL__", model))
    print(
        f"EX01: {len(pairs)} comparisons, {len(items)} spaces. Local review only: {out}"
    )


if __name__ == "__main__":
    build()
