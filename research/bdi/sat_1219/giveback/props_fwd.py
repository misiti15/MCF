"""BD&I sat 1219 give-back: P1a TRAIL-LATCH FORWARD check (PLAN.md, pre-registered b6c59555be), copied from research/bdi/1205/giveback/props.py
with only the window / seed / account paths changed, + corrected what-if of the -2R stop / burst brake / lot cap this week.
Usage: MCF_CODE=<code checkout> python props_fwd.py <dir with <branch>.db>       Educational only - not financial advice."""
import sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd

S = Path(sys.argv[1]); OUT = Path(__file__).resolve().parent
import os; sys.path.insert(0, os.environ["MCF_CODE"])
from mcf.costs import with_cost_r  # noqa: E402
from mcf.report.c3score import whatif_corrected  # noqa: E402
AC = {"mcf-data": "Testing H", "mcf-data-testing": "Testing G", "mcf-data-testing2": "Testing A", "mcf-data-explore1": "Testing B", "mcf-data-livelab": "Testing C",
      "mcf-data-testingd": "Testing D", "mcf-data-testinge": "Testing E", "mcf-data-testingf": "Testing F", "mcf-data-gen": "Setup Generator"}
LO, HI, MID = "2026-12-07", "2026-12-18", "2026-12-14"
WEEK = ["2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18"]
CFG = {"P1a": (3.0, lambda pk: 2.0)}
rng = np.random.default_rng(20261219)

T, Wh = [], []
for a, nm in AC.items():
    c = sqlite3.connect(S / f"{a}.db")
    J = pd.read_sql("select * from trades where run_id=1 and exit is not null", c)
    J["nt"] = pd.to_datetime(J.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
    J["xt"] = pd.to_datetime(J.exit_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
    J["day"] = J.nt.dt.strftime("%Y-%m-%d")
    J = J[(J.day >= LO) & (J.day <= HI)].copy(); J["date"] = J.day
    J = with_cost_r(J); J["R"] = J.r_multiple.astype(float); J["acct"] = nm
    T.append(J[["acct", "strategy", "symbol", "day", "nt", "xt", "R"]])
    W = pd.read_sql("select * from trades where run_id=2", c)
    W = W[W.date.isin(WEEK)].copy(); W["acct"] = nm
    Wh.append(W)
T = pd.concat(T, ignore_index=True).dropna(subset=["R"])
Wh = pd.concat(Wh, ignore_index=True)

lines = [f"P1 TRAIL-LATCH on live journals {LO}..{HI} (run 1, LR8 basis, 9 accounts, no Graveyard); {len(T)} trades, "
         f"{T.strategy.nunique()} setups, {T.day.nunique()} sessions"]
res = {}
for cid, (P, Dfn) in CFG.items():
    rem = []  # (acct, strategy, day, removed R, n removed, rand percentile inputs)
    for (ac, st, d), g in T.groupby(["acct", "strategy", "day"]):
        g = g.sort_values("nt")
        closed = g.sort_values("xt")
        cum, pk, trig = 0.0, 0.0, None
        for _, r in closed.iterrows():
            cum += r.R; pk = max(pk, cum)
            if pk >= P and cum <= pk - Dfn(pk):
                trig = r.xt; break
        if trig is None:
            continue
        x = g[g.nt > trig]
        if not len(x):
            continue
        k = len(x); pool = g.R.to_numpy()[1:] if len(g) > 1 else g.R.to_numpy()
        rnd = np.array([-rng.choice(pool, size=min(k, len(pool)), replace=False).sum() for _ in range(500)])
        rem.append(dict(acct=ac, strategy=st, day=d, n=k, n_day=len(g), delta=-x.R.sum(), rnd_mean=rnd.mean(),
                        pct=(rnd < -x.R.sum()).mean()))
    Rm = pd.DataFrame(rem)
    res[cid] = Rm
    if not len(Rm):
        lines.append(f"\n{cid}: never fired"); continue
    by_set = Rm.groupby(["acct", "strategy"]).delta.sum()
    h1 = Rm[Rm.day < MID].delta.sum(); h2 = Rm[Rm.day >= MID].delta.sum()
    dd = Rm.groupby("day").delta.sum()
    wob = dd.sum() - dd.max()
    # pooled random comparison: sum of random-mean deltas vs actual
    lines += [f"\n{cid} (peak >= {P}R, fall {'2R' if cid == 'P1a' else 'half the peak'}): fired on {len(Rm)} setup-days, "
              f"removed {Rm.n.sum()} lots = {Rm.n.sum() / len(T):.1%} of all lots",
              f"  effect total {Rm.delta.sum():+.1f}R | half 1 (12-07..12-11) {h1:+.1f} | half 2 (12-14..12-18) {h2:+.1f} | w/o best day {wob:+.1f} "
              f"(best day {dd.idxmax()} {dd.max():+.1f})",
              f"  vs random same-day removal of the same count: random mean {Rm.rnd_mean.sum():+.1f}R; median setup-day percentile {Rm.pct.median():.2f}",
              f"  setups better {int((by_set > 0).sum())} ({by_set[by_set > 0].sum():+.1f}R) / worse {int((by_set < 0).sum())} "
              f"({by_set[by_set < 0].sum():+.1f}R, worst {by_set.min():+.1f}R {by_set.idxmin()[1][:50]})",
              f"  this week only (12-14..12-18): {Rm[Rm.day >= '2026-12-14'].delta.sum():+.1f}R on {int((Rm.day >= '2026-12-14').sum())} setup-days",
              "  by account: " + ", ".join(f"{k} {v:+.1f}" for k, v in Rm.groupby('acct').delta.sum().round(1).items())]
    Rm.to_csv(OUT / f"{cid}_fwd_setup_days.csv", index=False)
    by_set.round(2).to_csv(OUT / f"{cid}_fwd_by_setup.csv")

# existing rules this week: corrected what-if of blocked signals
Wh["why"] = Wh.meta.fillna("").str.extract(r"why=([^;]*)")[0].fillna("")
Wh["rule"] = np.select([Wh.why.str.contains("daily loss limit \\(open\\)"), Wh.why.str.contains("daily loss limit"), Wh.why.str.contains("twin"),
                        Wh.why.str.contains("burst brake"), Wh.why.str.contains("lot cap")], ["latch -2R open", "latch -2R closed", "twin cap", "burst brake", "lot cap"], "")
lines.append("\nExisting rules, week 12-14..12-18, corrected what-if of the signals they blocked "
             "(unfillable dropped, first per name-day, spread + 0.05R haircut; positive = the rule cost R, negative = it saved R):")
WR = []
for (ac, rule), g in Wh[Wh.rule != ""].groupby(["acct", "rule"]):
    w = whatif_corrected(g)
    lines.append(f"  {ac:16s} {rule:15s} raw {w['raw_n']:4d} sig {w['raw_r']:+7.1f}R -> corrected {w['n']:4d} {w['r']:+7.1f}R")
    WR.append(dict(acct=ac, rule=rule, raw_n=w['raw_n'], raw_r=w['raw_r'], n=w['n'], r=w['r']))
tw = Wh[Wh.rule == "twin cap"]
lines.append(f"  twin cap rows this week: {len(tw)}")
lines.append("\nEducational only - not financial advice.")
pd.DataFrame(WR).to_csv(OUT / "rules_whatif.csv", index=False)
open(OUT / "props_fwd_out.txt", "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
