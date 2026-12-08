# ADR-0023: SCENARIO_01 uses live metrics (SPEC 5 Q12)

Status: Accepted (Khai Xin Kuan, 2026-12-07)

Traces to SN-TL-05 (5.1.4.1), SN-TL-09 (5.1.3.2) through the walking-skeleton tests; answers
SPEC section 5 Q12. No contract change.

## Context

SCENARIO_01 ("very long technical reports; factual reliability and reasoning across the
whole document") put weight 0.4 on `aa_omniscience_index` and 0.4 on `aa_lcr_v1_1_percent`.
Neither has a live source: the Artificial Analysis API does not publish AA-Omniscience
(SPEC 2), and AA-LCR left the free API on 2026-11-04. In api mode, the default, both are gaps
for all 14 models, so 80% of the weight scored 0 and SCENARIO_01 was ranked on price and
speed alone (every model near 0.2).

## Decision

- `factual_reliability` uses `intelligence_index` (unit `index`); `long_context_reasoning`
  uses `context_window` (unit `tokens`). Weights, operators and the other two criteria are
  unchanged.
  - Rejected: entering the two scores by hand from the web pages (28 figures to keep fresh
    every 90 days), and keeping them for file mode only (api mode stays wrong).
- The expected output is rewritten to the new criteria (deviation log T-13). On the sample
  data the order becomes Claude Sonnet 5.5 (0.881), Fable 5.1 (0.784), Haiku 5.5 (0.553), with
  no pair flipping under a ±10% weight change. Decision confidence is "moderate", because both
  metrics are stand-ins.
- `aa_omniscience_index` and `aa_lcr_v1_1_percent` stay in the benchmark map and the known
  metrics list: file mode still has their figures, and removing them is a separate decision
  (Innoslate item 15).

## Consequences

- Both stand-ins are weak: general capability is not factual reliability, and context size is
  not reasoning over a long document. The record's limitations say so.
- On the sample data all three models have a 1M-token context, so that criterion does not
  separate them; on the live 14 it does.
- Earlier demo results for SCENARIO_01 (walkthroughs, demo-uc1 O2, measured behavior) stay
  as dated history.
