import re

import ezdxf

from scripts.sheets import ROOT, layouts, register, worksheet


def test_lt_templates(tmp_path):
    path = tmp_path / 'blank.dxf'
    layouts(path)
    doc = ezdxf.readfile(path)
    for name in ('A3', 'A1'):
        ref, = doc.layout(name).query('INSERT')
        assert ref.get_attrib_text('STATUS') == 'NOT FOR CONSTRUCTION'
        assert ref.get_attrib_text('PAPER') == name
        assert doc.layout(name).dxf.scale_denominator == 1
    assert doc.layers.get('A-DEMO').dxf.linetype == 'DASHED'
    worksheet(tmp_path / 'field.pdf')
    assert (tmp_path / 'field.pdf').read_bytes().startswith(b'%PDF')


def test_register_sources():
    records = '\n'.join((ROOT/'docs'/name).read_text() for name in
                        ('01-brief.md','02-existing.md','decisions.md'))
    refs = set(re.findall(r'^\| ([DRSV]\d+) \|', records, re.M))
    rows = register()
    assert all(r['source'] in refs for r in rows)
    assert {r['stage'] for r in rows} == {'Existing','Budget','Proposed','All'}
    assert all(re.fullmatch(r'A-\d{3}',r['id']) for r in rows)
