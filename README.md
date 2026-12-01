# ai-plan-risk-copilot

Paste rough project notes. Get a validated plan file, a Gantt chart, the critical path, a ranked list of predicted failure points, and a one-page executive summary whose numbers are checked against the analysis.

Built on [`project-plan-blueprint`](https://github.com/avashmohanty/project-plan-blueprint) (deterministic CPM + Monte Carlo). All sample data is **synthetic**.

## Problem

- Real plans start as messy notes, not clean task tables. Re-typing them into a tool is the step people skip.
- Asking an LLM to "analyze my plan" gives fluent text with unverifiable numbers and invented dependencies.

## Approach

```
notes.txt ─► parser ─► plan.yaml (human-reviewable) ─► project-plan-blueprint ─► results.json
              │                                                                      │
   rules (offline, default)                                          template summary, or LLM summary
   or LLM (Anthropic API)                                            that must pass a numeric grounding gate
```

- **The LLM never does the maths.** Schedule logic and risk ranking come from the deterministic engine. The LLM, if enabled, only extracts structure and rewrites the summary.
- **Missing durations are never invented.** The tool stops and lists them, or uses a `--default-duration` you choose, and logs that choice.
- **Output is validated.** LLM-extracted plans go through the engine's own loader (schema, unknown dependencies, cycles). Errors are fed back to the model for up to 2 retries.
- **Summary numbers are gated.** Any number in an LLM-written summary that does not appear in `results.json` causes the text to be rejected and replaced by a deterministic template.
- **You review `plan.yaml`.** It is written to the output folder; edit it and re-run the engine directly.

## Quick start

```bash
pip install "project-plan-blueprint @ git+https://github.com/avashmohanty/project-plan-blueprint.git"
pip install -e .                      # offline rules parser, no API key needed
python -m plan_copilot samples/pharma_validation_notes.txt --out out/pharma

pip install -e ".[llm]"               # optional LLM mode
export ANTHROPIC_API_KEY=...          # model override: PLAN_COPILOT_MODEL
python -m plan_copilot my_notes.txt --mode llm --out out/mine
```

## Use case 1: Pharma validation program

[Sample notes](samples/pharma_validation_notes.txt) · [Output](examples/pharma_validation/executive_summary.md)

- **Problem:** A computerized-system validation plan lives in a free-text list with "after 4" / "following QA review" style dependencies.
- **Approach:** Parse to a dependency network, run CPM + 10,000 Monte Carlo simulations, rank failure points.
- **Measured result (rules parser, 9-task synthetic notes):**
  - Extraction: 9/9 tasks, 9/9 durations (including weeks converted to working days), 9/9 dependency edges.
  - Plan: **52 working days** (critical path hand-verified in a test), Monte Carlo **P80 61 days**, probability of meeting plan **<1%** under default estimate spreads.

## Use case 2: IT rollout

[Sample notes](samples/it_rollout_notes.txt) · [Output](examples/it_rollout/executive_summary.md)

- **Problem:** Rollout notes reference predecessors by task name, not number, and mix units.
- **Approach:** Same pipeline; names are resolved to task IDs by exact, containment, then fuzzy match (cutoff 0.75), with unresolved references reported as warnings.
- **Measured result (rules parser, 8-task synthetic notes):**
  - Extraction: 8/8 tasks, 8/8 durations, 8/8 dependency edges.
  - Plan: **55 working days** (hand-verified), **P80 65 days**.

## Where it breaks (measured)

[evals/results.md](evals/results.md), reproduce with `python evals/run_eval.py`.

| Case | Tasks found | Durations | Dependency edges |
|---|---|---|---|
| 1-3: numbered, named, mixed-unit notes (dev set) | 23/23 | 23/23 | 23/23 |
| 4: prose ("about two weeks", "must happen before", "once the draft is done") | 2/5 | 2/5 | 0/3 |

- Cases 1-3 were written alongside the rules parser. They are a regression guard, **not** evidence it generalises.
- Case 4 shows the offline parser's limits: word-numbers, reverse dependencies, implicit sequencing. This is what the LLM mode is for.
- **LLM mode status:** implemented and unit-tested with a mock client (retry-on-invalid, give-up, grounding accept/reject). It has not been scored against the live API in this repo. Run `python evals/run_eval.py --mode llm` with your own key and compare against the table above before relying on it.

## Tests

`pytest -q`: 11 tests, covering parser behaviour, no-invented-durations, default-duration logging, end-to-end pipeline with a hand-calculated critical path, the grounding gate (including label/threshold false positives), and the LLM retry loop.

## Limits

- Everything inherited from the engine: finish-to-start only, Mon-Fri calendar, unlimited resources, default estimate spreads of 0.9x/1.5x when you give no ranges.
- The grounding gate checks that numbers exist in the analysis, not that the prose interprets them correctly.
- No claim is made about time saved versus manual planning.

## License

MIT

Created by Avash Mohanty, 2026
