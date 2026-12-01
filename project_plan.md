# Project plan: Mobile Device Management Rollout (synthetic)

## Summary

- Deterministic plan: **55 working days**, finish **2026-07-17**
- Monte Carlo (10,000 runs): P50 **62d**, P80 **65d**, P90 **66d**
- Probability of finishing within the deterministic plan: **<1%**
- Critical path (7 critical tasks): `T1 -> T2 -> T3 -> T4 -> T5 -> T6 -> T8`

## Gantt chart

![Gantt](gantt.png)

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %d %b
  title Mobile Device Management Rollout (synthetic)
  section Plan
  Kickoff meeting :crit, T1, 2026-05-04, 2026-05-06
  Vendor selection :crit, T2, 2026-05-07, 2026-05-20
  Training content :T7, 2026-05-07, 2026-05-14
  Contract signing :crit, T3, 2026-05-21, 2026-05-27
  Tenant setup :crit, T4, 2026-05-28, 2026-06-02
  SSO integration :crit, T5, 2026-06-03, 2026-06-12
  Pilot with 100 users :crit, T6, 2026-06-15, 2026-06-26
  Full rollout :crit, T8, 2026-06-29, 2026-07-17
```

## Critical path

![Critical path network](critical_path.png)

| Task | Name | Owner | Dur (d) | Start | End | Slack |
|---|---|---|---|---|---|---|
| **T1** | Kickoff meeting | Unassigned | 3 | 2026-05-04 | 2026-05-06 | 0 |
| **T2** | Vendor selection | Unassigned | 10 | 2026-05-07 | 2026-05-20 | 0 |
| T7 | Training content | Unassigned | 6 | 2026-05-07 | 2026-05-14 | 31 |
| **T3** | Contract signing | Unassigned | 5 | 2026-05-21 | 2026-05-27 | 0 |
| **T4** | Tenant setup | Unassigned | 4 | 2026-05-28 | 2026-06-02 | 0 |
| **T5** | SSO integration | Unassigned | 8 | 2026-06-03 | 2026-06-12 | 0 |
| **T6** | Pilot with 100 users | Unassigned | 10 | 2026-06-15 | 2026-06-26 | 0 |
| **T8** | Full rollout | Unassigned | 15 | 2026-06-29 | 2026-07-17 | 0 |

## Schedule risk (Monte Carlo)

![Finish distribution](mc_histogram.png)

## Predicted failure points

| Rank | Task | Severity | Likelihood of >10% overrun | Critical in | Expected delay (d) |
|---|---|---|---|---|---|
| 1 | T8 Full rollout | High | 54% | 100% | 2.1 |
| 2 | T2 Vendor selection | Medium | 54% | 100% | 1.4 |
| 3 | T6 Pilot with 100 users | Medium | 54% | 100% | 1.4 |
| 4 | T5 SSO integration | Medium | 53% | 100% | 1.1 |
| 5 | T3 Contract signing | Low | 54% | 100% | 0.7 |
| 6 | T4 Tenant setup | Low | 54% | 100% | 0.6 |
| 7 | T1 Kickoff meeting | Low | 53% | 100% | 0.4 |

### T8: Full rollout (High)

- Why: On the longest path in 100% of simulations
- Why: 54% chance of running >10% over its 15-day plan
- Why: Expected overrun 2.1 days
- Recommendations:
  - Start stakeholder engagement and training scheduling well before go-live.
  - Track readiness (not just attendance) with a go/no-go checklist.

### T2: Vendor selection (Medium)

- Why: On the longest path in 100% of simulations
- Why: 54% chance of running >10% over its 10-day plan
- Why: Expected overrun 1.4 days
- Recommendations:
  - Put a dated deliverable and an escalation contact in the vendor contract or SOW.
  - Start the vendor-facing work early on a parallel track; do not leave it as a late serial dependency.

### T6: Pilot with 100 users (Medium)

- Why: On the longest path in 100% of simulations
- Why: 54% chance of running >10% over its 10-day plan
- Why: Expected overrun 1.4 days
- Recommendations:
  - Break the task into sub-deliverables with owners and daily visibility.
  - Add an explicit contingency buffer for this task instead of padding the whole plan.

### T5: SSO integration (Medium)

- Why: On the longest path in 100% of simulations
- Why: 53% chance of running >10% over its 8-day plan
- Why: Expected overrun 1.1 days
- Recommendations:
  - Prove the interface with a thin end-to-end spike before committing the full build.
  - Freeze interface contracts early and assign one named integration owner.

### T3: Contract signing (Low)

- Why: On the longest path in 100% of simulations
- Why: 54% chance of running >10% over its 5-day plan
- Why: Expected overrun 0.7 days
- Recommendations:
  - Put a dated deliverable and an escalation contact in the vendor contract or SOW.
  - Start the vendor-facing work early on a parallel track; do not leave it as a late serial dependency.

### T4: Tenant setup (Low)

- Why: On the longest path in 100% of simulations
- Why: 54% chance of running >10% over its 4-day plan
- Why: Expected overrun 0.6 days
- Recommendations:
  - Break the task into sub-deliverables with owners and daily visibility.
  - Add an explicit contingency buffer for this task instead of padding the whole plan.

### T1: Kickoff meeting (Low)

- Why: On the longest path in 100% of simulations
- Why: 53% chance of running >10% over its 3-day plan
- Why: Expected overrun 0.4 days
- Recommendations:
  - Break the task into sub-deliverables with owners and daily visibility.
  - Add an explicit contingency buffer for this task instead of padding the whole plan.

## Structural warnings

- **Long critical task**: A single critical task spans >20% of the project, so slippage is invisible until late.
  - Tasks: T8
  - Action: Split into milestones with weekly evidence of progress.
- **Plan date is below P50**: Only <1% of simulations finish within the deterministic plan of 55 working days; P80 is 65.
  - Tasks: n/a
  - Action: Commit externally to the P80 date (~65 working days) and hold the difference as explicit contingency.

## Method and limits

- CPM: finish-to-start dependencies, working-day durations, Mon-Fri calendar, no holidays, unlimited resources.
- Monte Carlo: triangular distribution per task from optimistic/most-likely/pessimistic; discrete risks as Bernoulli events. Missing estimates default to 0.9x / 1.5x of the most-likely duration (an assumption, not data).
- Likelihood and expected delay are only as accurate as your estimates; no historical calibration is applied.

Created by Avash Mohanty, 2026
