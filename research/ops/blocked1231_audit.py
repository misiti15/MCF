"""Blocked-signal audit, Thursday 2026-12-31: sessions 2026-12-28 (Mon), 12-29 (Tue), 12-30 (Wed) and 12-31 (Thu), all full
days, in all ten intraday accounts (display names). The Monday 12-28 audit did not run, so this one covers four sessions.
= blocked1224_audit.py with the dates set and HALF empty; nothing else changed. Run one account at a time (argv[2]) with
MCF_CODE = an export of the code branch (mcf/ + research/**/*.py; the *_symbols.json sidecars were left out of the export, so
the 5 FileNotFoundError load failures in the results JSON are export artifacts: the files are on the code branch).

Was: blocked1224_audit.py, Thursday 2026-12-24: sessions 2026-12-22 (Tue), 12-23 (Wed) and 12-24 (Thu, HALF DAY: close 13:00,
flatten 12:55, decision minutes 09:30-12:50 = 41) in all ten intraday accounts (display names).
= blocked1221_audit.py with the dates set, 12-24 in HALF, strategy modules imported from the code branch when MCF_CODE is set
(the research branch's code is stale since 12-16, so its load failures were worktree artifacts) and, per account-session, the
post-decision cycle (minutes from each decision poll to the next poll; OPS-POLL-GY1221) and every gap > 3 min with its time.

Was: blocked1221_audit.py, sessions 2026-12-18 (Fri) and 12-21 (Mon) in all ten intraday accounts
(display names). = blocked1217_audit.py with the dates set; nothing else changed.
Was: blocked1217_audit.py, sessions 2026-12-15 (Tue), 12-16 (Wed) and 12-17 (Thu) in all ten intraday
accounts (display names). = blocked1214_audit.py with the dates set and the hand-over window widened to 14:00-15:40
(12-17 hand-over ~15:23); nothing else changed.

Was: blocked1214_audit.py, sessions 2026-12-11 (Fri) and 12-14 (Mon) (= blocked1210_audit.py with the dates set).

Was: blocked1210_audit.py, sessions 2026-12-08, 12-09 and 12-10 (= blocked1207_audit.py with the dates set).

Was: blocked1207_audit.py, sessions 2026-12-04 and 12-07 (= blocked1203_audit.py with the dates set).
Was: blocked1203_audit.py, sessions 2026-12-01, 12-02 and 12-03 in all ten intraday accounts (display names).
= blocked1130_audit.py with the dates set, the accounts under their display names, one account per run (argv[2]; results
merged into the JSON so each journal can be deleted before the next) and the new intended halts: "scaled loss limit"
(2.5R x setups backstop) and "shock-v failsafe" (SHOCK-V); the per-setup stop counting open R (HALT-SCALE-1202) is intended.

Was: blocked1130_audit.py, sessions 2026-11-27 (half day) and 11-30.
= blocked1130_audit.py with the dates set, a per-day decision-minute set (half day: 09:30-12:50 = 41 minutes, full
day 09:30-15:50 = 77) and the hand-over window widened to 14:00-14:50 (hand-over now ~14:15). The `life` table (strategy, n, last = count / max(day) of run_id=1 signals) is
built on the scratch copy of each journal before the run (journals not trimmed this time).
The "burst brake" skip is intended; "position mismatch" (LR5) is unintended. New kinds: broker reject "asset not
tradable" (was folded into the bracket rejects) and the U9-TGT "stop passed at quote" variant.
New here: "broker error: connection dropped" (was folded into the bracket rejects).
blocked1119_audit.py added the account halt ("halted" / "daily loss limit", intended), the U9-TGT quote
guard ("target passed at quote", "price already through stop/target": timing, counted with the bracket rejects as
unintended) and run 3 (shadow) left out.

    python research/ops/blocked1231_audit.py <scratch> [<account display name>]
      <scratch>/j/<branch>/journal.db            git show origin/<branch>:journal.db
      <scratch>/polls/<branch>/<day>/*.jsonl.gz  git show origin/<branch>:polls/<day>/...

Reads only. Writes research/ops/blocked1231_results.json and prints the tables of research/ops/blocked_audit.md.
See blocked1105_audit.py for the definitions (coverage, never fired, skips priced with run 2).
Educational only - not financial advice."""
from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
import os                                                  # noqa: E402
sys.path.insert(0, os.environ.get("MCF_CODE") or str(ROOT))
from mcf.execution.runner import read_poll_log            # noqa: E402
from mcf.strategies import setups as SU                   # noqa: E402

S = Path(sys.argv[1])
DAYS = ["2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31"]
HALF: set = set()
ACCTS = {"Testing H": "mcf-data", "Testing G": "mcf-data-testing", "Testing A": "mcf-data-testing2",
         "Graveyard": "mcf-data-graveyard", "Gen": "mcf-data-gen", "Testing B": "mcf-data-explore1",
         "Testing C": "mcf-data-livelab", "Testing D": "mcf-data-testingd", "Testing E": "mcf-data-testinge",
         "Testing F": "mcf-data-testingf"}
QUEUE = ("twin held", "lot cap", "opposite side held", "already in symbol", "max positions for this setup")
DEC_FULL = set(range(0, 381, 5))
DEC_HALF = set(range(0, 201, 5))      # half day: last decision 12:50, flatten before the 13:00 close
PH = ",".join("?" * len(DAYS))


def kind(reason: str, status: str) -> str:
    r = reason or ""
    if status == "rejected":
        if "insufficient" in r:
            return "broker reject: buying power"
        if "Connection aborted" in r or "RemoteDisconnected" in r:   # dropped broker connection on submit (11-30 GY RDW)
            return "broker error: connection dropped"
        if "not tradable" in r:                        # asset halted / made non-tradable after the morning universe build
            return "broker reject: asset not tradable"
        return "broker reject: bracket leg past base price"
    if r.startswith("crosscheck"):
        return "crosscheck"
    if r.startswith("missed: triggered"):
        return "missed: triggered"
    if r.startswith("no quote") or r.startswith("no two-sided"):
        return "no quote"
    if r.startswith("spread"):
        return "spread filter" if "bps" in r else "spread vs stop"
    if r.startswith("cost filter"):
        return "cost filter (Testing, max_stop_cost_r)"
    if r.startswith(("target passed at quote", "stop passed at quote", "price already through")):
        return "quote past target/stop (U9-TGT)"
    if r == "scaled loss limit":
        return "account halt (2.5R x setups backstop)"
    if r == "shock-v failsafe":
        return "account halt (SHOCK-V)"
    if r in ("halted", "daily loss limit"):
        return "account halt (daily account stop)"
    if r.startswith("size <"):
        return "size < 1 share after liquidity cap"
    return r


def unintended(k: str) -> bool:
    return k.startswith(("broker reject", "broker error")) or k in ("crosscheck", "missed: triggered", "no quote", "position mismatch",
                                                   "quote past target/stop (U9-TGT)")


def net(w: pd.DataFrame) -> pd.Series:
    R = (w.entry - w.stop).abs()
    cps = (0.01 + w.entry * 1e-4) + np.where(w.exit_reason == "target", 0.0, 0.01 + w.exit * 1e-4) \
        + np.where(w.exit_reason == "stop", 0.02, 0.0)
    return w.r_multiple - np.where(R > 0, cps / R, 0.0)


EXPECTED = json.loads((ROOT / "research/generator/expected_live.json").read_text()).get("setups", {})


def p_zero(name: str, s: dict, k: int) -> float | None:
    """Chance of 0 signals in k sessions from the setup's own screen: the share of zero-signal days in its last 60 screen
    sessions (research/generator/expected_live.json counts60) when there is one, else 1 - days-with-a-signal / screen
    sessions (screen.all: n / per_day sessions). Generated setups only; None when the setup has no screen record.
    Ignores the earnings blackout and the live-universe difference, so it is a rough guide, not a test."""
    c = EXPECTED.get(name, {}).get("counts60")
    if c:
        z = sum(1 for x in c if x == 0) / len(c)
    else:
        sc = ((s or {}).get("gen") or {}).get("screen") or {}
        a, pdy = sc.get("all") or {}, sc.get("per_day")
        if not a.get("n") or not pdy:
            return None
        z = 1 - a["days"] / (a["n"] / pdy)
    return round(z ** k, 3)


def hhmm(exp: int) -> str:
    m = 30 + exp - 1          # exp = minutes 09:30..lm, so the decided minute lm = 09:30 + exp - 1
    return f"{9 + m // 60:02d}:{m % 60:02d}"


def nxt(hm: str) -> str:
    """The minute of the poll that decides latest-completed minute hm (signal ts carries the poll time)."""
    h, m = map(int, hm.split(":"))
    m += 1
    return f"{h + m // 60:02d}:{m % 60:02d}"


OUT = ROOT / "research/ops/blocked1231_results.json"
ONLY = sys.argv[2] if len(sys.argv) > 2 else None
res: dict = json.loads(OUT.read_text()) if ONLY and OUT.exists() else \
    {"days": DAYS, "coverage": {}, "never_fired": {}, "skips": {}, "queue": {}, "errors": {}, "unbooked": {}}
RUN = [a for a in ACCTS if ONLY in (None, a)]
for acct, br in [(a, ACCTS[a]) for a in RUN]:
    # ---- 1) coverage under GX1
    cov = {}
    for d in DAYS:
        DEC = DEC_HALF if d in HALF else DEC_FULL
        recs = read_poll_log(str(S / "polls" / br), d)
        if not recs:
            cov[d] = None
            continue
        t = pd.to_datetime([f"{d} {r['t']}" for r in recs])
        g = np.diff(t.values).astype("timedelta64[s]").astype(float) / 60
        exps = {r["exp"] for r in recs}
        miss = sorted(DEC - exps)
        dp = [r for r in recs if r["exp"] % 5 == 0 and 20 <= r["exp"] <= (200 if d in HALF else 330)]     # lab windows 09:50-15:00
        fresh = sum(r["fresh"] for r in dp) / max(1, sum(r["got"] for r in dp))
        i = int(g.argmax()) if len(g) else 0
        hw = [(recs[j]["t"], recs[j + 1]["t"], g[j]) for j in range(len(g)) if "14:00" <= recs[j]["t"][:5] <= "15:40"]
        h = max(hw, key=lambda z: z[2]) if hw else None
        cov[d] = dict(polls=len(recs), first=recs[0]["t"], last=recs[-1]["t"],
                      max_gap_min=round(float(g.max()), 1) if len(g) else None, max_gap_at=recs[i]["t"],
                      gaps_over_3=int((g > 3).sum()), stale_polls=sum(1 for r in recs if r.get("stale")),
                      decision_polled=len(DEC) - len(miss), decision_total=len(DEC),
                      decision_missed=[hhmm(m) for m in miss],
                      symbol_minutes_missed=int(len(miss) * np.median([r["got"] for r in recs])),
                      handover=f"{h[0]} -> {h[1]} ({h[2]:.1f} min)" if h else None,
                      fresh_at_decision_pct=round(100 * fresh, 1),
                      coverage_pct=round(100 * (len(DEC) - len(miss)) / len(DEC), 1))
        # bucket coverage (new 12-24): GX1 decides the latest COMPLETED 5-minute bucket, so a bucket whose exact decision
        # minute no poll saw is still evaluated (late) by any later poll inside the same 5 minutes; it is lost only when
        # no poll has exp in [k, k+4]. `decision_missed` above (exact minute, the measure of every earlier audit) counts
        # late-but-evaluated buckets as missed too.
        lost = sorted(k for k in DEC if not any(k <= e <= k + 4 for e in exps))
        late = sorted(set(miss) - set(lost))
        first_after = {k: min((r["t"] for r in recs if k <= r["exp"] <= k + 4), default=None) for k in late}
        cov[d].update(bucket_lost=[hhmm(k) for k in lost], bucket_late={hhmm(k): first_after[k] for k in late},
                      bucket_coverage_pct=round(100 * (len(DEC) - len(lost)) / len(DEC), 1))
        # post-decision cycle: minutes from a decision poll (first poll of a 5-min bucket) to the next poll (OPS-POLL-GY1221)
        pdg = [g[j] for j in range(len(g)) if recs[j]["exp"] % 5 == 0 and (j == 0 or recs[j - 1]["exp"] != recs[j]["exp"])]
        cov[d].update(post_dec_median=round(float(np.median(pdg)), 2) if pdg else None,
                      post_dec_p90=round(float(np.percentile(pdg, 90)), 2) if pdg else None,
                      post_dec_over_4_5=int(sum(1 for x in pdg if x > 4.5)), post_dec_n=len(pdg),
                      gaps=[(recs[j]["t"], round(float(g[j]), 1)) for j in range(len(g)) if g[j] > 3])
    res["coverage"][acct] = cov

    # ---- 2) never fired
    c = sqlite3.connect(S / "j" / br / "journal.db")
    sig = pd.read_sql(f"select day, ts, symbol, strategy, side, status, reason, info from signals where run_id=1 and day in ({PH})",
                      c, params=DAYS)
    life = pd.read_sql("select strategy, n, last from life", c) \
        .set_index("strategy")
    fired = sig.groupby("strategy").size().to_dict()
    enabled: dict[str, dict] = {}
    last_fz = None
    for d in DAYS:
        try:
            fz = json.loads(subprocess.run(["git", "-C", str(ROOT), "show", f"origin/{br}:setups/{d}.json"],
                                           capture_output=True, text=True, check=True).stdout)
        except Exception:
            continue
        last_fz = fz
        for name, s in fz.get("strategies", {}).items():
            if isinstance(s, dict) and s.get("enabled", True) is not False:
                e = enabled.setdefault(name, {"days": [], "type": s.get("type", "rule"), "min_adv": s.get("min_adv"),
                                              "window": s.get("window"), "context": s.get("context"),
                                              "module": s.get("module")})
                e["days"].append(d)
    nf = {n: e for n, e in enabled.items() if fired.get(n, 0) == 0}
    # every freeze file of the live record (sessions 10-12 .. the last audit day) for the lifetime session count
    ls = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "--name-only", f"origin/{br}", "setups/"],
                        capture_output=True, text=True).stdout.split()
    hist = {}
    for f in ls:
        d = Path(f).stem
        if "2026-10-12" <= d <= DAYS[-1] and nf:
            hist[d] = json.loads(subprocess.run(["git", "-C", str(ROOT), "show", f"origin/{br}:{f}"], capture_output=True,
                                                text=True).stdout or "{}").get("strategies", {})
    for n, e in nf.items():
        e["module_exists"] = (Path(os.environ.get("MCF_CODE") or ROOT) / e["module"]).exists() if e.get("module") else None
        e["lifetime_signals"] = int(life.n.get(n, 0))
        e["last_signal_day"] = life["last"].get(n)
        e["p_zero"] = p_zero(n, (last_fz or {}).get("strategies", {}).get(n, {}), len(e["days"]))
        e["sessions_enabled"] = sum(1 for fz in hist.values() if (fz.get(n) or {}).get("enabled", False) is not False and n in fz)
        e["p_zero_life"] = p_zero(n, (last_fz or {}).get("strategies", {}).get(n, {}), e["sessions_enabled"])
    load_fail = []
    if last_fz:
        try:
            SU.build_strategies({"strategies": last_fz.get("strategies", {}), "exits": last_fz.get("exits", {}),
                                 "universe": last_fz.get("universe", {})})
            load_fail = list(SU.LOAD_FAILURES)
        except Exception as ex:                       # report, do not hide
            load_fail = [("<build>", f"{type(ex).__name__}: {ex}")]
    res["never_fired"][acct] = {"enabled": len(enabled), "fired": len(enabled) - len(nf), "never": nf,
                                "load_failures": load_fail}

    # ---- 3)-5) skips priced with the what-if run
    w = pd.read_sql("select symbol, strategy, side, date, signal_time, entry, stop, exit, exit_reason, r_multiple, pnl, meta "
                    f"from trades where run_id=2 and date in ({PH})", c, params=DAYS)
    w["why"] = w.meta.fillna("").str.extract(r"why=(.*)$")[0].fillna("")
    w["st"] = w.meta.fillna("").str.extract(r"status=(\w+)")[0].fillna("")
    w["k"] = [kind(a, b) for a, b in zip(w.why, w.st)]
    w["net"] = net(w)
    live = pd.read_sql("select strategy, date, r_multiple, entry, stop, exit, exit_reason from trades where run_id=1 and "
                       f"date in ({PH})", c, params=DAYS)
    live["net"] = net(live) if len(live) else []
    sig["k"] = [kind(a, b) for a, b in zip(sig.reason, sig.status)]
    sk = sig[sig.status.isin(["skipped", "rejected"])]
    tab = {}
    for k, s in sk.groupby("k"):
        x = w[w.k == k]
        tab[k] = dict(n=len(s), unintended=unintended(k), priced=len(x), gross=round(float(x.r_multiple.sum()), 2),
                      net=round(float(x.net.sum()), 2), avg_net=round(float(x.net.mean()), 3) if len(x) else None,
                      by_day=s.day.value_counts().sort_index().to_dict(),
                      top=s.strategy.value_counts().head(3).to_dict())
    res["skips"][acct] = dict(sorted(tab.items(), key=lambda kv: -kv[1]["n"]))
    q = sk[sk.reason.isin(QUEUE)].copy()
    q["held_by"] = q["info"].map(lambda v: json.loads(v or "{}").get("held_by") or [])
    # lost to ANOTHER setup only (a setup blocked by its own earlier lot is a stacking cap, not a place in line)
    q["other"] = [bool(h) and s not in (h if isinstance(h, list) else [h]) for h, s in zip(q.held_by, q.strategy)]
    qo = q[q.other.astype(bool)] if len(q) else q
    rows = []
    for st, s in qo.groupby("strategy"):
        x = w[(w.strategy == st) & w.why.isin(QUEUE)].merge(s[["symbol", "day"]].drop_duplicates(), left_on=["symbol", "date"],
                                                             right_on=["symbol", "day"])
        lv = live[live.strategy == st]
        rows.append(dict(setup=st, lost=len(s), priced=len(x), net=round(float(x.net.sum()), 2),
                         avg_net=round(float(x.net.mean()), 3) if len(x) else None,
                         live_n=len(lv), live_avg_net=round(float(lv.net.mean()), 3) if len(lv) else None,
                         to=pd.Series([y for h in s.held_by for y in (h if isinstance(h, list) else [h])]).value_counts().head(2).to_dict()))
    res["queue"][acct] = sorted(rows, key=lambda r: -r["lost"])
    res["errors"][acct] = sk[sk.k.map(unintended)][["day", "ts", "symbol", "strategy", "k", "reason"]].to_dict("records")
    res.setdefault("live", {})[acct] = dict(n=len(live), avg_net=round(float(live.net.mean()), 3) if len(live) else None)
    # submitted entries with no trade row yet (HK-RECON): orders still 'submitted'
    o = pd.read_sql("select created_at, symbol, strategy, side from orders where status='submitted'", c)
    res["unbooked"][acct] = o.to_dict("records")
    # expected signals in the missed decision minutes: the account's signals per decided minute that session
    sig["hm"] = sig.ts.astype(str).str[11:16]
    for d in DAYS:
        v = cov.get(d)
        if v and v["decision_missed"]:
            n = len(sig[sig.day == d])
            v["exp_signals_in_missed"] = round(n / max(1, v["decision_polled"]) * len(v["decision_missed"]), 1)
            v["signals_at_missed_minute_other_days"] = {m: int((sig[(sig.day != d)].hm == nxt(m)).sum()) for m in v["decision_missed"]}

OUT.write_text(json.dumps(res, indent=1, default=str) + "\n")
for acct in RUN:
    print(f"\n=== {acct}  live trades {res['live'][acct]}  unbooked {len(res['unbooked'][acct])}")
    for d, v in res["coverage"][acct].items():
        print("  cov", d, v and {k: v.get(k) for k in ("polls", "first", "max_gap_min", "max_gap_at", "decision_polled",
                                                    "decision_missed", "symbol_minutes_missed", "exp_signals_in_missed", "signals_at_missed_minute_other_days", "handover", "bucket_lost", "bucket_late", "post_dec_median", "post_dec_p90", "post_dec_over_4_5", "gaps", "last", "fresh_at_decision_pct", "stale_polls")})
    nf = res["never_fired"][acct]
    print(f"  enabled {nf['enabled']}, never fired {len(nf['never'])}, load failures {nf['load_failures']}")
    for n, e in nf["never"].items():
        print("    NF", n, e["type"], e["min_adv"], e["window"], e["context"], len(e["days"]), "d", "life", e["lifetime_signals"],
              e["last_signal_day"], "p0", e["p_zero"], "life_sess", e["sessions_enabled"], "p0life", e["p_zero_life"], "" if e.get("module_exists") in (True, None) else f"MISSING {e.get('module')}")
    for k, v in res["skips"][acct].items():
        print(f"  {'UNINT ' if v['unintended'] else '      '}{k:40s} n {v['n']:4d} priced {v['priced']:4d} gross {v['gross']:+7.2f} "
              f"net {v['net']:+7.2f} avg {v['avg_net']} {v['by_day']} {v['top']}")
    for r in res["queue"][acct][:8]:
        print("  Q", r)
print("\nEducational only - not financial advice.")
