# ADR-0017: The language model is given the list of known metrics

Status: Accepted (team, 2026-12-07)

Context: The F.8 adapter adds the list of metrics LLM Compass has data for to every prompt
(`sample_data/benchmark_map.json` and the SPEC section 2 fields). The model had no arrow carrying
this list into F.8, and the SPEC section 3 request only has `requirement_id` and `text`
(divergence inventory X-06).

Decision: We keep sending the list. Without it, the model could propose criteria such as "accuracy"
that are not in our data and cannot be scored. With it, every proposed criterion uses a real metric;
for example, "at least 90% accurate" became the intelligence index. The list does not stop wrong
values, such as a price limit that is too strict, so the Technical Lead still reviews the mapping.
We added the list in Innoslate as a control on F.8.

Model entities affected: F.8 ICOMs (new control: Known metrics list); the SPEC section 3 request
schema.
