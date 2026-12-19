"""E03: interpretive reconstruction, not a measured survey."""
from scripts.character import FINISHES, character, finish_of, solids, section_sheet
from ifcopenshell.api import material
from scripts.architecture import FIXTURES, SWINGS, scene, supplement, sheets
import ast
import csv
import re
import uuid
from collections import Counter
from pathlib import Path

import ezdxf
import ifcopenshell.guid
import numpy as np
from ifcopenshell.api import aggregate, context, geometry, project, root, spatial, unit
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

SOURCE = Path('visualization/viewer/Reno.html')
# Viewer floor name: print name, S02 listing text (not measured dimensions)
ROOMS = {
    'Entry hall': ('Entry', ''), 'Bedroom 2': ('Front bedroom', '3.7 x 3.6'),
    'Bedroom 3': ('Middle bedroom', '3.7 x 3.6'), 'Living': ('Living', '5.1 x 3.6'),
    'Study': ('Study', '2.1 x 4.1'), 'Hall': ('Hall', ''),
    'Bath + laundry': ('Bath + laundry', ''), 'Dining': ('Dining', '3.1 x 8.2 combined'),
    'Kitchen': ('Kitchen', 'included with dining'),
}
TYPES = {'Floor': 'IfcSlab', 'Wall': 'IfcWall', 'Glass': 'IfcWindow',
         'Lintel': 'IfcBeam', 'Door leaf': 'IfcDoor', 'French door': 'IfcDoor'}
TYPES.update(Detail='IfcBuildingElementProxy', Roof='IfcRoof', Chimney='IfcChimney', Trim='IfcBuildingElementProxy',
             Fixture='IfcFurnishingElement', Paving='IfcSlab', Outbuilding='IfcBuildingElementProxy')
STUDY_DOOR = 'Door leaf:4'
NOTICE = 'E03  /  DIMENSIONS UNVERIFIED  /  NOT FOR CONSTRUCTION'


def extract():
    parts, counts = [], Counter()
    for name, raw in re.findall(r'\["Existing","([^"]+)",(\[\[.*?\]\])\]', SOURCE.read_text()):
        kind = name.split()[0] if name.startswith(('Wall ', 'Floor ')) else name
        if kind not in TYPES:
            continue
        p = np.array(ast.literal_eval(raw))
        if p.shape != (8, 3) or not all(len(set(axis)) == 2 for axis in p.T):
            raise ValueError(f'Expected an axis-aligned box: {name}')
        # Viewer X/up/Z to project X/rear/up, in mm. Front-left slab corner = (0,0,0) at FFL.
        xyz = np.rint((p[:, [0, 2, 1]] * [1, -1, 1] + [3.75, 11.5, -.15]) * 1000).astype(int)
        counts[name] += 1
        key = f'{name}:{counts[name]}'
        if key == STUDY_DOOR:
            # Owner confirms inward swing and hinge at the living-room end.
            if tuple(xyz.min(0)[:2]) != (2400, 12000) or tuple(np.ptp(xyz, axis=0)[:2]) != (900, 40):
                raise ValueError('Source door changed; review RM05 swing correction')
            xyz[:, 0] = 2 * 2400 - xyz[:, 0]
        parts.append((kind, key, *xyz.min(0), *np.ptp(xyz, axis=0)))
    if {p[1][6:-2] for p in parts if p[0] == 'Floor'} != set(ROOMS):
        raise ValueError('Source room names changed; reconcile with S02 before proceeding')
    return parts


def guid(key):
    return ifcopenshell.guid.compress(uuid.uuid5(uuid.NAMESPACE_URL, 'reno-137/existing/'+key).hex)


def model(parts, out, meshes, finishes):
    f = project.create_file(version='IFC4')

    def create(cls, key):
        obj = root.create_entity(f, ifc_class=cls, name=key)
        obj.GlobalId = guid(key)
        obj.Description = NOTICE
        return obj

    parent = create('IfcProject', 'Reno 137 - existing study')
    unit.assign_unit(f)
    ctx = context.add_context(f, context_type='Model')
    body = context.add_context(f, context_type='Model', context_identifier='Body',
                               target_view='MODEL_VIEW', parent=ctx)
    for cls, name in [('IfcSite', 'Local datum'), ('IfcBuilding', 'Existing'), ('IfcBuildingStorey', 'Ground')]:
        child = create(cls, name)
        aggregate.assign_object(f, products=[child], relating_object=parent)
        parent = child
    objects = []
    for kind, key, x, y, z, w, d, h in parts:
        obj = create(TYPES[kind], key)
        objects.append(obj)
        if key in meshes:
            vertices, faces = meshes[key]
            rep = geometry.add_mesh_representation(f, context=body, vertices=[vertices.tolist()], faces=[faces])
        else:
            rep = geometry.add_wall_representation(f, context=body, length=w/1000, thickness=d/1000, height=h/1000)
        geometry.assign_representation(f, product=obj, representation=rep)
    spatial.assign_container(f, products=objects, relating_structure=parent)
    for obj, (_, _, x, y, z, *_) in zip(objects, parts):
        m = np.eye(4)
        m[:3, 3] = np.array([x,y,z])/1000
        geometry.edit_object_placement(f, product=obj, matrix=m)
    for finish,(description,colour) in FINISHES.items():
        assigned = [o for o in objects if finishes.get(o.Name,finish_of(o.Name.split(':')[0])) == finish]
        if assigned:
            sample=material.add_material(f,name=description,description=f'E03 study colour #{colour}, not a specification')
            material.assign_material(f,products=assigned,material=sample)
    f.write(str(out/'existing.ifc'))


def draw(parts, out, context, details, meshes):
    c = Canvas(str(out/'existing.pdf'), pagesize=A3)
    c.setTitle('Reno 137 | Existing conditions - unverified')
    ink, teal, rust = '#193347', '#00796D', '#AB4427'

    def rect(x,y,w,h,color):
        c.setFillColor(HexColor(color))
        c.rect(x*mm,y*mm,w*mm,h*mm,fill=1,stroke=0)

    def label(x,y,text,size=10,color=ink,bold=False,centre=False):
        c.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
        c.setFillColor(HexColor(color))
        (c.drawCentredString if centre else c.drawString)(x*mm,y*mm,text)

    def header(title,page):
        rect(0,414,297,6,teal)
        label(16,399,'RENO 137     /     EXISTING CONDITIONS                                      E03     +     '+page,11,teal,True)
        label(16,383,title,28,ink,True)
        rect(16,24,265,.4,ink)
        label(16,15,NOTICE,10,rust,True)
        label(221,15,'A3   /   DO NOT SCALE',10,ink,True)

    header('Ground floor   /   review plan','01')
    doc = ezdxf.new('R2010', units=ezdxf.units.MM)
    space = doc.modelspace()
    for layer, color in [('Wall',7),('Window',4),('Door',3),('Notes',2),('Fixture',8),('Site',9),('Detail',30),('Sections',6)]:
        doc.layers.add('E-'+layer, color=color)

    def note(x,y,text):
        space.add_text(text, height=155, dxfattribs={'layer':'E-Notes'}).set_placement((x,y))

    note(0,-700,NOTICE+'  /  mm  /  STREET')
    rows = []
    for kind in ['Floor','Fixture','Wall','Glass','Door leaf','French door','Paving','Outbuilding']:
        for k,key,x,y,z,w,d,h in parts:
            if k != kind or (k == 'Wall' and key.startswith('Wall below')):
                continue
            X,Y = 21+x/60,45+y/60
            if k == 'Floor':
                source = key[6:-2]
                name, listing = ROOMS[source]
                tag = f'RM{list(ROOMS).index(source)+1:02d}'
                rows.append((tag,name,source,listing,w,d,guid(key),'unverified'))
                tint = '#E0F2EB' if source in ('Living','Dining','Kitchen') else '#E8EFF4'
                rect(X,Y,w/60,d/60,tint)
                cx,cy = X+w/120,Y+d/120
                if source == 'Bath + laundry':
                    cx -= 3
                    cy -= 10
                    name = ''
                label(cx,cy+2,tag,9,teal,True,True)
                label(cx,cy-3,name,9,ink,True,True)
                note(x+120,y+d/2,tag)
                if name:
                    note(x+120,y+d/2-240,name)
            elif k in ('Paving','Outbuilding','Fixture'):
                layer = 'E-Fixture' if k=='Fixture' else 'E-Site'
                space.add_lwpolyline([(x,y),(x+w,y),(x+w,y+d),(x,y+d)],close=True,dxfattribs={'layer':layer})
                if k=='Fixture':
                    symbol = FIXTURES[key.split(':')[0]]
                    c.setFillColor(HexColor('#F6EBD7')); c.setStrokeColor(HexColor('#A88D62')); c.setLineWidth(.5)
                    c.rect(X*mm,Y*mm,w/60*mm,d/60*mm,stroke=1,fill=1)
                    if key == 'Toilet pan:1':
                        _,_,a,b,_,cw,cd,_ = next(p for p in parts if p[1]=='Cistern:1')
                        space.add_lwpolyline([(a,b),(a+cw,b),(a+cw,b+cd),(a,b+cd)],close=True,dxfattribs={'layer':'E-Fixture'})
                        rect(21+a/60,45+b/60,cw/60,cd/60,'#A88D62')
                        label(X+(a-x)/120,Y+d/120-1,symbol,7,ink,True,True)
                    else:
                        label(X+w/120,Y+d/120-1,symbol,7,ink,True,True)
            else:
                layer,color = ('Wall',ink) if k=='Wall' else ('Window','#219BA9') if k=='Glass' else ('Door',rust)
                rect(X,Y,max(.65,w/60),max(.65,d/60),color)
                space.add_lwpolyline([(x,y),(x+w,y),(x+w,y+d),(x,y+d)],close=True,dxfattribs={'layer':'E-'+layer})
                if key in SWINGS:
                    a,b,r,angle = SWINGS[key]
                    space.add_arc((a,b),r,angle,angle+90,dxfattribs={'layer':'E-Door'})
                    c.setStrokeColor(HexColor(rust)); c.setLineWidth(.8 if key==STUDY_DOOR else .4)
                    c.arc((21+(a-r)/60)*mm,(45+(b-r)/60)*mm,(21+(a+r)/60)*mm,(45+(b+r)/60)*mm,angle,90)
    for key,finish,pts in details:
        if not any(t in key for t in ('breast','hearth','Kitchen return','Shower screen','Dining brick')):
            continue
        ring=pts[:len(pts)//2,:2]
        space.add_lwpolyline(ring,close=True,dxfattribs={'layer':'E-Detail'})
        path=c.beginPath()
        for i,(x,y) in enumerate(ring):
            (path.lineTo if i else path.moveTo)((21+x/60)*mm,(45+y/60)*mm)
        path.close(); c.setFillColor(HexColor('#'+FINISHES[finish][1])); c.setStrokeColor(HexColor(rust))
        c.drawPath(path,stroke=1,fill=1)
    for tag,p,q in [('A',(3000,-240),(3000,15800)),('B',(-350,13500),(8850,13500))]:
        space.add_line(p,q,dxfattribs={'layer':'E-Sections'})
        for x,y in (p,q):
            label(21+x/60,45+y/60-1,tag,10,rust,True,True)
            space.add_text(tag,height=180,dxfattribs={'layer':'E-Sections'}).set_placement((x,y))
    doc.saveas(out/'existing.dxf')
    with (out/'rooms.csv').open('w',newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['id','room','viewer_floor','S02_listing_m','study_patch_x_mm','study_patch_y_mm','ifc_slab_guid','status'])
        writer.writerows(sorted(rows))
    label(22,367,'REAR  /  LANE',10,teal,True)
    label(22,34,'FRONT  /  STREET',10,teal,True)
    label(133,163,'Side courtyard',10,teal,True,True)
    label(133,157,'context only',9,ink,False,True)
    label(181,362,'SOURCE KEY',11,teal,True)
    for i,line in enumerate(['Geometry: Existing scene in Reno.html.', 'S01: 2009 plan. S02: floorplan1.jpg.', 'Listing sizes in metres, not verified.']):
        label(181,352-i*6,line,11)
    for i,(tag,name,_,listing,*_) in enumerate(sorted(rows)):
        y = 320-i*13
        rect(181,y-3,98,.2,'#B7C7CE')
        label(181,y,tag,9,teal,True); label(193,y,name,10,ink,True);label(226,y,listing or 'Check on site',10)
    for i,(title,lines) in enumerate([
        ('01    Study and hall',['Owner confirms a separate study and', 'hall, inward swing and hinge jamb.', 'Measure leaf and clear opening.']),
        ('02    Living to dining',['Verify clear opening beside courtyard', 'doors, wall returns and threshold.']),
        ('03    Rear kitchen',['S02 groups dining and kitchen. Verify', 'the full run and both end walls.'])]):
        label(181,192-i*36,title,13,rust,True)
        for j,line in enumerate(lines): label(181,183-i*36-j*6,line,10)
    for i,(title,color) in enumerate([('Wall segment',ink),('Glazing indication','#219BA9'),('Door leaf indication',rust)]):
        rect(181,78-i*9,8,1.4,color);label(193,77-i*9,title,10)
    label(181,49,'Tan: indicative fixtures and robes.',10)
    label(181,43,'Verify all other swings and fit-out.',10)
    label(181,37,'BR robe / WM washer / V vanity / F fridge',9)
    c.showPage()
    sheets(c,header,label,rect,parts,context)
    header('Site check   /   measurement record','05')
    label(16,370,'Date: __________________     Measured by: __________________     Method: __________________     Sketch ref: __________',11)
    label(16,356,'Record clear finished-face dimensions in mm. Add endpoints and diagonals on a marked copy of sheet 01.',12)
    label(16,348,'Keep discrepancies visible. Record levels relative to a documented benchmark. Do not infer structural conditions.',11)
    for x,text in [(16,'ROOM'),(79,'WIDTH'),(111,'DEPTH'),(143,'HEIGHT'),(175,'OPENINGS / OFFSETS / NOTES')]: label(x,331,text,10,teal,True)
    for i,(tag,name,*_) in enumerate(sorted(rows)):
        y=317-i*15
        label(16,y,tag+'   '+name,11,ink,True)
        for x,width in [(79,27),(111,27),(143,27),(175,106)]: rect(x,y-1,width,.25,ink)
    label(16,171,'Critical checks before design',17,ink,True)
    for i,text in enumerate(['Overall external runs, diagonals and wall thicknesses at accessible reveals.',
                             'Study / rear hall: measure partition, inward door and hinge offset, rear exit and bathroom doors.',
                             'Living / dining: opening width and height, wall returns and courtyard door position.',
                             'Kitchen / dining: full length, step in wall, rear window sill and head heights.',
                             'Bath / laundry: fixture positions, service points, vents and floor level changes.',
                             'Street and rear: verandah, lane access, side setbacks, courtyard and outdoor levels.']):
        label(16,155-i*20,f'{i+1:02}',11,teal,True);label(28,155-i*20,text,11)
        rect(28,144-i*20,253,.2,ink)
    label(16,32,'Refer boundaries and levels to a surveyor; refer concealed services and structure to qualified specialists.',10,rust,True)
    c.showPage()
    section_sheet(c,header,label,rect,parts,meshes)
    c.save()


def build(out):
    out.mkdir(exist_ok=True,parents=True)
    parts = extract()
    details = character()
    context = scene(SOURCE, out, details)
    extra, meshes = supplement(context)
    parts.extend(extra)
    features, geometry_map, finishes = solids(details)
    parts.extend(features)
    meshes.update(geometry_map)
    model(parts,out,meshes,finishes)
    draw(parts,out,context,details,meshes)


if __name__ == '__main__':
    build(Path('build/existing'))
