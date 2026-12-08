# VR-1 / VR-2 live run: decisions fixed before the run

Written 2026-12-07, before the live run started and before any result was seen. The success
criteria themselves are the team's (report section 4, entered in Innoslate on 2026-12-07) and are
not changed here; these decisions only settle what the criteria leave open.

1. **VR-1 failure unit.** One stated requirement in one run, judged on the product's final checked
   result: a failure has neither at least one valid criterion nor `no_suitable_proxy = true` after
   the product's one re-send (that is, it ends `interpretation_failed`). This matches StR 5.1.1.2
   ("for 100% of stated requirements"). The stricter per-attempt count (every reply the validator
   rejected) is reported beside it and does not decide the verdict.
2. **Every request counts**, including the warm-up run and the first request after the model is
   loaded, as the VR-2 criterion says. The model is unloaded and loaded fresh with the LM Studio
   CLI (`lms`) just before the run, and nothing else uses the runtime during it.
3. **UC.1.4 time per comparison for the simulation comparison (VR-2).** The product sends 4
   requests in parallel (`LLM_CONCURRENT_REQUESTS=4`, as shipped in `.env.example`), so the summed
   call time is not what the Technical Lead waits. The Innoslate action UC.1.4 is one step in the
   comparison's timeline, so the **elapsed** UC.1.4 time per comparison (first request sent to last
   reply received) is the basis compared with the simulated mean. The summed time is reported too.
4. **Data.** A separate snapshot database seeded from the frozen 2026-11-10 pull
   (`tests/fixtures/benchmark_snapshot.json`), api mode, so the run does not use or change
   `data/benchmark_snapshots.sqlite3`. The data does not affect interpretation.
5. **Settings.** LM Studio on 127.0.0.1:1234, `qwen2.5-7b-instruct-1m` (Q4_K_M), temperature 0,
   seed 5151, max_tokens 512, 110 s timeout; 19 runs plus 1 warm-up of the 8 lines in
   `vr1_requirements.txt` (160 requests).
