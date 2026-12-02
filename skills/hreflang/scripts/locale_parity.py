#!/usr/bin/env python3
"""Check that language versions are really translated: compare the main text of each pair.

Usage:
  python3 locale_parity.py --map seo/hreflang/map.json > seo/hreflang/parity.json
  python3 locale_parity.py --pair https://example.com/ en https://example.com/de de

Google treats localized versions as duplicates only when the main content is untranslated, and it
decides a page's language from the visible text, not from lang or hreflang. This script strips
navigation, header, footer, scripts and forms (preferring <main> or <article> when present), then:
  UNTRANSLATED_MAIN (WARN)      two versions share most of their main text (word 3-gram overlap at
                                or above --threshold, default 0.6)
  TEXT_SCRIPT_MISMATCH (WARN)   a version labelled, say, ja or ru is mostly in another writing system
  TEXT_LANGUAGE_MISMATCH (WARN) a Latin-script version reads as another common language (a small
                                function-word check for en, de, fr, es, it, pt, nl; a heuristic)
  THIN_MAIN (INFO)              under 50 words of main text, too little to judge
Pairs come from the map's hreflang sets (pages that answered 200), or from --pair. Fetches run one
at a time, --delay apart. Read-only.
"""
import argparse
import json
import re
import sys
import unicodedata
from html.parser import HTMLParser

import _hreflang as h

SKIP = {"script", "style", "noscript", "template", "svg", "nav", "header", "footer", "aside", "form",
        "button", "select", "iframe"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
SCRIPT_OF = {"ja": {"HIRAGANA", "KATAKANA", "CJK"}, "zh": {"CJK"}, "ko": {"HANGUL"},
             "ru": {"CYRILLIC"}, "uk": {"CYRILLIC"}, "bg": {"CYRILLIC"}, "be": {"CYRILLIC"}, "mk": {"CYRILLIC"},
             "kk": {"CYRILLIC"}, "el": {"GREEK"}, "ar": {"ARABIC"}, "fa": {"ARABIC"}, "ur": {"ARABIC"},
             "he": {"HEBREW"}, "th": {"THAI"}, "hi": {"DEVANAGARI"}, "mr": {"DEVANAGARI"}, "ne": {"DEVANAGARI"},
             "ka": {"GEORGIAN"}, "hy": {"ARMENIAN"}}
LATIN_LANGS = {"en", "de", "fr", "es", "it", "pt", "nl", "sv", "da", "nb", "no", "fi", "pl", "cs", "sk", "hu",
               "ro", "tr", "id", "ms", "vi", "hr", "sl", "et", "lv", "lt", "ca", "eu", "ga", "is", "tl", "sq"}
FUNCTION_WORDS = {
    "en": "the and of to is that for with are this you your on from".split(),
    "de": "der die das und ist nicht mit sie ein eine für auf den von zu".split(),
    "fr": "le la les et est des une pour que dans pas vous sur avec du".split(),
    "es": "el la los las y es que para una por con del sus como más".split(),
    "it": "il la di che è per una non con sono gli del della le un".split(),
    "pt": "o a os de que é para uma com não do da em você seu".split(),
    "nl": "de het een en is van dat niet met voor op zijn je ook te".split(),
}


class MainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.stack = []
        self.all, self.main = [], []
        self.in_main = 0

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        self.stack.append(tag)
        if tag in SKIP:
            self.skip += 1
        if tag in ("main", "article"):
            self.in_main += 1

    def handle_endtag(self, tag):
        if tag in VOID or tag not in self.stack:
            return
        while self.stack:
            t = self.stack.pop()
            if t in SKIP:
                self.skip -= 1
            if t in ("main", "article"):
                self.in_main -= 1
            if t == tag:
                break

    def handle_data(self, data):
        if self.skip > 0 or not data.strip():
            return
        self.all.append(data)
        if self.in_main > 0:
            self.main.append(data)


def main_text(html):
    p = MainText()
    try:
        p.feed(html or "")
        p.close()
    except Exception:
        pass
    parts = p.main if len(" ".join(p.main).split()) >= 50 else p.all
    return re.sub(r"\s+", " ", " ".join(parts)).strip()


def tokens(text):
    """Words for spaced scripts; single characters for CJK, Thai and other unspaced scripts."""
    out = []
    for m in re.finditer(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\u0e00-\u0e7f]|[^\W\d_]+", text.lower()):
        out.append(m.group(0))
    return out


def similarity(a, b, n=3):
    ta, tb = tokens(a), tokens(b)
    sa = {tuple(ta[i:i + n]) for i in range(max(0, len(ta) - n + 1))}
    sb = {tuple(tb[i:i + n]) for i in range(max(0, len(tb) - n + 1))}
    if not sa or not sb:
        return 0.0
    return round(len(sa & sb) / len(sa | sb), 3)


def script_shares(text):
    counts = {}
    for ch in text:
        if not ch.isalpha():
            continue
        name = unicodedata.name(ch, "")
        for s in ("LATIN", "CJK", "HIRAGANA", "KATAKANA", "HANGUL", "CYRILLIC", "GREEK", "ARABIC", "HEBREW",
                  "THAI", "DEVANAGARI", "GEORGIAN", "ARMENIAN"):
            if name.startswith(s) or (s == "CJK" and "IDEOGRAPH" in name):
                counts[s] = counts.get(s, 0) + 1
                break
    total = sum(counts.values()) or 1
    return {k: round(v / total, 3) for k, v in counts.items()}


def guess_latin_language(text):
    words = re.findall(r"[^\W\d_]+", text.lower())
    if len(words) < 80:
        return None, {}
    hits = {lang: sum(1 for w in words if w in set(fw)) for lang, fw in FUNCTION_WORDS.items()}
    best = max(hits, key=lambda k: hits[k])
    return best, hits


def text_flags(url, code, text):
    rows = []
    lang = (code or "").split("-")[0]
    words = len(tokens(text))
    if words < 50:
        rows.append({"level": "INFO", "flag": "THIN_MAIN", "url": url, "code": code,
                     "detail": f"{words} words of main text; too little to judge"})
        return rows
    shares = script_shares(text)
    if lang in SCRIPT_OF:
        share = sum(shares.get(s, 0) for s in SCRIPT_OF[lang])
        if share < 0.5:
            rows.append({"level": "WARN", "flag": "TEXT_SCRIPT_MISMATCH", "url": url, "code": code,
                         "detail": f"labelled {code} but only {share:.0%} of letters are in the expected script"})
    elif lang in LATIN_LANGS and shares.get("LATIN", 0) < 0.5:
        rows.append({"level": "WARN", "flag": "TEXT_SCRIPT_MISMATCH", "url": url, "code": code,
                     "detail": f"labelled {code} but most letters are not Latin script"})
    if lang in FUNCTION_WORDS:
        best, hits = guess_latin_language(text)
        if best and best != lang and hits[best] >= 2 * max(1, hits[lang]):
            rows.append({"level": "WARN", "flag": "TEXT_LANGUAGE_MISMATCH", "url": url, "code": code,
                         "detail": f"labelled {code} but the text reads as '{best}' (function words: {hits})"})
    return rows


def pairs_from_map(data):
    pages = data["pages"]
    pairs, seen = [], set()
    for key, page in pages.items():
        targets = {}
        for src in ("html", "header", "sitemap"):
            for a in page.get(src, []):
                code = h.check_code(a["code"])[0]
                if code and code != "x-default" and h.is_absolute(a["abs"]):
                    targets[h.norm_url(a["abs"])] = code
        for t1, c1 in targets.items():
            for t2, c2 in targets.items():
                pair = tuple(sorted((t1, t2)))
                if t1 >= t2 or pair in seen:
                    continue
                p1, p2 = pages.get(t1), pages.get(t2)
                if p1 and p2 and p1.get("status") == 200 and p2.get("status") == 200:
                    seen.add(pair)
                    pairs.append(((p1["url"], c1), (p2["url"], c2)))
    return pairs


def run(fetcher, pairs, threshold=0.6):
    rows, compared, texts = [], [], {}

    def text_of(url):
        if url not in texts:
            res = fetcher.get(url)
            texts[url] = main_text(res["body"]) if res["status"] == 200 else ""
        return texts[url]

    flagged = set()
    for (u1, c1), (u2, c2) in pairs:
        t1, t2 = text_of(u1), text_of(u2)
        for u, c_, t in ((u1, c1, t1), (u2, c2, t2)):
            if u not in flagged:
                flagged.add(u)
                rows += text_flags(u, c_, t)
        sim = similarity(t1, t2)
        compared.append({"a": u1, "a_code": c1, "b": u2, "b_code": c2, "similarity": sim,
                         "a_words": len(tokens(t1)), "b_words": len(tokens(t2))})
        if sim >= threshold and c1.split("-")[0] != c2.split("-")[0]:
            rows.append({"level": "WARN", "flag": "UNTRANSLATED_MAIN", "url": u1, "code": c1,
                         "detail": f"shares {sim:.0%} of its main text with {u2} ({c2}). Google treats localized "
                                   "pages as duplicates when the main content is untranslated. Hreflang is still "
                                   "right here; the question is whether to translate the main content."})
    return {"summary": {"pairs": len(compared), "warnings": sum(1 for r in rows if r["level"] == "WARN")},
            "findings": rows, "pairs": compared}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--map", help="Output of hreflang_map.py")
    ap.add_argument("--pair", nargs=4, action="append", default=[], metavar=("URL_A", "CODE_A", "URL_B", "CODE_B"),
                    help="Compare two URLs directly, each with the language it claims (repeatable)")
    ap.add_argument("--threshold", type=float, default=0.6)
    ap.add_argument("--max-pairs", type=int, default=60)
    ap.add_argument("--delay", type=float, default=2.0)
    a = ap.parse_args()
    pairs = []
    if a.map:
        with open(a.map, encoding="utf-8") as f:
            pairs = pairs_from_map(json.load(f))
    for u1, c1, u2, c2 in a.pair:
        pairs.append(((u1, c1), (u2, c2)))
    if not pairs:
        ap.error("no pairs: give --map with hreflang sets that answer 200, or --pair")
    print(json.dumps(run(h.Fetcher(a.delay), pairs[:a.max_pairs], a.threshold), indent=2, ensure_ascii=False))
    if len(pairs) > a.max_pairs:
        print(f"compared {a.max_pairs} of {len(pairs)} pairs; raise --max-pairs for more", file=sys.stderr)


if __name__ == "__main__":
    main()
