# Educational only — not financial advice
"""KH-06 leak skeptic, step 4: (a) SPY decision-time states and the ex-post day type recomputed for all 421 scored
sessions from the stored SPY minute series (my formulas; raw-pack equality of 5 sessions is in step 1);
(b) is the "less fall left on up days" timing row true by construction of the ex-post day type, and does it exist
for the decision-time state S950; (c) who are the class-unknown names on the % list (A6).
Bar study: 2-year history bars + Live session bars.  POST-HOC, counted.  No Alpaca / MarcoFlow.
"""
import json, math, os
import numpy as np, pandas as pd

S = "/home/user/kh06-scratch"
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{RUN}/skeptic_leak"


def day_t(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))) if len(x) > 2 and x.std(ddof=1) > 0 else 0.0


def welch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float((a.mean() - b.mean()) / math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)))


def main():
    res = {}
    st = pd.read_csv(f"{RUN}/build/sessions.csv", dtype=str)
    st = st[st.scored == "True"].set_index("session")
    dth = pd.read_csv(f"{RUN}/build/daytype_holdout.csv", dtype=str).set_index("session")
    ex_file = st.expost_type.where(st.block == "dev", dth.expost_type.reindex(st.index))
    bad = {"S950": 0, "S1030": 0, "expost": 0}; near = {"S950": 0, "S1030": 0, "expost": 0}; exr = {}
    lab = lambda r, t: "up" if r > t else "down" if r < -t else "flat"  # noqa: E731
    for s in st.index:
        assert not ("2024-11-01" <= s <= "2025-02-28")
        z = np.load(f"{S}/spy/{s}.npz"); O, C = z["O"], z["C"]
        r1, r2 = C[19] / O[0] - 1, C[59] / O[0] - 1
        last = C[np.flatnonzero(np.isfinite(C))[-1]]
        r3 = last / C[19] - 1
        exr[s] = r3
        bad["S950"] += lab(r1, 0.001) != st.S950[s]; bad["S1030"] += lab(r2, 0.0015) != st.S1030[s]; bad["expost"] += lab(r3, 0.003) != ex_file[s]
        near["S950"] += abs(abs(r1) - 0.001) < 1e-4; near["S1030"] += abs(abs(r2) - 0.0015) < 1e-4; near["expost"] += abs(abs(r3) - 0.003) < 1e-4
    res["spy_states"] = {"sessions": int(len(st)), "label_mismatches": {k: int(v) for k, v in bad.items()},
                         "sessions_within_1bp_of_threshold": {k: int(v) for k, v in near.items()}}
    # ---- (b) timing row ----
    cols = ["session", "symbol", "split", "dev_part", "tier", "y_dn950", "y_up950", "a950_mv_d_atr", "dn950_left_atr", "a950_mdec_d",
            "a950_mext_d", "class_known", "kind", "y_dn950_pct", "lev_inv", "atr14", "prev_close", "beta"]
    U = pd.read_parquet(f"{S}/universe06.parquet", columns=cols)
    U = U[U.split.isin(["dev", "holdout"])]
    U["ex"] = U.session.map(ex_file); U["S950"] = U.session.map(st.S950)
    out = {}
    for blk, m in (("holdout", U.split == "holdout"), ("dev_score", (U.split == "dev") & (U.dev_part == "score"))):
        d = U[m & U.y_dn950].copy()
        d["ge1"] = (d.dn950_left_atr >= 1.0).astype(float)
        d["left_share"] = (d.dn950_left_atr / d.a950_mv_d_atr).clip(0, 1.5)
        d["mv_ge1"] = (d.a950_mv_d_atr >= 1.0).astype(float)
        d["ge_half_of_move"] = (d.left_share >= 0.5).astype(float)
        g = d.groupby("session").agg(ge1=("ge1", "mean"), mv=("a950_mv_d_atr", "median"), mv_ge1=("mv_ge1", "mean"), left_share=("left_share", "mean"),
                                     half=("ge_half_of_move", "mean"), mdec=("a950_mdec_d", "median"))
        g["ex"] = ex_file.reindex(g.index); g["S950"] = st.S950.reindex(g.index)
        r = {}
        for key in ("ex", "S950"):
            up, dn = g[g[key] == "up"], g[g[key] == "down"]
            r[key] = {"sessions_up_down": [int(len(up)), int(len(dn))]}
            for c, nm in (("ge1", "share_D25_with_ge_1ATR_left_pct"), ("mv_ge1", "share_D25_whose_whole_move_ge_1ATR_pct"), ("half", "share_D25_with_ge_half_of_own_move_left_pct"),
                          ("left_share", "mean_share_of_own_move_left_pct")):
                r[key][nm] = {"up": round(100 * float(up[c].mean()), 1), "down": round(100 * float(dn[c].mean()), 1), "diff": round(100 * float(up[c].mean() - dn[c].mean()), 1),
                              "t": round(welch(up[c], dn[c]), 2)}
            r[key]["median_D25_move_atr"] = {"up": round(float(up.mv.mean()), 2), "down": round(float(dn.mv.mean()), 2), "t": round(welch(up.mv, dn.mv), 2)}
            r[key]["median_decision_minute_from_0930"] = {"up": round(float(up.mdec.mean()), 0), "down": round(float(dn.mdec.mean()), 0)}
        out[blk] = r
    res["timing"] = out
    # ---- (c) class-unknown names on the % list ----
    h = U[(U.split == "holdout")]
    x = h[h.y_dn950_pct & ~h.class_known]
    top = x.symbol.value_counts().head(40)
    res["class_unknown_on_pct_list"] = {"rows": int(len(x)), "names": int(x.symbol.nunique()), "top40": top.to_dict(),
                                        "median_abs_beta": round(float(x.beta.abs().median()), 2),
                                        "median_abs_beta_all_rows": round(float(h.beta.abs().median()), 2),
                                        "median_atr_pct": round(float((x.atr14 / x.prev_close).median()), 3),
                                        "share_abs_beta_ge_2": round(float((x.beta.abs() >= 2).mean()), 3),
                                        "by_tier_rows": x.tier.value_counts().to_dict()}
    json.dump(res, open(f"{OUT}/04_daytype_timing.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
