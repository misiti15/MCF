"""pairlearn step 1: load the existing Session replay run (as-traded, calibrated; rruns/aslive) for ALL setups of each
account, with features, LR8 R, plus the replay's what-if outcomes of signals the replay skipped. Research only.
Educational only - not financial advice."""
import sys, os, glob, json, re
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.abspath(HERE + "/../../baseline")
sys.path.insert(0, B); sys.path.insert(0, B + "/_code"); os.chdir(B + "/_code")
import mcf.costs as C
from mcf.costs import _report_cfg, live_model
MODEL = live_model(_report_cfg())
RUN = os.path.abspath(HERE + "/../../../rruns/aslive")


def meta_json(s):
    s = str(s or "")
    i = s.find("{")
    if i < 0:
        return {}
    try:
        return json.JSONDecoder().raw_decode(s[i:])[0]
    except Exception:
        return {}


def costed(g, day):
    f0 = g.iloc[0]
    e, s = float(f0["entry"]), float(f0["stop"])
    q = float(pd.to_numeric(g["shares"], errors="coerce").abs().sum())
    risk = abs(e - s) * q
    parts = [p for _, row in g.iterrows() for p in C.parts_from_row(row)]
    pnl = float(pd.to_numeric(g["pnl"], errors="coerce").sum())
    tgt = f0.get("target"); tgt = None if pd.isna(tgt) else float(tgt)
    cost = C.lot_costs(int(f0["side"]), e, q, parts, tgt, day, MODEL)["total"]
    return (pnl - cost) / risk if risk > 0 else np.nan, (pnl / risk if risk > 0 else np.nan), q


rows, wrows, sigs = [], [], []
for d in sorted(glob.glob(RUN + "/*/20*")):
    acc, day = d.split("/")[-2], d.split("/")[-1]
    if os.path.exists(d + "/signals.csv.gz"):
        sg = pd.read_csv(d + "/signals.csv.gz")
        sg["account"] = acc
        sigs.append(sg[["day", "ts", "symbol", "strategy", "side", "status", "reason", "account", "ref_price", "stop", "qty", "info"]])
    if os.path.exists(d + "/trades.csv.gz"):
        tr = pd.read_csv(d + "/trades.csv.gz")
        key = tr["date"].astype(str).str[:10] + "|" + tr["broker_order_id"].astype(str)
        for oid, g in tr.groupby(key):
            f0 = g.iloc[0]
            r, rraw, q = costed(g, day)
            m = meta_json(f0["meta"])
            rows.append(dict(src="trade", setup=f0["strategy"], symbol=f0["symbol"], side=int(f0["side"]),
                             signal_time=f0["signal_time"], entry_time=f0["entry_time"], exit_time=g["exit_time"].max(),
                             exit_reason=str(f0["exit_reason"]), entry=float(f0["entry"]), stop=float(f0["stop"]),
                             target=f0["target"], exit=float(f0["exit"]), r=r, r_raw=rraw, qty=q,
                             mae_r=f0["mae_r"], mfe_r=f0["mfe_r"], slip_bps=f0["slip_bps"],
                             spread_bps=m.get("spread_bps"), quote_age_s=m.get("quote_age_s"), bar_age_min=m.get("bar_age_min"),
                             stop_cost_r=m.get("stop_cost_r"), cap_qty=m.get("cap_qty"), account=acc, date=day))
    if os.path.exists(d + "/whatif.csv.gz"):
        w = pd.read_csv(d + "/whatif.csv.gz")
        for _, x in w.iterrows():
            e, s = float(x["entry"]), float(x["stop"])
            rps = abs(e - s)
            if not rps > 0:
                continue
            # LR8 per-share costs on the what-if (no paper fill: entry at the signal bar price)
            why = str(x["exit_reason"]); why = "flatten" if why == "eod" else why
            parts = [(100.0, float(x["exit"]), why)]
            tgt = None if pd.isna(x["target"]) else float(x["target"])
            c = C.lot_costs(int(x["side"]), e, 100.0, parts, tgt, day, MODEL)["total"] / 100.0
            raw = int(x["side"]) * (float(x["exit"]) - e) / rps
            wm = str(x["meta"])
            wrows.append(dict(src="whatif", setup=x["strategy"], symbol=x["symbol"], side=int(x["side"]),
                              signal_time=x["signal_time"], entry_time=x["entry_time"], exit_time=x["exit_time"],
                              exit_reason=str(x["exit_reason"]), entry=e, stop=s, target=x["target"], exit=float(x["exit"]),
                              r=raw - c / rps, r_raw=raw, qty=np.nan, mae_r=x["mae_r"], mfe_r=x["mfe_r"],
                              skip_why=(re.search(r"why=([^;]*)", wm).group(1) if "why=" in wm else ""),
                              account=acc, date=day))
P = pd.DataFrame(rows)
W = pd.DataFrame(wrows)
S = pd.concat(sigs, ignore_index=True)
os.makedirs(HERE + "/data", exist_ok=True)
P.to_parquet(HERE + "/data/replay_trades_all.parquet")
W.to_parquet(HERE + "/data/replay_whatif_all.parquet")
S.to_parquet(HERE + "/data/replay_signals_all.parquet")
print("trades", len(P), "setups", P.setup.nunique(), "whatif", len(W), "signals", len(S))
