# Project plan: LIMS Validation (synthetic)

## Summary

- Deterministic plan: **52 working days**, finish **2026-06-16**
- Monte Carlo (10,000 runs): P50 **59d**, P80 **61d**, P90 **62d**
- Probability of finishing within the deterministic plan: **<1%**
- Critical path (9 critical tasks): `T1 -> T2 -> T3 -> T4 -> T5 -> T6 -> T7 -> T8 -> T9`

## Gantt chart

![Gantt](gantt.png)

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %d %b
  title LIMS Validation (synthetic)
  section Plan
  Validation plan :crit, T1, 2026-04-06, 2026-04-10
  Requirements spec :crit, T2, 2026-04-13, 2026-04-22
  Risk assessment :crit, T3, 2026-04-23, 2026-04-28
  Test protocol authoring :crit, T4, 2026-04-29, 2026-05-12
  QA review of protocols :crit, T5, 2026-05-13, 2026-05-19
  Test execution :crit, T6, 2026-05-20, 2026-06-02
  Deviation resolution :crit, T7, 2026-06-03, 2026-06-09
  Summary report :crit, T8, 2026-06-10, 2026-06-12
  QA release decision :crit, T9, 2026-06-15, 2026-06-16
```

## Critical path

![Critical path network](critical_path.png)

| Task | Name | Owner | Dur (d) | Start | End | Slack |
|---|---|---|---|---|---|---|
| **T1** | Validation plan | Unassigned | 5 | 2026-04-06 | 2026-04-10 | 0 |
| **T2** | Requirements spec | Unassigned | 8 | 2026-04-13 | 2026-04-22 | 0 |
| **T3** | Risk assessment | Unassigned | 4 | 2026-04-23 | 2026-04-28 | 0 |
| **T4** | Test protocol authoring | Unassigned | 10 | 2026-04-29 | 2026-05-12 | 0 |
| **T5** | QA review of protocols | Unassigned | 5 | 2026-05-13 | 2026-05-19 | 0 |
| **T6** | Test execution | Unassigned | 10 | 2026-05-20 | 2026-06-02 | 0 |
| **T7** | Deviation resolution | Unassigned | 5 | 2026-06-03 | 2026-06-09 | 0 |
| **T8** | Summary report | Unassigned | 3 | 2026-06-10 | 2026-06-12 | 0 |
| **T9** | QA release decision | Unassigned | 2 | 2026-06-15 | 2026-06-16 | 0 |

## Schedule risk (Monte Carlo)

![Finish distribution](mc_histogram.png)

## Predicted failure points

| Rank | Task | Severity | Likelihood of >10% overrun | Critical in | Expected delay (d) |
|---|---|---|---|---|---|
| 1 | T4 Test protocol authoring | Medium | 54% | 100% | 1.4 |
| 2 | T6 Test execution | Medium | 53% | 100% | 1.4 |
| 3 | T2 Requirements spec | Medium | 54% | 100% | 1.1 |
| 4 | T7 Deviation resolution | Low | 54% | 100% | 0.7 |
| 5 | T5 QA review of protocols | Low | 54% | 100% | 0.7 |
| 6 | T1 Validation plan | Low | 53% | 100% | 0.7 |
| 7 | T3 Risk assessment | Low | 54% | 100% | 0.6 |
| 8 | T8 Summary report | Low | 54% | 100% | 0.4 |

### T4: Test protocol authoring (Medium)

- Why: On the longest path in 100% of simulations
- Why: 54% chance of running >10% over its 10-day plan
- Why: Expected overrun 1.4 days
- Recommendations:
  - Shift test-script authoring left and run a dry-run to remove script defects before formal execution.
  - Reserve defect-fix capacity explicitly; formal execution with zero rework allowance is not a plan.

### T6: Test execution (Medium)

- Why: On the longest path in 100% of simulations
- Why: 53% chance of running >10% over its 10-day plan
- Why: Expected overrun 1.4 days
- Recommendations:
  - Shift test-script authoring left and run a dry-run to remove script defects before formal execution.
  - Reserve defect-fix capacity explicitly; formal execution with zero rework allowance is not a plan.

### T2: Requirements spec (Medium)

- Why: On the longest path in 100% of simulations
- Why: 54% chance of running >10% over its 8-day plan
- Why: Expected overrun 1.1 days
- Recommendations:
  - Baseline scope with a change-control gate; every addition must name what it displaces.
  - Split the task into deliverables with their own acceptance criteria.

### T7: Deviation resolution (Low)

- Why: On the longest path in 100% of simulations
- Why: 54% chance of running >10% over its 5-day plan
- Why: Expected overrun 0.7 days
- Recommendations:
  - Break the task into sub-deliverables with owners and daily visibility.
  - Add an explicit contingency buffer for this task instead of padding the whole plan.

### T5: QA review of protocols (Low)

- Why: On the longest path in 100% of simulations
- Why: 54% chance of running >10% over its 5-day plan
- Why: Expected overrun 0.7 days
- Recommendations:
  - Book QA/regulatory reviewers before the task starts and agree a turnaround SLA in writing.
  - Submit a draft for early informal review so formal review is a confirmation, not a first read.

### T1: Validation plan (Low)

- Why: On the longest path in 100% of simulations
- Why: 53% chance of running >10% over its 5-day plan
- Why: Expected overrun 0.7 days
- Recommendations:
  - Baseline scope with a change-control gate; every addition must name what it displaces.
  - Split the task into deliverables with their own acceptance criteria.

### T3: Risk assessment (Low)

- Why: On the longest path in 100% of simulations
- Why: 54% chance of running >10% over its 4-day plan
- Why: Expected overrun 0.6 days
- Recommendations:
  - Break the task into sub-deliverables with owners and daily visibility.
  - Add an explicit contingency buffer for this task instead of padding the whole plan.

### T8: Summary report (Low)

- Why: On the longest path in 100% of simulations
- Why: 54% chance of running >10% over its 3-day plan
- Why: Expected overrun 0.4 days
- Recommendations:
  - Break the task into sub-deliverables with owners and daily visibility.
  - Add an explicit contingency buffer for this task instead of padding the whole plan.

## Structural warnings

- **Plan date is below P50**: Only <1% of simulations finish within the deterministic plan of 52 working days; P80 is 61.
  - Tasks: n/a
  - Action: Commit externally to the P80 date (~61 working days) and hold the difference as explicit contingency.

## Method and limits

- CPM: finish-to-start dependencies, working-day durations, Mon-Fri calendar, no holidays, unlimited resources.
- Monte Carlo: triangular distribution per task from optimistic/most-likely/pessimistic; discrete risks as Bernoulli events. Missing estimates default to 0.9x / 1.5x of the most-likely duration (an assumption, not data).
- Likelihood and expected delay are only as accurate as your estimates; no historical calibration is applied.

Created by Avash Mohanty, 2026
