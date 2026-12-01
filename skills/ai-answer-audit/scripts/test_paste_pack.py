import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import paste_pack as p  # noqa: E402

PROMPTS = {"version": "2026-12", "brand": "Acme", "prompts": [
    {"id": "cat-1", "intent": "category", "prompt": "Best tools for X?"},
    {"id": "price-1", "intent": "pricing", "prompt": "How much does Acme cost?"},
    {"id": "brand-1", "intent": "brand", "prompt": "What is Acme?"}]}


def test_pack_lists_discovery_then_branded():
    md = p.pack(PROMPTS, ["chatgpt", "perplexity"])
    assert md.index("cat-1") < md.index("brand-1")
    assert "## Discovery" in md and "## Branded" in md
    assert "aeo/pasted/<engine>/cat-1.md" in md and "Best tools for X?" in md
    assert "chatgpt, perplexity" in md


def test_prompt_naming_brand_goes_to_branded():
    md = p.pack(PROMPTS, ["chatgpt"])
    assert md.index("## Branded") < md.index("price-1")


def test_collect_reads_folder_and_extracts_urls(tmp_path):
    (tmp_path / "chatgpt").mkdir()
    (tmp_path / "chatgpt" / "cat-1.md").write_text("Use Globex (https://globex.com/a).\nSee https://g2.com/x.",
                                                   encoding="utf-8")
    (tmp_path / "chatgpt" / "cat-1__2.md").write_text("Acme.", encoding="utf-8")
    (tmp_path / "chatgpt" / "notes.txt").write_text("ignored", encoding="utf-8")
    lines = p.collect(tmp_path, "browser", "2026-12-01")
    assert [(l["prompt_id"], l["engine"], l["run"]) for l in lines] == [("cat-1", "chatgpt", 1), ("cat-1", "chatgpt", 2)]
    assert lines[0]["cited_urls"] == ["https://globex.com/a", "https://g2.com/x"]
    assert lines[0]["method"] == "browser" and lines[0]["captured_on"] == "2026-12-01"
    json.dumps(lines)


def test_pack_warns_about_country_for_matrix_files():
    doc = {"version": "v", "brand": "Acme", "country": "GB",
           "prompts": [{"id": "c~base~uk", "intent": "category", "prompt": "Best CRM?"}]}
    assert "Country: GB." in p.pack(doc, ["chatgpt"])
    assert "Country:" not in p.pack({"prompts": doc["prompts"]}, ["chatgpt"])
