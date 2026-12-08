# ADR-0015: Interpretation requests can be sent in parallel

Status: Accepted (team, 2026-12-07)

Context: Each stated requirement is sent to the language model as its own request. Since
2026-11-28 (commit `a642c5d`) the app can send several at once, set by `LLM_CONCURRENT_REQUESTS`
(1 to 8). The trade study and the UC.1 timing model assumed one request at a time.

Decision: We kept the option but left the default at one at a time. In our test, five requirements
took about 25 seconds four at a time, instead of about 42 seconds one by one, with the same
criteria. The app still runs one comparison at a time, so this speeds up one comparison, not several
users. We kept the default at one because: requests that wait inside LM Studio still count toward
the 110-second timeout; we only confirmed the model gives the same answer every time with one
request at a time; parallel requests use more memory and could slow a grader's machine; and all our
timing results were measured one at a time.

Model entities affected: SPEC section 3 "Concurrent requests"; SR 2.1.1; SR 1.3.2; F.1.1 /
C.1.1.1; C.8; the UC.1.4 duration in the simulation.
