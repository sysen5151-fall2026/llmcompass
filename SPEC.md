# SPEC - LLM Compass

All build prompts should start from this file. If something here is wrong, fix it
here first and then re-prompt.

Based on:
- Stakeholder Needs and Requirements Definition report (Project Task 2):
  effective needs (Tables 7-8), requirement traces (Table 10), MOEs (Table 11)
- Innoslate stakeholder requirements, section 5
- OpsCon in the README
- docs/context.md
- docs/walking-skeleton.md
- System Requirements Definition report (Project Task 3): system requirements
  1.1.1-1.4.1 generated in Innoslate from the IDEF0-A0 of F.1 (section 6)

Need IDs (SN-TL-xx, SN-PO-xx) are the effective needs from report section 2.5.3.
Technical Lead = Alex Chen, Product Owner = Maya Patel. Each need lists the
primitive needs (PN) and CTQs it came from. StR IDs are the Innoslate numbers.

There are no REQ-xxx IDs. When code or a commit cites a requirement, use the StR
ID with its need, e.g. `# SN-TL-03 / 5.1.2.2`. Only these IDs count as traced.

Test names use the need ID + StR ID, e.g.
`test_SN_TL_03_5_1_2_2_stale_after_90_days`. If a StR traces to more than one need,
its test name uses the first need listed.

MOE targets and verification methods (T = test, I = inspection, A = analysis,
D = demonstration) are from report Table 11.

System requirements (section 6) keep their Innoslate numbers. Cite them as
`SR 1.1.5`, and name their tests `test_SR_1_1_5_<what it checks>`
(tests/test_system_requirements.py). Each one traces up to the StR IDs in its
row, so `SR 1.1.5` and `SN-TL-01 / 5.1.1.1` are both valid citations. Requirements verified by
demonstration are checked from timed walkthroughs (see section 4), not unit tests.

## 1. Needs and acceptance criteria

### Technical Lead

#### SN-TL-01 (from PN-TL-01, 05; CTQ-04, 05)
"The Technical Lead needs to compare candidate models against the application's
actual requirements rather than general-purpose benchmark scores."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.1.1.1 | Accept requirements in natural-language text | 100% accepted without reformatting / T | Non-empty text is accepted and gets a requirement ID. Empty/whitespace input is rejected. |
| 5.1.1.2 | At least one measurable criterion per requirement, or report no suitable proxy | 100% / T | Every result in the reference set has at least 1 criterion or `no_suitable_proxy = true`. None have neither. |
| 5.1.1.3 | Proxy-strength rating for every criterion | 100% / T | Every criterion has `proxy_strength` of strong, moderate, or weak. |
| 5.1.1.4 | Let the Technical Lead accept, reject or amend each proposed criterion before ranking (OpsCon; UC.1.6-UC.1.9; team 2026-12-07, ADR-0025) | 100% of confirmed mappings / T | The ranking and the decision record use exactly the confirmed mapping: a rejected criterion is absent, an amended criterion has the threshold, designation and weight the Technical Lead set, and an accepted one is as proposed. |

#### SN-TL-02 (from PN-TL-07; CTQ-03)
"The Technical Lead needs to know the origin of every piece of evidence used in a
comparison."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.1.2.1 | Show source and collection date for every figure in a ranking | 100% / I | Every figure in the ranking output has a non-null `source_id` and `collection_date`. |

#### SN-TL-03 (from PN-TL-02; CTQ-02)
"The Technical Lead needs to know whether the evidence underlying a comparison is
still current."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.1.2.2 | Flag figures older than 90 days as stale | 90 days / T | Figure dated 91 days ago is stale. Figure dated 90 days ago is not. |

#### SN-TL-04 (from PN-TL-09; CTQ-01, 04)
"The Technical Lead needs to see which stated requirements drove each candidate's
position in the ranking."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.1.3.1 | Report each criterion's contribution to each candidate's position | 100% of ranked candidates / I | Each ranked candidate has one contribution entry per weighted criterion. |

#### SN-TL-05 (from PN-TL-10; CTQ-09)
"The Technical Lead needs to know whether a different weighting of priorities would
change the recommendation."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.1.4.1 | Find every candidate pair whose order flips under +/-10% change in any one weight | +/-10% on any single weight / A | On a fixture with a known answer, the reported pairs match exactly what you get by changing each weight -10% and +10% one at a time. |

#### SN-TL-06 (from PN-TL-04; CTQ-06)
"The Technical Lead needs to revisit a completed selection when a new model is
released, without repeating the original analysis."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.1.3.3 | Store each decision record | 100% retrievable after session ends / T | A stored record pulled back by ID matches the original, including after the app restarts. |
| 5.1.5.1 | Retrieve a stored decision record on request | 100% / T | Existing ID returns the record. Unknown ID returns a not-found error. |
| 5.1.5.2 | Updated ranking from a stored record + current data | <= 10 min operator effort / D | Re-run uses current data without re-entering requirements. Every logged `rerun` walkthrough is 10 min or less. |

#### SN-TL-07 (from PN-TL-06; CTQ-07)
"The Technical Lead needs to reconcile the competing positions of the Application
Developer, Budget Owner, and Compliance Officer into a single decision."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.1.6.1 | Mark each criterion hard or weighted, with a weight for weighted ones | 100% / T | Criterion accepts `hard` or `weighted`. Weighted with no weight is rejected. |
| 5.1.6.2 | Remove every candidate failing a hard constraint, regardless of score | 100% / T | In a fixture where the top-scoring candidate fails a hard constraint, it is not in the ranking. |
| 5.1.6.3 | Report which constraint removed each excluded candidate (also SN-TL-09) | 100% / T | Each excluded candidate lists at least one failed constraint ID. |

#### SN-TL-08 (from PN-TL-08; CTQ-08)
"The Technical Lead needs to reduce the repetitive manual effort of gathering and
cross-referencing model information."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.3.1.1 | Complete comparison of at least 10 candidates | <= 30 min operator effort / D | Comparison handles 10+ candidates. Every logged `full_comparison` walkthrough is 30 min or less. |

#### SN-TL-09 (from PN-TL-03; CTQ-01)
"The Technical Lead needs to explain and defend the selection in a technical review
months after it was made."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.1.3.2 | Decision record with requirements, mapping, weights, evidence + provenance, ranking, sensitivity, model selection | 100% of selections have all 7 / T | Every completed selection produces a record with all 7 sections filled in, and every evidence item has a source and date. |
| 5.1.3.3 | Store each decision record | see SN-TL-06 | |
| 5.1.3.4 | Export each stored decision record as a file the Technical Lead can attach to design documentation (OpsCon; UC.1.19; team 2026-12-07, ADR-0022) | 100% of stored records / T | From the result page, the Technical Lead downloads a JSON file that is the stored record unchanged: all 7 sections, and every evidence item has a source and date (SR 2.1.5). An unknown record ID gives no file. |
| 5.1.6.3 | Report exclusions | see SN-TL-07 | |

### Product Owner

#### SN-PO-01 (from PN-PO-01, 03; CTQ-10, 13)
"The Product Owner needs the consequences of a model choice expressed in business
terms rather than benchmark scores."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.2.2.1 | Trade-off summary for the top 3 candidates in cost, capability, and risk terms only, with no benchmark names or metric IDs (also SN-PO-03, SN-PO-07) | (a) >= 3 summaries, (b) 0 restricted terms / T; (c) <= 1 clarification question per summary / D | (a) Top 3 each have a summary. (b) No summary contains a term from the restricted vocabulary (every `benchmark_id` plus the field names in section 2). (c) Checked in the Product Owner review session, not in CI. |

#### SN-PO-02 (from PN-PO-02; CTQ-11)
"The Product Owner needs to see how cost behaves as usage grows."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.2.1.1 | Monthly cost per candidate over volumes covering at least 2 orders of magnitude | >= 2 orders of magnitude / T | At 100 and 10,000 requests/day, every candidate gets a monthly USD cost that matches the formula in section 2 within $0.01. |

#### SN-PO-03 (from PN-PO-09; CTQ-13)
"The Product Owner needs an explicit statement of what the organization gains and
gives up by choosing one model over another."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.2.2.1 | see SN-PO-01 | | Each top-3 summary states at least one gain and one thing given up compared to each of the other two. |

#### SN-PO-04 (from PN-PO-04, 07; CTQ-12)
"The Product Owner needs business risks - vendor dependence, switching cost, output
inconsistency - surfaced before development is committed."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.2.3.1 | Report vendor dependence, switching cost, deprecation risk per candidate | 100% of ranked candidates / I | All three fields are non-null for every ranked candidate. Scale: low / medium / high, or unknown when the data has no value (team, 2026-12-07; section 5 Q8). |
| 5.2.3.2 | Report output consistency per candidate | 100% of ranked candidates / I | The field is non-null for every ranked candidate: the stored `output_consistency` percentage, or `unknown` when none is entered, with a plain-language basis like 5.2.3.1's (team, 2026-12-07; ADR-0013). |

Output consistency (5.2.3.2) is measured outside the LLM Compass (share of matching answers
when a reference prompt set is run repeatedly) and entered by hand (section 2).

#### SN-PO-05 (from PN-PO-06; CTQ-09, 11)
"The Product Owner needs to know whether the recommendation still holds if cost,
usage, or product priorities change."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.1.4.1 | see SN-TL-05 | | Covers priority (weight) changes only. |
| 5.2.5.1 | Find every candidate pair whose order flips when one candidate's input or output price changes by ±10% (team 2026-12-07, ADR-0024) | ±10% on any single candidate's price / A | On a fixture with a known answer, the reported pairs match exactly what you get by changing each candidate's input price and output price by -10% and +10%, one at a time, and re-ranking. With no weighted criterion on a price, no pair is reported. |

Usage volume cannot change the ranking: criteria score per-token prices, and a change in
volume scales every candidate's cost by the same factor (team 2026-12-07, ADR-0024).

#### SN-PO-06 (from PN-PO-08; CTQ-14)
"The Product Owner needs to avoid paying for capability the customer will not
notice."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.2.4.1 | Flag candidates that exceed every capability requirement, with cost premium over the cheapest candidate that meets all requirements | 100% identified with premium / T | In a fixture, those candidates are flagged and premium = their monthly cost minus the cheapest passing candidate's monthly cost. A candidate that only meets the thresholds is not flagged. |

#### SN-PO-07 (from PN-PO-05; CTQ-10)
"The Product Owner needs to judge the recommendation without acquiring LLM expertise
of her own."

| StR | Requirement | MOE / method | Acceptance criterion |
|---|---|---|---|
| 5.2.2.1 | see SN-PO-01 | | Same tests as SN-PO-01. |

### Stakeholder requirements added in the System Analysis (Week 12)

Verbatim from the Innoslate ORD export of 2026-11-22 (`ORD.csv`). The team added them while
tracing the runtime trade study's evaluation criteria (EC.5 and EC.1). Neither has a
stakeholder need (SN) or an MOE/method yet: the export has no such columns.

| StR | Requirement | Rationale (Innoslate) | Traced from |
|---|---|---|---|
| 5.3.2.1 | Interpret requirements whenever a comparison is run: "The Technical Lead shall be able to have requirements interpreted whenever they run a comparison, without depending on a specific team member's machine." | Technical Lead needs the tool available when a selection decision is due. | EC.5 Availability. **Known gap (team, 2026-11-22):** not met by the selected local runtime, which runs on one team machine (ADR-0009, risk R2). |
| 5.4.1.1 | Keep requirement text in approved environments: "The stakeholder requirement text that LLM Compass interprets shall not leave environments approved by the Compliance Officer." | Raised by the Compliance Officer (C.4): customer and company data must not be sent to unapproved third parties. | EC.1 Data locality; SR 2.2.1 |

## 2. Data contract - Benchmark Data Sources (C.7)

Covers UC.1.10 (request model data) and UC.1.11 (model spec + benchmark data).

Source: increment 1 is manual entry. Increment 2 is automated pulls, merged by
`model_id` (sources picked 2026-10-23):
- Artificial Analysis data API: prices, benchmark scores, latency. The free tier
  requires attribution to artificialanalysis.ai.
- models.dev (public, no key): context window. OpenRouter's model list is the
  fallback when models.dev has no entry. For open-weight models with no vendor
  entry, the figure comes from a named host, and its `source_id` says so.
- Manual entry: fields no API publishes (data residency, data retention,
  deprecation date, output consistency), in `sample_data/manual_entries.json`, one sourced figure or a
  recorded gap per model. Residency and retention describe the vendor's first-party
  API; an open-weight model with no first-party API is a gap (team, 2026-10-28).
- Benchmark ids map to source fields in `sample_data/benchmark_map.json` (data, not
  code; team, 2026-10-28), so the vocabulary stays stable if a source renames a key.

The catalog is the 14 models in `sample_data/model_sources.json` (10 vendors).
`api_host` (5.2.3.1 switching cost) and `output_consistency` (5.2.3.2) are reported only: neither is a known metric (section 3),
so no criterion uses them (team, 2026-12-07; ADR-0013, ADR-0014).
Benchmarks are the ones the Artificial Analysis API returns. AA-Omniscience is
dropped (2026-10-23): the API doesn't publish it.

Every value is stored as a "figure" so the source stays attached to it (5.1.2.1):

| Field | Type | Notes |
|---|---|---|
| value | number, string, or list of strings | |
| unit | string | a unit code: the Unit column below, or the benchmark's unit in `benchmark_map.json` (Ch. 13 INT-04) |
| note | string | optional; the source's own wording, e.g. "default retention of API inputs and outputs" |
| source_id | string | URL or citation, required |
| collection_date | date (YYYY-MM-DD) | required |
| stale | bool | true if older than 90 days (5.1.2.2) |

Candidate model fields:

| Field | Type | Unit | Required |
|---|---|---|---|
| model_id | string | | yes |
| vendor | string | | yes |
| model_name | string | | yes |
| input_price | figure | USD per 1M input tokens | yes |
| output_price | figure | USD per 1M output tokens | yes |
| context_window | figure | tokens | yes |
| latency_p50 | figure | seconds | no |
| data_residency | figure | ISO 3166-1 alpha-2 (a list of country codes; `EU` is the exceptionally reserved code for a vendor that publishes only "hosted in the EU", team 2026-10-30) | no |
| data_retention | figure | days | no |
| deprecation_date | figure | date | no |
| output_consistency | figure | percent (0-100; a value outside 0-100 is recorded as a gap; ADR-0013) | no |
| api_host | string | (the vendor's first-party hosted API that serves the model, the `host` of its manual entry; absent when it has none, e.g. an open-weight model; ADR-0014) | no |
| benchmarks | list of {benchmark_id, score} | score unit given per benchmark | no |

The operator also enters `requests_per_day`, `input_tokens_per_request`, and
`output_tokens_per_request` for the cost calculation (5.2.1.1):

```
monthly_cost_usd = requests_per_day * 30
                 * (input_tokens_per_request * input_price
                  + output_tokens_per_request * output_price) / 1,000,000
```

Refresh: increment 1 updates when the operator enters or edits data. Increment 2
pulls on demand (team, 2026-10-28): the sources are queried only when the operator
asks for fresh data. Between pulls, ranking uses the last stored snapshot, each figure
with its date. Stale flag applies either way.

Known models (SR 1.4.1.8, 2026-11-22): each successful pull also stores every model the
Artificial Analysis response lists (about 720), not only the 14 in the catalog. For each one it
stores `name`, `slug`, `vendor` (`model_creator.name`) and `intelligence_index` (null when not
measured). This list only names models; it is never ranked. The refresh also reports the
catalog gap: of the top-20 listed models by intelligence index, those not in the catalog
(R4 indicator, docs/risks.md). A model's effort or mode variants, such as "(High)" or "(Max)",
count once under the base name, and a variant of a catalog model is not a gap. If no pull has stored the list, there is no known-models list
and the catalog check reports that it could not run.

Missing values:
- Missing data for a weighted criterion: candidate scores 0 on it and the gap is
  shown in the rationale. Never filled in silently.
- Missing data for a hard constraint: candidate is excluded with reason
  `missing_data:<field>`. (Need team sign-off on this.)
- A figure with no source_id or collection_date is rejected at entry.
- Valid threshold ranges (CR 1.4.2 second sentence, Ch. 13 INT-11): `input_price`,
  `output_price`, `latency_p50` and `data_retention` are 0 or more; `context_window` is 1 or more;
  `data_residency` codes are two capital letters (ISO 3166-1 alpha-2, or `EU`); a benchmark's
  range is its `range` in `benchmark_map.json` (index 0-100, AA-Omniscience -100 to 100, % 0-100,
  seconds and tokens per second 0 or more).
- A figure whose unit is not its field's unit code is rejected at entry (refresh or seed) and
  becomes a gap with that reason. Only codes are stored. Any explanation goes in `note`
  (Ch. 13 INT-04, ADR-0012).

Source unavailable: rank using the last stored figures, each shown with its date
and stale flag. No value is shown without a date. If nothing is stored at all,
show "no model data available" and don't rank.

## 3. Model contract - Language model runtime (C.8)

Local model via LM Studio (ADR-0001; selected by the Week 12 trade study, ADR-0009). Covers UC.1.3 (submit requirement) and UC.1.4
(proposed criteria).

What it's asked to do: for one requirement, propose measurable criteria that stand
in for it, each with a proxy-strength rating. If nothing published fits, say so
instead of using a weak proxy (OpsCon 4.4).

Request:

```json
{ "requirement_id": "string", "text": "string" }
```

Response:

```json
{
  "requirement_id": "string",
  "no_suitable_proxy": false,
  "criteria": [
    {
      "criterion_id": "string",
      "metric": "section 2 field name or known benchmark_id",
      "operator": ">= | <= | == | in",
      "threshold": "number | string | list | null",
      "unit": "string",
      "proxy_strength": "strong | moderate | weak",
      "category": "capability | cost | compliance | other",
      "rationale": "string"
    }
  ]
}
```

Valid only if:
- `requirement_id` is the same as the request's
- either `criteria` has 1+ entries, or `no_suitable_proxy` is true and `criteria`
  is empty, never both
- every `metric` exists in section 2
- a non-null `threshold` is inside its metric's valid range (section 2; CR 1.4.2, Ch. 13 INT-11)
- a criterion with a non-null `threshold` has its metric's unit code as `unit` (section 2:
  the Unit column, or the benchmark's unit), or a blank unit, which means the metric's unit
  and is filled in with the code. A null threshold's unit is not checked (Ch. 13 INT-03,
  ADR-0012)
- each `threshold` fits its `operator`: `in` takes a list; `>=` and `<=` take a
  number, a `YYYY-MM-DD` date, or null; `==` takes a number, string, or null
- `proxy_strength` is strong, moderate, or weak
- no other keys, in the response or in a criterion (Ch. 13 INT-09, ADR-0012)

(The ID match, "never both", and operator/threshold rules were confirmed by the
team on 2026-10-25.)

`category` is used by 5.2.4.1 to tell capability criteria apart from cost and
compliance ones.

If the response is bad (not JSON, wrong schema, unknown metric, or timeout - limit
below), retry once. If it fails again, mark the requirement `interpretation_failed`
and let the Technical Lead enter criteria by hand. Don't drop the requirement and
don't make up criteria.

The retry is a feedback retry (Ch. 13 INT-08, ADR-0012). The runtime is repeatable
(temperature 0, fixed seed; SR 2.1.3), so re-sending the same request gets the same bad
reply. When the reply was a JSON object rejected for its content, the re-send's prompt
ends with the validator's problem. When there was no reply (timeout, unreachable, not
JSON), the request is re-sent unchanged. The request stays `{requirement_id, text}`. The
same input still gives the same replies, so SR 2.1.3 holds.

Operators by the metric's value type (Ch. 13 INT-05, ADR-0012). This rule is checked on the
confirmed mapping (C.1.1.4), so the Technical Lead can correct a proposed threshold on review:

| Value type | Metrics | Operators and threshold |
|---|---|---|
| number | prices, `context_window`, `latency_p50`, `data_retention`, every benchmark | `>=`, `<=`, `==` with a number or null |
| list | `data_residency` | `in` with a list of country codes |
| date | `deprecation_date` | `>=`, `<=`, `==` with a `YYYY-MM-DD` date or null; compared in date order |

`==` with a null threshold is valid on every metric.

All proposed criteria need Technical Lead confirmation (UC.1.9) before ranking. A weighted
criterion's weight is a number from 0 to 100 (swing-weight scale; Ch. 13 INT-10, ADR-0012).

### Adapter (Lab Manual 8.5, 2026-11-03)

`backend/provide_requirement_interpretation/` (C.8 adapter), specified before it was
generated:

| Item | Value |
|---|---|
| Runtime | LM Studio (Bionic app), OpenAI-compatible `POST {LLM_RUNTIME_URL}/chat/completions` |
| Model | **Pinned model identifier (ADR-0009):** Qwen2.5 7B Instruct 1M, GGUF Q4_K_M (`lmstudio-community/Qwen2.5-7B-Instruct-1M-GGUF`, file `Qwen2.5-7B-Instruct-1M-Q4_K_M.gguf`), `LLM_MODEL=qwen2.5-7b-instruct-1m`. This is the build the Week 12 trade study measured (150 requests, 2026-11-16). A reply whose `model` field names any other model is not accepted (see "Not the required schema"), because LM Studio answers an unknown model name with whatever model it has loaded (SR 2.1.3, SR 2.3.1). The check is on the identifier only: the quantization is fixed by what the team downloads, not checked at run time. |
| Endpoint | `LLM_RUNTIME_URL`, default `http://127.0.0.1:1234/v1`. Any host other than `localhost`, `127.0.0.1` or `::1` raises ValueError before anything is sent (SR 2.2.1, SR 2.4.1). |
| Prompt template | `prompt_template.txt`: the allowed metrics (the section 2 fields plus `benchmark_map.json` ids, with their unit codes), the response rules above, and the request's `requirement_id` and `text` unaltered. On a feedback retry, one paragraph is appended: "Your previous reply for this requirement was rejected: <problem>. Reply again with one JSON object that follows every rule above." (INT-08) |
| Parameters | `temperature` 0 and `seed` 5151 (repeatable, SR 2.1.3); `stream` false |
| Response schema | The response above, sent as `response_format` `json_schema` (strict) with `additionalProperties: false` at both levels (INT-09), so the runtime constrains its output to that shape |
| Timeout | **110 s (settled, ADR-0009).** About 3x the slowest measured call (36.3 s, cold, 2026-11-03). The 150 measured calls on the pinned model took at most 18.1 s. |
| Token limit | **`max_tokens` 512 (fixed by SR 1.3.2: "responses limited to 512 tokens", Innoslate export 2026-11-22).** The pinned model's largest measured reply is 301 tokens (`docs/validation/measured-behavior/token_probe.txt`), 1.7x below the limit. |
| Concurrent requests | **1 by default (sequential, the configuration the trade study measured).** `LLM_CONCURRENT_REQUESTS` in `.env` (1-8; anything else is 1) lets F.1.1 send that many interpretation requests at once (SR 2.1.1, SR 1.3.2). Nothing else changes: one request per stated requirement, each reply validated against its own request, the retry-once rule per requirement, and the mapping presented in input order. Measured on the team machine (M2 Pro, LM Studio, pinned model, 2026-11-28, the five-requirement measurement scenario, `docs/validation/concurrent-interpretation.txt`): sequential 41.8 s and 42.7 s, four at once 26.7 s and 24.4 s, the same mapping in all four runs. Requests above LM Studio's own parallel limit wait in LM Studio, and that wait counts towards the 110 s timeout; the slowest request at four at once took 30.0 s. |
| Not the required schema | Timeout, unreachable runtime, non-JSON or a non-object reply, or a reply whose `model` field names a model other than `LLM_MODEL` (ADR-0009): returns `None`. A JSON object is returned as is, and F.1.1 `validate_interpretation` applies the validity rules above. Either way F.1.1 retries once, then marks `interpretation_failed` (SR 1.3.2, SR 1.1.4). The retry is a feedback retry for a rejected JSON object and an unchanged re-send for `None` (INT-08). |

Measurements (2026-11-03, MacBook, LM Studio, the 4 sample scenarios in
`sample_data/user_inputs.json`, two rounds each):

| Scenario | Round 1 (s, cold) | Round 2 (s) | Completion tokens | Prompt tokens | Valid |
|---|---|---|---|---|---|
| SCENARIO_01 | 27.3 | 15.0 | 93 | 492 | yes |
| SCENARIO_02 | 36.3 | 25.8 | 159 | 498 | yes |
| SCENARIO_03 | 33.4 | 26.7 | 165 | 489 | yes |
| SCENARIO_04 | 17.8 | 15.5 | 95 | 491 | yes |

The slowest call was 36.3 s, so the timeout is 110 s. The largest reply was 165
tokens, so `max_tokens` was 512. Both were provisional until the Week 12 runtime trade
study (Form report §2.3.1). They are also the first values for SR 1.3.2's MOP
("interpretation response time per requirement", target to be set after the local
runtime is benchmarked), which the team still has to set as a target.

Settled by the Week 12 runtime trade study (Lab Manual 11.2, ADR-0009, 2026-11-22):
the local runtime (Alternative A) was selected over a hosted commercial API
(Alternative B) by swing weight, 75.0 to 55.9. The pinned model was measured on
2026-11-16 (`docs/validation/measured-behavior.md`): 150 requests, mean 7.01 s, max
18.1 s, 150 of 150 valid on the first attempt; largest reply 301 tokens. So the
timeout stays 110 s and `max_tokens` stays 512. Both are set by SR 1.3.2's statement
in Innoslate ("within 110 s per interpretation request, with responses limited to 512
tokens"), so they are no longer provisional.

## 4. Test interface (provisional)

The Lab 4 tests in `tests/` call these functions. The names are placeholders until
the interface contract in Chapter 7. A test fails with `not implemented: <name>`
until its function exists.

| Function | Module | StRs |
|---|---|---|
| `receive_requirements(text) -> {"requirement_id"}` | provide_llm_selection_decision_support | 5.1.1.1 |
| `submit_requirements({"requirement_id", "text"}) -> model contract response` | provide_requirement_interpretation | 5.1.1.2 |
| `validate_interpretation(response) -> bool` | provide_llm_selection_decision_support | 5.1.1.2, 5.1.1.3 |
| `is_stale(collection_date, today) -> bool` | provide_llm_selection_decision_support | 5.1.2.2 |
| `rank(candidates, criteria, today) -> {"ranked", "excluded"}` | provide_llm_selection_decision_support | 5.1.2.1, 5.1.3.1, 5.1.6.2, 5.1.6.3, 5.3.1.1 |
| `unstable_pairs(candidates, criteria, today) -> set of frozenset pairs` | provide_llm_selection_decision_support | 5.1.4.1 |
| `generate_decision_record(selection) -> record` | provide_llm_selection_decision_support | 5.1.3.2 |
| `store_decision_record(record) -> id`, `retrieve_decision_record(id)` | provide_llm_selection_decision_support | 5.1.3.3, 5.1.5.1 |
| `rerun_decision(record_id, candidates, today) -> {"ranked", "excluded", "presented", "selection_rationale", "decision_basis", "previous_record"}` (stores nothing; UC.8.2-UC.8.9) | provide_llm_selection_decision_support | 5.1.5.2 (SR 1.4.1.9) |
| `record_rerun_decision(rerun_result, model_selection) -> record` (UC.8.10-UC.8.11) | provide_llm_selection_decision_support | 5.1.5.2 (SR 1.4.1.9) |
| `request_rerun_evidence(record_id) -> data request` | provide_llm_selection_decision_support | 5.1.5.1, 5.1.5.2 (SR 1.4.1.9) |
| `validate_criterion(criterion)` (raises ValueError) | provide_llm_selection_decision_support | 5.1.6.1 |
| `monthly_cost(candidate, requests_per_day, input_tokens, output_tokens) -> float` | provide_llm_selection_decision_support | 5.2.1.1 |
| `tradeoff_summaries(result) -> {model_id: {other_id: {"gains", "gives_up"}}}` | provide_llm_selection_decision_support | 5.2.2.1 |
| `risk_report(candidate, *, catalog=None, today=None) -> {"vendor_dependence", "switching_cost", "deprecation_risk", "answer_consistency", "basis"}` (`answer_consistency` added 2026-12-07, ADR-0013: the 5.2.3.2 value, from the `output_consistency` figure; named apart from it because SPEC 2 field names are restricted terms under SR 2.1.6) | provide_llm_selection_decision_support | 5.2.3.1, 5.2.3.2 |
| `over_capability(result, candidates, criteria, usage) -> {model_id: premium_usd}` | provide_llm_selection_decision_support | 5.2.4.1 |

Operator-effort criteria (5.1.5.2, 5.3.1.1) are checked from timed walkthroughs
logged in `docs/validation/walkthroughs.csv` (`date,operator,scenario,minutes`,
where scenario is `rerun` or `full_comparison`). The test fails until there's at
least one trial of each and every trial is within its limit.

## 5. Open questions

Trace gaps:

1. SN-PO-04: "output inconsistency" has no StR. 5.2.3.1 only covers vendor
   dependence, switching cost, and deprecation.
   **Answered 2026-12-07 (team):** StR 5.2.3.2, from a hand-entered `output_consistency`
   figure (section 2; ADR-0013).
2. SN-PO-05: 5.1.4.1 only varies weights. Nothing checks whether the ranking holds
   when usage volume or prices change. **Answered (team, 2026-12-07; ADR-0024):** new
   StR 5.2.5.1 varies each candidate's input and output price by the sensitivity-policy
   factors, one at a time. Volume needs no check: it cannot change the ranking.
3. In the OpsCon but no StR yet: accept/reject/amend the proposed criteria
   (UC.1.6/UC.1.9) and export the decision record. ("Show what changed on a re-run" is
   answered by UC.8 and SR 1.4.1.9, team 2026-12-02: the previous and new rankings side by
   side, each changed model marked.) Export is answered by StR 5.1.3.4 (team 2026-12-07,
   ADR-0022): the stored record downloads as a JSON file from the result page, and UC.1.19
   uses the existing Decision record output (SR 1.2.2). Accept/reject/amend is answered by StR
   5.1.1.4 (team 2026-12-07, ADR-0025), already built as the mapping review page (SR 1.1.1, CR 1.1.1).

Ambiguities:

4. 5.1.1.3: the strong/moderate/weak scale is a placeholder. Confirm it.
5. 5.1.4.1: is +/-10% relative (w x 1.1) or absolute (w + 0.10)? Do weights get
   renormalized? Changes which pairs count as unstable. Tests assume relative.
6. 5.1.5.2 and 5.3.1.1: how many walkthrough trials, who runs them, and starting
   from what state?
7. 5.2.2.1: the restricted vocabulary list needs an owner (report 3.3 says the team
   maintains it). Right now it's every `benchmark_id` + the section 2 field names.
   **Answered 2026-12-07 (team):** that list is the restricted term list for SR 2.1.6.
8. 5.2.3.1 has no units, scale, or data source for vendor dependence or switching
   cost, and they're not in the data contract.
   **Answered 2026-12-07 (team):** low / medium / high, "unknown" when there is no value.
   Vendor dependence: models the vendor offers in the catalog (1 high, 2-3 medium, 4+ low).
   Switching cost: medium for every hosted API model (assumption; no data source). A model is
   hosted when it has an `api_host` (section 2); with none the rule does not apply and switching
   cost is `unknown` (review 2026-12-07, team option A; ADR-0014).
   Deprecation risk: retirement under 6 months away or past high, under 12 medium, later low.
9. 5.1.2.2: do stale figures still count in the ranking, or get excluded?
10. 5.2.1.1: OK with a 30-day month and operator-entered token counts?
11. 5.1.3.1 wants every criterion's contribution shown, 5.2.2.1 bans metric names
    in the summary. Fine as long as they're separate views - confirm.
12. Section 2: AA-Omniscience is dropped, but SCENARIO_01's `factual_reliability`
    criterion (weight 0.4) and its expected output use it. Pick a replacement
    metric or keep the stored figure for that fixture.
    **Answered (team, 2026-12-07; ADR-0023):** SCENARIO_01 uses live metrics:
    `intelligence_index` for factual reliability and `context_window` for long-context
    reasoning (`aa_lcr_v1_1_percent` also has no live source). Its expected output is
    updated (Claude Sonnet 5.5 first; deviation log T-13). Both stay in the benchmark map
    and the known metrics list (Innoslate item 15) for file mode.

## 6. System requirements (SRD section 3, generated from the IDEF0)

Generated by the Innoslate Generate Requirements script on the IDEF0-A0 of F.1
Provide LLM Selection Decision Support. Statements are verbatim and unedited (SRD
Tables 3-6). The verification method and criterion come from SRD Table 9, the MOP
target from Table 10, and the StR trace from Table 8. Each requirement is satisfied
by F.1. Input and output requirements are also satisfied by the input/output and by
the function at its other end.

| ID | Statement | Satisfied by (besides F.1) | Traces to StR |
|---|---|---|---|
| 1.1.1 | The LLM Compass shall accept Confirmed criteria mapping from the Technical Lead. The LLM Compass shall reject a confirmed criteria mapping that contains no criterion, and ask the Technical Lead to keep or enter at least one criterion. *(second sentence: team decision 2026-11-22, deviation log D-23(a) / Innoslate item 16; to be entered in Innoslate)* | Confirmed criteria mapping; F.6 | 5.1.6.1 |
| 1.1.2 | The LLM Compass shall accept Model data with provenance from the Benchmark Data Sources. | Model data with provenance; F.7 | 5.1.2.1 |
| 1.1.3 | The LLM Compass shall accept Model selection from the Technical Lead. | Model selection; F.6 | 5.1.3.2 |
| 1.1.4 | The LLM Compass shall accept Proposed criteria from the Language model runtime. | Proposed criteria; F.8 | 5.1.1.2 |
| 1.1.5 | The LLM Compass shall accept Stated requirements from the Technical Lead. | Stated requirements; F.6 | 5.1.1.1 |
| 1.2.1 | The LLM Compass shall provide Data request to the Benchmark Data Sources. | Data request; F.7 | 5.3.1.1 |
| 1.2.2 | The LLM Compass shall provide Decision record to the Technical Lead. When the confirmed mapping has hard constraints only, the decision record shall show empty weights. | Decision record; F.6 | 5.1.3.2 |
| 1.2.3 | The LLM Compass shall provide Interpretation request to the Language model runtime. | Interpretation request; F.8 | 5.1.1.2 |
| 1.2.4 | The LLM Compass shall provide Presented mapping to the Technical Lead. | Presented mapping; F.6 | 5.1.1.3 |
| 1.2.5 | The LLM Compass shall provide Presented ranking and sensitivity to the Technical Lead. | Presented ranking and sensitivity; F.6 | 5.1.3.1, 5.1.4.1 |
| 1.3.1 | The LLM Compass shall interface with the Technical Lead through the Requirements and recommendations. | C.1, C.6, conduit | 5.1.1.1 |
| 1.3.2 | The LLM Compass shall interface with the Language model runtime through the Interpretation request and proposed criteria. The Language model runtime shall return proposed criteria within 110 s per interpretation request, with responses limited to 512 tokens. | C.1, C.8, conduit | 5.1.1.2 |
| 1.3.3 | The LLM Compass shall interface with the Benchmark Data Sources through the Data request and model data with provenance. | C.1, C.7, conduit | 5.1.2.1 |
| 1.4.1 | The LLM Compass shall provide LLM selection decision support. | - | 5.1, 5.2, 5.3 (spider diagram, 2026-10-26); 5.1.2.2, 5.1.5.1, 5.1.5.2, 5.1.6.2, 5.1.6.3, 5.2.x only through this one until 1.4.1.x are traced |

Verification (SRD Table 9) and MOP with target (Table 10), all verbatim:

| ID | Method | Verification criterion | MOP | Target |
|---|---|---|---|---|
| 1.1.1 | T | Every criterion in a submitted mapping is accepted with its hard or weighted designation. A weighted criterion without a weight is rejected. An empty confirmed mapping is rejected with a message on the review page, and nothing is ranked or stored. | % of confirmed criteria with a valid designation (and a weight, if weighted) | 100% |
| 1.1.2 | T | Every figure received is stored with a non-null source and collection date. A figure missing either one is rejected when it is entered. | % of received figures that carry a source and collection date | 100% |
| 1.1.3 | T | The candidate the Technical Lead selects appears unchanged in the decision record. | % of selections recorded unchanged | 100% |
| 1.1.4 | T | For each requirement in the reference set, a response is accepted only if it has at least one criterion or reports no suitable proxy, uses known metrics, and rates every criterion's proxy strength. An invalid response is retried once, then marked as an interpretation failure. | % of requirements that end with valid criteria, a no-proxy result, or an explicit interpretation-failure flag | 100% |
| 1.1.5 | T | Non-empty plain-language text is accepted and given an ID without reformatting. Empty input is rejected. | % of non-empty plain-language requirements accepted without reformatting | 100% |
| 1.2.1 | T | In a catalog of at least 10 candidates, a data request is issued for every candidate. | Number of candidates whose data is requested in one comparison | ≥ 10 |
| 1.2.2 | T | Every completed selection produces a record with all six sections filled in (requirements, mapping, weights, evidence, ranking, sensitivity, selection), and every evidence item has a source and date. When the confirmed mapping has hard constraints only, the record is still produced and its weights section is present and empty. | Number of record sections completed per selection | 7 of 7, for 100% of selections (weights empty for a hard-only mapping) |
| 1.2.3 | T | Exactly one interpretation request is issued for each stated requirement, carrying its ID and unaltered text. | % of stated requirements sent for interpretation | 100% |
| 1.2.4 | I | Every presented criterion shows the requirement it stands for and a rating of strong, moderate or weak. | % of presented criteria with a proxy-strength rating | 100% |
| 1.2.5 | T, A | Each ranked candidate shows one contribution entry per weighted criterion. On a fixture with a known answer, the reported unstable pairs exactly match those found by changing each weight by −10% and +10%, one at a time. | Weight change covered by the sensitivity check; missed or false unstable pairs | ±10% on any single weight; 0 |
| 1.3.1 | D | The Technical Lead completes UC.1, from stated requirements to decision record, entirely through the system's interface. | Number of UC.1 exchanges with the Technical Lead supported | 6 of 6 |
| 1.3.2 | T | Every request and response conforms to the language model runtime's model contract, and a timeout is handled the same way as an invalid response. | Interpretation response time per requirement; response length | ≤ 110 s per request; ≤ 512 tokens (statement, Innoslate export 2026-11-22) |
| 1.3.3 | T | Every data exchange conforms to the data contract. If the source is unavailable, the ranking uses the last stored figures, each shown with its date and staleness flag. | % of data exchanges that conform to the data contract | 100% |
| 1.4.1 | D | All leaf-level requirements pass, and a timed walkthrough of UC.1 with at least 10 candidates takes 30 minutes or less. | Operator time for a complete comparison | ≤ 30 min with ≥ 10 candidates |

Note: 1.2.2's criterion says "six sections" but lists seven, and its MOP says 7 of
7. Its parent StR 5.1.3.2 (section 1) had six sections, without the selection; on 2026-12-07 its
acceptance criterion was changed to seven, with the model selection as the seventh. Tests
use the seven listed. The model should be corrected, and the team should decide
whether the selection becomes a seventh section of 5.1.3.2 (Chapter 5 finding).

### Functional requirements from the F.1 decomposition (IDEF0 A1, 2026-10-26)

F.1 is now decomposed into F.1.1-F.1.7, and 1.4.1 into one requirement per
sub-function (functions-requirements spider diagram). The SRD export of
2026-10-26 doesn't contain them yet. The team said to use the diagrams as the
main reference, so the rows below are derived, not exported:
- **Statement:** the Innoslate script's pattern for 1.4.1.
- **Satisfied by:** matched by name. The spider diagram shows no satisfied-by
  link for 1.4.1.x yet.
- **StR trace:** from SRD Table 8 (StRs covered "1.4.1 only") and the A1 arrows.
  The SRD names 5.1.6.2 and 5.1.2.2 as examples, and says the 5.2.x StRs are
  expected under Function 6. 1.4.1.7 -> 5.1.3.3 is a team decision (2026-10-26).
- **Verification criterion:** the traced StRs' acceptance criteria, applied at
  the sub-function's own ICOMs.

Replace the rows with the exported text once it exists.

| ID | Statement (derived) | Satisfied by | Traces to StR |
|---|---|---|---|
| 1.4.1.1 | The LLM Compass shall propose criteria mapping. | F.1.1 | 5.1.1.2, 5.1.1.3, 5.1.6.1 |
| 1.4.1.2 | The LLM Compass shall retrieve model data. | F.1.2 | 5.1.2.1, 5.1.2.2, 5.3.1.1 |
| 1.4.1.3 | The LLM Compass shall apply hard constraints. | F.1.3 | 5.1.6.2, 5.1.6.3 |
| 1.4.1.4 | The LLM Compass shall score and rank candidates. | F.1.4 | 5.1.3.1 |
| 1.4.1.5 | The LLM Compass shall analyze ranking sensitivity. | F.1.5 | 5.1.4.1 |
| 1.4.1.6 | The LLM Compass shall report selection rationale. | F.1.6 | 5.1.2.1, 5.1.3.1, 5.1.4.1, 5.1.6.3, 5.2.1.1-5.2.4.1 (incl. 5.2.3.2, 2026-12-07) |
| 1.4.1.7 | The LLM Compass shall generate and store decision record. | F.1.7 | 5.1.3.2, 5.1.3.3 |
| 1.4.1.9 | The LLM Compass shall produce an updated ranking from a stored decision record and current model data, show the changes from the stored ranking, and store the result as a new decision record linked to the original. | F.1.7 (retrieve), F.1.2-F.1.6, F.1.7 (store); UC.8 (team, 2026-12-02; ADR-0011) | 5.1.5.1, 5.1.5.2 |
| 1.4.1.8 | The LLM Compass shall report each model named in the stated requirements that is not in the candidate catalog, with the reason and up to three catalog alternatives, in the presented ranking and the decision record. | R4.M1 (Innoslate); built in F.1.2 (ADR-0010) | 5.1.6.3 |

5.1.5.1 and 5.1.5.2 are traced by 1.4.1.9 (added 2026-12-02 with UC.8,
docs/use-cases/UC8-re-evaluate-past-selection.md; ADR-0011). The IDEF0 still needs the
re-evaluation request arrow into F.1 and the stored-record flow from F.1.7 to F.1.6
(Innoslate update pending).

| ID | Method | Verification criterion (derived) | MOP | Target |
|---|---|---|---|---|
| 1.4.1.1 | T | A confirmed mapping is split by designation: every weighted criterion goes to the weighted criteria, every hard one to the hard constraints, and the required metrics are the metrics of both, each once. A weighted criterion without a weight, or a metric not on the known metrics list, is rejected. | % of confirmed criteria routed by designation | 100% |
| 1.4.1.2 | T | The data request covers every catalog candidate and every required metric. Every received figure keeps its source and date and is flagged stale when older than the staleness threshold (at 90 days: 91 days old is stale, 90 is not). A figure with no source or date is rejected. | % of received figures with a correct stale flag | 100% |
| 1.4.1.3 | T | In a fixture where the top-scoring candidate fails a hard constraint, it is not eligible. Each excluded candidate lists at least one failed constraint ID, and missing data for a hard constraint excludes with `missing_data:<field>`. | % of failing candidates excluded with a reason | 100% |
| 1.4.1.4 | T | Each ranked candidate has one contribution per weighted criterion, its score is the sum of its contributions, and candidates are in descending score order. On the known-answer fixture the order is model-1, model-2, model-3. | % of ranked candidates with a full contribution breakdown | 100% |
| 1.4.1.5 | T, A | On a fixture with a known answer, the unstable pairs exactly match those found by applying each sensitivity-policy factor (x0.9, x1.1) to each weight, one at a time. A policy with no change finds no unstable pairs. | Missed or false unstable pairs | 0 |
| 1.4.1.6 | T | The presented ranking and sensitivity shows every figure used with its source, date and stale flag, every excluded candidate with its failed constraints, and the unstable pairs. The selection rationale carries the same ranking, exclusions, evidence and sensitivity finding. The 5.2.x StRs are verified by their own tests (tests/test_product_owner.py). | % of figures shown with source, date and stale flag | 100% |
| 1.4.1.8 | T | Stated requirements that name a model on the known-models list but not in the catalog, or a model-like name on neither, give one entry per model in the presented ranking and the decision record, with reason `not_in_catalog` or `not_recognised` and at most three catalog alternatives. Catalog models are not listed, and the exclusions and ranking are unchanged. With no known-models list, both state that the check could not run. | % of named non-catalog models reported | 100% |
| 1.4.1.9 | T | From a stored record ID and current model data, the stored mapping is ranked again with no language model request. A model added to the data that beats the others ranks first. Every model ranked or excluded in either the stored or the new result is listed once with its previous and new rank and one change: `moved_up`, `moved_down`, `unchanged`, `new`, `now_eligible`, `newly_excluded` or `dropped`. Nothing is stored until the Technical Lead confirms or changes the selection (UC.8.10); then a new record is stored with that selection, `rerun_of` = the stored record's ID and the same changes; the stored record is unchanged. A selection not in the new ranking is refused and nothing is stored. An unknown record ID is not found and nothing is stored. | % of re-runs with a correct change list and linked record | 100% |
| 1.4.1.7 | T | A record generated from a selection rationale and a model selection has all seven sections, with the selection unchanged. The stored record retrieved by its ID matches the original, including after a restart (module reload). A selection that isn't in the ranking is rejected. | % of records retrievable unchanged after a restart | 100% |

1.4.1.8 (Report models missing from the catalog) was added to the Innoslate model by the team on
2026-11-22 for the top risk R4 (Lab Manual 12.3; docs/risks.md). Its statement and target are
from Innoslate: it decomposes 1.4.1, is satisfied by R4.M1 and traces to 5.1.6.3, and its
rationale reads "Mitigates top risk R4 Candidate catalog incomplete. Target: 100% of named
non-catalog models reported. Verified by test." The verification criterion above is derived.
Innoslate allocates it to no function yet. It is built in F.1.2, where the catalog meets the
stated requirements before F.1.3 (UC.1.11 -> UC.1.12), see ADR-0010.

1.4.1.1's rejection of a metric not on the known metrics list is derived from that
control entering F.1.1 in A1. The team kept it on 2026-10-28.

Internal flow 5.4 Decision basis (F.1.1 -> F.1.7: stated requirements, confirmed
mapping, weights) was added by the team on 2026-10-28 so that 1.4.1.7's record
sections trace to an arrow (ADR-0002). The internal flows are specified in
contracts/api-v1.yaml.

F.1's boundary changed with the decomposition (IDEF0 A-0 of F.1, 2026-10-26):
Confirmed criteria mapping is now an input, not a control. Known metrics list,
Staleness threshold and Sensitivity policy are new controls. The 1.1.x-1.3.x
statements above are unchanged until the regenerated SRD says otherwise.

### Input requirements for the three F.1 controls (Architecture Definition Report, 2026-10-28)

Verbatim from report_architecture_definition.pdf (requirements table, pp. 18-19). These
come from the three controls added to the Metafunction IDEF0 (Known metrics list,
Staleness threshold, Sensitivity policy). Each is satisfied by F.1.

| ID | Statement | Traces to StR | Rationale |
|---|---|---|---|
| 1.1.6 | The LLM Compass shall accept Staleness threshold from the Technical Lead. | 5.1.2.2 | Stale figures can only be flagged against a defined age limit; 90 days is the current provisional value. |
| 1.1.7 | The LLM Compass shall accept Sensitivity policy from the Technical Lead. | 5.1.4.1 | Unstable rankings can only be identified against a defined weight variation; ±10% is the current provisional value. |
| 1.1.8 | The LLM Compass shall accept Known metrics list from the Benchmark Data Sources. | 5.1.1.2 | Proposed criteria can only be checked for validity against metrics the data sources actually report. |

| ID | Method | Verification criterion | MOP | Target |
|---|---|---|---|---|
| 1.1.6 | T | With the threshold set to 90 days, every fixture figure older than 90 days is flagged and no newer figure is. | % of figures older than the supplied threshold that are flagged | 100% |
| 1.1.7 | T | Changing the policy value changes the variation applied, and the default run uses ±10%. | Sensitivity analysis uses the supplied variation | 100% of runs |
| 1.1.8 | T | A proposed criterion naming a metric not on the list is rejected; one on the list is accepted. | % of proposed criteria checked against the list | 100% |

### System-wide (non-functional) requirements (Design Definition: Form, 2026-11)

From form_architecture_definition.pdf §2.1.1.2: Figure 8 (Innoslate requirements
document) and Table 4. Each leaf requirement is satisfied by C.1 LLM Compass and traced
to the StR shown. Statements for 2.1.1-2.1.5 are verbatim from Figure 8. The statements
for 2.1.6 and 2.2.1-2.4.1 are verbatim from the Innoslate System Requirements export of
2026-11-22 (`requirement.csv`). That export also gives SR 1.2.2's second sentence (hard
constraints only → empty weights) and SR 1.3.2's limits, now in the tables above (the export
has no space after "Technical Lead."; one is added here). The export has no trace column: SR 2.2.1's added trace to
StR 5.4.1.1 is from the System Analysis report (Week 12).

| ID | Name | Statement | Traces to StR |
|---|---|---|---|
| 2.1.1 | Comparison effort | The LLM Compass shall allow an operator to complete a comparison of at least 10 candidate models within 30 minutes of operator effort. | 5.3.1.1 |
| 2.1.2 | Re-evaluation effort | The LLM Compass shall allow an operator to produce an updated ranking from a stored decision record within 10 minutes of operator effort. | 5.1.5.2 |
| 2.1.3 | Result consistency | The LLM Compass shall produce an identical ranking when re-run with the same confirmed criteria mapping, weights and evidence. | 5.1.3.2 |
| 2.1.4 | Record retention | The LLM Compass shall retain each stored decision record for at least six months. | 5.1.3.3 |
| 2.1.5 | Evidence attribution | The LLM Compass shall attach a source identifier and collection date to every figure it displays or exports. | 5.1.2.1 |
| 2.1.6 | Business legibility | The LLM Compass shall present business-facing output without benchmark names or technical metric identifiers. | 5.2.2.1 |
| 2.2.1 | Local interpretation | The LLM Compass shall perform requirement interpretation with a locally hosted language model runtime. | 5.1.1.2, 5.4.1.1 |
| 2.3.1 | Model contract | The LLM Compass shall exchange interpretation requests and responses with the language model runtime in the format defined by the model contract. | 5.1.1.2 |
| 2.3.2 | Data contract | The LLM Compass shall exchange model data with the benchmark data sources in the format defined by the data contract. | 5.1.2.1 |
| 2.4.1 | Query cost | The LLM Compass shall incur no paid per-query charges to run a comparison. | 5.2.1.1 |

Verification and MOS with target, verbatim from Table 4 (D = demonstration, T = test,
I = inspection):

| ID | MOS | Target | Verification | Elements most influenced |
|---|---|---|---|---|
| 2.1.1 | Operator minutes per comparison of 10 candidates | ≤ 30 | D: timed walkthrough of each sample scenario | Whole system; mainly C.1.1 (review steps) and C.1.2 (automated retrieval) |
| 2.1.2 | Operator minutes per re-evaluation | ≤ 10 (provisional) | D: timed re-run from a stored record | C.1.7 Decision Recorder and the ranking chain C.1.3 to C.1.5 |
| 2.1.3 | Proportion of repeated runs with an identical ranking | 100% | T: five runs per scenario with unchanged inputs | C.1.3 to C.1.5, which must compute deterministically |
| 2.1.4 | Retention period of stored records | ≥ 6 months (provisional) | I: storage configuration; T: retrieval after the session ends | C.1.7 Decision Recorder |
| 2.1.5 | Proportion of displayed and exported figures with source and date | 100% | I: ranking view and exported record per scenario | C.1.2, C.1.6 and C.1.7 |
| 2.1.6 | Restricted terms in business-facing output | 0 | T: trade-off summaries checked against the restricted term list (every `benchmark_id` + section 2 field names; team 2026-12-07) | C.1.6 Rationale Reporter |
| 2.2.1 | Interpretation requests sent to a locally hosted runtime | 100% | I: runtime configuration points to a local endpoint | C.1.1.1 Interpretation Client |
| 2.3.1 | Requests and responses conforming to the model contract | 100% | T: contract validation, as for SR 1.3.2 | C.1.1.1 Interpretation Client and C.1.1.2 Criteria Validator |
| 2.3.2 | Data exchanges conforming to the data contract | 100% | T: contract validation, as for SR 1.3.3 | C.1.2 Evidence Retriever |
| 2.4.1 | Paid per-query charges per comparison | 0 | I: configuration and run logs show no paid external calls | C.1.1.1 Interpretation Client |

Notes:
- 2.1.6: the restricted term list was "to be defined" (Form report §2.1.1.2). The team adopted
  every `benchmark_id` + the section 2 field names on 2026-12-07 (section 5 Q7).
- 2.1.1 and 2.1.2 are checked from timed walkthroughs in docs/validation/walkthroughs.csv,
  as in section 4 (`full_comparison` and `rerun`).
- The physical architecture these allocate to (C.1.1-C.1.7, C.1.1.1-C.1.1.4) is in the
  Form report Tables 1 and 3. The deployment view is docs/deployment.md.

## 7. Component specification: C.1.1 Criteria Mapper (Design Definition: Form, Tables 3, 9, 10)

Lab Manual 9.4. Transcribed verbatim from form_architecture_definition.pdf (2026-11). The
component is C.1.1 as a whole: the decomposed subsystem whose specification Lab Manual
9.2–9.3 asks for, so its four components C.1.1.1–C.1.1.4 are built together. Component
requirements are prefixed CR. SR 2.2.1–2.4.1 statements in section 6 stay "not exported";
the CR 2.x text below is the component's own requirement, not the SR text.

### Second-level functions and components (Table 3, Figure 4)

| Function | Component (mechanism) | Inputs | Controls | Outputs |
|---|---|---|---|---|
| F.1.1.1 Request Interpretation | C.1.1.1 Interpretation Client | Stated requirements | — | Interpretation request; Requirement set* |
| F.1.1.2 Validate Proposed Criteria | C.1.1.2 Criteria Validator | Proposed criteria; Requirement set* | Known metrics list | Validated criteria* |
| F.1.1.3 Present Criteria Mapping | C.1.1.3 Mapping Presenter | Validated criteria* | — | Presented mapping |
| F.1.1.4 Distribute Confirmed Mapping | C.1.1.4 Mapping Distributor | Confirmed criteria mapping; Requirement set* | Known metrics list | Required metrics; Hard constraints; Weighted criteria; Decision basis |

"Input/outputs marked with an asterisk (*) are internal flows created at the second level; all
others are carried down from the first-level IDEF0 and keep the same type they have there."

Component descriptions (verbatim):
- C.1.1.1 Interpretation Client assigns an identifier to each stated requirement and sends it
  to the language model runtime. It is the only component that calls the runtime, so a change
  of runtime is contained within it.
- C.1.1.2 Criteria Validator checks each response against the known metrics list and against
  the requirement set, so that every requirement ends with valid criteria or an explicit
  no-proxy result. The validation rules adopted during the product build, such as rejecting a
  response whose requirement identifier does not match its request, belong to this component.
- C.1.1.3 Mapping Presenter presents the validated criteria, with their proxy-strength ratings,
  to the Technical Lead for review.
- C.1.1.4 Mapping Distributor checks the confirmed mapping against the known metrics list and
  splits it into the four flows the other subsystems need: required metrics, hard constraints,
  weighted criteria and the decision basis.

"Two internal flows connect the components. Requirement set carries the identified requirements
from the Interpretation Client to both the Criteria Validator and the Mapping Distributor, and
Validated criteria passes the checked criteria to the Mapping Presenter. The known metrics list is
a control on two components, because criteria are checked against it both when they are proposed
and when the Technical Lead confirms or adds them."

"Requirement set and Validated criteria pass only between the second-level functions, so they do
not cross the component boundary and have no requirement."

Flow numbering and trace through the second level (Form report §2.2, Figure 7, verbatim): "The
flows of the criteria phase keep their top-level numbers, the first-level flows leaving F.1.1 keep
their numbers 5.1 to 5.4, and the two second-level internal flows are given a third number level,
following the same hierarchical convention: 1.0.1 is the internal flow that follows flow 1 at the
second level, and 3.0.1 the one that follows flow 3. The trace is continuous: flow 1 enters
C.1.1.1, which sends flow 2 and passes the requirement set (1.0.1) on; flow 3 enters C.1.1.2, which
passes the validated criteria (3.0.1) to C.1.1.3, which sends flow 4; and flow 5 enters C.1.1.4,
which, with the requirement set, produces flows 5.1 to 5.4." Also: "only C.1.1.1 Interpretation
Client talk[s] to the language model runtime."

### System-wide requirements flowed down (Table 9)

| Component requirement | Parent requirement | Method | Why this method |
|---|---|---|---|
| CR 2.1.1 Mapping review effort | SR 2.1.1 Comparison effort | Apportionment | The 30-minute operator effort budget is shared across the steps that need the operator. Reviewing and confirming the mapping is the largest of them, so it is allotted 10 minutes, a third of the budget, in the same unit. |
| CR 2.1.2 Mapping consistency | SR 2.1.3 Result consistency | Synthesis | An identical ranking on re-run is a system property. The Criteria Mapper's contribution is a different, derived requirement: every downstream subsystem must receive exactly the confirmed mapping. |
| CR 2.2.1 Local interpretation | SR 2.2.1 Local interpretation | Equivalence | All interpretation requests come from this component, so the system requirement applies to it unchanged. |
| CR 2.3.1 Model contract | SR 2.3.1 Model contract | Equivalence | This component is the only one that exchanges data with the language model runtime, so it carries the whole system requirement. |
| CR 2.4.1 Query cost | SR 2.4.1 Query cost | Equivalence | The system budget for paid queries is zero, and any share of zero is zero, so the requirement flows down unchanged. |

Not flowed down (verbatim): "SR 2.1.2 Re-evaluation effort and SR 2.1.4 Record retention are met
by the Decision Recorder and the ranking chain; the Criteria Mapper's only part, supplying the
decision basis, is already covered by CR 1.2.1. SR 2.1.5 Evidence attribution and SR 2.3.2 Data
contract concern benchmark figures, which the component never handles. SR 2.1.6 Business
legibility concerns business-facing output, while the Criteria Mapper's output goes to the
Technical Lead."

### Component requirements (Table 10)

Verification: T = test, I = inspection, A = analysis, D = demonstration.

| ID | Name | Statement | Traced to | Rationale | MOP and target | Verification |
|---|---|---|---|---|---|---|
| CR 1.1.1 | Accept Confirmed criteria mapping | The Criteria Mapper shall accept Confirmed criteria mapping from the Technical Lead. The Criteria Mapper shall reject a confirmed criteria mapping that contains no criterion. *(second sentence: team decision 2026-11-22, Innoslate item 16)* | SR 1.1.1 Accept Confirmed criteria mapping | Ranking must use only criteria the Technical Lead has approved, not the raw model proposal. | Confirmed mappings received and passed on. Target: 100% | T: confirm the mapping in each sample scenario |
| CR 1.1.2 | Accept Known metrics list | The Criteria Mapper shall accept Known metrics list from the Benchmark Data Sources. | SR 1.1.8 Accept Known metrics list | A proposed criterion is usable only if its metric exists in the benchmark data, so the list is needed to validate it. | Validation runs that use the current list. Target: 100% | T: change the list and check validation results |
| CR 1.1.3 | Accept Proposed criteria | The Criteria Mapper shall accept Proposed criteria from the Language model runtime. | SR 1.1.4 Accept Proposed criteria | The runtime's interpretation is the starting point of the mapping. | Runtime responses received. Target: 100% | T: interpretation per sample scenario |
| CR 1.1.4 | Accept Stated requirements | The Criteria Mapper shall accept Stated requirements from the Technical Lead. | SR 1.1.5 Accept Stated requirements | The mapping must start from the Technical Lead's own requirements. | Stated requirements accepted. Target: 100% | T: enter the requirements of each sample scenario |
| CR 1.2.1 | Provide Decision basis | The Criteria Mapper shall provide Decision basis to the Decision Recorder. | SR 1.4.1.1 Propose Criteria Mapping | The record must hold the requirements and confirmed mapping so a decision can be reviewed and re-run. | Decision records containing the decision basis. Target: 100% | I: exported record per scenario |
| CR 1.2.2 | Provide Hard constraints | The Criteria Mapper shall provide Hard constraints to the Constraint Filter. | SR 1.4.1.1 Propose Criteria Mapping | Candidates that fail a must-have requirement must be removed before scoring. | Confirmed hard constraints delivered. Target: 100% | T: integration test with the Constraint Filter |
| CR 1.2.3 | Provide Interpretation request | The Criteria Mapper shall provide Interpretation request to the Language model runtime. | SR 1.2.3 Provide Interpretation request | Interpretation is performed by an external runtime, so the requirements must be sent to it. | Stated requirements sent for interpretation. Target: 100% | T: request log per scenario |
| CR 1.2.4 | Provide Presented mapping | The Criteria Mapper shall provide Presented mapping to the Technical Lead. | SR 1.2.4 Provide Presented mapping | The Technical Lead must review each proposed criterion before it is used. | Stated requirements shown with their proposed criteria. Target: 100% | D: walkthrough of each scenario |
| CR 1.2.5 | Provide Required metrics | The Criteria Mapper shall provide Required metrics to the Evidence Retriever. | SR 1.4.1.1 Propose Criteria Mapping | Only the data needed for the confirmed criteria is retrieved. | Confirmed criteria with a required metric delivered. Target: 100% | T: integration test with the Evidence Retriever |
| CR 1.2.6 | Provide Weighted criteria | The Criteria Mapper shall provide Weighted criteria to the Ranking Engine and the Sensitivity Analyzer. | SR 1.4.1.1 Propose Criteria Mapping | Scoring and sensitivity analysis must use the same weights. | Receivers given identical weights. Target: 2 of 2 | T: integration test with both receivers |
| CR 1.3.1 | Criteria Mapper / Decision Recorder | The Criteria Mapper shall interface with the Decision Recorder through the Criteria Mapper / Decision Recorder. | SR 1.4.1.1 Propose Criteria Mapping | Carries the decision basis; conduit generated from the first-level IDEF0. | Exchanges in the agreed format. Target: 100% | T: integration test |
| CR 1.3.2 | Criteria Mapper / Sensitivity Analyzer | The Criteria Mapper shall interface with the Sensitivity Analyzer through the Criteria Mapper / Sensitivity Analyzer. | SR 1.4.1.1 Propose Criteria Mapping | Carries the weighted criteria; conduit generated from the first-level IDEF0. | Exchanges in the agreed format. Target: 100% | T: integration test |
| CR 1.3.3 | Criteria Mapper / Ranking Engine | The Criteria Mapper shall interface with the Ranking Engine through the Criteria Mapper / Ranking Engine. | SR 1.4.1.1 Propose Criteria Mapping | Carries the weighted criteria; conduit generated from the first-level IDEF0. | Exchanges in the agreed format. Target: 100% | T: integration test |
| CR 1.3.4 | Criteria Mapper / Constraint Filter | The Criteria Mapper shall interface with the Constraint Filter through the Criteria Mapper / Constraint Filter. | SR 1.4.1.1 Propose Criteria Mapping | Carries the hard constraints; conduit generated from the first-level IDEF0. | Exchanges in the agreed format. Target: 100% | T: integration test |
| CR 1.3.5 | Criteria Mapper / Evidence Retriever | The Criteria Mapper shall interface with the Evidence Retriever through the Criteria Mapper / Evidence Retriever. | SR 1.4.1.1 Propose Criteria Mapping | Carries the required metrics; conduit generated from the first-level IDEF0. | Exchanges in the agreed format. Target: 100% | T: integration test |
| CR 1.3.6 | Criteria Mapper / Technical Lead | The Criteria Mapper shall interface with the Technical Lead to accept Stated requirements and Confirmed criteria mapping and to provide Presented mapping. | SR 1.3.1 Requirements and recommendations | The Technical Lead is the only stakeholder who interacts with the system. | Scenario steps with the Technical Lead completed. Target: 100% | D: walkthrough of each scenario |
| CR 1.3.7 | Criteria Mapper / Language model runtime | The Criteria Mapper shall interface with the Language model runtime to provide Interpretation request and to accept Proposed criteria. | SR 1.3.2 Interpretation request and proposed criteria | The component is the system's single point of contact with the runtime. | Exchanges that follow the model contract. Target: 100% | T: contract validation |
| CR 1.3.8 | Criteria Mapper / Benchmark Data Sources | The Criteria Mapper shall interface with the Benchmark Data Sources to accept the Known metrics list. | SR 1.3.3 Data request and model data with provenance | Validation needs the list of metrics the data sources can supply. | Known metrics list loaded. Target: 100% of runs | T: load test |
| CR 1.4.1 | Request Interpretation | The Criteria Mapper shall Request Interpretation. | SR 1.4.1.1 Propose Criteria Mapping | Turns free-text requirements into measurable criteria without manual effort. | Stated requirements with an interpretation request. Target: 100% | T: request log per scenario |
| CR 1.4.2 | Validate Proposed Criteria | The Criteria Mapper shall Validate Proposed Criteria. A proposed threshold outside its metric's valid range shall be invalid. *(second sentence: team decision 2026-12-07, Ch. 13 defect INT-11, ADR-0012; to be entered in Innoslate)* | SR 1.4.1.1 Propose Criteria Mapping | A model's proposal can be malformed, name a metric with no data, or set a threshold no model can have, so it is checked before review. | Invalid or unknown criteria, and out-of-range thresholds, caught. Target: 100% | T: inject invalid and unknown criteria and out-of-range thresholds |
| CR 1.4.3 | Present Criteria Mapping | The Criteria Mapper shall Present Criteria Mapping. | SR 1.4.1.1 Propose Criteria Mapping | The Technical Lead stays in control of how requirements become criteria. | Proposed criteria shown with their rating. Target: 100% | D: walkthrough of each scenario |
| CR 1.4.4 | Distribute Confirmed Mapping | The Criteria Mapper shall Distribute Confirmed Mapping. | SR 1.4.1.1 Propose Criteria Mapping | Every downstream subsystem must work from the confirmed mapping. | Downstream subsystems that receive it. Target: 5 of 5 | T: integration test |
| CR 2.1.1 | Mapping review effort | The Criteria Mapper shall allow an operator to review and confirm the criteria mapping for one comparison within 10 minutes of operator effort. | SR 2.1.1 Comparison effort | Apportionment of the 30-minute effort budget (Table 9). | Operator minutes to review and confirm. Target: ≤ 10 | D: timed walkthrough of each scenario |
| CR 2.1.2 | Mapping consistency | The Criteria Mapper shall distribute the confirmed criteria mapping to the Constraint Filter, Ranking Engine, Sensitivity Analyzer and Decision Recorder without modification. | SR 2.1.3 Result consistency | Synthesis from the consistency requirement (Table 9). | Downstream copies identical to the confirmed mapping. Target: 100% | T: compare received and confirmed mappings |
| CR 2.2.1 | Local interpretation | The Criteria Mapper shall send every interpretation request to a locally hosted language model runtime. | SR 2.2.1 Local interpretation | Equivalence (Table 9). | Requests sent to a local endpoint. Target: 100% | I: runtime configuration |
| CR 2.3.1 | Model contract | The Criteria Mapper shall send interpretation requests and accept proposed criteria only in the form defined by the model contract. | SR 2.3.1 Model contract | Equivalence (Table 9). | Requests and responses that conform. Target: 100% | T: contract validation |
| CR 2.4.1 | Query cost | The Criteria Mapper shall incur no paid per-query charges. | SR 2.4.1 Query cost | Equivalence (Table 9). | Paid charges per comparison. Target: 0 | I: configuration and run logs |

Notes (transcription, not model text):
- The model contract is section 3; the data shapes of the four outflows are the existing
  contract operations splitConfirmedMapping and compileDecisionBasis in contracts/api-v1.yaml.
- CR 1.2.4, CR 1.3.6, CR 1.4.3 and CR 2.1.1 are demonstrations, checked from
  docs/validation/walkthroughs.csv as in section 4, one row per sample scenario with scenario
  `mapping_review:<scenario_id>` (minutes ≤ 10 for CR 2.1.1). The label is a test-interface
  choice (deviation log T-3), on the Innoslate list as a verification-method note.
