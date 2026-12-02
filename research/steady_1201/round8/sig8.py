"""ROUND 8 signal + candidates. For each sampled session of a split: 1-minute bars of the 300 round-4 stocks + SPY
(Alpaca GET), the pre-registered reversal score S at every 5-minute decision bar 10:00..15:00, and the candidate list:
  T5 set (10:00 10:30 11:30 13:00 14:30): top 5 by S (long), bottom 5 (short), plus 3 random eligible names with a
         random side (random-name control);
  F5 set (every 5 min 10:00..15:00): top 2 / bottom 2.
Also the bar-based IC of S vs the next 15 / 30 minute close-to-close return (diagnostic) and the SPY day type
(open->close +-0.3 %). Usage: python sig8.py SPLIT. Educational only - not financial advice."""
import json, sys
import concurrent.futures as cf
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import r8lib as L

split = sys.argv[1]
days = json.load(open(L.HERE / "out/days.json"))[split]
L.DATA.mkdir(parents=True, exist_ok=True)


def one(day):
    L.assert_open(day)
    M = L.day_bars(day, L.U + ["SPY"])
    sp = M["c"][-1]; so = M["o"][-1]
    spc = sp[np.isfinite(sp)]; spo = so[np.isfinite(so)]
    r = spc[-1] / spo[0] - 1 if len(spc) and len(spo) else np.nan
    dt = "up" if r > 0.003 else ("down" if r < -0.003 else "flat")
    M = {k: v[:-1] for k, v in M.items()}
    F = L.features(M)
    rng = np.random.default_rng(int(day.replace("-", "")) * 10 + 8)
    cands, ics = [], []
    for i in L.F5:
        S = L.score_at(F, i)
        ok = np.isfinite(S)
        if ok.sum() < 30:
            continue
        idx = np.flatnonzero(ok); o = idx[np.argsort(-S[idx], kind="stable")]
        base = dict(day=day, i=i, daytype=dt)
        for st, k in (("F5", 2),) + ((("T5", 5),) if i in L.T5 else ()):
            for rnk, j in enumerate(o[:k]):
                cands.append({**base, "set": st, "kind": "sig", "side": 1, "rank": rnk, "sym": L.U[j], "S": S[j], "sig_bps": F["sig_bps"][j, i]})
            for rnk, j in enumerate(o[::-1][:k]):
                cands.append({**base, "set": st, "kind": "sig", "side": -1, "rank": rnk, "sym": L.U[j], "S": S[j], "sig_bps": F["sig_bps"][j, i]})
            if st == "T5":
                rest = np.setdiff1d(idx, np.r_[o[:5], o[::-1][:5]])
                for rnk, j in enumerate(rng.choice(rest, 3, replace=False)):
                    cands.append({**base, "set": "T5", "kind": "rand", "side": int(rng.choice([-1, 1])), "rank": rnk,
                                  "sym": L.U[j], "S": S[j], "sig_bps": F["sig_bps"][j, i]})
        c = F["px"]
        for hz in (15, 30):
            if i + hz < 390:
                fr = c[:, i + hz] / c[:, i] - 1
                m = ok & np.isfinite(fr)
                ics.append({"day": day, "i": i, "h": hz, "ic": pd.Series(S[m]).corr(pd.Series(fr[m]), method="spearman"), "n": int(m.sum())})
    return cands, ics, {"day": day, "spy_oc": r, "daytype": dt}


C, I, D = [], [], []
with cf.ThreadPoolExecutor(6) as ex:
    for c, ic, d in ex.map(one, days):
        C += c; I += ic; D.append(d); print(d, len(c), flush=True)
pd.DataFrame(C).to_parquet(L.DATA / f"cand_{split}.parquet")
pd.DataFrame(I).to_csv(L.HERE / f"out/ic_bars_{split}.csv", index=False)
pd.DataFrame(D).to_csv(L.HERE / f"out/daytype_{split}.csv", index=False)
print("requests", L.STATS)
