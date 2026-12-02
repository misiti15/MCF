"""ROUND 3 one-shot scorer for the finalists frozen in PREREG.md / finalists.json. A: CHECK (2025-10-01..2026-11-27)
and T2 (2023-01..2024-09). B: B-HOLD (2026-08-01..11-27, inside CHECK; no T2 - no news history before 2026-04-29).
Strict pass (both splits): t >= 2.5, green days >= 60%, green weeks >= 70%, positive months >= 75%, positive net R in
SPY up / flat / down days, one-big-day share < 20%, mean > 95th pct of the random-side control.
SOLID (information only, both splits): net R > 0 with t >= 2, green days >= 55%, green weeks >= 60%, annualised daily
Sharpe >= 1.5. Deflated Sharpe (Bailey & Lopez de Prado) at N = 32 (this round) and N = cumulative trials.
Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import norm, skew, kurtosis
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ev3, sigs
from c3 import MD, assert_unlocked
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + "/out"
FIN = json.load(open(HERE + "/finalists.json"))
rng = np.random.default_rng(20261202)
N_ROUND, N_CUM = 32, 3068195 + 32


def dsr(d, N):
    d = np.asarray(d, float); T = len(d)
    if T < 10 or d.std(ddof=1) == 0:
        return None
    sr = d.mean() / d.std(ddof=1); g3 = skew(d); g4 = kurtosis(d, fisher=False)
    em = 0.5772156649
    sr0 = np.sqrt(1.0 / T) * ((1 - em) * norm.ppf(1 - 1.0 / N) + em * norm.ppf(1 - 1.0 / (N * np.e)))
    z = (sr - sr0) * np.sqrt(T - 1) / np.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2)
    return round(float(norm.cdf(z)), 4)


def crit(s):
    L = s["livel"]; bs = s["by_spy_day"]
    strict = dict(t=L.get("t", 0) >= 2.5, green_day=L.get("green_day", 0) >= 0.60, green_week=L.get("green_week", 0) >= 0.70,
                  pos_month=L.get("pos_month", 0) >= 0.75, spy_up=(bs["up"][1] or -1) > 0, spy_flat=(bs["flat"][1] or -1) > 0,
                  spy_down=(bs["down"][1] or -1) > 0, best_day=L.get("best_share") is not None and L["best_share"] < 0.20,
                  beats_random=L["r"] is not None and L["r"] > s.get("ctrl_p95", 9))
    solid = dict(r_pos_t2=(L["r"] or -1) > 0 and L.get("t", 0) >= 2, green_day55=L.get("green_day", 0) >= 0.55,
                 green_week60=L.get("green_week", 0) >= 0.60, sharpe15=(s["sharpe_ann"] or -9) >= 1.5)
    return strict, solid


if __name__ == "__main__":
    res = {}
    A = ev3.add_costs(pd.read_parquet(f"{MD}/A_hold.parquet")); assert_unlocked(A.date)
    B = ev3.add_costs(pd.read_parquet(f"{MD}/B_hold.parquet")); assert_unlocked(B.date)
    for name in FIN:
        fam = name[0]
        fn, times, H, k, note = (sigs.A if fam == "A" else sigs.B)[name]
        key = "fam" if fam == "A" else "sym"
        res[name] = {"note": note}
        for sp in (("CHECK", "T2") if fam == "A" else ("BHOLD",)):
            T = (A[A.split == sp] if fam == "A" else B[B.W == times])
            D = T.drop_duplicates([key, "date", "t"]).set_index([key, "date", "t"])
            I = (sigs.ind_a if fam == "A" else sigs.ind_b)(D)
            sig = pd.Series(fn(I), index=D.index)
            tr = ev3.pick(T, sig, key, times if fam == "A" else sorted(D.index.get_level_values("t").unique()), H, k)
            # overlap self-check: one position per key at a time
            ov = 0
            if fam == "A":
                tr2 = tr.sort_values(["fam", "date", "t"]); ov = int((tr2.groupby(["fam", "date"]).size() > 1).sum())
            else:
                ov = int((tr.groupby(["sym", "date"]).size() > 1).sum())
            s = ev3.stats(tr, ctrl_pool=T, key=key, rng=rng)
            d = tr.groupby("date").net_livel.sum()
            s["dsr_round"] = dsr(d, N_ROUND); s["dsr_cum"] = dsr(d, N_CUM); s["overlap_violations"] = ov
            s["r_wo_best"] = s["livel"].get("r_wo_best")
            st, so = crit(s); s["strict"] = st; s["solid"] = so
            s["PASS_split"] = all(st.values()); s["SOLID_split"] = all(so.values())
            res[name][sp] = s
            tr.to_parquet(f"{MD}/trades_{name}_{sp}.parquet", index=False)
            print(f"{sp:5s} " + ev3.show(name, s), "| ctrl p95", s.get("ctrl_p95"), "pct", s.get("ctrl_pct"), "| DSR", s["dsr_round"], s["dsr_cum"], "| ov", ov, flush=True)
        sps = [res[name].get(x) for x in (("CHECK", "T2") if fam == "A" else ("BHOLD", "T2"))]
        res[name]["PASS"] = all(x is not None and x["PASS_split"] for x in sps)
        res[name]["SOLID"] = all(x is not None and x["SOLID_split"] for x in sps)
    json.dump(res, open(OUT + "/results.json", "w"), indent=1, default=str)
