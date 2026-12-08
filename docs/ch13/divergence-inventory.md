# WP2 divergence inventory (Lab Manual Ch. 13; report sections 2.2 and 9.1)

Draft by an assistant agent, 2026-12-06, on branch `ch13-integration` (off `allyanna`, HEAD `97077a3`).
**This file is an inventory, not an ADR.** Under the course rule, the team writes the ADRs. Nothing
below is ADR text. It lists facts with their sources so the team knows which ADRs to write and which
existing ones to amend.

Citation conventions: `file:line` is a line in the working tree as of 2026-12-06. `docs/PLAN.md`
has uncommitted changes (the Chapter 13 section, lines 1531-1569); every other cited file is as
committed at `97077a3`. "dev-log" means `docs/deviation-log.md`. "contract" means `contracts/api-v1.yaml`.
Where I am unsure, the text says so.

---

## a. Existing ADRs

"Names stale model entities?" applies the grading criterion: "Divergences between the build and the
model are recorded as decision records naming the stale model entities." **yes** means the ADR names
specific model entities (IDEF0 functions or flows, SR or UC IDs, report tables) that the model has to
change or that no longer match the build. **partial** means it names components or Innoslate list
items but not the model entity that is now wrong. **no** means it names none.

| # | Title | Status (as written) | Divergence or decision it records | Model entities it names as stale or affected (quoted) | Innoslate update done? | Names stale model entities? |
|---|---|---|---|---|---|---|
| 0001 | Initial Toolchain | "Accepted" (0001:3); update 2026-11-22 (0001:30-32) | The original toolchain: PostgreSQL (Supabase), Netlify, and LM Studio local (0001:16-18). It is a baseline decision, not a divergence. Its storage choice was later reversed by ADR-0005, and its hosting choice was never carried out (see X-02). | none named | n/a | no |
| 0002 | Decision Basis Becomes an Internal Flow, F.1.1 -> F.1.7 | "Accepted (team, 2026-10-28). The Innoslate model update is pending." (0002:3) | No arrow carried the requirements, mapping and weights to F.1.7, so the code merged F.1 state (`_decision`) into the rationale. The team added flow 5.4 Decision basis (0002:5-23). | "F.1.1 Propose Criteria Mapping (new output), F.1.7 Generate and Store Decision Record (new input), new internal flow 5.4 Decision basis, 8.1 Selection rationale (its description is unchanged), SR 1.2.2, SR 1.4.1.1, SR 1.4.1.7" (0002:35-37) | **No: "pending"** (0002:3). The contract says flow 5.4 is "not yet on report Fig. 8 / Table 7" (contract:72). PLAN.md:857-858 lists "Add flow 5.4" as a model fix for the team. No later record says it was done. | yes |
| 0003 | The Ranking Carries Contributions and Figures, Not Scoring Internals | "Accepted (2026-10-28)" (0003:3) | The F.1.3-F.1.6 code had drifted from the contract (extra `evidence`, `normalized`, `gaps`). The code was made to conform (0003:5-25). | "F.1.3 Apply Hard Constraints, F.1.4 Score and Rank Candidates, F.1.5 Analyze Ranking Sensitivity, F.1.6 Report Selection Rationale; flows 7.2 Eligible candidates, 7.3 Exclusions, 7.4 Ranking; SR 1.4.1.3-1.4.1.6" (0003:40-42) | not stated | yes (listed as "affected"). Note: the code was brought back to the model, so these entities may not be stale. The remaining build-vs-SN-TL-02 effect is "every figure" rather than "figures used" (0003:28-31). Team to judge. |
| 0004 | Sensitivity Finding and Boundary Shapes Follow the Contract | "Accepted (2026-10-28)" (0004:3) | The remaining contract drift (7.5 fields, `score_breakdown`, LookupError on no data, `known_metrics=None`, F.1.7 rejections). The code conforms, and there are two contract corrections (0004:5-36). | "F.1.1 (Known metrics list control), F.1.2 Retrieve Model Data, F.1.5 Analyze Ranking Sensitivity, F.1.6 Report Selection Rationale, F.1.7 Generate and Store Decision Record; flows 7.5 Sensitivity finding and 8.1 Selection rationale; boundary outputs Presented ranking and sensitivity and Decision record; SR 1.2.2, SR 1.2.5, SR 1.4.1.5, SR 1.4.1.6, SR 1.4.1.7" (0004:51-55) | not stated | yes (same caveat as 0003) |
| 0005 | SQLite for local storage | "Accepted (team, 2026-11-03)" (0005:3) | PostgreSQL/Supabase was replaced by SQLite, one file per owning function (F.7, F.1.7) (0005:17-22). | "The model's storage element (Form report Table 7, row 2) changes from Option 1 to Option 2. That needs updating in Innoslate." (0005:35-36) | **No evidence it was done.** PLAN.md:983-985 lists "Form report Table 7's storage row changes to SQLite (ADR-0005)" under "Needs a team member or Innoslate". | yes |
| 0006 | C.1.1.1 sends interpretation requests; F.1.1 owns the re-send | "Proposed (Lab 9.4 reconcile, 2026-11-03). Needs team confirmation and the Innoslate entries ... items 5, 7, 8" (0006:3-4) | `send_interpretation_request` was kept outside the contract. The re-send went into the F.1.1 composition `propose_mapping` (dev-log D-05, D-25) (0006:13-20). | No IDEF0 entity named. It refers to "flow 2 and flow 3" and "C.8" (0006:15-16) and to Innoslate list items 5, 7, 8 (0006:4). | **No**: items 5, 7, 8 are still on the "To add in Innoslate" list (dev-log:127-130). **Status still "Proposed"**: no team acceptance is recorded. | partial |
| 0007 | Api mode is the default; Artificial Analysis free-tier endpoint | "Accepted (team, 2026-11-10)" (0007:3) | F.7 default mode changed from `file` to `api`. AA moved to the paged free-tier endpoint, and `aa_lcr_v1_1_percent` became a recorded gap (0007:16-27). | none named | n/a | no. It changes how C.7 / F.7 is realized and the long-context metric's availability (0007:31-33), but names no model entity. |
| 0008 | Criterion ids are unique per comparison (requirement-qualified) | "Accepted for the Lab 10.4 measurement (2026-11-15, Khai). Needs team confirmation and Innoslate item 24" (0008:3-4) | `propose_mapping` prefixes each criterion_id with its requirement_id (D-29) (0008:16-21). | Names components C.1.1.1, C.1.1.3, C.1.1.4 and the SPEC 3 prompt (0008:7-9, 0008:20-21), and "Innoslate item 24" (0008:4). It does not say which model entity (CR, IDEF0 flow) is stale. | **No**: item 24 is still on the list (dev-log:146). | partial |
| 0009 | Local runtime selected for F.8; model pinned to the measured build | "Accepted (team trade study, Week 12; implemented 2026-11-22)" (0009:3) | The trade study selected A (local runtime, C.8). The model identifier was pinned to `qwen2.5-7b-instruct-1m` Q4_K_M rather than the Q4_K_S that SPEC §3 named (0009:49-58). StR 5.3.2.1 is not met (0009:86-91). | Names the SPEC §3 model identifier as the thing that changed (0009:51) and "StR 5.3.2.1 is not met" (0009:86). Mentions the Innoslate alternatives "UC.1 with C.8, UC.1A with C.9" (0009:16-17) but does not say whether UC.1A / C.9 are now stale. | not stated. SPEC §3 has since been updated (SPEC.md:341). | partial |
| 0010 | R4 fallback: report requested models that are not in the catalog | "Accepted (implemented 2026-11-22)" (0010:3) | The SR 1.4.1.8 check was built in F.1.2. Three exchanges are not on IDEF0 A1. The F.1 boundary ICOM has no known-models control (0010:32-43, 61-63). | "Innoslate allocates SR 1.4.1.8 to no function yet" (0010:32). The table of three exchanges: "Stated requirements -> F.1.2", "Known models list (C.7) -> F.1.2", "7.6 Requested models report, F.1.2 -> F.1.6" (0010:38-42). "Adding the control to F.1's ICOMs is a model change." (0010:63) | **No**: "The team adds them to the model or accepts this divergence" (0010:35-36). PLAN.md:1398 still lists it as open. Contract flow 7.6 says "not yet on IDEF0 A1" (contract:130). | yes |
| 0011 | UC.8 re-evaluate a stored decision (rerun_decision, flow 9.1, rerun_of) | "Accepted (implemented 2026-12-02)" (0011:3) | Adds the UC.8 re-run, flow 9.1 (F.1.7 -> F.1.6), `rerun_of`/`changes`, and the F.1 boundary defs `request_rerun_evidence` and `rerun_decision` (0011:19-40). | Section "Divergence from the model (team to add in Innoslate, or accept)": "Re-evaluation request (Record ID), Technical Lead -> F.1", "9.1 Stored decision record, F.1.7 -> F.1.6", "UC.8 use case and its activity steps UC.8.1-UC.8.8" (0011:42-48) | **No**: dev-log item 25 (dev-log:147) is pending. SPEC.md:517-519 says "(Innoslate update pending)". UC.8 is not yet written in Innoslate (docs/use-cases/UC8-re-evaluate-past-selection.md:3; PLAN.md:1525-1528). | yes. **But UC.8 is held off main** (see section e). |

**Tally:** 11 ADRs. 6 name stale or affected model entities (0002, 0003, 0004, 0005, 0010, 0011).
3 are partial (0006, 0008, 0009). 2 name none (0001, 0007). Two are not accepted by the team as
written: 0006 is "Proposed", and 0008 is "Accepted for the Lab 10.4 measurement ... Needs team
confirmation". No ADR records an Innoslate update as done.

---

## b. Divergences between build and model/spec

Columns: **Covered by** = the ADR that records it, or "NO ADR". **Stale model entities** = named only
if the source names them; otherwise "to identify". **Innoslate fixed?** = only what the sources say.
**Disposition** is the resolution stated in the source.

### b.1 Chapter 9 deviation log (C.1.1 Criteria Mapper, raw commit `3be0122`)

Component for all D rows: C.1.1 (F.1.1.1-F.1.1.4), `backend/provide_llm_selection_decision_support/propose_criteria_mapping/`.
"Reconcile" = dev-log:165-180.

| ID / source | Component (IDEF0 / C.x) | Spec/model said | Build does (after reconcile) | Covered by | Stale model entities | Innoslate fixed? |
|---|---|---|---|---|---|---|
| D-01 dev-log:52 | F.1.1.1 / C.1.1.1 | Splitting rule not fixed (A30) | One non-blank line = one requirement; kept, promoted (dev-log:180) | ADR-0019 (2026-12-07; was NO ADR) | CR 1.1.4 lacks the rule (item 1) | Yes: item 1 entered in Innoslate 2026-12-07 |
| D-02 dev-log:53 | F.1.1.1 / C.1.1.1 | SR 1.2.3 "unaltered text" | Fixed code: text sent as typed, trimmed only (dev-log:167) | n/a (code fixed) | CR 1.2.3 (item 4, trimming) | Yes: item 4 entered in Innoslate 2026-12-07 |
| D-03 dev-log:54 | F.1.1.1 / C.1.1.1 | requirement_id format/scope unspecified | Positional `REQ-n`; kept, promoted (dev-log:180) | ADR-0019 (2026-12-07; was NO ADR) | CR 1.4.1 (item 2) | Yes: item 2 entered in Innoslate 2026-12-07 |
| D-04 dev-log:55 | F.1.1.1 / C.1.1.1 | "empty" undefined | Whitespace-only rejected; kept (dev-log:180) | ADR-0019 (2026-12-07; was NO ADR) | CR 1.1.4 (item 3) | Yes: item 3 entered in Innoslate 2026-12-07 |
| D-05 dev-log:56 | F.1.1.1 / C.1.1.1; flow 2/3 to C.8 | No contract op sends flow 2 | `send_interpretation_request` kept outside contract (dev-log:173) | ADR-0006 | CR 1.2.3 / CR 1.3.7 (item 5) | Yes: item 5 entered in Innoslate 2026-12-07 |
| D-06 dev-log:57 | F.1.1.1 / C.1.1.1 | Host check is the adapter's (SPEC 3) | Duplicate loopback check in C.1.1.1; kept (dev-log:180) | ADR-0019 (2026-12-07; was NO ADR) | CR 2.2.1 (item 6) | Yes: item 6 entered in Innoslate 2026-12-07 |
| D-07 dev-log:58 | F.1.1.1 | `# STUB` only for stubs | Fixed code (dev-log:168) | n/a | none | n/a |
| D-08 dev-log:59 | F.1.1.1, F.1.1.2 | "request log" named but undefined | `logging` at INFO; kept (dev-log:180). SPEC fix proposed, not recorded as done | ADR-0019 (2026-12-07; was NO ADR) | CR 1.2.3 (item 12) | Yes: item 12 entered in Innoslate 2026-12-07 |
| D-09 dev-log:60 | F.1.1.2 / C.1.1.2 | Retry-then-failed with no history input | Module-global `_failures` (validate_proposed_criteria.py:16); contained by `propose_mapping`; server runs `threaded=False` (app.py:251-253; dev-log:191) | ADR-0006 (containment) | CR 1.4.2 (item 8); contract validateProposedCriteria inputs | Yes: item 8 entered in Innoslate 2026-12-07 |
| D-10 dev-log:61 | F.1.1.2 | No input says which request a response answers | Contained (own one-element set) (dev-log:174) | ADR-0006 | item 8 | Yes: item 8 entered in Innoslate 2026-12-07 |
| D-11 dev-log:62 | F.1.1.2 | SPEC 7 "its request" vs contract "a request in the set" | Contained, contract unchanged (dev-log:174) | ADR-0006 | item 8; contract wording | Yes: item 8 entered in Innoslate 2026-12-07 |
| D-12 dev-log:63 | F.1.1.2 | Extra keys not ruled | Strict: extra keys invalid; kept (dev-log:180) | ADR-0019 (2026-12-07; was NO ADR) | CR 2.3.1 (item 9) | Yes: item 9 entered in Innoslate 2026-12-07 |
| D-13 dev-log:64 | F.1.1.2, F.1.1.4 | No criterion_id uniqueness rule | Duplicate rejected; kept (dev-log:180) | ADR-0019 (2026-12-07; was NO ADR (ADR-0008 builds on it)) | CR 1.4.2, CR 1.1.1 (item 10) | Yes: item 10 entered in Innoslate 2026-12-07 |
| D-14 dev-log:65 | F.1.1.2 | Bad response gives retry | Fixed code (dev-log:169) | n/a | none | n/a |
| D-15 dev-log:66 | F.1.1.4 | 422 gives ValueError | Fixed code (dev-log:170) | n/a | none | n/a |
| D-16 dev-log:67 | F.1.1.2 | `no_suitable_proxy` on failure unspecified | false; kept (dev-log:180) | ADR-0019 (2026-12-07; was NO ADR) | CR 1.4.2 (item 11) | Yes: item 11 entered in Innoslate 2026-12-07 |
| D-17 dev-log:68 | F.1.1.2, F.1.1.3 | No declared error | Contract fixed (A32) then code (dev-log:171) | n/a (contract) | none | n/a |
| D-18 dev-log:69 | F.1.1.3 / C.1.1.3 | Presenter has no requirement set input (Table 3) | Latest entry per requirement; kept (dev-log:180) | ADR-0019 (2026-12-07; was NO ADR) | Table 3 F.1.1.3 inputs; CR 1.4.3 (item 13) | Yes: item 13 entered in Innoslate 2026-12-07 |
| D-19 dev-log:70 | C.1.1.x comments | Comments accurate | Fixed code (dev-log:172) | n/a | none | n/a |
| D-20 dev-log:71 | C.1.1.2, C.1.1.4 | One public def per module | Extra public helpers; C.1.1.4 imports C.1.1.2; kept (dev-log:175; traceability.md:124) | ADR-0019 (2026-12-07; was NO ADR) | to identify (component coupling not in Table 3) | n/a |
| D-21 dev-log:72 | F.1.1.2 known-metrics control | SPEC 2 drops AA-Omniscience; SPEC 5 Q12 open | `aa_omniscience_index` still on list; contract wording fixed (dev-log:176) | ADR-0019 (2026-12-07; was NO ADR) | CR 1.1.2 (item 15); SPEC 5 Q12 | Yes: item 15 entered in Innoslate 2026-12-07 Q12 decided 2026-12-07 (ADR-0023): the item stays. |
| D-22 dev-log:73 | F.1.1.4 | 422 lists 3 cases | Also rejects bad operator/threshold/negative weight; kept (dev-log:180) | ADR-0019 (2026-12-07; was NO ADR) | CR 1.1.1 (item 14) | Yes: item 14 entered in Innoslate 2026-12-07 |
| D-23 dev-log:74 | F.1.1.4, F.1.7 | Empty/hard-only mapping unspecified; A27 | (a) empty rejected (A39); (b) hard-only record with empty weights (A38) | ADR-0019 (2026-12-07; was NO ADR (team decision recorded in SPEC.md:448, PLAN.md:1285-1323)) | SR 1.1.1, CR 1.1.1, SR 1.2.2 (items 16, 17) | Yes: items 16 and 17 entered in Innoslate 2026-12-07 |
| D-24 dev-log:75 | F.1.1.4 | No rule ties criterion requirement_id to set | Not checked; kept (dev-log:180) | ADR-0019 (2026-12-07; was NO ADR) | CR 1.1.1 (item 18) | Yes: item 18 entered in Innoslate 2026-12-07 |
| D-25 dev-log:76 | F.1.1 / re-send allocation | Re-send not allocated (A31) | In `propose_mapping` (dev-log:173) | ADR-0006 | CR 1.4.1 (item 7); allocation to C.1.1.1 proposed | Yes: item 7 entered in Innoslate 2026-12-07 |
| D-26 dev-log:77 | F.1.1.4 | 422 list silent on enums | Any proxy_strength/category accepted; kept, promoted | ADR-0019 (2026-12-07; was NO ADR) | CR 1.1.1 (item 20) | Yes: item 20 entered in Innoslate 2026-12-07 |
| D-27 dev-log:78 | F.1.1.4 / web UI | "number" not "finite" | Web UI rejects non-finite before C.1.1.4 | ADR-0019 (2026-12-07; was NO ADR) | CR 1.1.1 (item 21) | Yes: item 21 entered in Innoslate 2026-12-07 |
| D-28 dev-log:79 | F.1.1.1 | Uniqueness implied | Duplicate requirement ids accepted; kept | ADR-0019 (2026-12-07; was NO ADR) | CR 1.4.1 (item 22) | Yes: item 22 entered in Innoslate 2026-12-07 |
| D-29 dev-log:80 | F.1.1 composition | Uniqueness per response only | Prefixed ids `REQ-3:CRI-1` (contract A33, contract:197) | ADR-0008 | CR 1.4.4 / CR 2.1.2 (item 24) | Yes: item 24 entered in Innoslate 2026-12-07 |
| D-30 dev-log:81 | F.1 boundary `over_capability` (F.1.6 views) | 5.2.4.1 "exceed" undefined | Conservative reading; "Team to confirm" (dev-log:81). Row has no class or resolution column filled | ADR-0021 (2026-12-07; was NO ADR) | to identify (StR 5.2.4.1 wording) | n/a |
| T-1 dev-log:106 | contract | No ProposedCriteria schema | Contract fixed (dev-log:177) | n/a | none | n/a |
| T-2 dev-log:107 | contract | nullable on typeless oneOf | Contract fixed (dev-log:177) | n/a | none | n/a |
| T-3 dev-log:108 | CR 1.2.4/1.3.6/1.4.3/2.1.1 verification | No walkthrough label | SPEC 7 note added (dev-log:178) | ADR-0019 (2026-12-07; was NO ADR) | verification method (item 19) | No (item 19) |
| T-4..T-6 dev-log:109-111 | - | repeats of D-04, D-16, D-23 | see those rows | - | - | - |
| T-7 dev-log:112 | F.1.1 first vs second level | Return orders differ | Contract A28 fixed (dev-log:179) | n/a | none | n/a |
| T-8 dev-log:113 | test A27 | Old A27 rule | Test strict-xfailed (user decision) | ADR-0021 (2026-12-07; was NO ADR) | none (A27 superseded by A38) | n/a |
| T-9 dev-log:114 | F.1.7 retrieve | `NO_RETRIEVAL_ARROW` xfail | Marker removed on one test (team 2026-11-28) | ADR-0021 (2026-12-07; was NO ADR) | "no retrieval/re-run input on the IDEF0" (dev-log:114) | No |
| T-10 dev-log:115 | F.1 re-run | 5.1.5.2 had no SR | Markers removed; SR 1.4.1.9 | ADR-0011 | "re-evaluation request arrow into F.1 and flow 9.1 on IDEF0 A1" (dev-log:115) | Yes: item 25 entered in Innoslate 2026-12-07 |
| Item 23 dev-log:145 | C.1.1.2 | No unit check (demo rehearsal 2026-11-03) | Units not checked; Technical Lead catches them | ADR-0019 (2026-12-07; was NO ADR) | CR 1.4.2 / CR 2.3.1 (item 23) | Yes: item 23 entered in Innoslate 2026-12-07 |

### b.2 Model, spec and contract divergences outside the Chapter 9 log

IDs `X-nn` are this inventory's own labels.

| ID / source | Component (IDEF0 / C.x) | Spec/model said | Build does | Covered by | Stale model entities | Innoslate fixed? |
|---|---|---|---|---|---|---|
| X-01 ADR-0001:16; ADR-0005 | C.1.7, C.7 storage | PostgreSQL (Supabase) | SQLite, one file per owning function | ADR-0005 | "Form report Table 7, row 2" (0005:35) | Not recorded (PLAN.md:983-985) |
| X-02 ADR-0001:17; docs/deployment.md:10-12 | Hosting / physical architecture | Netlify hosting | "Everything runs on one team laptop. Nothing is deployed to Netlify yet" (deployment.md:10). README.md:223-224 and docs/environment.md:12-13 still list Supabase and Netlify | ADR-0016 (2026-12-07); before that, ADR-0005:8-9 and ADR-0009 gave the reason in passing | to identify (Form report §2.3 / physical architecture; I did not find the model entity in the repo) | not stated |
| X-03 ADR-0002; contract:72 | F.1.1 -> F.1.7 flow 5.4 | No arrow | Flow 5.4 Decision basis | ADR-0002 | flow 5.4, F.1.1, F.1.7 (0002:35-37) | No ("pending", 0002:3) |
| X-04 contract A3 (contract:167) | F.1.7 parameter order | Report Table 4: Model selection, Selection rationale | (selection_rationale, model_selection, decision_basis); "CONFLICT TO CONFIRM with the team" | partly ADR-0002 (covers the optional 5.4, 0002:19-22; not the order) | Table 4 F.1.7 input order | not stated |
| X-05 ADR-0003, ADR-0004 | F.1.3-F.1.7 | Contract written from model | Code conformed (23 divergences found before the refactor, PLAN.md:825-829) | ADR-0003, ADR-0004 | as listed (0003:40-42; 0004:51-55) | not stated |
| X-06 PLAN.md:987-990 | F.8 / C.8, F.1.1 known-metrics control | SPEC §3 request carries only `requirement_id` and `text` | Adapter gives the runtime the allowed metrics from `benchmark_map.json` and SPEC §2 fields: "The known metrics list reaches C.8 without an IDEF0 arrow" | ADR-0017 (2026-12-07) | to identify (IDEF0 A-0 F.8 ICOMs; SPEC §3 request) | not stated |
| X-07 PLAN.md:266-277, 471-472 | F.8 `interpretation_request`; F.7 `data_request` | Modeled as control | Code follows the model (keyword-only) "until the model changes" (PLAN.md:276-277) | ADR-0021 (2026-12-07; was NO ADR. This is a model finding; the build does not diverge.) | F.8 and F.7 ICOM roles (PLAN.md:266-277) | not stated; "Not resolved" (PLAN.md:471-472) |
| X-08 PLAN.md:287-293, 461-462; contract A5 (contract:169) | F.1 clock / `today` | "no 'today' flow on the IDEF0" (A5) | Mechanism clock `date.today()`. `rerun_decision(record_id, candidates, today, ...)` takes `today` as a positional input (backend/provide_llm_selection_decision_support/__init__.py:324; ADR-0011:39). PLAN.md:1482 had planned it as keyword-only (`*, today`) | ADR-0018 (2026-12-07) for the date input; ADR-0011 names the `rerun_decision` signature | to identify (F.1 A-0 has no `today` input) | not stated |
| X-09 PLAN.md:1036-1037; contract A28 | F.1.1 first level vs C.1.1.1-C.1.1.4 | Form Table 3: F.1.1 is realized by four components | "F.1's boundary still uses" the Chapter 4-7 `_first_level.py` defs; "Re-basing them on the four components is open." The UI path uses `propose_mapping` | partly ADR-0006 / ADR-0008 (they cover `propose_mapping` only) | to identify | n/a |
| X-10 ADR-0002:25-29; PLAN.md:450-451 | F.1 (C.1) state between boundary calls | All data on arrows | F.1.1 keeps stated requirements and `_decision` keeps the rationale as mechanism state between UC.1 calls | ADR-0002 (consequences) | not named as stale | n/a |
| X-11 SPEC.md:348; PLAN.md:1428-1432; commit `a642c5d` | F.1.1 `propose_mapping` / C.1.1.1 -> C.8 | Trade study measured sequential requests (SPEC.md:348; ADR-0009 EC.2) | `LLM_CONCURRENT_REQUESTS` (1-8, default 1); thread pool in `propose_mapping` (propose_criteria_mapping/__init__.py:14, 77-81) | ADR-0015 (2026-12-07) | to identify (UC.1.4 duration in Innoslate simulation; ADR-0009 EC.2 basis) | not stated |
| X-12 app.py:251-253; dev-log:191 | Web server runtime (F.6 side) | none | `app.run(threaded=False)`: one comparison at a time, because of D-09's module state | ADR-0020 (2026-12-07) | to identify | n/a |
| X-13 ADR-0009:49-58; PLAN.md:1222 | F.8 / C.8 model | SPEC §3 / deployment.md: Q4_K_S `qwen2.5-7b-instruct` | Pinned `qwen2.5-7b-instruct-1m` Q4_K_M; reply from other model rejected | ADR-0009 | SPEC §3 identifier (now updated, SPEC.md:341) | n/a |
| X-14 ADR-0009:86-91; traceability.md:112 | F.8 / C.8 availability | StR 5.3.2.1 | Not met (one laptop) | ADR-0009 | "StR 5.3.2.1" (0009:86) | n/a (known gap) |
| X-15 ADR-0009:16-17 | Innoslate alternatives C.9, UC.1A | Both modeled and simulated | C.9 / UC.1A not selected | ADR-0009 | to identify. The ADR does not say whether UC.1A / C.9 are retired or kept as an alternative | not stated |
| X-16 ADR-0007 | F.7 / C.7 | `file` default; retired AA endpoint | `api` default; free-tier paged endpoint; LCR is a gap | ADR-0007 | none named | n/a |
| X-17 ADR-0010; SPEC.md:533-539 | F.1.2 / C.1.2; flow 7.6 | SR 1.4.1.8 allocated to no function | Built in F.1.2 + 3 exchanges not on A1 | ADR-0010 | named (0010:32-42, 63) | No (PLAN.md:1398) |
| X-18 ADR-0010:61-63; __init__.py:268, 324-325 | F.1 boundary ICOMs | No known-models control on F.1 | `present_ranking_and_sensitivity` has none (reports could_not_run); app.py runs the check; `rerun_decision` **does** take `known_models` as a keyword control | ADR-0010 (for the gap); ADR-0011:38-40 (for rerun_decision) | "Adding the control to F.1's ICOMs is a model change" (0010:63) | No |
| X-19 ADR-0011; dev-log:147 | F.1, F.1.6, F.1.7; flow 9.1; UC.8 | No re-run arrow, SPEC 5 Q3 | UC.8 built on `allyanna` / `ch13-integration` only | ADR-0011 | named (0011:44-48) | Yes: item 25 entered in Innoslate 2026-12-07 |
| X-20 PLAN.md:1485 vs ADR-0011:34-37 | F.1.7 SQLite schema | Plan A3: schema gets a `rerun_of` column | No new column; link kept in record JSON | ADR-0011 | n/a (plan, not model) | n/a |
| X-21 PLAN.md:777-786, 860; PLAN.md:258-265 | UC.1.19 Export; F.6 `decision_record` | UC.1.19 Export step in the model | "UC.1.19 Export is planned, and needs an IDEF0 output arrow first." No export entry point is listed in the route audit (PLAN.md:770-773). Whether export was later built is **not checked**. | ADR-0021 (2026-12-07; was **NO ADR**) | UC.1.19; F.6 decision_record (terminal arrow) | not stated Export built 2026-12-07 (ADR-0022): the F.6 `decision_record` arrow now carries the downloaded record, so it is no longer stale. |
| X-22 PLAN.md:785, 859-860 | Model hygiene | - | Rename UC.1.16; remove stray loop on F.1.3 output; F.1.6/F.1.7 have no control | ADR-0021 (2026-12-07; was NO ADR (model-only fixes)) | UC.1.16; F.1.3 7.2 arrow; F.1.6, F.1.7 controls | not stated |
| X-23 PLAN.md:413-415 | SR 1.2.2 | "six sections" but lists seven | Record has seven sections | ADR-0021 (2026-12-07; was NO ADR (requirement text)) | SR 1.2.2 statement | not stated |
| X-24 PLAN.md:1218-1236 (Lab 10.4) | UC.1 simulation parameters | Simulated UC.1.4 / UC.1.11 / software-action durations | Measured values differ. Decision: "update UC.1.4, UC.1.11 and software-action parameters; no architecture change" (PLAN.md:1229-1230) | ADR-0021 (2026-12-07; was NO ADR (decision is in docs/validation/measured-behavior.md, per PLAN.md:1229)) | "UC.1.4 / UC.1.11 / software-action durations" (PLAN.md:1236) | Open item (PLAN.md:1236) |
| X-25 traceability.md:115; SPEC.md:427-428 | F.1.6 / C.1.6 `risk_report` | StR 5.2.3.1 | Not built (no scale or data) | Resolved 2026-12-07: `risk_report` built (commit 44f8744; SPEC section 5 Q8 answered), shown on the result page (ADR-0013, ADR-0014) | to identify (SR 1.4.1.6 traces 5.2.x, SPEC.md:511) | n/a |
| X-26 traceability.md:84 vs :114; PLAN.md:1445; commit `ee99f52` | F.1.6 `tradeoff_summaries` | StR 5.2.2.1; SR 2.1.6 not verifiable | **Built** in `ee99f52` (on main), but traceability.md:114 and PLAN.md:1445 still say "Not built" | Resolved: `tradeoff_summaries` built (ee99f52); SR 2.1.6 test added 2026-12-07 (restricted term list, SPEC section 5 Q7) | SR 2.1.6 restricted term list (SPEC 5 Q7) | n/a |
| X-27 PLAN.md:1447-1448 | Web UI (F.6) monthly cost | SPEC §2: operator enters requests/day and tokens | No form fields; `monthly_cost` only at the F.1 boundary | ADR-0021 (2026-12-07; was NO ADR) | to identify | n/a |
| X-28 PLAN.md:1330 | R4.M2 | Mitigation action 4 | Not built | ADR-0021 (2026-12-07; was NO ADR (risk register)) | R4.M2 | n/a |
| X-29 PLAN.md:977-981 | F.7 pull; F.1.7 store | SPEC §2 silent | A model missing from one AA response is left out of that pull; old JSON records not read by SQLite | ADR-0021 (2026-12-07; was NO ADR) | none | n/a |
| SPEC §5 Q1-Q12 (SPEC.md:405-435) | various | open questions | Each assumed in the contract: Q5 relative (A7, contract:171), Q9 stale figures kept (A6, contract:170), Q12 omniscience kept (D-21); Q3 answered by UC.8 (SPEC.md:414-416); Q7 and Q8 are known gaps (X-25, X-26) | ADR-0021 (2026-12-07; was NO ADR (assumptions A6, A7)) | SPEC §5 items, not model entities | n/a Q2 answered by ADR-0024, Q12 by ADR-0023 (2026-12-07). |
| Contract A1-A42 (contract:164-206) | F.1.1-F.1.7 | - | A3 (X-04), A5 (X-08), A6/A7 (SPEC §5), A24 (boundary exchanges out of scope), A28 (X-09), A31-A33 (ADR-0006, 0008), A34-A37 (ADR-0010), A38-A39 (D-23), A40-A42 (ADR-0011). Others restate the model or fix shapes. No A26 gap; A26 and A27 are out of order in the file (contract:190-191); A39 is after A42 (contract:206) | as listed | as listed | - |
| Contract version history (contract:4, 16-28) | - | - | Header describes v1.1.0, v1.2.0 and v1.5.0. v1.3.0 (A38) and v1.4.0 (A39) are referred to only in dev-log:74 and dev-log:138, not in the header | - | - | - |

**Counts (b):** 30 D rows + 10 T rows + item 23 = 41 deviation-log entries. Of these, 7 were fixed in
code or contract and leave no divergence (D-02, D-07, D-14, D-15, D-17, D-19, plus T-1, T-2 and T-7
contract-only); T-4 to T-6 are duplicates. 29 X rows. That makes about **58 open divergences**
(41 - 10 resolved or duplicate + 29 X rows - 2 X rows that are not divergences, X-07 and X-20 plan-only).
The count depends on how the team groups them; I am not confident in an exact figure. Of the open
ones, **about 40 have no ADR**. Most are CR-level spec gaps that are dispositioned as "promote to
Innoslate" rather than as architecture decisions.
Update 2026-12-07: ADR-0015 to ADR-0018 now record X-11, X-02, X-06 and X-08, so about 36 remain
without an ADR (X-12 is the next candidate).
Update 2026-12-07 (team option A): ADR-0019 records the 19 Criteria Mapper specification gaps
(D-01 to D-28, T-3, item 23) and ADR-0020 records X-12.
ADR-0021 records the rest (X-07, X-21 to X-24, X-27 to X-29, D-30, T-8, T-9, SPEC section 5), and
X-25 and X-26 are resolved (built), so every divergence row now has a decision record.

---

## c. Divergences needing a team-written ADR

These are NO-ADR rows that change an interface, component allocation, runtime, data store or hosting,
not only a CR wording. Facts only. The team decides the wording, and whether each one is an ADR or an
accepted known gap.

1. **Concurrent interpretation requests and the single-threaded server (X-11, X-12; touches D-09).**
   - **Recorded 2026-12-07 in ADR-0015 (concurrent requests; X-12 single-threaded server still has no ADR of its own).**
   - What changed: commit `a642c5d` added `LLM_CONCURRENT_REQUESTS` (1-8, default 1). `propose_mapping`
     sends requests on a thread pool (propose_criteria_mapping/__init__.py:14, 77-81; SPEC.md:348;
     PLAN.md:1428-1432).
   - Separately, `app.run(threaded=False)` serializes comparisons, because C.1.1.2 keeps a module-global
     retry count (app.py:251-253; validate_proposed_criteria.py:16; dev-log:191).
   - Recorded: SPEC §3 row and PLAN only. ADR-0006 covers the re-send location but not concurrency
     or the server threading.
   - Stale-looking entities: the trade study measured sequential requests (SPEC.md:348; ADR-0009 EC.2,
     0009:29). The Innoslate UC.1 simulation's UC.1.4 duration. I have not checked whether the model
     shows requests as sequential.
   - Unsure: whether `_failures` is safe under the thread pool. Each thread uses a different
     `(requirement_id, text)` key, so it is probably fine, but nobody has verified it. This is for WP3.
2. **Hosting: Netlify and Supabase not used; everything runs on one laptop (X-02).**
   - **Recorded 2026-12-07 in ADR-0016.**
   - ADR-0001:16-17 chose Supabase and Netlify. ADR-0005 reversed storage only.
   - docs/deployment.md:10-12 records "Nothing is deployed to Netlify". README.md:223-224 and
     docs/environment.md:12-13 still say Supabase/Netlify.
   - No ADR records the hosting decision.
   - Stale-looking entities: the physical architecture / Form report §2.3 hosting element (to identify).
3. **Known metrics list delivered to C.8 without an arrow (X-06).**
   - **Recorded 2026-12-07 in ADR-0017.**
   - The F.8 adapter puts the allowed metrics (benchmark_map.json + SPEC §2 fields) into the prompt.
     The SPEC §3 request carries only `requirement_id` and `text` (PLAN.md:987-990).
   - Stale-looking entities: the IDEF0 ICOMs of F.8 (no Known metrics list control), and the SPEC §3
     request schema.
4. **`today` / clock as an F.1 input (X-08).**
   - **Recorded 2026-12-07 in ADR-0018.**
   - Contract A5 (contract:169) says there is "no 'today' flow on the IDEF0".
   - UC.1 uses the mechanism clock. `rerun_decision` takes `today` as a positional **input**
     (__init__.py:324; ADR-0011:39), while PLAN.md:1482 planned it as keyword-only.
   - Stale-looking entity: F.1 A-0 ICOMs, which have no date input or control.
5. **F.1.7 parameter order (X-04).**
   - Contract A3 (contract:167) orders the inputs (selection_rationale, model_selection, decision_basis)
     against report Table 4. It is marked "CONFLICT TO CONFIRM with the team".
   - ADR-0002 covers only why 5.4 is optional.
   - Stale-looking entity: Table 4 F.1.7 input list.
6. **F.1.1 first-level realization not rebased on C.1.1.1-C.1.1.4 (X-09).**
   - The F.1 boundary still uses the Chapter 4-7 `_first_level.py` defs. `propose_mapping` is a
     composition that holds the re-send (ADR-0006) and the id prefix (ADR-0008).
   - "Re-basing them on the four components is open" (PLAN.md:1036-1037).
   - Stale-looking entities: Form Table 3 / Figure 4, which allocate F.1.1 entirely to C.1.1.1-C.1.1.4.
     That allocation has no composition element. To confirm.
7. **UC.1.19 Export and the F.6 decision-record arrow (X-21).**
   - The model has UC.1.19 Export. The audit found no entry point and said it "needs an IDEF0 output
     arrow first" (PLAN.md:777-786).
   - Stale-looking entities: UC.1.19 and the F.6 `decision_record` terminal arrow (PLAN.md:258-265).
   - I did not check whether an export was built later.

Also relevant, but recorded elsewhere rather than as a missing ADR:
- **Amend rather than write new:** ADR-0006 and ADR-0008 are not team-accepted (0006:3, 0008:3). They
  also name Innoslate items rather than the stale entity.
- **Amend:** ADR-0009 does not say what happens to C.9 / UC.1A (X-15). ADR-0007 names no model entity.
- **Not ADRs but model updates owed:** X-24 (simulation durations, PLAN.md:1236), X-22 (UC.1.16
  rename, F.1.3 loop, F.6/F.7 controls), and the 25 "To add in Innoslate" items (dev-log:123-147).
  Only item 17 is recorded as done.
- **Record inconsistency to fix:** X-26. traceability.md:114 and PLAN.md:1445 say 5.2.2.1 is "Not
  built" although `ee99f52` built `tradeoff_summaries` (traceability.md:84).

---

## d. Chapter 9 deviation log summary (as stated)

Source: dev-log:152-159 (summary) and dev-log:161-195 (reconciliation).

| Class | Count | Rows | Disposition (dev-log:165-180 unless noted) |
|---|---|---|---|
| spec defect | 19 | D-01, 03, 04, 08, 09, 10, 11, 12, 16, 17, 18, 21, 23, 24, 25, 26, 27, 28, 29 | D-17: contract then code fixed. D-21: contract wording fixed, list unchanged. D-09/10/11: contained, contract unchanged. D-25: kept under ADR-0006. D-29: fixed, ADR-0008 (dev-log:80). D-23: (a) and (b) resolved 2026-11-22 (dev-log:74). D-26/27/28: kept, promoted (dev-log:77-79). The rest: "Kept as generated, promoted" to Innoslate. |
| assistant error | 4 | D-07, D-14, D-15, D-19 | All "Fixed code" |
| unrequested addition | 6 | D-02, D-05, D-06, D-13, D-20, D-22 | D-02 fixed code. D-05 kept under ADR-0006. D-20 kept. D-06, D-13, D-22 kept, promoted. |
| **Total classed** | **29** | | |
| unclassified | 1 | D-30 (dev-log:81, added 2026-11-28) | "Team to confirm". The class and resolution cells are empty. |
| test-writer / auditor spec defects | 10 | T-1 to T-10 | T-1, T-2, T-7: contract fixed. T-3: SPEC 7 note. T-4 to T-6: duplicates. T-8: strict xfail. T-9, T-10: xfail markers removed. |
| Innoslate list | 25 items | dev-log:123-147 | Item 17 done (SR 1.2.2 export). Item 16 decided, "to be entered". Items 1-15 and 18-25: no record of entry. |

Two count discrepancies the team should know about:
- PLAN.md:1030-1031 says "25 deviations (15 spec defects ...) ... 19 items for Innoslate". That was
  the count before D-26 to D-29 and items 20 to 25 were added.
- The summary table (dev-log:159) says 29 and does not include D-30.

---

## e. UC.8 situation

Facts:
- UC.8 is in commit `97077a3` (contract v1.5.0, ADR-0011, SR 1.4.1.9, `/rerun`). Only `allyanna`,
  `origin/allyanna` and `ch13-integration` contain it. It is **not on `origin/main`** (checked with
  `git branch -a --contains 97077a3`).
- "Held on `allyanna`, not merged to main or shown in the demo yet (team, 2026-12-02)" (PLAN.md:1527-1528).
- Chapter 13 assumption: "whether it is in the handed-in build is a team decision" (PLAN.md:1539-1540).
- The use case is a draft until Turkhan's Innoslate version exists (UC8 doc:3; PLAN.md:1525-1527).

**If UC.8 is included in the handed-in build**, these model entities are stale (the build has them
and the model does not):
- IDEF0 A1: the "Re-evaluation request (Record ID), Technical Lead -> F.1" input, and flow
  "9.1 Stored decision record, F.1.7 -> F.1.6" (ADR-0011:44-47; contract:132-142; dev-log:147).
- The UC.8 use case and activity steps UC.8.1-UC.8.8. They are not yet in Innoslate (ADR-0011:48;
  UC8 doc:3). The repo step numbers may change when Turkhan's version lands.
- SR 1.4.1.9: no record that it is in Innoslate yet (dev-log item 25; SPEC.md:517-519 "Innoslate
  update pending").
- F.1 boundary ICOMs: `request_rerun_evidence`, `rerun_decision`, the `today` input and the
  `known_models` control (X-08, X-18).
- The DecisionRecord data entity gains `rerun_of` / `changes` (contract A42). Whether the model holds
  a decision-record data entity is to check.
- Open verification: SR 2.1.2 and the 5.1.5.2 walkthrough test stay red until a timed `rerun`
  walkthrough is logged (ADR-0011:52-53; traceability.md:179-180). This affects tests, not the model.

**If UC.8 is excluded** (the handed-in build is main without `97077a3`):
- These describe a feature that is not in the build: ADR-0011, contract v1.5.0 (flow 9.1, A40-A42),
  SPEC.md SR 1.4.1.9 (SPEC.md:513, 530, 517-519), dev-log T-10 and item 25, and the UC.8 doc. On main
  these files do not include UC.8, so this is only a problem if the report cites them from this branch.
- StR 5.1.5.1 / 5.1.5.2 (SN-TL-06) go back to "no SR, no arrow". On main the 5.1.5.2 tests keep the
  strict xfail `NO_RETRIEVAL_ARROW` (dev-log:114-115). They would need a known-gap row like
  traceability.md:109-115. SPEC §5 Q3 for re-run reopens.
- If Turkhan enters UC.8 in Innoslate anyway, the model has UC.8, the re-run arrow and flow 9.1 with
  no build behind them. These are stale in the other direction (model ahead of build).
- F.1.7 retrieve (`retrieve_decision_record`) exists on main either way (dev-log:114, T-9). Only the
  re-run is affected.
