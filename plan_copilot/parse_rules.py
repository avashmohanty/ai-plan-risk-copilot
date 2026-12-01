"""Deterministic fallback parser: messy project notes -> plan dict. No network, no LLM.

Handles numbered/bulleted lines, durations in d/days/w/weeks, and dependencies phrased as
'after / depends on / requires / following / once / needs / waits for' with task numbers or names.
Known blind spots (by design, measured in evals/): word-numbers ("two weeks"), reverse phrasing
("X must happen before Y"), implicit sequencing, and multi-sentence prose.
"""
from __future__ import annotations
import difflib
import re
from dataclasses import dataclass, field

DEP_RE = re.compile(
    r"\b(?:after|depends on|depending on|requires|following|once|needs|waits for)\b\s+"
    r"(?P<clause>[^,;()]+?)(?=\s*(?:[,;()]|$)|\s+-\s)", re.I)
DUR_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(weeks?|wks?|w|days?|d)\b", re.I)
HEADER_RE = re.compile(r"^\s*(project|name|start|tasks?|notes?|plan)\s*:", re.I)
ITEM_RE = re.compile(r"^\s*(?:(\d+)[.)]\s+|[-*\u2022]\s+)?(.*\S)\s*$")

CATEGORY_HINTS = [
    ("vendor", ("vendor", "supplier", "contract", "procure")),
    ("regulatory", ("qa ", "review", "approval", "audit", "sign-off", "signoff", "compliance", "security")),
    ("testing", ("test", "uat", "oq", "iq", "pq", "validation exec")),
    ("data", ("migrat", "data ")),
    ("change", ("train", "comms", "communication", "rollout", "adoption", "sop")),
    ("infra", ("environment", "provision", "network", "access", "infrastructure")),
    ("integration", ("integrat", "config", "build", "api", "sso")),
    ("scope", ("requirement", "scope", "charter", "plan")),
]


@dataclass
class ParseResult:
    plan: dict
    warnings: list[str] = field(default_factory=list)
    missing_durations: list[str] = field(default_factory=list)


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def _category(name: str) -> str:
    n = name.lower() + " "
    for cat, keys in CATEGORY_HINTS:
        if any(k in n for k in keys):
            return cat
    return "general"


def _to_days(value: str, unit: str) -> float:
    v = float(value)
    return v * 5 if unit.lower().startswith("w") else v


def parse_notes(text: str) -> ParseResult:
    project, start, raw = "Untitled project", None, []
    for line in text.splitlines():
        if not line.strip():
            continue
        h = HEADER_RE.match(line)
        if h:
            key, val = h.group(1).lower(), line.split(":", 1)[1].strip()
            if key in ("project", "name", "plan") and val:
                project = val
            elif key == "start" and val:
                start = val
            continue
        m = ITEM_RE.match(line)
        num, body = m.group(1), m.group(2)
        has_marker = bool(num) or bool(re.match(r"^\s*[-*\u2022]\s", line))
        if not (has_marker or DUR_RE.search(body)):
            continue
        dep = DEP_RE.search(body)
        clause = dep.group("clause") if dep else ""
        rest = body[:dep.start()] + body[dep.end():] if dep else body
        d = DUR_RE.search(rest)
        dur = _to_days(d.group(1), d.group(2)) if d else None
        if d:
            rest = rest[:d.start()] + rest[d.end():]
        name = re.sub(r"\(\s*\)", "", rest)
        name = re.sub(r"\s+", " ", name).strip(" -:,;()\u2013\u2014")
        if name:
            raw.append({"num": num, "name": name, "duration": dur, "clause": clause})

    warnings, tasks = [], []
    by_num = {r["num"]: f"T{i}" for i, r in enumerate(raw, 1) if r["num"]}
    by_name = {_norm(r["name"]): f"T{i}" for i, r in enumerate(raw, 1)}

    def resolve(token: str, self_id: str):
        tok = re.sub(r"^(?:#|task\s+|step\s+)", "", token.strip(), flags=re.I).strip()
        if re.fullmatch(r"\d+", tok):
            return by_num.get(tok)
        n = _norm(tok)
        if not n:
            return None
        if n in by_name:
            return by_name[n]
        cands = [(k, v) for k, v in by_name.items() if len(n) >= 4 and (n in k or k in n)]
        if cands:
            return min(cands, key=lambda kv: abs(len(kv[0]) - len(n)))[1]
        close = difflib.get_close_matches(n, list(by_name), n=1, cutoff=0.75)
        return by_name[close[0]] if close else None

    missing = []
    for i, r in enumerate(raw, 1):
        tid, deps = f"T{i}", []
        if r["clause"]:
            for tok in re.split(r"\band\b|,|&|\+", r["clause"], flags=re.I):
                if not tok.strip():
                    continue
                dep_id = resolve(tok, tid)
                if dep_id and dep_id != tid:
                    deps.append(dep_id)
                else:
                    warnings.append(f"{tid} '{r['name']}': could not resolve predecessor '{tok.strip()}'")
        if r["duration"] is None:
            missing.append(f"{tid} {r['name']}")
        tasks.append({"id": tid, "name": r["name"], "duration": r["duration"], "category": _category(r["name"]),
                      "depends_on": sorted(set(deps), key=lambda x: int(x[1:]))})
    plan = {"project": {"name": project, **({"start": start} if start else {})}, "tasks": tasks}
    return ParseResult(plan, warnings, missing)

# Created by Avash Mohanty, 2026
