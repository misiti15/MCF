"""ROUND 10 single scoring run of the frozen configs (PREREG.md, out/configs10.json).
  python final10.py SPLIT prep   fetch (resumable) every quote and tick the frozen configs and their random-entry
                                 controls can need; prints no outcome
  python final10.py SPLIT score  score once -> out/results_SPLIT.json, out/trades_SPLIT.csv.gz, out/score_log.txt
Primary: real NBBO fills (+ the simulated entry order type where a config has one) + LIVE-L non-spread cost.
Secondary: LR8 + spread (no b x w terms).
Strict bar (each split): R > 0 with day-clustered t >= 2.5; >= 60 % green days; >= 70 % green weeks; >= 75 % positive
months; positive mean R on SPY up / down / flat days (+-0.3 % open -> close); best-day share < 20 %; R above the p95
of the random-entry control (same traded names, random decision time in 10:00-11:30, random side, same exit, hedge and
market-order pricing, 200 reps). For a limit-entry config BOTH its own R and its market-entry R must clear that p95.
Days without trades count as not green. SOLID (information): R > 0, t >= 2, >= 55 % green days, >= 60 % green weeks,
annualised Sharpe >= 1.5. Educational only - not financial advice."""
import hashlib, json, sys
import numpy as np, pandas as pd
import r10lib as L, book10 as B, tick10 as TK

HERE = L.HERE
HASHED = ["PREREG.md", "r10lib.py", "data10.py", "feat10.py", "book10.py", "tick10.py", "final10.py", "qfetch10.py",
          "out/configs10.json", "../round9/r9lib.py", "../round6/r6lib.py"]


def verify():
    ok = True
    for line in open(HERE / "PREREG.sha256"):
        h, f = line.split()
        good = hashlib.sha256(open(HERE / f, "rb").read()).hexdigest() == h
        ok &= good
        if not good:
            print("HASH MISMATCH", f)
    return ok


def load(sp):
    CFG = json.load(open(HERE / "out/configs10.json"))
    R = pd.read_parquet(L.DATA / f"rows_{sp}.parquet").reset_index(drop=True)
    return CFG, R


def system(R, cfg):
    M = B.scored(R, cfg["sel"], cfg["K"], cfg["score"])
    return B.select(M, cfg["time"], cfg["N"], cfg["theta"], cfg["agree"], cfg["pair"], cfg.get("sides", "LS"))


def apply_entry(T, X, variant):
    """re-price the stock leg's entry with the simulated order type; 'skip' variants drop unfilled orders."""
    if variant == "MKT":
        return T
    X = X.set_index(["date", "sym", "g", "side"])
    k = pd.MultiIndex.from_arrays([T.date, T.sym, T.g, T.side])
    E = pd.Series(TK.entry_prices(X.reset_index())[variant], index=X.index).reindex(k).to_numpy()
    T = T.copy()
    s = T.side.to_numpy()
    newg = np.where(s > 0, (T.bx - E) / E * 1e4, (E - T.ax) / E * 1e4)
    d = newg - T.gross.to_numpy()
    T["gross"] = newg; T["spread"] = T.spread + d
    T["net"] = T.net + d; T["net_lr8"] = T.net_lr8 + d
    T["R"] = T.net / T.w; T["R_lr8"] = T.net_lr8 / T.w
    T["entry_px"] = E
    return T[np.isfinite(E)].reset_index(drop=True)


def prep(sp):
    CFG, R = load(sp)
    QC = L.QuoteCache(sp)
    keys = set(); ticks = []
    for name, cfg in CFG.items():
        S = system(R, cfg)
        key = pd.Series(list(zip(R.date, R.sym)), index=R.index)
        E = R[key.isin(set(zip(S.date, S.sym)))]
        keys |= B.needed_keys(E, rules=[cfg["rule"]])
        if cfg.get("entry", "MKT") != "MKT":
            ticks.append(S[["date", "sym", "g", "side"]])
    print(sp, "quote keys", len(keys), flush=True)
    QC.ensure(keys)
    if ticks:
        Tk = pd.concat(ticks).drop_duplicates()
        b, a = QC.arrays(Tk.date.to_numpy(), Tk.sym.to_numpy(), Tk.g.to_numpy())
        TK.run(sp, Tk.assign(bd=b, ad=a), "final").to_parquet(L.DATA / f"tick_final_{sp}.parquet")
    print(sp, "prep done", L.STATS)


def solid(s):
    b = {"R>0": s.get("r", -1) > 0, "t>=2": (s.get("t") or -9) >= 2.0,
         "green days>=55%": (s.get("green_days") or 0) >= 0.55, "green weeks>=60%": (s.get("green_weeks") or 0) >= 0.60,
         "Sharpe>=1.5": (s.get("sharpe") or -9) >= 1.5}
    return b, all(b.values())


def score(sp):
    hv = verify()
    log = open(HERE / "out/score_log.txt", "a")
    log.write(f"{pd.Timestamp.now(tz=L.TZ)} scoring {sp} hashes_ok={hv}\n")
    assert hv, "PREREG hashes do not match"
    CUM = json.load(open(HERE / "out/fit_counts.json"))["cumulative_after"]
    CFG, R = load(sp)
    QC = L.QuoteCache(sp)
    X = pd.read_parquet(L.DATA / f"tick_final_{sp}.parquet") if (L.DATA / f"tick_final_{sp}.parquet").exists() else None
    days = sorted(R.date.unique())
    res = {"split": sp, "days": len(days), "first": days[0], "last": days[-1], "configs": {}}
    allT = []
    for name, cfg in CFG.items():
        S = system(R, cfg)
        T0 = B.price(S, QC, cfg["rule"], cfg["pair"])
        T = apply_entry(T0, X, cfg.get("entry", "MKT"))
        s = L.R6.dstats(T, days, "R")
        s2 = L.R6.dstats(T.assign(R=T.R_lr8), days, "R")
        s0 = L.R6.dstats(T0, days, "R")
        re = B.random_entry(R, QC, T0, cfg, 200, seed=10)
        p95 = float(np.percentile(re, 95))
        b, ok = L.R6.strict(s, p95)
        if cfg.get("entry", "MKT") != "MKT":
            b["beats random p95"] = b["beats random p95"] and s0.get("r", -9) > p95
            ok = all(b.values())
        bs, oks = solid(s)
        ds = T.groupby("date").R.sum().reindex(days).fillna(0.0)
        sr = ds.mean() / ds.std(ddof=1) if ds.std(ddof=1) > 0 else float("nan")
        dsr, emax = L.R6.deflated_sharpe(sr, len(ds), CUM, skew=float(ds.skew()), kurt=float(ds.kurt() + 3))
        # random-direction control on the same entries (mid move flips; spread, cost and hedge cost stay)
        rng = np.random.default_rng(10); sc = []
        mm, w = T.mid_move.to_numpy(), T.w.to_numpy()
        for _ in range(200):
            f = rng.choice([-1, 1], len(T))
            sc.append(np.mean((T.net.to_numpy() - T.mid_move.to_numpy() * (1 - f)) / w))
        res["configs"][name] = dict(cfg=cfg, stats=s, stats_lr8=s2, stats_mkt_entry=s0, strict=b, strict_pass=ok,
                                    solid=bs, solid_pass=oks, rand_entry_mean=float(np.mean(re)), rand_entry_p95=p95,
                                    indicator_effect=float(s0.get("r", np.nan) - np.mean(re)),
                                    sign_ctrl_p95=float(np.percentile(sc, 95)),
                                    daily_sr=float(sr), deflated_sharpe=dsr, emax_sr=emax,
                                    mid_R=float(T.mid_R.mean()) if len(T) else None,
                                    spread_R=float((-T.spread / T.w).mean()) if len(T) else None,
                                    cost_R=float(T.cost_R.mean()) if len(T) else None,
                                    hedge_R=float(T.hedge_R.mean()) if len(T) else None,
                                    n_signals=int(len(T0)), fill_rate=float(len(T) / max(1, len(T0))))
        allT.append(T.assign(cfg=name))
        log.write(f"  {name} n={s.get('n')} r={s.get('r')} t={s.get('t')} strict={ok} solid={oks}\n")
        print(name, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items() if k in
                     ("n", "r", "t", "green_days", "green_weeks", "pos_months", "up", "down", "flat", "best_share",
                      "sharpe", "tpd")}, "rand p95", round(p95, 4), "strict", ok, "solid", oks, flush=True)
    json.dump(res, open(HERE / f"out/results_{sp}.json", "w"), indent=1, default=float)
    pd.concat(allT).drop(columns=["ok"], errors="ignore").to_csv(HERE / f"out/trades_{sp}.csv.gz", index=False,
                                                                  float_format="%.5f")
    log.write(f"{pd.Timestamp.now(tz=L.TZ)} done {sp}\n")


if __name__ == "__main__":
    {"prep": prep, "score": score}[sys.argv[2]](sys.argv[1])
