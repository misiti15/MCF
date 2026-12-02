"""ROUND 13 post-score diagnostics (information only, NOT configs, cannot pass; counted as 12 cells): (a) each frozen
config with the in-play rows removed (remaining frozen weights unchanged), LIVE-L; (b) realized diversification on each
split: sum of weighted unit day-sd / portfolio day-sd, and the median single-unit daily Sharpe vs the portfolio's.
    python diag13.py <scratch dir>   -> out/diag13.json. Educational only - not financial advice."""
import json, pickle, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib13 as L  # noqa: E402
S = Path(sys.argv[1])
D = pickle.load(open(S / "daily.pkl", "rb")); meta = pickle.load(open(S / "meta.pkl", "rb"))
CF = json.load(open(HERE / "out" / "configs13.json"))
out = {}
for cid, cfg in CF.items():
    cap = cfg["cap"]
    for sp in ("FIT", "CHECK", "T2"):
        R = D[sp]; M = R[f"cap{cap}_LIVE" if cap else "LIVE"]; C = R[f"cap{cap}_cnt" if cap else "cnt"]
        w = cfg["units"]
        wb = {u: x for u, x in w.items() if meta.loc[u, "family"] != "INPLAY"}
        rec = {}
        if sp != "FIT":
            s = L.pstats(*L.port(M, C, wb), R["spy_oc"], L.N_PRIOR + 606 + 12)
            rec["no_inplay"] = {k: s[k] for k in ("r", "t", "green_d", "green_w", "pos_m", "sharpe", "up", "down", "flat")}
        Z = M[list(w)].to_numpy(float) * np.array(list(w.values()))
        P = Z.sum(1); sd_u = Z.std(0, ddof=1)
        act = sd_u > 0
        rec["div_ratio"] = float(sd_u.sum() / P.std(ddof=1))
        su = M[list(w)].mean() / M[list(w)].std(ddof=1)
        rec["median_unit_daily_sharpe_ann"] = float(np.nanmedian(su[act]) * np.sqrt(252))
        rec["port_daily_sharpe_ann"] = float(P.mean() / P.std(ddof=1) * np.sqrt(252))
        rec["median_unit_green_d"] = float(np.median((M[list(w)].loc[:, act] > 0).mean()))
        rec["port_green_d"] = float((P > 0).mean())
        out[f"{cid}|{sp}"] = rec
        nb = rec.get("no_inplay", {})
        print(cid, sp, "DR %.2f | unit Sh med %+.2f -> port %+.2f" % (rec["div_ratio"], rec["median_unit_daily_sharpe_ann"], rec["port_daily_sharpe_ann"]),
              ("| no in-play r %+.4f t %+.2f gd %.0f%% gw %.0f%% Sh %+.2f" % (nb["r"], nb["t"], 100*nb["green_d"], 100*nb["green_w"], nb["sharpe"])) if nb else "")
json.dump(out, open(HERE / "out" / "diag13.json", "w"), indent=1)
