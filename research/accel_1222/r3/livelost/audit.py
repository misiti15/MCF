# LIVELOST audit. Educational only - not financial advice. Live run 1, LR8 after costs (truth).
import pandas as pd, numpy as np, json, bisect
D = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r3/livelost/"
T = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth/"
rng = np.random.default_rng(20261223)
po = pd.read_csv(D + "polls.csv.gz"); po = po[po.lm.notna() & (po.lm != "") & (po.stale != True)]
po["lmm"] = po.lm.str[:2].astype(int) * 60 + po.lm.str[3:5].astype(int)
EV = {k: np.array(sorted(set(g.lmm))) for k, g in po.groupby(["account", "day"])}
# regime: polls (distinct lm) per 5-min cycle in 09:50-15:00
REG = {}
for k, g in po[(po.t >= "09:50:00") & (po.t <= "15:00:00")].groupby(["account", "day"]):
    REG[k] = len(g) / 62.0
def hhmm(m): return (m // 60) * 100 + m % 60
LABBARS = np.array([m for m in range(589, 900) if m % 5 == 4 and 950 <= hhmm(m + 1) <= 1500])
assert len(LABBARS) == 63
def lostinfo(ev, bars):
    """lost mask and tag (skip/stall) for decision minutes `bars` given evaluated minutes ev (sorted)."""
    s = set(ev.tolist()); lost = np.array([b not in s for b in bars]); tag = []
    for b, l in zip(bars, lost):
        if not l: tag.append(""); continue
        i = bisect.bisect_left(ev, b); lo = ev[i - 1] if i > 0 else None; hi = ev[i] if i < len(ev) else None
        tag.append("skip" if lo is not None and hi is not None and hi - lo <= 3 else "stall")
    return lost, np.array(tag)
# ---- (a) account-day lab grid
rows = []
for (a, d), ev in EV.items():
    bars = LABBARS[[hhmm(m + 1) <= 1300 for m in LABBARS]] if d == "2026-11-27" else LABBARS   # A1: early close
    l, tg = lostinfo(ev, bars)
    rows.append(dict(account=a, day=d, nb=len(bars), lost=int(l.sum()), skip=int((tg == "skip").sum()), stall=int((tg == "stall").sum()),
                     share=l.mean(), ppc=REG.get((a, d), np.nan)))
ad = pd.DataFrame(rows)
ad["era"] = np.where(ad.day < "2026-12-02", "pre", "arena"); ad["set"] = np.where(ad.day < "2026-12-08", "design", "holdout")
ad["regime"] = np.where(ad.ppc.round() <= 3, "<=3", ">=4")
ad.to_csv(D + "acctday_lab.csv", index=False)
def dayboot(df, col, w=None, n=2000):
    days = df.day.unique(); g = {d: x for d, x in df.groupby("day")}; est = []
    for _ in range(n):
        x = pd.concat([g[d] for d in rng.choice(days, len(days))])
        est.append(np.average(x[col], weights=None if w is None else x[w]))
    pt = np.average(df[col], weights=None if w is None else df[w])
    return round(float(pt), 4), [round(float(np.quantile(est, .025)), 4), round(float(np.quantile(est, .975)), 4)]
res = {"configs": 1}
res["a_lab_grid"] = {}
for nm, x in [("all", ad), ("design", ad[ad.set == "design"]), ("holdout", ad[ad.set == "holdout"]),
              ("pre", ad[ad.era == "pre"]), ("arena", ad[ad.era == "arena"])]:
    res["a_lab_grid"][nm] = dict(acct_days=len(x), share=dayboot(x, "share"),
                                 skip_share=round(x.skip.sum() / x.nb.sum(), 4), stall_share=round(x.stall.sum() / x.nb.sum(), 4))
res["a_by_account"] = {a: dict(days=len(x), share_design=round(x[x.set == "design"].share.mean(), 4) if (x.set == "design").any() else None,
                               share_holdout=round(x[x.set == "holdout"].share.mean(), 4), ppc_med=round(x.ppc.median(), 2))
                       for a, x in ad.groupby("account")}
res["a_by_regime"] = {f"{s}|{r}": dict(n=len(x), share=round(x.share.mean(), 4), skip=round(x.skip.sum() / x.nb.sum(), 4))
                      for (s, r), x in ad.groupby(["set", "regime"])}
print(json.dumps(res, indent=1))
json.dump(res, open(D + "res_a.json", "w"), indent=1)
print("done")
