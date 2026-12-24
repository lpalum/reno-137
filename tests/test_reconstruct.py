import csv
import json
import re

import pytest

from scripts import reconstruct as ex
from scripts.layout_review import layouts


def test_clear_height_volumes(tmp_path):
    items = ex.zones(ex.field())
    assert len({z["id"] for z in items}) == 7
    assert {z["ref"] for z in items} == {
        "P04",
        "P13",
        "P15",
        "P25",
        "P28",
        "P35",
        "P40",
    }
    assert all(z["height"] > 0 for z in items)
    ex.volume_model(items, tmp_path)  # includes geometry, units and identity read-back


def test_review_requires_known_conversion(tmp_path, monkeypatch):
    path = tmp_path / "changed.dxf"
    path.write_text("different export")
    monkeypatch.setattr(ex, "SOURCE", path)
    with pytest.raises(ValueError):
        ex.source()


@pytest.mark.skipif(
    not ex.SOURCE.exists(), reason="private S06 conversion not available"
)
def test_layout_alignment():
    existing, proposed = layouts()
    assert len(existing) == 257 and len(proposed) == 798
    for paths in (existing, proposed):
        assert not any(layer == "A-DEMO" for layer, _ in paths)

    def wall_points(paths):
        return {
            p for layer, points in paths if layer.startswith("A-WALL") for p in points
        }

    before, after = map(wall_points, (existing, proposed))
    assert {(0, 0), (5470.5, 0), (1677.5, 3771), (207.5, 7555)} <= before & after
    assert (0, 18442) in after - before
    assert (5460, 15912) in before - after
    assert (8953, 8737) in after - before


@pytest.mark.skipif(
    not ex.SOURCE.exists(), reason="private S06 conversion not available"
)
def test_s06_review(tmp_path):
    ex.build(tmp_path)
    with (tmp_path / "reconciliation.csv").open() as fp:
        rows = list(csv.DictReader(fp))
    assert len(rows) == len({r["id"] for r in rows})
    differences = {r["id"]: float(r["cad_minus_note_mm"]) for r in rows if r["cad_mm"]}
    assert len(differences) == 41
    assert sum(d == 0 for d in differences.values()) == 26
    assert differences["E09"] == -20 and differences["E10"] == 20
    assert differences["P12"] == 57
    assert {p.stem for p in tmp_path.glob("*.dxf")} == {
        "A-100",
        "A-101",
        "A-200",
        "A-201",
        "A-300",
    }
    html = (tmp_path / "existing.html").read_text()
    model = json.loads(re.search(r"const \{zones,curves\}=(.*);", html)[1])
    assert model["zones"] == json.loads(json.dumps(ex.zones(ex.field())))
    assert len(model["curves"]) == 257
    assert all(
        layer not in ("A-DEMO", "A-WALLS PROPOSED") for layer, _ in model["curves"]
    )
