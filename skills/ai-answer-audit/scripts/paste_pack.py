#!/usr/bin/env python3
"""Manual sampling without API keys: print a paste pack of prompts, then turn saved answers into answers.jsonl.

Usage:
  python3 paste_pack.py pack --prompts aeo/prompts.json --engines chatgpt gemini perplexity copilot > aeo/paste-pack.md
  python3 paste_pack.py collect --dir aeo/pasted --method browser --captured-on YYYY-MM-DD > aeo/answers.jsonl

Save each answer as aeo/pasted/<engine>/<prompt_id>.md (run 1), <prompt_id>__2.md (run 2), and so on.
Paste the visible answer text and its source links. collect reads every URL in the file as a cited URL,
so paste only the answer's own sources.
"""
import argparse
import json
import pathlib
import re

URL = re.compile(r"https?://[^\s)\]>\"']+")


def pack(prompts, engines):
    items = prompts.get("prompts", [])
    brand = prompts.get("brand", "")

    def is_branded(p):  # same rule as score_answers.py
        named = brand and re.search(r"(?<!\w)" + re.escape(brand.lower()) + r"(?!\w)", p["prompt"].lower())
        return p.get("intent") == "brand" or bool(named)

    discovery = [p for p in items if not is_branded(p)]
    branded = [p for p in items if is_branded(p)]
    out = [f"# Paste pack, prompts version {prompts.get('version', '')}", "",
           f"Engines: {', '.join(engines)}. Three runs each for every prompt.",
           "Each run: a new chat, logged out or in a clean profile, memory and custom instructions off.",
           "Paste only the prompt text, never the brand or the reason you are asking.",
           "Save the answer with its source links to aeo/pasted/<engine>/<id>.md "
           "(run 2: <id>__2.md, run 3: <id>__3.md).", ""]
    if prompts.get("country"):
        out[-1:-1] = [f"Country: {prompts['country']}. A browser shows answers for where the sampler is. Run these "
                      "from that country, or use the API with --country; never label a run with a country it "
                      "was not run from."]
    for title, group in (("Discovery", discovery), ("Branded", branded)):
        if not group:
            continue
        out += [f"## {title}", ""]
        for p in group:
            out += [f"### {p['id']} ({p.get('intent', 'untagged')})", "", "```", p["prompt"], "```", "",
                    f"Save to: aeo/pasted/<engine>/{p['id']}.md", ""]
    return "\n".join(out)


def collect(directory, method, captured_on):
    lines = []
    for f in sorted(pathlib.Path(directory).glob("*/*.md")):
        pid, _, run = f.stem.partition("__")
        text = f.read_text(encoding="utf-8")
        urls = list(dict.fromkeys(u.rstrip(".,;:") for u in URL.findall(text)))
        lines.append({"prompt_id": pid, "engine": f.parent.name, "method": method,
                      "run": int(run) if run.isdigit() else 1, "captured_on": captured_on,
                      "text": text.strip(), "cited_urls": urls})
    return lines


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pack")
    p.add_argument("--prompts", required=True)
    p.add_argument("--engines", nargs="+", default=["chatgpt", "gemini", "perplexity", "copilot", "google-ai-mode"])
    c = sub.add_parser("collect")
    c.add_argument("--dir", required=True)
    c.add_argument("--method", default="browser")
    c.add_argument("--captured-on", required=True)
    a = ap.parse_args()
    if a.cmd == "pack":
        print(pack(json.loads(pathlib.Path(a.prompts).read_text(encoding="utf-8")), a.engines))
    else:
        for line in collect(a.dir, a.method, a.captured_on):
            print(json.dumps(line, ensure_ascii=False))


if __name__ == "__main__":
    main()
