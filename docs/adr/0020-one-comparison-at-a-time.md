# ADR-0020: The web server handles one comparison at a time

Status: Accepted (team, 2026-12-07)

Context: The app is started with `app.run(threaded=False)` (`backend/app.py`), so Flask serves one
request at a time and a second user waits until the first comparison finishes. The model does not
say how many comparisons the system serves at once. The reason is in the code: the Criteria
Validator (C.1.1.2) keeps the count of invalid replies per requirement in module memory
(`_failures`, deviation log D-09), so two comparisons running together could mix up each other's
counts. This had no decision record (divergence inventory X-12).

Decision: We keep one comparison at a time. LLM Compass is a single-user tool that runs on one
laptop (ADR-0016), so a second user at the same moment is not a use case we support. Serving one at
a time keeps each comparison's retry count correct without changing the Criteria Validator's design
(ADR-0006). Speed inside one comparison comes from sending its requirements in parallel instead
(ADR-0015). If the product is ever hosted for several users, the retry count must move out of module
memory first.

Model entities affected: C.1 LLM Compass web interface (the Technical Lead conduit, Form report
Table 5); C.1.1.2 Criteria Validator; SR 2.1.1; the deployment view (docs/deployment.md).
