"""Assemble offline S06 existing / final cutaways, separate from the Pages bundle."""

import json
import os
import subprocess

from scripts.reconstruct import ROOT, SOURCE, source
import ezdxf
from ezdxf import disassemble, path

OUT = ROOT / "build/layouts"


def layouts():
    existing, base = source()  # checks reviewed conversion, units and optional original
    model = ezdxf.readfile(SOURCE).modelspace()
    labels = {e.dxf.text.strip().lower(): e.dxf.insert.x for e in model.query("TEXT")}
    # S06 groups are translations, not alternative scales or coordinate systems.
    offset = labels["proposed"] - labels["existing"]
    proposed = []
    picks = set()
    for entity in disassemble.recursive_decompose(model):
        if entity.dxftype() in ("REGION", "TEXT"):
            continue
        points = [
            (round(v.x - offset - 0.2686427971, 2), round(v.y - 372.6217110031, 2))
            for v in path.make_path(entity).flattening(1)
        ]
        if points and all(-1 <= x <= 8954 and -1200 <= y <= 19500 for x, y in points):
            proposed.append((entity.dxf.layer, points))
            picks.update(points)
    if not {(0, 0), (5470.5, 0), (1677.5, 3771), (207.5, 7555)} <= base & picks:
        raise ValueError("Recheck S06 front registration")
    if not {(0, 18442), (8953, 8737), (3464.5, 16657), (5485.5, 16227)} <= picks:
        raise ValueError("Review proposed outline, bed and wet area")
    if any(layer == "A-DEMO" for layer, _ in existing + proposed):
        raise ValueError("Unexpected demolition geometry")
    return [existing, proposed]


def build():
    data = layouts()
    modules = OUT / "node_modules"
    script = ROOT / "scripts/layout_review.js"
    bundle = subprocess.check_output(
        [
            modules / ".bin/esbuild",
            script,
            "--bundle",
            "--minify",
            "--legal-comments=inline",
        ],
        text=True,
        env={**os.environ, "NODE_PATH": str(modules)},
    )
    template = script.with_suffix(".html").read_text()
    license_text = (modules / "three/LICENSE").read_text()
    result = (
        template.replace("__THREE_LICENSE__", license_text)
        .replace("__LAYOUTS__", json.dumps(data).replace("<", r"\u003c"))
        .replace("__SCRIPT__", bundle)
    )
    (OUT / "compare.html").write_text(result)
    print("Local S06 review: build/layouts/compare.html")


if __name__ == "__main__":
    build()
