"""WK-04 (2027-01-02): evening jobs started from the closing trade run (mcf/execution/handover.py run_evening), their
cron lines kept as backups, and a second-run (idempotency) check for each job. No network.
Educational only - not financial advice."""
import json
from datetime import time
from pathlib import Path

import pandas as pd
import yaml

from mcf.execution import handover as ho
from mcf.replay import packs, store

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows"
DAY = "2026-12-30"
BOT = {"login": "github-actions[bot]"}


def at(hm, day=DAY):
    return pd.Timestamp(f"{day} {hm}", tz="America/New_York")


def run(hm, status="completed", conclusion="success", event="workflow_dispatch", actor=BOT, day=DAY):
    return {"id": 7, "status": status, "conclusion": conclusion, "event": event, "triggering_actor": actor,
            "created_at": at(hm, day).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")}


def _on(y):
    return y[True] if True in y else y["on"]                           # PyYAML reads `on:` as True


# ------------------------------------------------------------------------------------------------ the decision
def test_closing_run_starts_each_evening_job_once():
    nb, since = time(16, 40), ho.EOD_SINCE
    d = ho.decide_evening("store-bars.yml", at("15:58"), [], nb, since)
    assert d["action"] == "dispatch" and d["not_before"] == "16:40"
    # second closing-run check (another trade run ends a minute later): our own dispatch covers tonight
    for st, co in (("queued", None), ("in_progress", None), ("completed", "success")):
        assert ho.decide_evening("store-bars.yml", at("15:59"), [run("15:58", st, co)], nb, since)["action"] == "none"
    # a failed chain run is retried once, then capped; the cron line stays the backup
    bad = run("15:58", conclusion="failure")
    assert ho.decide_evening("store-bars.yml", at("16:15"), [bad], nb, since)["action"] == "dispatch"
    assert ho.decide_evening("store-bars.yml", at("16:15"), [bad, bad], nb, since)["action"] == "capped"


def test_only_runs_that_do_tonights_work_count():
    nb, since = time(16, 5), ho.EOD_SINCE
    owner = {"login": "misiti15"}
    # in-session runs (cron delivered 15:57, an owner dispatch 15:52, a morning bot dispatch) do not cover the catch-up
    early = [run("15:57", event="schedule", actor=owner), run("15:52", actor=owner), run("10:01")]
    assert ho.decide_evening("compass.yml", at("15:58"), early, nb, since)["action"] == "dispatch"
    # a cron line (or manual start) that arrived from not_before on does
    assert ho.decide_evening("compass.yml", at("17:55"), [run("16:07", event="schedule", actor=owner)], nb,
                             since)["action"] == "none"


def test_half_day_leaves_the_jobs_to_their_cron_line():
    # 13:00 close: store-bars (16:40 ET), primary-candidates (16:20) and the compass table (16:02) are > 60 min away
    d = ho.decide_evening("primary-candidates.yml", at("12:58"), [], time(16, 20), time(12, 55))
    assert d["action"] == "none" and "cron" in d["reasons"][0]
    assert all(f is not None and f >= time(16, 0) for _, _, f in ho.EVENING)       # every job: after a regular close


def test_wait_seconds_is_bounded():
    assert ho.wait_seconds(at("15:58"), "16:40") == 42 * 60
    assert ho.wait_seconds(at("16:41"), "16:40") == 0                  # late start (cron-time arrival): no wait
    assert ho.wait_seconds(at("12:58"), "16:20") == 0                  # > 60 min away: never a long sleep
    assert ho.wait_seconds(at("15:58"), "") == 0 and ho.wait_seconds(at("15:58"), "soon; rm -rf") == 0
    assert ho.wait_seconds(at("15:58").tz_convert("UTC"), "16:05") == 7 * 60


def _run_eod(monkeypatch, hm, runs_by_wf=None, market=True, mode="act"):
    sent = []
    monkeypatch.setattr(ho, "_runs_today", lambda wf, now: (runs_by_wf or {}).get(wf, []))
    monkeypatch.setattr(ho.sg, "market_open_today", lambda day: market)
    monkeypatch.setattr(ho, "_dispatch", lambda wf, ref, inputs=None: sent.append((wf, ref, inputs)))
    monkeypatch.setattr(ho.pd.Timestamp, "now", classmethod(lambda cls, tz=None: at(hm)))
    monkeypatch.setattr("mcf.execution.market_calendar.session_close", lambda day, *a, **k: time(16, 0))
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    return ho.run_eod("main", mode), sent


def test_run_eod_dispatches_eod_then_the_evening_jobs(monkeypatch):
    d, sent = _run_eod(monkeypatch, "15:58")
    assert sent == [("eod.yml", "main", {"auto": "true"}),
                    ("store-bars.yml", "main", {"not_before": "16:40"}),
                    ("primary-candidates.yml", "main", {"not_before": "16:20"}),
                    ("compass.yml", "main", {"not_before": "16:02"})]
    assert [e["action"] for e in d["evening"]] == ["dispatch"] * 3
    # SECOND RUN: everything dispatched a minute ago -> nothing is sent twice
    done = {wf: [run("15:58", "queued", None)] for wf in ("eod.yml", "store-bars.yml", "primary-candidates.yml", "compass.yml")}
    d, sent = _run_eod(monkeypatch, "15:59", done)
    assert sent == [] and d["action"] == "none" and [e["action"] for e in d["evening"]] == ["none"] * 3
    # EOD started by its workflow_run chain, evening jobs not yet: they still start
    d, sent = _run_eod(monkeypatch, "15:59", {"eod.yml": [run("15:58", event="workflow_run")]})
    assert [x[0] for x in sent] == ["store-bars.yml", "primary-candidates.yml", "compass.yml"]
    # dry mode, mid-day hand-over end, holiday: nothing
    assert _run_eod(monkeypatch, "15:58", mode="dry")[1] == []
    d, sent = _run_eod(monkeypatch, "14:43")
    assert sent == [] and d["evening"] == []
    assert _run_eod(monkeypatch, "15:58", market=False)[1] == []


def test_one_failing_dispatch_never_blocks_the_rest(monkeypatch):
    sent = []

    def disp(wf, ref, inputs=None):
        if wf == "store-bars.yml":
            raise RuntimeError("HTTP 422")
        sent.append(wf)

    monkeypatch.setattr(ho, "_runs_today", lambda wf, now: [])
    monkeypatch.setattr(ho, "_dispatch", disp)
    monkeypatch.setattr("mcf.execution.market_calendar.session_close", lambda day, *a, **k: time(16, 0))
    ev = ho.run_evening(at("15:58"), DAY, "main", "act")
    assert sent == ["primary-candidates.yml", "compass.yml"] and ev[0]["action"] == "error"


def test_another_trade_run_still_active_means_not_the_closing_run():
    own, other = {"id": 1, "status": "in_progress"}, {"id": 2, "status": "in_progress"}
    js = {2: [{"name": "session (primary)", "status": "in_progress"}]}
    assert ho.decide_eod(at("15:57"), True, [own, other], js, 1, [], 0)["closing"] is False
    d = ho.decide_eod(at("15:57"), True, [own], {}, 1, [run("15:56")], 0)
    assert d["action"] == "none" and d["closing"] is True              # EOD done, still the closing run


# ------------------------------------------------------------------------------------------------ the workflows
def test_workflows_accept_the_chain_dispatch_and_keep_their_cron_backups():
    crons = {"store-bars.yml": ["40 21 * * 1-5"], "primary-candidates.yml": ["55 21 * * 1-5"],
             "tags1.yml": ["47 23 * * 1-5"],
             "compass.yml": ["45 13 * * 1-5", "0,15,30,45 14-20 * * 1-5", "0 21 * * 1-5", "30 22 * * 1-5"]}
    for wf, _, _ in ho.EVENING:
        text = (WF / wf).read_text()
        y = yaml.safe_load(text)
        on = _on(y)
        assert [c["cron"] for c in on["schedule"]] == crons[wf]        # backups unchanged
        assert on["workflow_dispatch"]["inputs"]["not_before"]["default"] == ""
        assert y["permissions"]["contents"] == "write"
        job = next(iter(y["jobs"].values()))
        steps = job["steps"]
        wait = [i for i, s in enumerate(steps) if "handover wait" in str(s.get("run", ""))]
        assert len(wait) == 1 and "not_before != ''" in steps[wait[0]]["if"]
        assert steps[wait[0]]["env"]["NOT_BEFORE"].endswith("inputs.not_before }}")   # never pasted into the shell
        assert "${{" not in steps[wait[0]]["run"]
        work = [i for i, s in enumerate(steps) if any(k in str(s.get("run", "")) for k in
                ("packs stored", "mcf.report.primary_candidates", "mcf.report.compass_live"))]
        assert wait[0] < min(work)                                     # nothing is read before the wait
        nb = ho.plus_close(time(15, 58), wf)                           # the wait fits inside the job timeout
        assert job["timeout-minutes"] >= nb + 5
    y = yaml.safe_load((WF / "tags1.yml").read_text())
    assert [c["cron"] for c in _on(y)["schedule"]] == crons["tags1.yml"] and "workflow_dispatch" in _on(y)
    # the dispatcher: trade.yml's eod-start job runs with the workflow token and actions: write
    tr = yaml.safe_load((WF / "trade.yml").read_text())
    assert tr["permissions"]["actions"] == "write"
    assert tr["jobs"]["eod-start"]["env"]["GITHUB_TOKEN"] == "${{ github.token }}"
    # out of scope (owner card D6): no session-start / in-session dispatch was added
    assert not any(wf in ("trade.yml", "late-start.yml", "session-guard.yml", "watchdog.yml") for wf, _, _ in ho.EVENING)


def test_store_bars_starts_tags1_once():
    text = (WF / "store-bars.yml").read_text()
    y = yaml.safe_load(text)
    assert y["permissions"]["actions"] == "write" and y["jobs"]["store"]["env"]["GH_TOKEN"] == "${{ github.token }}"
    steps = y["jobs"]["store"]["steps"]
    names = [s.get("name", "") for s in steps]
    i = names.index("Start tags1 (evening chain, WK-04)")
    assert i > names.index("Build and upload packs (one session at a time)")
    st = steps[i]
    assert "inputs.start == ''" in st["if"]                            # never from the 2-year month chunks
    assert "gh workflow run tags1.yml" in st["run"]
    assert "already saved: tags1 not started" in st["run"]             # second run (late cron): no second tags1
    assert "research/tags1/tags/$d.csv.gz" in st["run"]


# ------------------------------------------------------------------------------------------------ second runs
def test_second_run_store_bars_skips_a_stored_session(tmp_path, capsys):
    """Run 1 uploaded 1min-<day>.parquet; run 2 (the late cron) lists it as stored and the build loop skips it."""
    tag = store.release_tag(DAY)
    rel = [{"tag_name": tag, "assets": [{"name": f"1min-{DAY}.parquet", "size": 1}, {"name": f"1day-{DAY}.parquet", "size": 1}]}]
    f = tmp_path / "rel0.json"
    f.write_text(json.dumps(rel))
    packs.main(["stored", "--releases", str(f)])
    assert DAY in capsys.readouterr().out.split()
    text = (WF / "store-bars.yml").read_text()
    assert 'if grep -qx "$d" on_release.txt; then echo "$d already on the release"; continue; fi' in text
    assert "--clobber" not in text.replace("# never --clobber", "")    # an existing asset is never overwritten
    # and today's session is never built early, even if the chain wait were skipped (a partial pack would be permanent)
    assert '[ "$d" = "$(TZ=America/New_York date +%F)" ] && [ "$(TZ=America/New_York date +%H%M)" -lt 1610 ]' in text
    assert dict((w, a) for w, a, _ in ho.EVENING)["store-bars.yml"] >= 10


def test_second_run_tags1_skips_a_tagged_session():
    text = (WF / "tags1.yml").read_text()
    assert '[ -f "research/tags1/tags/$d.csv.gz" ]; then echo "$d already tagged"; continue; fi' in text
    assert 'git diff --cached --quiet && { echo "no new tags"; exit 0; }' in text


def test_second_run_primary_candidates_rebuilds_the_same_file():
    from mcf.report import primary_candidates as PC

    days = ["2026-12-21", "2026-12-22", "2026-12-23", "2026-12-28", "2026-12-29", DAY]
    rows = [{"account": "testing2", "strategy": s, "symbol": f"S{i}", "date": d, "entry_time": f"{d} 10:{i:02d}:00",
             "r": r / 5} for s, r in (("A0", 3.0), ("A1", 2.0), ("A2", -1.0)) for d in days for i in range(5)]
    tr = pd.DataFrame(rows)
    asg = {"accounts": {"testing2": ["A0", "A1", "A2"]}, "setups": {}}
    one = PC.build(tr, asg, DAY, ledger=[], now="2026-12-30 16:24")
    two = PC.build(tr.copy(), asg, DAY, ledger=[], prev=one, now="2026-12-30 21:17")      # the late cron arrival
    one.pop("generated"), two.pop("generated")
    assert json.dumps(one, sort_keys=True, default=str) == json.dumps(two, sort_keys=True, default=str)
    text = (WF / "primary-candidates.yml").read_text()
    assert 'git diff --cached --quiet && { echo "no change"; exit 0; }' in text
    # the chain waits past the 16:15 ET cut-off of last_closed_day, so today's session is the one stamped
    assert PC.last_closed_day([DAY], at("16:20")) == DAY and PC.last_closed_day(["2026-12-29", DAY], at("15:58")) == "2026-12-29"
    assert dict((w, f) for w, _, f in ho.EVENING)["primary-candidates.yml"] >= time(16, 15)


def test_second_run_compass_is_covered_by_its_own_tests():
    # mcf.report.compass_live / compass_cond second runs are tested where they live
    assert "def test_update_idempotent_catch_up" in (ROOT / "tests/test_compass_live.py").read_text()
    assert "def test_update_appends_idempotent_and_chains_previous_close" in (ROOT / "tests/test_compass_cond.py").read_text()
