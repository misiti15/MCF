"""B25 task A1: re-score the 200 GEN-POOL-1222 rules with and without the April 2025 window and apply the fixed labels.
Educational only - not financial advice.

Source label: 2-year screen (generator quick screen, rebuilt by code/b2_build.py; reproduction gate 200/200).
Cost bases, never mixed in one number:
  lr8    = screen R minus B1's LR8 top-up (PRIMARY, labels)           -> columns prefixed lr8_
  screen = the screen's own production-cost R (the pool's published)  -> columns prefixed scr_
Input: results/pool_days.csv.gz (per rule x day sums), results/panel_days.csv, research/gen_pool_1222/pool.csv.
The locked block 2024-11-01..2025-02-28 is not in the input and is never read. No new simulator: sums only.

Windows (PREREG, fixed): W = 2025-04-03,04,07,08,09,10,11 (primary, verdict); S1 = 04-07..04-11; S2 = all April 2025.
Scopes: full (all panel days), exW, exS1, exS2.
Per scope: trades, days, per-trade avg R, equal-day avg (mean of the per-day mean R), total R, avg w/o best day,
avg w/o top 2 days (best = by total R, as research/gen_pool_1222/code/pool.py), best-day share (best day's R / total R,
blank when total <= 0), day-clustered t (t of the per-session mean R, mcf/analytics/robust.py day_t) = column *_day_t.
Beside it *_t_pertrade_clustered = the screen's own t (per-trade mean over a day-clustered standard error; this is the
"all_day_t" published in pool.csv). The two differ when big days carry many trades; both are shown, neither sets a label.
Labels (PREREG, per-trade average):
  NEVER POSITIVE  full avg <= 0
  NOT AFFECTED    no trades in the window
  KEEPS           avg without the window > 0 and >= 50% of the full avg
  SHRINKS         avg without the window > 0 but < 50% of the full avg
  FLIPS           avg without the window <= 0
Tier-1 re-check: train avg R > 0 without the window (valid = 2026 cannot change; every window lies in train).

    python code/a1_pool.py
"""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[1]
REPO = Path(__file__).resolve().parents[4]
RES = HERE / "results"
W = ["2025-04-03", "2025-04-04", "2025-04-07", "2025-04-08", "2025-04-09", "2025-04-10", "2025-04-11"]
S1 = W[2:]
LOCK = ("2024-11-01", "2025-02-28")
CORE = [1, 6, 39, 64, 67, 81, 96, 107, 191]
SIX = [6, 117, 128, 144, 166, 188]
BASES = {"lr8": ("sum_r_lr8", "n_lr8"), "scr": ("sum_r_screen", "n")}


def stats(n, s, dates=None):
    """n, s = per-day trade counts and per-day total R (numpy). Returns the PREREG measures."""
    n = np.asarray(n, float)
    s = np.asarray(s, float)
    out = {"n": int(n.sum()), "days": int(len(n))}
    if not len(n) or n.sum() == 0:
        out.update(avg=None, eqday=None, tot=0.0, wo1=None, wo2=None, share=None, t=None, t_trade=None,
                   best_date=None)
        return out
    tot = float(s.sum())
    dm = s / n
    o = np.argsort(-s, kind="stable")
    out["avg"] = tot / n.sum()
    out["eqday"] = float(dm.mean())
    out["tot"] = tot
    for k, lab in ((1, "wo1"), (2, "wo2")):
        keep = np.ones(len(s), bool)
        keep[o[:k]] = False
        nn = n[keep].sum()
        out[lab] = float(s[keep].sum() / nn) if nn else None
    out["share"] = float(s[o[0]] / tot) if tot > 0 else None
    if len(dm) > 2:
        sd = dm.std(ddof=1)
        out["t"] = float(dm.mean() / (sd / math.sqrt(len(dm)))) if sd > 0 else 0.0
    else:
        out["t"] = None
    # the screen's own t (generator screen._dstats): per-trade mean over a day-clustered standard error; pool.csv all_day_t
    se = float(np.sqrt(((s - n * out["avg"]) ** 2).sum()) / n.sum())
    out["t_trade"] = float(out["avg"] / se) if se > 0 else None
    out["best_date"] = None if dates is None else str(np.asarray(dates)[o[0]])
    return out


def label(full, ex, n_in):
    if full is None or full <= 0:
        return "NEVER POSITIVE"
    if n_in == 0:
        return "NOT AFFECTED"
    if ex is None or ex <= 0:
        return "FLIPS"
    return "KEEPS" if ex >= 0.5 * full else "SHRINKS"


def r(x, k=4):
    return None if x is None or (isinstance(x, float) and not np.isfinite(x)) else round(float(x), k)


def main():
    D = pd.read_csv(RES / "pool_days.csv.gz", dtype={"date": str})
    panel = pd.read_csv(RES / "panel_days.csv", dtype={"date": str})
    pool = pd.read_csv(REPO / "research/gen_pool_1222/pool.csv")
    assert len(pool) == 200 and D.pool_id.nunique() == 200
    assert not ((D.date >= LOCK[0]) & (D.date <= LOCK[1])).any(), "locked block rows in the input"
    assert (D.n == D.n_lr8).all(), "LR8 missing on some trades"
    assert set(W) <= set(panel.date) and set(D.date) <= set(panel.date)
    S2 = sorted(d for d in panel.date if d.startswith("2025-04"))
    assert len(S2) == 21 and set(W) <= set(S2)
    wins = {"W": set(W), "S1": set(S1), "S2": set(S2)}
    D["inW"], D["inS1"], D["inS2"] = D.date.isin(wins["W"]), D.date.isin(wins["S1"]), D.date.isin(wins["S2"])
    assert (D.loc[D.inS2, "split"] == "train").all()

    rows = []
    for q in pool.itertuples():
        g = D[D.pool_id == q.pool_id].sort_values("date")
        row = {"pool_id": q.pool_id, "side": q.side, "window": q.window, "geom": q.geom,
               "mechanism_class": q.mechanism_class, "mechanism_quality": q.mechanism_quality,
               "pool_all_n": int(q.all_n), "pool_all_exp_r": q.all_exp_r}
        for b, (sc, nc) in BASES.items():
            scopes = {"full": g, "exW": g[~g.inW], "exS1": g[~g.inS1], "exS2": g[~g.inS2]}
            st = {k: stats(v[nc].values, v[sc].values, v.date.values) for k, v in scopes.items()}
            for k, v in st.items():
                row.update({f"{b}_{k}_n": v["n"], f"{b}_{k}_days": v["days"], f"{b}_{k}_avg": r(v["avg"], 5),
                            f"{b}_{k}_eqday": r(v["eqday"], 5), f"{b}_{k}_tot": r(v["tot"], 3),
                            f"{b}_{k}_wo_best": r(v["wo1"], 5), f"{b}_{k}_wo_top2": r(v["wo2"], 5),
                            f"{b}_{k}_best_share": r(v["share"], 3), f"{b}_{k}_day_t": r(v["t"], 2),
                            f"{b}_{k}_t_pertrade_clustered": r(v["t_trade"], 2),
                            f"{b}_{k}_best_date": v["best_date"]})
            full = st["full"]["avg"]
            for wn, col in (("W", "inW"), ("S1", "inS1"), ("S2", "inS2")):
                ins = g[g[col]]
                n_in, r_in = int(ins[nc].sum()), float(ins[sc].sum())
                ex = st[f"ex{wn}"]["avg"]
                row[f"{b}_label_{wn}"] = label(full, ex, n_in)
                row[f"{b}_{wn}_n_in"] = n_in
                row[f"{b}_{wn}_days_in"] = int(len(ins))
                row[f"{b}_{wn}_r_in"] = r(r_in, 3)
                row[f"{b}_{wn}_avg_in"] = r(r_in / n_in, 5) if n_in else None
                row[f"{b}_{wn}_share_of_tot"] = r(r_in / st["full"]["tot"], 3) if st["full"]["tot"] > 0 else None
                row[f"{b}_{wn}_ratio_ex_to_full"] = r(ex / full, 3) if (full and full > 0 and ex is not None) else None
                row[f"{b}_best_day_in_{wn}"] = bool(st["full"]["best_date"] in wins[wn])
                # train-only (tier-1 re-check)
                tr = g[(g.split == "train") & ~g[col]]
                row[f"{b}_train_ex{wn}_n"] = int(tr[nc].sum())
                row[f"{b}_train_ex{wn}_avg"] = r(tr[sc].sum() / tr[nc].sum(), 5) if tr[nc].sum() else None
            tr, va = g[g.split == "train"], g[g.split == "valid"]
            row[f"{b}_train_n"], row[f"{b}_train_avg"] = int(tr[nc].sum()), r(tr[sc].sum() / tr[nc].sum(), 5)
            row[f"{b}_valid_n"], row[f"{b}_valid_avg"] = int(va[nc].sum()), r(va[sc].sum() / va[nc].sum(), 5)
            gw = g[g.inW].set_index("date")
            for d in W:
                row[f"{b}_r_{d[5:]}"] = r(float(gw[sc].get(d, 0.0)), 3)
            if b == "lr8":
                for d in W:
                    row[f"n_{d[5:]}"] = int(gw[nc].get(d, 0))
            wr = {d: float(gw[sc].get(d, 0.0)) for d in W}
            top = max(wr, key=lambda d: wr[d])
            row[f"{b}_W_top_day"] = top if (len(gw) and wr[top] > 0) else None
            pos = sum(v for v in wr.values() if v > 0)
            row[f"{b}_W_top_day_share_of_W_gains"] = r(wr[top] / pos, 3) if pos > 0 else None
            row[f"{b}_W_carried_by"] = ";".join(f"{d[5:]}:{wr[d]:+.1f}" for d in sorted(wr, key=lambda d: -wr[d])
                                                if wr[d] > 0)
        rows.append(row)
    R = pd.DataFrame(rows)
    assert ((R.scr_full_t_pertrade_clustered - pool.all_day_t.values).abs() < 0.011).all(), "screen t not reproduced"
    assert (R.scr_full_n == R.pool_all_n).all() and ((R.scr_full_avg - R.pool_all_exp_r).abs() < 1e-4).all()
    R.to_csv(RES / "pool_rescore.csv", index=False)

    ORDER = ["KEEPS", "SHRINKS", "FLIPS", "NEVER POSITIVE", "NOT AFFECTED"]

    def counts(x, col):
        c = x[col].value_counts()
        d = {k: int(c.get(k, 0)) for k in ORDER}
        pos = d["KEEPS"] + d["SHRINKS"] + d["FLIPS"] + d["NOT AFFECTED"]
        aff = d["KEEPS"] + d["SHRINKS"] + d["FLIPS"]
        d["rules"] = int(len(x))
        d["positive_items"] = pos
        d["keep_rate_of_positive_incl_not_affected"] = r((d["KEEPS"] + d["NOT AFFECTED"]) / pos, 3) if pos else None
        d["keep_rate_of_positive_affected_only"] = r(d["KEEPS"] / aff, 3) if aff else None
        return d

    def poolstats(x, b):
        o = {}
        for k in ("full", "exW", "exS1", "exS2"):
            a = x[f"{b}_{k}_avg"].astype(float)
            o[k] = {"mean_avg_r": r(a.mean(), 4), "median_avg_r": r(a.median(), 4), "rules_avg_gt0": int((a > 0).sum()),
                    "pooled_trades": int(x[f"{b}_{k}_n"].sum()), "sum_total_r": r(x[f"{b}_{k}_tot"].sum(), 1),
                    "pooled_avg_r_all_trades": r(x[f"{b}_{k}_tot"].sum() / x[f"{b}_{k}_n"].sum(), 4),
                    "rules_wo_best_gt0": int((x[f"{b}_{k}_wo_best"].astype(float) > 0).sum()),
                    "rules_wo_top2_gt0": int((x[f"{b}_{k}_wo_top2"].astype(float) > 0).sum()),
                    "median_day_t": r(x[f"{b}_{k}_day_t"].astype(float).median(), 2),
                    "rules_day_t_ge2": int((x[f"{b}_{k}_day_t"].astype(float) >= 2).sum()),
                    "rules_eqday_gt0": int((x[f"{b}_{k}_eqday"].astype(float) > 0).sum()),
                    "mean_eqday_avg_r": r(x[f"{b}_{k}_eqday"].astype(float).mean(), 4),
                    "median_eqday_avg_r": r(x[f"{b}_{k}_eqday"].astype(float).median(), 4),
                    "median_t_pertrade_clustered": r(x[f"{b}_{k}_t_pertrade_clustered"].astype(float).median(), 2),
                    "rules_t_pertrade_clustered_ge2": int((x[f"{b}_{k}_t_pertrade_clustered"].astype(float) >= 2).sum())}
        return o

    def window_r(x, b):
        o = {"sum_total_r_full": r(x[f"{b}_full_tot"].sum(), 1)}
        for wn in ("W", "S1", "S2"):
            rin = float(x[f"{b}_{wn}_r_in"].sum())
            o[wn] = {"r_in": r(rin, 1), "trades_in": int(x[f"{b}_{wn}_n_in"].sum()),
                     "share_of_total_r": r(rin / x[f"{b}_full_tot"].sum(), 3),
                     "share_of_trades": r(x[f"{b}_{wn}_n_in"].sum() / x[f"{b}_full_n"].sum(), 4),
                     "rules_with_trades_in": int((x[f"{b}_{wn}_n_in"] > 0).sum()),
                     "rules_best_day_in": int(x[f"{b}_best_day_in_{wn}"].sum())}
        o["by_date"] = {d: {"r": r(x[f"{b}_r_{d[5:]}"].sum(), 1), "trades": int(x[f"n_{d[5:]}"].sum()),
                            "share_of_total_r": r(x[f"{b}_r_{d[5:]}"].sum() / x[f"{b}_full_tot"].sum(), 3),
                            "rules_best_day_here": int((x[f"{b}_full_best_date"] == d).sum())} for d in W}
        return o

    def tier1(x, b):
        o = {"train_avg_gt0_full": int((x[f"{b}_train_avg"] > 0).sum()),
             "valid_avg_gt0": int((x[f"{b}_valid_avg"] > 0).sum()),
             "tier1_full(train>0 and valid>0)": int(((x[f"{b}_train_avg"] > 0) & (x[f"{b}_valid_avg"] > 0)).sum())}
        for wn in ("W", "S1", "S2"):
            a = x[f"{b}_train_ex{wn}_avg"].astype(float)
            o[f"train_avg_gt0_ex{wn}"] = int((a > 0).sum())
            o[f"tier1_ex{wn}(train>0 and valid>0)"] = int(((a > 0) & (x[f"{b}_valid_avg"] > 0)).sum())
            o[f"fail_ex{wn}_that_passed_full"] = int(((a <= 0) & (x[f"{b}_train_avg"] > 0)).sum())
        return o

    SUM = {"note": "Educational only - not financial advice.",
           "source": "2-year screen (generator quick screen, rebuilt; reproduction gate 200/200)",
           "cost_bases": {"lr8": "screen R minus B1 LR8 top-up (PRIMARY, labels)", "scr": "screen's own production cost"},
           "panel_sessions": int(len(panel)), "windows": {"W": W, "S1": S1, "S2": S2},
           "label_rule": "per-trade average; PREREG fixed labels", "rules": 200}
    for b in BASES:
        B = {"labels": {}, "pool": {}, "window_r": {}, "tier1": {}}
        for wn in ("W", "S1", "S2"):
            col = f"{b}_label_{wn}"
            L = {"overall": counts(R, col)}
            for key in ("side", "mechanism_class", "window", "geom", "mechanism_quality"):
                L[f"by_{key}"] = {str(k): counts(v, col) for k, v in R.groupby(key)}
            B["labels"][wn] = L
        groups = {"all": R, "short": R[R.side == "short"], "long": R[R.side == "long"],
                  "positive_full_only": R[R[f"{b}_full_avg"] > 0]}
        for k, v in groups.items():
            B["pool"][k] = poolstats(v, b)
            B["window_r"][k] = window_r(v, b)
            B["tier1"][k] = tier1(v, b)
        B["named"] = {wn: {lab: R.loc[R[f"{b}_label_{wn}"] == lab, "pool_id"].tolist()
                           for lab in ("SHRINKS", "FLIPS", "NEVER POSITIVE", "NOT AFFECTED")} for wn in ("W", "S1", "S2")}
        B["tier1_fail_exW_ids"] = R.loc[(R[f"{b}_train_exW_avg"].astype(float) <= 0) & (R[f"{b}_train_avg"] > 0),
                                        "pool_id"].tolist()
        SUM[b] = B
    x = pd.crosstab(R.lr8_label_W, R.scr_label_W)
    SUM["label_W_lr8_vs_screen"] = {i: {j: int(x.loc[i, j]) for j in x.columns} for i in x.index}

    def named(ids):
        out = []
        for i in ids:
            q = R[R.pool_id == f"POOL1222-{i:03d}"].iloc[0]
            o = {"pool_id": q.pool_id, "side": q.side, "window": q.window, "geom": q.geom,
                 "mechanism_class": q.mechanism_class}
            for b in BASES:
                o[b] = {"label_W": q[f"{b}_label_W"], "label_S1": q[f"{b}_label_S1"], "label_S2": q[f"{b}_label_S2"],
                        "W_trades_in": int(q[f"{b}_W_n_in"]), "W_r_in": r(q[f"{b}_W_r_in"], 2),
                        "W_share_of_total_r": r(q[f"{b}_W_share_of_tot"], 3), "W_carried_by": q[f"{b}_W_carried_by"],
                        "best_day_in_W": bool(q[f"{b}_best_day_in_W"]),
                        "train_avg": r(q[f"{b}_train_avg"]), "train_exW_avg": r(q[f"{b}_train_exW_avg"]),
                        "valid_avg": r(q[f"{b}_valid_avg"])}
                for k in ("full", "exW", "exS1", "exS2"):
                    o[b][k] = {m: (None if pd.isna(q[f"{b}_{k}_{m}"]) else (q[f"{b}_{k}_{m}"] if m == "best_date" else
                                                                            r(q[f"{b}_{k}_{m}"], 4)))
                               for m in ("n", "days", "avg", "eqday", "tot", "wo_best", "wo_top2", "best_share", "day_t",
                                         "t_pertrade_clustered", "best_date")}
            out.append(o)
        return out

    SUM["robust_core"] = named(CORE)
    SUM["six_upday_shorts"] = named(SIX)
    (RES / "pool_summary.json").write_text(json.dumps(SUM, indent=1, default=str) + "\n")

    # ---- console report ----
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 300)
    for b in BASES:
        print(f"\n===== basis {b} =====")
        for wn in ("W", "S1", "S2"):
            print(wn, SUM[b]["labels"][wn]["overall"])
        for key in ("side", "mechanism_class", "window", "geom", "mechanism_quality"):
            print(pd.DataFrame(SUM[b]["labels"]["W"][f"by_{key}"]).T.to_string())
        for k in ("all", "short", "long", "positive_full_only"):
            print(k, "pool:", json.dumps(SUM[b]["pool"][k]))
            print(k, "window_r:", json.dumps(SUM[b]["window_r"][k]))
            print(k, "tier1:", json.dumps(SUM[b]["tier1"][k]))
        print("named:", json.dumps(SUM[b]["named"]["W"]))
        print("tier1 fail exW:", SUM[b]["tier1_fail_exW_ids"])
    print("\nlabel W lr8 (rows) vs screen (cols):\n", x)
    for nm, ids in (("robust core", CORE), ("six up-day shorts", SIX)):
        print(f"\n--- {nm} ---")
        for b in BASES:
            cols = ["pool_id", "side", f"{b}_label_W"] + [f"{b}_{k}_{m}" for k in ("full", "exW") for m in
                                                          ("n", "days", "avg", "eqday", "wo_best", "wo_top2", "best_share",
                                                           "day_t")] + \
                   [f"{b}_W_n_in", f"{b}_W_r_in", f"{b}_W_carried_by", f"{b}_label_S1", f"{b}_exS1_avg", f"{b}_label_S2",
                    f"{b}_exS2_avg", f"{b}_train_exW_avg", f"{b}_valid_avg"]
            print(R[R.pool_id.isin([f"POOL1222-{i:03d}" for i in ids])][cols].to_string(index=False))


if __name__ == "__main__":
    main()
