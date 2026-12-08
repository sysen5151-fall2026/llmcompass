"""Chapter 14 verification analysis for VR-1 (StR 5.1.1.2) and VR-2 (SR 1.3.2) (docs/PLAN.md "Chapter 14", WP1).

Reads a tools/measure_uc1.py output dir (interpretation_log.csv with the Chapter 14 columns, runs.csv,
runs_meta.json) and writes analysis.md, analysis.json and response_times.png into it. Tooling only.

  .venv/bin/python tools/analyze_verification.py [DIR] [--sim-uc14-mean-s S] [--refset-passed K]
  .venv/bin/python tools/analyze_verification.py --selftest

Definitions (the criteria are fixed in advance; nothing here changes them):
- Every request is counted, warm-up phase included (VR-2: "every request counted (including the first
  after the model is loaded)"; VR-1 is the same live run). The first run, and its earliest request, are
  also reported on their own.
- VR-1 unit: one interpretation request = one stated requirement in one run (the product's unit, SPEC 3).
  Failure: its final validated result has neither >= 1 valid criterion nor no_suitable_proxy = true
  (request_outcome == "neither" in interpretation_log.csv: interpretation_failed after the product's one
  re-send). The stricter per-attempt count (runtime replies C.1.1.2 rejected, re-sent or not) is reported
  beside it, not used for pass/fail.
- VR-1 bound: exact one-sided 95% Clopper-Pearson upper bound. x = 0: 1 - 0.05^(1/n); x > 0: the p with
  P(X <= x; n, p) = 0.05, solved by bisection on the binomial CDF.
- VR-2 unit: one runtime attempt (one UC.1.4 call; the 110 s adapter timeout applies per attempt).
  Response time = the UC.1.4 call duration (`seconds`, prompt build + runtime round trip). An attempt that
  ended in a timeout counts as over 110 s.
- p95: numpy linear interpolation between order statistics (Hyndman-Fan type 7, numpy's default); the
  nearest-rank p95 is given beside it.
- Lognormal: maximum-likelihood fit, mu = mean(ln t), sigma = sqrt(mean((ln t - mu)^2)) (divisor n).
  P(T > 110 s) = 1 - Phi((ln 110 - mu) / sigma). 95% interval: parametric bootstrap, B resamples of size n
  drawn from the fitted lognormal (fixed seed), refitted, 2.5th and 97.5th percentiles of P. Pass/fail is
  on the point estimate, as the criterion states; the interval is reported.
- Timed-out attempts enter the lognormal fit at their recorded duration (about 110 s), not as censored
  values; any timeout already fails "no request over 110 s".
- response_times.png: (a) histogram of every attempt's time with the fitted density; (b) empirical and
  fitted P(T > t) on a log axis out to the 110 s limit.
- UC.1.4 time per comparison: per run, the sum of its UC.1.4 call durations (runs.csv), then mean and
  sample SD (n - 1) over runs. With LLM_CONCURRENT_REQUESTS > 1 calls overlap, so the elapsed UC.1.4 span
  per run (first UC.1.4 entry to last UC.1.4 exit) is reported beside it.
"""

import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DIR = ROOT / "docs" / "ch14" / "verification-run"
LIMIT_S = 110.0
TOKEN_LIMIT = 512

VR1_CRITERION = ("Pass: 0 failures and upper bound ≤ 2% (0 of 150 gives 1.98%); 4 of 4 reference-set "
                 "tests pass.")
VR1_STATISTIC = ("number of requests returning neither a valid criterion nor no_suitable_proxy = true; "
                 "one-sided 95% exact (Clopper-Pearson) upper bound on the failure rate.")
VR1_SAMPLE = "≥150 live interpretation requests."
VR2_CRITERION = ("Pass: no request over 110 s; P(T > 110 s) ≤ 0.1%; no response over 512 tokens; "
                 "simulated mean within ±25% of measured mean.")


# --- statistics (stdlib + numpy; scipy is not installed) ---

def binom_cdf(x, n, p):
    """P(X <= x) for X ~ Binomial(n, p), summed in log space."""
    if p <= 0:
        return 1.0
    if p >= 1:
        return 1.0 if x >= n else 0.0
    lp, lq = math.log(p), math.log1p(-p)
    return min(1.0, sum(math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
                                 + k * lp + (n - k) * lq) for k in range(0, x + 1)))


def clopper_pearson_upper(x, n, alpha=0.05):
    """Exact one-sided (1 - alpha) upper bound on a binomial proportion, x failures in n."""
    if n <= 0:
        return float("nan")
    if x >= n:
        return 1.0
    if x == 0:
        return 1 - alpha ** (1 / n)
    lo, hi = x / n, 1.0  # binom_cdf(x; n, p) falls as p rises
    for _ in range(200):
        mid = (lo + hi) / 2
        if binom_cdf(x, n, mid) > alpha:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def lognormal_fit(t):
    logs = np.log(np.asarray(t, dtype=float))
    mu = float(logs.mean())
    return mu, float(math.sqrt(((logs - mu) ** 2).mean()))


def p_exceed(mu, sigma, limit=LIMIT_S):
    return norm_sf((math.log(limit) - mu) / sigma) if sigma > 0 else float(math.log(limit) < mu)


def bootstrap_p_exceed(mu, sigma, n, resamples, seed, limit=LIMIT_S):
    rng = np.random.default_rng(seed)
    logs = rng.normal(mu, sigma, size=(resamples, n))
    m = logs.mean(axis=1)
    s = np.sqrt(((logs - m[:, None]) ** 2).mean(axis=1))
    z = (math.log(limit) - m) / s
    p = np.array([norm_sf(v) for v in z])
    return float(np.percentile(p, 2.5)), float(np.percentile(p, 97.5))


def nearest_rank(values, q):
    v = sorted(values)
    return v[max(0, math.ceil(q / 100 * len(v)) - 1)]


def selftest():
    cases = [((0, 150), 0.019773), ((1, 150), 0.0312), ((2, 20), 0.2826), ((0, 160), 0.018549)]
    for (x, n), want in cases:
        got = clopper_pearson_upper(x, n)
        assert abs(got - want) < 5e-5, (x, n, got, want)
        print(f"Clopper-Pearson upper 95%  x={x:<2} n={n:<4} {got:.6f}  (expected ~{want})")
    p = clopper_pearson_upper(1, 150)
    assert abs(binom_cdf(1, 150, p) - 0.05) < 1e-9, "bisection does not solve the CDF equation"
    assert abs(norm_sf(1.6448536269514722) - 0.05) < 1e-12
    rng = np.random.default_rng(1)
    mu, sigma = lognormal_fit(rng.lognormal(2.0, 0.5, 200000))
    assert abs(mu - 2.0) < 0.01 and abs(sigma - 0.5) < 0.01, (mu, sigma)
    assert abs(p_exceed(2.0, 0.5, math.exp(2.0 + 0.5 * 1.6448536269514722)) - 0.05) < 1e-12
    print("binomial CDF at the bound = 0.05; normal tail; lognormal MLE recovers (2.0, 0.5): OK")
    return 0


# --- data ---

def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return int(f) if f.is_integer() else f


def run_order(run_id):
    r = int(run_id)
    return (r > 0, abs(r))


def fmt_pct(p, digits=2):
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return "n/a"
    if p != 0 and abs(p) < 1e-4:
        return f"{p * 100:.2e}%"
    return f"{p * 100:.{digits}f}%"


def analyze(out, sim_uc14_mean_s=None, refset_passed=None, resamples=2000, seed=5151):
    ilog = read_csv(out / "interpretation_log.csv")
    runs = read_csv(out / "runs.csv")
    meta = json.loads((out / "runs_meta.json").read_text())
    if not ilog or "request_outcome" not in ilog[0]:
        sys.exit(f"{out}/interpretation_log.csv has no Chapter 14 columns: run tools/measure_uc1.py (WP1 version)")

    # VR-1: one interpretation request per (run, requirement)
    requests = {}
    for r in ilog:
        requests[(r["run_id"], r["requirement_id"])] = r  # every attempt row carries the same request_outcome
    n_req = len(requests)
    outcomes = defaultdict(int)
    by_req = defaultdict(lambda: defaultdict(int))
    for (run_id, req), r in requests.items():
        outcomes[r["request_outcome"]] += 1
        by_req[req][r["request_outcome"]] += 1
    failures = outcomes.get("neither", 0)
    ub = clopper_pearson_upper(failures, n_req)
    attempts_rejected = sum(1 for r in ilog if r["validation_status"] != "proposed")
    ub_attempts = clopper_pearson_upper(attempts_rejected, len(ilog))
    vr1_live_pass = n_req >= 150 and failures == 0 and ub <= 0.02
    failed_list = [f"run {k[0]} {k[1]}" for k, r in requests.items() if r["request_outcome"] == "neither"]
    texts = [line.strip() for line in (meta.get("scenario_text") or "").splitlines() if line.strip()]

    # VR-2: one runtime attempt per UC.1.4 call
    t = [float(r["seconds"]) for r in ilog]
    timeouts = [r for r in ilog if "timeout" in (r.get("runtime_error") or "").lower()]
    over = [r for r in ilog if float(r["seconds"]) > LIMIT_S or r in timeouts]
    arr = np.asarray(t)
    p95 = float(np.percentile(arr, 95))  # linear (type 7)
    i_max = int(arr.argmax())
    mu, sigma = lognormal_fit(t)
    p_over = p_exceed(mu, sigma)
    p_lo, p_hi = bootstrap_p_exceed(mu, sigma, len(t), resamples, seed)
    toks_known = [v for v in (num(r["completion_tokens"]) for r in ilog) if v is not None]
    # usage missing on a reply that arrived (HTTP 200); attempts with no reply have no length to check
    tok_missing = sum(1 for r in ilog if str(r.get("http_status")) == "200" and num(r["completion_tokens"]) is None)
    n_no_reply = sum(1 for r in ilog if str(r.get("http_status")) != "200")
    tok_over = sum(1 for v in toks_known if v > TOKEN_LIMIT)
    n_length = sum(1 for r in ilog if r.get("finish_reason") == "length")
    ptoks = [v for v in (num(r["prompt_tokens"]) for r in ilog) if v is not None]
    http_s = [v for v in (num(r.get("http_s")) for r in ilog) if v is not None]
    models = sorted({r.get("response_model") or "(none)" for r in ilog if str(r.get("http_status")) == "200"})

    # first run after load, and its earliest request
    first_run = min({r["run_id"] for r in ilog}, key=run_order)
    first_rows = [r for r in ilog if r["run_id"] == first_run]
    earliest = min(ilog, key=lambda r: r["t_entry_utc"])
    rest = [float(r["seconds"]) for r in ilog if r["run_id"] != first_run]

    # UC.1.4 per comparison, from runs.csv
    per_run_sum, per_run_lo, per_run_hi, phase = defaultdict(float), {}, {}, {}
    for r in runs:
        if r["stage_id"] != "UC.1.4":
            continue
        rid = r["run_id"]
        per_run_sum[rid] += float(r["duration_s"])
        per_run_lo[rid] = min(per_run_lo.get(rid, int(r["t_entry_ns"])), int(r["t_entry_ns"]))
        per_run_hi[rid] = max(per_run_hi.get(rid, int(r["t_exit_ns"])), int(r["t_exit_ns"]))
        phase[rid] = r["phase"]
    order = sorted(per_run_sum, key=run_order)
    sums = np.array([per_run_sum[k] for k in order])
    spans = np.array([(per_run_hi[k] - per_run_lo[k]) / 1e9 for k in order])
    sd = lambda a: float(a.std(ddof=1)) if len(a) > 1 else float("nan")  # noqa: E731
    uc14 = {"n_runs": len(order), "sum_mean_s": float(sums.mean()), "sum_sd_s": sd(sums),
            "sum_min_s": float(sums.min()), "sum_max_s": float(sums.max()),
            "span_mean_s": float(spans.mean()), "span_sd_s": sd(spans),
            "per_request_mean_s": float(arr.mean()), "per_request_sd_s": float(arr.std(ddof=1)) if len(arr) > 1 else None,
            "first_run_sum_s": float(per_run_sum[first_run]), "first_run_span_s": float(spans[0]),
            "measured_phase_only_sum_mean_s": float(np.mean([per_run_sum[k] for k in order if phase[k] == "measured"]))
            if any(phase[k] == "measured" for k in order) else None}
    if sim_uc14_mean_s is not None:
        # Basis fixed before the run: docs/ch14/verification-run/PRE-RUN-DECISIONS.md item 3 (elapsed span).
        dev = (sim_uc14_mean_s - uc14["span_mean_s"]) / uc14["span_mean_s"]
        sim = {"simulated_mean_s": sim_uc14_mean_s, "basis": "elapsed span", "relative_difference": dev,
               "pass": abs(dev) <= 0.25,
               "relative_difference_vs_sum": (sim_uc14_mean_s - uc14["sum_mean_s"]) / uc14["sum_mean_s"]}
    else:
        sim = {"simulated_mean_s": None, "pass": None, "status": "pending: team's Innoslate run"}

    vr2_parts = {"no_request_over_110s": len(over) == 0, "p_over_le_0.1pct": p_over <= 0.001,
                 "no_response_over_512_tokens": tok_over == 0 and tok_missing == 0,
                 "simulated_within_25pct": sim["pass"]}

    result = {
        "generated_utc": datetime.now(timezone.utc).isoformat(), "dir": str(out),
        "run": {k: meta.get(k) for k in ("start_wall", "end_wall", "git_commit", "git_dirty_paths", "llm_model",
                                          "llm_runtime_url", "runtime_models", "llm_concurrent_requests",
                                          "runtime_config", "text_file", "text_file_sha256", "runs", "warmup",
                                          "fake_runtime", "benchmark_source", "snapshot_db_mtime")},
        "vr1": {"n_requests": n_req, "outcomes": dict(outcomes), "failures": failures,
                "failed_requests": failed_list, "upper_bound_95": ub,
                "per_requirement": {k: dict(v) for k, v in by_req.items()},
                "strict_per_attempt": {"n_attempts": len(ilog), "rejected": attempts_rejected,
                                       "upper_bound_95": ub_attempts},
                "live_part_pass": vr1_live_pass, "refset_tests_passed": refset_passed,
                "refset_pass": None if refset_passed is None else refset_passed == 4,
                "pass": None if refset_passed is None else (vr1_live_pass and refset_passed == 4)},
        "vr2": {"n_attempts": len(t), "mean_s": float(arr.mean()), "median_s": float(np.median(arr)),
                "p95_s_linear": p95, "p95_s_nearest_rank": nearest_rank(t, 95), "max_s": float(arr.max()),
                "max_at": {k: ilog[i_max][k] for k in ("run_id", "requirement_id", "attempt")},
                "n_over_110s": len(over), "n_timeouts": len(timeouts),
                "lognormal": {"mu": mu, "sigma": sigma, "p_over_110s": p_over,
                              "p_over_110s_95ci": [p_lo, p_hi], "bootstrap_resamples": resamples,
                              "bootstrap_seed": seed},
                "completion_tokens": {"max": max(toks_known) if toks_known else None,
                                      "mean": float(np.mean(toks_known)) if toks_known else None,
                                      "n_over_512": tok_over, "n_missing": tok_missing,
                                      "n_attempts_without_reply": n_no_reply,
                                      "n_finish_reason_length": n_length},
                "prompt_tokens_max": max(ptoks) if ptoks else None,
                "response_models": models,
                "http_round_trip_max_s": max(http_s) if http_s else None,
                "first_run": {"run_id": first_run, "phase": first_rows[0]["phase"],
                              "n_attempts": len(first_rows),
                              "mean_s": float(np.mean([float(r["seconds"]) for r in first_rows])),
                              "max_s": max(float(r["seconds"]) for r in first_rows),
                              "other_runs_mean_s": float(np.mean(rest)) if rest else None},
                "first_request": {k: earliest[k] for k in ("run_id", "requirement_id", "attempt", "seconds",
                                                            "t_entry_utc", "completion_tokens")},
                "uc14_per_comparison": uc14, "simulation": sim, "parts": vr2_parts,
                "pass": None if sim["pass"] is None else all(vr2_parts.values())},
    }
    (out / "analysis.json").write_text(json.dumps(result, indent=2, default=str))
    plot(out / "response_times.png", t, mu, sigma, p_over, meta)
    (out / "analysis.md").write_text(report(result, texts))
    return result


def plot(path, t, mu, sigma, p_over, meta):
    """(a) histogram of every attempt's response time with the fitted lognormal density, over the data's
    range; (b) P(T > t): empirical and fitted, log scale, out past the 110 s limit."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, muted, fill, grid = "#1f2328", "#6e7781", "#4c78a8", "#d0d7de"
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2), dpi=150)
    hi = max(t) * 1.1
    a1.hist(t, bins=np.linspace(0, hi, 30), density=True, color=fill, alpha=0.85, edgecolor="white",
            linewidth=0.8, label=f"measured, n = {len(t)}")
    x = np.linspace(hi / 600, hi, 600)
    pdf = np.exp(-(np.log(x) - mu) ** 2 / (2 * sigma ** 2)) / (x * sigma * math.sqrt(2 * math.pi))
    a1.plot(x, pdf, color=ink, linewidth=1.8, label=f"lognormal fit (ln s: mu {mu:.2f}, sigma {sigma:.2f})")
    a1.set_xlim(0, hi)
    a1.set_xlabel("response time per attempt (s)")
    a1.set_ylabel("density")
    a1.set_title("(a) distribution", fontsize=9, color=ink, loc="left")
    a1.legend(frameon=False, fontsize=8)

    xs = np.linspace(0, LIMIT_S * 1.1, 600)
    with np.errstate(divide="ignore"):
        sf = np.array([p_exceed(mu, sigma, v) if v > 0 else 1.0 for v in xs])
    ts = np.sort(np.asarray(t))
    emp = 1 - np.arange(1, len(ts) + 1) / len(ts)
    floor = 1e-12
    emp[-1] = np.nan  # P(T > max) = 0 has no place on a log axis; the last step ends at the max
    a2.step(np.r_[0, ts], np.r_[1, emp], where="post", color=fill, linewidth=2, label="measured (empirical)")
    a2.plot(xs, np.clip(sf, floor, 1), color=ink, linewidth=1.8, label="lognormal fit")
    a2.axvline(LIMIT_S, color=muted, linestyle="--", linewidth=1.2)
    a2.axhline(1e-3, color=muted, linestyle=":", linewidth=1.0)
    a2.text(LIMIT_S, 0.5, "110 s limit ", color=ink, fontsize=8, ha="right", va="top")
    a2.text(1, 1e-3, " 0.1%", color=ink, fontsize=8, va="bottom")
    shown = f"{p_over:.2g}" if p_over >= floor else f"< {floor:.0e} (axis floor)"
    a2.text(LIMIT_S, floor * 3, f"fit at 110 s: {shown} ", color=ink, fontsize=8, ha="right", va="bottom")
    a2.set_yscale("log")
    a2.set_ylim(floor, 1.5)
    a2.set_xlim(0, LIMIT_S * 1.1)
    a2.set_xlabel("t (s)")
    a2.set_ylabel("P(T > t)")
    a2.set_title("(b) tail against the 110 s limit", fontsize=9, color=ink, loc="left")
    a2.legend(frameon=False, fontsize=8, loc="lower left")
    for ax in (a1, a2):
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.grid(axis="y", color=grid, linewidth=0.5)
        ax.set_axisbelow(True)
    title = "VR-2: interpretation response times, every request counted"
    if meta.get("fake_runtime"):
        title += " (FAKE RUNTIME, not evidence)"
    fig.suptitle(title, fontsize=10, color=ink, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fmt_p(p):
    return "< 1e-300 (below double precision)" if p == 0 else f"{p:.3g}"


def verdict(v):
    return "pending" if v is None else ("PASS" if v else "FAIL")


def report(res, texts):
    run, v1, v2 = res["run"], res["vr1"], res["vr2"]
    u, ln, tk, sim = v2["uc14_per_comparison"], v2["lognormal"], v2["completion_tokens"], v2["simulation"]
    rc = run.get("runtime_config") or {}
    L = ["# Chapter 14 verification run: VR-1 and VR-2 analysis", "",
         f"Generated by `tools/analyze_verification.py` from `{res['dir']}` on {res['generated_utc']}.", ""]
    if run.get("fake_runtime"):
        L += ["**FAKE RUNTIME: harness self-test output, not verification evidence.**", ""]
    L += ["## Run", "",
          f"- Window (UTC): {run.get('start_wall')} to {run.get('end_wall')}",
          f"- Runs: {run.get('warmup')} warm-up + {run.get('runs')} measured; all are counted (see definitions).",
          f"- Runtime: {run.get('llm_runtime_url')}, model {rc.get('model')}, /models {run.get('runtime_models')}",
          f"- Adapter: timeout {rc.get('timeout_s')} s, max_tokens {rc.get('max_tokens')}, temperature "
          f"{rc.get('temperature')}, seed {rc.get('seed')}, concurrent requests {rc.get('concurrent_requests')} "
          f"(LLM_CONCURRENT_REQUESTS={run.get('llm_concurrent_requests')})",
          f"- Stated requirements: `{run.get('text_file')}` (SHA-256 `{run.get('text_file_sha256')}`), "
          f"{len(texts)} per run",
          f"- Code: {run.get('git_commit')}; uncommitted tracked paths: {run.get('git_dirty_paths')}",
          f"- Benchmark data: {run.get('benchmark_source')}, snapshot {run.get('snapshot_db_mtime')}", ""]

    L += ["## VR-1 (StR 5.1.1.2): criterion or no_suitable_proxy for every request", "",
          f"Sample (criterion): {VR1_SAMPLE} Statistic (criterion): {VR1_STATISTIC}", "",
          "Unit: one interpretation request (one stated requirement in one run). Failure: the final validated "
          "result has neither >= 1 valid criterion nor no_suitable_proxy = true (interpretation_failed after "
          "the product's one re-send).", "",
          "| Item | Value |", "|---|---|",
          f"| Interpretation requests | {v1['n_requests']} |",
          f"| With >= 1 valid criterion | {v1['outcomes'].get('criterion', 0)} |",
          f"| no_suitable_proxy = true | {v1['outcomes'].get('no_suitable_proxy', 0)} |",
          f"| Neither (failures) | {v1['failures']} |",
          f"| One-sided 95% Clopper-Pearson upper bound | {fmt_pct(v1['upper_bound_95'])} |",
          f"| Stricter reading: runtime replies rejected by C.1.1.2 (any attempt) | "
          f"{v1['strict_per_attempt']['rejected']} of {v1['strict_per_attempt']['n_attempts']} attempts "
          f"(upper bound {fmt_pct(v1['strict_per_attempt']['upper_bound_95'])}) |", ""]
    if v1["failed_requests"]:
        L += ["Failed requests: " + ", ".join(v1["failed_requests"]), ""]
    L += ["Per stated requirement (all runs):", "", "| Requirement | Text | criterion | no_suitable_proxy | neither |",
          "|---|---|---|---|---|"]
    for req in sorted(v1["per_requirement"], key=lambda r: int(r.split("-")[-1]) if r.split("-")[-1].isdigit() else 0):
        c = v1["per_requirement"][req]
        i = int(req.split("-")[-1]) - 1 if req.split("-")[-1].isdigit() else -1
        text = texts[i] if 0 <= i < len(texts) else ""
        L.append(f"| {req} | {text[:70] + ('...' if len(text) > 70 else '')} | {c.get('criterion', 0)} | "
                 f"{c.get('no_suitable_proxy', 0)} | {c.get('neither', 0)} |")
    refset = ("pending: WP2's run of tests/test_technical_lead.py::"
              "test_SN_TL_01_5_1_1_2_reference_set_has_criterion_or_no_proxy"
              if v1["refset_tests_passed"] is None else f"{v1['refset_tests_passed']} of 4 passed")
    L += ["", f"Criterion (verbatim): {VR1_CRITERION}", "",
          f"- Live part (n >= 150, 0 failures, upper bound <= 2%): **{verdict(v1['live_part_pass'])}** "
          f"(n = {v1['n_requests']}, failures = {v1['failures']}, upper bound = {fmt_pct(v1['upper_bound_95'])})",
          f"- Reference-set tests (4 of 4): **{verdict(v1['refset_pass'])}** ({refset})",
          f"- VR-1 overall: **{verdict(v1['pass'])}**", ""]

    first, fr = v2["first_run"], v2["first_request"]
    L += ["## VR-2 (SR 1.3.2): response time and length", "",
          "Unit: one runtime attempt (one UC.1.4 call); every attempt counted, the first run after load included. "
          "Response time = UC.1.4 call duration (prompt build + runtime round trip).", "",
          "| Statistic | Value |", "|---|---|",
          f"| Attempts (n) | {v2['n_attempts']} |",
          f"| Mean / median (s) | {v2['mean_s']:.2f} / {v2['median_s']:.2f} |",
          f"| p95 (s), linear interpolation (type 7) | {v2['p95_s_linear']:.2f} (nearest rank {v2['p95_s_nearest_rank']:.2f}) |",
          f"| Max (s) | {v2['max_s']:.2f} (run {v2['max_at']['run_id']}, {v2['max_at']['requirement_id']}, "
          f"attempt {v2['max_at']['attempt']}) |",
          f"| Attempts over 110 s (timeouts counted as over) | {v2['n_over_110s']} (timeouts {v2['n_timeouts']}) |",
          f"| Lognormal MLE, ln s | mu {ln['mu']:.4f}, sigma {ln['sigma']:.4f} |",
          f"| P(T > 110 s), lognormal | {fmt_p(ln['p_over_110s'])} ({fmt_pct(ln['p_over_110s'])}); 95% parametric "
          f"bootstrap interval [{fmt_p(ln['p_over_110s_95ci'][0])}, {fmt_p(ln['p_over_110s_95ci'][1])}] "
          f"(B = {ln['bootstrap_resamples']}, seed {ln['bootstrap_seed']}) |",
          f"| Max completion tokens | {tk['max']} (mean {tk['mean']:.1f}) |" if tk["max"] is not None
          else "| Max completion tokens | not reported by the runtime |",
          f"| Responses over 512 tokens | {tk['n_over_512']} (usage missing on {tk['n_missing']} replies; "
          f"{tk['n_attempts_without_reply']} attempts got no reply) |",
          f"| finish_reason = length (cut at max_tokens) | {tk['n_finish_reason_length']} |",
          f"| Max prompt tokens | {v2['prompt_tokens_max']} |",
          f"| Model named in the replies | {', '.join(v2['response_models'])} |",
          f"| First run ({first['phase']} run {first['run_id']}) | {first['n_attempts']} attempts, mean "
          f"{first['mean_s']:.2f} s, max {first['max_s']:.2f} s (other runs mean "
          f"{first['other_runs_mean_s'] if first['other_runs_mean_s'] is None else round(first['other_runs_mean_s'], 2)} s) |",
          f"| First request after load | {fr['requirement_id']} in run {fr['run_id']}, {float(fr['seconds']):.2f} s, "
          f"{fr['completion_tokens']} completion tokens, at {fr['t_entry_utc']} |", "",
          "UC.1.4 time per comparison (one run = one comparison), from runs.csv:", "",
          "| Measure | Mean (s) | SD (s) | Min-max (s) |", "|---|---|---|---|",
          f"| Sum of UC.1.4 call durations per run (n = {u['n_runs']}) | {u['sum_mean_s']:.2f} | {u['sum_sd_s']:.2f} | "
          f"{u['sum_min_s']:.2f}-{u['sum_max_s']:.2f} |",
          f"| Elapsed UC.1.4 span per run (calls overlap at concurrency {rc.get('concurrent_requests')}) | "
          f"{u['span_mean_s']:.2f} | {u['span_sd_s']:.2f} | - |",
          f"| Per request (attempt) | {u['per_request_mean_s']:.2f} | "
          f"{u['per_request_sd_s'] if u['per_request_sd_s'] is None else round(u['per_request_sd_s'], 2)} | - |", "",
          f"Value for the team's Innoslate UC.1.4 duration (measured, per comparison): Normal(mean "
          f"{u['span_mean_s']:.2f} s, SD {u['span_sd_s']:.2f} s) on the elapsed-span basis, which the "
          f"comparison below uses (PRE-RUN-DECISIONS.md item 3, fixed before the run); sum basis Normal("
          f"{u['sum_mean_s']:.2f} s, {u['sum_sd_s']:.2f} s) for reference.", ""]
    if sim["simulated_mean_s"] is None:
        sim_line = "pending: team's Innoslate run"
    else:
        sim_line = (f"simulated {sim['simulated_mean_s']:.2f} s vs measured {u['span_mean_s']:.2f} s (elapsed span): "
                    f"{sim['relative_difference'] * 100:+.1f}% ({sim['relative_difference_vs_sum'] * 100:+.1f}% "
                    f"against the summed call time)")
    p = v2["parts"]
    L += [f"Criterion (verbatim): {VR2_CRITERION}", "",
          f"- No request over 110 s: **{verdict(p['no_request_over_110s'])}** (max {v2['max_s']:.2f} s, "
          f"{v2['n_over_110s']} over)",
          f"- P(T > 110 s) <= 0.1%: **{verdict(p['p_over_le_0.1pct'])}** (point estimate {fmt_p(ln['p_over_110s'])}; "
          f"bootstrap 97.5th percentile {fmt_p(ln['p_over_110s_95ci'][1])})",
          f"- No response over 512 tokens: **{verdict(p['no_response_over_512_tokens'])}** (max {tk['max']}, "
          f"{tk['n_over_512']} over, {tk['n_missing']} replies without usage)",
          f"- Simulated mean within ±25% of measured mean: **{verdict(p['simulated_within_25pct'])}** ({sim_line})",
          f"- VR-2 overall: **{verdict(v2['pass'])}**", "",
          "![response times](response_times.png)", "",
          "## Methods", "",
          "- Clopper-Pearson: 0 failures gives 1 - 0.05^(1/n); otherwise the p with P(X <= x; n, p) = 0.05, "
          "found by bisection on the binomial CDF (log-space sum).",
          "- p95: numpy.percentile default (linear interpolation, Hyndman-Fan type 7); nearest rank alongside.",
          "- Lognormal: MLE on ln t (divisor n); P(T > 110 s) = 1 - Phi((ln 110 - mu)/sigma). Interval: parametric "
          "bootstrap, resamples of size n from the fitted lognormal, refitted, 2.5th-97.5th percentiles. Response "
          "times differ by requirement (reply length), so the single lognormal is an approximation of a mixture.",
          "- Every request is counted, the warm-up run included (VR-2 'every request counted (including the "
          "first after the model is loaded)'); VR-1 uses the same live run.", ""]
    return "\n".join(L)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("dir", nargs="?", type=Path, default=DEFAULT_DIR)
    p.add_argument("--sim-uc14-mean-s", type=float, help="Innoslate simulated mean UC.1.4 time per comparison (s)")
    p.add_argument("--refset-passed", type=int, choices=range(0, 5), metavar="K",
                   help="reference-set tests passed (of 4), from WP2's run")
    p.add_argument("--bootstrap", type=int, default=2000)
    p.add_argument("--seed", type=int, default=5151)
    p.add_argument("--selftest", action="store_true")
    args = p.parse_args(argv)
    if args.selftest:
        return selftest()
    res = analyze(args.dir, args.sim_uc14_mean_s, args.refset_passed, args.bootstrap, args.seed)
    v1, v2 = res["vr1"], res["vr2"]
    print(f"VR-1: {v1['n_requests']} requests, {v1['failures']} failures, upper bound "
          f"{fmt_pct(v1['upper_bound_95'], 3)}; live part {verdict(v1['live_part_pass'])}, overall {verdict(v1['pass'])}")
    print(f"VR-2: n {v2['n_attempts']}, max {v2['max_s']:.2f} s, p95 {v2['p95_s_linear']:.2f} s, "
          f"P(T>110) {fmt_p(v2['lognormal']['p_over_110s'])}, max tokens {v2['completion_tokens']['max']}, "
          f"UC.1.4/comparison elapsed {v2['uc14_per_comparison']['span_mean_s']:.2f} s (SD "
          f"{v2['uc14_per_comparison']['span_sd_s']:.2f}); overall {verdict(v2['pass'])}")
    print(f"wrote {args.dir / 'analysis.md'}, analysis.json, response_times.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
