"""REPS2 nightly re-score (owner REPS2 2026-11-17; USAGE1 3f: one scripted shadow / replay scorer). Scripts only, one
inbox-ready block. Run after the close, once the data branches have the session (git fetch first):

    git fetch origin mcf-data mcf-data-testing mcf-data-testing2 ... (every mcf-data* branch)
    python research/reps2/nightly.py [--replay] [--day YYYY-MM-DD]

Steps
  1. SHADOW SCORE   mcf.research.shadow_calib over every account journal -> research/reps2/shadow/ (match, extra, R bias
                    per family, tier from config/effective_sessions.json) + the earliest session each family can reach a
                    tier (>= calibration_min_days held-out days and >= calibration_min_live_entries live entries).
  2. REPLAY + REAL QUOTES (--replay; ~1 h, 3 accounts): the calibrated replay (research/replay_cal/params_v2.json, frozen)
                    of the day with the recorded quotes and with the modelled ones, each scored with
                    research/replay_cal/score.py -> research/reps2/replay_quotes/<day>/; rolling numbers over every
                    recorded-quote session in research/reps2/replay_quotes/rolling.json.
  3. FAST LANE      research/reps2/fastlane.py -> research/reps2/fastlane/
  4. EARLY DECISIONS research/reps2/sprt.py --verdicts-only -> research/reps2/sprt/
  5. GY FOOT RACE   python -m mcf.report.arena_reps, then python -m mcf.report.footrace --asof <day> ->
                    docs/live/arena_reps.json + docs/live/footrace.json (owner FOOTRACE 2026-11-19; commit both)
  6. C20 BOARD      python -m mcf.report.c20 --day <day> -> docs/live/c20.json (leaderboard C20 rank + pile-up columns),
                    docs/live/solo_spy.json (Solo vs SPY card), docs/live/missed_whatif.json + research/missed_top30/<day>.csv
                    (TOP30 "Missed (what-if)", SIMULATED) (owner MCF Board 2026-12-01; commit all)
  7. PRED LEDGER    research/accel/ledger/nightly.py --day <day> -> research/accel/ledger/rows/<day>.jsonl + manifest +
                    SHA256SUMS (owner ACCEL-LEDGER 2026-12-24, record only: append-only, hash-locked early signs per seated
                    setup; never benches / kills / gates anything, rule 26; commit the rows; research/accel/ledger/NIGHTLY.md)
  8. FASTVAL        research/fastval/capsule_nightly.py build --day <day> --out research/fastval/archive, then
                    research/fastval/fastcheck.py -> research/fastval/archive/capsule-<day>.tar.xz + <day>.json and
                    research/fastval/fastcheck/<day>.json (owner FASTVAL-1222 2026-12-24 "archive + score": session-input
                    capsule + dead / duplicate flags for generator setups, weight 0, never kills; commit all three;
                    research/fastval/NIGHTLY.md)
Writes research/reps2/nightly/<day>.md (the block) and appends research/reps2/nightly/history.jsonl. Alerts (in the
block) when the rolling numbers miss the targets. Research only: never edits config, setups or accounts.
Educational only - not financial advice."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
from mcf.research import effective as E          # noqa: E402
from mcf.research import shadow_calib as SC      # noqa: E402

ACCOUNTS = ["primary", "testing", "testing2"]
PARAMS = ROOT / "research" / "replay_cal" / "params_v2.json"


def shadow_step(out: Path) -> dict:
    rows = SC.branch_rows()
    s = SC.write(rows, out)
    c = E.load()
    df = pd.DataFrame(rows, columns=SC.COLS)
    days = sorted(df["day"].astype(str).unique())
    need_d, need_n = int(c["calibration_min_days"]), int(c["calibration_min_live_entries"])
    proj = {}
    for fam, a in s["families"].items():
        g = df[df["family"] == fam]
        per_day = a["live_entries"] / max(1, a["days"])
        more_days = max(0, need_d - a["days"])
        more_n = 0 if a["live_entries"] >= need_n else (None if per_day == 0 else
                                                        int(-(-(need_n - a["live_entries"]) // per_day)))
        wait = None if more_n is None else max(more_days, more_n)
        fidelity_ok = (a["match"] or 0) >= c["tiers"][0]["min_match"] and (a["extra_rate"] or 0) <= \
            c["tiers"][0]["max_extra"] and not a["optimistic"]
        proj[fam] = {"days": a["days"], "live_entries": a["live_entries"], "match": a["match"],
                     "extra": a["extra_rate"], "bias_r": a["bias_r"], "tier_now": a["tier"],
                     "sessions_to_eligible": wait, "on_track_for": "calibrated" if fidelity_ok else
                     ("partial" if (a["match"] or 0) >= c["tiers"][1]["min_match"] else "below")}
        del g
    s["projection"] = proj
    s["days_scored"] = days
    (out / "projection.json").write_text(json.dumps(proj, indent=1))
    return s


def _run(cmd: list[str], log: Path) -> int:
    with open(log, "a") as f:
        return subprocess.run(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT).returncode


def replay_step(day: str, out_root: Path, runs: Path) -> dict:
    """Calibrated replay of `day` with recorded vs modelled quotes, each scored like the held-out."""
    from mcf.replay import store
    if not store.pull_packs([pd.Timestamp(day).date()], daily=True, log=lambda m: None):
        return {"skipped": f"no session pack for {day} yet (store-bars workflow ~16:40 ET); re-run later with --replay"}
    out = out_root / day
    out.mkdir(parents=True, exist_ok=True)
    modelled = runs / "params_v2_modelled.json"
    runs.mkdir(parents=True, exist_ok=True)
    p = json.loads(PARAMS.read_text())
    p["recorded_quotes"] = False
    modelled.write_text(json.dumps(p))
    log = out / "run.log"
    live_dir = runs / "live"
    live_dir.mkdir(parents=True, exist_ok=True)
    for br in ("mcf-data", "mcf-data-testing", "mcf-data-testing2"):
        (live_dir / f"{br}.db").write_bytes(subprocess.run(["git", "-C", str(ROOT), "show", f"origin/{br}:journal.db"],
                                                           capture_output=True, check=True).stdout)
    res = {}
    for tag, params in (("recorded", PARAMS), ("modelled", modelled)):
        rd = runs / tag
        for acct in ACCOUNTS:
            _run([sys.executable, "-m", "mcf.replay", "run", "--account", acct, "--dates", day, "--as-live",
                  "--universe", "live", "--live-cal", str(params), "--jobs", "1", "--out", str(rd)], log)
        _run([sys.executable, str(ROOT / "research" / "replay_cal" / "score.py"), "--run", str(rd), "--dates", f"{day}..{day}",
              "--accounts", ",".join(ACCOUNTS), "--live-dir", str(live_dir), "--out", str(out / tag)], log)
        f = out / tag / "scorecard.json"
        res[tag] = json.loads(f.read_text()).get("pooled") if f.exists() else None
        q = {}
        for acct in ACCOUNTS:
            st = rd / acct / day / "stats.json"
            if st.exists():
                lc = (json.loads(st.read_text()).get("live_cal") or {})
                q[acct] = {k: lc.get(k) for k in ("quotes_real", "quotes_modelled")}
        res[f"{tag}_quote_sources"] = q
    (out / "result.json").write_text(json.dumps(res, indent=1, default=str))
    return res


def rolling(out_root: Path) -> dict:
    """Pooled numbers over every scored recorded-quote session (trade-weighted from each day's per-account files)."""
    tot = {"recorded": [], "modelled": []}
    for d in sorted(p for p in out_root.iterdir() if p.is_dir()):
        for tag in tot:
            f = d / tag / "per_account.csv"
            if f.exists():
                x = pd.read_csv(f)
                x = x[x["account"] != "pooled"]
                x["day"] = d.name
                tot[tag].append(x)
    out = {}
    for tag, xs in tot.items():
        if not xs:
            continue
        x = pd.concat(xs)
        n = float(x["live_trades"].sum())
        ext = float((x["replay_trades"] - x["matched"]).sum())
        out[tag] = {"sessions": int(x["day"].nunique()), "live_trades": int(n),
                    "match": round(float(x["matched"].sum()) / n, 4) if n else None,
                    "extra": round(ext / n, 4) if n else None}
    (out_root / "rolling.json").write_text(json.dumps(out, indent=1))
    return out


def block(day: str, sh: dict, rq: dict | None, roll: dict | None, fl: pd.DataFrame, sp: dict) -> str:
    o = sh.get("overall") or {}
    pc = lambda v: "–" if v is None else f"{v * 100:.1f}%"  # noqa: E731
    near = sorted(((k, v) for k, v in sh["projection"].items() if v["sessions_to_eligible"] is not None),
                  key=lambda kv: (kv[1]["sessions_to_eligible"], -kv[1]["live_entries"]))
    calib = [k for k, v in near if v["on_track_for"] == "calibrated"]
    lines = [f"## REPS2 nightly re-score — {day} (research/reps2/nightly.py)", "",
             f"- FYI | Shadow vs live ({len(sh['days_scored'])} held-out days): match {pc(o.get('match'))}, extra "
             f"{pc(o.get('extra_rate'))} ({o.get('resource_blocked', 0)} resource-blocked, not extra), R bias "
             f"{o.get('bias_r')}R (t {o.get('bias_t')}; shadow below live = conservative), daily R corr "
             f"{o.get('daily_r_corr')}. Families on track for the 0.35 tier: {len(calib)} of {len(near)}; tier earned "
             f"after >= 3 days and >= 30 live entries per family (config). SRCV1: blend weight stays 0 until "
             "research/src_value/score.py measures it (monthly).",
             ]
    if rq and rq.get("skipped"):
        lines.append(f"- FYI | Replay re-score skipped: {rq['skipped']}.")
    elif rq:
        r, m = rq.get("recorded") or {}, rq.get("modelled") or {}
        lines.append(f"- FYI | Replay {day}, real vs modelled quotes: match {pc(r.get('match'))} vs {pc(m.get('match'))}, "
                     f"extra {pc(r.get('extra'))} vs {pc(m.get('extra'))}, bias {r.get('bias'):+.3f} vs {m.get('bias'):+.3f}R."
                     + (f" Rolling real-quote ({roll['recorded']['sessions']} sessions): match "
                        f"{pc(roll['recorded']['match'])}, extra {pc(roll['recorded']['extra'])}."
                        if roll and roll.get("recorded") else ""))
        if r.get("match") is not None and (r["match"] < 0.98 or (r.get("extra") or 0) > 0.02):
            lines.append("- ALERT | replay below the 98% / 2% targets with real quotes (anti-rose-colored-glasses rule 2);"
                         " replay weight stays 0.")
    rc = fl["route"].value_counts().to_dict() if len(fl) else {}
    top = ", ".join(f"{r.setup} ({r.accounts}, {r.live_trades} live, {r.route})" for r in fl.head(5).itertuples())
    lines.append(f"- FYI | Low-rep fast lane: {len(fl)} current setups with 0-10 live trades; routes {rc}. Top 5: {top}. "
                 "Caveat SRCV1: evidence orders exposure only.")
    v = sp.get("configs", {}).get("d=0.20", {}).get("verdicts_current", {})
    lines.append(f"- FYI | Early decisions (SPRT, research/reps2/PREREG_SPRT.md; v1 NOT fit for decisions, bootstrap "
                 f"false-FAIL 10.4%): current setups {v}.")
    return "\n".join(lines) + "\n\nEducational only — not financial advice.\n"


def footrace_step(day: str) -> str:
    """Step 5 (owner FOOTRACE 2026-11-19): refresh docs/live/arena_reps.json, then the GY foot race plan for the next 3
    sessions + the FOOTRACE-EXIT / GY-LIFE archive watch lists -> docs/live/footrace.json (the Graveyard trade run reads
    it before the open; commit it with the nightly block). Never fatal: a missing plan means every Graveyard setup plays."""
    try:
        from mcf.report import arena_reps as AR
        from mcf.report import footrace as FR

        AR.main([])
        FR.main(["--asof", day])
        d = json.loads(FR.OUT.read_text())
        g = d["gy"]
        nxt = min(g["schedule"]) if g.get("schedule") else None
        e = g["estimate"].get(nxt) or {}
        return (f"- FYI | GY foot race (FOOTRACE): {len(g['leaders'])} leaders, {len(g['rotation'])} rotating; {nxt}: "
                f"{e.get('playing')} play, {e.get('benched')} benched, ~{e.get('est_slot_pct')}% of slots. Friday watch: "
                f"FOOTRACE-EXIT {len(d['exit_review'])}, GY-LIFE archive {len(d['archive_review'])}, "
                f"RETIRE-R3 {len(d.get('retire_review') or [])} (docs/live/footrace.json).")
    except Exception as e:   # the plan file stays as it was; past its last session the Graveyard plays every setup
        return f"- ALERT | GY foot race plan not refreshed ({type(e).__name__}: {e})."


def c20_step(day: str) -> str:
    """Step 6 (owner MCF Board 2026-12-01: PILEUP = C20, SOLO-SHADOW, TOP30 log): the leaderboard's C20 file, the Solo vs SPY
    card and the TOP30 missed-signal what-if log. Report only; never fatal (the files stay as they were)."""
    try:
        from mcf.report import c20 as C20

        d = C20.main(["--day", day])
        return f"- FYI | C20 board (PILEUP): {len(d['setups'])} setups; Solo vs SPY + Missed (what-if) refreshed (docs/live)."
    except Exception as e:
        return f"- ALERT | C20 board / Solo vs SPY / Missed (what-if) not refreshed ({type(e).__name__}: {e})."


def ledger_step(day: str) -> str:
    """Step 7 (owner ACCEL-LEDGER 2026-12-24, "yes, record only"): after the foot race, write the dated, append-only,
    hash-locked prediction-ledger rows for the session (research/accel/ledger/rows/<day>.jsonl; NIGHTLY.md there).
    Evidence only: it never benches, kills, ranks or gates a setup (rule 26). Separate process; never fatal."""
    try:
        r = subprocess.run([sys.executable, str(ROOT / "research/accel/ledger/nightly.py"), "--day", day],
                           capture_output=True, text=True, timeout=900)
        d = json.loads(r.stdout) if r.returncode == 0 else {}
        if not d:
            return f"- ALERT | prediction ledger not written (exit {r.returncode}: {r.stderr.strip()[-200:]})."
        mb = d.get("matured_block")
        tail = (f" Block from {mb['anchor']} matured ({len(mb['sessions'])} sessions): score it and tell the owner "
                f"(research/accel/ledger/NIGHTLY.md)." if mb else "")
        return (f"- FYI | Prediction ledger (ACCEL-LEDGER, record only): {d.get('rows')} rows, {d.get('status')}, "
                f"file sha256 {str(d.get('file_sha256'))[:12]}.{tail}")
    except Exception as e:
        return f"- ALERT | prediction ledger not written ({type(e).__name__}: {e})."


def fastval_step(day: str) -> str:
    """Step 8 (owner FASTVAL-1222 2026-12-24, "archive + score"): pack the session's live inputs into one checked capsule
    (research/fastval/archive/capsule-<day>.tar.xz + <day>.json) and run the fast check of generator setups (dead /
    duplicate flags, weight 0: never benches, kills or gates anything, rule 26). Separate processes; never fatal."""
    fv = ROOT / "research/fastval"
    try:
        r = subprocess.run([sys.executable, str(fv / "capsule_nightly.py"), "build", "--day", day, "--out", str(fv / "archive")],
                           capture_output=True, text=True, timeout=1800, cwd=ROOT)
        d = json.loads(r.stdout) if r.stdout.strip().startswith("{") else {}
        if r.returncode or not d:
            return f"- ALERT | session-input capsule not built (exit {r.returncode}: {r.stderr.strip()[-200:]})."
        f = subprocess.run([sys.executable, str(fv / "fastcheck.py"), "--archive", str(fv / "archive"), "--out", str(fv / "fastcheck"),
                            "--day", day], capture_output=True, text=True, timeout=900, cwd=ROOT)
        fl = json.loads(f.stdout[:f.stdout.index("\n}") + 2]) if f.returncode == 0 and "\n}" in f.stdout else {}
        miss = f" missing {d['missing']}" if d.get("missing") else ""
        part = f" partial {d['partial']}" if d.get("partial") else ""
        chk = (f"; fast check: {fl.get('gen_setups')} generator setups, flags {fl.get('flags')} (weight 0, FYI)" if fl
               else f"; fast check not run (exit {f.returncode})")
        return f"- FYI | Session-input capsule {day}: {d.get('capsule_mb')} MB, {d.get('files')} files, verify ok{miss}{part}{chk}."
    except Exception as e:
        return f"- ALERT | session-input capsule / fast check not run ({type(e).__name__}: {e})."


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--day")
    p.add_argument("--replay", action="store_true", help="also run the replay re-score (~1 h)")
    p.add_argument("--runs", default=str(ROOT / "data" / "replay" / "runs" / "reps2"))
    a = p.parse_args(argv)
    sh = shadow_step(HERE / "shadow")
    day = a.day or sh["days_scored"][-1]
    rq = roll = None
    if a.replay:
        rq = replay_step(day, HERE / "replay_quotes", Path(a.runs) / day)
        roll = rolling(HERE / "replay_quotes")
    import fastlane
    import sprt
    fl = fastlane.build()
    fastlane.write(fl, HERE / "fastlane", day)
    sp = sprt.main(["--verdicts-only"])
    txt = block(day, sh, rq, roll, fl, sp)
    txt = txt.replace("\n\nEducational only", "\n" + footrace_step(day) + "\n" + c20_step(day) + "\n" + ledger_step(day) + "\n" + fastval_step(day) + "\n\nEducational only", 1)
    nd = HERE / "nightly"
    nd.mkdir(exist_ok=True)
    (nd / f"{day}.md").write_text(txt)
    with open(nd / "history.jsonl", "a") as f:
        f.write(json.dumps({"day": day, "shadow": sh.get("overall"), "replay": rq, "rolling": roll,
                            "fastlane": len(fl), "sprt": sp.get("configs", {}).get("d=0.20", {}).get("verdicts_current")},
                           default=str) + "\n")
    print(txt)


if __name__ == "__main__":
    main()
