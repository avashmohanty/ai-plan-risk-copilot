import json
from types import SimpleNamespace
import pytest
from plan_copilot import run, NeedsInput
from plan_copilot.parse_rules import parse_notes
from plan_copilot.parse_llm import parse_with_llm
from plan_copilot.narrative import ungrounded_numbers, build_narrative, template_narrative


class FakeClient:
    """Stands in for anthropic.Anthropic(); returns scripted replies and records calls."""
    def __init__(self, replies):
        self.replies, self.calls = list(replies), []
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, **kw):
        self.calls.append(kw)
        return SimpleNamespace(content=[SimpleNamespace(text=self.replies.pop(0))])


GOOD = json.dumps({"project": {"name": "X"}, "tasks": [
    {"id": "T1", "name": "A", "duration": 3, "depends_on": []},
    {"id": "T2", "name": "B", "duration": None, "depends_on": ["T1"]}]})
CYCLE = json.dumps({"tasks": [{"id": "T1", "name": "A", "duration": 1, "depends_on": ["T2"]},
                              {"id": "T2", "name": "B", "duration": 1, "depends_on": ["T1"]}]})


def test_rules_parser_numbers_names_weeks():
    r = parse_notes(open("samples/pharma_validation_notes.txt").read())
    t = {x["name"]: x for x in r.plan["tasks"]}
    assert t["Test protocol authoring"]["duration"] == 10          # 2 weeks -> 10 working days
    assert t["Test protocol authoring"]["depends_on"] == ["T2", "T3"]
    assert t["Test execution"]["depends_on"] == ["T5"]             # resolved by name
    assert r.plan["project"]["start"] == "2026-04-06" and not r.missing_durations


def test_missing_duration_is_reported_not_invented(tmp_path):
    f = tmp_path / "n.txt"
    f.write_text("- Design, after nothing\n- Build 5 days after Design\n")
    with pytest.raises(NeedsInput) as e:
        run(str(f), str(tmp_path / "o"))
    assert "Design" in e.value.missing[0]


def test_default_duration_is_explicit_and_logged(tmp_path):
    f = tmp_path / "n.txt"
    f.write_text("- Design\n- Build 5 days after Design\n")
    _, _, warnings = run(str(f), str(tmp_path / "o"), default_duration=4, iterations=500)
    assert any("defaulted to 4d" in w for w in warnings)
    assert "Parser warnings" in (tmp_path / "o" / "executive_summary.md").read_text()


def test_end_to_end_rules_pipeline(tmp_path):
    plan, results, _ = run("samples/pharma_validation_notes.txt", str(tmp_path), iterations=1000)
    for f in ("plan.yaml", "project_plan.md", "gantt.png", "critical_path.png", "executive_summary.md"):
        assert (tmp_path / f).exists()


def test_critical_path_of_sample_hand_check(tmp_path):
    # T1(5)->T2(8)->T3(4)->T4(10)->T5(5)->T6(10)->T7(5)->T8(3)->T9(2) = 52 working days
    _, results, _ = run("samples/pharma_validation_notes.txt", str(tmp_path), iterations=500)
    assert results["planned_working_days"] == 52


def test_grounding_gate_detects_invented_numbers():
    res = {"planned_working_days": 85, "monte_carlo": {"p80": 110.48, "prob_meet_plan": 0.0}, "project": "P1"}
    assert ungrounded_numbers("Plan is 85 days, P80 is 110.", res) == []
    assert ungrounded_numbers("Plan is 85 days, with 37% savings.", res) == ["37"]


def test_grounding_gate_ignores_labels_and_fixed_threshold():
    res = {"monte_carlo": {"p80": 110.48}}
    assert ungrounded_numbers("P80 is 110 days; tasks T12 and T7 have a >10% overrun chance.", res) == []


def _results(tmp_path):
    return run("samples/it_rollout_notes.txt", str(tmp_path), iterations=500)[1]


def test_llm_narrative_rejected_when_ungrounded(tmp_path):
    res = _results(tmp_path)
    text, src = build_narrative(res, {}, client=FakeClient(["Delivery will be 73% faster than baseline."]), model="m")
    assert src.startswith("template (LLM text rejected") and text == template_narrative(res, {})


def test_llm_narrative_accepted_when_grounded(tmp_path):
    res = _results(tmp_path)
    ok = f"Commit to {res['monte_carlo']['p80']:.0f} working days."
    text, src = build_narrative(res, {}, client=FakeClient([ok]), model="m")
    assert src.startswith("llm") and text == ok


def test_llm_parser_retries_on_invalid_then_succeeds():
    c = FakeClient([CYCLE, GOOD])
    r = parse_with_llm("notes", client=c, model="m", max_retries=2)
    assert len(c.calls) == 2 and r.missing_durations == ["T2 B"]
    assert "cycle" in c.calls[1]["messages"][-1]["content"].lower()      # error fed back to the model


def test_llm_parser_gives_up_after_retries():
    with pytest.raises(RuntimeError, match="failed validation"):
        parse_with_llm("notes", client=FakeClient(["not json"] * 3), model="m", max_retries=2)

# Created by Avash Mohanty, 2026
