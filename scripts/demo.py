"""Synthetic IFC4 test cell. No property data. Geometry API inputs are metres."""
import csv
from pathlib import Path

import ezdxf
import ifcopenshell
import ifcopenshell.geom
import numpy as np
from ifcopenshell.api import aggregate, context, geometry, project, root, spatial, unit
from ifcopenshell.util.shape import get_vertices


def build(folder):
    folder.mkdir(parents=True, exist_ok=True)
    model = project.create_file(version="IFC4")
    parent = root.create_entity(model, ifc_class="IfcProject", name="DEMO - not for construction")
    unit.assign_unit(model)
    ctx = context.add_context(model, context_type="Model")
    body = context.add_context(model, context_type="Model", context_identifier="Body",
                               target_view="MODEL_VIEW", parent=ctx)
    for kind in ("IfcSite", "IfcBuilding", "IfcBuildingStorey"):
        child = root.create_entity(model, ifc_class=kind, name="Test " + kind[3:])
        aggregate.assign_object(model, products=[child], relating_object=parent)
        parent = child

    # Outer footprint 4 x 3 m. Side walls sit between the two full-width walls.
    for name, x, y, length, rotated in [
        ("South", 0, 0, 4, False), ("North", 0, 2.8, 4, False),
        ("West", .2, .2, 2.6, True), ("East", 4, .2, 2.6, True),
    ]:
        wall = root.create_entity(model, ifc_class="IfcWall", name=name)
        spatial.assign_container(model, products=[wall], relating_structure=parent)
        rep = geometry.add_wall_representation(model, context=body, length=length,
                                               height=2.7, thickness=.2)
        geometry.assign_representation(model, product=wall, representation=rep)
        matrix = np.eye(4)
        if rotated:
            matrix[:2, :2] = [[0, -1], [1, 0]]
        matrix[:2, 3] = [x, y]
        geometry.edit_object_placement(model, product=wall, matrix=matrix)
    model.write(str(folder / "demo.ifc"))
    export(folder)


def export(folder):
    """Project axis-aligned rectangular demo walls only, not general building sections."""
    model = ifcopenshell.open(str(folder / "demo.ifc"))
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    doc = ezdxf.new("R2010", units=ezdxf.units.MM)
    doc.layers.add("A-WALL")
    space = doc.modelspace()
    with (folder / "walls.csv").open("w", newline="") as stream:
        rows = csv.writer(stream)
        rows.writerow(["ifc_id", "wall", "length_mm", "thickness_mm", "height_mm"])
        for wall in model.by_type("IfcWall"):
            shape = ifcopenshell.geom.create_shape(settings, wall)
            vertices = np.round(get_vertices(shape.geometry) * 1000, 4)
            x, y, z = vertices.min(axis=0)
            X, Y, Z = vertices.max(axis=0)
            space.add_lwpolyline([(x, y), (X, y), (X, Y), (x, Y)], close=True,
                                 dxfattribs={"layer": "A-WALL"})
            rows.writerow([wall.GlobalId, wall.Name, max(X-x, Y-y), min(X-x, Y-y), Z-z])
    doc.saveas(folder / "plan.dxf")


if __name__ == "__main__":
    build(Path("build/demo"))
