"""BD&I 1205 give-back: P1 TRAIL-LATCH test (PLAN.md, pre-registered) + corrected what-if of the -2R stop / twin cap this week.
Usage: python props.py <journals dir with <acct>/journal.db>       Educational only - not financial advice."""
import sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd

S = Path(sys.argv[1]); OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from mcf.costs import with_cost_r  # noqa: E402
from mcf.report.c3score import whatif_corrected  # noqa: E402
AC = {"primary": "Testing H", "testing": "Testing G", "testing2": "Testing A", "explore1": "Testing B", "livelab": "Testing C",
      "testingd": "Testing D", "testinge": "Testing E", "testingf": "Testing F", "gen": "Setup Generator"}
LO, HI, MID = "2026-11-12", "2026-12-04", "2026-11-25"
WEEK = ["2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04"]
CFG = {"P1a": (3.0, lambda pk: 2.0), "P1b": (2.0, lambda pk: 0.5 * pk)}
rng = np.random.default_rng(20261205)

T, Wh = [], []
for a, nm in AC.items():
    c = sqlite3.connect(S / a / "journal.db")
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
              f"  effect total {Rm.delta.sum():+.1f}R | half 1 (to 11-24) {h1:+.1f} | half 2 (11-25..12-04) {h2:+.1f} | w/o best day {wob:+.1f} "
              f"(best day {dd.idxmax()} {dd.max():+.1f})",
              f"  vs random same-day removal of the same count: random mean {Rm.rnd_mean.sum():+.1f}R; median setup-day percentile {Rm.pct.median():.2f}",
              f"  setups better {int((by_set > 0).sum())} ({by_set[by_set > 0].sum():+.1f}R) / worse {int((by_set < 0).sum())} "
              f"({by_set[by_set < 0].sum():+.1f}R, worst {by_set.min():+.1f}R {by_set.idxmin()[1][:50]})",
              f"  this week only (11-30..12-04): {Rm[Rm.day >= '2026-11-30'].delta.sum():+.1f}R on {int((Rm.day >= '2026-11-30').sum())} setup-days",
              "  by account: " + ", ".join(f"{k} {v:+.1f}" for k, v in Rm.groupby('acct').delta.sum().round(1).items())]
    Rm.to_csv(OUT / f"{cid}_setup_days.csv", index=False)
    by_set.round(2).to_csv(OUT / f"{cid}_by_setup.csv")

# existing rules this week: corrected what-if of blocked signals
Wh["why"] = Wh.meta.fillna("").str.extract(r"why=([^;]*)")[0].fillna("")
Wh["rule"] = np.select([Wh.why.str.contains("daily loss limit"), Wh.why.str.contains("twin")], ["latch -2R", "twin cap"], "")
lines.append("\nExisting rules, week 11-30..12-04, corrected what-if of the signals they blocked "
             "(unfillable dropped, first per name-day, spread + 0.05R haircut; positive = the rule cost R, negative = it saved R):")
for (ac, rule), g in Wh[Wh.rule != ""].groupby(["acct", "rule"]):
    w = whatif_corrected(g)
    pre = whatif_corrected(g[g.date < "2026-12-03"]); post = whatif_corrected(g[g.date >= "2026-12-03"])
    lines.append(f"  {ac:16s} {rule:10s} raw {w['raw_n']:4d} sig {w['raw_r']:+7.1f}R -> corrected {w['n']:4d} {w['r']:+7.1f}R "
                 f"(closed-only latch 11-30..12-02 {pre['r']:+.1f}R; closed+open 12-03..12-04 {post['r']:+.1f}R)")
tw = Wh[Wh.rule == "twin cap"]
lines.append(f"  twin cap rows this week: {len(tw)}")
lines.append("\nEducational only - not financial advice.")
open(OUT / "props_out.txt", "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
