# Companion website · GitHub Pages

The site is a review copy, not a construction issue or the master project record. Its planned address is `https://lpalum.github.io/reno-137/`. Links use relative paths for GitHub project hosting. No third-party viewer or tracking service is required.

## Preview and review

1. Run `make preview-pages` from the repository root (Python 3 only). Open `http://127.0.0.1:8137/`. Stop with Ctrl+C. Never serve the repository root.
2. Check the interactive model with the roof on and off, each preset, both PDFs and the individual sheet links. Copy a room link into another tab. Local links only work on this machine; use links copied from the deployed site for sharing.
3. Review every file in `build/pages/`. `scripts/pages.py` copies an explicit list from `web/`, not the repository or the full `build/` tree. The selected E03 sheets are 01, 02, 03, 06 and 07. Original numbering is retained. The photo record and measurement worksheet are omitted.

**Privacy:** A public Pages site is not access controlled. Drawings and interactive geometry can be downloaded. The HTML requests no indexing but that is not a privacy measure. Excluding files from the website does not hide items already in the public Git repository or its history. Keep private materials outside both. Obtain owner approval before publication.

## Project desk

`project.html` includes a filterable 28-sheet register, AutoCAD exchange files, models, outstanding selections and stage decisions. `make library` builds the LT ZIP, checksums and `web/project-data.js` from explicitly listed copies and schedules. Verify changes before promotion; generated candidates in `build/` never become review files automatically. The native DWG and full metadata-bearing conversion stay private.

`make preview-pages` serves the separate `build/preview` folder on loopback with copies of the allowlisted library for testing downloads before push. `make pages` and CI assemble `build/pages` without the library. Project desk downloads on Pages point at the repository’s public `main` branch, not a frozen issue. Once pushed, anyone can obtain the listed DXFs, redacted sketches and models, even before a Pages deployment. Review this exposure separately from the viewer. Test stage and file filters, search, reset, ZIP and A-120 download before release.

## Comparing costs

`web/costs.html` describes staged pricing. Do not publish private estimates. The old calculator, comparison scripts and option images are historical and excluded from assembly.

## Current design

`index.html#comparison` embeds `compare.html`. The camera is shared across Existing and final Proposed; Budget is not modelled. Test `compare.html#existing/plan`, `compare.html#proposed/rear` and `compare.html#compare/suite`. Old `#option-a` and `#option-b` links show a retirement notice and the current pair, not the former alternatives. The furnished tour and drawings remain existing-only E03.

`make refresh-comparison` uses Node/npm and Python 3 to rebuild `web/layout-view.js` from `scripts/layout_review.js` without reading the private DWG/DXF. The schematic geometry is still downloadable. Check the embedded and standalone views, labels, mobile layout and no-WebGL fallback. After geometry changes recapture the standalone viewer’s `main` element at 1440 × 920 browser size as `web/layout-preview.png`. Never substitute `build/layouts/compare.html`: it contains raw CAD paths and GLB export controls. The Pages snapshot must not contain these, EX01 files or private source identifiers.

## First deployment

1. After approval, commit the site, its release snapshot, scripts and workflow to `main` and push. Review other uncommitted work independently; do not stage the whole working tree.
2. In [Settings → Pages](https://github.com/lpalum/reno-137/settings/pages), set **Source** to **GitHub Actions**. Do not select the repository root or `docs/`.
3. Under [Actions → Publish design website](https://github.com/lpalum/reno-137/actions/workflows/pages.yml), choose **Run workflow** on `main`. The workflow assembles only the approved snapshot and deploys it through the `github-pages` environment. A regular push does not publish.
4. Open the URL reported by the deployment. Test `?view=kitchen#views` and `e03/model.html#living`, a sheet download and mobile navigation. Share the live URL only after review.

## Updating the design

- Edit `web/index.html`, `web/site.css` and `web/site.js` for presentation. `web/guide.html` and `web/guide.js` present six examples. Test the six copy buttons, kitchen calculator (1,300 mm with the example door open, 1,900 mm closed), reset and stage links. These are browser-only interactions, not a live agent or verified site measurements. It uses public examples only; never copy the private orientation guide or interview into the site. Keep `web/workflow.html` in sync with the repository paths, tools and release process. Use `make pages` to assemble without regenerating design files.
- To replace E03 publication candidates, run `make refresh-pages` with uv and Google Chrome installed. This rebuilds the existing study and perspectives, then filters the exports into `web/e03/`. Review the result before committing: the snapshot becomes public in the repository **as soon as it is pushed**. The Pages deployment does not run CAD generators or publish unreviewed local files.
- For a later revision, use a new revision directory and update the sheet allowlist, links, labels and checks together. Avoid changing previously shared revision content without notice. Keep private transmittal records for formal issues.
- To restore a prior site, revert the relevant site changes on `main` and run the deployment again. To take the website down use **Settings → Pages → Unpublish site**. This does not remove public Git history.
