"""Executive narrative: deterministic template by default; optional LLM rewrite with a numeric grounding gate."""
from __future__ import annotations
import json
import re

NUM_RE = re.compile(r"\d+(?:\.\d+)?")
# Numbers glued to letters (P80, T12) are labels, not claims. The fixed ">10% overrun" threshold is a method constant.
CLAIM_RE = re.compile(r"(?<![A-Za-z0-9.])\d+(?:\.\d+)?")
THRESHOLD_RE = re.compile(r"(?:>|over|exceed\w*)\s*10\s*%|10\s*%\s*(?:over|overrun)", re.I)


def _walk_numbers(obj, out: list[float]) -> None:
    if isinstance(obj, bool):
        return
    if isinstance(obj, (int, float)):
        out.append(float(obj))
    elif isinstance(obj, str):
        out.extend(float(x) for x in NUM_RE.findall(obj))
    elif isinstance(obj, dict):
        for v in obj.values():
            _walk_numbers(v, out)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _walk_numbers(v, out)


def allowed_numbers(results: dict) -> set[float]:
    base: list[float] = []
    _walk_numbers(results, base)
    allowed = set()
    for v in base:
        allowed |= {round(v), round(v, 1), round(v, 2), v}
        if 0 <= v <= 1:
            allowed |= {round(v * 100), round(v * 100, 1)}
    return allowed


def ungrounded_numbers(text: str, results: dict) -> list[str]:
    allowed = allowed_numbers(results)
    text = THRESHOLD_RE.sub("", text)
    return [n for n in CLAIM_RE.findall(text) if not any(abs(float(n) - a) < 1e-6 for a in allowed)]


def pct(x: float) -> str:
    return "<1%" if 0 < x < 0.005 else f"{x:.0%}"


def template_narrative(results: dict, names: dict[str, str]) -> str:
    mc, fps = results["monte_carlo"], results["failure_points"]
    lines = [f"**{results['project']}** is planned at {results['planned_working_days']:g} working days "
             f"(finish {results['planned_finish']}). Across {mc['iterations']:,} simulations the median finish is "
             f"{mc['p50']:.0f} working days and the P80 is {mc['p80']:.0f}; the chance of meeting the planned duration is "
             f"{pct(mc['prob_meet_plan'])}."]
    paras = [lines[0]]
    cp = [names[i] for i in results["critical_path"] if i in names]
    if cp:
        paras.append(f"The critical path runs through {len(results['critical_path'])} tasks, from '{cp[0]}' to '{cp[-1]}'.")
    bullets = [f"- {fp['severity']} risk: {fp['task_id']} '{fp['name']}': {fp['likelihood']:.0%} likelihood of a >10% overrun, "
               f"on the longest path in {fp['criticality']:.0%} of runs. First action: {fp['recommendations'][0]}" for fp in fps[:3]]
    if bullets:
        paras.append("\n".join(bullets))
    if results["structural_flags"]:
        paras.append("Structural warnings: " + "; ".join(f["kind"] for f in results["structural_flags"]) + ".")
    paras.append(f"Recommendation: commit externally to the P80 (~{mc['p80']:.0f} working days), not the deterministic plan.")
    return "\n\n".join(paras)


NARR_SYSTEM = ("You write a concise executive summary (max 150 words) of a project schedule-risk analysis for a steering committee. "
               "Use ONLY numbers that appear in the JSON provided. Do not add facts, causes, or numbers that are not in the JSON. "
               "Lead with the commitment recommendation.")


def llm_narrative(results: dict, client, model: str) -> str:
    resp = client.messages.create(model=model, max_tokens=700, system=NARR_SYSTEM,
                                  messages=[{"role": "user", "content": json.dumps(results)}])
    return "".join(getattr(b, "text", "") for b in resp.content).strip()


def build_narrative(results: dict, names: dict[str, str], client=None, model: str | None = None) -> tuple[str, str]:
    """Return (text, source). Falls back to the template if the LLM text cites any number not in the results."""
    if client is None:
        return template_narrative(results, names), "template"
    from .parse_llm import DEFAULT_MODEL
    text = llm_narrative(results, client, model or DEFAULT_MODEL)
    bad = ungrounded_numbers(text, results)
    if bad:
        return template_narrative(results, names), f"template (LLM text rejected: ungrounded numbers {bad})"
    return text, "llm (numbers verified against results.json)"

# Created by Avash Mohanty, 2026
