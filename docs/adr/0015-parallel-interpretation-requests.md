# ADR-0015: Interpretation requests sent in parallel

Status: Accepted (team, 2026-12-07)

Context: Commit `a642c5d` (2026-11-28, Khai) lets F.1.1 send interpretation requests to the language
model runtime in parallel, set by `LLM_CONCURRENT_REQUESTS` in `.env` (1 to 8; the default 1 is
sequential). It is recorded only in SPEC section 3 "Concurrent requests" and docs/PLAN.md, with no
ADR. The trade study and the model's UC.1 timing assumed one request at a time. Measured on the team
machine (`docs/validation/concurrent-interpretation.txt`, five-requirement scenario): sequential
41.8 s and 42.7 s, four at once 26.7 s and 24.4 s, with the same mapping in all four runs. The web
server still handles one comparison at a time (`threaded=False`, deviation log D-09).

Decision: LLM Compass can send up to eight interpretation requests to the language model at once
(LLM_CONCURRENT_REQUESTS), but the default is still one at a time. Each stated requirement becomes
its own request, so a comparison with several requirements sends several requests. We added this
option because sending them together shortens that wait: in our test, five requirements took about
25 seconds with four requests at a time instead of about 42 seconds one after another, with the same
criteria proposed. The app still runs one comparison at a time, so the option speeds up a single
comparison, not use by several people at once. We kept one request at a time as the default for four
reasons. Requests beyond LM Studio's own parallel limit wait inside LM Studio, and that wait counts
toward the 110-second timeout, so parallel requests make a timeout more likely on a slower machine.
We only confirmed that the model gives the same answer every time with one request at a time.
Parallel requests use more of the computer's memory and could slow down a grader's machine. Finally,
all of our timing results, including the trade study and the UC.1 simulation, were measured with one
request at a time. This decision affects SPEC section 3 "Concurrent requests", SR 2.1.1, SR 1.3.2,
F.1.1 / C.1.1.1 and C.8, whose timing assumptions are based on one request at a time.

Model entities affected: SPEC section 3 "Concurrent requests", SR 2.1.1, SR 1.3.2, F.1.1 / C.1.1.1,
C.8, and the UC.1.4 duration in the simulation.