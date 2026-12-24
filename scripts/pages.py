"""Assemble only the reviewed snapshot. Refresh is explicit and local, never in CI."""
import argparse
from pathlib import Path
from shutil import copyfile, rmtree
from tempfile import TemporaryDirectory

if __package__:
    from . import library
else:
    import library


ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / 'web'
SOURCE = ROOT / 'build/existing'
OUTPUT = ROOT / 'build/pages'
VIEWS = ('Street','Cutaway','Bedroom','Living','Dining','Kitchen','Bath','Plan')
SHEETS = {1:'Ground floor', 2:'Site and roof', 3:'Exterior', 6:'Sections', 7:'Character'}
ASSETS = ['drawings.pdf','perspectives.pdf','model.html'] + [v.lower()+'.jpg' for v in VIEWS] + [
    f'sheet-{n:02}.{ext}' for n in SHEETS for ext in ('pdf','png')]


def refresh(dest):
    import pymupdf as pdf
    from PIL import Image
    for view in VIEWS:
        with Image.open(SOURCE / 'views' / (view+'.jpg')) as image:
            image.convert('RGB').save(dest / (view.lower()+'.jpg'), quality=94, optimize=True)
    with pdf.open(SOURCE / 'existing.pdf') as source, pdf.open() as review:
        if len(source)!=7:
            raise ValueError('Recheck the reviewed E03 sheet selection')
        for n, title in SHEETS.items():
            page=source[n-1]
            text=page.get_text()
            if title not in text or 'E03' not in text or page.get_images():
                raise ValueError(f'Unexpected sheet {n}: inspect before sharing')
            stem=dest / f'sheet-{n:02}'
            page.get_pixmap(matrix=pdf.Matrix(.65,.65)).save(str(stem.with_suffix('.png')))
            with pdf.open() as single:
                single.insert_pdf(source, from_page=n-1, to_page=n-1, links=False, annots=False)
                single.save(str(stem.with_suffix('.pdf')), garbage=4, deflate=True)
                review.insert_pdf(single)
        review.save(str(dest/'drawings.pdf'), garbage=4, deflate=True)
    with pdf.open(SOURCE/'perspectives.pdf') as source:
        if len(source)!=2 or any('E03' not in p.get_text() for p in source):
            raise ValueError('Check the perspective set revision')
        source.set_metadata({})
        source.save(str(dest/'perspectives.pdf'), garbage=4, deflate=True)
    model=(SOURCE/'existing.html').read_text()
    if 'E03 / STUDY' not in model or '<button>Option A' in model or 'pose(\'Cutaway\')' not in model:
        raise ValueError('Expected the existing-only E03 viewer')
    model=model.replace('<title>','<link rel="icon" href="data:,"><meta name="robots" content="noindex,nofollow"><title>',1)
    model=model.replace('<strong>Reno</strong>','<a style="color:inherit;text-decoration:none" href="../index.html"><strong>← Reno</strong></a>',1)
    model=model.replace('<aside>','<aside><a href="../index.html#views" style="padding:5px;color:inherit;font-size:13px">Site</a>',1)
    model=model.replace('</html>', '''<script>
function openPose(){const key=location.hash.slice(1).toLowerCase();
const poseButton=[...document.querySelectorAll('nav button, aside button')].find(b=>b.textContent.toLowerCase()===key);
if(poseButton)poseButton.click();}
openPose();window.addEventListener('hashchange',openPose);
</script></html>''',1)
    (dest/'model.html').write_text(model)


def assemble():
    if (WEB/'project-data.js').read_text() != library.portal():
        raise ValueError('Drawing register or selections changed. Review and run make library.')
    paths = ['index.html','project.html','project.css','project.js','project-data.js','costs.html','compare.html','layout-view.js','layout-preview.png','guide.html','guide.js','workflow.html','site.css','site.js'] + ['e03/'+asset for asset in ASSETS]
    for path in paths:
        src=WEB/path
        if not src.is_file() or not src.stat().st_size or src.resolve()!=src:
            raise ValueError(f'Missing or unsafe file: {path}')
    # The private viewer has the same filename, but contains raw CAD paths and exports.
    comparison_html = (WEB/'compare.html').read_text()
    bundle = (WEB/'layout-view.js').read_text()
    if 'layout-view.js' not in comparison_html or any(
        marker in comparison_html or marker in bundle
        for marker in ('id="geometry"', 'data-download', 'A-WALLS EXISTING', 'A-WALLS PROPOSED', '-cutaway.glb')
    ):
        raise ValueError('Check comparison snapshot: only the schematic viewer belongs in Pages')
    if OUTPUT.exists():
        rmtree(OUTPUT)
    (OUTPUT/'e03').mkdir(parents=True)
    for path in paths:
        copyfile(WEB/path,OUTPUT/path)
    print(f'Assembled {len(paths)} files in build/pages')


def preview_library():
    # Separate preview root: the Pages artifact must never include the working files.
    from shutil import copytree
    preview = ROOT/'build/preview'
    if preview.exists():
        rmtree(preview)
    copytree(OUTPUT,preview)
    page=preview/'project.html'
    page.write_text(page.read_text().replace('<body>', '<body data-files="files/">',1))
    for name in library.FILES:
        dest=preview/'files'/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(library.contents(name))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--refresh',action='store_true',help='Replace E03 publication candidates from local exports')
    parser.add_argument('--preview',action='store_true',help='Prepare loopback-only library preview')
    args=parser.parse_args()
    if args.refresh:
        with TemporaryDirectory() as tmp:
            refresh(Path(tmp))
            (WEB/'e03').mkdir(exist_ok=True)
            for asset in ASSETS:
                copyfile(Path(tmp)/asset, WEB/'e03'/asset)
    assemble()
    if args.preview:
        preview_library()
