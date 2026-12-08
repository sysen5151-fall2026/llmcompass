# ADR-0008: Criterion IDs are unique within one comparison

Status: Accepted (team, 2026-12-07). First accepted for the Lab 10.4 measurement (2026-11-15, Khai).

Context: Each requirement gets its own reply from the language model, and each reply numbers its
criteria from 1. So two requirements could both return `CRI-1`. Weights are stored by criterion ID,
so the confirm step rejected the repeat and the comparison failed (HTTP 422). The Lab 10.4 test run
found this; earlier tests used only one requirement.

Decision: `propose_mapping` (F.1.1), where the separate replies are combined, adds the requirement
ID in front of each criterion ID, for example `REQ-3:CRI-1`. The review page shows the criteria
otherwise unchanged (CR 1.2.4). Criteria the Technical Lead adds by hand keep `manual-<n>` IDs, so
they cannot clash. Results stay the same for the same input (SR 2.1.3). Test:
`test_propose_mapping_criterion_ids_unique_across_requirements`.

Model entities affected: F.1.1 Propose Criteria Mapping; C.1.1.4 Mapping Distributor; CR 1.4.4
and CR 2.1.2 (to add: deviation log Innoslate item 24); contract A20 and A33.
