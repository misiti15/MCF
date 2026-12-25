"""A10 build 3: score every spec on 2-year screen days THROUGH 2026-10-07 only; write specs.parquet and compare with the run
files. Educational only - not financial advice."""
import json, pickle
import numpy as np, pandas as pd
from panel import END_SCREEN, PANEL, SC, Panel, run_files


def main():
    P = Panel(lambda d: d <= END_SCREEN)
    assert P.days[P.day_ok].max() == END_SCREEN
    print("screen sessions", P.n_days, P.n_days_split, flush=True)
    raw = pickle.load(open(PANEL / "specs_raw.pkl", "rb"))
    specs = {k: s for _, k, s, _, _ in raw}
    res = {r["key"]: r for r in SC.screen(P, list(specs.values()), workers=4, log=lambda m: print(m, flush=True) if m[8:].split("/")[0].endswith("000") else None)}
    runs = {r: d for r, d, _ in run_files()}
    rows = []
    for run, k, s, how, inreg in raw:
        d, x = runs[run], res[k]
        top = {f["key"]: f for f in d["top50_finalists"]}.get(k)
        pk = {p["screen"]["key"]: p for p in d["picks"]}.get(k)
        so = (top or {}).get("skipped_overlap")
        rows.append(dict(run=run, key=k, name=pk and pk["name"], side=s.side, window=s.window, geom=s.geom,
                         context=next(f"{c[0]} {c[1]} {c[2]:g}" for c in s.conds if c[0] in ("spy_fo", "qqq_fo", "breadth", "breadth_open")),
                         min_adv=s.min_adv, conds=json.dumps(s.canon()["conds"]), family=s.family(), how=how, in_registry=inreg,
                         lab_seed=how == "lab seed", screened=inreg, screen_sessions_logged=RUN_DAYS[run],
                         screen_end_inferred=ENDS[RUN_DAYS[run]],
                         rankable=x["score"] is not None, tier1=x["tier1"] and x["score"] is not None, score=x["score"],
                         per_day=x["per_day"], exp_up=x["exp_up"], exp_down=x["exp_down"],
                         excess_train=x["excess_train"], excess_valid=x["excess_valid"],
                         **{f"{p}_{q}": x[p][q] for p in ("train", "valid", "all") for q in ("n", "exp_r", "t", "win", "days")},
                         in_top50=top is not None, file_tier1=(top["tier1"] if top else False), file_score=top and top["score"],
                         file_train_n=top and top["train"]["n"], file_train_exp=top and top["train"]["exp_r"],
                         file_valid_n=top and top["valid"]["n"], file_valid_exp=top and top["valid"]["exp_r"],
                         overlap_skipped=so is not None, overlap_with=(so[0] if so else pk and pk["screen"]["overlap_with"]),
                         max_overlap=(so[1] if so else pk and pk["screen"]["max_overlap"]), picked=pk is not None))
    f = pd.DataFrame(rows)
    f["_o"] = np.where(f.in_registry & f.rankable, 0, 1)
    f = f.sort_values(["run", "_o", "tier1", "score", "all_n"], ascending=[True, True, False, False, False], kind="stable")
    f["rank"] = f.groupby("run").cumcount() + 1
    f.loc[f._o == 1, "rank"] = np.nan
    f["file_rank"] = f["key"].map({x["key"]: i + 1 for d in runs.values() for i, x in enumerate(d["top50_finalists"])})
    f = f.drop(columns="_o").reset_index(drop=True)
    f.to_parquet(PANEL / "specs.parquet", index=False)
    print("SCORE-OK", len(f), flush=True)
    c = []
    for r, g in f[f.in_registry].groupby("run"):
        d, t = runs[r], g[g.in_top50]
        ft = set(t[t.file_tier1].key)
        c.append(dict(run=r, sessions=RUN_DAYS[r], n_scored=len(g), rankable=int(g.rankable.sum()), rankable_file=d["n_scored"],
                      tier1=int(g.tier1.sum()), tier1_file=d["n_tier1"], tier1_both=len(ft & set(g[g.tier1].key)),
                      top50_both=int((t["rank"] <= 50).sum()),
                      train_n_same=float((t.train_n == t.file_train_n).mean()), train_n_med_diff=float((t.train_n / t.file_train_n - 1).abs().median()),
                      train_exp_absdiff_med=float((t.train_exp_r - t.file_train_exp).abs().median()), train_exp_absdiff_max=float((t.train_exp_r - t.file_train_exp).abs().max()),
                      valid_n_ratio_med=float((t.valid_n / t.file_valid_n).median()),
                      valid_exp_absdiff_med=float((t.valid_exp_r - t.file_valid_exp).abs().median())))
    c = pd.DataFrame(c)
    c.to_csv(PANEL / "compare.csv", index=False)
    print(c.round(4).to_string())


# last session the run saw, if its extra sessions follow 10-07 without gaps (192 sessions of 2026 end on 10-07)
ENDS = {426: "2026-10-07", 446: "2026-11-04", 466: "2026-12-03"}


def _days():
    """Sessions the run really screened: trades / trades-per-day of its picks and finalists."""
    out = {}
    for r, d, _ in run_files():
        v = [(f["train"]["n"] + f["valid"]["n"]) / f["per_day"] for f in d["top50_finalists"] if f["per_day"] > 5]
        out[r] = int(round(np.median(v)))
    return out


RUN_DAYS = _days()
if __name__ == "__main__":
    main()
