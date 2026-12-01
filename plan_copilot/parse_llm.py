"""LLM parser: messy notes -> plan dict, validated by the deterministic engine's own loader.

The model only extracts structure. It must not invent durations (null = ask the human), and every
reply is validated by plan_blueprint.load_plan; validation errors are fed back for up to N retries.
"""
from __future__ import annotations
import copy
import json
import os
import re
from plan_blueprint import load_plan, PlanError
from .parse_rules import ParseResult

DEFAULT_MODEL = os.environ.get("PLAN_COPILOT_MODEL", "claude-sonnet-5-5")

SYSTEM = """You convert messy project notes into a strict JSON project plan. Output ONLY one JSON object, no prose, no code fences.
Schema:
{"project": {"name": str, "start": "YYYY-MM-DD" or omit},
 "tasks": [{"id": "T1", "name": str, "duration": number|null, "owner": str (optional),
            "category": one of [scope, vendor, regulatory, testing, integration, data, change, infra, resource, general],
            "depends_on": [task ids], "optimistic": number (optional), "pessimistic": number (optional)}]}
Rules:
- duration is in WORKING days (1 week = 5). If the notes give no duration for a task, set null. NEVER guess a duration.
- depends_on only from what the notes state or clearly imply ("X must happen before Y" means Y depends on X). Do not invent dependencies.
- optimistic/pessimistic only if the notes state a range.
- Keep task names close to the notes' wording. Use ids T1, T2, ... in order of appearance."""


def _extract_json(text: str) -> dict:
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b < a:
        raise ValueError("no JSON object found in model reply")
    return json.loads(text[a:b + 1])


def _validate(plan: dict) -> list[str]:
    """Return ids/names with null duration; raise PlanError if structure is invalid."""
    missing = [f"{t.get('id')} {t.get('name')}" for t in plan.get("tasks", []) if t.get("duration") is None]
    probe = copy.deepcopy(plan)
    for t in probe.get("tasks", []):
        if t.get("duration") is None:
            t["duration"] = 1
    from plan_blueprint.cpm import compute_cpm
    compute_cpm(load_plan(probe))            # raises PlanError on cycle / bad schema
    return missing


def parse_with_llm(text: str, client=None, model: str | None = None, max_retries: int = 2) -> ParseResult:
    if client is None:
        try:
            import anthropic
        except ImportError as e:  # pragma: no cover
            raise RuntimeError("Install the LLM extra: pip install 'ai-plan-risk-copilot[llm]'") from e
        client = anthropic.Anthropic()        # reads ANTHROPIC_API_KEY
    messages = [{"role": "user", "content": f"Project notes:\n\n{text}"}]
    last_err = ""
    for attempt in range(max_retries + 1):
        resp = client.messages.create(model=model or DEFAULT_MODEL, max_tokens=4000, system=SYSTEM, messages=messages)
        reply = "".join(getattr(b, "text", "") for b in resp.content)
        try:
            plan = _extract_json(reply)
            missing = _validate(plan)
            return ParseResult(plan, [], missing)
        except (ValueError, PlanError, KeyError, TypeError) as e:
            last_err = str(e)
            messages += [{"role": "assistant", "content": reply},
                         {"role": "user", "content": f"That output failed validation: {last_err}. Return corrected JSON only."}]
    raise RuntimeError(f"LLM output failed validation after {max_retries + 1} attempts: {last_err}")

# Created by Avash Mohanty, 2026
