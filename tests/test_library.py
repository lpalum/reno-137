import csv
import re
import zipfile

import ezdxf
from PIL import Image

from scripts import library as lib
from scripts.cad_exchange import PLANS, SOURCE, groups, verify


def test_review_library():
    assert (lib.ROOT / lib.REVIEW / "manifest.csv").read_text() == lib.manifest()
    assert (lib.ROOT / "web/project-data.js").read_text() == lib.portal()
    with zipfile.ZipFile(lib.ROOT / lib.PACK) as z:
        assert sorted(z.namelist()) == sorted(lib.ZIP_FILES)
        for name, source in lib.ZIP_FILES.items():
            assert z.read(name) == lib.contents(source)
    for name in lib.FILES:
        if name.endswith(".jpg"):
            with Image.open(lib.ROOT / name) as im:
                assert not im.getexif()
        if name.endswith(".dxf"):
            assert not re.search(
                rb"(?i)(/users/|[a-z]:\\|\\\\[a-z]+\\)", lib.contents(name)
            )
            doc = ezdxf.readfile(lib.ROOT / name)
            assert doc.units == 4 and not doc.audit().has_errors


def test_s06_exchange():
    for (_, sheet, _), entities in zip(PLANS, groups(SOURCE), strict=True):
        check = verify(lib.ROOT / lib.CAD / (sheet + ".dxf"), entities)
        for size, scale in [("A3", 100), ("A1", 50)]:
            layout = check.layout(size)
            (view,) = [e for e in layout.query("VIEWPORT") if e.dxf.layer == "A-VPORT"]
            assert view.dxf.flags & 16384
            assert view.dxf.view_height == view.dxf.height * scale
            (ref,) = layout.query("INSERT")
            assert ref.get_attrib_text("SHEET") == sheet
            assert ref.get_attrib_text("PAPER") == size
            assert ref.get_attrib_text("STATUS") == "NOT FOR CONSTRUCTION"
    assert not (lib.ROOT / lib.CAD / "A-118.dxf").exists()


def test_portal_references():
    def rows(name):
        with (lib.ROOT / "schedules" / name).open() as f:
            return list(csv.DictReader(f))

    choices = rows("selections.csv")
    assert len(choices) == len({r["id"] for r in choices})
    assert {r["drawing"] for r in choices} <= {r["id"] for r in rows("drawings.csv")}
    assert all(
        r["requirement"] in (lib.ROOT / "docs/01-brief.md").read_text() for r in choices
    )
    paths = re.findall(
        r'data-file="([^"]+)"', (lib.ROOT / "web/project.html").read_text()
    )
    assert lib.PACK in paths and set(paths) <= set(lib.FILES)
