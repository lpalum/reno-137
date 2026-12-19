"""E03 interpretive details. All offsets and profiles are estimates in local mm."""
from collections import Counter
from math import sqrt

import numpy as np
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from shapely import MultiPoint

# Common finish keys across IFC, the viewer and the drawing key. Not product selections.
FINISHES = {
    'Paint': ('Painted trim', 'F5EFE0'), 'Plaster': ('Light plaster', 'E4DFD4'),
    'Brick': ('Exposed brick', 'AA6045'), 'Timber': ('Warm timber', 'A96D42'),
    'Iron': ('Dark insert', '292F32'), 'Slate': ('Hearth', '646467'),
    'Tile': ('Warm floor tile', 'B99C7D'), 'Ceramic': ('Bathroom tile', 'E3DED3'),
    'Stone': ('Counter surface', 'CAC1AC'), 'Glass': ('Glazing', '93BDCB'),
    'Roof': ('Roof study', '627780'), 'Joinery': ('Pale joinery', 'EFEDE2'),
}


def character():
    """Return physical study solids. Plan vertices are counterclockwise."""
    items = []
    counts = Counter()

    def prism(name, finish, xy, z, top):
        counts[name] += 1
        tag = f'{name}:{counts[name]}'
        pts = np.array([(x,y,h) for h in (z,top) for x,y in xy],dtype=float)
        items.append((tag,finish,pts))

    def box(name, finish, x,y,z,X,Y,Z):
        prism(name,finish,[(x,y),(X,y),(X,Y),(x,Y)],z,Z)

    # S02 symbols: diagonals in front bedroom and living. No implied flue route.
    for room,x,y,direction in [('Bedroom',5200,3650,-1),('Living',5200,7450,1)]:
        def point(offset, depth):
            return (x-450+(offset-depth)/sqrt(2), y+direction*(450+(offset+depth)/sqrt(2)))

        def face(name, finish, half, back, front, bottom, top, offset=0):
            xy = [point(offset+a,b) for a,b in [(-half,back),(half,back),(half,front),(-half,front)]]
            prism(room+' '+name,finish,xy[::direction],bottom,top)

        prism(room+' breast','Plaster',[(x,y),(x-900,y),(x,y+900*direction)][::-direction],0,2700)
        face('hearth','Slate',615,0,300,0,35)
        face('insert','Iron',390,0,25,35,870)
        finish = 'Timber' if room=='Bedroom' else 'Paint'
        for side in (-1,1):
            face('jamb',finish,70,0,100,35,955,480*side)
        face('frieze',finish,555,0,100,860,1050)
        face('mantel',finish,615,0,185,1050,1110)

    # S03 image3: opposite return and pale upper cupboards. Recesses are indicative.
    box('Kitchen return','Joinery',7800,16750,0,8400,18150,860)
    box('Return top','Stone',7780,16750,860,8400,18150,900)
    box('Wall cabinet west','Joinery',5350,16100,1490,5680,18680,2370)
    box('Wall cabinet east','Joinery',8070,16750,1490,8400,18680,2370)
    box('Kitchen splashback','Ceramic',5350,16100,900,5362,18150,1490)
    box('Dining brick','Brick',8385,10100,0,8400,16050,2700)
    box('Shower screen','Glass',4550,13350,550,4562,14100,2020)
    box('Bath tile','Ceramic',5188,12400,550,5200,14100,2240)
    box('Vanity mirror','Glass',3450,13200,1080,3475,14400,2020)
    # Selected original-room wall runs; stop at openings and the diagonal surrounds.
    for y,x0,x1,side in [(3650,1450,4300,-1),(3750,1450,5200,1),
                         (7350,1450,5200,-1),(7450,1450,4300,1),(11050,100,2350,-1)]:
        for name,z,h,depth in [('Skirting',0,160,22),('Picture rail',2240,40,25),
                               ('Cornice',2580,75,55),('Crown',2655,45,105)]:
            box(name,'Paint',x0,min(y,y+side*depth),z,x1,max(y,y+side*depth),z+h)
    for x in (200,2200):
        width=1000 if x==200 else 2400
        bottom=0 if x==200 else 840
        for a in (x-85,x+width):
            box('Street casing','Paint',a,-136,bottom,a+85,-100,2110)
        box('Street header','Paint',x-110,-152,2100,x+width+110,-100,2220)
    for a,b in [(2000,2900),(6000,6900)]:
        for y in (a-85,b):
            box('Hall casing','Paint',1320,y,0,1350,y+85,2110)
        box('Hall header','Paint',1310,a-85,2100,1350,b+85,2190)
    return items


def solids(items):
    parts,meshes,finishes = [],{},{}
    for key,finish,pts in items:
        n = len(pts)//2
        faces = [list(reversed(range(n))),list(range(n,n*2))]
        faces.extend([i,j,j+n,i+n] for i in range(n) for j in [(i+1)%n])
        lo=pts.min(0)
        parts.append(('Detail',key,*lo,*np.ptp(pts,axis=0)))
        meshes[key]=((pts-lo)/1000,faces)
        finishes[key]=finish
    return parts, meshes, finishes


def finish_of(name):
    if name.startswith('Floor '):
        if name in ('Floor Kitchen','Floor Dining'): return 'Tile'
        return 'Ceramic' if 'Bath' in name else 'Timber'
    if name.startswith(('Wall ','Lintel')): return 'Plaster'
    if name.startswith(('Window ','Verandah post','Verandah frieze','Gable band')): return 'Paint'
    if name.startswith('Chimney'): return 'Brick'
    if name in ('Base cabinets','Wardrobe','Vanity'): return 'Joinery'
    if name in ('Bath','Toilet pan','Basin'): return 'Ceramic'
    if name in ('Benchtop','Vanity top'): return 'Stone'
    if 'roof' in name or 'skillion' in name: return 'Roof'
    if name=='Glass': return 'Glass'
    if name in ('French door','Door leaf'): return 'Timber'
    return None


def section_sheet(c,header,label,rect,parts,meshes):
    """Cut convex solids at a local plane, intersecting actual edges, not bounding roofs."""
    ink,teal,rust='#193347','#00796D','#AB4427'
    header('Sections   /   form studies','06')
    label(16,368,'Unmeasured S05 geometry. FFL is a local reference, not a survey level. No structural build-ups implied.',11,rust,True)
    for axis,cut,title,base,start,scale in [(0,3000,'A    Street to rear hall   /   longitudinal',250,39,74),
                                           (1,13500,'B    Study to dining   /   transverse',91,55,48)]:
        label(16,base+98 if axis==0 else base+126,title,16,teal,True)
        for kind,key,x,y,z,w,d,h in parts:
            if kind not in ('Floor','Wall','Lintel','Roof','Glass','Trim','Fixture','Detail'): continue
            if not (x,y)[axis] < cut < (x+w,y+d)[axis]: continue
            if key in meshes:
                vertices,faces=meshes[key]
                pts=np.array(vertices)*1000+[x,y,z]
                section=[]
                for face in faces:
                    for i,j in zip(face,face[1:]+face[:1]):
                        a,b=pts[i],pts[j]
                        if a[axis] <= cut < b[axis]:
                            v=a+(b-a)*(cut-a[axis])/(b[axis]-a[axis])
                            section.append((v[1-axis],v[2]))
                hull=MultiPoint(section).convex_hull
                if hull.geom_type!='Polygon': continue
                outline=list(hull.exterior.coords)
            else:
                lo,hi=(y,y+d) if axis==0 else (x,x+w)
                outline=[(lo,z),(hi,z),(hi,z+h),(lo,z+h)]
            path=c.beginPath()
            for i,(u,v) in enumerate(outline):
                (path.lineTo if i else path.moveTo)((start+u/scale)*mm,(base+v/scale)*mm)
            path.close()
            color={'Roof':'#C9DDDB','Fixture':'#D8AE83','Glass':'#559DB0','Detail':'#AD7454'}.get(kind,ink)
            c.setFillColor(HexColor(color));c.setStrokeColor(HexColor(ink));c.setLineWidth(.45)
            c.drawPath(path,stroke=1,fill=1)
        rooms = [(1800,'Front bedroom'),(5500,'Middle bedroom'),(9100,'Living'),(13200,'Rear hall')] if axis==0 else [(1200,'Study'),(2900,'Hall'),(4350,'Bath'),(6900,'Dining')]
        for u,text in rooms: label(start+u/scale,base-10,text,10,ink,True,True)
        label(16,base-21,('A   X = 3.00 m   /   street at left' if axis==0 else 'B   Y = 13.50 m   /   passage side at left')+'     |     Assumed wall head +2.70 m above FFL',10,teal)
    label(16,50,'On site: measure floor steps, ceiling heights, eaves and ridges. Verify roof intersections before detailing.',11,ink,True)
    label(16,40,'Dark = wall / floor   |   pale teal = roof envelope only   |   ochre = fit-out   |   blue = glass. Cuts at different scales.',10)
    c.showPage()
    header('Character   /   working palette','07')
    label(16,368,'Illustrative colours only. Inspect finishes and record condition before making retention decisions.',11,rust,True)
    for i,(name,(description,hexcode)) in enumerate(FINISHES.items()):
        x=16+(i%4)*67; y=325-(i//4)*48
        rect(x,y,60,29,'#'+hexcode);label(x,y-6,description,11,ink,True);label(x,y-12,name+'  /  #'+hexcode,9,teal)
    for i,(title,source,lines) in enumerate([
        ('Fireplaces','S02  /  image2, image6',['Diagonal breasts, hearths and mantels are studies. Check which', 'surrounds remain, their projections and flue paths.']),
        ('Period joinery','S03  /  main, image2',['Confirm casing widths, picture rails, cornices, sill profiles and', 'weatherboard spacing. Selected runs illustrate character only.']),
        ('Kitchen and dining','S03  /  image3, image4, image5',['Confirm both bench returns and appliance widths. The exposed', 'brick wall is indicated, not evidence of structural capacity.']),
        ('Bathroom','S02  /  image8',['Vanity opposite the bath follows the plan and photograph. Check', 'washer recess, screen, tile heights, plumbing and clearances.'])]):
        y=188-i*40
        rect(16,y+7,265,.25,'#B7C7CE');label(16,y,title,13,teal,True);label(16,y-7,source,9,ink)
        for j,line in enumerate(lines):label(106,y-j*7,line,11,ink)
    c.showPage()
