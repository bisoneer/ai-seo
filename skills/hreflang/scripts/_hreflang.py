#!/usr/bin/env python3
"""Shared helpers for the hreflang scripts: code checks, HTML, Link header and sitemap parsing,
and a polite fetcher. Standard library only.

Rules come from Google's "Tell Google about localized versions of your page" and the IANA
Language Subtag Registry (bundled as ../assets/subtags.json).
"""
import json
import pathlib
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from html.parser import HTMLParser

ASSET = pathlib.Path(__file__).resolve().parent.parent / "assets" / "subtags.json"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
SM_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
XHTML_NS = "{http://www.w3.org/1999/xhtml}"
# Elements that may appear in <head>. Any other start tag closes the head in an HTML parser.
HEAD_TAGS = {"html", "head", "title", "meta", "link", "script", "style", "base", "noscript", "template"}
# Bare language codes that people often use when they mean a country (IANA descriptions).
CONFUSABLE = {"be": ("Belarusian", "Belgium", "nl-BE, fr-BE or de-BE"),
              "uk": ("Ukrainian", "the United Kingdom", "en-GB"),
              "ca": ("Catalan", "Canada", "en-CA or fr-CA"),
              "se": ("Northern Sami", "Sweden", "sv or sv-SE")}

_SUBTAGS = None


def subtags():
    global _SUBTAGS
    if _SUBTAGS is None:
        _SUBTAGS = json.loads(ASSET.read_text(encoding="utf-8"))
    return _SUBTAGS


def check_code(value):
    """Check one hreflang value.

    Returns (normalized, problems). normalized is the code in conventional case (en-GB, zh-Hant)
    or None when Google can't use it. problems is a list of (level, flag, message).
    """
    st = subtags()
    raw = (value or "").strip()
    if raw.lower() == "x-default":
        return "x-default", []
    problems = []
    if "_" in raw:
        problems.append(("ERROR", "BAD_SEPARATOR", f"'{raw}' uses an underscore; hreflang codes use a dash"))
        return None, problems
    parts = raw.split("-")
    lang, rest = parts[0].lower(), parts[1:]
    if not lang:
        return None, [("ERROR", "EMPTY_CODE", "empty hreflang value")]
    if lang in st["deprecated_languages"]:
        pref = st["deprecated_languages"][lang]
        problems.append(("ERROR", "WITHDRAWN_LANGUAGE",
                         f"'{lang}' was withdrawn from ISO 639-1; use '{pref}'"))
        return None, problems
    if lang not in st["languages"]:
        if len(lang) == 2 and (lang.upper() in st["regions"] or lang.upper() == "UK"):
            problems.append(("ERROR", "REGION_ONLY",
                             f"'{raw}' is a region, not a language; Google says the region alone is not valid"))
        else:
            problems.append(("ERROR", "INVALID_LANGUAGE",
                             f"'{lang}' is not an ISO 639-1 language code"))
        return None, problems
    norm = [lang]
    if rest and len(rest[0]) == 4 and rest[0].isalpha():
        script = rest.pop(0).title()
        if script not in st["scripts"]:
            problems.append(("ERROR", "INVALID_SCRIPT", f"'{script}' is not an ISO 15924 script code"))
            return None, problems
        norm.append(script)
    if rest:
        region = rest.pop(0).upper()
        if region.isdigit():
            problems.append(("ERROR", "NUMERIC_REGION",
                             f"'{raw}' uses a numeric region; Google supports only ISO 3166-1 alpha-2 (it names es-419 as unsupported)"))
            return None, problems
        if region == "UK" or region in st["iso_reserved_regions"]:
            hint = " (the United Kingdom is GB)" if region == "UK" else ""
            problems.append(("ERROR", "IGNORED_REGION",
                             f"'{region}' is reserved, not a country code; Google ignores it{hint}"))
            return None, problems
        if region in st["private_regions"]:
            problems.append(("ERROR", "PRIVATE_REGION", f"'{region}' is a private-use code, not a country"))
            return None, problems
        if region in st["deprecated_regions"]:
            pref = st["deprecated_regions"][region]
            tail = f"; use '{pref}'" if pref else ""
            problems.append(("ERROR", "WITHDRAWN_REGION", f"'{region}' is no longer an assigned country code{tail}"))
            return None, problems
        if region not in st["regions"]:
            problems.append(("ERROR", "INVALID_REGION", f"'{region}' is not an ISO 3166-1 alpha-2 country code"))
            return None, problems
        norm.append(region)
    if rest:
        problems.append(("ERROR", "EXTRA_PARTS",
                         f"'{raw}' has parts Google doesn't support (language, optional script, optional region only)"))
        return None, problems
    if len(norm) == 1 and lang in CONFUSABLE:
        name, meant, use = CONFUSABLE[lang]
        problems.append(("WARN", "CHECK_INTENT",
                         f"'{lang}' means {name}. If the page targets {meant}, use {use}"))
    return "-".join(norm), problems


def norm_url(url):
    """Lowercase scheme and host, drop the fragment. Path, trailing slash and query stay exact,
    because Google crawls URLs exactly as listed."""
    p = urllib.parse.urlsplit((url or "").strip())
    return urllib.parse.urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path or "/", p.query, ""))


def is_absolute(href):
    p = urllib.parse.urlsplit((href or "").strip())
    return p.scheme in ("http", "https") and bool(p.netloc)


class PageParser(HTMLParser):
    """Collects hreflang links (noting whether each sits inside <head>), the canonical, <html lang>,
    and same-site anchor hrefs for spotting unannotated language versions."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_head = True
        self.lang = None
        self.canonical = None
        self.canonical_has_hreflang = False
        self.alternates = []
        self.anchors = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html" and self.lang is None and a.get("lang"):
            self.lang = a["lang"].strip()
        if tag == "body" or (tag not in HEAD_TAGS and self.in_head):
            self.in_head = False
        if tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel and self.canonical is None:
                self.canonical = a.get("href", "").strip()
                if "hreflang" in a:
                    self.canonical_has_hreflang = True
            if "alternate" in rel and "hreflang" in a:
                extra = sorted(k for k in a if k in ("media", "type"))
                self.alternates.append({"code": a["hreflang"].strip(), "href": a.get("href", "").strip(),
                                        "in_head": self.in_head, "extra_attrs": extra})
        if tag == "a" and a.get("href") and len(self.anchors) < 2000:
            self.anchors.append(a["href"].strip())

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False


def parse_page(html):
    p = PageParser()
    try:
        p.feed(html or "")
        p.close()
    except Exception:  # malformed markup: keep whatever was parsed
        pass
    return p


def parse_link_header(value):
    """Return [{"code", "href"}] for rel=alternate entries with hreflang in an HTTP Link header,
    plus the canonical URL from the same header (or None)."""
    out, canonical = [], None
    for m in re.finditer(r"<([^>]*)>\s*((?:;\s*[^;,]+(?:=\s*(?:\"[^\"]*\"|[^;,]*))?)*)", value or ""):
        href, params = m.group(1).strip(), m.group(2)
        kv = {}
        for pm in re.finditer(r";\s*([a-zA-Z-]+)\s*(?:=\s*(\"[^\"]*\"|[^;,]*))?", params):
            kv[pm.group(1).lower()] = (pm.group(2) or "").strip().strip('"')
        rel = kv.get("rel", "").lower().split()
        if "alternate" in rel and "hreflang" in kv:
            out.append({"code": kv["hreflang"], "href": href})
        if "canonical" in rel and canonical is None:
            canonical = href
    return out, canonical


def parse_sitemap(xml_text):
    """Return ("index", [sitemap URLs]) or ("urlset", {loc: [{"code", "href"}]})."""
    root = ET.fromstring(xml_text)
    if root.tag.endswith("sitemapindex"):
        return "index", [el.text.strip() for el in root.iter(SM_NS + "loc") if el.text]
    urls = {}
    for u in root.iter(SM_NS + "url"):
        loc_el = u.find(SM_NS + "loc")
        if loc_el is None or not loc_el.text:
            continue
        alts = []
        for link in u.findall(XHTML_NS + "link"):
            if "alternate" in (link.get("rel") or "").lower().split() and link.get("hreflang") is not None:
                alts.append({"code": link.get("hreflang").strip(), "href": (link.get("href") or "").strip()})
        urls[loc_el.text.strip()] = alts
    return "urlset", urls


def _gunzip(data):
    if data[:2] == b"\x1f\x8b":
        try:
            return zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(data)
        except zlib.error:
            return data
    return data


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # report the 3xx itself; hreflang targets must answer 200 directly


_OPENER = urllib.request.build_opener(_NoRedirect)


class Fetcher:
    """Sequential fetcher with a pause between requests and a per-URL cache. Never follows redirects."""

    def __init__(self, delay=2.0, opener=None):
        self.delay, self.opener, self.cache, self._last = delay, opener or _OPENER, {}, 0.0

    def get(self, url, headers=None, use_cache=True):
        key = (url, tuple(sorted((headers or {}).items())))
        if use_cache and key in self.cache:
            return self.cache[key]
        wait = self.delay - (time.time() - self._last)
        if self._last and wait > 0:
            time.sleep(wait)
        h = {"User-Agent": UA}
        h.update(headers or {})
        req = urllib.request.Request(url, headers=h)
        try:
            with self.opener.open(req, timeout=25) as resp:
                res = {"status": resp.status, "headers": _hdrs(resp.headers),
                       "body": _gunzip(resp.read(3_000_000)).decode("utf-8", "replace"), "error": None}
        except urllib.error.HTTPError as e:
            body = _gunzip(e.read(3_000_000)).decode("utf-8", "replace") if e.fp else ""
            res = {"status": e.code, "headers": _hdrs(e.headers), "body": body, "error": None}
        except Exception as e:  # DNS, TLS, timeout
            res = {"status": None, "headers": {}, "body": "", "error": f"{type(e).__name__}: {e}"}
        self._last = time.time()
        self.cache[key] = res
        return res


def _hdrs(msg):
    return {k.lower(): ", ".join(msg.get_all(k)) for k in set(msg.keys())} if msg else {}


def read_urls(args_urls, url_file):
    urls = list(args_urls or [])
    if url_file:
        for line in pathlib.Path(url_file).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                urls.append(line)
    return urls
