import argparse
import sys
from . import run, NeedsInput


def main() -> int:
    ap = argparse.ArgumentParser(prog="plan-copilot", description="Messy project notes in; validated plan, risk analysis and executive summary out.")
    ap.add_argument("notes", help="text/markdown file with your rough plan")
    ap.add_argument("--out", default="out")
    ap.add_argument("--mode", choices=["rules", "llm"], default="rules",
                    help="rules = offline deterministic parser (default); llm = Anthropic API (needs ANTHROPIC_API_KEY)")
    ap.add_argument("--default-duration", type=float, default=None, help="working days to use for tasks with no stated duration")
    ap.add_argument("--iterations", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    try:
        plan, results, warnings = run(a.notes, a.out, a.mode, a.iterations, a.seed, a.default_duration)
    except NeedsInput as e:
        print("Notes are missing durations. Add them or pass --default-duration N:\n  - " + "\n  - ".join(e.missing), file=sys.stderr)
        return 3
    mc = results["monte_carlo"]
    print(f"{len(plan.tasks)} tasks | plan {results['planned_working_days']:g}d | P80 {mc['p80']:.0f}d | "
          f"{len(warnings)} parser warning(s) -> {a.out}/executive_summary.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# Created by Avash Mohanty, 2026
