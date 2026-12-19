"""Generate the local E03 viewer with the licensed offline renderer in S05."""
import json
from itertools import product
from pathlib import Path

from scripts.character import FINISHES, finish_of


def viewer(out, before, after, entries, details):
    colors = {}
    # Omit a staging table in the new breast and shift the TV clear of the hearth.
    entries = [(g,n,p) for g,n,p in entries if not (n=='Bedside table' and 8 < p[0][2] < 9)]
    for i,(g,name,pts) in enumerate(entries):
        if name in ('TV','TV unit'):
            entries[i] = (g,name,[[x,y,z-.38] for x,y,z in pts])
    for _,name,_ in entries:
        finish = finish_of(name)
        if finish:
            colors[name] = int(FINISHES[finish][1],16)

    def add(name, color, xyz, group='Existing'):
        verts = [[round(x/1000-3.75,5),round(z/1000+.15,5),round(11.5-y/1000,5)] for x,y,z in xyz]
        entries.append([group,name,verts])
        colors[name] = int(color,16)

    def box(name, color, x,y,z,X,Y,Z,group='Existing'):
        add(name,color,product((x,X),(y,Y),(z,Z)),group)

    for key,finish,pts in details:
        add(key,FINISHES[finish][1],pts)
    for group,n,pts in entries.copy():
        if group=='Existing' and n.startswith('Floor '):
            add('Ceiling','FEF9EF',[(x*1000+3750,11500-z*1000,2700+y*1000) for x,y,z in pts])
    # Render-only surface cues. Mortar lines and courses are not measured or scheduled.
    for j in range(33):
        z=81*j
        box('Mortar','D8B9A1',8381,10100,z,8386,16050,z+6)
        for y in range(10130+120*(j%2),16030,240):
            box('Mortar','D8B9A1',8381,y,z+6,8386,y+6,z+81)
    for z in range(100,2700,155):
        spans=[(-100,200),(1200,2200),(4600,5400)] if z<=2100 else [(-100,5400)]
        if z<900: spans=[(-100,200),(1200,5400)]
        for x,X in spans:
            box('Board lap','C9C7BC',x,-114,z,X,-100,z+12)
    for i in range(20):
        dx=3040-i*150
        box('Gable board','E9E5D6',2650-dx,-80,2700+i*105,2650+dx,-50,2802+i*105,'Main house roof + verandah')
    for a in (200,1200,2200,4600):
        box('Trim','F7F5EF',a-22,-155,0 if a<2000 else 875,a+22,-136,2100)
    # Gable bargeboards and decorative panels, inspired by main.jpg.
    for side in (-1,1):
        add('Bargeboard','FAF7EF',[(2650+side*t, y, 4880-t*.705+dz)
            for t,y,dz in product((0,3080),(-116,-78),(-100,25))],'Main house roof + verandah')
    for x in (95,2670,5240):
        for z in (80,1960,2050):
            box('Post moulding','FCF7ED',x-86,-1560,z,x+86,-1400,z+60,'Main house roof + verandah')
    for x in (2450,2850,3650,4050):
        box('Street sash','F4EEE2',x,-74,910,x+26,0,2110)
    box('Street rail','F4EEE2',2200,-80,1770,4600,-10,1820)
    for y in range(10100,18650,460):
        box('Tile joint','968572',5410,y,0,8390,y+5,2)
    for x in range(5500,8380,460):
        box('Tile joint','968572',x,10100,0,x+5,18700,2)
    for x in range(6200,7600,350):
        box('Window bar','EFE4D1',x,18740,910,x+20,18770,2100)
    for x in range(5350,8350,515):
        box('Cabinet face','F7F5F0',x,18128,90,x+505,18149,839)
        box('Pull','57544A',x+170,18100,730,x+335,18128,748)
    for a,b in [(5961,16100),(7778,16760)]:
        for y in range(b,17950,490):
            box('Cabinet face','F7F5F0',a-6,y,85,a+6,y+480,835)
            box('Pull','57544A',a-18,y+160,728,a+18,y+320,744)
    for x in range(150,5200,135):
        box('Floor seam','875434',x,7500,0,x+2,11000,1)
    box('Basin tap','829092',6910,18665,910,6950,18700,1190)
    box('Tap arm','829092',6910,18500,1160,6950,18690,1190)
    box('Shower head','888A84',4960,14010,1900,5140,14100,1940)
    box('Shower rail','888A84',5140,14010,780,5170,14050,2020)
    for x in (6210,6930,7580):
        box('Courtyard frame','EEE8DC',x,9995,0,x+34,10050,2100)
    # Adapt only the generated document, retaining the original bundle and licence.
    before=before.replace('Reno | House studies','Reno 137 | E03 existing house')
    buttons=''.join(f'<button>{n}</button>' for n in ('Cutaway','Street','Bedroom','Living','Dining','Kitchen','Bath'))
    before=before.replace('<button>Existing</button>',buttons).replace('HOUSE STUDIES','E03 / STUDY')
    before=before.replace('</style>', '''nav{flex-wrap:wrap;justify-content:center} header{padding:10px 3vw}
    @media(max-width:800px){header{padding:4px}header div{display:none}button{padding:7px 8px;font-size:12px}footer span{display:none}footer{min-height:38px}}
    </style>''')
    after=after.replace('var vp=', 'var finishes='+json.dumps(colors)+';var vp=')
    after=after.replace('color:vp.find','color:finishes[t]??vp.find')
    after=after.replace('opacity:.24','opacity:.14')
    after=after.replace('Do.add(vi,new Hs(16777215,14538959,1.85))','Do.add(vi,new Hs(16777215,14538959,2.5))')
    head, tail = after.split('function ql()',1)
    controls=Path(__file__).with_suffix('.js').read_text()
    licence=tail[tail.index('})();\n/*! Bundled license information:'):]
    (out/'existing.html').write_text(before+'var Xl='+json.dumps(entries)+';var Io='+head+controls+licence)
