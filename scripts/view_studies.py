"""Optional visual review. Use local Chrome; do not load services or remote assets."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas


def render(folder):
    views = folder / 'views'
    views.mkdir(exist_ok=True)
    errors = []
    with sync_playwright() as engine:
        browser = engine.chromium.launch(channel='chrome', headless=True)
        page = browser.new_page(viewport={'width': 1500, 'height': 1040})
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda msg: errors.append(msg.text[:200]) if msg.type == 'error' else None)
        page.goto((folder / 'existing.html').resolve().as_uri())
        page.add_style_tag(content='aside{opacity:0}')
        for name in ('Cutaway','Street','Bedroom','Living','Dining','Kitchen','Bath','Plan'):
            page.get_by_role('button', name=name,exact=True).click(timeout=5000)
            page.wait_for_timeout(250)
            if name not in page.locator('#desc').inner_text():
                raise RuntimeError((name, errors))
            page.locator('canvas').screenshot(path=views/(name+'.jpg'),type='jpeg',quality=94,timeout=12000)
        browser.close()
    if errors:
        raise RuntimeError(errors)
    c=Canvas(str(folder/'perspectives.pdf'),pagesize=landscape(A3))
    c.setTitle('Reno 137 | E03 view studies')
    for i,names in enumerate([('Street','Cutaway','Living','Bedroom'),('Dining','Kitchen','Bath','Plan')]):
        c.setFillColorRGB(.09,.20,.26); c.setFont('Helvetica-Bold',21)
        c.drawString(16*mm,278*mm,'RENO 137    /    E03     +     '+('House and original rooms' if not i else 'Rear wing and plan'))
        for j,name in enumerate(names):
            x,y=16+j%2*197,159-j//2*132
            c.drawImage(str(views/(name+'.jpg')),x*mm,y*mm,190*mm,110*mm,preserveAspectRatio=True)
            c.setFont('Helvetica-Bold',12); c.drawString(x*mm,(y-6)*mm,name)
        c.setFont('Helvetica',10);c.drawString(16*mm,9*mm,'EXISTING HOUSE   /   Interpretive views only. Furnishings, trim, surfaces and heights unverified. Not for construction.')
        c.showPage()
    c.save()


if __name__ == '__main__':
    render(Path('build/existing'))
