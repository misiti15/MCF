"""KQ-07 integration, part 1 (before the HOLDOUT): cross-check of the three analysts' placebo calibrations and the
SELECT pick for bar (a). Educational only - not financial advice.

Source: Live, LR8 after costs, redrawn DEV sessions only (idx 0..39, 2026-10-06..12-01, before ARENA 12-02).
Reads only files in results/ written by the analysts. Reads SELECT rows only for the pick; no EVAL row is used for
the pick; no HOLDOUT row is read (the panel is not opened here).

  PYTHONDONTWRITEBYTECODE=1 python3 research/kestrel/runs/2026-12-31-KQ-changepoint-decay/code/int_freeze.py
Writes results/crosscheck.json and results/select.csv.
"""
import json
from pathlib import Path
import numpy as np, pandas as pd

RES = Path(__file__).resolve().parent.parent / "results"
ANCHOR = "B-ROLLZ10"
OUTSIDE = ["A-CUS-S-k025", "A-CUS-S-k050", "A-CUS-F-k025", "A-CUS-F-k050", "A-PH-d025", "A-PH-d050",
           "B-BOC-l20-L5", "B-BOC-l20-L10", "B-BOC-l60-L5", "B-BOC-l60-L10", "B-SR-d05", "B-SR-d10"]
BASE = ["B-ROLL5", "B-ROLL10", "B-ROLL20", "B-ROLLZ5", "B-ROLLZ10", "B-ROLLZ20", "B-CUM", "B-FOOT"]


def main():
    out = {"note": "Educational only - not financial advice. Live, LR8 after costs, redrawn DEV sessions (idx 0..39). "
                   "Agreement needed (PREREG 8): world-check values to 1e-9, anchor threshold within 1%, rate within 0.5 points."}
    # 1. worlds
    w = {n: pd.read_csv(RES / f).sort_values(["series", "world"]).reset_index(drop=True)
         for n, f in (("A", "world_check.csv"), ("B", "b_world_check.csv"), ("C", "c_world_check.csv"))}
    num = [c for c in w["A"].columns if c not in ("series", "world")]
    out["world_check"] = {n: dict(rows=len(w[n]), same_keys=bool((w[n][["series", "world"]].values == w["A"][["series", "world"]].values).all()),
                                  max_abs_diff_vs_A=float(np.abs(w[n][num].values - w["A"][num].values).max())) for n in "BC"}
    # 2. anchor thresholds and CONFIRM rates, every series type and alpha
    T = {n: pd.read_csv(RES / f"thresholds_{n}.csv") for n in "ABC"}
    bj = json.loads((RES / "b_anchor.json").read_text())
    rows = []
    for st in ("X1", "X2"):
        for al in (0.05, 0.10, 0.20):
            r = dict(series_type=st, alpha=al)
            for n in "AC":
                t = T[n][(T[n].config == ANCHOR) & (T[n].series_type == st) & np.isclose(T[n].alpha, al)].iloc[0]
                r[f"thr_{n}"] = float(t.threshold); r[f"far_confirm_{n}"] = float(t.far_confirm)
            if st == "X1" and al == 0.10:
                r["thr_B"] = bj["cal_threshold"]; r["far_confirm_B"] = bj["far_confirm"]
            thr = [v for k, v in r.items() if k.startswith("thr_")]; far = [v for k, v in r.items() if k.startswith("far_")]
            r["thr_rel_spread"] = (max(thr) - min(thr)) / min(thr); r["far_spread_points"] = 100 * (max(far) - min(far))
            r["ok"] = bool(r["thr_rel_spread"] <= 0.01 and r["far_spread_points"] <= 0.5)
            rows.append(r)
    out["anchor"] = rows
    # 3. anchor per-series RMD20 on the planted worlds: three codes, same worlds, same threshold
    S = {n: pd.read_csv(RES / f"blockS_series_{n}.csv") for n in "ABC"}
    key = ["series_type", "alpha", "plant", "tau", "world_set", "series"]
    for n in S:
        S[n]["alpha"] = S[n].alpha.round(2)
        S[n]["plant"] = S[n].plant.astype(str)
        late = S[n].plant.str.contains("late") | ((S[n].tau == 36) & ~S[n].plant.str.contains("late"))
        S[n].loc[late, "plant"] = "step-0.40_late"
    an = {n: S[n][S[n].config == ANCHOR][key + ["rmd20", "n_valid"]] for n in S}
    cmp_ = []
    for a, b in (("A", "B"), ("A", "C"), ("B", "C")):
        m = an[a].merge(an[b], on=key, suffixes=("_1", "_2"))
        cmp_.append(dict(pair=a + b, rows=len(m), max_abs_rmd20_diff=float((m.rmd20_1 - m.rmd20_2).abs().max()),
                         max_abs_nvalid_diff=float((m.n_valid_1 - m.n_valid_2).abs().max())))
    out["anchor_rmd20_per_series"] = cmp_
    # 4. analyst C's re-implementation of the two outside primaries against the owners (10%)
    cc = []
    for own, cfg in (("A", "A-CUS-S-k025"), ("B", "B-BOC-l60-L10")):
        o = S[own][(S[own].config == cfg) & (S[own].alpha == 0.10) & (S[own].series_type == "X1")][key + ["rmd20"]]
        c = S["C"][(S["C"].config == cfg + "@a10")].copy(); c["alpha"] = 0.10
        m = o.merge(c[key + ["rmd20"]], on=key, suffixes=("_own", "_C"))
        to = T[own][(T[own].config == cfg) & (T[own].series_type == "X1") & np.isclose(T[own].alpha, 0.10)].iloc[0]
        cj = json.loads((RES / "thresholds_C.json").read_text())["outside_reimplementation_by_C"]
        cc.append(dict(config=cfg, owner=own, owner_threshold=float(to.threshold), owner_far_confirm=float(to.far_confirm),
                       C_copy=cj.get(cfg, cj) if isinstance(cj, dict) else str(cj), rows=len(m),
                       max_abs_rmd20_diff=float((m.rmd20_own - m.rmd20_C).abs().max()) if len(m) else None))
    out["outside_primaries_C_copy_vs_owner"] = cc
    # 5. every configuration: matchable (7-13% CONFIRM) and even-ness at 10% on X1
    allT = pd.concat([T[n].assign(analyst=n) for n in "ABC"])
    t10 = allT[np.isclose(allT.alpha, 0.10) & (allT.series_type == "X1") & ~((allT.config == ANCHOR) & (allT.analyst != "C"))]
    t10 = t10.assign(in_band=t10.far_confirm.between(0.07, 0.13), uneven_calc=(t10.far_p90 > 0.25).astype(int))
    out["x1_alpha10"] = t10[["analyst", "config", "threshold", "far_confirm", "far_p90", "in_band", "uneven_calc"]].to_dict("records")
    assert len(t10) == 20, len(t10)
    # 6. the pick, SELECT worlds only (PREREG 3, 6): step -0.40R at tau 26, X1, alpha 10%; ties -> id that sorts first
    sel = []
    for n in "ABC":
        b = pd.read_csv(RES / f"blockS_{n}.csv")
        b = b[(b.world_set == "SELECT") & (b.series_type == "X1") & np.isclose(b.alpha, 0.10) & (b.plant == "step-0.40") & (b.tau == 26)]
        for r in b.itertuples():
            if r.config in OUTSIDE + BASE and not (r.config == ANCHOR and n != "C"):
                q = t10[t10.config == r.config].iloc[0]
                sel.append(dict(config=r.config, analyst=n, group="baseline" if r.config in BASE else "outside",
                                rmd20_select=r.rmd20, pd20_select=r.pd20, far_confirm=q.far_confirm, far_p90=q.far_p90,
                                matchable=int(q.in_band), uneven=int(q.uneven_calc), eligible=int(q.in_band and not q.uneven_calc)))
    sel = pd.DataFrame(sel).sort_values(["group", "rmd20_select", "config"]).reset_index(drop=True)
    assert len(sel) == 20 and sel.config.is_unique
    sel["picked"] = 0
    for g in ("baseline", "outside"):
        e = sel[(sel.group == g) & (sel.eligible == 1)].sort_values(["rmd20_select", "config"])
        sel.loc[e.index[0], "picked"] = 1
    sel.to_csv(RES / "select.csv", index=False, float_format="%.6g")
    out["picked"] = {g: sel[(sel.group == g) & (sel.picked == 1)].config.iloc[0] for g in ("baseline", "outside")}
    out["agree"] = bool(all(v["same_keys"] and v["max_abs_diff_vs_A"] <= 1e-9 for v in out["world_check"].values())
                        and all(r["ok"] for r in rows))
    (RES / "crosscheck.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: v for k, v in out.items() if k != "x1_alpha10"}, indent=1, default=str))
    print(sel.to_string())


if __name__ == "__main__":
    main()
