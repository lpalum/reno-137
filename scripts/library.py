"""Index approved-for-review copies only, never scan the working folders."""

import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REVIEW = "drawings/review"
CAD = "cad/dxf/S06"
PACK = f"{REVIEW}/R137-LT.zip"
PLANS = ("A-100", "A-110", "A-115", "A-120", "SK-D", "R137-LT")
DIAGRAMS = ("A-100", "A-101", "A-200", "A-201", "A-300")
ZIP_FILES = {
    "README.md": f"{CAD}/README.md",
    "source/S06.dxf": "reference/cad/S06.dxf",
    **{f"plans/{s}.dxf": f"{CAD}/{s}.dxf" for s in PLANS},
    **{f"EX01/{s}.dxf": f"{REVIEW}/EX01/{s}.dxf" for s in DIAGRAMS},
    **{
        f"EX01/{s}": f"{REVIEW}/EX01/{s}"
        for s in ("existing.pdf", "reconciliation.csv")
    },
    **{
        f"review/{s}.pdf": f"{REVIEW}/S06/{s}.pdf"
        for s in ("comparison", "stage-review", "register", "V06")
    },
    "review/drawings.csv": "schedules/drawings.csv",
}
FILES = [
    *ZIP_FILES.values(),
    PACK,
    "data/field-notes.csv",
    "schedules/selections.csv",
    "reference/field-notes/S07-plan.jpg",
    "reference/field-notes/S08-elevations.jpg",
    *[
        f"{REVIEW}/S06/{s}"
        for s in ("compare.html", "Existing-cutaway.glb", "Proposed-cutaway.glb")
    ],
    *[f"{REVIEW}/EX01/{s}" for s in ("existing.html", "spaces.ifc")],
    *[
        f"{REVIEW}/E03/{s}"
        for s in (
            "existing.pdf",
            "existing.html",
            "existing.dxf",
            "existing.ifc",
            "perspectives.pdf",
            "rooms.csv",
        )
    ],
]


def contents(name):
    p = ROOT / name
    if not p.is_file() or p.resolve() != p or not p.stat().st_size:
        raise ValueError(f"Missing or unsafe review file: {name}")
    return p.read_bytes()


def manifest():
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["repo_path", "bytes", "sha256"])
    for name in sorted(FILES):
        data = contents(name)
        writer.writerow([name, len(data), hashlib.sha256(data).hexdigest()])
    return out.getvalue()


def portal():
    def rows(name):
        return list(
            csv.DictReader(io.StringIO(contents("schedules/" + name + ".csv").decode()))
        )

    drawings = rows("drawings")
    for r in drawings:
        code = r["id"]
        r["files"] = {}
        if code in PLANS:
            r["files"]["LT plan"] = f"{CAD}/{code}.dxf"
        if code in DIAGRAMS:
            r["files"]["EX01"] = f"{REVIEW}/EX01/{code}.dxf"
        for name in r["files"].values():
            if name not in FILES:
                raise ValueError(name)
    return (
        "const projectData = "
        + json.dumps(dict(drawings=drawings, selections=rows("selections")), indent=2)
        + ";\n"
    )


def build():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, path in ZIP_FILES.items():
            z.writestr(
                zipfile.ZipInfo(name),
                contents(path),
                compress_type=zipfile.ZIP_DEFLATED,
            )
    (ROOT / PACK).write_bytes(buf.getvalue())
    (ROOT / REVIEW / "manifest.csv").write_text(manifest())
    (ROOT / "web/project-data.js").write_text(portal())
    print(f"{len(FILES)} review files indexed; {len(ZIP_FILES)} LT package entries")


if __name__ == "__main__":
    build()
