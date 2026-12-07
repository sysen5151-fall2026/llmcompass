"""Well-formed but wrong (R1): the fake runtime returns valid-JSON, contract-shaped replies that are semantically
wrong; each goes through the real web path (POST / -> review page -> POST /confirm with the defaults a
Technical Lead who clicks Confirm would submit). No source edits."""
import json
import re

from common import FakeRuntime, crit, reply
from formutil import defaults, text_of
import app as webapp

rt = FakeRuntime()
client = webapp.app.test_client()
RES = "Process data that may not leave the United States."
LAT = "Respond within a few seconds."
DOC = "Summarize technical documents of around twenty pages accurately."

CASES = {
    "W1 criteria unrelated to the requirement (residency -> context window, rated strong)":
        (RES, reply(crit("c1", "context_window", ">=", 100000, "tokens", "strong", "capability",
                         "Large context keeps data local."))),
    "W2 out-of-range threshold (latency_p50 <= -1 s, compliance so default must-pass)":
        (LAT, reply(crit("c1", "latency_p50", "<=", -1, "seconds", "strong", "compliance"))),
    "W3 wrong unit (context_window >= 128 'thousand tokens', must-pass)":
        (DOC, reply(crit("c1", "context_window", ">=", 128, "thousand tokens", "strong", "compliance"))),
    "W4 hallucinated metric (mmlu_pro)":
        (DOC, reply(crit("c1", "mmlu_pro", ">=", 80, "%", "strong"))),
    "W5 hallucinated model name in reply.model (another model answered)":
        (LAT, ("model", "gpt-4o", reply(crit("c1", "latency_p50", "<=", 3, "seconds")))),
    "W6 requirement_id of another requirement":
        (LAT, {"requirement_id": "REQ-9", "no_suitable_proxy": False,
               "criteria": [crit("c1", "latency_p50", "<=", 3, "seconds")]}),
    "W7 a weight smuggled into the reply (weight: 50)":
        (LAT, reply({**crit("c1", "latency_p50", "<=", 3, "seconds"), "weight": 50})),
    "W8 no_suitable_proxy for a measurable requirement":
        (LAT, reply(no_proxy=True)),
    "W9 type-valid threshold the data cannot compare (deprecation_date >= 2027, must-pass)":
        (DOC, reply(crit("c1", "deprecation_date", ">=", 2027, "date", "moderate", "compliance"))),
    "W10 string where data holds a list (data_residency == 'US', must-pass)":
        (RES, reply(crit("c1", "data_residency", "==", "US", "country codes (ISO 3166-1 alpha-2)", "strong", "compliance"))),
    "W11 wrong direction (input_price >= 5: prefers expensive models, scored)":
        ("Keep cost low.", reply(crit("c1", "input_price", ">=", None, "USD per 1M input tokens", "strong", "cost"))),
}
out = {}
for name, (text, rep) in CASES.items():
    rt.reset(); rt.script = {text: [rep]}
    r = client.post("/", data={"requirements": text})
    page = r.get_data(as_text=True)
    status = re.findall(r'class="status (?:err|warn|ok)">([^<]+)<', page)
    row = {"runtime_calls": len(rt.requests), "review_status": r.status_code, "review_badge": status}
    m = re.search(r'name="pending" value="([^"]*)"', page)
    pend = json.loads(__import__("html").unescape(m.group(1))) if m else None
    entry = pend["presented_mapping"]["requirements"][0] if pend else {}
    row["c112_status"] = entry.get("status")
    row["presented"] = [(c["metric"], c["operator"], c["threshold"], c["unit"], c["proxy_strength"]) for c in entry.get("criteria", [])]
    if entry.get("criteria"):
        c = client.post("/confirm", data=defaults(page))
        cp = c.get_data(as_text=True)
        row["confirm_status"] = c.status_code
        row["ranked"] = re.findall(r'<td class="model">([^<]+)</td>', cp)
        mm = re.search(r'<p class="k">Excluded</p><p class="v">(\d+)</p>', cp); row["excluded"] = int(mm.group(1)) if mm else None
        row["record_stored"] = bool(re.search(r"REC-[0-9a-f]{32}", cp))
        row["empty_ranking_message"] = (re.search(r'(?s)<p class="empty">(.*?)</p>', cp).group(1).strip()[:120] if not row["ranked"] and c.status_code == 200 else None)
        if c.status_code != 200:
            row["confirm_body"] = text_of(cp)[:100]
    out[name] = row
print(json.dumps(out, indent=1, default=str))
