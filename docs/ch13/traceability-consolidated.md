# Consolidated traceability: need, requirement, function, module, test (Chapter 13, WP1)

Draft by a Claude Code subagent on 2026-12-06 for Allyanna Panganiban to review. Nothing here
changes `docs/traceability.md`. That file is still the working map. This one puts the whole
chain in a single table, as Lab Manual Chapter 13 Part 1 asks.

## Sources and how the status was taken

- Needs and StR: `SPEC.md` §1. SR: `SPEC.md` §6. CR: `SPEC.md` §7 (Table 10).
- Function and module: `docs/traceability.md`, `docs/PLAN.md` (ICOM table, "Module decomposition
  from the IDEF0"), `docs/route-table.md`, and the `backend/` tree. Requirement IDs cited in each
  module were found with a grep of the module source.
- Tests: the test names in `tests/`, grouped by the requirement ID in each name.
- Status: one full run on 2026-12-06, branch `ch13-integration`, HEAD `97077a3` plus the
  uncommitted `docs/PLAN.md` edit:
  `.venv-mac/bin/python -m pytest -q -rA -p no:cacheprovider` (Python 3.14.7). `.venv` has no
  pytest installed ("No module named pytest"), so `.venv-mac` was used.
  **Result: 347 passed, 7 failed, 1 xfailed (355 collected).** LM Studio was not running.
  - 4 failures need LM Studio: `test_SN_TL_01_5_1_1_2_reference_set_has_criterion_or_no_proxy[0-3]`.
    `submit_requirements` gets no reply and returns an empty result, so the assertion fails. These
    are marked "fail (needs LM Studio)" and are not defects.
  - 2 failures are a missing human walkthrough log, not code: no `rerun` row in
    `docs/validation/walkthroughs.csv`.
  - 1 failure is a feature that was not built: `risk_report` (5.2.3.1). Built 2026-12-07 (rules:
    team decision, SPEC §5 Q8); its tests pass.
  - 1 xfail is a superseded test kept as a strict xfail (deviation log T-8).

Status values: **pass**; **fail**; **fail (needs LM Studio)**; **xfail**; **not built** (no module
code); **known gap** (recorded as not met, or met only in part, in `docs/traceability.md`,
`SPEC.md` §1/§5 or `docs/route-table.md`).

### Abbreviations used in the table

| Short | Path |
|---|---|
| `F1/` | `backend/provide_llm_selection_decision_support/` |
| `CM/` | `backend/provide_llm_selection_decision_support/propose_criteria_mapping/` |
| `F7/` | `backend/provide_benchmark_evidence/` |
| `F8/` | `backend/provide_requirement_interpretation/` |
| `F6/` | `backend/provide_technical_decision_oversight/` |
| `app` | `backend/app.py` (routes; `backend/templates/*.html`) |
| `SR::` | `tests/test_system_requirements.py::` |
| `TL::` | `tests/test_technical_lead.py::` |
| `PO::` | `tests/test_product_owner.py::` |
| `FR::` | `tests/test_functional_requirements.py::` |
| `UI::` | `tests/test_mapping_review_ui.py::` |
| `DA::` | `tests/test_data_access_component.py::` |
| `RR::` | `tests/test_rerun.py::` |
| `RK::` | `tests/test_risk_report.py::` |
| `R4::` | `tests/test_risk_r4_fallback.py::` |
| `CC::` | `tests/test_concurrent_interpretation.py::` |
| `WS::` | `tests/test_walking_skeleton.py::` |
| `RC::` | `tests/test_component_criteria_mapper_reconcile.py::` |

## Consolidated table

| # | Stakeholder need | Requirement ID(s) (StR / SR / CR) | Function (IDEF0 ID + verb phrase) | Module (path) | Test(s) (file::test) | Status |
|---|---|---|---|---|---|---|
| 1 | SN-TL-01 | StR 5.1.1.1; SR 1.1.5; CR 1.1.4 | F.1.1.1 Request Interpretation (in F.1.1 Propose Criteria Mapping) | `CM/request_interpretation.py`; `CM/_first_level.py`; `F1/__init__.py` (`receive_requirements`); `app` POST / | TL::test_SN_TL_01_5_1_1_1_accepts_text_requirement; TL::test_SN_TL_01_5_1_1_1_rejects_empty_requirement; SR::test_SR_1_1_5_text_gets_id_without_reformatting_empty_rejected; UI::test_SR_1_1_5_empty_requirements_rejected_on_form; FR::test_CR_1_1_4_stated_requirements_of_each_scenario_accepted; FR::test_CR_1_1_4_empty_or_non_text_requirements_rejected; RC::test_D_02_stated_text_kept_as_typed | pass |
| 2 | SN-TL-01 | StR 5.1.1.2; SR 1.2.3, SR 1.4.1.1; CR 1.2.3, CR 1.4.1 | F.1.1.1 Request Interpretation; F.1.1 Propose Criteria Mapping (`propose_mapping`) | `CM/request_interpretation.py`; `CM/__init__.py` | SR::test_SR_1_2_3_one_request_per_requirement_with_id_and_unaltered_text; FR::test_CR_1_2_3_one_request_per_stated_requirement_with_id_and_text; FR::test_CR_1_4_1_every_stated_requirement_gets_an_interpretation_request; RC::test_propose_mapping_one_request_per_line; RC::test_propose_mapping_criterion_ids_unique_across_requirements | pass |
| 3 | SN-TL-01 | StR 5.1.1.2; SR 1.1.4, SR 1.1.8; CR 1.1.2, CR 1.1.3, CR 1.3.8, CR 1.4.2 | F.1.1.2 Validate Proposed Criteria | `CM/validate_proposed_criteria.py`; `CM/_first_level.py` (`validate_interpretation`); `CM/__init__.py` (retry) | SR::test_SR_1_1_4_reference_responses_accepted_or_retried_then_flagged; SR::test_SR_1_1_8_criterion_off_known_metrics_list_rejected_on_list_accepted; TL::test_SN_TL_01_5_1_1_2_rejects_response_with_neither; FR::test_CR_1_1_2_changing_known_metrics_list_changes_validation_results; FR::test_CR_1_1_3_runtime_proposal_accepted_for_each_scenario; FR::test_CR_1_1_3_no_suitable_proxy_response_accepted; FR::test_CR_1_3_8_configured_known_metrics_list_loaded; FR::test_CR_1_3_8_metric_off_configured_list_rejected; FR::test_CR_1_4_2_invalid_and_unknown_criteria_caught; FR::test_CR_1_4_2_valid_response_after_one_retry_accepted; FR::test_CR_1_4_2_retry_is_counted_per_requirement; UI::test_CR_1_1_2_unknown_metric_in_manual_row_rejected_422; RC::test_D_14_unhashable_field_is_retry_then_failed_not_a_crash; RC::test_propose_mapping_resends_once_then_presents; RC::test_propose_mapping_twice_invalid_is_interpretation_failed_and_leaves_no_retry; UI::test_SPEC3_invalid_reply_is_resent_once; UI::test_SPEC3_interpretation_failed_shows_manual_entry | pass |
| 4 | SN-TL-01 | StR 5.1.1.2 (reference set, live runtime) | F.8 Provide Requirement Interpretation (`submit_requirements`) | `F8/__init__.py` | TL::test_SN_TL_01_5_1_1_2_reference_set_has_criterion_or_no_proxy (4 cases) | fail (needs LM Studio); 4 of 4 |
| 5 | SN-TL-01 | StR 5.1.1.3; SR 1.2.4; CR 1.2.4, CR 1.4.3, CR 2.1.1 | F.1.1.3 Present Criteria Mapping | `CM/present_criteria_mapping.py`; `app` POST / (`review.html`) | TL::test_SN_TL_01_5_1_1_3_every_criterion_has_proxy_strength; SR::test_SR_1_2_4_presented_criterion_shows_requirement_and_strength; FR::test_CR_1_2_4_presented_mapping_shows_each_stated_requirement_with_its_criteria; FR::test_CR_1_2_4_presented_mapping_walkthrough_logged_per_scenario; FR::test_CR_1_4_3_every_presented_criterion_shows_its_rating_and_requirement; FR::test_CR_1_4_3_mapping_presentation_walkthrough_logged_per_scenario; FR::test_CR_2_1_1_mapping_review_walkthrough_within_10_minutes; UI::test_CR_1_4_3_review_page_shows_each_criterion_with_its_rating; UI::test_CR_1_4_3_review_page_defaults_compliance_hard_others_weighted_weight_1; RC::test_D_17_presenter_rejects_entry_without_requirement_id | pass |
| 6 | SN-TL-01 | StR 5.1.1.1; SR 1.3.1; CR 1.3.6 | F.1 Provide LLM Selection Decision Support: Technical Lead interface (C.1 to C.6 conduit) | `app` (GET /, POST /, POST /confirm); `backend/templates/` | SR::test_SR_1_3_1_uc1_walkthrough_through_interface_logged; UI::test_SR_1_3_1_post_requirements_shows_mapping_review_page; UI::test_UC_1_9_confirm_route_exists_and_requires_pending; FR::test_CR_1_3_6_technical_lead_walkthrough_logged_per_scenario | pass; **known gap**: UC.1.17 (select a model) has no entry point (`docs/route-table.md`), and SR 1.3.1 asks for 6 of 6 exchanges |
| 7 | SN-TL-01 (StR 5.4.1.1 has no SN) | StR 5.1.1.2, 5.4.1.1; SR 1.3.2, SR 2.2.1, SR 2.3.1; CR 1.3.7, CR 2.2.1, CR 2.3.1 | F.8 Provide Requirement Interpretation (LM Studio adapter), via F.1.1.1 / F.1.1.2 | `F8/__init__.py`; `F8/prompt_template.txt`; `CM/request_interpretation.py`; `CM/validate_proposed_criteria.py` | SR::test_SR_1_3_2_model_contract_conformance_and_timeout_as_invalid; SR::test_SR_2_2_1_interpretation_requests_sent_to_local_runtime; SR::test_SR_2_3_1_runtime_requests_and_responses_conform_to_model_contract; DA::test_SR_2_3_1_request_carries_overridden_model; DA::test_SR_2_3_1_request_carries_pinned_model_and_token_limit; DA::test_SR_2_3_1_token_limit_and_timeout_are_settled; DA::test_runtime_error_or_malformed_reply_returns_none; FR::test_CR_1_3_7_runtime_exchanges_follow_model_contract; FR::test_CR_1_3_7_timeout_handled_as_invalid_response; FR::test_CR_2_2_1_runtime_configuration_points_to_local_host; FR::test_CR_2_3_1_only_model_contract_responses_accepted; FR::test_CR_2_3_1_requests_and_accepted_responses_conform | pass (fake runtime) |
| 8 | SN-TL-02 | StR 5.1.2.1; SR 1.1.2, SR 1.3.3, SR 2.1.5, SR 2.3.2 | F.7 Provide Benchmark Evidence; F.1.2 Retrieve Model Data | `F7/__init__.py`; `F7/__main__.py` (refresh CLI); `F7/snapshot_schema.sql`; `F1/retrieve_model_data.py` | SR::test_SR_1_1_2_figures_stored_with_source_and_date_unsourced_rejected; SR::test_SR_1_3_3_data_contract_and_stored_figures_shown_dated_and_flagged; SR::test_SR_2_1_5_displayed_and_exported_figures_carry_source_and_date; SR::test_SR_2_3_2_data_exchanges_conform_to_data_contract; TL::test_SN_TL_02_5_1_2_1_every_ranked_figure_has_provenance; WS::test_SN_TL_02_5_1_2_1_skeleton_shows_evidence_provenance; DA::test_pull_builds_one_sourced_candidate_per_catalog_model; DA::test_pull_with_no_usable_candidate_keeps_last_snapshot; DA::test_missing_values_become_gaps_and_fallback_fills_context; DA::test_required_field_missing_leaves_model_out_with_gap; DA::test_response_with_no_model_records_is_source_unavailable; DA::test_schema_rejects_a_figure_without_source; DA::test_source_unavailable_keeps_last_snapshot; DA::test_unsourced_manual_entry_is_rejected_not_stored | pass |
| 9 | SN-TL-03 | StR 5.1.2.2; SR 1.1.6, SR 1.4.1.2 | F.1.2 Retrieve Model Data (`is_stale`, `receive_model_data`) | `F1/retrieve_model_data.py` | TL::test_SN_TL_03_5_1_2_2_stale_after_90_days; SR::test_SR_1_1_6_staleness_threshold_90_days_flags_only_older_figures; SR::test_SR_1_4_1_2_data_request_covers_catalog_figures_flagged_stale_unsourced_rejected | pass |
| 10 | SN-TL-04 | StR 5.1.3.1; SR 1.2.5, SR 1.4.1.4 | F.1.4 Score and Rank Candidates | `F1/score_and_rank_candidates.py` | SR::test_SR_1_2_5_contributions_and_unstable_pairs_match_known_answer; SR::test_SR_1_4_1_4_contributions_sum_to_score_in_known_order; TL::test_SN_TL_04_5_1_3_1_contribution_per_weighted_criterion; WS::test_SN_TL_04_5_1_3_1_skeleton_shows_score_breakdown | pass |
| 11 | SN-TL-05, SN-PO-05 | StR 5.1.4.1; SR 1.1.7, SR 1.2.5, SR 1.4.1.5 | F.1.5 Analyze Ranking Sensitivity | `F1/analyze_ranking_sensitivity.py` | SR::test_SR_1_1_7_sensitivity_policy_value_changes_variation_default_is_10_percent; SR::test_SR_1_4_1_5_unstable_pairs_match_known_answer_under_policy; TL::test_SN_TL_05_5_1_4_1_unstable_pairs_match_brute_force; WS::test_SN_TL_05_5_1_4_1_skeleton_ranking_matches_expected | pass; **known gap** for SN-PO-05: usage and price changes have no StR (SPEC §1, §5) |
| 12 | SN-TL-06 (also SN-TL-09) | StR 5.1.3.3; SR 1.4.1.7, SR 2.1.4 | F.1.7 Generate and Store Decision Record | `F1/generate_and_store_decision_record.py`; `F1/decision_record_schema.sql` | SR::test_SR_1_4_1_7_record_has_seven_sections_and_is_retrievable_after_restart; SR::test_SR_2_1_4_records_stored_in_sqlite_and_retrievable_after_session_ends; TL::test_SN_TL_06_5_1_3_3_stored_record_round_trips | pass (six-month retention not simulated) |
| 13 | SN-TL-06 | StR 5.1.5.1, 5.1.5.2; SR 1.4.1.9 | F.1.7 (retrieve), then F.1.2 to F.1.6 on current data, F.1.6 (changes), F.1.7 (store with `rerun_of`); F.1 `request_rerun_evidence`, `rerun_decision` | `F1/__init__.py`; `F1/report_selection_rationale.py` (`_ranking_changes`); `F1/generate_and_store_decision_record.py`; `app` POST /rerun (`rerun.html`) | RR::test_SR_1_4_1_9_every_model_listed_once_with_its_change; RR::test_SR_1_4_1_9_first_page_and_result_page_offer_rerun; RR::test_SR_1_4_1_9_new_model_ranks_first_without_language_model; RR::test_SR_1_4_1_9_new_record_linked_and_original_unchanged; RR::test_SR_1_4_1_9_rerun_data_request_covers_stored_metrics; RR::test_SR_1_4_1_9_unknown_record_is_not_found_and_nothing_stored; RR::test_SR_1_4_1_9_web_rerun_shows_both_rankings_and_new_record; RR::test_SR_1_4_1_9_web_unknown_record_is_not_found; TL::test_SN_TL_06_5_1_5_1_unknown_record_is_not_found; TL::test_SN_TL_06_5_1_5_2_rerun_uses_current_data | pass; SR 1.4.1.9 entered in Innoslate 2026-12-07 (deviation log item 25), and UC.8 is on `main` (PR #6) (updated 2026-12-16; was "not in Innoslate yet" and "held on `allyanna`") |
| 14 | SN-TL-06 | StR 5.1.5.2; SR 2.1.2 | Whole re-run path (C.1.7, C.1.3 to C.1.5), demonstration | same modules as row 13 | SR::test_SR_2_1_2_rerun_walkthroughs_within_10_minutes; TL::test_SN_TL_06_5_1_5_2_rerun_walkthrough_within_10_minutes | pass: 4 `rerun` walkthroughs logged 2026-12-07 with the UC.8.10 confirm step, about 4 s each (`docs/validation/walkthroughs.csv`; target 10 min) |
| 15 | SN-TL-07 | StR 5.1.6.1; SR 1.1.1, SR 1.4.1.1; CR 1.1.1, CR 1.4.4 | F.1.1.4 Distribute Confirmed Mapping; F.1.1 `split_confirmed_mapping` | `CM/distribute_confirmed_mapping.py`; `CM/_first_level.py`; `app` POST /confirm | TL::test_SN_TL_07_5_1_6_1_criterion_designation; SR::test_SR_1_1_1_accepts_designated_criteria_rejects_weighted_without_weight; SR::test_SR_1_1_1_empty_confirmed_mapping_rejected_by_every_entry_point; UI::test_SR_1_1_1_confirm_with_no_criterion_kept_returns_review_page_with_message; UI::test_SR_1_1_1_weighted_criterion_without_weight_rejected_422; SR::test_SR_1_4_1_1_confirmed_mapping_split_by_designation_unknown_metric_rejected; FR::test_CR_1_1_1_confirmed_mapping_of_each_scenario_accepted_and_passed_on; FR::test_CR_1_1_1_criterion_without_valid_designation_or_weight_rejected; FR::test_CR_1_1_1_criteria_mapper_rejects_empty_confirmed_mapping; UI::test_CR_1_1_1_confirm_ranks_with_the_confirmed_mapping_and_stores_record; UI::test_CR_1_1_1_edited_weight_and_removed_criterion_are_applied; UI::test_CR_1_1_1_hard_designation_excludes_failing_model; UI::test_CR_1_1_1_manual_row_is_added_to_the_confirmed_mapping; FR::test_CR_1_4_4_confirmed_mapping_reaches_all_five_downstream_subsystems; FR::test_CR_1_4_4_unusable_confirmed_mapping_rejected; RC::test_D_15_unhashable_field_in_confirmed_mapping_is_value_error; UI::test_D29_same_criterion_id_in_two_replies_confirms_with_defaults | pass |
| 16 | SN-TL-07 (via SR 1.4.1.1 children) | SR 1.4.1.1; CR 1.2.2, CR 1.2.5, CR 1.2.6, CR 1.3.2, CR 1.3.3, CR 1.3.4, CR 1.3.5 | F.1.1.4 Distribute Confirmed Mapping (flows 5.1, 5.2, 5.3) | `CM/distribute_confirmed_mapping.py` | FR::test_CR_1_2_2_hard_constraints_delivered_to_constraint_filter; FR::test_CR_1_2_5_required_metrics_delivered_to_evidence_retriever; FR::test_CR_1_2_6_ranking_engine_and_sensitivity_analyzer_receive_identical_weights; FR::test_CR_1_3_2_weighted_criteria_exchanged_with_sensitivity_analyzer; FR::test_CR_1_3_3_weighted_criteria_exchanged_with_ranking_engine; FR::test_CR_1_3_4_hard_constraints_exchanged_with_constraint_filter; FR::test_CR_1_3_5_required_metrics_exchanged_with_evidence_retriever | pass |
| 17 | SN-TL-07, SN-TL-09 | StR 5.1.6.2, 5.1.6.3; SR 1.4.1.3 | F.1.3 Apply Hard Constraints | `F1/apply_hard_constraints.py` | SR::test_SR_1_4_1_3_top_scorer_failing_hard_constraint_excluded_with_reason; TL::test_SN_TL_07_5_1_6_2_hard_constraint_removes_top_scorer; TL::test_SN_TL_07_5_1_6_3_exclusion_names_constraint; WS::test_SN_TL_07_5_1_6_3_skeleton_eu_scenario_excludes_all | pass |
| 18 | SN-TL-07, SN-TL-09 | StR 5.1.6.3; SR 1.4.1.8 (risk R4, ADR-0010) | F.1.2 Retrieve Model Data (`check_requested_models`); F.1.6 (page); F.1.7 (record); F.7 (`provide_known_models`) | `F1/retrieve_model_data.py`; `F1/report_selection_rationale.py`; `F1/generate_and_store_decision_record.py`; `F7/__init__.py`; `app` (`result.html`) | SR::test_SR_1_4_1_8_named_non_catalog_models_reported_in_presented_ranking_and_record; R4::test_T1 to test_T8 (12 tests: test_T1_model_in_index_not_in_catalog_is_flagged_with_alternatives_in_page_and_record, test_T2_only_catalog_models_named_nothing_flagged_and_ranking_unchanged, test_T3_same_missing_model_in_any_case_spacing_or_hyphens_is_flagged, test_T3_same_missing_model_named_several_ways_is_flagged_once, test_T4_catalog_name_that_prefixes_a_missing_name_does_not_hide_it, test_T4_one_catalog_and_one_missing_model_only_the_missing_one_is_flagged, test_T5_model_in_neither_catalog_nor_index_is_flagged_not_recognised, test_T5_numbers_in_ordinary_requirements_are_not_flagged, test_T6_no_known_models_list_states_the_check_could_not_run, test_T6_rationale_built_without_a_report_says_could_not_run, test_T7_missing_model_inside_a_hard_constraint_sentence_is_flagged_and_constraint_still_applies, test_T8_reopened_decision_record_still_lists_the_missing_models); R4::test_no_stored_known_models_list_is_none; R4::test_refresh_stores_every_listed_model_as_known_models_and_reports_catalog_gap; R4::test_result_page_shows_requested_but_not_compared_box | pass |
| 19 | SN-TL-08 | StR 5.3.1.1; SR 1.2.1, SR 2.1.1, SR 1.4.1 (whole F.1); CR 2.1.1 | F.1.2 Retrieve Model Data + F.7 Provide Benchmark Evidence; whole F.1 (demonstration) | `F1/retrieve_model_data.py`; `F7/__init__.py`; `app` | SR::test_SR_1_2_1_data_request_issued_for_every_candidate_in_catalog_of_10; SR::test_SR_2_1_1_full_comparison_walkthroughs_within_30_minutes; SR::test_SR_1_4_1_full_comparison_walkthrough_within_30_minutes; TL::test_SN_TL_08_5_3_1_1_compares_at_least_10_candidates; TL::test_SN_TL_08_5_3_1_1_full_comparison_walkthrough_within_30_minutes | pass (four `full_comparison` walkthroughs logged 2026-12-02) |
| 20 | SN-TL-08 | SR 2.1.1, SR 1.3.2 (SPEC §3 "Concurrent requests") | F.1.1 Propose Criteria Mapping (`propose_mapping`); F.8 `runtime_config` | `CM/__init__.py`; `F8/__init__.py` | CC::test_SPEC3_concurrent_requests_setting; CC::test_SPEC3_concurrent_retry_once_per_requirement; CC::test_SR_2_1_1_concurrency_is_bounded; CC::test_SR_2_1_1_concurrent_requests_keep_order_and_own_replies; CC::test_SR_2_1_3_concurrent_result_equals_sequential | pass |
| 21 | SN-TL-09 | StR 5.1.3.2; SR 1.1.3, SR 1.2.2, SR 1.4.1.7; CR 1.2.1, CR 1.3.1 | F.1.7 Generate and Store Decision Record; F.1.1 `compile_decision_basis` (flow 5.4); F.6 Provide Technical Decision Oversight (`choose_model`, STUB) | `F1/generate_and_store_decision_record.py`; `CM/_first_level.py`; `CM/distribute_confirmed_mapping.py`; `F1/__init__.py` (`record_decision`); `F6/__init__.py` (STUB, not called) | SR::test_SR_1_1_3_selection_appears_unchanged_in_record; SR::test_SR_1_2_2_record_has_seven_sections_and_sourced_evidence; SR::test_SR_1_2_2_hard_only_record_stored_with_empty_weights; SR::test_SR_1_2_2_record_still_refused_when_a_section_is_wrongly_empty; SR::test_SR_1_2_2_scenario_04_hard_only_record_has_empty_weights; SR::test_SR_1_2_2_web_confirm_hard_only_mapping_produces_record_with_empty_weights; TL::test_SN_TL_09_5_1_3_2_decision_record_has_all_sections; WS::test_SN_TL_09_5_1_3_2_skeleton_record_has_all_sections; WS::test_SN_TL_09_5_1_3_2_skeleton_record_without_selection; FR::test_CR_1_2_1_exported_record_holds_decision_basis_per_scenario; FR::test_CR_1_3_1_decision_basis_exchanged_with_decision_recorder; UI::test_A27_hard_only_mapping_shows_ranking_without_record | pass; xfail: UI::test_A27 (superseded by SR 1.2.2, deviation log T-8); **known gap**: no UI step selects a model (UC.1.17), so web records carry no selection |
| 22 | SN-TL-09 | StR 5.1.3.2; SR 2.1.3; CR 2.1.2 | F.1.3 to F.1.5 (deterministic ranking); F.1.1.4 (unmodified copies); F.8 (pinned model, ADR-0009) | `F1/apply_hard_constraints.py`; `F1/score_and_rank_candidates.py`; `F1/analyze_ranking_sensitivity.py`; `CM/distribute_confirmed_mapping.py`; `F8/__init__.py` | SR::test_SR_2_1_3_five_runs_with_unchanged_inputs_give_identical_ranking; DA::test_SR_2_1_3_default_model_is_the_pinned_build; DA::test_SR_2_1_3_empty_model_falls_back_to_pinned_build; DA::test_SR_2_1_3_model_override_is_respected; DA::test_SR_2_1_3_reply_from_pinned_model_is_returned; DA::test_SR_2_1_3_reply_from_unpinned_model_is_rejected; DA::test_SR_2_1_3_reply_without_model_field_is_accepted; FR::test_CR_2_1_2_distributed_copies_identical_to_confirmed_mapping; FR::test_CR_2_1_2_receivers_hold_the_confirmed_mapping_unmodified | pass |
| 23 | SN-PO-01, SN-PO-03, SN-PO-07 | StR 5.2.2.1; SR 1.4.1.6 | F.1.6 Report Selection Rationale (`tradeoff_summaries`) | `F1/report_selection_rationale.py` | PO::test_SN_PO_01_5_2_2_1_summaries_have_no_technical_terms; PO::test_SN_PO_03_5_2_2_1_states_gains_and_losses | pass |
| 24 | SN-PO-01, SN-PO-07 | StR 5.2.2.1; SR 2.1.6 | F.1.6 Report Selection Rationale (C.1.6) | `F1/report_selection_rationale.py` (`tradeoff_summaries`, `risk_report` basis text) | SR::test_SR_2_1_6_business_facing_output_has_no_restricted_terms | pass (restricted term list: every benchmark_id + SPEC §2 field names, team decision 2026-12-07, SPEC §5 Q7) |
| 25 | SN-PO-02 | StR 5.2.1.1; SR 1.4.1.6 | F.1.6 Report Selection Rationale (`monthly_cost`, placed in the F.1 package `__init__`) | `F1/__init__.py` | PO::test_SN_PO_02_5_2_1_1_monthly_cost_across_volumes | pass; not shown in the UI (no fields for requests/day or tokens) |
| 26 | SN-PO-02 | StR 5.2.1.1; SR 2.4.1; CR 2.4.1 | F.8 adapter / C.1.1.1 (no paid per-query calls) | `F8/__init__.py`; `CM/request_interpretation.py` | SR::test_SR_2_4_1_no_paid_external_calls_per_comparison; FR::test_CR_2_4_1_configuration_and_run_show_no_paid_calls | pass |
| 27 | SN-PO-04 | StR 5.2.3.1; SR 1.4.1.6 | F.1.6 Report Selection Rationale (`risk_report`) | `F1/report_selection_rationale.py`; `app` (result page "Business risks") | PO::test_SN_PO_04_5_2_3_1_risk_fields_reported; RK::test_5_2_3_1_*; UI::test_SN_PO_04_result_page_shows_risk_report_for_every_ranked_model | pass (low/medium/high rules, team decision 2026-12-07, SPEC section 5 Q8; switching cost follows the hosted-API rule, ADR-0014; shown on the result page since 2026-12-07) |
| 27a | SN-PO-04 | StR 5.2.3.2 (added 2026-12-07, ADR-0013); SR 1.4.1.6 | F.1.6 Report Selection Rationale (`risk_report`, `answer_consistency`); F.7 Provide Benchmark Evidence (manual-entry figure `output_consistency`) | `F1/report_selection_rationale.py`; `F7/__init__.py`; `app` (result page "Business risks", Answer consistency column) | PO::test_SN_PO_04_5_2_3_2_output_consistency_reported; PO::test_SN_PO_04_5_2_3_2_output_consistency_is_a_checked_manual_entry; UI::test_SN_PO_04_result_page_shows_risk_report_for_every_ranked_model | pass (value measured outside LLM Compass and entered by hand; `unknown` when none is entered, SPEC section 3 note) |
| 28 | SN-PO-06 | StR 5.2.4.1; SR 1.4.1.6 | F.1.6 Report Selection Rationale (`over_capability`, in the F.1 package `__init__`) | `F1/__init__.py` | PO::test_SN_PO_06_5_2_4_1_flags_over_capability_with_premium | pass (D-30 reading of "exceed" awaits team confirmation) |
| 29 | none (StR added Week 12, no SN) | StR 5.3.2.1; no SR | F.8 (runtime availability) | none | none | **known gap**: not met by the local runtime (ADR-0009, risk R2) |
| 30 | all | SR 1.4.1 (whole F.1) and the UC.1 walking-skeleton path | F.1 Provide LLM Selection Decision Support (UC.1 order) | `app` (`run_uc1`, `run_confirmed_mapping`); `F1/__init__.py`; `F7/__init__.py`; `F8/__init__.py` (`scenario_interpretation`, STUB) | WS::test_skeleton_runs_end_to_end; SR::test_SR_1_4_1_full_comparison_walkthrough_within_30_minutes (also row 19) | pass |

### Functions with no requirement (listed so every module appears somewhere)

| Function | Module | Requirement | Test | Status |
|---|---|---|---|---|
| F.2 Define Application Technical Needs | `backend/define_application_technical_needs/__init__.py` | none (no system requirement, `docs/traceability.md`) | none | docstring only, no code |
| F.3 Define Budget Constraints | `backend/define_budget_constraints/__init__.py` | none | none | docstring only, no code |
| F.4 Define Compliance Constraints | `backend/define_compliance_constraints/__init__.py` | none | none | docstring only, no code |
| F.5 Define Product Needs and Priorities | `backend/define_product_needs_and_priorities/__init__.py` | none | none | docstring only, no code |
| F.6 Provide Technical Decision Oversight | `backend/provide_technical_decision_oversight/__init__.py` | traced in `docs/traceability.md` only as the other end of SR 1.1.1, 1.1.3, 1.1.5, 1.2.2, 1.2.4, 1.2.5 | none (no test imports it) | `# STUB: Technical Lead`; 4 defs raise NotImplementedError; nothing calls them (`docs/route-table.md`) |

## (a) Modules under `backend/` that trace to no requirement (orphans)

How this was checked: every `.py` file under `backend/` outside `.venv`, `__pycache__` and
`node_modules` was listed (22 files). For each one, the source was grepped for SR, CR, StR and SN IDs,
and the function was looked up in `docs/traceability.md`. `tests/`, `backend/` and `contracts/`
were grepped for imports of the F.2 to F.6 packages.

Orphans found: **4**, plus 1 weak trace and 3 leftover folders.

1. `backend/define_application_technical_needs/__init__.py` (F.2)
2. `backend/define_budget_constraints/__init__.py` (F.3)
3. `backend/define_compliance_constraints/__init__.py` (F.4)
4. `backend/define_product_needs_and_priorities/__init__.py` (F.5)

   Each holds only a docstring: "No code: no SPEC.md requirement traces here ... The module stays
   so the repo mirrors the IDEF0." This is a documented team choice. The project rule, though, is
   "Only implement what traces to a SPEC.md requirement ID", and the Chapter 13 criterion is "no
   module tracing to nothing". The team should either keep them and say so in the report, or
   remove them. This draft does not decide.

Weak trace (not counted as an orphan): `backend/provide_technical_decision_oversight/__init__.py`
(F.6). Its source cites no requirement ID. Only `docs/traceability.md` ties it to SR arrows. No
test or code imports it.

Not modules: `backend/benchmark_data_sources/`, `backend/language_model_runtime/` and
`backend/llm_compass/` held only untracked `__pycache__/*.pyc` from the names before the 2026-10-22
rename. (Updated 2026-12-16: they no longer exist on the team laptop, and a clean clone never had them.)

Every other module (17 files) cites at least one SR or CR ID and appears in rows 1 to 30.

## (b) Requirements with no test or no module

How this was checked: every StR ID in SPEC §1 (22), every SR ID in SPEC §6 (36: 1.1.1 to 1.1.8,
1.2.1 to 1.2.5, 1.3.1 to 1.3.3, 1.4.1, 1.4.1.1 to 1.4.1.9, 2.1.1 to 2.1.6, 2.2.1, 2.3.1, 2.3.2,
2.4.1) and every CR ID in SPEC §7 (27) was matched against the test names from the run (180
distinct test functions) and against the requirement IDs cited in the module source.

| Requirement | No test | No module | Note |
|---|---|---|---|
| ~~SR 2.1.6 Business legibility~~ | closed 2026-12-07 | | test_SR_2_1_6 added once the team adopted the restricted term list |
| ~~StR 5.2.3.1 (SN-PO-04)~~ | closed 2026-12-07 | | `risk_report` built with the team's rules |
| StR 5.3.2.1 (no SN) | **yes** | **yes** | known gap; no SR derived from it |
| StR 5.4.1.1 (no SN) | no (via SR 2.2.1) | no | has no stakeholder need ID, so its row has no need |

All 27 CRs have at least one passing test. Of the 36 SRs, all 36 have at least one test (SR 2.1.6 since 2026-12-07), and only
SR 2.1.2 among them failed at the time of the run (rerun walkthroughs since logged, 2026-12-06 and 2026-12-07).

Gaps in needs, not requirements (SPEC §1): SN-PO-04 "output inconsistency" and SN-PO-05
"usage or price changes" have no StR.

## Inconsistencies noticed (for the reviewer; nothing was changed)

- `docs/traceability.md` gives SR 1.3.1, SR 1.4.1 and SR 2.1.1 as "fail: no walkthrough logged".
  All three now pass, because four `full_comparison` walkthroughs were logged on 2026-12-02.
- `docs/traceability.md` "Stakeholder requirements not met" still says `tradeoff_summaries`
  "does not exist; 2 tests red" for 5.2.2.1. It exists (`ee99f52`, 2026-11-30), and both tests
  pass. The SR 1.4.1.6 row in the same file already says pass.
- `docs/route-table.md` still says 5.1.5.x tests "stay strict xfail" and decision reuse is
  "Planned". POST /rerun was built on 2026-12-02 (later in the same file), and the markers were
  removed (T-9, T-10).
- `docs/traceability.md` gives F.2 to F.5 as "stub removed 2026-10-25", but the packages still
  exist with docstrings.
