# Carcará — improvements to be done

Backlog of known structural improvements, deferred on purpose. Each entry says what, where, why
it waits, and when to pick it up. Remove an entry when it ships (cite the commit).

Source: pattern review of 2026-12-09 (Facade, Adapter, Decorator, Humble Object). Items 1–4 of
that review (single `translate_expr` for the false-origin shift, single `connect`, single quoting
helper, shared dataviz axis helpers) shipped in `77c4eeb`.

## 1. Shared Grasshopper input helpers

- **What:** `_unwrap`, `_in_item`, `_in_list`, `_in_tree` are copied verbatim into all 32
  `build/components/*/code.py`.
- **Fix:** move them to one Rhino-side module (e.g. `crc_modules/rhino/gh_inputs.py`, taking
  `ghenv.Component` as an argument) and import it.
- **Why it waits:** touches all 32 bundles, so 32 `componentVersion` bumps and a full `.ghuser`
  rebuild, for no change in behaviour.
- **When:** next release that rebuilds every component anyway (e.g. a `0.6` release line).

## 2. Humble Object for the chart and SVG components

- **What:** the SDK-mode components keep 160–340 lines in `code.py` (`CRC_ScatterPlot` 339,
  `CRC_Heatmap` 296, `CRC_LinePlot` 249, `CRC_TextToSVG` 214, `CRC_Histogram` 210,
  `CRC_ColorCalculator` 207, `CRC_NurbsToSVG` 188, `CRC_PolylineToSVG` 183). Most of it reshapes
  DataTree inputs into lists and matrices before calling `crc_modules.viz.*` / `svg.export`.
- **Fix:** move the input normalisation (DataTree to nested lists, defaults, validation) into
  pure functions in `crc_modules/viz/` and `crc_modules/svg/`, with tests; leave `code.py` with
  coercion, the library call, `PreviewPayload` and output assignment.
- **Why it waits:** medium effort per component, needs Rhino to verify previews.
- **When:** the next time each component changes for another reason; do one at a time.

## 3. Installer repository owner

- **What:** `build/installer/install_carcara.py:42` sets `GITHUB_REPO` to the old owner
  (`eugeniomoreira-iaud`). GitHub redirects today; a redirect can break if the old name is reused.
  The README legacy section carries the same old URL.
- **Fix:** point to `lina-ufc/carcara`, rebuild the installer `.gh`.
- **When:** before the next public release.

## 4. Builder seam for SVG assembly

- **What:** each SVG exporter returns a fragment; `svg/save.py` (`save_svg`) assembles the
  document. The contract between them (fragment shape, canvas size, ordering) is implicit.
- **Fix:** document the fragment contract in `svg/export.py` and test one end-to-end assembly.
- **When:** when a new exporter is added.
