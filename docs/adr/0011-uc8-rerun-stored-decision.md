# ADR-0011: UC.8 re-evaluates a stored decision on current data

Status: Accepted (team, 2026-12-02). Updated 2026-12-07 to follow the Innoslate UC.8 diagram
(UC.8.1-UC.8.11).

Context: The Technical Lead needs to check a past decision again when new models or prices appear,
without redoing the analysis (SN-TL-06). The model had no re-run: no use case, no system
requirement and no flow from a stored record back into the ranking. The first build (2026-12-02)
also saved the new record straight away with no model selected, while the Innoslate diagram has the
Technical Lead review the changes and confirm or change the selection first (UC.8.10) and only then
generates the record (UC.8.11).

Decision: A re-evaluation reuses the stored requirements, criteria and weights, ranks them on
today's data and does not ask the language model again, so any change comes from the data. It shows
the old and new rankings side by side and marks each model as moved up, moved down, unchanged, new,
now eligible, newly excluded, still excluded or no longer in the data. Nothing is saved until the
Technical Lead confirms or changes the selected model (POST /rerun/confirm). Then a new record is
saved with that selection and a `rerun_of` link to the original; the original is never changed.
The stored record goes back into F.1.6 (flow 9.1, F.1.7 to F.1.6). This is the only conduit that
runs backwards, below the diagonal of the I² diagram, so the Form report's "no feedback"
observation no longer holds.

Model entities affected: UC.8 (UC.8.1-UC.8.11); SR 1.4.1.9; SR 2.1.2; F.1.6 and F.1.7 (new flow
9.1 Stored decision record); C.1.7 to C.1.6 conduit and the I² diagram (Form report Figure 12);
Model selection on the Technical Lead conduit (Form report Table 5); contract A40-A42.
