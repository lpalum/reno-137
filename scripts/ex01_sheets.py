"""EX01 vector review sheets. Source coordinates in mm; paper positions in mm."""

import math
import ezdxf

from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm

INK, GREEN, RUST, GREY = "#163447", "#00786f", "#ae462c", "#617683"
NOTICE = "EX01  /  EXISTING STUDY  /  NOT FOR CONSTRUCTION"


class Set:
    def __init__(self, out):
        self.out = out
        self.pdf = Canvas(str(out / "existing.pdf"), pagesize=(420 * mm, 297 * mm))
        self.pdf.setTitle("137 | EX01 existing house | Field review")

    def line(self, pts, col=INK, w=0.25, dash=False):
        c = self.pdf
        c.setStrokeColor(col)
        c.setLineWidth(w)
        c.setDash([2, 1.3] if dash else [])
        p = c.beginPath()
        p.moveTo(*pts[0])
        for pt in pts[1:]:
            p.lineTo(*pt)
        c.drawPath(p)
        layer = (
            "CHECK"
            if col == RUST
            else "FIELD"
            if col == GREEN
            else "REFERENCE"
            if col == GREY
            else "TRACE"
        )
        self.m.add_lwpolyline(
            [
                (round((x - self.x) * 100, 3), round((y - self.y) * 100, 3))
                for x, y in pts
            ],
            dxfattribs={"layer": layer, "linetype": "DASHED" if dash else "Continuous"},
        )

    def text(self, x, y, msg, s=3, col=INK, bold=False):
        self.pdf.setFont("Helvetica-Bold" if bold else "Helvetica", s)
        self.pdf.setFillColor(col)
        self.pdf.drawString(x, y, msg)
        self.m.add_text(
            msg,
            height=round(s * 72),
            dxfattribs={
                "layer": "NOTES",
                "insert": ((x - self.x) * 100, (y - self.y) * 100),
            },
        )

    def start(self, id, title, subtitle, x=0, y=0):
        self.id = id
        self.x = x
        self.y = y
        self.d = ezdxf.new("R2013", setup=True, units=4)
        self.m = self.d.modelspace()
        self.d.header["$LTSCALE"] = 15.0
        for layer, color in [
            ("CHECK", 1),
            ("FIELD", 3),
            ("REFERENCE", 8),
            ("TRACE", 7),
            ("NOTES", 7),
        ]:
            self.d.layers.add(layer, color=color)
        self.pdf.scale(mm, mm)
        self.text(14, 278, title, 7, INK, True)
        self.text(14, 268, subtitle, 3.5, GREY)
        self.text(366, 278, id, 7, GREEN, True)
        self.line([(14, 262), (406, 262)], INK, 0.45)
        self.line([(14, 29), (406, 29)], INK, 0.45)
        self.text(14, 18, "137    /    " + id, 5, INK, True)
        self.text(72, 19, NOTICE, 3.4, RUST, True)
        self.text(
            72,
            12,
            "S06   AutoCAD LT    /    S07   Plan notes    /    S08   Elevation notes    /    All readings unverified",
            2.9,
        )
        self.text(
            305, 19, "A3    /    1:100 reference geometry    /    mm", 3.2, INK, True
        )
        self.text(305, 12, "Diagrams NTS   /   Do not scale for building work", 3)

    def end(self):
        self.pdf.showPage()
        f = self.out / (self.id + ".dxf")
        self.d.saveas(f)
        doc = ezdxf.readfile(f)
        assert (
            doc.units == 4
            and len(doc.modelspace()) == len(self.m)
            and not doc.audit().has_errors
        )
        assert [
            list(p.get_points("xy")) for p in doc.modelspace().query("LWPOLYLINE")
        ] == [list(p.get_points("xy")) for p in self.m.query("LWPOLYLINE")]

    def plot(self, pts, col=INK, w=0.25, dash=False):
        self.line([(self.x + x / 100, self.y + y / 100) for x, y in pts], col, w, dash)

    def note(self, x, y, head, *lines):
        self.text(x, y, head, 4, GREEN, True)
        for n, t in enumerate(lines):
            self.text(x, y - 7 * (n + 1), t, 3.25)

    def dim(self, x, y, end, value):
        self.line([(x, y), (end, y)], GREY, 0.15)
        for a in (x, end):
            self.line([(a - 1, y - 1), (a + 1, y + 1)], GREY)
        self.text((x + end) / 2 - len(value) * 0.8, y + 2, value, 2.8, GREY)


def sheets(out, curves, items, rows, checks, definitions):
    descriptions = {r[0]: r[1] for r in definitions}
    s = Set(out)
    t = s.text
    line = s.line
    note = s.note

    def val(k):
        return rows[k]["value"] + ("?" if rows[k]["reading"] == "tentative" else "")

    def num(k):
        return float(rows[k]["value"])

    s.start(
        "A-100",
        "Existing   /   Floor plan",
        "S06 existing group only. Street at bottom, lane at top. North and boundaries not established. No proposed work.",
        52,
        54,
    )
    for layer, pts in curves:
        wall = layer.startswith("A-WALL")
        s.plot(
            pts,
            INK if wall else GREEN if layer in ("A-WINDOWS", "A-DOORS") else GREY,
            0.39 if wall else 0.18,
        )
    for x, label in [(2000, "A"), (4000, "B"), (6800, "C")]:
        s.plot([(x, -350), (x, 18900)], RUST, 0.13, True)
        t(51 + x / 100, 253, label, 3.4, RUST, True)
    for x, y, name in [
        (77, 69, "Front"),
        (77, 106, "Second"),
        (77, 148, "Living"),
        (55, 199, "Study"),
        (91, 182, "Wet"),
        (121, 206, "Kitchen"),
        (121, 172, "Dining"),
    ]:
        t(x, y, name, 2.8, INK, True)
    s.dim(52, 37, 106.705, "5470.5")
    s.dim(106.6, 248, 141.53, "3493")
    t(20, 54, "STREET", 3, GREEN, True)
    t(20, 237, "LANE", 3, GREEN, True)
    t(157, 248, "Field checks    /    CAD minus handwriting", 5, INK, True)
    for x, txt in [
        (157, "Ref"),
        (178, "Compare endpoints"),
        (265, "CAD"),
        (300, "Field"),
        (333, "Delta"),
        (365, "Action"),
    ]:
        t(x, 236, txt, 3.3, GREEN, True)
    for i, k in enumerate(
        [
            "P01",
            "P02",
            "P03",
            "P11",
            "P12",
            "P21",
            "P23",
            "P24",
            "P26",
            "P27",
            "P32",
            "P34",
            "P37",
            "E01",
            "E07",
            "E09",
            "E10",
            "E11",
            "E12",
            "E26",
        ]
    ):
        y = 227 - 7.3 * i
        a, d = checks[k]
        line([(157, y - 2), (400, y - 2)], GREY, 0.09)
        for x, text in [
            (157, k),
            (178, descriptions[k]),
            (265, f"{a:g}"),
            (300, val(k)),
            (333, f"{d:+g}" if d else "0"),
            (365, "Recheck" if d else "Matches"),
        ]:
            t(x, y, text, 3.1, RUST if d and x >= 333 else INK)
    note(
        157,
        72,
        "Read before editing",
        "A / B / C are section paths on A-300. Matching numbers do not prove matching endpoints.",
        "Check frame vs clear opening, internal finishes and wall faces. No line moved to force agreement.",
        "Converted blocks need checking in LT. Trace omits REGION, labels and the outer site rectangle.",
        "Check courtyard and bedroom windows against site photos: gaps in CAD are not evidence of blank walls.",
    )
    s.end()

    s.start(
        "A-300",
        "Existing   /   Longitudinal sections",
        "Interior clear-height profiles only. Street to left. Cut positions measured from the S06 front-left outer corner. No roof, ground or structural build-up implied.",
    )
    for y, x, label, indices in [
        (195, 2000, "A   /   Bedrooms to study", [1, 2, 3, 4]),
        (127, 4000, "B   /   Bedrooms to wet area", [1, 2, 3, 5]),
        (59, 6800, "C   /   Dining to kitchen", [6]),
    ]:
        t(19, y + 50, label + "      x = " + str(x), 4.2, INK, True)
        line([(19, y), (203.42, y)], GREY, 0.16, True)
        for i in indices:
            z = items[i]
            p = z["poly"]
            hits = []
            for (a, b), (c, d) in zip(p, p[1:] + p[:1]):
                if min(a, c) < x < max(a, c):
                    hits.append(b + (d - b) * (x - a) / (c - a))
            lo, hi = [19 + v / 100 for v in sorted(hits)]
            h = y + z["height"] / 100
            line([(lo, y), (lo, h), (hi, h), (hi, y), (lo, y)], INK, 0.36)
            line([(lo, h), (hi, h)], GREEN if i < 5 else RUST, 0.75, i >= 5)
            t(lo + 2, y + 11, z["name"], 2.9)
            t(lo + 2, y + 5, z["ref"] + "  " + val(z["ref"]), 3.1, GREEN, True)
        t(207, y - 1, "0*", 3, GREY)
    note(
        230,
        245,
        "* Relative floor only",
        "Local finished floors aligned to zero for comparison.",
        "Internal steps and external levels have not been surveyed.",
        "Gaps indicate unmodelled walls or thresholds, not voids.",
    )
    note(
        230,
        202,
        "Ceiling changes, not structural drops",
        f"Living to study: {num('P25') - num('P28'):g} mm difference in clear height.",
        f"Living to wet area: {num('P25') - num('P35'):g} mm. Check P25 digits.",
        "Do not infer a roof support or beam level from these changes.",
    )
    note(
        230,
        158,
        "How to read the profiles",
        "Green = assigned room height. Rust = extended over a zone.",
        "P35 is carried across the wet area; check WC and cupboard.",
        "P40 belongs to the kitchen. Dining ceiling remains unknown.",
        "Robe, fireplace and partition cuts are not detailed.",
        "Question mark = uncertain transcription.",
    )
    note(
        230,
        96,
        "Additional height outside the cuts",
        "Hall P15: " + val("P15") + " mm floor to ceiling. No rear hall reading.",
        "Confirm the floor-to-ground ties before overlaying A-200.",
        "Recheck the front bedroom reading P04 before fixing heights.",
    )
    s.end()

    s.start(
        "A-200",
        "Existing   /   Street and rear elevations",
        "Partial orthographic studies. Horizontal positions from S06. Opening ticks show width only; head and sill levels mostly unknown. Roof sketches detached.",
    )

    def face(x, y, width, openings):
        line([(x, y), (x + width / 100, y)], INK, 0.46)
        for u in (x, x + width / 100):
            line([(u, y), (u, y + 32)], GREY, 0.18, True)
        for a, b, name in openings:
            u = x + a / 100
            v = x + b / 100
            line([(u, y + 4), (u, y + 11), (v, y + 11), (v, y + 4)], GREEN, 0.39)
            t(u + 1, y + 6, name, 2.6, GREEN)
        s.dim(x, y - 9, x + width / 100, f"{width:g}")

    def level(x, y, key):
        top = y + num(key) / 100
        line([(x, y), (x, top), (x + 4, top)], RUST, 0.38)
        t(x + 5, top - 1, key + "   " + val(key), 2.9, RUST)

    t(18, 247, "01   Street   /   facing lane", 4.4, INK, True)
    face(30, 164, 5470.5, [(262.3, 1212.3, "D"), (2533.5, 4433.5, "W")])
    level(20, 164, "E29")
    level(93, 164, "E30")
    rise = num("E28") / 100
    line([(30, 216), (57.35, 216 + rise), (84.705, 216)], GREEN, 0.5, True)
    line([(30, 216), (84.705, 216)], GREY, 0.16)
    t(91, 218, "E28   rise " + val("E28"), 3, GREEN)
    note(
        145,
        237,
        "Gable   /   S03 photograph and S08 lower sketch",
        "Indicative centred apex across the CAD front, detached vertically.",
        "E29 and E30 are separate ground-based readings. Confirm their upper endpoints.",
        "Do not add E28 to either height yet. E27 is on an adjacent slope.",
        "Street photo shows a verandah and paired stacks. Projection, stack positions and heights TBD.",
        "E31: "
        + val("E31")
        + " mm eave at the recorded detail only. Confirm which edge it belongs to.",
    )
    t(
        18,
        139,
        "02   Rear   /   looking from backyard    ·    stepped faces shown side by side",
        4.4,
        INK,
        True,
    )
    face(25, 74, 3493, [(848, 2778, "K")])
    face(
        59.93,
        74,
        5460,
        [(336.5, 1566.5, "WC"), (2090, 3095, "D"), (3283.5, 5225.5, "S")],
    )
    level(17, 74, "E05")
    level(61, 74, "E06")
    level(118, 74, "E13")
    line([(25, 113), (42, 122), (59.93, 113)], RUST, 0.33, True)
    t(66, 116, "Slope conflict", 3, RUST)
    note(
        145,
        132,
        "Rear   /   S08 upper sketch",
        "K = kitchen; D = door; S = study. WC opening from CAD. Dotted roof shape is NTS.",
        "Kitchen projects "
        + val("E22")
        + " mm beyond the study. Do not join their local ground baselines.",
        "E05 and E06: local ground to gutter underside. Sill E13 from ground. E14 endpoint TBD.",
        "Rear door: "
        + val("E09")
        + " note vs 1005 CAD; adjacent chain reverses the 20 mm difference.",
        "Confirm rear frame limits, roof junction and step in ground before setting out an elevation.",
    )
    t(
        18,
        41,
        "D / W = door / window. Green symbols are not opening heights. Rust ticks have independent local ground zeros. No common ground or floor line.",
        3.3,
        RUST,
        True,
    )
    s.end()

    s.start(
        "A-101",
        "Existing   /   Roof evidence plan",
        "Wall outline below, not a roof perimeter. Dashed guides test possible ridge directions only. Street at bottom; north unverified.",
        42,
        51,
    )
    outline = [
        (0, 0),
        (5470.5, 0),
        (5470.5, 9960),
        (8341.5, 9960),
        (8341.5, 10409),
        (8953, 10409),
        (8953, 18442),
        (5460, 18442),
        (5460, 15912),
        (0, 15912),
        (0, 0),
    ]
    s.plot(outline, INK, 0.52)
    for a, b in [
        ((0, 15912), (5460, 15912)),
        ((5460, 18442), (8953, 18442)),
        ((0, 0), (5470.5, 0)),
    ]:
        s.plot([a, b], GREEN, 1)
    s.plot([(2735, 0), (2735, 6750)], RUST, 0.35, True)
    s.plot([(7206, 18442), (7206, 13250)], RUST, 0.35, True)
    s.plot([(0, 11445), (5460, 11445), (5460, 9960)], GREY, 0.24, True)
    for x, y, txt in [
        (46, 60, "R1"),
        (46, 175, "R2"),
        (100, 223, "R3"),
        (100, 156, "J1"),
    ]:
        t(x, y, txt, 4, GREEN, True)
    s.dim(42, 39, 96.705, "5470.5")
    s.dim(96.6, 243, 131.53, "3493")
    t(45, 217, "Rear step  " + val("E22"), 3.1, INK)
    note(
        153,
        247,
        "R1   /   Front gable",
        "Street photograph and front sketch support a gable. Rise E28: "
        + val("E28")
        + " mm.",
        "Ridge end, verandah junction, chimney penetrations and eave extent are unlocated.",
    )
    note(
        153,
        213,
        "R2   /   Study and wet area",
        "Rear sketch suggests a second roof behind this edge. No verified hip or valley positions.",
        "A lower ceiling does not establish a change of roof pitch. Grey line is a room break only.",
    )
    run1 = num("E15") * math.cos(math.radians(num("E17"))) + num("E16") * math.cos(
        math.radians(num("E19"))
    )
    run2 = num("E15") * math.cos(math.radians(num("E18"))) + num("E16") * math.cos(
        math.radians(num("E20"))
    )
    note(
        153,
        179,
        "R3   /   Kitchen wing: do the slopes span the wall?",
        f"E15 / E16: {val('E15')} and {val('E16')} mm, if both are slope lengths from eaves to ridge.",
        f"E17 / E19 ({val('E17')} and {val('E19')} degrees) project to {run1:.0f} mm horizontally.",
        f"E18 / E20 ({val('E18')} and {val('E20')} degrees) project to {run2:.0f} mm horizontally.",
        "Both fall short of 3493 mm before any overhang. Check endpoints and angle references.",
        "No roof plane fitted. Dashed centre guides have arbitrary lengths; do not locate ridges from them.",
    )
    note(
        153,
        118,
        "J1   /   Junction and drainage",
        "Locate the actual abutment, gutters, outlets and falls. Confirm E31 edge before offsetting.",
        "Survey ridge, valley ends, stack faces and eaves on one level datum. Record both sides of steps.",
        "Do not infer discharge, concealed structure or roof removal from this sheet.",
    )
    note(
        153,
        72,
        "Graphic key",
        "Ink: S06 wall footprint. Green: edges with elevation evidence. Rust: hypotheses only.",
        "No downpipes, roof penetrations, valleys or hips positioned without evidence.",
    )
    s.end()

    s.start(
        "A-201",
        "Existing   /   Side elevations",
        "Horizontal wall runs and local vertical controls only. Left and right named looking from street. No continuous grade, eave or ridge inferred.",
    )
    for y, title, reverse in [
        (182, "Left side    /    lane to street", True),
        (84, "Right side    /    street to lane", False),
    ]:
        t(18, y + 60, title, 4.5, INK, True)

        def at(pos):
            return 22 + ((18442 - pos) if reverse else pos) / 100

        runs = (
            [(0, 15912, "Main wall"), (15912, 18442, "Return")]
            if reverse
            else [
                (0, 9960, "Courtyard wall"),
                (9960, 10409, ""),
                (10409, 18442, "Kitchen wing"),
            ]
        )
        for a, b, label in runs:
            u, v = sorted([at(a), at(b)])
            s.dim(u, y - 9, v, str(b - a) if b - a > 800 else "")
            line([(u, y + 32), (u, y), (v, y), (v, y + 32)], GREY, 0.24, True)
            t(u + 2, y + 4, label, 3, INK)
        if reverse:
            line([(at(12875), y + 12), (at(14215), y + 12)], GREEN, 0.75)
            t(at(14215), y + 15, "Study", 2.9, GREEN)
        else:
            level(at(18442), y, "E05")
        t(22, y - 20, "LANE" if reverse else "STREET", 3, GREEN, True)
        t(192, y - 20, "STREET" if reverse else "LANE", 3, GREEN, True)
    note(
        239,
        238,
        "S08 side profile   /   NTS",
        "The sketch shows a change of roof level.",
        "Orientation and transition points are not tied to S06.",
    )
    line([(239, 194), (253, 205), (290, 205)], RUST, 0.4, True)
    line([(269, 191), (305, 197), (305, 201), (388, 201)], RUST, 0.4, True)
    note(
        239,
        176,
        "Length check",
        f"{val('E23')} + {val('E24')} + {val('E25')} = {val('E26')} mm in S08.",
        "CAD street to study rear: 15912 mm (+72).",
        "CAD rear step: 2530 mm. Check side-chain endpoints.",
        "Separate wall runs are projected, not coplanar.",
    )
    note(
        239,
        115,
        "Next site checks",
        "Green tick: study side window span only.",
        "Other side openings may be missing from S06.",
        "Confirm courtyard return (449 mm in CAD),",
        "window heads, sill heights and ground at each corner.",
        "E05 is a rear reading, not a full side eave level.",
    )
    t(
        18,
        41,
        "Dashed wall edges indicate missing heights. No wall-top line is established by these diagrams.",
        3.3,
        RUST,
        True,
    )
    s.end()
    s.pdf.save()
