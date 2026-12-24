"""Produce review DXFs under build/ only; never overwrite the design master."""

import hashlib
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

import ezdxf
from ezdxf import disassemble, path, zoom
from ezdxf.math import Vec3

from scripts.sheets import ROOT, PENS, layouts

OUT = ROOT / "build/lt"
SOURCE = ROOT / "reference/cad/S06.dxf"
# Plan order in S06, not construction order. Plain demo has an unconfirmed baseline.
PLANS = [
    ("existing", "A-100", "Existing"),
    ("demo - budget", "A-110", "Budget demolition"),
    ("demo", "SK-D", "Demo - check baseline"),
    ("budget", "A-115", "Budget"),
    ("proposed", "A-120", "Proposed"),
]
ORIGIN = Vec3(0.2686427971, 372.6217110031, 0)


def points(e):
    if e.dxftype() == "TEXT":
        return [e.dxf.insert]
    return list(path.make_path(e).flattening(1))


def verify(file, original):
    doc = ezdxf.readfile(file)
    assert doc.units == 4 and doc.dxfversion == "AC1027"
    assert not doc.audit().has_errors
    for a, b in zip(original, doc.modelspace(), strict=True):
        assert a.dxftype() == b.dxftype() and a.dxf.layer == b.dxf.layer
        for p, q in zip(points(a), points(b), strict=True):
            assert p.distance(q) < 0.001
    return doc


def clean_conversion():
    """One-time import for S06. Promote the output only after manual review."""
    original = ROOT / "build/review/plan.dxf"
    if (
        hashlib.sha256(original.read_bytes()).hexdigest()
        != "0b78cd6afad251eab704935ac6637add0bad2405e06d04f040650568c1f39625"
    ):
        raise ValueError("Unexpected raw conversion; review before import")
    src = ezdxf.readfile(original)
    doc = ezdxf.new("R2013", setup=True, units=4)
    for layer, (color, weight) in PENS.items():
        doc.layers.add(layer, color=color, lineweight=weight)
    originals = []
    for e in disassemble.recursive_decompose(src.modelspace()):
        if e.dxftype() == "REGION":
            continue
        assert e.dxf.layer in PENS
        if e.dxftype() == "TEXT":
            assert e.dxf.text in {p[0] for p in PLANS}
        doc.modelspace().add_foreign_entity(e)
        originals.append(e)
    zoom.extents(doc.modelspace())
    OUT.mkdir(parents=True, exist_ok=True)
    file = OUT / "S06.dxf"
    doc.saveas(file)
    verify(file, originals)
    print("Review new source in", file)


def groups(source):
    model = ezdxf.readfile(source).modelspace()
    labels = {e.dxf.text: e.dxf.insert.x for e in model.query("TEXT")}
    assert set(labels) == {p[0] for p in PLANS}
    origins = [
        ORIGIN + Vec3(labels[name] - labels["existing"], 0, 0) for name, _, _ in PLANS
    ]
    result = [[] for _ in PLANS]
    outlines = 0
    for e in model:
        if e.dxftype() == "TEXT":
            continue
        pts = points(e)
        if (
            max(p.y for p in pts) - min(p.y for p in pts) > 20000
            and e.dxf.layer == "A-WINDOWS"
        ):
            outlines += 1
            continue
        (i,) = [
            i
            for i, o in enumerate(origins)
            if all(-1 <= p.x - o.x <= 8954 and -1200 <= p.y - o.y <= 19500 for p in pts)
        ]
        result[i].append(e.copy().translate(*(-origins[i])))
    assert outlines == 5
    return result


def comparison(plans):
    c = Canvas(str(OUT / "comparison.pdf"), pagesize=(420 * mm, 297 * mm))
    c.setTitle("137 | S06 plan review")
    c.scale(mm, mm)
    c.setFillColor("#173a40")
    c.setFont("Helvetica-Bold", 6)
    c.drawString(12, 279, "137   /   S06     Five plan groups")
    c.setFont("Helvetica", 3.5)
    c.drawRightString(408, 279, "OWNER REVIEW   /   NOT FOR CONSTRUCTION")
    for i, idx in enumerate((0, 1, 3, 2, 4)):
        _, sheet, title = PLANS[idx]
        x = 15 + i * 80
        c.setFont("Helvetica-Bold", 3.6)
        c.drawString(x, 260, sheet + "   " + title)
        for entity in plans[idx]:
            layer = entity.dxf.layer
            c.setStrokeColor(
                {
                    "A-DEMO": "#be3629",
                    "A-WALLS PROPOSED": "#145dbc",
                    "A-DOORS": "#007970",
                    "A-WINDOWS": "#007970",
                    "A-JOINERY": "#ac7227",
                }.get(layer, "#253545")
            )
            c.setLineWidth(0.32 if "WALL" in layer or layer == "A-DEMO" else 0.16)
            q = c.beginPath()
            for j, v in enumerate(points(entity)):
                (q.lineTo if j else q.moveTo)(x + v.x / 125, 75 + v.y / 125)
            c.drawPath(q)
    c.setStrokeColor("#173a40")
    c.line(12, 54, 408, 54)
    c.setFont("Helvetica-Bold", 3.5)
    c.drawString(
        12,
        44,
        "Red: demolition    /    Blue: proposed walls    /    Teal: doors and windows    /    Ochre: joinery",
    )
    c.setFont("Helvetica", 3.4)
    c.drawString(
        12,
        34,
        "SK-D is the source group labelled demo. Its baseline is unconfirmed. Do not use as Stage 2 demolition. A-118 remains outstanding.",
    )
    c.drawString(
        12,
        24,
        "Blocks exploded; REGION omitted. Check original CAD and site conditions. Diagram only; do not scale.",
    )
    c.drawRightString(408, 13, "SK-01    /    D02    /    A3    /    NTS")
    c.save()


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    layouts(OUT / "R137-LT.dxf")
    plans = groups(SOURCE)
    comparison(plans)
    for (_, sheet, title), entities in zip(PLANS, plans, strict=True):
        doc = ezdxf.readfile(OUT / "R137-LT.dxf")
        for e in entities:
            doc.modelspace().add_foreign_entity(e)
        zoom.extents(doc.modelspace(), factor=1.08)
        for size, scale in [("A3", 100), ("A1", 50)]:
            page = doc.layout(size)
            w, h = page.dxf.paper_width, page.dxf.paper_height
            (ref,) = page.query("INSERT")
            values = dict(
                TITLE=title + " - floor plan",
                SHEET=sheet,
                STAGE="S06 review",
                SCALE=f"1:{scale}",
                REV="DRAFT",
                CHANGE="CAD exchange - check in LT",
            )
            for k, v in values.items():
                ref.get_attrib(k).dxf.text = v
            vh = h - 81
            view = page.add_viewport(
                center=(w / 2, 66 + vh / 2),
                size=(w - 30, vh),
                view_center_point=(4476.5, 9280),
                view_height=vh * scale,
                dxfattribs={"layer": "A-VPORT"},
            )
            view.dxf.flags |= 16384  # lock viewport scale
            for i, text in enumerate(
                [
                    "S06   /   DESIGN REVIEW",
                    "Drawing units: mm",
                    "1:1 model space",
                    "Check dimensions on site",
                    "Blocks exploded",
                    "REGION objects omitted",
                    "Not a demolition instruction",
                ]
            ):
                page.add_text(
                    text,
                    height=3,
                    dxfattribs={"layer": "A-SHEET", "insert": (20, h - 28 - 8 * i)},
                )
        file = OUT / (sheet + ".dxf")
        doc.saveas(file)
        check = verify(file, entities)
        for name, scale in [("A3", 100), ("A1", 50)]:
            (v,) = [
                v
                for v in check.layout(name).query("VIEWPORT")
                if v.dxf.layer == "A-VPORT"
            ]
            assert v.dxf.view_height / v.dxf.height == scale and v.dxf.flags & 16384
        print(file.name, len(entities))


if __name__ == "__main__":
    build()
