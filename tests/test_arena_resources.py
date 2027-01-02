"""WK-08 (2027-01-02): arena resource skips with the own / other holder split (report only; ROT2 line unchanged)."""
import json
import sqlite3
from pathlib import Path

from mcf.report import arena_resources as ar
from mcf.rotation import _resource_frac

ROOT = Path(__file__).resolve().parents[1]


def _db(tmp_path, rows):
    p = tmp_path / "j.db"
    c = sqlite3.connect(p)
    c.execute("CREATE TABLE signals (run_id INTEGER, day TEXT, strategy TEXT, status TEXT, reason TEXT, info TEXT)")
    c.executemany("INSERT INTO signals VALUES (?,?,?,?,?,?)", rows)
    c.commit()
    c.close()
    return p


def test_bucket_keeps_the_latch_and_filters_out():
    assert ar.bucket("skipped", "lot cap") == ar.bucket("skipped", "opposite side held") == "symbol crowding"
    assert ar.bucket("skipped", "max positions for this setup") == "per-setup cap"
    assert ar.bucket("skipped", "max concurrent positions") == "slots full"
    assert ar.bucket("skipped", "scaled loss limit") == ar.bucket("skipped", "daily loss limit") == "account halt"
    assert ar.bucket("rejected", '{"code": 40310000, "buying_power": "0"}') == "buying power"
    for why in ("setup daily loss limit", "setup daily loss limit (open)", "cost filter: stop-exit cost 0.20R > 0.15R",
                "not shortable/ETB", "burst brake", "spread 40bps > max"):
        assert ar.bucket("skipped", why) is None
    assert ar.bucket("submitted", "ok") is None


def test_own_other_split_and_window(tmp_path):
    held = lambda *h: json.dumps({"held_by": list(h)})   # noqa: E731
    rows = [(1, "2026-12-01", "S1", "skipped", "lot cap", held("S1"))]                     # outside the 2-session window
    rows += [(1, "2026-12-30", "S1", "submitted", "ok", None)] * 6
    rows += [(1, "2026-12-31", "S1", "skipped", "lot cap", held("S1", "S1")),               # blocked its own refire
             (1, "2026-12-31", "S1", "skipped", "lot cap", held("S1", "S2")),
             (1, "2026-12-31", "S2", "skipped", "opposite side held", held("S1")),
             (1, "2026-12-31", "S2", "skipped", "twin held", None),
             (1, "2026-12-31", "S2", "skipped", "setup daily loss limit (open)", None),
             (3, "2026-12-31", "S2", "shadow_skipped", "lot cap", held("S2"))]              # shadow run: not Live
    d = ar.build({"primary": _db(tmp_path, rows)}, sessions=2)["primary"]
    assert d["signals"] == 11 and d["resource_skips"] == 4 and d["resource_skip_frac"] == round(4 / 11, 4)
    assert d["window"] == "2026-12-30..2026-12-31" and d["by_reason"] == {"symbol crowding": 4}
    assert d["crowding_held_by"] == {"own": 1, "other": 2, "unknown": 1}
    assert d["lot_cap_held_by"] == {"own": 1, "other": 1, "unknown": 0}
    line = ar.seat_audit_lines({"primary": d})[0]
    assert line.startswith("Testing H: 4 resource skips / 11 signals") and "1 held by itself, 2 held by another setup" in line


def test_committed_file_has_every_arena_account_and_no_cap_switches_on():
    """The refresh adds a Testing H row and must not flip the ROT2 gate: every account stays at or under the 5% line."""
    f = ROOT / "docs" / "live" / "arena_resources.json"
    d = json.loads(f.read_text())
    assert set(d["accounts"]) == set(ar.LABELS) and d["asof"] >= "2026-12-31"
    for acct, v in d["accounts"].items():
        assert _resource_frac(f, acct) == v["resource_skip_frac"] <= 0.05, acct
        assert v["resource_skips"] == sum(v["by_reason"].values())
        assert sum(v["crowding_held_by"].values()) == v["by_reason"].get("symbol crowding", 0)
