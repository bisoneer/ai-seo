#!/usr/bin/env python3
"""Rebuild ../assets/subtags.json from the IANA Language Subtag Registry.

Usage:
  curl -sS -o lsr.txt https://www.iana.org/assignments/language-subtag-registry/language-subtag-registry
  python3 build_subtags.py --registry lsr.txt

Keeps only what hreflang can use: 2-letter languages (ISO 639-1), 2-letter regions
(ISO 3166-1 alpha-2), and 4-letter scripts (ISO 15924), plus deprecated and private-use codes so
the checker can explain why a code is wrong. Re-run when IANA publishes a new File-Date.
"""
import argparse
import json
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "subtags.json"
URL = "https://www.iana.org/assignments/language-subtag-registry/language-subtag-registry"
# In the IANA registry, but reserved in ISO 3166-1 for something other than a country.
# Google says reserved codes such as EU, UN, or UK have no effect in hreflang.
ISO_RESERVED_REGIONS = ["EU", "EZ", "UN"]


def parse(text):
    """Parse the record-jar format into (file_date, list of dicts with list values)."""
    chunks = text.split("\n%%\n")
    file_date = chunks[0].split(":", 1)[1].strip() if chunks[0].startswith("File-Date") else None
    records = []
    for chunk in chunks[1:]:
        rec, key = {}, None
        for line in chunk.split("\n"):
            if line.startswith("  ") and key:
                rec[key][-1] += " " + line.strip()
            elif ":" in line:
                key, value = line.split(":", 1)
                rec.setdefault(key.strip(), []).append(value.strip())
        if "Subtag" in rec and "Type" in rec:
            records.append(rec)
    return file_date, records


def _expand(start, end):
    """Expand a private-use range such as QM..QZ into its codes."""
    out = []
    for a in range(ord(start[0]), ord(end[0]) + 1):
        lo = ord(start[1]) if a == ord(start[0]) else ord("A")
        hi = ord(end[1]) if a == ord(end[0]) else ord("Z")
        out += [chr(a) + chr(b) for b in range(lo, hi + 1)]
    return out


def build(text):
    file_date, records = parse(text)
    data = {"source": "IANA Language Subtag Registry", "url": URL, "file_date": file_date,
            "languages": {}, "deprecated_languages": {}, "regions": {}, "deprecated_regions": {},
            "private_regions": [], "iso_reserved_regions": ISO_RESERVED_REGIONS,
            "scripts": {}, "private_scripts": ["Qaaa..Qabx"]}
    for rec in records:
        kind, tag = rec["Type"][0], rec["Subtag"][0]
        desc = rec.get("Description", [""])[0]
        preferred = rec.get("Preferred-Value", [None])[0]
        if kind == "language" and len(tag) == 2:
            if "Deprecated" in rec:
                data["deprecated_languages"][tag.lower()] = preferred
            else:
                data["languages"][tag.lower()] = desc
        elif kind == "region" and ".." in tag and len(tag) == 6:
            data["private_regions"] += _expand(*tag.split(".."))
        elif kind == "region" and len(tag) == 2:
            if desc == "Private use":
                data["private_regions"].append(tag.upper())
            elif "Deprecated" in rec:
                data["deprecated_regions"][tag.upper()] = preferred
            else:
                data["regions"][tag.upper()] = desc
        elif kind == "script" and len(tag) == 4 and not tag.startswith("Qa"):
            data["scripts"][tag.title()] = desc
    data["private_regions"] = sorted(set(data["private_regions"]))
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--registry", required=True, help="Saved copy of the IANA registry text file")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    data = build(pathlib.Path(a.registry).read_text(encoding="utf-8"))
    pathlib.Path(a.out).write_text(json.dumps(data, indent=1, ensure_ascii=False, sort_keys=True) + "\n",
                                   encoding="utf-8")
    print(f"{a.out}: {len(data['languages'])} languages, {len(data['regions'])} regions, "
          f"{len(data['scripts'])} scripts (File-Date {data['file_date']})")


if __name__ == "__main__":
    main()
