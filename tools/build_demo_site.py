"""Build the static demo site that Netlify publishes (ADR-0016 note, 2026-12-18).

The product itself is not hosted: it runs on one laptop because the hosted app could not reach the
local LM Studio runtime (ADR-0016). This script builds a read-only walkthrough from the pages the
real app served during the 2026-12-16 capture run (tools/capture_walkthrough.py,
docs/ch16/screenshots/). Nothing here is product code and nothing calls the app or the model.

Each captured page gets a banner (step, caption, previous/next) and its forms are disabled, because
no server is behind them. Links back to "/" go to the demo index, and the decision-record download
link points at the captured JSON file.

Usage (repository root): python3 tools/build_demo_site.py [output_dir]   default output: site/
"""

from __future__ import annotations

import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "ch16" / "screenshots"
REPO_URL = "https://github.com/sysen5151-fall2026/llmcompass"
RECORD_JSON = "uc1-4-decision-record-REC-ca8f53cfcfd44582a2ab02a378b50e06.json"

# Order a user goes through them; captions follow the Ch. 16 figure list (Fig. 16-1 to 16-8).
STEPS = [
    ("uc1-1-enter-requirements", "UC.1", "UC.1.1-1.2 Enter requirements",
     "The Technical Lead types the application's requirements, one per line."),
    ("uc1-2-review-mapping", "UC.1", "UC.1.3-1.9 Review and confirm the proposed criteria",
     "The local model proposes measurable criteria with a proxy-strength rating. The Technical Lead "
     "keeps, edits, removes or adds criteria, sets each to Must pass or Scored, and sets weights."),
    ("uc1-3-result", "UC.1", "UC.1.10-1.16, 1.18 Ranking, sensitivity, decision record",
     "Ranked candidates with contributions, exclusions, sensitivity, trade-offs, business risks and "
     "sourced, dated evidence. The decision record is stored and can be downloaded as JSON (UC.1.19)."),
    ("uc1-3b-result-evidence-open", "UC.1", "UC.1 result with the evidence panel open",
     "The same result page with the sourced benchmark evidence expanded."),
    ("uc8-1-enter-record-id", "UC.8", "UC.8.1 Enter the Record ID",
     "Months later, the Technical Lead reopens a stored decision by its Record ID."),
    ("uc8-2-changes", "UC.8", "UC.8.2-8.9 Ranking on current data; changes shown",
     "The stored criteria are re-run on the current benchmark data and the changes are shown. "
     "UC.1 does not select a model (UC.1.17 is not built in UC.1); selection happens here."),
    ("uc8-3-confirmed", "UC.8", "UC.8.10-8.11 Selection confirmed, updated record stored",
     "The selection is confirmed and an updated decision record is stored."),
    ("boundary-1-no-suitable-metric", "Boundary", "Requirement with no measurable metric",
     "When no benchmark measures a requirement, the system says so instead of inventing a criterion."),
    ("boundary-2-out-of-range-threshold", "Boundary", "Out-of-range threshold refused",
     "A negative price threshold is refused with HTTP 422 and an explanation."),
]

STYLE = """
.demo-bar{position:sticky;top:0;z-index:9999;background:#161616;color:#f4f4f4;
 font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;padding:10px 16px;
 border-bottom:3px solid #0f62fe}
.demo-bar a{color:#78a9ff}
.demo-bar .row{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:baseline;max-width:1200px;margin:0 auto}
.demo-bar .tag{background:#0f62fe;color:#fff;border-radius:2px;padding:1px 6px;font-size:12px}
.demo-bar .nav{margin-left:auto;white-space:nowrap}
.demo-bar p{margin:4px auto 0;max-width:1200px;color:#c6c6c6}
.demo-toast{position:fixed;bottom:16px;left:50%;transform:translateX(-50%);background:#161616;
 color:#fff;padding:10px 16px;font:14px system-ui,sans-serif;border-radius:4px;z-index:10000;
 display:none}
"""

SCRIPT = """
<script>
(function () {
  var toast = document.createElement("div");
  toast.className = "demo-toast";
  toast.textContent = "Static demo: this button needs the app running locally. See the README to run it.";
  document.body.appendChild(toast);
  document.querySelectorAll("form").forEach(function (f) {
    f.addEventListener("submit", function (e) {
      e.preventDefault(); e.stopImmediatePropagation();
      toast.style.display = "block";
      setTimeout(function () { toast.style.display = "none"; }, 3500);
    }, true);
  });
})();
</script>
"""


def banner(i: int) -> str:
    slug, group, title, _ = STEPS[i]
    prev_link = f'<a href="{STEPS[i - 1][0]}.html">&larr; Previous</a>' if i > 0 else ""
    next_link = (f'<a href="{STEPS[i + 1][0]}.html">Next &rarr;</a>'
                 if i + 1 < len(STEPS) else "")
    return (
        f'<style>{STYLE}</style><div class="demo-bar"><div class="row">'
        f'<a href="../index.html"><strong>LLM Compass demo</strong></a>'
        f'<span class="tag">{html.escape(group)}</span>'
        f'<span>Step {i + 1} of {len(STEPS)}: {html.escape(title)}</span>'
        f'<span class="nav">{prev_link} &nbsp; {next_link}</span></div>'
        f'<p>Read-only page captured from the running app on 2026-12-16. Buttons do nothing here; '
        f'the product runs locally (<a href="{REPO_URL}#getting-started">how to run it</a>).</p>'
        f'</div>'
    )


def convert(page: str, i: int) -> str:
    page = page.replace('href="/"', 'href="../index.html"')
    page = re.sub(r'href="/records/[^"]+/download"', f'href="../{RECORD_JSON}" download', page)
    page = page.replace("<title>LLM Compass</title>",
                        f"<title>LLM Compass demo: {html.escape(STEPS[i][2])}</title>", 1)
    page = re.sub(r"<body([^>]*)>", lambda m: m.group(0) + banner(i), page, count=1)
    return page.replace("</body>", SCRIPT + "</body>", 1)


def index_page() -> str:
    log = json.loads((SHOTS / "capture-log.json").read_text())
    cards = []
    for i, (slug, group, title, text) in enumerate(STEPS):
        cards.append(
            f'<li><a class="card" href="walkthrough/{slug}.html">'
            f'<img src="img/{slug}.png" alt="{html.escape(title)}" loading="lazy">'
            f'<span class="tag">{html.escape(group)}</span><strong>{i + 1}. {html.escape(title)}</strong>'
            f'<span>{html.escape(text)}</span></a></li>')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LLM Compass: product walkthrough (Team CASCADILLA)</title>
<style>
body{{margin:0;background:#f4f4f4;color:#161616;font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}}
header{{background:#161616;color:#f4f4f4;padding:40px 24px 32px}}
header div,main{{max-width:1100px;margin:0 auto}}
header h1{{margin:0 0 8px;font-size:32px;font-weight:400}}
header p{{margin:0;color:#c6c6c6;max-width:760px}}
a{{color:#0f62fe}} header a{{color:#78a9ff}}
main{{padding:24px}}
.note{{background:#fff;border-left:4px solid #0f62fe;padding:12px 16px;margin:0 0 24px}}
ol{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px}}
.card{{display:flex;flex-direction:column;gap:6px;background:#fff;padding:12px;text-decoration:none;color:inherit;height:100%;box-sizing:border-box}}
.card:hover{{outline:2px solid #0f62fe}}
.card img{{width:100%;height:180px;object-fit:cover;object-position:top;border:1px solid #e0e0e0}}
.card span{{color:#525252;font-size:14px}}
.tag{{align-self:flex-start;background:#0f62fe;color:#fff!important;font-size:12px!important;padding:1px 6px;border-radius:2px}}
h2{{font-weight:400;margin:32px 0 8px}}
code{{background:#e0e0e0;padding:1px 4px}}
footer{{max-width:1100px;margin:0 auto;padding:24px;color:#525252;font-size:14px}}
</style></head><body>
<header><div>
<h1>LLM Compass</h1>
<p>Helps a Technical Lead choose a language model for an application. It proposes measurable
criteria from plain-language requirements, ranks candidate models on sourced benchmark data, and
stores a decision record that can be re-evaluated later.</p>
<p style="margin-top:12px">SYSEN 5151, Team CASCADILLA &middot; <a href="{REPO_URL}">Source code on GitHub</a></p>
</div></header>
<main>
<div class="note"><strong>This is a read-only walkthrough, not the running product.</strong>
LLM Compass runs on one machine: its language model (Qwen2.5 7B Instruct 1M in LM Studio) runs
locally, and a hosted copy of the app could not reach it (ADR-0016). Each page below is the HTML
the real app served during a recorded run on {html.escape(log["started"])}, with its buttons
disabled. To use the product, follow <a href="{REPO_URL}#getting-started">Getting started</a>.</div>
<h2>Walkthrough</h2>
<ol>{"".join(cards)}</ol>
<h2>Decision record</h2>
<p>UC.1.19 exports the stored decision record as JSON:
<a href="{RECORD_JSON}" download><code>{RECORD_JSON}</code></a>.</p>
</main>
<footer>Built by <code>tools/build_demo_site.py</code> from <code>docs/ch16/screenshots/</code>.</footer>
</body></html>
"""


def build(out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    (out / "walkthrough").mkdir(parents=True)
    (out / "img").mkdir()
    for i, (slug, *_rest) in enumerate(STEPS):
        page = (SHOTS / f"{slug}.html").read_text(encoding="utf-8")
        (out / "walkthrough" / f"{slug}.html").write_text(convert(page, i), encoding="utf-8")
        shutil.copy2(SHOTS / f"{slug}.png", out / "img" / f"{slug}.png")
    shutil.copy2(SHOTS / RECORD_JSON, out / RECORD_JSON)
    (out / "index.html").write_text(index_page(), encoding="utf-8")
    print(f"Built {len(STEPS)} pages into {out}")


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "site")
