"""Ch. 16.1 use-case walkthrough capture (Lab Manual 16.1, "Use cases ... with screenshots").

Tooling only: drives the running app over HTTP the way a user does, saves every page as served, and
renders a PNG of each with headless Chrome. No product code is changed.

  UC.1  Select a model: enter requirements (UC.1.2) -> review mapping (UC.1.6-UC.1.9) -> result and
        decision record (UC.1.15-UC.1.18) -> download (UC.1.19)
  UC.8  Re-evaluate the stored decision with current data (UC.8.1-UC.8.9) -> confirm (UC.8.10-UC.8.11)
  Boundary cases: a requirement nothing measures (no_suitable_proxy), and an out-of-range threshold
        rejected at confirm (CR 1.4.2, HTTP 422).

Usage (app already running on 127.0.0.1:5050 in api mode on a scratch snapshot DB that holds an
older pull with a newer seeded pull on top; see docs/ch16/realized-system.md "How the screenshots
were made"):
  python tools/capture_walkthrough.py OUT_DIR SNAPSHOT_DB
Between UC.1 and UC.8 the newest pull in SNAPSHOT_DB (the seeded one) is marked source_unavailable,
so UC.8 re-ranks on the older-dated but newer-pulled live data, as a later re-evaluation would.
"""
import html
import json
import re
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

BASE = "http://127.0.0.1:5050"
ROOT = Path(__file__).resolve().parents[1]
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SCENARIO_03 = next(s for s in json.loads((ROOT / "sample_data/user_inputs.json").read_text())
                   if s["scenario_id"] == "SCENARIO_03")["user_input"]
NO_PROXY_TEXT = "Must translate Klingon poetry with feeling."


class Form(HTMLParser):
    """The fields a browser would submit from the page's main form, with their default values."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.fields, self._sel, self._ta, self._first = {}, None, None, None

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
            self._sel, self._first = a.get("name"), None
        elif tag == "option" and self._sel:
            if self._first is None:
                self._first = a.get("value", "")
                self.fields.setdefault(self._sel, self._first)
            if "selected" in a:
                self.fields[self._sel] = a.get("value", "")
        elif tag == "textarea" and a.get("name"):
            self._ta = a["name"]
            self.fields[self._ta] = ""

    def handle_endtag(self, tag):
        if tag == "select":
            self._sel = None
        if tag == "textarea":
            self._ta = None

    def handle_data(self, data):
        if self._ta:
            self.fields[self._ta] += data


def fields_of(page):
    f = Form()
    f.feed(page)
    return f.fields


def request(path, data=None):
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    req = urllib.request.Request(BASE + path, data=body, method="POST" if body is not None else "GET")
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.status, r.read().decode(), round(time.time() - t0, 2)
    except urllib.error.HTTPError as e:  # 4xx/5xx pages are part of the walkthrough
        return e.code, e.read().decode(), round(time.time() - t0, 2)


def text_of(page):
    page = re.sub(r"(?s)<(script|style).*?</\1>", " ", page)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page)))


def save(out, name, page, height, open_details=False):
    (out / f"{name}.html").write_text(page)
    shown = re.sub(r"<details([^>]*)>", r"<details\1 open>", page) if open_details else page
    tmp = out / f".{name}.render.html"
    tmp.write_text(shown)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--user-data-dir={out / '.chrome'}", f"--screenshot={out / (name + '.png')}",
                    f"--window-size=1280,{height}", tmp.as_uri()], check=True, capture_output=True)
    tmp.unlink()


def main(out, snapshot_db):
    out.mkdir(parents=True, exist_ok=True)
    log = {"started": time.strftime("%Y-%m-%d %H:%M:%S %Z")}

    # UC.1.1-UC.1.2: the input page, with the requirement typed in (as the user sees it before Submit)
    _, page, _ = request("/")
    typed = re.sub(r"(<textarea[^>]*name=\"requirements\"[^>]*>)\s*(</textarea>)",
                   lambda m: m.group(1) + html.escape(SCENARIO_03) + m.group(2), page, count=1)
    save(out, "uc1-1-enter-requirements", typed, 1100)

    # UC.1.3-UC.1.9: Propose criteria -> the mapping review page
    status, review, secs = request("/", {"requirements": SCENARIO_03})
    log["uc1_propose"] = {"status": status, "seconds": secs}
    save(out, "uc1-2-review-mapping", review, 1700)

    # UC.1.9-UC.1.18: Confirm and rank with the proposed mapping kept -> result and stored record
    fields = fields_of(review)
    status, result, secs = request("/confirm", fields)
    rid = re.search(r"Record ID\s+(REC-[A-Za-z0-9]+)", text_of(result))
    log["uc1_confirm"] = {"status": status, "seconds": secs, "record_id": rid.group(1) if rid else None}
    save(out, "uc1-3-result", result, 3400)
    save(out, "uc1-3b-result-evidence-open", result, 6400, open_details=True)

    # UC.1.19: download the record (the file itself is the evidence)
    status, record, _ = request(f"/records/{log['uc1_confirm']['record_id']}/download")
    log["uc1_download"] = {"status": status}
    (out / f"uc1-4-decision-record-{log['uc1_confirm']['record_id']}.json").write_text(record)

    # Make the earlier live pull current again (see the module docstring)
    conn = sqlite3.connect(snapshot_db)
    newest = conn.execute("SELECT pull_id, pulled_at FROM pulls WHERE status='ok' ORDER BY pull_id DESC LIMIT 1").fetchone()
    conn.execute("UPDATE pulls SET status='source_unavailable' WHERE pull_id=?", (newest[0],))
    conn.commit()
    now = conn.execute("SELECT pull_id, pulled_at FROM pulls WHERE status='ok' ORDER BY pull_id DESC LIMIT 1").fetchone()
    conn.close()
    log["uc1_data_pull"], log["uc8_data_pull"] = list(newest), list(now)

    # UC.8.1: enter the Record ID on the first page; UC.8.2-UC.8.9: changes against current data
    _, page, _ = request("/")
    typed = re.sub(r'(<input[^>]*name="record_id"[^>]*value=")[^"]*(")',
                   lambda m: m.group(1) + log["uc1_confirm"]["record_id"] + m.group(2), page, count=1)
    save(out, "uc8-1-enter-record-id", typed, 1100)
    status, rerun, secs = request("/rerun", {"record_id": log["uc1_confirm"]["record_id"]})
    log["uc8_rerun"] = {"status": status, "seconds": secs}
    save(out, "uc8-2-changes", rerun, 2600)

    # UC.8.10-UC.8.11: keep the default selection and confirm -> updated record
    # The form's hidden fields, plus the checked selection radio, which sits in the table and joins the
    # form through form="select-form" (a browser submits it with the form)
    form = fields_of(rerun.split('id="select-form"', 1)[1]) if 'id="select-form"' in rerun else {}
    picked = re.search(r'<input[^>]*form="select-form"[^>]*name="model_selection"[^>]*value="([^"]+)"[^>]*checked', rerun)
    if picked:
        form["model_selection"] = picked.group(1)
    form.setdefault("record_id", log["uc1_confirm"]["record_id"])
    status, confirmed, secs = request("/rerun/confirm", form)
    new_rid = re.findall(r"REC-[A-Za-z0-9]{32}", text_of(confirmed))
    log["uc8_confirm"] = {"status": status, "seconds": secs, "selection": form.get("model_selection"),
                          "record_ids_on_page": sorted(set(new_rid))}
    save(out, "uc8-3-confirmed", confirmed, 2600)

    # Boundary case 1: a requirement nothing in the data measures
    status, page, secs = request("/", {"requirements": NO_PROXY_TEXT})
    log["boundary_no_proxy"] = {"status": status, "seconds": secs,
                                "no_suitable_metric_shown": "No suitable metric" in text_of(page)}
    save(out, "boundary-1-no-suitable-metric", page, 1500)

    # Boundary case 2: an out-of-range threshold is refused at confirm (CR 1.4.2, INT-11): HTTP 422
    bad = dict(fields)
    key = next((k for k in bad if k.startswith("threshold_")), None)
    if key:
        bad[key] = "-5"
    status, page, secs = request("/confirm", bad)
    log["boundary_out_of_range"] = {"status": status, "field": key, "value": "-5",
                                    "error_text": (re.search(r"(A threshold[^.]*\.|[^.]*range[^.]*\.)", text_of(page)) or [None])[0]}
    save(out, "boundary-2-out-of-range-threshold", page, 1700)

    log["finished"] = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    (out / "capture-log.json").write_text(json.dumps(log, indent=2))
    print(json.dumps(log, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), sys.argv[2])
