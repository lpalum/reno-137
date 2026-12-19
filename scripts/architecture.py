"""E02 supplement: selected S05 context, roof solids, orthographic studies and photos."""
import ast
from scripts.character_view import viewer
from pathlib import Path

import numpy as np
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from shapely import MultiPoint

SITE = {
    'Front garden': '#C6DFBF', 'Front path': '#EDEBE3', 'Driveway': '#DED8CD',
    'Verandah floor': '#C8B299', 'North passage': '#EBE6DE', 'Side courtyard paving': '#E0D8CB',
    'Rear yard paving': '#ECE7DF', 'Rear car pad': '#D5D0C7', 'Store': '#718798', 'Shed': '#718798',
}
FIXTURES = {'Wardrobe':'BR', 'Base cabinets':'', 'Bath':'Bath', 'Toilet pan':'WC',
            'Vanity':'V', 'Washer':'WM', 'Sink':'Sink', 'Cooktop':'Hob', 'Fridge':'F'}
# Hinge X,Y, radius and start angle in plan. Only the study jamb and swing are confirmed.
SWINGS = {
    'Door leaf:1':(200,0,920,0), 'Door leaf:2':(1400,2000,900,0),
    'Door leaf:3':(1400,6000,900,0), 'Door leaf:4':(2400,12000,900,90),
    'Door leaf:5':(3400,12000,900,0), 'Door leaf:6':(2400,15400,920,270),
    'French door:1':(6200,10000,700,270), 'French door:2':(7600,10000,700,180),
}


def scene(source, out, details):
    """Preserve the archived viewer. Export only the relevant groups to a local copy."""
    html = source.read_text()
    before, data = html.split('var Xl=', 1)
    raw, after = data.split(';var Io=', 1)
    entries = [item for item in ast.literal_eval(raw) if item[0] in
               ('Existing','Site','Fences','Main house roof + verandah','Existing rear roofs')]
    door = [v for g,n,v in entries if (g,n)==('Existing','Door leaf')][3]
    for p in door:
        p[0] = round(-2.7-p[0], 4)
    # Prefer S02 and image8 over the legacy right-hand vanity. Keep this provisional.
    for group,name,pts in entries:
        if group=='Existing' and name in ('Vanity','Vanity top','Basin'):
            for p in pts:
                p[0] = round(p[0]-1.25, 4)
                p[2] = round(p[2]+.85, 4)
        if group=='Existing' and name in ('Toilet pan','Cistern'):
            # S05 uses X right, Z toward the street. Rotate clockwise about the
            # original back centre, then anchor on the tub wall beyond the bath.
            for p in pts:
                x,_,z = p
                p[0] = round(1.50 - (z + 3.86), 4)
                p[2] = round(-3.20 + (x + .05), 4)
    before = before.replace('<button>Option A</button><button>Option B</button>', '')
    after = after.replace('zi="Option B"','zi="Existing"')
    viewer(out,before,after,entries,details)
    result = []
    for group,name,pts in entries:
        if group == 'Fences' or (group=='Site' and name not in SITE):
            continue
        if group=='Existing' and name not in FIXTURES and name not in ('Basin','Vanity top','Benchtop','Cistern') and not name.startswith('Window '):
            continue
        xyz = np.rint((np.array(pts)[:,[0,2,1]]*[1,-1,1]+[3.75,11.5,-.15])*1000).astype(int)
        result.append((group,name,xyz))
    return result


def roof_faces(name):
    if name.startswith(('Main roof','Kitchen/dining')):
        return [[0,1,2,3],[0,4,5,1],[1,5,2],[2,5,4,3],[3,4,0]]
    if name=='Rear wing skillion':
        return [[0,1,2,3],[4,5,6,7],[0,4,7,1],[1,7,6,2],[2,6,5,3],[3,5,4,0]]
    if name=='Bullnose verandah roof':
        ends = [list(reversed(range(16))), list(reversed(range(16,32)))]
        return ends + [[j,31-j,31-i,i] for i in range(16) for j in [(i+1)%16]]
    return None


def supplement(context):
    """Return box elements plus local-coordinate meshes for the pitched and curved roofs."""
    parts, meshes, counts = [], {}, {}
    for group,name,xyz in context:
        counts[name] = counts.get(name,0)+1
        key = f'{name}:{counts[name]}'
        lo = xyz.min(0)
        faces = roof_faces(name)
        if faces:
            kind = 'Roof'
            meshes[key] = ((xyz-lo)/1000, faces)
        elif group=='Site':
            kind = 'Outbuilding' if name in ('Shed','Store') else 'Paving'
        elif name in FIXTURES:
            kind = 'Fixture'
        elif name in ('Basin','Vanity top','Benchtop','Cistern'):
            kind = 'Detail'
        elif name.startswith('Chimney'):
            kind = 'Chimney'
        else:
            kind = 'Trim'
        parts.append((kind,key,*lo,*np.ptp(xyz,axis=0)))
    return parts, meshes


def sheets(c,header,label,rect,parts,context):
    ink,teal,rust = '#193347','#00796D','#AB4427'
    def polygon(points,fill,stroke=ink):
        path=c.beginPath()
        for i,(x,y) in enumerate(points):
            (path.lineTo if i else path.moveTo)(x*mm,y*mm)
        path.close()
        c.setLineWidth(.45);c.setStrokeColor(HexColor(stroke));c.setFillColor(HexColor(fill))
        c.drawPath(path,fill=1,stroke=1)

    header('Site and roof   /   context','02')
    def plan(p): return (48+p[0]/90,77+p[1]/90)
    for name,color in SITE.items():
        pts=next(p for g,n,p in context if n==name)
        x,y=plan(pts.min(0));X,Y=plan(pts.max(0))
        rect(x,y,X-x,Y-y,color)
    for group,name,pts in context:
        faces=roof_faces(name)
        if not faces: continue
        if name.startswith('Bullnose'):
            polygon([plan(pts[i]) for i in (0,7,24,31)],'#B0C8CD')
        else:
            visible = faces[1:] if name.startswith('Kitchen') else faces[1:4] if len(faces)==5 else faces[1:2]
            for j,face in enumerate(visible):
                polygon([plan(pts[i]) for i in face],['#9CBBC2','#B5D2D0','#7496A3','#BCD6DC'][j])
    for group,name,pts in context:
        if name=='Chimney cap':
            x,y=plan(pts.min(0));X,Y=plan(pts.max(0));rect(x,y,X-x,Y-y,rust)
    for x,y,text in [(100,23400,'Store'),(2550,25200,'Shed'),(6900,23000,'Rear pad'),(2600,18800,'Rear yard'),
                     (2450,13500,'Study wing'),(2600,5900,'Main roof'),(2600,-850,'Verandah'),(6900,400,'Drive'),(6900,6700,'Courtyard'),(6750,15100,'Kitchen')]:
        label(*plan((x,y)),text,9,ink,True,True)
    label(39,372,'REAR LANE',11,teal,True);label(39,35,'STREET',11,teal,True)
    label(169,357,'NORTH   /   APPROX. LEFT',11,teal,True)
    for i,(title,lines) in enumerate([
        ('01   Street edge',['Front garden, path and covered verandah.', 'Driveway beside the bedroom wing.', 'Check gate, posts and setback on site.']),
        ('02   Courtyard',['The dining doors face the side court.', 'Confirm step down, drainage, screening', 'and the opening beside the living room.']),
        ('03   Rear access',['Lane, parking pad, store and shed shown', 'as context. Verify extents, finished levels', 'and clearance to the kitchen.']),
        ('04   Roof forms',['Street gable, rear hip, skillion and curved', 'verandah are S05 massing assumptions.', 'Confirm pitches, junctions and gutters.']),
        ('05   Survey required',['Colour edges are not title boundaries.', 'Do not infer setbacks or area. North is', 'indicative from the S02 listing only.'])]):
        label(169,326-i*58,title,14,rust,True)
        for j,line in enumerate(lines):label(169,315-i*58-j*7,line,11)
    c.showPage()
    header('Exterior   /   projected elevations','03')
    palette={'Wall':'#F2EEE6','Floor':'#BDB5A7','Lintel':'#F2EEE6','Glass':'#86B6C6',
             'Trim':'#E0D5BD','Roof':'#829EA9','Chimney':'#B6775F'}
    roof_points={n+':1':pts for _,n,pts in context if roof_faces(n)}
    for axis,sign,centre,base,title in [(0,1,78,272,'01   Street'),(0,-1,218,272,'02   Rear'),
                                        (1,1,148,165,'03   Courtyard side'),(1,-1,148,60,'04   Passage side')]:
        shapes=[]
        for kind,key,x,y,z,w,d,h in parts:
            if key in ('Door leaf:1','Door leaf:6','French door:1','French door:2'):
                # Screen the background walls at the exterior openings in elevation only.
                a,b,r,angle = SWINGS[key]
                x,y,w,d = (a-r if angle==180 else a),b,r,35
                kind='Opening'
                palette['Opening']='#506873'
            if kind not in palette: continue
            pts=roof_points.get(key)
            if pts is None:
                pts=np.array([[a,b,g] for a in (x,x+w) for b in (y,y+d) for g in (z,z+h)])
            u=sign*(pts[:,axis]-[4250,9400][axis])/80+centre
            v=base+pts[:,2]/80
            depth=sign*pts[:,1-axis]*(1 if axis==0 else -1)
            hull=MultiPoint(np.column_stack((u,v))).convex_hull
            shapes.append((depth.min(),kind,list(hull.exterior.coords)))
        for _,kind,coords in sorted(shapes, key=lambda row:-row[0]):
            polygon(coords,palette[kind], '#73818A' if kind!='Wall' else '#DED9CE')
        rect(centre-(58 if axis==0 else 127),base-2,116 if axis==0 else 254,.5,ink)
        label(centre,base-10,title,12,teal,True,True)
    label(16,367,'Envelope studies from S05. Doors shown as openings. Site screens, neighbours and outbuildings omitted.',11)
    label(16,33,'Roof silhouettes and heights are provisional. Check against on-site photographs and a level survey.',11,rust)
    c.showPage()
    header('Photo record   /   fabric and finishes','04')
    label(16,369,'Listing photographs, not a current condition survey. Confirm retained features and any subsequent alterations.',11)
    photos=[('main','Street gable, verandah and chimney pair'),('image10','Paved rear yard and lane access'),
            ('image2','Living room: fireplace and timber floor'),('image6','Bedroom: fireplace and window trim'),
            ('image3','Kitchen: rear window and return benches'),('image4','Dining: exposed brick and courtyard doors'),
            ('image8','Bathroom: vanity and shower over bath'),('image9','Small room: high-level side opening')]
    for i,(stem,caption) in enumerate(photos):
        x,y=16+i%2*135,294-i//2*83
        c.drawImage(str(Path('reference/photos')/(stem+'.jpg')),x*mm,y*mm,130*mm,68*mm,preserveAspectRatio=True)
        label(x,y-6,caption,10,ink,True);label(x,y-11,stem+'.jpg',8,teal)
    c.showPage()
