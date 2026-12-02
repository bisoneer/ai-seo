import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import build_subtags as b  # noqa: E402

SAMPLE = """File-Date: 2026-11-30
%%
Type: language
Subtag: en
Description: English
Added: 2005-10-16
%%
Type: language
Subtag: iw
Description: Hebrew
Added: 2005-10-16
Deprecated: 1989-01-01
Preferred-Value: he
%%
Type: language
Subtag: ace
Description: Achinese
%%
Type: region
Subtag: GB
Description: United Kingdom
%%
Type: region
Subtag: FX
Description: Metropolitan France
Deprecated: 1997-07-14
Preferred-Value: FR
%%
Type: region
Subtag: AA
Description: Private use
%%
Type: region
Subtag: QM..QO
Description: Private use
%%
Type: region
Subtag: 419
Description: Latin America and the Caribbean
%%
Type: script
Subtag: Hant
Description: Han (Traditional
  variant)
%%
Type: script
Subtag: Qaaa..Qabx
Description: Private use
"""


def test_build_keeps_only_codes_hreflang_can_use():
    d = b.build(SAMPLE)
    assert d["file_date"] == "2026-11-30"
    assert d["languages"] == {"en": "English"}
    assert d["deprecated_languages"] == {"iw": "he"}
    assert d["regions"] == {"GB": "United Kingdom"}
    assert d["deprecated_regions"] == {"FX": "FR"}
    assert d["private_regions"] == ["AA", "QM", "QN", "QO"]
    assert d["scripts"] == {"Hant": "Han (Traditional variant)"}
    assert "419" not in json.dumps(d["regions"])


def test_bundled_asset_is_current_shape():
    d = json.loads(b.OUT.read_text(encoding="utf-8"))
    assert len(d["languages"]) > 150 and len(d["regions"]) > 240 and len(d["scripts"]) > 150
    assert "en" in d["languages"] and "GB" in d["regions"] and "Hans" in d["scripts"]
    assert "UK" not in d["regions"] and "ZZ" in d["private_regions"] and "XA" in d["private_regions"]
    assert set(d["iso_reserved_regions"]) == {"EU", "EZ", "UN"}
