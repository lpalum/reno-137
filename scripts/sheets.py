"""Generate blank LT layouts, never edit the working drawing."""
import csv
from pathlib import Path

import ezdxf
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/sheets'
SIZES = {'A3': (420, 297), 'A1': (841, 594)}
# ACI colour and hundredths of a millimetre. Existing layers are not modified.
PENS = {'A-WALLS EXISTING': (41, 35), 'A-WALLS PROPOSED': (40, 50),
        'A-DEMO': (1, 25), 'A-DOORS': (3, 25), 'A-WINDOWS': (4, 25),
        'A-FIXT': (6, 18), 'A-JOINERY': (5, 18), 'A-DIMS': (110, 18),
        'A-TEXT': (110, 18), 'A-ROOF': (7, 35), 'A-SHEET': (7, 25),
        'A-VPORT': (8, 13)}


def layouts(dest):
    doc = ezdxf.new('R2013', setup=True, units=ezdxf.units.MM)
    for layer, (color, weight) in PENS.items():
        doc.layers.add(layer, color=color, lineweight=weight,
                       linetype='DASHED' if layer == 'A-DEMO' else 'Continuous',
                       plot=layer != 'A-VPORT')
    block = doc.blocks.new('R137_TITLE_01')
    # One fixed-size title strip on both formats, coordinates in paper mm.
    for y, cells in [(0, [(75,'SITE','TBC'),(45,'DESIGN','TBC'),(38,'DRAWN','TBC'),
                          (38,'CHECKED','TBC'),(44,'DATE','YYYY-MM-DD'),(160,'CHANGE','Initial review')]),
                     (13, [(75,'PROJECT','Reno 137'),(121,'TITLE','Drawing title'),
                           (44,'STAGE','TBC'),(80,'PURPOSE','Design review'),(42,'SCALE','NTS'),(38,'PAPER','A3')]),
                     (26, [(320,'STATUS','NOT FOR CONSTRUCTION'),(52,'SHEET','A-XXX'),(28,'REV','P01')])]:
        x = 0
        for width, tag, default in cells:
            block.add_lwpolyline([(x,y),(x+width,y),(x+width,y+13),(x,y+13)], close=True)
            block.add_text(tag, height=1.8, dxfattribs={'insert':(x+2,y+9.4)})
            block.add_attdef(tag, (x+2,y+2.4), text=default, height=4 if y==26 else 3)
            x += width
        assert x == 400
    # Leave prior revision fields blank until an actual change is recorded.
    for n in range(2):
        y = 39 + 8*n
        for x, width, tag in [(220,30,'REV'),(250,35,'DATE'),(285,115,'CHANGE')]:
            block.add_lwpolyline([(x,y),(x+width,y),(x+width,y+8),(x,y+8)], close=True)
            block.add_attdef(f'PRIOR{n+1}_{tag}', (x+2,y+2.5), text='', height=2.5)
    doc.layouts.rename('Layout1','A3')
    for name, (w,h) in SIZES.items():
        sheet = doc.layout(name) if name == 'A3' else doc.layouts.new(name)
        sheet.page_setup(size=(w,h), units='mm', scale=(1,1), name=name)
        sheet.add_lwpolyline([(10,10),(w-10,10),(w-10,h-10),(10,h-10)], close=True,
                             dxfattribs={'layer':'A-SHEET'})
        ref = sheet.add_blockref(block.name,(w-410,10),dxfattribs={'layer':'A-SHEET'})
        ref.add_auto_attribs({'PAPER':name})
    doc.saveas(dest)
    check = ezdxf.readfile(dest)
    assert check.units == 4 and not check.audit().has_errors and not len(check.modelspace())
    assert check.layers.get('A-VPORT').dxf.plot == 0
    for name, size in SIZES.items():
        sheet = check.layout(name)
        assert (sheet.dxf.paper_width, sheet.dxf.paper_height) == size
        ref, = sheet.query('INSERT')
        assert ref.get_attrib_text('PAPER') == name and len(ref.attribs) == 21
        assert ref.dxf.insert.x + 400 == size[0]-10


def worksheet(dest):
    c = Canvas(str(dest), pagesize=A4)
    c.setTitle('Reno 137 | V06 exterior checks')
    for side in ('Street', 'Rear', 'Left facing from street', 'Right facing from street'):
        c.scale(mm, mm)
        def text(x, y, label, size=3):
            c.setFont('Helvetica', size)
            c.drawString(x,y,label)
        text(14,277,'137   /   V06     ' + side,6)
        text(14,266,'Date (YYYY-MM-DD):                            Recorder:                                      Source / photo IDs:')
        text(14,257,'Floor datum / benchmark:                                                       Checked by / date:')
        text(14,246,'Sketch looking at wall. Label corners, openings, setbacks, ground changes and roof junctions.')
        c.setLineWidth(.18)
        c.rect(14,158,182,83)
        text(14,151,'All readings in mm. Use signed heights from one datum. E = estimated, M = measured, V = verified.')
        xs = [14,75,123,146,183,196]
        labels = ['Wall runs / offsets','Ground / threshold','Sills / heads / widths','Wall head / eaves','Gutter / overhang','Ridge / pitch rise:run','Valley / abutment','Verandah / stack','Downpipe / outlet','Diagonal / check','Other','Other']
        for x in xs:
            c.line(x,28,x,145)
        for x, title in zip(xs,['Item / ID','From - to','mm','Method','E/M/V']):
            text(x+1,139,title)
        for i,label in enumerate(['']+labels):
            y = 145-i*9
            c.line(14,y,196,y)
            text(15,y-6,label)
        c.line(14,28,196,28)
        text(14,20,'Record conflicts separately. Ground-level observations only. Leave inaccessible heights for a surveyor.')
        text(14,13,'FIELD RECORD   /   NOT FOR CONSTRUCTION   /   Keep completed sheets private')
        c.showPage()
    c.save()


def preview(dest, rows):
    # Show the actual A3 block with example attributes, not an issued sheet.
    doc = ezdxf.readfile(dest.with_name('R137-LT.dxf'))
    sheet = doc.layout('A3')
    ref, = sheet.query('INSERT')
    ref.get_attrib('TITLE').dxf.text = 'Working register | template preview'
    ref.get_attrib('SHEET').dxf.text = 'DRAFT'
    c = Canvas(str(dest),pagesize=(420*mm,297*mm))
    c.setTitle('Reno 137 | Draft sheet register')
    c.scale(mm,mm)
    c.setLineWidth(.2)
    for e in [*sheet.query('LWPOLYLINE'), *ref.virtual_entities(), *ref.attribs]:
        if e.dxftype() == 'LWPOLYLINE':
            pts = list(e.get_points('xy'))
            for a,b in zip(pts,pts[1:]+pts[:1]):
                c.line(*a,*b)
        elif e.dxftype() in ('TEXT','ATTRIB'):
            c.setFont('Helvetica',e.dxf.height*1.18)
            c.drawString(e.dxf.insert.x,e.dxf.insert.y,e.dxf.text)
    c.setFillColor('#183646')
    c.setFont('Helvetica-Bold',7)
    c.drawString(18,272,'137    /    Drawing register')
    c.setFont('Helvetica',3.5)
    c.drawString(18,262,'Design development     /     Scales are targets only. No sheet revisions issued. Blank rows above title strip are for prior revisions.')
    for i,row in enumerate([dict(id='Sheet',stage='Stage',title='Drawing',target_scale='Scale',revision='Study',status='Status',source='Ref')]+rows):
        y = 250-i*6.35
        c.setFont('Helvetica-Bold' if i==0 else 'Helvetica',3.4)
        for x,key in zip([18,54,106,222,253,285,374],['id','stage','title','target_scale','revision','status','source']):
            c.drawString(x,y,row[key])
        c.setStrokeColor('#b9c9cc')
        c.line(18,y-1.7,402,y-1.7)
    c.save()


def register():
    with (ROOT/'schedules/drawings.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len({row['id'] for row in rows})
    return rows


if __name__ == '__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    layouts(OUT/'R137-LT.dxf')
    worksheet(OUT/'V06.pdf')
    preview(OUT/'register.pdf',register())
    print(f'{len(register())} register entries; blank layouts and field sheets in {OUT}')
