"""TP1-REWORK-1130 live re-score (PREREG.md, engine 3): the BD&I 1128 live engine (research/bdi/1128/rework/tp.py:
10 journals, run 1, gap-down family, every account copy, identical signals counted once, R = pnl_adj / $ risk, LR8 live
basis) with the 4 pre-registered configs on the fetch_open.py gap table; random same-day control per account-day
(500 draws) and constant cut. Window 10-23..last journal session.
Usage: python tp_live.py JOURNALS DATA.  Educational only - not financial advice."""
import re, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from gaps import CONFIGS, gap_table, skip_masks  # noqa: E402
J, D = Path(sys.argv[1]), Path(sys.argv[2]); TZ = "America/New_York"
ACC = dict(primary="Primary", testing="On Deck", testing2="Testing A", explore1="Testing B", livelab="Testing C", testingd="Testing D",
           testinge="Testing E", testingf="Testing F", gen="Gen", graveyard="Graveyard")
FAM = re.compile(r"^(RW1-gapdn|RW3-gapdn|RW5-heat30-flowsell-rsi5pop-gapdn|RW7-gapdn|RW3S-gapdn|NM-MF3-qqqdn-gapdn|L3-gap-slope-)")
T = []
for a, nm in ACC.items():
    t = pd.read_sql("select date, symbol, strategy, side, entry_time, entry, stop, shares, pnl_adj from trades where run_id=1 "
                    "and date>='2026-10-23' and side=-1 and exit is not null", sqlite3.connect(J / a / "journal.db"))
    t["acct"] = nm; T.append(t[t.strategy.str.match(FAM)])
T = pd.concat(T, ignore_index=True)
T["et"] = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert(TZ); T["em"] = T.et.dt.hour * 60 + T.et.dt.minute
T["R"] = T.pnl_adj / ((T.entry - T.stop).abs() * T.shares).replace(0, np.nan)
T = T.drop_duplicates(["date", "symbol", "strategy", "em"]).reset_index(drop=True)
T = T.merge(gap_table(D), on=["date", "symbol"], how="left", validate="many_to_one")
S = skip_masks(T)
ses = sorted(T.date.unique())
print(f"family lots {len(T)} (deduped) over {len(ses)} sessions {ses[0]}..{ses[-1]}; gap missing (kept): {int((T.gP.isna() | T.gV.isna()).sum())}")
old = pd.read_csv(HERE.parents[1] / "research/bdi/1128/rework/tp_gaps.csv.gz").rename(columns={"gap_print": "gap_print_1128", "gapV": "gapV_1128"})
c = T.merge(old, on=["date", "symbol"], suffixes=("", "_1128"))
print(f"agreement with the 1128 gap file: {len(c)} lots matched; |gP diff| > 0.05 pp on {int(((c.gP - c.gap_print_1128).abs() > 0.05).sum())}, "
      f"|gV diff| > 0.05 pp on {int(((c.gV - c.gapV_1128).abs() > 0.05).sum())}")
rng = np.random.default_rng(1130)
rows, setr = [], []
for cfg in CONFIGS:
    k = S[cfg]; rm = T[k]
    dd = (-T.R.where(k, 0.0)).groupby(T.date).sum().reindex(ses, fill_value=0.0); dR = dd.sum()
    tday = dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))) if dd.std() > 0 else np.nan
    cnt = rm.groupby(["acct", "date"]).size()
    grp = {kk: T.index[(T.acct == kk[0]) & (T.date == kk[1])].to_numpy() for kk in cnt.index}
    sims = np.array([-sum(T.R.values[rng.choice(grp[kk], n, replace=False)].sum() for kk, n in cnt.items()) for _ in range(500)])
    ps = T.assign(rm=k).groupby("strategy").apply(lambda g: pd.Series(dict(n=len(g), removed=int(g.rm.sum()), dR=-g.R[g.rm].sum(),
                                                                         accts=",".join(sorted(g.acct.unique())))), include_groups=False)
    ps = ps[ps.removed > 0].reset_index(); ps["cfg"] = cfg; setr.append(ps)
    b, w = ps[ps.dR > 0], ps[ps.dR < 0]
    base_day = T.groupby("date").R.sum().reindex(ses, fill_value=0.0); after = T[~k].groupby("date").R.sum().reindex(ses, fill_value=0.0)
    p = rm[rm.acct == "Primary"]
    rows.append(dict(cfg=cfg, removed=len(rm), share=round(len(rm) / len(T), 4), rm_avgR=round(rm.R.mean(), 3), kept_avgR=round(T[~k].R.mean(), 3),
                     dR=round(dR, 2), dR_wo_best=round(dR - dd.max(), 2), best_day=f"{dd.idxmax()[5:]} {dd.max() / dR:.0%}" if dR > 0 else "",
                     t_day=round(tday, 2), sess_pos=f"{int((dd > 0).sum())}/{int((dd != 0).sum())}",
                     rand_mean=round(sims.mean(), 2), rand_p95=round(np.percentile(sims, 95), 2), pct=round((sims < dR).mean() * 100, 1),
                     const=round(-len(rm) / len(T) * T.R.sum(), 2),
                     better=f"{len(b)} ({b.dR.sum():+.2f})", worse=f"{len(w)} ({w.dR.sum():+.2f})",
                     worst=f"{w.loc[w.dR.idxmin(), 'strategy']} {w.dR.min():+.2f}" if len(w) else "none",
                     worst_dR=round(w.dR.min(), 2) if len(w) else 0.0,
                     red=f"{int((base_day < 0).sum())}->{int((after < 0).sum())}", worst5=f"{base_day.nsmallest(5).sum():+.1f}->{after.nsmallest(5).sum():+.1f}",
                     primary=f"{len(p)} lots {-p.R.sum():+.2f}R"))
R = pd.DataFrame(rows); P = pd.concat(setr)
pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40)
txt = R.to_string(index=False) + "\n\nper setup:\n" + P.sort_values(["cfg", "dR"]).round(3).to_string(index=False)
for cfg in CONFIGS:
    day = T[S[cfg]].groupby("date").R.sum()
    txt += f"\n\n{cfg} removed R by date: " + ", ".join(f"{d[5:]} {v:+.1f}" for d, v in day.items())
R.to_csv(HERE / "live_results.csv", index=False); P.round(3).to_csv(HERE / "live_setups.csv", index=False)
(HERE / "live_out.txt").write_text(txt + "\n\nEducational only - not financial advice.\n"); print(txt[:7000])
