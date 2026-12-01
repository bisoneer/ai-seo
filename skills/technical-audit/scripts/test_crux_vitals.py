import io
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import crux_vitals as c  # noqa: E402


def _metric(p75, dens):
    return {"percentiles": {"p75": p75},
            "histogram": [{"start": 0, "density": dens[0]}, {"density": dens[1]}, {"density": dens[2]}]}


CURRENT = {"record": {
    "key": {"origin": "https://x.com", "formFactor": "PHONE"},
    "metrics": {"largest_contentful_paint": _metric(2063, [0.8, 0.15, 0.05]),
                "interaction_to_next_paint": _metric(251, [0.7, 0.2, 0.1]),
                "cumulative_layout_shift": _metric("0.05", [0.9, 0.08, 0.02]),
                "navigation_types": {"fractions": {"navigate": 0.9}}},
    "collectionPeriod": {"firstDate": {"year": 2026, "month": 11, "day": 1},
                         "lastDate": {"year": 2026, "month": 11, "day": 28}}}}


def test_current_rates_each_metric_and_fails_on_inp():
    r = c.summarize_current("https://x.com", 200, CURRENT)
    m = r["metrics"]
    assert m["lcp_ms"] == {"p75": 2063, "rating": "good", "share": {"good": 0.8, "middle": 0.15, "poor": 0.05}}
    assert m["inp_ms"]["rating"] == "not good" and m["cls"]["p75"] == 0.05
    assert r["passes_cwv"] is False and r["period"] == ["2026-11-01", "2026-11-28"]
    assert "navigation_types" not in str(m)


def test_missing_inp_means_unknown_not_fail():
    data = json.loads(json.dumps(CURRENT))
    del data["record"]["metrics"]["interaction_to_next_paint"]
    r = c.summarize_current("https://x.com", 200, data)
    assert r["passes_cwv"] is None and "unknown" in r["note"]


def test_404_is_no_data():
    r = c.summarize_current("https://x.com/a", 404, {"message": "chrome ux report data not found"})
    assert r["no_data"] is True


def _hist_periods(n, start_day=1):
    out = []
    for i in range(n):
        s = c.dt.date(2026, 6, start_day) + c.dt.timedelta(weeks=i)
        e = s + c.dt.timedelta(days=27)
        out.append({"firstDate": {"year": s.year, "month": s.month, "day": s.day},
                    "lastDate": {"year": e.year, "month": e.month, "day": e.day}})
    return out


def test_history_fix_date_excludes_overlapping_periods():
    periods = _hist_periods(12)
    p75s = [3000] * 6 + [2000] * 6
    data = {"record": {"key": {"origin": "https://x.com"}, "collectionPeriods": periods,
                       "metrics": {"largest_contentful_paint": {"percentilesTimeseries": {"p75s": p75s}}}}}
    fix = "2026-07-20"
    r = c.summarize_history("https://x.com", 200, data, fix)
    lcp = r["metrics"]["lcp_ms"]
    spans = [(x["start"], x["end"]) for x in lcp["series"]]
    overlapping = [s for s in spans if s[0] < fix <= s[1]]
    assert lcp["fix"]["before_periods"] + lcp["fix"]["after_periods"] + len(overlapping) == 12
    assert lcp["fix"]["after_median"] == 2000 and lcp["first"] == 3000 and lcp["last"] == 2000
    assert lcp["good_periods"] == 6 and lcp["last_rating"] == "good"


def test_history_handles_null_gaps():
    data = {"record": {"collectionPeriods": _hist_periods(3),
                       "metrics": {"cumulative_layout_shift": {"percentilesTimeseries": {"p75s": ["0.2", None, "0.08"]}}}}}
    cls = c.summarize_history("https://x.com", 200, data)["metrics"]["cls"]
    assert cls["first"] == 0.2 and cls["last"] == 0.08 and cls["good_periods"] == 1


class _Resp(io.BytesIO):
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return None


def test_main_posts_body_and_hides_key(monkeypatch, capsys):
    sent = []

    def fake(req, timeout=60):
        sent.append(json.loads(req.data))
        return _Resp(json.dumps(CURRENT).encode())

    monkeypatch.setattr(c.urllib.request, "urlopen", fake)
    monkeypatch.setenv(c.ENV, "secret-key")
    monkeypatch.setattr(sys, "argv", ["crux_vitals.py", "current", "--origin", "https://x.com",
                                      "--form-factor", "PHONE"])
    c.main()
    out = capsys.readouterr().out
    assert sent[0]["origin"] == "https://x.com" and sent[0]["formFactor"] == "PHONE"
    assert "largest_contentful_paint" in sent[0]["metrics"] and "secret-key" not in out
