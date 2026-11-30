"""LOCKIN-1130 Part 2 scoring on the 2-year bench (PREREG.md): 11 lock mechanics on the base Primary book, each with
C1 same-day random control, C2 constant size cut, C3 first-N / fixed-clock path control. FIT / CHECK / T2; locked block
never read. Usage: python bench_score.py BUILD_DIR OUTDIR. Educational only - not financial advice."""
import json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import Lots, M0, M1  # noqa: E402
import mechanics as MC  # noqa: E402
from bench_base import load, P4  # noqa: E402

B, OUT = sys.argv[1], sys.argv[2]
C = load(); PC = np.load(f"{B}/pc.npy", mmap_mode="r"); PA = np.load(f"{B}/pa.npy", mmap_mode="r")
Z = np.load(f"{B}/base.npz"); TAKEN = Z["taken"]; CURVE = dict(zip(Z["dates"], Z["curve"].astype(float)))
PER = C.groupby("date").per.first()
DAYR = pd.Series({d: CURVE[d][-1] for d in CURVE})
SD = float(DAYR[PER.reindex(DAYR.index) == "FIT"].std())
X25, X50 = 0.25 * SD, 0.5 * SD
NDRAW_E, NDRAW_X = 200, 50
CLOCKS = list(range(600, 956, 5))
CFG = {
    "L1-k0.25": ("entry", MC.L1, X25), "L1-k0.5": ("entry", MC.L1, X50),
    "L2-k0.25": ("exit_be", MC.L2, X25), "L2-k0.5": ("exit_be", MC.L2, X50),
    "L3-k0.25-50": ("exit_flat", MC.L3, X25),
    "T1-1015": ("exit_win", MC.T1, 615), "T1-1100": ("exit_win", MC.T1, 660),
    "P1": ("partial", MC.P1, None),
    "H1": ("entry", MC.H1, X25), "H2": ("entry_w", MC.H2, None), "S1": ("entry", MC.S1, X25),
}


def day_job(d):
    rng = np.random.default_rng(abs(hash(d)) % (2 ** 32))
    g = C[C.date == d]; ix = np.flatnonzero(TAKEN[g.index.to_numpy()])
    L = Lots(g, PC, PA); T = ix  # taken lot positions within the day (sorted by em)
    cu = CURVE[d]; base = L.r[T]; si = L.si[T]
    out = {"date": d, "base": float(base.sum()), "peak": float(cu.max()), "lots": len(T),
           "lm": float(np.sum(L.xm[T] - L.em[T])), "bset": np.bincount(si, weights=base, minlength=4)}
    # C3 entry: first-N caps (rank by em order) ; C3 exit: flatten all at fixed clocks
    cs = np.cumsum(base[::-1])[::-1] if len(T) else np.zeros(0)
    out["capR"] = np.array([-(cs[n] if n < len(T) else 0.0) for n in range(0, 121)])
    out["capN"] = np.array([max(len(T) - n, 0) for n in range(0, 121)])
    fx = []
    for tc in CLOCKS:
        R, w, xm = MC.act_flatten(L, T, tc)
        fx.append((R.sum() - base.sum(), out["lm"] - MC.lotmin(L, T, xm)))
    out["clkR"], out["clkLM"] = np.array(fx).T if fx else (np.zeros(len(CLOCKS)), np.zeros(len(CLOCKS)))
    minutes = np.arange(int(L.em[T].min()), int(L.xm[T].max())) if len(T) else np.array([])
    for name, (kind, fn, par) in CFG.items():
        (R, w, xm), t = fn(L, T, cu, par)
        res = {"R": float(R.sum()), "dset": np.bincount(si, weights=R - base, minlength=4), "nrem": int((w == 0).sum()),
               "wrem": float((1 - w).sum()), "lm": MC.lotmin(L, T, xm), "fired": t is not None and kind != "exit_win",
               "wincut": int(((base >= 1.0) & (R < 1.0 - 1e-9)).sum()), "win": int((base >= 1.0).sum())}
        if kind == "exit_win":
            res["fired"] = bool(len(T)) and bool(np.any((L.em[T] <= par) & (L.xm[T] > par + 1)))
        draws = np.zeros(NDRAW_E if kind.startswith("entry") else NDRAW_X)
        if len(T) and kind == "entry" and res["nrem"]:
            for j in range(len(draws)):
                draws[j] = -base[rng.choice(len(T), res["nrem"], replace=False)].sum()
        elif len(T) and kind == "entry_w" and res["wrem"] > 0:
            nh = int(round(res["wrem"] / 0.5))
            for j in range(len(draws)):
                draws[j] = -0.5 * base[rng.choice(len(T), nh, replace=False)].sum()
        elif len(T) and kind in ("exit_be", "exit_flat") and res["fired"] and len(minutes):
            act = MC.act_be if kind == "exit_be" else MC.act_flatten
            for j in range(len(draws)):
                Rr, _, _ = act(L, T, int(rng.choice(minutes)))
                draws[j] = Rr.sum() - base.sum()
        elif len(T) and kind == "exit_win" and len(minutes):
            for j in range(len(draws)):
                Rr, _, _ = MC.act_flatten(L, T, int(rng.choice(minutes)), winners_only=0.5)
                draws[j] = Rr.sum() - base.sum()
        elif len(T) and kind == "partial":
            # random-time half-off: each lot P1 touched gets half off at a random minute of its life (stop to BE after)
            touched = [i for i, k in enumerate(T) if abs(R[i] - base[i]) > 1e-12]
            for j in range(len(draws)):
                Rr = base.copy()
                for i in touched:
                    k = T[i]; life = max(L.xm[k] - L.em[k] - 1, 1)
                    tt = L.em[k] + int(rng.integers(0, life))
                    v1 = L.mark_at(k, tt + 1)
                    v2, _ = MC._be_scan(L, k, tt + 1, 0.0) if L.mark_at(k, tt + 1) > 0 else (L.r[k], 0)
                    Rr[i] = 0.5 * v1 + 0.5 * v2
                draws[j] = Rr.sum() - base.sum()
        res["draws"] = draws
        out[name] = res
    return out


def tstat(x):
    x = np.asarray(x, float)
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std(ddof=1) > 0 else np.nan


def score(rows):
    D = pd.DataFrame({"date": [r["date"] for r in rows]}); D["per"] = D.date.map(PER)
    out, setrows = [], []
    for p in ("FIT", "CHECK", "T2"):
        ix = np.flatnonzero(D.per == p); rr = [rows[i] for i in ix]; nd = len(rr)
        base = np.array([r["base"] for r in rr]); peak = np.array([r["peak"] for r in rr])
        lots = np.array([r["lots"] for r in rr]); lm = np.array([r["lm"] for r in rr])
        capR = np.array([r["capR"] for r in rr]); capN = np.array([r["capN"] for r in rr])
        clkR = np.array([r["clkR"] for r in rr]); clkLM = np.array([r["clkLM"] for r in rr])
        pkd = peak >= X25 - 1e-12
        for name, (kind, fn, par) in CFG.items():
            new = np.array([r[name]["R"] for r in rr]); dd = new - base
            draws = np.array([r[name]["draws"][:NDRAW_X] if not kind.startswith("entry") else r[name]["draws"] for r in rr])
            tot_draw = draws.sum(0); nrem = sum(r[name]["nrem"] for r in rr); wrem = sum(r[name]["wrem"] for r in rr)
            if kind.startswith("entry"):
                f = 1 - wrem / lots.sum()
                need = nrem if kind == "entry" else wrem
                k = int(np.argmin([abs((capN[:, 0] - capN[:, n]).sum() - need) for n in range(121)]))
                c3 = capR[:, k]; c3lab = f"first-N N={k}"
            else:
                lmn = np.array([r[name]["lm"] for r in rr]); f = lmn.sum() / lm.sum()
                rem = lm.sum() - lmn.sum()
                k = int(np.argmin([abs(clkLM[:, j].sum() - rem) for j in range(len(CLOCKS))]))
                c3 = clkR[:, k]; c3lab = f"flat@{CLOCKS[k] // 60}:{CLOCKS[k] % 60:02d}"
            c2 = (f - 1) * base
            rnd_red = np.array([((base + draws[:, j]) <= 0).sum() for j in range(draws.shape[1])])
            rnd_pk = np.array([(base + draws[:, j])[pkd].mean() for j in range(draws.shape[1])]) if pkd.any() else np.zeros(1)
            w5b = np.sort(base)[:5].sum(); w5n = np.sort(new)[:5].sum()
            best = dd.max() / dd.sum() if dd.sum() > 0 else np.nan
            wc = sum(r[name]["wincut"] for r in rr); wn = sum(r[name]["win"] for r in rr)
            dset = np.sum([r[name]["dset"] for r in rr], axis=0)
            out.append(dict(cfg=name, per=p, days=nd, fired=int(sum(r[name]["fired"] for r in rr)),
                            base_Rday=base.mean(), new_Rday=new.mean(), dRday=dd.mean(), t=tstat(dd),
                            c1_pct=float((tot_draw < dd.sum()).mean() * 100), c1_dRday=tot_draw.mean() / nd,
                            c2_dRday=c2.mean(), c3_dRday=c3.mean(), c3=c3lab, expo=f,
                            best_share=best, dR_wo_best=(dd.sum() - dd.max()) / nd,
                            red_b=int((base <= 0).sum()), red_n=int((new <= 0).sum()), red_c1_p5=float(np.percentile(rnd_red, 5)),
                            red_c1_mean=float(rnd_red.mean()), green_b=int((base > 0).sum()), green_n=int((new > 0).sum()),
                            green_avg_b=base[base > 0].mean(), green_avg_n=new[new > 0].mean() if (new > 0).any() else np.nan,
                            w5_b=w5b, w5_n=w5n, Rweek_b=5 * base.mean(), Rweek_n=5 * new.mean(),
                            pkdays=int(pkd.sum()), pkclose_b=base[pkd].mean(), pkclose_n=new[pkd].mean(), pkclose_c1=rnd_pk.mean(),
                            pkgreen_b=int((base[pkd] > 0).sum()), pkgreen_n=int((new[pkd] > 0).sum()),
                            lots_removed=nrem, wincut=wc, winners=wn,
                            set_better=int((dset > 1e-9).sum()), set_worse=int((dset < -1e-9).sum())))
            for s in range(4):
                setrows.append(dict(cfg=name, per=p, setup=P4[s], base=np.sum([r["bset"][s] for r in rr]), dR=dset[s]))
    return pd.DataFrame(out), pd.DataFrame(setrows)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    dates = sorted(CURVE)
    with Pool(3) as p:
        rows = list(p.imap(day_job, dates, chunksize=4))
    R, S = score(rows)
    R.to_csv(f"{OUT}/bench_mech.csv", index=False); S.to_csv(f"{OUT}/bench_mech_setups.csv", index=False)
    json.dump({"fit_sd": SD, "X25": X25, "X50": X50}, open(f"{OUT}/bench_X.json", "w"))
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 50)
    cols = ["cfg", "per", "fired", "dRday", "t", "c1_pct", "c1_dRday", "c2_dRday", "c3_dRday", "c3", "best_share", "red_b",
            "red_n", "red_c1_p5", "w5_b", "w5_n", "pkclose_b", "pkclose_n", "pkclose_c1", "wincut", "winners", "set_better", "set_worse"]
    txt = f"FIT daily sd {SD:.2f}R  X(k0.25) {X25:.2f}R  X(k0.5) {X50:.2f}R\n\n" + R[cols].round(2).to_string(index=False)
    txt += "\n\nper setup dR (R):\n" + S.pivot_table(index=["cfg", "setup"], columns="per", values="dR").round(1).to_string()
    open(f"{OUT}/bench_mech_out.txt", "w").write(txt + "\n\nEducational only - not financial advice.\n"); print(txt)
