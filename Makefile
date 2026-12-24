.PHONY: setup demo test check check-bonsai existing perspectives pages refresh-pages preview-pages

BLENDER ?= /Applications/Blender.app/Contents/MacOS/Blender

setup:
	uv sync --locked
	mkdir -p data reference/surveys reference/photos reference/services \
		bim/existing bim/concepts bim/proposed bim/components cad/freecad cad/dxf cad/details \
		drawings/existing drawings/demolition drawings/proposed drawings/elevations drawings/sections drawings/details \
		visualization/blender visualization/renders visualization/glb visualization/viewer \
		schedules reviews/coordination reviews/approvals issues

.PHONY: sheets ex01 layouts viewer-tools refresh-comparison lt
lt: sheets
	uv run --locked python -m scripts.cad_exchange
	uv run --locked python scripts/stage_review.py reference/cad/S06.dxf

viewer-tools:
	mkdir -p build/layouts
	npm install --prefix build/layouts --no-fund --no-audit --ignore-scripts --save-exact three@0.160.0 esbuild@0.28.2

layouts: viewer-tools
	uv run --locked python -m scripts.layout_review

# Bundle only the schematic solids. Never copy the private HTML or DXF to web/.
refresh-comparison: viewer-tools
	NODE_PATH="$(CURDIR)/build/layouts/node_modules" build/layouts/node_modules/.bin/esbuild scripts/layout_review.js \
		--bundle --minify --define:PUBLIC_REVIEW=true --outfile=web/layout-view.js \
		--banner:js="$$(python3 -c 'from pathlib import Path; print("/*", Path("build/layouts/node_modules/three/LICENSE").read_text(), "*/")')"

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

.PHONY: library
library:
	python3 scripts/library.py

pages:
	python3 scripts/pages.py

refresh-pages: perspectives
	uv run --locked --with pymupdf==2.3 python scripts/pages.py --refresh

preview-pages:
	python3 scripts/pages.py --preview
	python3 -m http.server 8137 --bind 127.0.0.1 --directory build/preview

check-bonsai: demo
	"$(BLENDER)" --background --python-exit-code 1 --python scripts/check_bonsai.py
