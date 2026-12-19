.PHONY: setup demo test check check-bonsai

BLENDER ?= /Applications/Blender.app/Contents/MacOS/Blender

setup:
	uv sync --locked
	mkdir -p data reference/surveys reference/photos reference/services \
		bim/existing bim/concepts bim/proposed bim/components cad/freecad cad/dxf cad/details \
		drawings/existing drawings/demolition drawings/proposed drawings/elevations drawings/sections drawings/details \
		visualization/blender visualization/renders visualization/glb visualization/viewer \
		schedules reviews/coordination reviews/approvals issues

demo:
	uv run --locked python scripts/demo.py

test:
	uv run --locked python -m pytest -q

check: setup demo test

check-bonsai: demo
	"$(BLENDER)" --background --python-exit-code 1 --python scripts/check_bonsai.py
