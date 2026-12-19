"""Write a demo report into demo/ (invented content): python scripts/demo.py [folder]."""

import random
import sys
from html import escape
from pathlib import Path

import obs_report_style as style

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "demo")
rng = random.Random(1998)

NAMES = ["Anna Berg", "Jonas Holm", "Ærø Kommune", "Søren Østergård", "Łucja Kowalska", "The Harbour Board",
         "Mette Lund", "Nordic Grain Cooperative", "Peter Ahl", "Ida Kjær", "The Ministry of Transport"]
KINDS = ["person", "organisation"]
VERBS = ["warns that", "argues that", "says that", "insists that", "regrets that"]
TOPICS = ["the new ferry timetable leaves the island without an evening crossing",
          "the harbour fees will rise for small fishing boats",
          "rail freight is cheaper than trucks over long distances",
          "the cooperative cannot store this year's harvest",
          "the bridge repairs should wait until the summer is over"]


def page(title: str, prefix: str, links: str, outline: list[tuple[str, str, list[tuple[str, str]]]], body: str) -> str:
    nav = "".join(
        f'<li><a href="#{i}">{escape(t)}</a>'
        + (("<ul>" + "".join(f'<li><a href="#{si}">{escape(st)}</a></li>' for st, si in subs) + "</ul>") if subs else "")
        + "</li>"
        for t, i, subs in outline
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{escape(title)}</title>
{style.head(prefix)}
<style>.seg0 {{ background: #eeeeee; }} .seg1 {{ background: #d4e0ef; }} .actor01 {{ background: #ffd6a5; }} .actor02 {{ background: #caffbf; }}</style>
</head>
<body>
<header>{links}</header>
<aside><nav><ul>{nav}</ul></nav></aside>
<main>
{body}
</main>
</body>
</html>
"""


def table(head: list[str], rows: list[list], num: set[int], fold: bool = False) -> str:
    th = "".join(f'<th class="num">{h}</th>' if i in num else f"<th>{h}</th>" for i, h in enumerate(head))
    trs = "".join(
        "<tr>" + "".join(f'<td class="num">{c}</td>' if i in num else f"<td>{c}</td>" for i, c in enumerate(r)) + "</tr>"
        for r in rows
    )
    html = f'<figure><table class="sortable"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></figure>'
    return f"<details open><summary>Table: {len(rows)} rows</summary>{html}</details>" if fold else html


segments = [
    ("seg0", "The ferry company announced on Monday that the last crossing will leave at six. "),
    ("seg1", "“This leaves us cut off every evening,” "),
    ("seg0", "says Anna Berg, who chairs the island's council. "),
    ("seg1", "She warns that young families will move to the mainland "),
    ("seg0", "if nothing changes before the summer, "),
    ("seg1", "and that the school may have to close within five years. "),
    ("seg0", "The company says the evening crossings have run at a loss since the new bridge opened, "),
    ("seg1", "and that it cannot keep them without support from the region."),
]
marked = "".join(f'<mark class="{c}">{escape(t)}</mark>' for c, t in segments)

actors = []
for n, name in enumerate(NAMES * 28, start=1):
    actors.append([f'<a href="#actor-{n}" id="actor-{n}">actor-{n}</a>', escape(name), rng.choice(KINDS),
                   rng.randint(1, 12), rng.randint(1, 30), f"{rng.random():.3f}", f'<span data-sort="{rng.randint(1000, 99999)}">{rng.randint(1000, 99999):,}</span>'])
claims = [[f"claim-{n}", escape(rng.choice(NAMES)), f"{escape(rng.choice(NAMES))} {rng.choice(VERBS)} {rng.choice(TOPICS)}, "
           f"and {rng.choice(VERBS).split()[0]} it again a week later in a longer interview.", rng.choice(["kept", "rejected"]),
           f"{rng.random():.2f}", "explicit" if rng.random() > 0.3 else "unarticulable", f"2020-0{rng.randint(1, 9)}-1{rng.randint(0, 9)}",
           "a reason long enough to wrap: the summary repeats eight words in a row from the excerpt"] for n in range(1, 41)]

body = f"""<h1>Demo report</h1>
<p><small>obs-report-style {style.VERSION} — invented content — every element a report uses</small></p>
<p>Thirty-one documents, 120 statements and 52 claims. This line is the run's summary: it says what the step did, in one or two sentences, before the method.</p>
<h2 id="method">Method</h2>
<p><b>1. Segments.</b> The text is split into segments small enough to give each to one actor. A segment that mixes a speaker's words with other text can't be attributed right, so the split errs on the side of more segments. The measure of length is the character, and a <code>max_chars</code> of 400 keeps prompts short.</p>
<p><b>2. Attribution.</b> Each segment is given to an actor, or to none. <i>An actor</i> is a person or an organisation that the text names; a description alone (<i>the chairman</i>) is kept but never matched across documents.</p>
<ul><li><b>Layer 0</b> finds headings merged into the body text.</li><li><b>Layer 1</b> splits at colons that introduce a quotation (<i>X said: “…”</i>).</li><li><b>Layer 2</b> splits at clause boundaries — but only under the sentence root — so that ≤ 2 % of the segments change actor mid-way.</li></ul>
<details><summary>Settings</summary><figure><table><tbody><tr><th>model</th><td><code>qwen3.6-35b-a3b</code></td></tr><tr><th>max_chars</th><td class="num">400</td></tr><tr><th>window_days</th><td class="num">30</td></tr></tbody></table></figure></details>
<article><h3>A boxed method</h3><p>Some reports put a step's method in a box, to set it apart from what the step found. The box keeps the line length of the prose around it.</p></article>
<h2 id="text">Text</h2>
<p>Highlights are dark text on a light colour. Two highlights are as far apart across as down, so that each line reads as a row of segments.</p>
<p>{marked}</p>
<p>A single <mark>highlighted term</mark> in a sentence, as the filter marks a query's mentions, and the same with an actor's colour: <mark class="actor01">Anna Berg</mark> and <mark class="actor02">the ferry company</mark>.</p>
<blockquote>A quotation, set apart from the prose. “We were never asked,” the islanders say.</blockquote>
<h2 id="figures">Figures</h2>
<h3 id="funnel">Funnel</h3>
<figure><table><tbody><tr><th>documents</th><td class="num">31</td></tr><tr><th>statements</th><td class="num">120</td></tr><tr><th>claims</th><td class="num">52</td></tr><tr><th>statements per claim</th><td class="num">2.308</td></tr></tbody></table></figure>
<h3 id="quantiles">Quantiles</h3>
{table(["min", "10%", "50%", "90%", "max"], [["0.0000", "0.0213", "0.1667", "0.4000", "1.0000"]], {0, 1, 2, 3, 4})}
<h2 id="actors">Actors</h2>
<p>A long table: it folds under its summary, scrolls inside its frame, keeps its column names in view, and sorts on a click on a column name. Æ, Ø, Å and Ł are in the fonts.</p>
{table(["Actor", "Name", "Kind", "Documents", "Statements", "Share", "Characters"], actors, {3, 4, 5, 6}, fold=True)}
<h2 id="claims">Claims</h2>
<p>A wide table: text columns wrap no narrower than 22 characters, and the table scrolls across when it is wider than the page.</p>
{table(["Claim", "Actor", "Text", "Outcome", "Distance", "Articulation", "Date", "Reason"], claims, {4}, fold=True)}
<h2 id="code">Code and lists</h2>
<pre><code>uv run karaage run articles.jsonl --report reports/
# 31 documents: 31 ok, 0 failed</code></pre>
<dl><dt>kept</dt><dd>The claim passed every check and is in the bundle.</dd><dt>rejected</dt><dd>The claim stayed too close to its source, and is left out.</dd></dl>
<p>Links: <a href="sub/actor-7.html">a subpage</a>, two folders down from its assets, and <a href="#actor-300">a row in the folded table</a>.</p>
"""
outline = [("Method", "method", []), ("Text", "text", []), ("Figures", "figures", [("Funnel", "funnel"), ("Quantiles", "quantiles")]),
           ("Actors", "actors", []), ("Claims", "claims", []), ("Code and lists", "code", [])]
OUT.mkdir(parents=True, exist_ok=True)
style.write_assets(OUT / "assets")
(OUT / "index.html").write_text(page("Demo report", "assets/", '<a href="sub/actor-7.html">A subpage</a>', outline, body), encoding="utf-8")
sub = f"""<h1>actor-7: Mette Lund</h1>
<p>A subpage links to the assets through its own prefix (<code>../assets/</code>), and back into the report.</p>
<h2 id="claims">Claims</h2>
<ul><li><a href="../index.html#actor-300">actor-300 in the folded table of the report</a>: the table opens and shows the row.</li></ul>"""
(OUT / "sub").mkdir(exist_ok=True)
(OUT / "sub" / "actor-7.html").write_text(
    page("actor-7", "../assets/", '<a href="../index.html">Demo report</a>', [("Claims", "claims", [])], sub), encoding="utf-8")
print(f"Written to {OUT}/index.html")
