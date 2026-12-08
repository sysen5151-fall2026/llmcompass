# ADR-0017: Known metrics list sent to the language model without an IDEF0 arrow

Status: Accepted (team, 2026-12-07)

Context: The F.8 adapter (`backend/provide_requirement_interpretation/`) puts the allowed metrics
into the prompt: the benchmark metrics from `sample_data/benchmark_map.json` and the SPEC section 2
fields. The SPEC section 3 request carries only `requirement_id` and `text` (docs/PLAN.md:990-993),
and the IDEF0 has no control arrow that takes the Known metrics list into F.8. It is a control on
F.1 (SPEC section 6, the F.1 decomposition note) and travels in the C.7 conduit (Form report Table
5), but no arrow carries it on to C.8. Divergence inventory X-06.

Decision: The adapter (F.8) sends the language model a list of the metrics LLM Compass has data for,
along with the user's requirements. We added this list because, without it, the model could propose
criteria such as "accuracy" that do not exist in our data and cannot be scored. The list keeps every
proposed criterion tied to a real metric, which reduces failed interpretations. For example, "at
least 90% accurate" was mapped to the intelligence index instead of an invented accuracy field. The
list does not prevent wrong values, such as a price limit that is too strict, so human review on the
mapping page is still needed. Because the IDEF0 had no arrow for this list, we added it in Innoslate
as a control on F.8.

Model entities affected: the ICOMs of F.8 (new control: Known metrics list) and the SPEC section 3
request schema.