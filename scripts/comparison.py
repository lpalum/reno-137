"""Build the comparison from the public E03 snapshot and the two S05 concepts."""
import ast
import json
from pathlib import Path


def comparison(root: Path, dest: Path):
    source = (root/'visualization/viewer/Reno.html').read_text()
    current = (root/'web/e03/model.html').read_text()
    prefix, remainder = current.split('var Xl=', 1)
    existing, renderer = remainder.split(';var Io=', 1)
    studies = ast.literal_eval(source.split('var Xl=',1)[1].split(';var Io=',1)[0])
    groups = {'Option A', 'Option B', 'Option A rear roofs', 'Option B rear roofs'}
    options = [item for item in studies if item[0] in groups]
    if {item[0] for item in options} != groups:
        raise ValueError('Missing original option geometry')
    # Never reintroduce the superseded Existing scene from the original export.
    baseline = [item for item in json.loads(existing) if item[1] != 'Ceiling']
    if {item[0] for item in baseline} != {'Existing','Existing rear roofs','Main house roof + verandah','Site','Fences'}:
        raise ValueError('Review E03 comparison groups')
    prefix = prefix.replace('E03 existing house','Compare designs').replace('E03 / STUDY','CONCEPT STUDIES')
    prefix = prefix.replace('../index.html','index.html').replace('index.html#views','index.html#designs')
    prefix = prefix.split('<nav>',1)[0] + '''<nav aria-label="Design">
<button data-design="existing">Existing</button><button data-design="option-a">Option A</button>
<button data-design="option-b">Option B</button></nav>''' + prefix.split('</nav>',1)[1]
    prefix = prefix.replace('>Passage</button>', '>Rear</button>').replace('Living and dining connection','Focus on the rear wing')
    prefix = prefix.replace('<span>Drag to rotate · Scroll or pinch to zoom · Right-drag to pan</span>',
                            '<button id="share">Copy design link</button>')
    prefix = prefix.replace('</style>', '''footer{gap:6px}#share{border:1px solid #a4b8ae}
@media(max-width:800px){footer{min-height:86px}footer p{width:100%;font-size:13px}}
</style>''')
    # Keep the offline Three.js renderer, licence and shared E03 material palette.
    start, rest = renderer.split('Uo=()=>yi.render(Do,Ye);',1)
    _, licence = rest.split('/*! Bundled license information:',1)
    licence = licence.split('</script>',1)[0]
    controls = (root/'web/compare.js').read_text()
    data = json.dumps(baseline + options, separators=(',',':')).replace('<','\\u003c')
    html = (prefix + 'var Xl=' + data + ';var Io=' + start + 'Uo=()=>yi.render(Do,Ye);\n' + controls
            + '\n})();\n/*! Bundled license information:' + licence + '</script></html>')
    (dest/'compare.html').write_text(html)
