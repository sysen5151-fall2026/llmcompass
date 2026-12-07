"""Steps 4-5: REST routes in backend/app.py (Flask test client + a real socket via app.run(port=5050)),
and the front-end templates rendering the API result. LM Studio replaced by the fake runtime."""
import html
import json
import os
import re
import subprocess
import threading
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser

from common import SCENARIO, SCENARIO_TEXT, SCRATCH, SNAP, FakeRuntime, stats, t

rt = FakeRuntime(); rt.script = {k: [v] for k, v in SCENARIO.items()}
import app as webapp  # backend/app.py

client = webapp.app.test_client()
out = {}


class Form(HTMLParser):
    """Collects what a browser would submit for the review form with every default left as shown."""
    def __init__(self):
        super().__init__(); self.fields, self.sel = {}, None
    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag == "input" and a.get("name"):
            if a.get("type") == "checkbox":
                if "checked" in a: self.fields[a["name"]] = "on"
            else:
                self.fields[a["name"]] = a.get("value", "")
        elif tag == "select":
            self.sel = a.get("name"); self.first = True
        elif tag == "option" and self.sel:
            if self.first or "selected" in a:
                self.fields[self.sel] = a.get("value"); self.first = False
    def handle_endtag(self, tag):
        if tag == "select": self.sel = None


def defaults(page: str) -> dict:
    p = Form(); p.feed(page); return p.fields


def text_of(page):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<style.*?</style>", "", page)))


# 4a. GET / and POST / (UC.1.2-UC.1.6)
g = client.get("/")
r = client.post("/", data={"requirements": SCENARIO_TEXT})
page = r.get_data(as_text=True)
form = defaults(page)
out["GET /"] = g.status_code
out["POST /"] = {"status": r.status_code, "requests_to_runtime": len(rt.requests),
                 "shows_each_requirement": all(html.escape(k) in page for k in SCENARIO),
                 "shows_proxy_strength": all(s in page for s in ("strong", "moderate", "weak")),
                 "default_form_fields": sorted(k for k in form if k != "pending")}
# 4b. POST /confirm with the defaults (UC.1.9 -> UC.1.18)
c = client.post("/confirm", data=form)
cpage = c.get_data(as_text=True)
rid = re.search(r"REC-[0-9a-f]{32}", cpage)
out["POST /confirm"] = {"status": c.status_code, "record_id": rid.group() if rid else None}

# 5. Front end renders the API result: compare the page to what F.1.4/F.1.6 returned for the same mapping
pending = json.loads(form["pending"])
confirmed = webapp._confirmed_from_form(form, pending["presented_mapping"], pending["requirement_set"])
res = webapp.run_confirmed_mapping(confirmed, pending["requirement_set"])
ranked = [e["model_id"] for e in res["presented"]["score_breakdown"]]
rows = re.findall(r'<td class="model">([^<]+)</td>', cpage)
scores = re.findall(r'<td class="num-col score">([^<]+)</td>', cpage)
out["front_end"] = {
    "ranked_order_matches_api": rows == ranked, "rows": rows,
    "scores_match": scores == ["%.3f" % e["score"] for e in res["presented"]["score_breakdown"]],
    "excluded_rendered": all(e["model_id"] in cpage for e in res["presented"]["excluded"]),
    "excluded_count": len(res["presented"]["excluded"]),
    "record_id_rendered": bool(rid), "record_error": res["record_error"],
    "sensitivity_rendered": ("stable" in text_of(cpage).lower()) or ("unstable" in text_of(cpage).lower()),
    "requested_models_box": res["presented"].get("requested_models", {}).get("catalog_check"),
    "evidence_source_and_date_rendered": ("artificialanalysis.ai" in cpage) and ("2026-11-23" in cpage),
    "units_rendered": "seconds" in cpage,
}

# 4c. Error and absence conditions on the routes
e = {}
e["POST / empty"] = (lambda x: (x.status_code, "Enter at least one requirement" in x.get_data(as_text=True)))(client.post("/", data={"requirements": "  \n "}))
os.environ["LLM_RUNTIME_URL"] = "http://10.0.0.5:1234/v1"
e["POST / non-local runtime"] = (lambda x: (x.status_code, "must run on this machine" in x.get_data(as_text=True)))(client.post("/", data={"requirements": "Respond within a few seconds."}))
os.environ["LLM_RUNTIME_URL"] = "http://127.0.0.1:9/v1"  # closed port = LM Studio not running
x, dt = t(client.post, "/", data={"requirements": SCENARIO_TEXT})
xp = x.get_data(as_text=True)
e["POST / runtime down"] = {"status": x.status_code, "seconds": round(dt, 3),
                            "interpretation_failed_shown": xp.count("Needs manual entry"),
                            "manual_entry_forms": len(re.findall(r'name="new_\d+_metric"', xp))}
os.environ["LLM_RUNTIME_URL"] = rt.url
e["POST /confirm no pending"] = client.post("/confirm", data={}).status_code
e["POST /confirm tampered pending"] = client.post("/confirm", data={"pending": "{\"x\":1}"}).status_code
bad = dict(form); k = next(k for k in bad if k.startswith("weight_")); bad[k] = "-2"
y = client.post("/confirm", data=bad); e["POST /confirm negative weight"] = (y.status_code, re.search(r"needs a non-negative numeric weight", y.get_data(as_text=True)) is not None)
nk = {k: v for k, v in form.items() if not k.startswith("keep_")}
e["POST /confirm nothing kept"] = client.post("/confirm", data=nk).status_code
os.environ["BENCHMARK_SNAPSHOT_DB"] = str(SCRATCH / "missing.sqlite3")
z = client.post("/confirm", data=form)
e["POST /confirm no stored model data"] = {"status": z.status_code, "body_start": text_of(z.get_data(as_text=True))[:120]}
os.environ["BENCHMARK_SNAPSHOT_DB"] = str(SNAP)
os.environ["BENCHMARK_SOURCE"] = "bogus"
w = client.post("/confirm", data=form)
e["POST /confirm BENCHMARK_SOURCE misconfigured"] = {"status": w.status_code, "shown_on_review_page": "BENCHMARK_SOURCE" in w.get_data(as_text=True)}
os.environ["BENCHMARK_SOURCE"] = "api"
e["POST /rerun known id"] = client.post("/rerun", data={"record_id": rid.group()}).status_code
e["POST /rerun unknown id"] = client.post("/rerun", data={"record_id": "REC-nope"}).status_code
e["GET /static/x"] = client.get("/static/x.css").status_code
e["url_map"] = sorted(str(r) for r in webapp.app.url_map.iter_rules())
out["route_errors"] = e

# 4d. Volume: 25 x POST / and 25 x POST /confirm (test client), same input
tp, tc, statuses, ranks = [], [], set(), set()
for _ in range(25):
    a, d1 = t(client.post, "/", data={"requirements": SCENARIO_TEXT}); tp.append(d1)
    f = defaults(a.get_data(as_text=True))
    b, d2 = t(client.post, "/confirm", data=f); tc.append(d2)
    statuses.add((a.status_code, b.status_code))
    ranks.add(tuple(re.findall(r'<td class="model">([^<]+)</td>', b.get_data(as_text=True))))
out["volume_test_client"] = {"POST /": stats(tp), "POST /confirm": stats(tc), "statuses": sorted(statuses), "distinct_rankings": len(ranks)}

# 4e. Port 5000 and a real socket on 5050 (app.run, threaded=False as in __main__)
lsof = subprocess.run(["lsof", "-nP", "-iTCP:5000", "-sTCP:LISTEN"], capture_output=True, text=True).stdout
out["port_5000_listeners"] = sorted({l.split()[0] for l in lsof.splitlines()[1:]})
try:
    urllib.request.urlopen("http://127.0.0.1:5000/", timeout=3); out["GET :5000/"] = "200"
except urllib.error.HTTPError as ex:
    out["GET :5000/"] = f"HTTP {ex.code} Server={ex.headers.get('Server')}"
except Exception as ex:
    out["GET :5000/"] = repr(ex)
threading.Thread(target=lambda: webapp.app.run(port=5050, threaded=False), daemon=True).start()
time.sleep(1.0)
base = "http://127.0.0.1:5050"
def post(path, data):
    req = urllib.request.Request(base + path, data=urllib.parse.urlencode(data).encode(), method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.status, resp.read().decode()
sp, sc, st = [], [], set()
for _ in range(25):
    (s1, p1), d1 = t(post, "/", {"requirements": SCENARIO_TEXT}); sp.append(d1)
    (s2, p2), d2 = t(post, "/confirm", defaults(p1)); sc.append(d2); st.add((s1, s2))
out["volume_socket_5050"] = {"POST /": stats(sp), "POST /confirm": stats(sc), "statuses": sorted(st)}
# 4f. Two browser tabs at once on the single-threaded server
res_c = []
def one():
    s, p = post("/", {"requirements": SCENARIO_TEXT}); s2, p2 = post("/confirm", defaults(p)); res_c.append((s, s2))
ths = [threading.Thread(target=one) for _ in range(4)]
s0 = time.perf_counter(); [h.start() for h in ths]; [h.join() for h in ths]
out["concurrent_4_clients_5050"] = {"statuses": res_c, "seconds": round(time.perf_counter() - s0, 3)}
print(json.dumps(out, indent=1, default=str))
