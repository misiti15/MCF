"""Descriptive mechanics tables (entry timing, entry style, contract, exits, calls vs puts) for one split, pooled over
the three signal sources (MOM, ORB, VWAP) and, separately, the random-entry control.  Headline = real exit fills only.
    python practices.py SPLIT -> out/practices_SPLIT.json + printed tables
Educational only - not financial advice."""
import json
import sys
import numpy as np
import pandas as pd
import idlib as L
import stats as ST
import opts

sp = sys.argv[1]
T = pd.read_parquet(L.DATA / f"trades_{sp}.parquet")
T = ST.add_returns(T[T.src != "MAP"].copy(), opts.RULES)
T["kind"] = np.where(T.src == "RAND", "RAND", "SIGNAL")
out = {}
pd.set_option("display.width", 250)


def tab(df, by, col="T1550"):
    x = df[df["fb_" + col] == 0]
    g = x.groupby(by)[col]
    return pd.DataFrame({"n": g.size(), "mean": g.mean(), "median": g.median(), "winrate": g.apply(lambda v: (v > 0).mean())})


mk = T[T["style"] == "MKT"]
t1 = tab(mk, ["kind", "dte_b", "dl"]); out["contract"] = t1.round(4).reset_index().to_dict("records")
print("CONTRACT (MKT, hold to 15:50)\n", t1.round(3).unstack("dl").to_string())
t2 = tab(mk, ["kind", "win"]); out["window"] = t2.round(4).reset_index().to_dict("records")
print("ENTRY WINDOW (MKT, all contracts, 15:50)\n", t2.round(3).to_string())
t3 = tab(mk, ["kind", "side"]); out["side"] = t3.round(4).reset_index().to_dict("records")
print("CALLS (+1) vs PUTS (-1)\n", t3.round(3).to_string())
# entry style, paired on the same entry x contract
key = ["name", "date", "win", "src", "g", "side", "dte_b", "dl"]
P = T.pivot_table(index=key, columns="style", values="T1550", aggfunc="first")
fb = T.pivot_table(index=key, columns="style", values="fb_T1550", aggfunc="first")
P = P[(fb.fillna(1) == 0).all(axis=1) | P.LMT.isna()]
both = P.dropna(subset=["MKT", "LMT"])
st = {"lmt_fill_rate": float(P.LMT.notna().mean()), "n_pairs": int(len(both)),
      "mkt_mean_on_lmt_filled": float(both.MKT.mean()), "lmt_mean": float(both.LMT.mean()),
      "mkt_mean_on_lmt_unfilled": float(P[P.LMT.isna()].MKT.mean()),
      "lmtc_mean_all": float(P.LMTC.mean()), "mkt_mean_all": float(P.MKT.mean())}
d = (P.LMTC - P.MKT).dropna()
st["lmtc_minus_mkt"], st["lmtc_minus_mkt_t"] = L.clustered_t(d, d.index.get_level_values("date"))
out["style"] = st
print("ENTRY STYLE (hold to 15:50)\n", json.dumps({k: round(v, 4) for k, v in st.items()}, indent=0))
# exits: every rule, MKT entries, by DTE bucket (0.5 delta)
rows = []
for kind in ("SIGNAL", "RAND"):
    for b in ("0", "1-2", "3-7", "8-14"):
        x = mk[(mk.kind == kind) & (mk.dte_b == b) & (mk.dl == 0.5)]
        for r in opts.RULES:
            y = x[x["fb_" + r] == 0][r]
            rows.append((kind, b, r, len(y), y.mean(), y.median(), (y > 0).mean(), float(x["fb_" + r].mean())))
E = pd.DataFrame(rows, columns=["kind", "dte_b", "rule", "n", "mean", "median", "win", "fb_share"])
out["exits"] = E.round(4).to_dict("records")
print("EXITS (MKT, 0.5 delta)\n", E.pivot_table(index=["rule"], columns=["kind", "dte_b"], values="mean").round(3).to_string())
json.dump(out, open(L.HERE / "out" / f"practices_{sp}.json", "w"), indent=0, default=float)
