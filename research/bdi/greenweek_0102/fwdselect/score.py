"""GW5 fwdselect step 2 (pre-registered in PREREG.md): walk-forward ranking rules -> next-period R of the picked book.
    cd /home/user/MCF && python <this> <lots.parquet> <out dir>
Educational only - not financial advice."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, ".")
from mcf.analytics import robust  # noqa: E402
from mcf.report.c20 import board, lots_frame  # noqa: E402

L = pd.read_parquet(sys.argv[1])
OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
SESS = sorted(L.date.unique())
WEEK_CUTS = ["2026-11-13", "2026-11-20", "2026-11-25", "2026-12-04", "2026-12-11", "2026-12-18", "2026-12-24"]
DAY_CUTS = [d for d in SESS if "2026-11-13" <= d <= "2026-12-30"]
RULES = ["R0_C20", "R1_shrunk150", "R2_woTop2", "R3_dayT", "R4_last10", "R5_shrink530", "R6_combo_woT2_dayT",
         "R7_combo_C20_last10"]


def next_period(cut, kind):
    i = SESS.index(cut)
    if kind == "day":
        return [SESS[i + 1]]
    wk = pd.Timestamp(SESS[i + 1]).isocalendar()[:2]
    return [d for d in SESS[i + 1:] if pd.Timestamp(d).isocalendar()[:2] == wk]


def scores(H, cut):
    i = SESS.index(cut)
    last5, last10 = set(SESS[max(0, i - 4):i + 1]), set(SESS[max(0, i - 9):i + 1])
    g = H.groupby("strategy")
    n = g.size()
    elig = n[(n >= 20)].index
    elig = [s for s in elig if s in set(H[H.date.isin(last5)].strategy)]
    if not elig:
        return pd.DataFrame()
    H = H[H.strategy.isin(elig)]
    b = board(lots_frame(H.rename(columns={"ord": "entry_time"}).assign(entry_time=lambda x: x.date + " " + x.entry_time,
                                                                         account=H.acct)))
    dd = H.groupby(["strategy", "date"]).r.agg(["size", "sum"])
    S = pd.DataFrame(index=elig)
    S["n"] = b.n
    S["avg"] = b.avg_r
    S["R0_C20"] = b.c20
    S["R1_shrunk150"] = S.n / (S.n + 150) * S.avg + 150 / (S.n + 150) * -0.10
    w2, dt = {}, {}
    for s in elig:
        days = {d: [int(r["size"]), float(r["sum"])] for d, r in dd.loc[s].iterrows()}
        w2[s], dt[s] = robust.wo_top_days(days, 2), robust.day_t_daily(days)
    S["R2_woTop2"], S["R3_dayT"] = pd.Series(w2), pd.Series(dt)
    rec = H[H.date.isin(last10)].groupby("strategy").r.agg(["size", "sum"]).reindex(elig).fillna(0)
    S["R4_last10"] = rec["sum"] / (rec["size"] + 20)
    S["R5_shrink530"] = S.n / (S.n + 530) * S.avg
    pr = lambda c: S[c].rank(pct=True, na_option="bottom")
    S["R6_combo_woT2_dayT"] = (pr("R2_woTop2") + pr("R3_dayT")) / 2
    S["R7_combo_C20_last10"] = (pr("R0_C20") + pr("R4_last10")) / 2
    return S


def run(view, kind):
    Lv = L if view == "V1" else L[~L.strategy.str.startswith("GEN-")]
    cuts = WEEK_CUTS if kind == "week" else DAY_CUTS
    rows, daily = [], []
    for cut in cuts:
        H = Lv[Lv.date <= cut]
        S = scores(H, cut)
        if S.empty:
            continue
        per = next_period(cut, kind)
        F = Lv[Lv.date.isin(per) & Lv.strategy.isin(S.index)]
        fs = F.groupby("strategy").r.agg(["size", "sum"]).reindex(S.index).fillna(0)
        fd = F.groupby(["strategy", "date"]).r.sum().unstack().reindex(index=S.index, columns=per).fillna(0)
        minn = 5 if kind == "week" else 3
        ok = fs["size"] >= minn
        ref = dict(rule="REF_all", top=0, R=fs["sum"].sum(), lots=fs["size"].sum())
        rows.append(dict(cut=cut, view=view, kind=kind, n_elig=len(S), rho=np.nan, **ref))
        for d in per:
            daily.append(dict(cut=cut, view=view, kind=kind, rule="REF_all", top=0, date=d, R=fd[d].sum(),
                              lots=int(F[F.date == d].shape[0])))
        for rule in RULES:
            order = S[rule].sort_values(ascending=False, na_position="last").index
            rho = spearmanr(S.loc[ok, rule].fillna(-1e9), fs.loc[ok, "sum"] / fs.loc[ok, "size"]).correlation \
                if ok.sum() >= 5 else np.nan
            for top in (10, 20):
                pick = list(order[:top])
                rows.append(dict(cut=cut, view=view, kind=kind, n_elig=len(S), rule=rule, top=top, rho=rho,
                                 R=fs.loc[pick, "sum"].sum(), lots=fs.loc[pick, "size"].sum(),
                                 picks="|".join(pick) if top == 10 else ""))
                for d in per:
                    daily.append(dict(cut=cut, view=view, kind=kind, rule=rule, top=top, date=d,
                                      R=fd.loc[pick, d].sum(),
                                      lots=int(F[(F.date == d) & F.strategy.isin(pick)].shape[0])))
    return pd.DataFrame(rows), pd.DataFrame(daily)


R, Dd = [], []
for view in ("V1", "V2"):
    for kind in ("week", "day"):
        a, b = run(view, kind)
        R.append(a); Dd.append(b)
R, Dd = pd.concat(R), pd.concat(Dd)
R.to_csv(OUT / "folds.csv", index=False)
Dd.to_csv(OUT / "book_daily.csv", index=False)
print("folds", len(R), "daily rows", len(Dd))
