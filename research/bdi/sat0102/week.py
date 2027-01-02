"""BD&I Saturday 0102: week scorecard + give-back review, sessions 2026-12-28..2026-12-31 (4 full sessions; 01-01 holiday), every account incl. the Graveyard (live paper journals,
run 1). Reporting only. Copied from research/bdi/sat_1226/week.py (from sat_1219/week.py (from 1212/week.py) (adapted from 1205) (itself from 1128/giveback.py) (same peak / attribution method).
- Trade R = R after costs on the LR8 basis (mcf.costs.with_cost_r; every row here is after 11-12, so = booked pnl_adj / risk).
- Day bucket = the ET date of entry_time (journals mix +00:00 / -05:00 offsets; parsed tz-aware -> America/New_York).
- Account R (UNIT1, display only) = Alpaca day P/L $ / (risk_per_trade_pct x 100k starting equity): 0.125% = $125 in A-H + Gen, 0.25% = $250 in the Graveyard.
- Dollars = Alpaca alpaca_day_pl from each branch's status.json history (no $ -> R conversion).
- Curve = per-poll mtm snapshots on each data branch (polls/<date>/*.jsonl.gz: rr realized + ur open, after costs).
- Week stats via mcf.report.c3score (day_table / week_wo_best) + mcf.analytics.robust day t where available.
Usage: MCF_CODE=<code checkout> python week.py <dir with <branch>.db + <branch>.status.json> <partial clone of the data branches>
Educational only - not financial advice."""
import gzip, json, sqlite3, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd

S = Path(sys.argv[1]); DR = sys.argv[2]; OUT = Path(__file__).resolve().parent / "out"; OUT.mkdir(exist_ok=True)
import os; sys.path.insert(0, os.environ.get("MCF_CODE", str(Path(__file__).resolve().parents[3])))
from mcf.costs import with_cost_r  # noqa: E402
DAYS = ["2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31"]
AC = {"primary": ("Testing H", "mcf-data"), "testing": ("Testing G", "mcf-data-testing"), "testing2": ("Testing A", "mcf-data-testing2"),
      "explore1": ("Testing B", "mcf-data-explore1"), "livelab": ("Testing C", "mcf-data-livelab"), "testingd": ("Testing D", "mcf-data-testingd"),
      "testinge": ("Testing E", "mcf-data-testinge"), "testingf": ("Testing F", "mcf-data-testingf"), "gen": ("Setup Generator", "mcf-data-gen"), "graveyard": ("Graveyard", "mcf-data-graveyard")}
RISK_USD = {a: 125.0 for a in AC}; RISK_USD["graveyard"] = 250.0
git = lambda *a: subprocess.run(["git", "-C", DR, *a], capture_output=True).stdout


def snaps(br, d):
    out = []
    for n in sorted(git("ls-tree", "-r", "--name-only", f"origin/{br}", f"polls/{d}/").decode().split()):
        try:
            txt = gzip.decompress(git("show", f"origin/{br}:{n}")).decode()
        except Exception:
            continue
        for line in txt.splitlines():
            try:
                j = json.loads(line)
            except Exception:
                continue
            m = j.get("mtm")
            if m and "rr" in m:
                out.append((j["t"], m["rr"] + m["ur"], m["pos"], m.get("rs", {})))
    return out


def stats(R, day):
    d = R.groupby(day).sum()
    n = len(R); tot = R.sum()
    best = d.idxmax() if len(d) else None
    wob = (tot - d.max()) / max(1, n - int((day == best).sum())) if len(d) > 1 else np.nan
    dt = d.mean() / (d.std(ddof=1) / np.sqrt(len(d))) if len(d) > 1 and d.std(ddof=1) > 0 else np.nan
    share = d.max() / tot if tot > 0 else np.nan
    return dict(trades=n, total_R=tot, avg_R=tot / n if n else np.nan, avg_wo_best=wob, best_day=best, best_share=share,
                day_t=dt, median_day=d.median(), green_days=int((d > 0).sum()), days=len(d))


rows, gb, setrows, caps, per_setup = [], [], [], [], []
for a, (nm, br) in AC.items():
    c = sqlite3.connect(S / f"{br}.db")
    hist = {h["date"]: h.get("alpaca_day_pl") for h in json.load(open(S / f"{br}.status.json")).get("history", [])}
    J = pd.read_sql("select * from trades where run_id=1 and exit is not null", c)
    J["nt"] = pd.to_datetime(J.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
    J["day"] = J.nt.dt.strftime("%Y-%m-%d")
    J = J[J.day.isin(DAYS)].copy()
    J["date"] = J["day"]
    J = with_cost_r(J)
    J["R"] = J.r_multiple.astype(float)
    J["usd"] = J.pnl_adj.fillna(J.pnl)
    st = stats(J.R, J.day)
    st.update(acct=nm, journal_usd=J.usd.sum(), alpaca_usd=sum((hist.get(d) or 0.0) for d in DAYS), alpaca_days=sum(1 for d in DAYS if hist.get(d) is not None),
              daily=J.groupby("day").R.sum().round(1).to_dict(),
              setups=J.strategy.nunique(), short_R=J[J.side < 0].R.sum(), long_R=J[J.side > 0].R.sum(), n_short=int((J.side < 0).sum()))
    st["acct_R"] = st["alpaca_usd"] / RISK_USD[a]
    d2 = J.groupby("day").R.sum().sort_values(ascending=False)
    st["avg_wo_top2"] = (d2.iloc[2:].sum() / max(1, len(J) - int(J.day.isin(d2.index[:2]).sum()))) if len(d2) > 2 else np.nan
    rows.append(st)
    for s, g in J.groupby("strategy"):
        x = stats(g.R, g.day); x.update(acct=nm, strategy=s); per_setup.append(x)
    J = J.sort_values("nt").reset_index(drop=True)
    J["twin"] = False
    for i, r in J.iterrows():
        p = J[(J.day == r.day) & (J.symbol == r.symbol) & (J.side == r.side) & (J.strategy != r.strategy) &
              (J.nt < r.nt) & (J.nt >= r.nt - pd.Timedelta(minutes=3))]
        J.loc[i, "twin"] = len(p) > 0
    W = pd.read_sql("select date, strategy, symbol, r_multiple, meta from trades where run_id=2 and exit is not null", c)
    W = W[W.date.isin(DAYS)].copy()
    W["why"] = W.meta.fillna("").str.extract(r"why=([^;]*)")[0].fillna("")
    W["rule"] = np.select([W.why.str.contains("daily loss limit \\(open\\)"), W.why.str.contains("daily loss limit"),
                           W.why.str.contains("twin"), W.why.str.contains("halt|catastrophe|shock", case=False)],
                          ["latch -2R (open)", "latch -2R", "twin cap", "halt/shock"], "")
    for rsn in ("latch -2R", "latch -2R (open)", "twin cap", "halt/shock"):
        for d in DAYS:
            x = W[(W.rule == rsn) & (W.date == d)]
            if len(x):
                caps.append(dict(acct=nm, day=d[5:], rule=rsn, n=len(x), net=round(x.r_multiple.sum(), 2),
                                 n_setups=x.strategy.nunique(), worst=x.groupby("strategy").r_multiple.sum().round(1).nsmallest(2).to_dict(),
                                 best=x.groupby("strategy").r_multiple.sum().round(1).nlargest(2).to_dict()))
    for d in DAYS:
        j = J[J.day == d]
        if not len(j):
            continue
        sn = [s for s in snaps(br, d) if s[0] >= "09:30"]
        if not sn:
            continue
        tot = np.array([s[1] for s in sn]); k = int(tot.argmax()); pt, pk, pos, rs = sn[k]
        close = j.R.sum()
        ptime = pd.Timestamp(f"{d} {pt}", tz="America/New_York")
        used = set(); cw = cl = 0.0; wset, aset = {}, {}
        for sym, stg, side, ent, last, ur, *_ in pos:
            m = j[(j.symbol == sym) & (j.strategy == stg) & (j.nt <= ptime + pd.Timedelta(seconds=90)) & ~j.index.isin(used)]
            if not len(m):
                continue
            m = m.iloc[(m.entry - ent).abs().argsort()[:1]]; used.add(m.index[0])
            ctr = float(m.R.iloc[0]) - ur
            if ur > 0:
                cw += ctr; wset[stg] = wset.get(stg, 0) + ctr
            else:
                cl += ctr
        aft = j[j.nt > ptime + pd.Timedelta(seconds=90)]
        for stg, v in aft.groupby("strategy").R.sum().items():
            aset[stg] = v
        trail = j[j.index.isin(used) | j.index.isin(aft.index)]
        gb.append(dict(acct=nm, day=d[5:], peak=round(pk, 2), peak_t=pt[:5], close=round(close, 2), giveback=round(pk - close, 2),
                       open_win=round(cw, 2), open_lose=round(cl, 2), after_peak=round(aft.R.sum(), 2), n_after=len(aft),
                       twins_tail=round(trail[trail.twin].R.sum(), 2), n_twins=int(j.twin.sum()),
                       late_tail=round(trail[trail.exit_reason.isin(["flatten", "eod"])].R.sum(), 2), n_trades=len(j)))
        for stg in set(wset) | set(aset):
            setrows.append(dict(acct=nm, day=d[5:], strategy=stg, open_win=wset.get(stg, 0.0), after=aset.get(stg, 0.0)))
    J.drop(columns=["meta"], errors="ignore").to_parquet(OUT / f"trades_{a}.parquet")

R = pd.DataFrame(rows); G = pd.DataFrame(gb); C = pd.DataFrame(caps); SR = pd.DataFrame(setrows); PS = pd.DataFrame(per_setup)
R.to_csv(OUT / "scorecard.csv", index=False); G.to_csv(OUT / "giveback_week.csv", index=False)
C.to_csv(OUT / "caps_week.csv", index=False); SR.to_csv(OUT / "giveback_setups.csv", index=False); PS.to_csv(OUT / "per_setup.csv", index=False)
pd.set_option("display.width", 320); pd.set_option("display.max_colwidth", 70); pd.set_option("display.max_rows", 200)
txt = R[["acct", "trades", "total_R", "acct_R", "alpaca_usd", "alpaca_days", "journal_usd", "avg_R", "avg_wo_best", "avg_wo_top2", "best_day", "best_share", "day_t", "median_day", "green_days",
         "short_R", "long_R", "n_short", "setups"]].round(3).to_string(index=False)
txt += "\n\ndaily R:\n" + "\n".join(f"{r.acct}: {r.daily}" for r in R.itertuples())
txt += "\n\nGIVE-BACK per account-day (R after costs)\n" + G.to_string(index=False)
txt += "\n\nweek sums:\n" + G.groupby("acct", sort=False)[["giveback", "open_win", "open_lose", "after_peak", "twins_tail", "late_tail", "n_twins"]].sum().round(1).to_string()
txt += "\n\nblocked signals (run 2 what-ifs, engine R):\n" + (C.to_string(index=False) if len(C) else "none")
if len(C):
    txt += "\n\nsums:\n" + C.groupby(["acct", "rule"]).agg(n=("n", "sum"), net=("net", "sum")).round(1).to_string()
txt += "\n\ngive-back by setup (week, R): open winners lost / after-peak entries\n" + SR.groupby(["acct", "strategy"])[["open_win", "after"]].sum().round(1).sort_values("open_win").head(20).to_string()
open(OUT / "week_out.txt", "w").write(txt + "\n\nEducational only - not financial advice.\n"); print(txt)
