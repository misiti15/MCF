"""BDI sat 0102: C3-SCORE line per account (mcf.report.c3score scorecard / line; median day over 10 sessions, green % and
worst day over 20, all to 2026-12-31) with the WEEK part restricted to the 4 sessions 12-28..12-31, plus pooled groups,
side split and the week's biggest setup results. Live journals run 1, LR8 cost basis (with_cost_r); account R = journal
$ after costs / (risk_per_trade_pct x 100k) as c3score.day_table does (0.125% A-H + Gen, 0.25% Graveyard; display only).
Usage: MCF_CODE=<code checkout> python scoreline.py <dir with <branch>.db>. Educational only - not financial advice."""
import os, sqlite3, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, os.environ["MCF_CODE"])
from mcf.costs import with_cost_r  # noqa: E402
from mcf.report import c3score as C  # noqa: E402
from mcf.analytics.robust import day_t  # noqa: E402
S = Path(sys.argv[1]); HERE = Path(__file__).resolve().parent
DAYS = ["2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31"]
AC = [("Testing H", "mcf-data", .125), ("Testing G", "mcf-data-testing", .125), ("Testing A", "mcf-data-testing2", .125), ("Testing B", "mcf-data-explore1", .125),
      ("Testing C", "mcf-data-livelab", .125), ("Testing D", "mcf-data-testingd", .125), ("Testing E", "mcf-data-testinge", .125), ("Testing F", "mcf-data-testingf", .125),
      ("Setup Generator", "mcf-data-gen", .125), ("Graveyard", "mcf-data-graveyard", .25)]
out = []; allw = []
for nm, br, rp in AC:
    J = pd.read_sql("select * from trades where run_id=1 and exit is not null and date>='2026-11-13'", sqlite3.connect(S / f"{br}.db"))
    J["nt"] = pd.to_datetime(J.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York"); J["date"] = J.nt.dt.strftime("%Y-%m-%d")
    J = with_cost_r(J); J["R"] = J.r_multiple.astype(float)
    g = J.groupby("date"); d = pd.DataFrame({"trades": g.size(), "dash_r": g.R.sum(), "usd": g.pnl_adj.sum()}); d["acct_r"] = d.usd / (100_000 * rp / 100); d = d.sort_index()
    sc = C.scorecard(d, "2026-12-31"); w = d[d.index.isin(DAYS)]
    sc["week"] = C.week_wo_best(w.dash_r); sc["dash_r_week"] = round(float(w.dash_r.sum()), 2); sc["acct_r_week"] = round(float(w.acct_r.sum()), 2)
    out.append(C.line(sc, nm).replace(" " + C.DISCLAIMER, ""))
    x = J[J.date.isin(DAYS)].assign(acct=nm); allw.append(x[["acct", "date", "strategy", "side", "R", "symbol"]])
W = pd.concat(allw, ignore_index=True)


def st(x):
    d = x.groupby("date").R.agg(["sum", "count", "mean"]).sort_values("sum", ascending=False); n = len(x); tot = x.R.sum()
    wob = (tot - d["sum"].iloc[0]) / max(1, n - d["count"].iloc[0]) if len(d) > 1 else np.nan
    wo2 = (tot - d["sum"].iloc[:2].sum()) / max(1, n - d["count"].iloc[:2].sum()) if len(d) > 2 else np.nan
    return (f"{tot:+.1f}R on {n} trades (avg {tot / n:+.3f}, w/o best day {wob:+.3f}, w/o top 2 {wo2:+.3f}, best-day share "
            f"{'n/a (total <= 0)' if tot <= 0 else format(d['sum'].iloc[0] / tot, '.0%')}, day t {day_t(d['mean']):+.2f}, green days {(d['sum'] > 0).sum()}/{len(d)}; "
            f"by day {' / '.join(f'{v:+.1f}' for v in x.groupby('date').R.sum())})")


AH = W[W.acct.str.startswith("Testing")]; ALL = W[W.acct != "Graveyard"]
out += ["", "POOLED (week 12-28..12-31, Live, LR8):", "A-H: " + st(AH), "Testing (all) = A-H + Setup Generator: " + st(ALL), "Graveyard: " + st(W[W.acct == "Graveyard"]),
        "A-H + Gen shorts: " + st(ALL[ALL.side < 0]), "A-H + Gen longs: " + st(ALL[ALL.side > 0])]
fam = ALL.strategy.str.contains("gapdn|gap-slope|RW3|RW5|RW7", regex=True)
out += ["gap-down short-fade family (RW3 / RW5 / RW7 / L3 gap-slope / gapdn ids): " + st(ALL[fam]), "everything else: " + st(ALL[~fam])]
ps = ALL.groupby(["acct", "strategy"]).agg(n=("R", "size"), R=("R", "sum"), days=("date", "nunique")).reset_index().sort_values("R")
out += ["", "worst 10 setups of the week:"] + [f"  {r.acct} | {r.strategy[:70]} | {r.n} trades / {r.days} d | {r.R:+.1f}R" for r in ps.head(10).itertuples()]
out += ["best 8 setups of the week:"] + [f"  {r.acct} | {r.strategy[:70]} | {r.n} trades / {r.days} d | {r.R:+.1f}R" for r in ps.tail(8).iloc[::-1].itertuples()]
h = ps[ps.acct == "Testing H"]
out += ["Testing H setups:"] + [f"  {r.strategy[:70]} | {r.n} / {r.days} d | {r.R:+.1f}R" for r in h.itertuples()]
out.append("\nEducational only - not financial advice.")
(HERE / "out" / "scoreline_out.txt").write_text("\n".join(out) + "\n"); print("\n".join(out))
