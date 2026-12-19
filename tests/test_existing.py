import csv

import ezdxf
import ifcopenshell
import ifcopenshell.validate

from scripts.existing import build


def test_existing(tmp_path):
    build(tmp_path)
    model = ifcopenshell.open(str(tmp_path / 'existing.ifc'))
    log = ifcopenshell.validate.json_logger()
    ifcopenshell.validate.validate(model, log)
    assert not log.statements
    with (tmp_path / 'rooms.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 9
    assert {r['ifc_slab_guid'] for r in rows} == {s.GlobalId for s in model.by_type('IfcSlab') if s.Name.startswith('Floor ')}
    assert all(r['status'] == 'unverified' for r in rows)
    doc = ezdxf.readfile(tmp_path / 'existing.dxf')
    assert doc.units == ezdxf.units.MM and not doc.audit().has_errors
    for layer, count in [('Wall', 30), ('Window', 7), ('Door', 8)]:
        assert len(doc.modelspace().query(f'LWPOLYLINE[layer=="E-{layer}"]')) == count
    arcs = doc.modelspace().query('ARC[layer=="E-Door"]')
    assert len(arcs) == 8
    swing, = [arc for arc in arcs if arc.dxf.center.isclose((2400,12000,0))]
    assert len(model.by_type('IfcRoof')) == 4
    assert len(doc.modelspace().query('LWPOLYLINE[layer=="E-Site"]')) == 10
    fixtures = doc.modelspace().query('LWPOLYLINE[layer=="E-Fixture"]')
    assert len(fixtures) == 14
    # Cistern shares the tub wall. The pan extends left, parallel to the rear window.
    from ifcopenshell.util.placement import get_local_placement
    def bounds(name):
        obj, = [o for o in model.by_type('IfcElement') if o.Name == name + ':1']
        x,y = get_local_placement(obj.ObjectPlacement)[:2,3].round(4)
        outline, = [p.get_points('xy') for p in fixtures if tuple(p.get_points('xy')[0]) == (x,y)]
        return x,y,*outline[2]
    pan, tank, tub = map(bounds, ('Toilet pan','Cistern','Bath'))
    assert pan[2] == tank[2] == tub[2]
    assert pan[0] < tank[0] and pan[1] == tank[1] and pan[1] > tub[3]
    viewer = (tmp_path/'existing.html').read_text()
    assert 'zi="Existing"' in viewer and '<button>Option A' not in viewer
    assert swing.start_point.isclose((2400, 12900, 0))
    assert swing.end_point.isclose((1500, 12000, 0))
    study_door, = [d for d in model.by_type('IfcDoor') if d.Name == 'Door leaf:4']
    assert study_door.ObjectPlacement.RelativePlacement.Location.Coordinates[0] == 1500
    assert len(model.by_type('IfcMaterial')) == 12
    assert len(doc.modelspace().query('LINE[layer=="E-Sections"]')) == 2
    assert len(doc.modelspace().query('LWPOLYLINE[layer=="E-Detail"]')) == 7
    for room in ('Living', 'Bedroom'):
        for feature in ('breast','hearth','mantel'):
            obj, = [item for item in model.by_type('IfcElement') if item.Name == f'{room} {feature}:1']
            assert obj.Representation and obj.HasAssociations
    assert (tmp_path / 'existing.pdf').read_bytes().startswith(b'%PDF')
