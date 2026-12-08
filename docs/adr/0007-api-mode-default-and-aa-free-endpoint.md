# ADR-0007: Live API data is the default; Artificial Analysis free endpoint

Status: Accepted (team, 2026-11-10)

Context: The data source had two modes: a hand-entered sample of 3 models, and a snapshot of 14
models pulled from the Artificial Analysis API. The sample was the default, so the app and CI only
saw 3 models and failed SR 1.2.1 (at least ten candidates). Artificial Analysis also retired the
endpoint we used on 2026-11-04; our free key works with the new free endpoint
(`/api/v2/language/models/free`).

Decision: The API snapshot is the default. The 3-model sample stays only for tests that ask for it.
The app reads every page of the free endpoint. Benchmarks the free tier does not publish (long
context, omniscience) are recorded as gaps and never filled in. Tests use one frozen pull
(`tests/fixtures/benchmark_snapshot.json`), so CI needs no key and no network. The frozen figures go
stale 90 days after 2026-11-10.

Model entities affected: F.7 Provide Benchmark Evidence and C.7 Benchmark Data Sources (the data
conduit, Form report Table 5); SR 1.2.1; the SPEC section 2 data contract.
