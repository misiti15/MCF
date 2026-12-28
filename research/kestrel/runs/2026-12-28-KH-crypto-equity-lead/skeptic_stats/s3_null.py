"""KH-03 stats skeptic, step 3: is condition 4a (placebo excess) a fair test?  Same-session nulls for the frozen cells.
Educational only - not financial advice. Bar study (2-year history bars / Live session bars), not Live trades.
ROBUSTNESS CHECK after the single holdout run - no new finalist, no new cell, no change of the frozen definitions.

Own minute map: for EVERY minute t 09:50..15:25 of every scored session, the frozen cell's value as if t were a
shock minute (entry = open of t + 2, else t + 3; same stale guard, same trailing betas from the builder's priors
table, same hedge), side = sign of the trigger's own 1-minute return in t.  Checked against the builder's event
rows before any null is drawn.

Null (same sessions, same number of minutes per session as the real events, >= 31 minutes apart):
  A  any minute, side = sign of the trigger's return in that minute           (Analyst C's DEV null, now both blocks)
Also: paired same-session excess = session mean of real events - mean of ALL quiet minutes (trigger |z| < 2) of
that session. (A second null on quiet minutes far from any event was dropped before it produced a number: on busy
sessions no such minute exists; the paired excess answers the same question.)

Usage: python s3_null.py > out_s3.txt
"""
import json
import math

import numpy as np
import pandas as pd

from sk_lib import FROZEN, MINF, S, SETS, day_t, events, fmt, load, reg

NMIN, T0, T1 = 390, 20, 355
rng = np.random.default_rng(20261228)
ses = pd.read_csv(f"{S}/sessions.csv")
ses = ses[ses.scored.astype(bool)]
pri = load("priors", None)
sig = load("sigma", None).set_index("session")
rows = load("rows", None)
shocks = load("shocks", None)
assert ses.session.min() >= "2025-03-31"


def last_index(pres):
    idx = np.where(pres, np.arange(pres.shape[1])[None, :], -1)
    return np.maximum.accumulate(idx, axis=1)


def session_map(day, hedge, names, h, minf):
    z = np.load(f"{S}/bars/{day}.npz", allow_pickle=False)
    syms = [str(s) for s in z["syms"]]
    ix = {s: i for i, s in enumerate(syms)}
    O, C = np.asarray(z["O"], float), np.asarray(z["C"], float)
    pres = ~np.isnan(C)
    last = last_index(pres)
    p = pri[pri.session == day].set_index("symbol")
    nm = [f for f in names if f in ix and f in p.index and bool(p.at[f, "pit_base"])
          and np.isfinite(p.at[f, f"bT_{hedge}"]) and np.isfinite(p.at[f, f"bS_{hedge}"])]
    tt = np.arange(T0, T1 + 1)
    out = {"t": tt, "U": np.full(len(tt), np.nan), "k": np.zeros(len(tt), int), "r": np.full(len(tt), np.nan)}
    if not nm or hedge not in ix or "SPY" not in ix:
        return out
    idx = np.array([ix[f] for f in nm])
    iT, iS = ix[hedge], ix["SPY"]
    bT = p.loc[nm, f"bT_{hedge}"].to_numpy(float)[:, None]
    bS = p.loc[nm, f"bS_{hedge}"].to_numpy(float)[:, None]

    def close_at(i, k):
        li = last[i, k]
        return np.where(li >= 0, C[i, np.maximum(li, 0)], np.nan)

    def open_at(i, m):
        o = O[i, m]
        return np.where(np.isnan(o), close_at(i, m - 1), o)

    P = pres[idx]
    has_t = P[:, tt]
    has_ref = P[:, tt - 1] | P[:, tt - 2] | P[:, tt - 3]
    p1, p2 = P[:, tt + 2], P[:, tt + 3]
    has_e = p1 | p2
    m_e = np.where(p1, tt + 2, tt + 3)
    rI = np.arange(len(idx))[:, None]
    F_e = O[idx][rI, m_e]
    T_e, S_e = open_at(iT, m_e), open_at(iS, m_e)
    k = m_e + h - 1
    li = last[idx][rI, k]
    ok = has_t & has_ref & has_e & (li >= k - 2) & (li >= m_e)
    F_h = C[idx][rI, np.maximum(li, 0)]
    T_h, S_h = close_at(iT, k), close_at(iS, k)
    with np.errstate(invalid="ignore", divide="ignore"):
        u = (np.log(F_h / F_e) - bT * np.log(T_h / T_e) - bS * np.log(S_h / S_e)) * 1e4
    u = np.where(ok & np.isfinite(u), u, np.nan)
    cnt = np.isfinite(u).sum(axis=0)
    with np.errstate(invalid="ignore"):
        U = np.where(cnt >= minf, np.nansum(u, axis=0) / np.maximum(cnt, 1), np.nan)
    cT = C[iT]
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.log(cT[tt] / cT[tt - 1])
    out.update(U=U, k=cnt, r=r)
    return out


def gap_draw(n, L, gap=31):
    """n minutes in 0..L-1, at least `gap` apart, uniform over all such sets."""
    free = L - gap * (n - 1)
    x = np.sort(rng.integers(0, free, size=n))
    return x + gap * np.arange(n)


OUT = {}
for key, (d, sset, h) in FROZEN.items():
    hedge = d.split("_")[0]
    names, minf = SETS[sset], MINF[sset]
    sgcol = f"sigma_{hedge}"
    maps = {}
    for day in ses.session:
        m = session_map(day, hedge, names, h, minf)
        s = float(sig.at[day, sgcol]) if day in sig.index else np.nan
        m["z"] = m["r"] / s
        m["V"] = np.sign(m["r"]) * m["U"]              # value as if minute t were a shock in the direction of its return
        maps[day] = m
    for split in ("dev", "holdout"):
        ev = events(rows[rows.split == split], d, names, h, minf)
        # ---- check the map against the builder's event values
        mine = np.array([maps[s_]["V"][t_ - T0] for s_, t_ in zip(ev.session, ev.t)])
        sd_ = np.array([np.sign(maps[s_]["r"][t_ - T0]) for s_, t_ in zip(ev.session, ev.t)])
        diff = np.abs(mine - ev.v.to_numpy())
        print(f"\n===== {split.upper()} {key}: {d} {sset} h{h}")
        print(f" map check vs builder rows: {len(ev)} events, side agrees {int((sd_ == ev.side).sum())}, "
              f"max abs diff {np.nanmax(diff):.6f} bp, missing {int(np.isnan(mine).sum())}")
        act = reg(ev)
        print(" actual             ", fmt(act))
        evs = shocks[(shocks.def_id == d) & (shocks.split == split)]
        ev_min = evs.groupby("session").t.apply(list).to_dict()       # ALL events of the definition (for the 30-minute rule)
        per = ev.groupby("session").size()
        # ---- quiet-minute baseline of each session, paired excess
        base, base_n = {}, {}
        allq = []
        for s_ in ses.session[(ses.session >= ev.session.min()) & (ses.session <= ev.session.max())]:
            m = maps[s_]
            q = (np.abs(m["z"]) < 2) & np.isfinite(m["V"]) & (m["r"] != 0)
            far = np.ones(len(m["t"]), bool)
            for t_ in ev_min.get(s_, []):
                far &= np.abs(m["t"] - t_) > 30
            m["quiet"] = q & far
            m["anyq"] = q
            if q.sum():
                base[s_], base_n[s_] = float(m["V"][q].mean()), int(q.sum())
                allq.append(pd.DataFrame({"session": s_, "v": m["V"][q]}))
        allq = pd.concat(allq)
        ql = reg(allq)
        print(" all quiet minutes (|z|<2), every scored session in the block:", fmt(ql))
        dm = ev.groupby("session").v.mean()
        ex = (dm - pd.Series(base)).dropna()
        exs = {"n_sessions": int(len(ex)), "avg": float(ex.mean()), "day_t": day_t(ex.values),
               "base_avg_on_event_sessions": float(pd.Series(base).reindex(dm.index).mean())}
        print(f" paired same-session excess (event day mean - mean of that session's quiet minutes): "
              f"avg {exs['avg']:+.2f} bp, day t {exs['day_t']:+.2f}, sessions {exs['n_sessions']}; "
              f"quiet baseline on event sessions {exs['base_avg_on_event_sessions']:+.2f} bp")
        ev2 = ev.assign(x=ev.v - ev.session.map(base))
        print("   same, per event  ", fmt(reg(ev2, "x")))
        # ---- randomisation nulls
        res = {}
        for null in ("A_any_minute",):
            B = 5000
            stat = np.empty(B)
            tstat = np.empty(B)
            sess_list = list(per.index)
            pools = {}
            for s_ in sess_list:
                m = maps[s_]
                okm = np.isfinite(m["V"]) & (m["r"] != 0)
                if null == "B_quiet_far":
                    okm = m["quiet"]
                pools[s_] = okm
            for b in range(B):
                dmn = np.empty(len(sess_list))
                for j, s_ in enumerate(sess_list):
                    m, n = maps[s_], int(per[s_])
                    okm = pools[s_]
                    for _ in range(200):
                        x = gap_draw(n, len(m["t"]))
                        if okm[x].all():
                            break
                    else:                                         # rare: fall back to any valid minutes of the pool
                        cand = np.flatnonzero(okm)
                        x = rng.choice(cand, size=min(n, len(cand)), replace=False) if len(cand) else np.array([], int)
                    dmn[j] = m["V"][x].mean() if len(x) else np.nan
                dmn = dmn[np.isfinite(dmn)]
                stat[b] = dmn.mean()
                tstat[b] = day_t(dmn)
            p_mean = float((stat >= act["avg"]).mean())
            p_t = float((tstat >= act["day_t"]).mean())
            res[null] = {"null_mean": float(stat.mean()), "null_sd": float(stat.std()), "q05": float(np.quantile(stat, .05)),
                         "q95": float(np.quantile(stat, .95)), "q99": float(np.quantile(stat, .99)),
                         "p_one_sided_mean": p_mean, "p_one_sided_t": p_t,
                         "z_vs_null": float((act["avg"] - stat.mean()) / stat.std())}
            print(f" null {null:13s}: mean {stat.mean():+.2f} bp, sd {stat.std():.2f}, 5%..95% {np.quantile(stat, .05):+.2f}..{np.quantile(stat, .95):+.2f}, "
                  f"99% {np.quantile(stat, .99):+.2f} | actual {act['avg']:+.2f} -> one-sided p {p_mean:.4f} (by day t: {p_t:.4f}), "
                  f"z {res[null]['z_vs_null']:+.2f}")
        # ---- every minute by the size of the trigger move (no refractory), this block
        prof = []
        sl = ses.session[(ses.session >= ev.session.min()) & (ses.session <= ev.session.max())]
        big = pd.concat([pd.DataFrame({"session": s_, "az": np.abs(maps[s_]["z"]), "v": maps[s_]["V"], "r": maps[s_]["r"]}) for s_ in sl])
        big = big[np.isfinite(big.v) & (big.r != 0)]
        print(" every minute by trigger |z| (no refractory; n = minutes):")
        for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 99)):
            sub = big[(big.az >= lo) & (big.az < hi)]
            s_ = reg(sub)
            prof.append((lo, hi, s_))
            mv = float((np.abs(sub.r) * 1e4).mean())
            print(f"   |z| {lo}-{hi if hi < 99 else '+'}: {fmt(s_)} | mean |trigger move| {mv:.1f} bp | drift / move {100 * s_['per_event'] / mv:.1f}%")
        OUT[f"{split}_{key}"] = {"actual": act, "quiet_level": ql, "paired_same_session_excess": exs, "nulls": res,
                                 "profile": [(a, b, c) for a, b, c in prof]}

json.dump(OUT, open("out_s3.json", "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
