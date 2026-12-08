"""VR-5 (StR 5.1.3.2) scripted demonstration rehearsal against the running app on 127.0.0.1:5050.

Usage: python tools/vr5_demo_check.py sample_data/user_inputs.json OUT_RECORD.json [OUT_PAGE.html]
(Ch. 14 WP5, docs/ch14/demo-vr5.md. Tooling only; it does not replace the human Technical Lead and observer.)

Follows docs/ch13/demo-uc1.md path: POST / with SCENARIO_03's text, accept the review page's
defaults, POST /confirm, read the result page, download the record. Checks the six required
contents on the page and in the JSON, and source + date on every evidence item.
"""
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser

BASE = "http://127.0.0.1:5050"
TEXT = json.load(open(sys.argv[1]))  # sample_data/user_inputs.json
SCEN = next(s for s in TEXT if s["scenario_id"] == "SCENARIO_03")["user_input"]


class Form(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.fields, self._sel, self._ta = {}, None, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "input" and a.get("name"):
            t = a.get("type", "text")
            if t in ("checkbox", "radio"):
                if "checked" in a:
                    self.fields[a["name"]] = a.get("value", "on")
            elif t != "submit":
                self.fields[a["name"]] = a.get("value", "")
        elif tag == "select":
            self._sel = a.get("name"); self._first = None
        elif tag == "option" and self._sel:
            if self._first is None:
                self._first = a.get("value", "")
                self.fields.setdefault(self._sel, self._first)
            if "selected" in a:
                self.fields[self._sel] = a.get("value", "")
        elif tag == "textarea" and a.get("name"):
            self._ta = a["name"]; self.fields[self._ta] = ""

    def handle_endtag(self, tag):
        if tag == "select":
            self._sel = None
        if tag == "textarea":
            self._ta = None

    def handle_data(self, data):
        if self._ta:
            self.fields[self._ta] += data


def post(path, data):
    req = urllib.request.Request(BASE + path, data=urllib.parse.urlencode(data).encode(), method="POST")
    with urllib.request.urlopen(req, timeout=600) as r:
        return r.status, r.read().decode()


def text_of(page):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", page))))


out = {}
t0 = time.time()
status, page = post("/", {"requirements": SCEN})
out["post_status"], out["post_s"] = status, round(time.time() - t0, 2)
f = Form(); f.feed(page)
t1 = time.time()
status, result = post("/confirm", f.fields)
out["confirm_status"], out["confirm_s"] = status, round(time.time() - t1, 2)
txt = text_of(result)
m = re.search(r"Record ID\s+([A-Za-z0-9_-]+)", txt)
out["record_id"] = m.group(1) if m else None
link = re.search(r'href="([^"]*/records/[^"]+/download)"', result)
out["download_link"] = html.unescape(link.group(1)) if link else None
# Strict since NC-2 (ADR-0028): the requirement text itself, not only its ID, must be on the page.
page_checks = {
    "stated requirements": "Stated requirements" in txt and SCEN in txt,
    "criteria mapping": "Criteria applied" in txt,
    "weights": "Weight" in txt,
    "evidence with provenance": "Evidence (" in txt and bool(re.search(r"\d{4}-\d{2}-\d{2}", txt)),
    "ranking": "Ranking" in txt and "Models ranked" in txt,
    "sensitivity": "Sensitivity:" in txt,
}
if len(sys.argv) > 3:
    open(sys.argv[3], "w").write(result)  # the result page as served, for the observer
out["page_checks"] = page_checks
with urllib.request.urlopen(BASE + out["download_link"], timeout=30) as r:
    out["download_status"] = r.status
    out["download_type"] = r.headers.get("Content-Type")
    out["download_disposition"] = r.headers.get("Content-Disposition")
    rec = json.loads(r.read().decode())
sections = ["requirements", "criteria_mapping", "weights", "evidence", "ranking", "sensitivity"]
out["json_sections_present_nonempty"] = {s: bool(rec.get(s)) for s in sections}
out["json_selected_model"] = rec.get("selected_model")
ev = rec.get("evidence") or []
out["evidence_items"] = len(ev)
out["evidence_with_source_and_date"] = sum(1 for e in ev if e.get("source_id") and e.get("collection_date"))
out["ranking"] = rec.get("ranking")
out["n_criteria"] = len(rec.get("criteria_mapping") or [])
out["weights"] = rec.get("weights")
json.dump(rec, open(sys.argv[2], "w"), indent=2)
print(json.dumps(out, indent=2))
