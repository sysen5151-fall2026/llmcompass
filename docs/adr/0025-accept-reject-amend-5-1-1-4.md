# ADR-0025: A stakeholder requirement for accepting, rejecting and amending criteria (StR 5.1.1.4)

Status: Accepted (Khai Xin Kuan, 2026-12-07)

Traces to SN-TL-01 (new StR 5.1.1.4), SR 1.1.1, CR 1.1.1. Answers the last open part of SPEC
section 5 Q3. Supersedes ADR-0021's "kept assumption" for that part. No code or contract change.

## Context

The OpsCon has the Technical Lead review the proposed criteria and accept, reject or amend them
before anything is ranked (UC.1.6-UC.1.9). The build does this on the mapping review page: keep or
untick each criterion, change its threshold, designation or weight, or add a row. SR 1.1.1 and
CR 1.1.1 cover it and their tests pass. But no stakeholder requirement said the Technical Lead may
do it, so SPEC section 5 Q3 stayed open, and ADR-0021 kept it as an assumption.

## Decision

- **New StR 5.1.1.4 under SN-TL-01:** let the Technical Lead accept, reject or amend each
  proposed criterion before ranking. Verified by test: the ranking and the decision record use
  exactly the confirmed mapping.
- **Nothing to build.** The behavior exists. One test checks all three actions in one comparison;
  it passed on its first run because the behavior was already there.
- **Innoslate:** enter StR 5.1.1.4 and trace it to SR 1.1.1 (deviation log item 29). No diagram
  change: Confirmed criteria mapping is already an input from the Technical Lead.

## Consequences

- Every OpsCon step of UC.1 now has a stakeholder requirement except UC.1.17 (select a model),
  which is not built in UC.1 (ST-1).
