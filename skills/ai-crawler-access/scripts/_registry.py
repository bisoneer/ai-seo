"""Load the AI bot registry. Single source of truth: ../assets/ai_bots.json.

Every script in this folder reads agent tokens from here. Edit the JSON, never the scripts,
when vendors add or rename bots, and bump "checked_on".
"""
import json
import pathlib

REGISTRY = pathlib.Path(__file__).resolve().parent.parent / "assets" / "ai_bots.json"
PURPOSES = {"training", "search", "user-fetch", "search+ai", "control-token", "mixed", "legacy", "ads"}
KINDS = {"crawler", "token"}


def load_registry(path=REGISTRY):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def bots(path=REGISTRY):
    return load_registry(path)["bots"]


def checked_on(path=REGISTRY):
    return load_registry(path)["checked_on"]
