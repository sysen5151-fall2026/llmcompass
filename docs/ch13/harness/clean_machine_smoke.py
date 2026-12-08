"""Clean-machine smoke run of README "Getting started" step 6 (report section 10.1, Lab Manual Ch. 13
"Runnable Build"). Drives the running app over HTTP the way a person does in the browser: enter one
requirement, Propose criteria, keep every proposed criterion as it is (what clicking straight
through does), add `input_price <= 1` Scored weight 1 by hand, Confirm and rank. Standard library only,
so it runs with any Python. Usage: python clean_machine_smoke.py [base_url]  (default
http://127.0.0.1:5050). Exit 0 only when the result page shows a Record ID."""
import html
import re
import sys
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5050").rstrip("/")
REQUIREMENT = "Keep cost low: input price must be under $1 per million tokens."


class FormDefaults(HTMLParser):
    """The values the review form submits if the person changes nothing: text/hidden inputs, ticked
    checkboxes, the selected option of each select (first option if none is selected)."""

    def __init__(self):
        super().__init__()
        self.fields, self._select, self._first = {}, None, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        name = a.get("name")
        if tag == "input" and name:
            kind = a.get("type", "text")
            if kind == "checkbox":
                if "checked" in a:
                    self.fields[name] = a.get("value", "on")
            elif kind not in ("submit", "button"):
                self.fields[name] = a.get("value", "")
        elif tag == "select":
            self._select, self._first = name, None
        elif tag == "option" and self._select:
            value = a.get("value")
            if self._first is None:
                self._first = value
                self.fields.setdefault(self._select, value)
            if "selected" in a:
                self.fields[self._select] = value

    def handle_endtag(self, tag):
        if tag == "select":
            self._select = None


def post(path, data):
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(BASE + path, data=body, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.status, r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8")


def text(page):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page)))


def main():
    with urllib.request.urlopen(BASE + "/", timeout=30) as r:
        print(f"GET / -> {r.status}")

    t0 = time.monotonic()
    status, review = post("/", {"requirements": REQUIREMENT})
    print(f"POST / (Propose criteria) -> {status} in {time.monotonic() - t0:.1f} s")
    page = text(review)
    for label in ("Criteria proposed", "Need manual entry", "interpretation_failed"):
        m = re.search(re.escape(label) + r"\s*(\d+)?", page)
        if m:
            print(f"  review page: {m.group(0).strip()}")

    form = FormDefaults()
    form.feed(review)
    fields = form.fields
    kept = [k for k in fields if k.startswith("keep_")]
    print(f"  proposed criteria kept as proposed: {len(kept)}")
    new = sorted({m.group(1) for k in fields for m in [re.match(r"new_(\w+)_metric$", k)] if m})
    if new:  # one hand-added criterion, as in docs/ch13/demo-uc1.md step 5
        k = new[0]
        fields.update({f"new_{k}_metric": "input_price", f"new_{k}_operator": "<=",
                       f"new_{k}_threshold": "1", f"new_{k}_unit": "",
                       f"new_{k}_designation": "weighted", f"new_{k}_weight": "1"})

    t0 = time.monotonic()
    status, result = post("/confirm", fields)
    print(f"POST /confirm (Confirm and rank) -> {status} in {time.monotonic() - t0:.1f} s")
    page = text(result)
    for label in ("Models ranked", "Excluded", "Criteria applied"):
        m = re.search(re.escape(label) + r"\s*(\d+)", page)
        print(f"  {label}: {m.group(1) if m else 'not shown'}")
    top = re.search(r"\b1\s+([a-z0-9][\w.\-]+)\s+(\d\.\d{3})", page)
    if top:
        print(f"  rank 1: {top.group(1)} {top.group(2)}")
    sens = re.search(r"Sensitivity: \w+", page)
    print(f"  {sens.group(0) if sens else 'Sensitivity: not shown'}")
    rec = re.search(r"REC-[0-9a-f]{32}", page)
    print(f"  Record ID: {rec.group(0) if rec else 'NOT SHOWN'}")
    return 0 if status == 200 and rec else 1


if __name__ == "__main__":
    sys.exit(main())
