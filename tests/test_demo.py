import csv

import ezdxf
import ifcopenshell
from shapely import Polygon, box, union_all

from scripts.demo import build


def test_round_trip(tmp_path):
    build(tmp_path)
    model = ifcopenshell.open(str(tmp_path / 'demo.ifc'))
    assert model.schema == 'IFC4'
    walls = model.by_type('IfcWall')
    assert len(walls) == 4
    storey, = model.by_type('IfcBuildingStorey')
    assert all(w.ContainedInStructure[0].RelatingStructure == storey for w in walls)
    with (tmp_path / 'walls.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 4
    assert {r['ifc_id'] for r in rows} == {w.GlobalId for w in walls}
    assert sorted(float(r['length_mm']) for r in rows) == [2600, 2600, 4000, 4000]
    assert all(float(r['height_mm']) == 2700 and float(r['thickness_mm']) == 200 for r in rows)
    drawing = ezdxf.readfile(tmp_path / 'plan.dxf')
    assert drawing.units == ezdxf.units.MM
    assert not drawing.audit().has_errors
    lines = drawing.modelspace().query('LWPOLYLINE[layer=="A-WALL"]')
    assert len(lines) == 4 and all(line.closed for line in lines)
    faces = [Polygon(line.get_points('xy')) for line in lines]
    expected = box(0, 0, 4000, 3000).difference(box(200, 200, 3800, 2800))
    assert union_all(faces).equals(expected)
    assert sum(face.area for face in faces) == expected.area
