"""ACCEL-LATESTART (owner 2026-12-24, alert only): a trading job whose first poll is at/after 09:50 ET, or no job /
no polls by 10:05 ET, raises a system-fault alert; nothing is ever restarted. Educational only - not financial advice."""
import gzip
import json
from pathlib import Path

import pandas as pd

from mcf.execution import late_start as L

ROOT = Path(__file__).resolve().parents[1]
DAY = "2026-12-17"


def _now(hm):
    return pd.Timestamp(f"{DAY} {hm}", tz="America/New_York")


def test_on_time_late_and_missing():
    seen = {"primary": {"first_poll": "09:30:01", "session_date": DAY},
            "testing": {"first_poll": "09:53:40", "session_date": DAY},
            "gen": {"first_poll": "09:49:59", "session_date": DAY},
            "livelab": {"first_poll": None, "session_date": DAY, "asof": "x", "phase": "trading"},
            "explore1": {"first_poll": None, "session_date": "2026-12-16"},
            "graveyard": {"first_poll": None, "session_date": None, "error": "status.json: HTTPError"}}
    d = L.decide(_now("10:08"), True, seen)
    v = {a: x["verdict"] for a, x in d["accounts"].items()}
    assert v == {"primary": "ok", "testing": "late_start", "gen": "ok", "livelab": "no_polls", "explore1": "no_job",
                 "graveyard": "unknown"}
    assert d["action"] == "alert" and {a["account"] for a in d["alerts"]} == {"testing", "livelab", "explore1"}


def test_boundary_0950_is_late():
    d = L.decide(_now("10:08"), True, {"primary": {"first_poll": "09:50:00", "session_date": DAY}})
    assert d["accounts"]["primary"]["verdict"] == "late_start"


def test_pending_before_grace_and_window():
    d = L.decide(_now("09:58"), True, {"primary": {"first_poll": None, "session_date": "2026-12-16"}})
    assert d["action"] == "none" and d["accounts"]["primary"]["verdict"] == "pending"
    assert L.decide(_now("09:40"), True, {"primary": {"first_poll": None}})["note"].startswith("outside")
    assert L.decide(_now("11:00"), True, {"primary": {"first_poll": None}})["note"].startswith("outside")
    assert L.decide(_now("10:08"), False, {"primary": {"first_poll": None}})["note"] == "not a market day (holiday)"
    sat = pd.Timestamp("2026-12-19 10:08", tz="America/New_York")
    assert L.decide(sat, True, {"primary": {"first_poll": None}})["action"] == "none"


def test_first_poll_from_chunk():
    rows = [{"t": "09:53:41", "n": 1}, {"t": "09:54:30"}]
    blob = gzip.compress("\n".join(json.dumps(r) for r in rows).encode())
    assert L.first_poll_from_chunk(blob) == "09:53:41"
    assert L.first_poll_from_chunk(gzip.compress(b"")) is None


def test_notify_never_acts_and_pushes_once(monkeypatch, capsys):
    sent = []
    monkeypatch.setattr(L, "push", lambda text: sent.append(text) or True)
    d = L.decide(_now("10:08"), True, {"primary": {"first_poll": "09:53:00", "session_date": DAY}})
    L.notify(d, repeat=False)
    assert d["pushed"] and len(sent) == 1 and "Alert only" in sent[0] and "OPS-SCHED-0847" in sent[0]
    assert "::error title=MCF primary late_start::" in capsys.readouterr().out
    d2 = L.decide(_now("10:23"), True, {"primary": {"first_poll": "09:53:00", "session_date": DAY}})
    L.notify(d2, repeat=True)
    assert not d2["pushed"] and len(sent) == 1


def test_alert_only_no_dispatch_or_writes():
    """The module and its workflow never dispatch / restart a job or write to a branch."""
    src = (ROOT / "mcf/execution/late_start.py").read_text()
    for bad in ("/dispatches", "flatten_prefix", "submit_order", "git push", "/runs/{"):
        assert bad not in src, bad
    wf = (ROOT / ".github/workflows/late-start.yml").read_text()
    assert "contents: read" in wf and "contents: write" not in wf and "actions: write" not in wf
    assert "git push" not in wf and "/dispatches" not in wf
