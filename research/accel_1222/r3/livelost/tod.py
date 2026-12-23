# Time-of-day-specific lost-entry estimate (account x decision bar rate), lab bars, testing accounts and Graveyard apart.
import pandas as pd, numpy as np, json
D = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r3/livelost/"
rng = np.random.default_rng(20261223)
po = pd.read_csv(D + "polls.csv.gz"); po = po[po.lm.notna() & (po.stale != True)]
po["lmm"] = po.lm.str[:2].astype(int) * 60 + po.lm.str[3:5].astype(int)
EV = {k: set(g.lmm) for k, g in po.groupby(["account", "day"])}
hh = lambda m: (m // 60) * 100 + m % 60
B = [m for m in range(589, 900) if m % 5 == 4 and 950 <= hh(m + 1) <= 1500]
sg = pd.read_csv(D + "sigs.csv.gz"); sg = sg[(sg.run_id == 1) & sg["min"].isin(B) & (sg.entry_type == "market")]
sn = pd.read_csv(D + "snaps.csv.gz"); lab = set(sn[sn.type == "lab"].setup)
sg = sg[sg.strategy.isin(lab)]
E = sg[sg.status == "submitted"].groupby(["account", "day", "min"]).size(); S = sg.groupby(["account", "day", "min"]).size()
rows = []
for (a, d), ev in EV.items():
    for b in B:
        if d == "2026-11-27" and hh(b + 1) > 1300: continue
        rows.append((a, d, b, b in ev, E.get((a, d, b), 0), S.get((a, d, b), 0)))
x = pd.DataFrame(rows, columns=["account", "day", "bar", "ev", "e", "s"])
x["set"] = np.where(x.day < "2026-12-08", "design", "holdout"); x["gy"] = x.account == "graveyard"
out = {"share_of_lab_entries_at_0949_bar": round(float(x[x.bar == 589].e.sum() / x.e.sum()), 4)}
def est(y):
    r = y[y.ev].groupby(["account", "bar"]).agg(e=("e", "mean"), s=("s", "mean"))
    l = y[~y.ev].groupby(["account", "bar"]).size().rename("nl")
    j = r.join(l, how="inner")
    return float((j.e * j.nl).sum()), float((j.s * j.nl).sum()), float(y.e.sum())
for st in ["design", "holdout"]:
    for gy in [False, True]:
        y = x[(x.set == st) & (x.gy == gy)]
        lo, hi, obs = est(y); days = y.day.unique(); g = {d: v for d, v in y.groupby("day")}
        bl, bh = [], []
        for _ in range(500):
            z = pd.concat([g[d] for d in rng.choice(days, len(days))]); a_, b_, o_ = est(z); bl.append(a_ / max(1, o_)); bh.append(b_ / max(1, o_))
        out[f"{st}|{'graveyard' if gy else 'testing'}"] = dict(obs_lab_market_entries=int(obs), lost_entries_tod_lower=round(lo, 1), lost_signals_tod_upper=round(hi, 1),
            lower_rel=round(lo / obs, 4), upper_rel=round(hi / obs, 4), lower_rel_ci=[round(float(np.quantile(bl, .025)), 4), round(float(np.quantile(bl, .975)), 4)],
            upper_rel_ci=[round(float(np.quantile(bh, .025)), 4), round(float(np.quantile(bh, .975)), 4)])
print(json.dumps(out, indent=1)); json.dump(out, open(D + "res_tod.json", "w"), indent=1)
