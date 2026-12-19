# obs-report-style

The shared style of the pipeline's HTML reports: one stylesheet, with its fonts embedded, and one small script.
Every tool that writes a report writes these two files next to it and links to them, so all reports look alike, read the same on macOS, Windows and Linux, and open offline.
See the `pipeline` repo for how the components fit together, and its conventions for monitoring reports.

## What a report gets

- **Layout:** an outline of the page in a sidebar on the left, which stays in view; links to other pages above the content. On narrow screens the outline moves above the page.
- **Prose:** Charter at 19px, lines no longer than 70 characters, hyphenated.
- **Tables:**
  - set in a compact sans (Inter), with tabular figures and number columns right-aligned;
  - each table scrolls inside its frame, down and across, with its column names kept in view;
  - a click on a column name sorts the table;
  - a table in `<details>` folds under its summary, and a link to an element inside a folded block opens it.
- **Highlights:** dark text on a light colour, yellow when a page gives no colour of its own.
- **Light only.**

## Page shape

A page needs no class except `sortable` on a table to sort, and `num` on number cells.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Claim inference: run overview</title>
<!-- head(prefix): -->
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="assets/obs-report-1.0.0.css">
<script src="assets/obs-report-1.0.0.js" defer></script>
</head>
<body>
<header><a href="index.html">Run overview</a></header>        <!-- optional: links to other pages -->
<aside><nav><ul>                                               <!-- the outline: the page's h2, and h3 under them -->
  <li><a href="#method">Method</a></li>
  <li><a href="#figures">Figures</a><ul><li><a href="#funnel">Funnel</a></li></ul></li>
</ul></nav></aside>
<main>
  <h1>Claim inference: run overview</h1>
  <p><small>tool and version, run, profile</small></p>
  <h2 id="method">Method</h2>
  <p>…</p>
  <h2 id="figures">Figures</h2>
  <h3 id="funnel">Funnel</h3>
  <details open><summary>Table: 427 rows</summary>
    <figure><table class="sortable">
      <thead><tr><th>Actor</th><th class="num">Claims</th></tr></thead>
      <tbody><tr><td>…</td><td class="num">12</td></tr></tbody>
    </table></figure>
  </details>
</main>
</body>
</html>
```

- `lang="en"` on `<html>`: hyphenation needs it.
- The title and the line under it go in `<main>`, not in `<header>`.
- Every `h2` and `h3` has an `id`, and the outline links to them.
- Every table is in a `<figure>`, which scrolls it.
- A table to sort has a `<thead>` and a `<tbody>`, and class `sortable`. A cell whose shown value doesn't sort right (`2,524`, `12 %`) gives its key in `data-sort`. A column not to sort has class `no-sort`.
- `<details open>` folds a long table or block, with its size in the summary.
- `<article>` sets a block apart in a box, such as a step's method.
- A page may add its own rules in a `<style>`, for what only it shows (an actor's colour, a bar in a histogram), but no layout or type.

## Use in a tool

Add the dependency, pinned to a tag:

```toml
dependencies = ["obs-report-style @ git+https://github.com/echo-observatory/obs-report-style@v1.0.0"]
```

Write the assets once per run, into an `assets/` folder next to the report, and put `head()` in each page, with the prefix that leads from the page to that folder:

```python
import obs_report_style as style

style.write_assets(report_dir / "assets")             # assets/obs-report-1.0.0.css and .js
page_head = style.head("assets/")                     # a page in report_dir
subpage_head = style.head("../assets/")               # a page in report_dir/claims.report/
```

A tool run on its own then writes a folder that stands alone: its pages and `assets/`.
In a bundle, the assembler copies each tool's report folder as it is, so the reports in `reports/` share `reports/assets/`, and Karaage's pages in `monitoring/` bring `monitoring/assets/`.
The version is in the file names, so tools pinned to different versions can share a folder without overwriting each other's files.

## The same on macOS, Windows and Linux

- **The fonts are embedded** in the stylesheet, so no page depends on the fonts a computer has. They are embedded as data, not linked as files, because Firefox refuses fonts linked from another folder of a page opened from disk.
- **Charter's vertical metrics were fixed.** The webfont's three sets of vertical metrics disagreed (two had the descender's sign wrong), and macOS, Windows and Linux each read a different set. `scripts/fix_charter_metrics.py` made all three 980 up and 236 down, with no line gap. A line box is now 1.216em everywhere, and the line spacing, 1.52, is derived from it: the highlight (1.216em), its padding (2 × 0.05em), and the gap between highlights (0.2em), which is also the gap between two highlights side by side.
- **What still depends on the computer:** code, in the system's monospace font; characters the fonts lack (≤, →, €), drawn from a system font; and the slight extra gap a highlight gets when it follows another with words between them (`mark + mark` can't tell).
- **The Render workflow** renders the demo on Linux, Windows and macOS, in Chromium, Firefox and WebKit. It checks that the fonts load, that a highlight is 1.216em tall (to within 2px: browsers round line boxes to whole pixels, and Firefox on macOS rounds the ascent and the descent apart, which makes a line one pixel taller there), and that a link opens a folded table, and keeps screenshots as an artifact.

## Setup and tests

```sh
uv sync
uv run pytest
uv run python scripts/demo.py demo                    # a demo report, with invented content: open demo/index.html
uv run --with playwright python scripts/render.py demo shots chrome   # the render checks, in the installed Chrome
```

## Versions

Semantic versioning: PATCH for a fix that changes no page's look on purpose, MINOR for a change of look that needs no change to pages, MAJOR for a change to the page shape.

## Licences

- Report Serif is Bitstream Charter, from [Matthew Butterick's package](https://practicaltypography.com/charter.html), with its metrics fixed; its licence (`src/obs_report_style/fonts/charter-license.txt`) allows any use, with its notice kept on copies.
- Report Sans is [Inter](https://github.com/rsms/inter), Latin subsets from Fontsource 5.3.2, under the SIL Open Font License 1.1 (`src/obs_report_style/fonts/inter-license.txt`).
- The sorter is [sortable](https://github.com/tofsjonas/sortable) 4.1.7, released into the public domain (The Unlicense).

The stylesheet carries the font licences in its comments, so every copy in a bundle has them.
