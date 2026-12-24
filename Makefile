.PHONY: setup demo test check check-bonsai existing perspectives pages refresh-pages preview-pages

BLENDER ?= /Applications/Blender.app/Contents/MacOS/Blender

setup:
	uv sync --locked
	mkdir -p data reference/surveys reference/photos reference/services \
		bim/existing bim/concepts bim/proposed bim/components cad/freecad cad/dxf cad/details \
		drawings/existing drawings/demolition drawings/proposed drawings/elevations drawings/sections drawings/details \
		visualization/blender visualization/renders visualization/glb visualization/viewer \
		schedules reviews/coordination reviews/approvals issues

.PHONY: sheets ex01
ex01:
	uv run --locked python -m scripts.reconstruct

sheets:
	uv run --locked python scripts/sheets.py

demo:
	uv run --locked python scripts/demo.py

existing:
	uv run --locked python -m scripts.existing

perspectives: existing
	uv run --locked --with playwright==1.66.1 python scripts/view_studies.py

test:
	uv run --locked python -m pytest -q

check: setup demo test

pages:
	python3 scripts/pages.py

refresh-pages: perspectives
	uv run --locked --with pymupdf==2.3 python scripts/pages.py --refresh

preview-pages: pages
	python3 -m http.server 8137 --bind 127.0.0.1 --directory build/pages

check-bonsai: demo
	"$(BLENDER)" --background --python-exit-code 1 --python scripts/check_bonsai.py
