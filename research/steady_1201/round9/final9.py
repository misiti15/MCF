"""ROUND 9 single scoring run of the frozen configs (PREREG.md, out/configs9.json).
  python final9.py SPLIT -> out/results_SPLIT.json, out/trades_SPLIT.csv.gz, appends out/score_log.txt
Primary: LIVE-L non-spread cost on top of the real quoted spread. Secondary: LR8 + spread.
Strict bar (each split): R > 0 with day-clustered t >= 2.5; >= 60 % green days; >= 70 % green weeks; >= 75 % positive
months; positive mean R on SPY up / down / flat days (+-0.3 % open -> close); best-day share < 20 %; R above the p95
of the random-entry control (same in-play names, random decision time in the window, random side, same hold, 200 reps).
SOLID (information): R > 0, t >= 2, >= 55 % green days, >= 60 % green weeks, annualised Sharpe >= 1.5.
Also: random-direction control (same entries, random side), decomposition (in-play random entry vs the system),
deflated Sharpe over the cumulative trial count. Educational only - not financial advice."""
import hashlib, json, math, sys, time
import numpy as np, pandas as pd
import r9lib as L
import book9 as B

HERE = L.HERE
CUM_AFTER = json.load(open(HERE / "out/fit_counts.json"))["cumulative_after"]
HASHED = ["PREREG.md", "r9lib.py", "book9.py", "final9.py", "feat9.py", "pool9.py", "open9.py", "dfeat9.py",
          "daily9.py", "bars9.py", "quotes9.py", "out/configs9.json", "../round6/r6lib.py"]


def verify():
    ok = True
    for line in open(HERE / "PREREG.sha256"):
        h, f = line.split()
        good = hashlib.sha256(open(HERE / f, "rb").read()).hexdigest() == h
        ok &= good
        if not good:
            print("HASH MISMATCH", f)
    return ok


def solid(s):
    b = {"R>0": s.get("r", -1) > 0, "t>=2": (s.get("t") or -9) >= 2.0,
         "green days>=55%": (s.get("green_days") or 0) >= 0.55, "green weeks>=60%": (s.get("green_weeks") or 0) >= 0.60,
         "Sharpe>=1.5": (s.get("sharpe") or -9) >= 1.5}
    return b, all(b.values())


def main(sp):
    hv = verify()
    log = open(HERE / "out/score_log.txt", "a")
    log.write(f"{pd.Timestamp.now(tz=L.TZ)} scoring {sp} hashes_ok={hv}\n")
    assert hv, "PREREG hashes do not match"
    CFG = json.load(open(HERE / "out/configs9.json"))
    R = B.prep(pd.read_parquet(L.DATA / f"rows_{sp}.parquet"))
    days = sorted(R.date.unique())
    res = {"split": sp, "days": len(days), "first": days[0], "last": days[-1], "configs": {}}
    allT = []
    for name, cfg in CFG.items():
        cfg = dict(cfg); cfg["win"] = tuple(cfg["win"])
        if cfg["H"] != "close":
            cfg["H"] = int(cfg["H"])
        T = B.trades(R, cfg)
        s = L.R6.dstats(T, days, "R")
        s2 = L.R6.dstats(T.assign(R=T.R_lr8), days, "R")
        re = B.random_entry(R, T, cfg, 200, seed=9)
        sc = L.R6.sign_control(T, 200, seed=9)
        b, ok = L.R6.strict(s, float(np.percentile(re, 95)))
        bs, oks = solid(s)
        ds = T.groupby("date").R.sum().reindex(days).fillna(0.0)
        sr = ds.mean() / ds.std(ddof=1) if ds.std(ddof=1) > 0 else float("nan")
        dsr, emax = L.R6.deflated_sharpe(sr, len(ds), CUM_AFTER, skew=float(ds.skew()), kurt=float(ds.kurt() + 3))
        res["configs"][name] = dict(cfg={k: (list(v) if isinstance(v, tuple) else v) for k, v in cfg.items()},
                                    stats=s, stats_lr8=s2, strict=b, strict_pass=ok, solid=bs, solid_pass=oks,
                                    rand_entry_mean=float(np.mean(re)), rand_entry_p95=float(np.percentile(re, 95)),
                                    sign_ctrl_p95=sc, indicator_effect=float(s.get("r", np.nan) - np.mean(re)),
                                    daily_sr=float(sr), deflated_sharpe=dsr, emax_sr=emax,
                                    mid_move_bps=float(T.mid_move.mean()) if len(T) else None,
                                    spread_paid_bps=float(-T.spread.mean()) if len(T) else None,
                                    spr_quoted_bps=float(T.spr_bps.mean()) if len(T) else None)
        allT.append(T.assign(cfg=name))
        log.write(f"  {name} n={s.get('n')} r={s.get('r')} t={s.get('t')} strict={ok} solid={oks}\n")
        print(name, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items() if k in
                     ("n", "r", "t", "green_days", "green_weeks", "pos_months", "up", "down", "flat", "best_share",
                      "sharpe", "tpd")}, "rand p95", round(float(np.percentile(re, 95)), 4), "strict", ok, "solid", oks,
              flush=True)
    # selection-effect baselines: random entry (window 09:45-15:00, random side) on in-play top-10 comp vs base names
    base = {}
    rng = np.random.default_rng(5)
    key = pd.Series(list(zip(R.date, R.sym)), index=R.index)
    for H in (60, "close"):
        for grp, msk in (("inplay_comp10", key.isin(B.topk(R, "comp", 10))), ("base", R.kind == "base")):
            D = R[msk & np.isfinite(R[f"gL_{H}"]) & np.isfinite(R[f"gS_{H}"])]
            D = D.sample(frac=1, random_state=5).drop_duplicates(["date", "sym"])
            D = D.assign(side=np.where(rng.random(len(D)) < 0.5, 1, -1))
            T = B.price(D, H)
            base[f"{grp}|{H}"] = dict(n=len(T), r=float(T.R.mean()), cost_R=float((T.cost / T.w).mean()),
                                      spread_R=float((-T.spread / T.w).mean()),
                                      absmid_R=float((T.mid_move.abs() / T.w).mean()), w_bps=float(T.w.mean()),
                                      spr_bps=float(T.spr_bps.mean()))
    res["selection_baseline"] = base
    json.dump(res, open(HERE / f"out/results_{sp}.json", "w"), indent=1, default=float)
    pd.concat(allT).to_csv(HERE / f"out/trades_{sp}.csv.gz", index=False, float_format="%.4f")
    log.write(f"{pd.Timestamp.now(tz=L.TZ)} done {sp}\n")


if __name__ == "__main__":
    main(sys.argv[1])
