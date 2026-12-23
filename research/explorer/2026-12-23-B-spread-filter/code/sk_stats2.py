"""B3 skeptic (statistics), POST HOC: net-positive planted setups at low prevalence, per-spec power, finalist power, live-link power and day noise.
Educational only - not financial advice.   sk_stats2.py <score dir> <results dir>"""
import sys, json, hashlib
import relative as RL, filters as B, numpy as np, pandas as pd
from common import day_stats
N, S, X, days, cell, FIT, VAL = B.N, B.S, B.X, B.days, B.cell, B.FIT, B.VAL; R = {}; O = B.OUT
f0 = day_stats(N[:, FIT], S[:, FIT]); el, base, _ = B.make(f0, FIT.sum()); E = np.flatnonzero(el); ce = cell[E]
NF, SF, NV = N[E][:, FIT].astype(float), S[E][:, FIT].astype(float), N[E][:, VAL].astype(float); xv = X[E][:, VAL].sum(1) / NV.sum(1); av = SF.sum(1) / NF.sum(1); f = f0.iloc[E]
sx = json.load(open(O / "sk_stats1.json"))["obs"]["R6"]["seX"]; rng = np.random.default_rng(11); RL.cell = ce
# plant setups whose true net avg R is +t on every trade: noise kept, own mean replaced
for net in (.05, .10):
    for p in (.005, .01, .02, .05):
        z, l2, bp, n6, f1p = [], [], [], [], []
        for _ in range(8):
            pl = rng.random(len(E)) < p; s2 = np.where(pl[:, None], SF + (net - av)[:, None] * NF * 0 + (net + .12) * NF, SF); g = day_stats(NF, s2); b = (g.avg > 0).to_numpy()
            r6 = RL.rel(b, g, pd.Series((s2 > 0).sum(1) / (NF > 0).sum(1)))["R6"]; w, _ = B.q1w(b, r6, ce); z.append(w @ (pl * (net + .12))); l2.append(w @ (xv + pl * (net + .12))); bp.append(pl[b].mean())
            F6 = b & ((g.share < .2) & (g["eq"] > 0) & (g.eff >= 60)).to_numpy(); n6.append([F6.sum(), (F6 & pl).sum()]); f1 = b & (g.share < .5).to_numpy(); f1p.append([f1.sum(), (f1 & pl).sum()])
        r = dict(net=net, prevalence=p, planted=int(p * len(E)), base_share=float(np.mean(bp)), R6_lift=float(np.mean(z)), z=float(np.mean(z) / sx), F6=np.mean(n6, 0).tolist(), F1=np.mean(f1p, 0).tolist()); R.setdefault("plant_net", []).append(r); print(r, flush=True)
# per-spec power for +0.05R
sig = (f.avg / f.t).abs() * np.sqrt(f.eff); t = .05 * np.sqrt(f.eff) / sig
R["power_05"] = dict(reach_t2=int((t >= 2).sum()), reach_284=int((t >= 2.84).sum()), of=len(t), base_reach_t2=int((t[f.avg > 0] >= 2).sum()), max_t=float(t.max())); print(R["power_05"])
# finalists
T = pd.read_csv(O / "finalists_scored.csv"); v = T[(T.block == "VALID") & (T.daytype == "all") & (T.universe == "all names") & T.id.str.startswith("F")]
se = (v.avg / v.t).abs(); R["finalists"] = pd.DataFrame(dict(id=v.id, se=se, need_80=(2.81 + .84) * se)).round(3).to_dict("records"); print(R["finalists"])
R["sha"] = hashlib.sha256(open(O / "finalists_frozen.csv", "rb").read()).hexdigest()
# live
L = pd.read_csv(O / "live_link_setups.csv"); L = L[(L.live_n >= 30) & (L.live_days >= 8)]; d = L[L.fit_share.notna()]
R["live"] = dict(n=len(L), sides=L.side.value_counts().to_dict(), lots=int(L.live_n.sum()), share_def=len(d), pos=int((L.live_avg > 0).sum()), pos_ge50=int((L[L.live_avg > 0].live_share >= .5).sum()), med_live_days=float(L.live_days.median()), med_live_eff=float(L.live_eff.median()),
    rho80_35=float(np.tanh(2.8 / np.sqrt(32))), rho80_55=float(np.tanh(2.8 / np.sqrt(52))), low3=d[d.fit_share < .5][["setup", "side", "live_n", "live_days", "live_avg", "live_t", "live_wo1"]].to_dict("records"))
print(R["live"], R["sha"][:12])
# chance rate: live best-day share >= 50% among positives if a setup had true +0.05R? noise-only flip of FIT days subsampled to live eff days is in t2_genuine (<10 / 10-20 rows)
import carry
json.dump(R, open(O / "sk_stats2.json", "w"), indent=1, default=float)
