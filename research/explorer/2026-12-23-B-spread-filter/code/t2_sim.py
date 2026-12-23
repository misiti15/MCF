"""B3 task 2c (descriptive, POST HOC, no new config): what would a GENUINE setup look like on the FIT days?
Noise = real eligible specs' own daily rows minus their own mean (S - avg*N); a true edge e (R per trade) is added to every trade.
Two noise draws, joint over specs: 'boot' = 5-day blocks with replacement (a big day can drop out or appear twice, so best-day share is biased LOW);
'flip' = every day kept once, each 5-day block's noise times a random +-1 (keeps N, eff days and big days exactly; makes noise symmetric).
t2_sim.py <score dir> <results dir>.  2-year screen, FIT.  Educational only - not financial advice."""
import json, sys, warnings
from multiprocessing import get_context
from pathlib import Path
import numpy as np, pandas as pd
from common import day_stats
warnings.filterwarnings("ignore")
D, OUT = Path(sys.argv[1]), Path(sys.argv[2]); B = 200
z = np.load(D / "days.npz"); o = np.argsort(z["days"]); o = o[z["keep"][o]]; dd = z["days"][o]; o = o[dd <= "2025-12-31"]; nf = len(o)
N, S = (z[k][:, o].astype(np.float64) for k in "NS"); f = day_stats(N, S)
el = np.flatnonzero((f.n >= 60) & (f.days >= 20) & f.n.div(nf).between(1, 40)); base = np.flatnonzero((f.avg > 0).to_numpy()[el])
EB = [0, 10, 20, 30, 40, 60, 80, 400]; LAB = ["<10", "10-20", "20-30", "30-40", "40-60", "60-80", "80+"]; EDG = [-.10, 0., .03, .05, .10, .20]
eb = np.digitize(f.eff.to_numpy()[el], EB) - 1; g = np.random.default_rng(1)
pick = np.concatenate([g.permutation(np.flatnonzero(eb == b))[:500] for b in range(len(LAB))]); L = el[pick]; b_ = eb[pick]
NL, AV = N[L], f.avg.to_numpy()[L]; E0 = S[L] - AV[:, None] * NL; K = ["n", "pos", "sh50", "sh20", "sh100", "F1", "F2", "F4", "F5", "F6", "t15", "t2", "F1p", "F2p", "F6p"]


def draw(a):
    mode, b = a; r = np.random.default_rng([99, b, mode == "flip"])
    if mode == "boot": ix = ((r.integers(0, nf, nf // 5 + 1)[:, None] + np.arange(5)) % nf).ravel()[:nf]; n, e = NL[:, ix], E0[:, ix]
    else: n, e = NL, E0 * np.repeat(r.choice([-1., 1.], nf // 5 + 1), 5)[:nf]
    out = []
    for edge in EDG:
        s = day_stats(n, e + edge * n); pos = (s.avg > 0).to_numpy(); F1, F2, F4, F5 = (s.share < .5).to_numpy(), (s.share < .2).to_numpy(), (s["eq"] > 0).to_numpy(), (s.eff >= 60).to_numpy(); F6 = F2 & F4 & F5
        q = pd.DataFrame(dict(b=b_, n=1, pos=pos, sh50=pos & ~F1, sh20=pos & ~F2, sh100=pos & (s.share >= 1).to_numpy(), F1=F1, F2=F2, F4=F4 & pos, F5=F5 & pos, F6=F6, t15=(s.t >= 1.5).to_numpy(), t2=(s.t >= 2).to_numpy())).groupby("b").sum()
        q["share_med"] = pd.Series(np.where(pos, s.share, np.nan)).groupby(b_).median(); q["t_mean"] = s.t.clip(-20, 20).groupby(b_).mean(); q["edge"] = edge; q["mode"] = mode; q["draw"] = b; out.append(q.reset_index())
    return pd.concat(out)


if __name__ == "__main__":
    with get_context("fork").Pool(2) as p: R = pd.concat(p.map(draw, [(m, b) for m in ("boot", "flip") for b in range(B)], chunksize=10))
    G = R.groupby(["mode", "edge", "b"]); T = G[["n", "pos", "sh50", "sh20", "sh100", "F1", "F2", "F4", "F5", "F6", "t15", "t2"]].sum(); out = pd.DataFrame({"specs": T.n // B, "pos": T.pos / T.n})
    for k in ("F1", "F2", "F6", "t15", "t2"): out[k + "_all"] = T[k] / T.n
    out["share_ge50_if_pos"] = T.sh50 / T.pos; out["share_ge100_if_pos"] = T.sh100 / T.pos
    for k in ("F1", "F2", "F6"): out[k + "_if_pos"] = T[k] / T.pos
    out["share_med_if_pos"] = G.share_med.median(); out["t_mean"] = G.t_mean.mean(); R["f"] = R.F1 / R.n; out["F1_mc_se"] = R.groupby(["mode", "edge", "b"]).f.std() / np.sqrt(B)
    out = out.reset_index(); out["b"] = [LAB[i] for i in out.b]; out = out.rename(columns={"b": "eff_days", "edge": "true_edge", "mode": "noise"}); out.round(4).to_csv(OUT / "t2_genuine.csv", index=False)
    print(out.round(3).to_string())
    # effective days needed: day t = edge * sqrt(eff) / sig, sig = SE * sqrt(eff) = day noise per effective day
    f["sig"] = (f.avg / f.t).abs() * np.sqrt(f.eff); rows = []
    import pickle; geom = np.array([s[4] for s in pickle.load(open(D / "specs.pkl", "rb"))]); e = f.iloc[el].assign(geom=geom[el], eb=[LAB[i] for i in eb])
    for lab, v in [("all eligible", e), ("BASE", e.iloc[base])] + [("exit " + k, v) for k, v in e.groupby("geom")] + [("eff " + k, v) for k, v in e.groupby("eb")]:
        r = dict(group=lab, specs=len(v), sig_p25=v.sig.quantile(.25), sig_med=v.sig.median(), sig_p75=v.sig.quantile(.75))
        for x in (.03, .05, .10, .20): r[f"eff_exp_t2_{x}"] = (2 * v.sig.median() / x) ** 2; r[f"eff_80pct_{x}"] = (2.84 * v.sig.median() / x) ** 2
        r["pct_reach_exp_t2_at_.05"] = float((.05 * np.sqrt(v.eff) / v.sig >= 2).mean()); r["pct_80pct_power_at_.05"] = float((.05 * np.sqrt(v.eff) / v.sig >= 2.84).mean()); r["detect_edge_med"] = float((2 * v.sig / np.sqrt(v.eff)).median()); rows.append(r)
    P = pd.DataFrame(rows).round(3); P.to_csv(OUT / "t2_effdays_needed.csv", index=False); print(P.to_string())
