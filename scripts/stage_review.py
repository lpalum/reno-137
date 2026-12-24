"""Local S06 review only. Compare paths, not construction elements or quantities."""
from pathlib import Path
import sys

import ezdxf
from ezdxf import disassemble, path
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas


def stages(doc):
    if doc.units != 4:
        raise ValueError('Expected S06 in mm')
    space = doc.modelspace()
    # The five outer outlines separate the groups; they do not establish boundaries.
    boxes = []
    curves = []
    for e in disassemble.recursive_decompose(space):
        if e.dxftype() in ('REGION','TEXT'):
            continue
        points = list(path.make_path(e).flattening(2))
        if not points:
            continue
        xs, ys = zip(*[(p.x,p.y) for p in points])
        if max(ys)-min(ys) > 20000 and e.dxf.layer == 'A-WINDOWS':
            boxes.append((min(xs),max(xs)))
        else:
            curves.append(points)
    labels = sorted((e.dxf.insert.x,e.dxf.text.strip().lower()) for e in space.query('TEXT'))
    if len(boxes)!=5 or [name for _,name in labels] != ['existing','demo - budget','demo','budget','proposed']:
        raise ValueError('Recheck the grouping of this DWG revision')
    result = []
    for left,right in sorted(boxes)[-2:]:
        group = set()
        for points in curves:
            if not left <= points[0].x <= right:
                continue
            poly = tuple((round(p.x-left,1),round(p.y,1)) for p in points)
            group.add(min(poly,poly[::-1]))
        result.append(group)
    a,b = result
    # Both ends of front wall and a non-collinear partition endpoint must match.
    common = {xy for poly in a & b for xy in poly}
    if not {(1107.0,372.6),(6577.5,372.6),(2784.5,2801.6)} <= common:
        raise ValueError('Check registration on unchanged front walls')
    return a,b


def draw(src):
    a,b = stages(ezdxf.readfile(src))
    out = Path('build/sheets/stage-review.pdf')
    out.parent.mkdir(exist_ok=True,parents=True)
    c = Canvas(str(out),pagesize=(420*mm,297*mm))
    c.setTitle('137 | Stage transition review')
    c.scale(mm,mm)
    def label(x,y,s,size=3.3,ink='#173449'):
        c.setFont('Helvetica-Bold' if size>4 else 'Helvetica',size)
        c.setFillColor(ink)
        c.drawString(x,y,s)
    label(12,279,'137    /    Budget to Proposed',7)
    label(302,279,'DESIGN REVIEW    /    NTS    /    NOT FOR CONSTRUCTION')
    label(12,267,'S06     /     Rear rooms only. Path matches are grey. Split or redrawn lines can appear changed even where walls stay in place.')
    red,blue = '#b64723','#005aa5'
    for i,(name,groups) in enumerate([('01    Budget',[(a-b,red)]),('02    Overlay',[(a-b,red),(b-a,blue)]),('03    Proposed',[(b-a,blue)])]):
        x = 12+i*134
        label(x,250,name,5)
        c.saveState()
        clip=c.beginPath();clip.rect(x,63,126,178);c.clipPath(clip,stroke=0)
        for group,ink in [(a&b,'#75818b')]+groups:
            c.setStrokeColor(ink);c.setLineWidth(.25 if group==a&b else .42)
            for poly in sorted(group):
                q=c.beginPath()
                for j,(u,v) in enumerate(poly):
                    (q.moveTo if j==0 else q.lineTo)(x+(u-650)/76,63+(v-7400)/76)
                c.drawPath(q)
        c.restoreState()
    label(12,51,'Budget-only paths',4,red);label(69,51,'Proposed-only paths',4,blue)
    label(12,39,'Check bathroom fixture moves, hall partitions and kitchen joinery. Confirm wet-area services before committing to Stage 1 finishes.')
    label(12,28,'Translation only; checked against three common front points. REGION objects omitted. Verify all blocks and scope in AutoCAD LT.')
    label(12,17,'Not a demolition plan. No survey, structural or services verification. Do not scale.')
    c.save()


if __name__ == '__main__':
    draw(sys.argv[1])
