"""Score Session replay (calibrated, as-traded, weekly run 11-17..12-17, 9 accounts, no Graveyard) against the baseline."""
import sys, os, glob, json, gzip
import pandas as pd, numpy as np
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B); sys.path.insert(0, B + "/_code"); os.chdir(B + "/_code")
import mcf.costs as C
from mcf.costs import _report_cfg, live_model
MODEL = live_model(_report_cfg())
import score_method as SM
RUN = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/rruns/aslive"
names = set(SM.setups_for("all"))
rows, cover, secs, sigs = [], [], [], []
for d in sorted(glob.glob(RUN + "/*/20*")):
    acc, day = d.split("/")[-2], d.split("/")[-1]
    st = json.load(open(d + "/stats.json"))
    cover.append({"account": acc, "date": day})
    secs.append({"account": acc, "date": day, "seconds": st.get("seconds"), "n_setups": len(st.get("setups") or []),
                 "symbols": st.get("symbols")})
    f = d + "/trades.csv.gz"
    if not os.path.exists(f):
        continue
    sg = pd.read_csv(d + "/signals.csv.gz") if os.path.exists(d + "/signals.csv.gz") else pd.DataFrame()
    if len(sg):
        sg = sg[sg.strategy.isin(names)][["day","ts","symbol","strategy","side","status","reason"]]; sg["account"] = acc; sigs.append(sg)
    tr = pd.read_csv(f)
    tr = tr[tr.strategy.isin(names)]
    if not len(tr):
        continue
    key = tr["date"].astype(str).str[:10] + "|" + tr["broker_order_id"].astype(str)
    for oid, g in tr.groupby(key):
        f0 = g.iloc[0]
        e, s = float(f0["entry"]), float(f0["stop"])
        q = float(pd.to_numeric(g["shares"], errors="coerce").abs().sum())
        risk = abs(e - s) * q
        parts = [p for _, row in g.iterrows() for p in C.parts_from_row(row)]
        pnl = float(pd.to_numeric(g["pnl"], errors="coerce").sum())
        tgt = f0.get("target"); tgt = None if pd.isna(tgt) else float(tgt)
        cost = C.lot_costs(int(f0["side"]), e, q, parts, tgt, day, MODEL)["total"]
        rows.append(dict(setup=f0["strategy"], symbol=f0["symbol"], side=int(f0["side"]), entry_time=f0["entry_time"],
                         exit_reason=f0["exit_reason"], entry=e, stop=s, exit=float(f0["exit"]), r=(pnl - cost) / risk if risk > 0 else np.nan, account=acc, date=day))
P = pd.DataFrame(rows); pd.concat(sigs).to_parquet(B + "/tools/replay_aslive_signals.parquet"); CV = pd.DataFrame(cover); SE = pd.DataFrame(secs)
P.to_parquet(B + "/tools/replay_aslive_pred.parquet"); CV.to_csv(B + "/tools/replay_aslive_cover.csv", index=False)
SE.to_csv(B + "/tools/replay_aslive_seconds.csv", index=False)
# speed: wall seconds per account-session; per setup-session = seconds / setups in that account run
SE["per_setup"] = SE.seconds / SE.n_setups.clip(lower=1)
sp = float(SE.per_setup.median())
print("replay lots", len(P), "account-days", len(CV), "median s/account-session", SE.seconds.median(), "median s per setup-session", sp)
res = {}
for which in ["calibration", "holdout", "all"]:
    for scope in ["all", "clean"]:
        m = SM.score(P, cover=CV, which=which, scope=scope, seconds_per_setup_session=float(SE.seconds.median()))
        res[f"{which}/{scope}"] = m
        print(which, scope, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items() if k not in ("per_setup",)})
json.dump(res, open(B + "/tools/replay_aslive_scores.json", "w"), indent=1, default=str)
