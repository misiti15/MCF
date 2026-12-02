"""Score the frozen finalists of PREREG.md once on CHECK and T2 (FIT shown for reference). LIVE-L both legs = the pass bar;
LR8 + quoted spread alongside. Random-side control (500 draws: each trade's side flipped by coin, same exit rule) and
random-entry control (200 draws: each trade replaced by a random event of the same family on the same date, same exit
rule, random side). Deflated Sharpe over the cumulative config count. Educational only - not financial advice."""
import sys, os, json, math
import numpy as np, pandas as pd
from statistics import NormalDist
_N = NormalDist()


class norm:
    cdf = staticmethod(_N.cdf); ppf = staticmethod(_N.inv_cdf)


def skew(s):
    s = np.asarray(s, float); return float(((s - s.mean()) ** 3).mean() / s.std() ** 3)


def kurtosis(s, fisher=False):
    s = np.asarray(s, float); return float(((s - s.mean()) ** 4).mean() / s.std() ** 4) - (3 if fisher else 0)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evlib as V
from search import prims, bases

HERE = os.path.dirname(os.path.abspath(__file__))
FIN = json.load(open(HERE + "/finalists.json"))
NTRIALS = FIN["cumulative_configs"]
SPYD = pd.read_parquet(V.N.ND + "/spy_daily.parquet").set_index("date").day_ret
rng = np.random.default_rng(20261202)


def select(F, fam, cfg):
    if cfg["base"] == "custom":
        base = (np.abs(F.zo.values) >= cfg["zo"]) & np.isin(F.t.values, cfg["t"])
    else:
        base = dict(bases(F, fam))[cfg["base"]].copy()
    P = prims(F, fam); flat = {o: m for d in P.values() for o, m in d.items()}
    for o in [x for x in cfg["filt"].split("+") if x]:
        base &= flat[o]
    return base


def keep_rows(F, mask, v):
    sym = F.sym.values; day = F.date.values; t = F.t.values; x = F[f"x{v}"].values
    o = np.lexsort((t, day, sym)); keep = np.zeros(len(F), bool); ls = ld = None; lx = -1
    for i in o:
        if not mask[i]:
            continue
        if sym[i] != ls or day[i] != ld:
            ls, ld, lx = sym[i], day[i], -1
        if t[i] + 1 >= lx:
            keep[i] = True; lx = x[i]
    return np.where(keep)[0]


def netR(F, idx, v, fam, model="LIVE-L"):
    KS = V.FAM[fam][0]; key = V.variants(fam)[v]
    CM = V.cost_matrix(F.iloc[idx].reset_index(drop=True), model=model, fam=fam, only={v})[:, v]
    w = KS[key[1]] * F.u_bps.values[idx]
    g = F[f"g{v}"].values[idx]
    return (g - CM) / w, g / w, g, CM


def deflated_sharpe(daily, n_trials):
    s = np.asarray(daily, float); T = len(s)
    if T < 10 or s.std() == 0:
        return None
    sr = s.mean() / s.std(); g3 = skew(s); g4 = kurtosis(s, fisher=False)
    var_sr = 1.0 / (T - 1)
    em = 0.5772156649
    sr0 = math.sqrt(var_sr) * ((1 - em) * norm.ppf(1 - 1.0 / n_trials) + em * norm.ppf(1 - 1.0 / (n_trials * math.e)))
    z = (sr - sr0) * math.sqrt(T - 1) / math.sqrt(max(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2, 1e-9))
    return dict(sr_daily=round(sr, 4), sr0=round(sr0, 4), dsr=round(float(norm.cdf(z)), 4))


def score_split(Fall, fam, cfg, split):
    F = Fall[Fall.split == split].reset_index(drop=True)
    VA = V.variants(fam); v = VA.index(tuple(cfg["var"])); vm = VA.index((1 - cfg["var"][0],) + tuple(cfg["var"][1:]))
    mask = select(F, fam, cfg)
    idx = keep_rows(F, mask, v)
    out = dict(split=split, n_events_pool=int(len(F)))
    if len(idx) < 5:
        out["n"] = int(len(idx)); return out
    r, gR, gb, cb = netR(F, idx, v, fam)
    r8, *_ = netR(F, idx, v, fam, model="LR8")
    dates = F.date.values[idx]
    st = V.dstats(r, dates, SPYD)
    st.update({k + "_lr8s": val for k, val in V.dstats(r8, dates).items() if k in ("r", "t", "gd", "gw", "pm")})
    st.update(gross_R=float(gR.mean()), gross_bps=float(gb.mean()), cost_bps=float(cb.mean()), cost_R=float((gR - r).mean()),
              stop_rate=float((F[f"k{v}"].values[idx] == 1).mean()), symbols=int(F.sym.values[idx].size and len(set(F.sym.values[idx]))))
    # overlap self-check: one position per stock at a time
    d = pd.DataFrame(dict(s=F.sym.values[idx], d=dates, t=F.t.values[idx], x=F[f"x{v}"].values[idx])).sort_values(["s", "d", "t"])
    prev_x = d.groupby(["s", "d"]).x.shift(1)
    st["overlap_violations"] = int(((d.t + 1) < prev_x).sum())
    # random-side control: flip each trade's side by coin (mirror variant vm = same exit rule, opposite side)
    rm, *_ = netR(F, idx, vm, fam)
    ctrl = np.array([np.where(rng.random(len(idx)) < 0.5, r, rm).mean() for _ in range(500)])
    st["ctrl_side_p95"] = float(np.percentile(ctrl, 95))
    # random-entry control: same date, random event of the family's pool, same exit rule, random side
    byd = pd.Series(np.arange(len(F))).groupby(F.date.values).apply(np.array)
    rr = []
    for _ in range(200):
        pick = np.array([rng.choice(byd[dd]) for dd in dates])
        a, *_ = netR(F, pick, v, fam); b, *_ = netR(F, pick, vm, fam)
        rr.append(np.where(rng.random(len(pick)) < 0.5, a, b).mean())
    st["ctrl_entry_p95"] = float(np.percentile(rr, 95))
    s = pd.Series(r).groupby(dates).sum()
    st["dsr"] = deflated_sharpe(s.values, NTRIALS)
    out.update(st)
    return out


def verdict(s):
    if s.get("n", 0) < 20 or "t" not in s:
        return ["too few trades"], False
    miss = []
    if not (s["r"] > 0): miss.append(f"R/trade {s['r']:+.3f} <= 0")
    if not (s["t"] >= 2.5): miss.append(f"t {s['t']:.2f} < 2.5")
    if not (s["gd"] >= 0.60): miss.append(f"green days {s['gd']:.0%} < 60%")
    if not (s["gw"] >= 0.70): miss.append(f"green weeks {s['gw']:.0%} < 70%")
    if not (s["pm"] >= 0.75): miss.append(f"positive months {s['pm']:.0%} < 75%")
    for k in ("up", "down", "flat"):
        val = s.get("spy_" + k)
        if not (val is not None and val > 0): miss.append(f"SPY-{k} days R {val if val is None else round(val, 3)}")
    if not (s.get("best") is not None and np.isfinite(s["best"]) and s["best"] < 0.20):
        miss.append(f"best-day share {s.get('best')}")
    if not (s["r"] > s["ctrl_side_p95"]): miss.append(f"R {s['r']:+.3f} <= side-control p95 {s['ctrl_side_p95']:+.3f}")
    if not (s["r"] > s["ctrl_entry_p95"]): miss.append(f"R {s['r']:+.3f} <= entry-control p95 {s['ctrl_entry_p95']:+.3f}")
    return miss, not miss


if __name__ == "__main__":
    res = []
    cache = {}
    for cfg in FIN["finalists"]:
        fam = cfg["fam"]
        if fam not in cache:
            cache[fam] = V.load(("FIT", "CHECK", "T2"), fam=fam)
        for split in ("FIT", "CHECK", "T2"):
            s = score_split(cache[fam], fam, cfg, split)
            miss, ok = verdict(s) if split != "FIT" else ([], None)
            s.update(id=cfg["id"], misses=miss, passed=ok)
            res.append(s); print(cfg["id"], split, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in s.items() if k in ("n", "tpd", "r", "t", "gd", "gw", "pm", "best", "r_lr8s")}, miss, flush=True)
    json.dump(res, open(HERE + "/out/results.json", "w"), indent=1, default=lambda o: o if not isinstance(o, np.generic) else o.item())
