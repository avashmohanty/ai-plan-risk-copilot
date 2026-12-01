from __future__ import annotations
import json
from pathlib import Path
import yaml
from plan_blueprint import analyze
from .errors import NeedsInput
from .parse_rules import parse_notes
from .parse_llm import parse_with_llm
from .narrative import build_narrative


def run(notes_path: str, out_dir: str = "out", mode: str = "rules", iterations: int = 10000, seed: int = 42,
        default_duration: float | None = None, client=None):
    text = Path(notes_path).read_text(encoding="utf-8")
    res = parse_with_llm(text, client=client) if mode == "llm" else parse_notes(text)
    warnings = list(res.warnings)
    if res.missing_durations:
        if default_duration is None:
            raise NeedsInput(res.missing_durations)
        for t in res.plan["tasks"]:
            if t["duration"] is None:
                t["duration"] = default_duration
                warnings.append(f"{t['id']} '{t['name']}': duration missing in notes, defaulted to {default_duration:g}d (your choice)")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    plan_yaml = out / "plan.yaml"
    plan_yaml.write_text("# Generated from notes. REVIEW BEFORE TRUSTING: edit and re-run plan_blueprint on this file.\n"
                         + yaml.safe_dump(res.plan, sort_keys=False), encoding="utf-8")
    plan, cpm, mc, fps, flags = analyze(plan_yaml, out, iterations, seed)
    results = json.loads((out / "results.json").read_text(encoding="utf-8"))
    names = {t.id: t.name for t in plan.tasks}
    text_out, source = build_narrative(results, names, client=client if mode == "llm" else None)
    body = ["# Executive summary", "", text_out, "", f"_Narrative source: {source}_", "",
            f"_Parser mode: {mode}. Extracted {len(plan.tasks)} tasks; review `plan.yaml` before circulating._", ""]
    if warnings:
        body += ["## Parser warnings", ""] + [f"- {w}" for w in warnings] + [""]
    body += ["Full analysis: [project_plan.md](project_plan.md)", "", "Created by Avash Mohanty, 2026"]
    (out / "executive_summary.md").write_text("\n".join(body) + "\n", encoding="utf-8")
    return plan, results, warnings

# Created by Avash Mohanty, 2026
