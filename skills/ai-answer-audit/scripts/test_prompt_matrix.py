import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import prompt_matrix as pm  # noqa: E402

DOC = {"version": "2026-11", "brand": "Acme", "prompts": [
    {"id": "cat-1", "intent": "category", "prompt": "Best CRM for agencies?"},
    {"id": "alt-1", "intent": "alternative", "prompt": "Alternatives to Globex?"}]}
VARIANTS = {"personas": [{"id": "ops", "prefix": "I run operations at a 20-person agency."}, {"id": "base", "prefix": ""}],
            "regions": [{"id": "us", "country": "US"}, {"id": "uk", "country": "GB"}]}


def test_expand():
    files = pm.expand(DOC, VARIANTS)
    assert sorted(files) == ["uk", "us"] and len(files["us"]["prompts"]) == 4 and files["us"]["country"] == "US"
    assert files["uk"]["prompts"][0] == {"id": "cat-1~ops~uk", "base_id": "cat-1", "intent": "category",
                                         "persona": "ops", "region": "uk", "country": "GB",
                                         "prompt": "I run operations at a 20-person agency. Best CRM for agencies?"}
    assert files["us"]["prompts"][1]["prompt"] == "Best CRM for agencies?"


def test_expand_limits():
    with pytest.raises(ValueError):
        pm.expand(DOC, {"personas": [{"id": "long", "prefix": "x" * 490}]})
    with pytest.raises(ValueError):
        pm.expand({"prompts": [{"id": "c", "prompt": "Best [category] tools?"}]}, {})


def test_estimate_and_mean_cost():
    assert pm.estimate(8, 4, 3, 0.01, per_month=30) == {"calls_per_run": 96, "usd_per_run": 0.96,
                                                        "runs_per_month": 30, "usd_per_month": 28.8}
    assert pm.mean_cost([{"response": {"cost": 0.01}}, {"response": {"cost": 0.03}}]) == 0.02
    with pytest.raises(ValueError):
        pm.mean_cost([])


def test_cli_expand(tmp_path, capsys):
    prompts, variants, out = tmp_path / "p.json", tmp_path / "v.json", tmp_path / "matrix"
    prompts.write_text(json.dumps(DOC))
    variants.write_text(json.dumps(VARIANTS))
    assert pm.main(["expand", "--prompts", str(prompts), "--variants", str(variants), "--out-dir", str(out)]) == 0
    assert json.loads((out / "prompts.us.json").read_text())["prompts"][0]["id"] == "cat-1~ops~us"


def test_persona_prefix_naming_brand_is_refused():
    with pytest.raises(ValueError, match="names the brand"):
        pm.expand(DOC, {"personas": [{"id": "fan", "prefix": "I already use Acme."}]})


def test_estimate_cli_from_raw(tmp_path, capsys):
    prompts, raw = tmp_path / "p.json", tmp_path / "raw.jsonl"
    prompts.write_text(json.dumps(DOC))
    raw.write_text(json.dumps({"response": {"cost": 0.02}}) + "\n")
    assert pm.main(["estimate", "--prompts", str(prompts), "--engines", "2", "--runs", "3", "--raw", str(raw),
                    "--per-month", "1"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["calls_per_run"] == 12 and out["usd_per_month"] == 0.24 and out["cost_per_call"] == 0.02
