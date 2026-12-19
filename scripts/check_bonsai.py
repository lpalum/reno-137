"""Run in a fresh background Blender process, not the uv environment."""
from pathlib import Path

import bpy

path = Path(__file__).resolve().parents[1] / 'build/demo/demo.ifc'
if 'FINISHED' not in bpy.ops.bim.load_project(filepath=str(path)):
    raise RuntimeError('Bonsai did not finish loading the demo')
walls = sorted(o.name for o in bpy.data.objects if o.name.startswith('IfcWall/'))
if walls != ['IfcWall/East', 'IfcWall/North', 'IfcWall/South', 'IfcWall/West']:
    raise RuntimeError(f'Unexpected wall import: {walls}')
print('Bonsai IFC import passed:', walls)
