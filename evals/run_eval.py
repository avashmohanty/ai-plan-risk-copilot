"""Extraction benchmark: task recall, duration accuracy, dependency-edge F1.

  python evals/run_eval.py                 # offline rules parser (reproducible)
  ANTHROPIC_API_KEY=... python evals/run_eval.py --mode llm   # your own API run

Cases 1-3 were written alongside the rules parser, so they are a DEV set (regression guard), not a
generalisation claim. Case 4 is deliberately hard. Report them separately.
"""
import argparse
import re
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))
from cases import CASES
from plan_copilot.parse_rules import parse_notes


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def score(parsed_tasks, truth):
    got = {norm(t["name"]): t for t in parsed_tasks}
    id2name = {t["id"]: norm(t["name"]) for t in parsed_tasks}
    matched = [(n, d, deps) for n, d, deps in truth if norm(n) in got]
    dur_ok = sum(1 for n, d, _ in matched if got[norm(n)]["duration"] == d)
    t_edges = {(norm(s), norm(n)) for n, _, deps in truth for s in deps}
    g_edges = {(id2name.get(s), norm(t["name"])) for t in parsed_tasks for s in t["depends_on"]}
    tp = len(t_edges & g_edges)
    p = tp / len(g_edges) if g_edges else (1.0 if not t_edges else 0.0)
    r = tp / len(t_edges) if t_edges else 1.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return dict(n=len(truth), found=len(matched), dur_ok=dur_ok, t_edges=len(t_edges), tp=tp, f1=f1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["rules", "llm"], default="rules")
    mode = ap.parse_args().mode
    if mode == "llm":
        from plan_copilot.parse_llm import parse_with_llm as parse
    else:
        parse = parse_notes
    rows, agg = [], dict(n=0, found=0, dur_ok=0, t_edges=0, tp=0)
    print(f"mode={mode}\n")
    print("| Case | Tasks found | Durations correct | Dependency edges recovered | Edge F1 |\n|---|---|---|---|---|")
    for name, truth in CASES.items():
        text = (ROOT / "evals" / "notes" / f"{name}.txt").read_text(encoding="utf-8")
        s = score(parse(text).plan["tasks"], truth)
        print(f"| {name} | {s['found']}/{s['n']} | {s['dur_ok']}/{s['n']} | {s['tp']}/{s['t_edges']} | {s['f1']:.2f} |")
        if not name.startswith("case4"):
            for k in agg:
                agg[k] += s[k]
    print(f"\nDev set (cases 1-3): tasks {agg['found']}/{agg['n']}, durations {agg['dur_ok']}/{agg['n']}, edges {agg['tp']}/{agg['t_edges']}")


if __name__ == "__main__":
    main()

# Created by Avash Mohanty, 2026
