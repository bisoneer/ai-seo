import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import ua_probe as p  # noqa: E402


def test_detect_challenge():
    assert p.detect_challenge(200, {"cf-mitigated": "challenge"}, "") is True
    assert p.detect_challenge(403, {}, "<title>Just a moment...</title>") is True
    assert p.detect_challenge(200, {}, "<p>Our captcha product</p>") is False
    assert p.detect_challenge(403, {}, "Access Denied") is True


def test_classify():
    base = {"error": None, "status": 200, "bytes": 10000, "challenge": False}
    ok = {"error": None, "status": 200, "bytes": 9000, "challenge": False}
    assert p.classify(base, {**ok, "status": 403, "bytes": 500}) == "BLOCKED"
    assert p.classify(base, {**ok, "bytes": 3000}) == "DIFFERENT"
    assert p.classify(base, ok) == "OK"
    assert p.classify(base, {**ok, "error": "timeout", "status": None}) == "ERROR"
    assert p.classify({**base, "status": 403}, ok) == "INCONCLUSIVE"
    assert p.classify(base, {**ok, "challenge": True}) == "BLOCKED"
