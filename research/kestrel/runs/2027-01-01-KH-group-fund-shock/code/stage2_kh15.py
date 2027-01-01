# Educational only — not financial advice
"""Educational only — not financial advice

KH-15 builder, stages plan / rows / assemble (see build_kh15.py for the stage list).  Research only; prints COUNTS
only.  Minute index m = bar START minute counted from 09:30 (09:50 = 20, 14:24 = 294, 15:54 = 384).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import time

import numpy as np
import pandas as pd

import build_kh15 as B

B4, B5, K3, log = B.B4, B.B5, B.K3, B.log
NMIN, T_LO, T_HI, M_CAP = B.NMIN, B.T_LO, B.T_HI, B.M_CAP
T_EXT = T_HI + 30                            # shocks are searched to 14:54 only to keep control minutes clean
F16 = list(B.F16)
PR16 = [f"{f}_pr" for f in F16]


def sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ----------------------------------------------------------------------------------------------------------
# plan: everything known without an outcome
# ----------------------------------------------------------------------------------------------------------
def prior_stat(piv: pd.DataFrame, how: str, n: int = 20) -> pd.DataFrame:
    """Row i = statistic of rows i-n .. i-1 (prior n good sessions), NaN unless all n values exist."""
    r = piv.rolling(n, min_periods=n)
    return (r.median() if how == "median" else r.mean()).shift(1)


def load_sym15(out: str, good: list[str]) -> pd.DataFrame:
    return pd.concat([pd.read_parquet(os.path.join(out, "sym15", f"{s}.parquet")).assign(gidx=i)
                      for i, s in enumerate(good)], ignore_index=True)


def sigma_tables(sym15: pd.DataFrame, n_good: int):
    """(sigma, presence): sigma[g, sym] = median of the prior 20 good sessions' sd1 (all 20 needed);
    presence[g, sym] = median of the prior 20 good sessions' bar count 09:50..15:54 (absent from a pack = 0)."""
    sd = sym15.pivot(index="gidx", columns="symbol", values="sd1").reindex(range(n_good))
    nb = sym15.pivot(index="gidx", columns="symbol", values="nb365").reindex(range(n_good)).fillna(0)
    return prior_stat(sd, "median"), prior_stat(nb, "median")


def member_map(close: pd.DataFrame, e: int, stocks: list[str]) -> pd.DataFrame:
    """Map fitted on good sessions e-119 .. e (close = good-session x symbol pivot of pack-built daily closes).
    Simple close-to-close returns between consecutive good sessions INSIDE the window, residual = minus SPY's.
    Every STOCK with >= 60 residual returns -> the candidate fund with the highest residual correlation
    (pairwise-common dates, >= 60 of them)."""
    a = e - B.MAP_WIN + 1
    assert a >= 0
    px = close.iloc[a:e + 1]
    ret = (px / px.shift(1) - 1.0).iloc[1:]
    res = ret.sub(ret["SPY"], axis=0)
    funds = [f for f in B.FUNDS33 if f in res.columns and res[f].notna().sum() >= B.MAP_MINRET]
    st = [s for s in stocks if s in res.columns]
    X = res[st].to_numpy(float)
    nret = np.isfinite(X).sum(axis=0)
    keep = nret >= B.MAP_MINRET
    X, st, nret = X[:, keep], [s for s, k in zip(st, keep) if k], nret[keep]
    best = np.full(len(st), -9.0)
    bf = np.full(len(st), "", dtype=object)
    bn = np.zeros(len(st), int)
    for f in funds:
        y = res[f].to_numpy(float)[:, None]
        m = np.isfinite(X) & np.isfinite(y)
        n = m.sum(axis=0)
        xm, ym = np.where(m, X, 0.0), np.where(m, y, 0.0)
        with np.errstate(all="ignore"):
            mx, my = xm.sum(axis=0) / n, ym.sum(axis=0) / n
            sxy = (xm * ym).sum(axis=0) - n * mx * my
            sxx = (xm * xm).sum(axis=0) - n * mx * mx
            syy = (ym * ym).sum(axis=0) - n * my * my
            c = sxy / np.sqrt(sxx * syy)
        c = np.where((n >= B.MAP_MINRET) & np.isfinite(c), c, -9.0)
        up = c > best                                    # ties keep the earlier fund of the fixed list
        best[up], bf[up], bn[up] = c[up], f, n[up]
    m = pd.DataFrame({"symbol": st, "best_fund": bf, "resid_corr": best, "n_ret": nret, "n_common": bn})
    m = m[m.best_fund != ""].copy()
    m["group"] = m.best_fund.map(B.FAMILY).fillna("")
    m.loc[(m.resid_corr < B.MAP_CORR) | m.symbol.isin(B.BTC18), "group"] = ""
    m = m.sort_values(["group", "resid_corr", "symbol"], ascending=[True, False, True])
    m["rank"] = m.groupby("group").cumcount() + 1
    m.loc[m.group == "", "rank"] = 0
    m["over_cap"] = (m.group != "") & (m["rank"] > B.MAP_CAP)
    m["n_funds"] = len(funds)
    return m


def build_maps(close: pd.DataFrame, good: list[str], stocks: list[str], months: list[str]):
    """-> (members15, assign15).  members15 = members only (pooled groups + the fixed BTC list)."""
    mem, asg = [], []
    for M in months:
        prior = [i for i, s in enumerate(good) if s < M + "-01"]
        e = prior[-1]
        m = member_map(close, e, stocks)
        m.insert(0, "month", M)
        m["win_first"], m["win_last"], m["n_sessions"] = good[e - B.MAP_WIN + 1], good[e], B.MAP_WIN
        assert m.win_last.max() < M + "-01"
        asg.append(m)
        x = m[(m.group != "") & ~m.over_cap]
        btc = pd.DataFrame({"month": M, "symbol": list(B.BTC18), "best_fund": "IBIT", "resid_corr": np.nan,
                            "n_ret": 0, "n_common": 0, "group": "BTC", "rank": range(1, len(B.BTC18) + 1),
                            "over_cap": False, "n_funds": 0, "win_first": "", "win_last": "", "n_sessions": 0})
        mem.append(pd.concat([x, btc], ignore_index=True))
    return pd.concat(mem, ignore_index=True), pd.concat(asg, ignore_index=True)


def find_shocks15(c: np.ndarray, v: np.ndarray, sigma: float, t_hi: int = T_EXT):
    """PREREG section 6: |z| >= 3, return not zero, fund bars with volume > 0 at t-2, t-1, t; after a shock at t no
    new one until t + 31 (first wins).  z from K3.z_series (form 1).  Returns [(t, side, z, ret)]."""
    if not np.isfinite(sigma) or sigma <= 0:
        return []
    r, z = K3.z_series(c, sigma, 1)
    out, nxt = [], T_LO
    for t in range(T_LO, t_hi + 1):
        if t < nxt or not np.isfinite(z[t]):
            continue
        if abs(z[t]) >= B.K_SHOCK and r[t] != 0 and np.all(np.nan_to_num(v[t - 2:t + 1]) > 0) \
                and np.all(np.isfinite(c[t - 2:t + 1])):
            out.append((t, int(np.sign(r[t])), float(z[t]), float(r[t])))
            nxt = t + B.REFRACT
    return out


def load_fund(out: str, s: str) -> dict:
    z = np.load(os.path.join(out, "fund", f"{s}.npz"))
    return {f: (z["C"][i], z["V"][i]) for i, f in enumerate(z["syms"].astype(str))}


def build_shocks(out: str, good: list[str], sessions: list[str], sigma: pd.DataFrame, presence: pd.DataFrame,
                 fund_cache: dict | None = None):
    """Shocks of the 9 trigger funds (searched to 14:54; `registered` = t <= 14:24), the fund x session state,
    and the lane-A control minutes of every registered shock."""
    gi = {s: i for i, s in enumerate(good)}
    fc = fund_cache if fund_cache is not None else {}
    get = lambda s: fc[s] if s in fc else fc.setdefault(s, load_fund(out, s))  # noqa: E731
    sh, fs, ct = [], [], []
    for s in sessions:
        i = gi[s]
        F = get(s)
        sg_spy = float(sigma.at[i, "SPY"]) if "SPY" in sigma.columns else np.nan
        zspy = K3.z_series(F["SPY"][0], sg_spy, 1)[1] if "SPY" in F and np.isfinite(sg_spy) else np.full(NMIN, np.nan)
        for g, f in B.TRIG.items():
            sg = float(sigma.at[i, f]) if f in sigma.columns else np.nan
            pm = float(presence.at[i, f]) if f in presence.columns else np.nan
            ok = bool(f in F and np.isfinite(sg) and sg > 0 and np.isfinite(pm) and pm >= B.PRES_FLOOR)
            rec = {"session": s, "fund": f, "group": g, "sigma": sg, "pres_med20": pm, "in_pack": f in F,
                   "pres_ok": bool(np.isfinite(pm) and pm >= B.PRES_FLOOR), "fund_ok": ok, "n_shock_ext": 0,
                   "n_shock": 0}
            if ok:
                c, v = F[f]
                ev = find_shocks15(c, v, sg)
                ext = [e[0] for e in ev]
                r, z = K3.z_series(c, sg, 1)
                vn = np.mean([np.nan_to_num(get(good[j])[f][1]) if f in get(good[j]) else np.zeros(NMIN)
                              for j in range(i - 20, i)], axis=0)
                for t, side, zz, ret in ev:
                    jz = [zspy[t], zspy[t - 1]]
                    sh.append({"session": s, "fund": f, "group": g, "t": t, "registered": t <= T_HI, "side": side,
                               "z": zz, "ret": ret, "sigma": sg, "spy_z_t": jz[0], "spy_z_tm1": jz[1],
                               "spy_z_missing": bool(not np.all(np.isfinite(jz))),
                               "joint": bool(np.nanmax(np.abs(np.nan_to_num(jz))) >= B.K_JOLT),
                               "vol_tm2": v[t - 2], "vol_tm1": v[t - 1], "vol_t": v[t], "vol_norm_t": vn[t],
                               "event_id": f"{s}_{f}_{t}"})
                    if t > T_HI:
                        continue
                    cand = [m for m in B.GRID5 if np.isfinite(z[m]) and abs(z[m]) < 2.0
                            and all(abs(m - x) > 30 for x in ext) and abs(m - t) >= 31]
                    cand.sort(key=lambda m: (abs(m - t), m))
                    for k, m in enumerate(cand[:6]):
                        ct.append({"session": s, "event_id": f"{s}_{f}_{t}", "fund": f, "group": g, "t": t,
                                   "t_ctl": m, "ctl_rank": k + 1, "n_cand": len(cand)})
                rec["n_shock_ext"], rec["n_shock"] = len(ev), sum(e[0] <= T_HI for e in ev)
            fs.append(rec)
    cols_sh = ["session", "fund", "group", "t", "registered", "side", "z", "ret", "sigma", "spy_z_t", "spy_z_tm1",
               "spy_z_missing", "joint", "vol_tm2", "vol_tm1", "vol_t", "vol_norm_t", "event_id"]
    cols_ct = ["session", "event_id", "fund", "group", "t", "t_ctl", "ctl_rank", "n_cand"]
    return (pd.DataFrame(sh, columns=cols_sh), pd.DataFrame(fs), pd.DataFrame(ct, columns=cols_ct))


E_KEEP = ["session", "gidx", "symbol", "split", "tier", "kind", "class_known", "etb", "atr14", "prev_close",
          "adv20", "one_r", "o930", "c950", "beta", "hist_gap", "px_bucket", "adv_t", "hs_x_bp"] + list(B.BASE9)


def plan(out: str) -> None:
    os.makedirs(os.path.join(out, "plan"), exist_ok=True)
    assets = K3.list_assets(out)
    st = B4.session_table(out, assets)
    assert pd.to_datetime(st.footer_min_utc).min() >= pd.Timestamp("2025-03-01", tz="UTC")
    assert st.session.max() <= "2026-12-23"
    st["part"] = [B.part_of(s) if g else "" for s, g in zip(st.session, st.good)]
    k5 = pd.read_csv(os.path.join(B.K5DIR, "build", "sessions.csv"))
    same = bool((st.session.tolist() == k5.session.tolist()) and (st.good.to_numpy() == k5.good.to_numpy()).all()
                and (st.block.tolist() == k5.block.tolist()))
    st.to_csv(os.path.join(out, "plan", "sessions.csv"), index=False)
    good = st[st.good].session.tolist()
    log(f"sessions: packs {len(st)}, good {len(good)}, same as KH-05's table: {same}; parts "
        + json.dumps(st[st.good].part.value_counts().to_dict()))
    W = B4.load_world(out, good)
    u4, counts = B4.build_universe(W, st, B4.load_classes())
    B5.add_half_spread(u4, u4.loc[u4.REP5, ["split", "adv20"]].copy())
    E = u4[E_KEEP].copy()
    del u4
    sym15 = load_sym15(out, good)
    sigma, presence = sigma_tables(sym15, len(good))
    daily = pd.concat([W["daily"][s][["symbol", "close", "volume"]].assign(gidx=i) for i, s in enumerate(good)],
                      ignore_index=True)
    close = daily.pivot(index="gidx", columns="symbol", values="close").reindex(range(len(good)))
    ndv = prior_stat(daily.pivot(index="gidx", columns="symbol", values="volume").reindex(range(len(good))), "mean")
    E["sigma1"] = sigma.stack().reindex(pd.MultiIndex.from_frame(E[["gidx", "symbol"]])).to_numpy()
    E["norm_dvol"] = ndv.stack().reindex(pd.MultiIndex.from_frame(E[["gidx", "symbol"]])).to_numpy()
    E["part"] = E.session.map(B.part_of)
    E.to_parquet(os.path.join(out, "plan", "E.parquet"), index=False)
    cls = B4.load_classes()
    stocks = sorted(cls.symbol[cls.kind == "STOCK"].astype(str))
    months = sorted({s[:7] for s in good if s >= B.DEV_SCORE[0][:7] + "-01"})
    mem, asg = build_maps(close, good, stocks, months)
    mem.to_parquet(os.path.join(out, "plan", "members15.parquet"), index=False)
    asg.to_parquet(os.path.join(out, "plan", "assign15.parquet"), index=False)
    scored = [s for s in good if B.part_of(s) in ("devscore", "holdout")]
    sh, fs, ct = build_shocks(out, good, scored, sigma, presence)
    sh["part"], fs["part"], ct["part"] = sh.session.map(B.part_of), fs.session.map(B.part_of), ct.session.map(B.part_of)
    sh.to_parquet(os.path.join(out, "plan", "shocks.parquet"), index=False)
    fs.to_parquet(os.path.join(out, "plan", "fundstate.parquet"), index=False)
    ct.to_parquet(os.path.join(out, "plan", "ctrl.parquet"), index=False)
    # rank minutes: event minutes (full rows), M0 grid minutes (DEV only), lane-A control minutes (labels only)
    rows = []
    reg = sh[sh.registered]
    for s in good:
        p = B.part_of(s)
        if p in ("warmup", "purge"):
            continue
        ev = set(reg.t[reg.session == s]) if p in ("devscore", "holdout") else set()
        gr = set(B.GRID_M0) if p in ("devfit", "inner_purge", "devscore") else set()
        cl = set(ct.t_ctl[ct.session == s])
        for t in sorted(ev | gr | cl):
            rows.append({"session": s, "part": p, "t": t, "is_ev": t in ev, "is_grid": t in gr, "is_ctl": t in cl})
    mn = pd.DataFrame(rows)
    mn.to_parquet(os.path.join(out, "plan", "minutes.parquet"), index=False)
    json.dump({"sessions_same_as_kh05": same, "universe_counts": {k: v for k, v in counts.items() if k != "break_list"},
               "E_rows_by_split": {k: int(v) for k, v in E.split.value_counts().items()},
               "E_rows_by_part": {k: int(v) for k, v in E.part.value_counts().items()},
               "months": months}, open(os.path.join(out, "plan", "plan_counts.json"), "w"), indent=1)
    log(f"plan: E rows {len(E)}; members {len(mem)} in {len(months)} months; shocks (registered) "
        + json.dumps(reg.groupby(["part", "group"]).size().unstack(0).fillna(0).astype(int).to_dict())
        + f"; rank minutes {len(mn)} (ev {int(mn.is_ev.sum())}, grid {int(mn.is_grid.sum())}, ctl {int(mn.is_ctl.sum())})")


# ----------------------------------------------------------------------------------------------------------
# pass 2: rows at the rank minutes
# ----------------------------------------------------------------------------------------------------------
def pct_rank_np(v: np.ndarray, among: np.ndarray) -> np.ndarray:
    """B4.pct_rank among the rows in `among`: (average rank - 0.5) / n of the non-missing; missing -> 0.5.
    Rows outside `among` get NaN."""
    out = np.full(len(v), np.nan)
    x = pd.Series(v[among])
    out[among] = B4.pct_rank(x).to_numpy()
    return out


class Grid:
    """One session's dense minute grid restricted to the rows of E(s) (in E's order)."""

    def __init__(self, syms: np.ndarray, arr: dict, E: pd.DataFrame, norm_cum: np.ndarray):
        pos = pd.Series(np.arange(len(syms)), index=syms.astype(str)).reindex(E.symbol.to_numpy().astype(str))
        assert pos.notna().all(), "an E(s) name is missing from its own pack"
        ix = pos.to_numpy().astype(int)
        self.O, self.H, self.L, self.C, self.V = (arr[k][ix] for k in ("open", "high", "low", "close", "volume"))
        self.n = len(ix)
        self.rows = np.arange(self.n)
        self.sym = E.symbol.to_numpy().astype(str)
        self.pres = ~np.isnan(self.C)
        self.last = K3.last_index(self.pres)
        self.cmaxH = np.maximum.accumulate(np.where(self.pres, self.H, -np.inf), axis=1)
        self.cminL = np.minimum.accumulate(np.where(self.pres, self.L, np.inf), axis=1)
        v0 = np.nan_to_num(self.V)
        self.cumV = np.cumsum(v0, axis=1)
        self.cumTPV = np.cumsum(np.nan_to_num((self.H + self.L + self.C) / 3.0) * v0, axis=1)   # mcf.features.vwap
        self.atr = E.atr14.to_numpy(float)
        self.o930 = E.o930.to_numpy(float)
        self.sigma = E.sigma1.to_numpy(float)
        self.ndv = E.norm_dvol.to_numpy(float)
        self.one_r = E.one_r.to_numpy(float)
        self.hs = E.hs_x_bp.to_numpy(float)
        self.norm_cum = norm_cum                         # (n, T_HI + 1): mean cumulative volume, prior 20 sessions

    def ref(self, t: int) -> np.ndarray:
        li = self.last[:, t]
        return np.where(li >= 0, self.C[self.rows, np.maximum(li, 0)], np.nan)

    def facts(self, t: int) -> dict:
        """The seven so-far facts at the close of bar t.  Uses ONLY columns <= t of the grid."""
        C, H, L, pres, atr = self.C, self.H, self.L, self.pres, self.atr
        c = self.ref(t)
        anyb = self.last[:, t] >= 0
        a = max(t - 29, 0)
        w = pres[:, a:t + 1]
        any30 = w.any(axis=1)
        hi30 = np.max(np.where(w, H[:, a:t + 1], -np.inf), axis=1)
        lo30 = np.min(np.where(w, L[:, a:t + 1], np.inf), axis=1)
        both = pres[:, t] & pres[:, t - 1]
        nc = self.norm_cum[:, t]
        v5 = self.cumV[:, t] - self.cumV[:, t - 5]
        with np.errstate(all="ignore"):
            lr1 = np.where(both, np.log(C[:, t] / C[:, t - 1]), 0.0)
            sok = np.isfinite(self.sigma) & (self.sigma > 0)
            vwap = np.where(self.cumV[:, t] > 0, self.cumTPV[:, t] / self.cumV[:, t], np.nan)
            c30 = self.ref(t - 30) if t >= 30 else np.full(self.n, np.nan)
            d = {"c_ref": c, "m_ref": self.last[:, t],
                 "rng_sofar": np.where(anyb, (self.cmaxH[:, t] - self.cminL[:, t]) / atr, np.nan),
                 "rng_30": np.where(any30, (hi30 - lo30) / atr, np.nan),
                 "mv_open": np.abs(c - self.o930) / atr,
                 "z1": np.where(sok, np.abs(lr1) / self.sigma, np.nan),
                 "rvol_sofar": np.where(nc > 0, self.cumV[:, t] / nc, np.nan),
                 "rvol_5": np.where(self.ndv > 0, v5 / (self.ndv / 78.0), np.nan),
                 "vwap_dist": np.abs(c - vwap) / atr,
                 "z1_signed": np.where(sok, lr1 / self.sigma, np.nan),
                 "mv_open_signed": (c - self.o930) / atr,
                 "ret30": np.log(c / c30),
                 "ret_open": np.log(c / self.o930),
                 "has_bar_t": pres[:, t], "has_bar_tm1": pres[:, t - 1], "has_sigma": sok}
        return d

    def labels(self, t: int) -> dict:
        """Event-anchored label: reference = last close at or before t; every other price from bars t+1..t+90."""
        a, b = t + 1, min(t + 90, M_CAP)
        c = self.ref(t)
        w = self.pres[:, a:b + 1]
        nb = w.sum(axis=1)
        hi = np.max(np.where(w, self.H[:, a:b + 1], -np.inf), axis=1)
        lo = np.min(np.where(w, self.L[:, a:b + 1], np.inf), axis=1)
        ranked = (nb >= 5) & np.isfinite(c) & (self.atr > 0)
        with np.errstate(all="ignore"):
            up = np.where(ranked, (hi - c) / self.atr, np.nan)
            dn = np.where(ranked, (c - lo) / self.atr, np.nan)
        ru, rd = B4.rank_desc(up, self.sym, ranked), B4.rank_desc(dn, self.sym, ranked)
        y_up, y_dn = (ru >= 1) & (ru <= 25), (rd >= 1) & (rd <= 25)
        return {"ranked": ranked, "n_fwd": nb, "up_atr": up, "dn_atr": dn, "rank_u": ru, "rank_d": rd,
                "y_up": y_up, "y_dn": y_dn, "y": y_up | y_dn,
                "m_ext_u": np.where(ranked, a + np.argmax(np.where(w, self.H[:, a:b + 1], -np.inf), axis=1), -1),
                "m_ext_d": np.where(ranked, a + np.argmin(np.where(w, self.L[:, a:b + 1], np.inf), axis=1), -1),
                "hi_fwd": np.where(ranked, hi, np.nan), "lo_fwd": np.where(ranked, lo, np.nan)}

    def open_at(self, m: int) -> np.ndarray:
        """Price at the start of minute m: that bar's open, else the last close before it (K3.Sess.open_at)."""
        return np.where(self.pres[:, m], self.O[:, m], self.ref(m - 1))

    def extras(self, t: int, lab: dict, fac: dict, day: dt.date) -> dict:
        """Lane C columns (all OUTCOMES except side / costs at the reference): lead-time shares and the one trade
        form (side = sign of the own last-30-minute move, entry = open of bar t+2 (t+3), 1R = 0.25 x atr14 stop on
        1-minute lows / highs from the entry bar, stop first, gap through -> the bar open, time exit = close of
        the last bar starting <= t+90).  B5.add_costs_trades12's arithmetic; engine label "KH-04 bar-return event
        study with costs"."""
        c, n, rows = fac["c_ref"], self.n, self.rows
        d = {}
        with np.errstate(all="ignore"):
            for k, m in (("2", t + 2), ("6", t + 6)):
                o = self.open_at(m)
                d[f"shr{k}_u"] = np.where(lab["hi_fwd"] > c, (o - c) / (lab["hi_fwd"] - c), np.nan)
                d[f"shr{k}_d"] = np.where(lab["lo_fwd"] < c, (c - o) / (c - lab["lo_fwd"]), np.nan)
        r30 = fac["ret30"]
        if t < 30:                                       # the 30-minute look-back starts before the open
            r30 = fac["ret_open"]
        side = np.where(np.isfinite(r30), np.sign(r30), 0).astype(int)
        m_e = np.where(self.pres[:, t + 2], t + 2, np.where(self.pres[:, t + 3], t + 3, -1))
        p_e = np.where(m_e >= 0, self.O[rows, np.maximum(m_e, 0)], np.nan)
        k = min(t + 90, M_CAP)
        li = self.last[:, k]
        okx = (m_e >= 0) & (li >= m_e)
        px = np.where(okx, self.C[rows, np.maximum(li, 0)], np.nan)
        cols = np.arange(NMIN)[None, :]
        w = (cols >= m_e[:, None]) & (cols <= k) & self.pres & (m_e >= 0)[:, None]
        one_r = self.one_r
        base, mkt = K3.lr8_parts(np.nan_to_num(p_e, nan=1.0), day)
        strict = K3.strict_cost_per_share(p_e)
        valid = okx & (side != 0) & np.isfinite(p_e)
        sd = side.astype(float)
        stop_px = p_e - sd * one_r
        with np.errstate(all="ignore"):
            hit = w & np.where((sd > 0)[:, None], self.L <= stop_px[:, None], self.H >= stop_px[:, None])
        hit &= valid[:, None]
        anyh = hit.any(axis=1)
        jj = hit.argmax(axis=1)
        o_hit = self.O[rows, jj]
        with np.errstate(all="ignore"):
            fill = np.where(sd > 0, np.minimum(o_hit, stop_px), np.maximum(o_hit, stop_px))
            fill = np.where(anyh, fill, np.nan)
            stop_cost = np.maximum(0.02, 4e-4 * fill)
            gross = np.where(anyh, sd * (fill - p_e), sd * (px - p_e))
            gross = np.where(valid, gross, np.nan)
            cross = 2 * self.hs * p_e / 1e4
            d.update({"tf_side": side, "tf_side_src": np.full(n, "open" if t < 30 else "c_t30"),
                      "tf_m_e": m_e, "tf_p_e": p_e, "tf_m_x": np.where(okx, li, -1), "tf_px": px,
                      "tf_valid": valid, "tf_stopped": anyh, "tf_stop_min": np.where(anyh, jj, -1),
                      "tf_fill": fill, "tf_gross_R": gross / one_r,
                      "tf_R_lr8": (gross - base - np.where(anyh, stop_cost, mkt)) / one_r,
                      "tf_R_strict": (gross - strict - np.where(anyh, stop_cost, 0.0)) / one_r,
                      "cost_lr8_R": np.where(np.isfinite(p_e), (base + mkt) / one_r, np.nan),
                      "cost_strict_R": strict / one_r,
                      "cost_quote_R": np.where(np.isfinite(p_e), (base + mkt + cross) / one_r, np.nan)})
            d["tf_R_quote"] = d["tf_R_lr8"] - cross / one_r
            bref, mref = K3.lr8_parts(np.nan_to_num(c, nan=1.0), day)
            d["cost_lr8_R_ref"] = np.where(np.isfinite(c), (bref + mref) / one_r, np.nan)
            d["cost_quote_R_ref"] = np.where(np.isfinite(c), (bref + mref + 2 * self.hs * c / 1e4) / one_r, np.nan)
        return d


class VolCache:
    def __init__(self, out: str, cap: int = 26):
        self.out, self.cap, self.d = out, cap, {}

    def get(self, s: str):
        if s not in self.d:
            if len(self.d) >= self.cap:
                self.d.pop(next(iter(self.d)))
            z = np.load(os.path.join(self.out, "vol", f"{s}.npz"))
            self.d[s] = (pd.Series(np.arange(len(z["syms"])), index=z["syms"].astype(str)), z["V"])
        return self.d[s]


def norm_cumvol(vc: VolCache, prior20: list[str], syms: np.ndarray) -> np.ndarray:
    """Mean over the prior 20 good sessions of the cumulative volume 09:30..m (m = 0..T_HI).  NaN when the name is
    absent from any of the 20 packs."""
    acc = np.zeros((len(syms), T_HI + 1))
    for s in prior20:
        pos, V = vc.get(s)
        p = pos.reindex(syms).to_numpy()
        have = np.isfinite(p)
        cv = np.full((len(syms), T_HI + 1), np.nan)
        cv[have] = np.cumsum(V[p[have].astype(int)].astype(float), axis=1)
        acc += cv
    return acc / len(prior20)


FAC_OUT = ["c_ref", "m_ref", "z1_signed", "mv_open_signed", "ret30", "ret_open", "has_bar_t", "has_bar_tm1",
           "has_sigma"] + list(B.SOFAR7)
LAB_OUT = ["n_fwd", "up_atr", "dn_atr", "rank_u", "rank_d", "y_up", "y_dn", "y", "m_ext_u", "m_ext_d"]


def minute_frames(G: Grid, E: pd.DataFrame, t: int, flags: dict, day: dt.date, member_syms: set):
    """-> (ev rows or None, grid rows or None, ctl rows or None, minute record)."""
    lab = G.labels(t)
    rk = lab["ranked"]
    rec = {"t": t, **flags, "n_E": G.n, "n_ranked": int(rk.sum()), "n_y1": int(lab["y"].sum()),
           "n_up25": int(lab["y_up"].sum()), "n_dn25": int(lab["y_dn"].sum())}
    ev = gr = cl = None
    sym = G.sym
    if flags["is_ctl"]:
        m = rk & np.isin(sym, list(member_syms))
        cl = pd.DataFrame({"t": t, "symbol": sym[m], "y": lab["y"][m]})
    if flags["is_ev"] or flags["is_grid"]:
        fac = G.facts(t)
        d = {"t": np.full(G.n, t), "symbol": sym}
        miss = 0
        for f in F16:
            v = fac[f] if f in fac else E[f].to_numpy(float)
            d[f] = v
            d[f"{f}_pr"] = pct_rank_np(v, rk)
            miss += int((~np.isfinite(v) & rk).sum())
        rec["n_fact_missing"] = miss
        for k in LAB_OUT:
            d[k] = lab[k]
        if flags["is_grid"]:
            gr = pd.DataFrame({k: d[k] for k in ["t", "symbol"] + PR16 + ["y"]})[rk].copy()
            gr[PR16] = gr[PR16].astype(np.float32)
        if flags["is_ev"]:
            for k in FAC_OUT:
                d[k] = fac[k]
            d.update(G.extras(t, lab, fac, day))
            ev = pd.DataFrame(d)
            ev["kind"] = E.kind.to_numpy()
            ev = ev[rk & (ev.kind == "STOCK").to_numpy()].drop(columns="kind")
    return ev, gr, cl, rec


def session_rows(out: str, s: str, syms, arr, E: pd.DataFrame, minutes: pd.DataFrame, prior20: list[str],
                 member_syms: set, vc: VolCache):
    E = E.reset_index(drop=True)
    G = Grid(syms, arr, E, norm_cumvol(vc, prior20, E.symbol.to_numpy().astype(str)))
    day = dt.date.fromisoformat(s)
    evs, grs, cls, recs = [], [], [], []
    for r in minutes.itertuples():
        ev, gr, cl, rec = minute_frames(G, E, int(r.t), {"is_ev": bool(r.is_ev), "is_grid": bool(r.is_grid),
                                                         "is_ctl": bool(r.is_ctl)}, day, member_syms)
        recs.append(rec)
        for lst, x in ((evs, ev), (grs, gr), (cls, cl)):
            if x is not None:
                lst.append(x)
    cat = lambda lst: pd.concat(lst, ignore_index=True).assign(session=s) if lst else None  # noqa: E731
    return cat(evs), cat(grs), cat(cls), pd.DataFrame(recs).assign(session=s)


def rows_stage(out: str, shard: str, force: bool) -> None:
    assets = K3.list_assets(out)
    st = pd.read_csv(os.path.join(out, "plan", "sessions.csv"))
    good = st[st.good].session.tolist()
    mn = pd.read_parquet(os.path.join(out, "plan", "minutes.parquet"))
    mem = pd.read_parquet(os.path.join(out, "plan", "members15.parquet"))
    E = pd.read_parquet(os.path.join(out, "plan", "E.parquet"))
    days = B.shard_days(sorted(mn.session.unique()), shard, contiguous=True)
    E = {s: g for s, g in E[E.session.isin(days)].groupby("session")}
    for sub in ("ev", "grid", "ctl", "minute", "raw"):
        os.makedirs(os.path.join(out, "rows15", sub), exist_ok=True)
    vc = VolCache(out)
    log(f"rows: {len(days)} sessions (shard {shard})")
    for s in days:
        done = os.path.join(out, "rows15", "minute", f"{s}.parquet")
        if os.path.exists(done) and not force:
            continue
        t0 = time.time()
        assert "2025-04-07" <= s <= "2026-12-23"
        day = dt.date.fromisoformat(s)
        p1m = K3.download(assets, day, os.path.join(out, "rows15", "raw", f"1min-{s}.parquet"))
        syms, arr, _ = K3.load_minute_grid(p1m, day)     # footer check before the read
        os.remove(p1m)
        i = good.index(s)
        ms = set(mem.symbol[mem.month == s[:7]])
        ev, gr, cl, rec = session_rows(out, s, syms, arr, E[s], mn[mn.session == s], good[i - 20:i], ms, vc)
        for sub, x in (("ev", ev), ("grid", gr), ("ctl", cl)):
            if x is not None:
                x.to_parquet(os.path.join(out, "rows15", sub, f"{s}.parquet"), index=False)
        rec.to_parquet(done + ".tmp", index=False)
        os.replace(done + ".tmp", done)
        log(f"rows {s}: minutes {len(rec)} ev_rows {0 if ev is None else len(ev)} {time.time() - t0:.1f}s")
    log("rows: shard finished")


# ----------------------------------------------------------------------------------------------------------
# assemble
# ----------------------------------------------------------------------------------------------------------
def fit_lr(X, y):
    """KH-04's fit_lr (analyst_a_who.py), unchanged: plain L2 logistic regression, C = 1.0, lbfgs."""
    import warnings
    from sklearn.linear_model import LogisticRegression
    warnings.simplefilter("ignore", FutureWarning)       # sklearn >= 1.10 renames C; C = 1.0 is what is registered
    m = LogisticRegression(C=1.0, max_iter=2000, tol=1e-8)
    m.fit(X, y)
    return m


def m0_score(X: np.ndarray, coef, intercept) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-(X @ np.asarray(coef, float) + float(intercept))))


def read_rows(out: str, sub: str, sessions: list[str]) -> pd.DataFrame:
    fr = []
    for s in sessions:
        p = os.path.join(out, "rows15", sub, f"{s}.parquet")
        if os.path.exists(p):
            fr.append(pd.read_parquet(p))
    return pd.concat(fr, ignore_index=True)


def raw_z3_minutes(out: str, sessions: list[str], fs: pd.DataFrame) -> dict:
    """{(session, group): minutes with fund |z| >= 3 and a non-zero return, NO stale guard and NO refractory}:
    only used for the stricter control-pool flag pool_ok_strict."""
    res = {}
    ok = fs[fs.fund_ok].set_index(["session", "fund"]).sigma
    for s in sessions:
        F = load_fund(out, s)
        for g, f in B.TRIG.items():
            if (s, f) not in ok.index:
                continue
            r, z = K3.z_series(F[f][0], float(ok.at[(s, f)]), 1)
            with np.errstate(invalid="ignore"):
                res[(s, g)] = np.flatnonzero((np.abs(z) >= B.K_SHOCK) & (r != 0) & (np.arange(NMIN) >= T_LO))
    return res


def hot_flags(pool: pd.DataFrame, sh_all: pd.DataFrame, rawz: dict) -> None:
    """pool_ok: STOCK (all rows are), own sigma available, and not a member of any group (BTC included) whose fund
    had a K = 3 shock at t-30 .. t.  pool_ok_strict: the same with ANY |z| >= 3 fund minute."""
    hot = np.zeros(len(pool), bool)
    hot2 = np.zeros(len(pool), bool)
    grp = pool.group.to_numpy().astype(str)
    shd = {k: v.to_numpy() for k, v in sh_all.groupby(["session", "group"]).t}
    for (s, t), ix in pool.groupby(["session", "t"], sort=False).indices.items():
        for g in B.TRIG:
            m = shd.get((s, g))
            h = m is not None and bool(((m >= t - 30) & (m <= t)).any())
            r = rawz.get((s, g))
            h2 = h or (r is not None and bool(((r >= t - 30) & (r <= t)).any()))
            if h or h2:
                sel = ix[grp[ix] == g]
                hot[sel] |= h
                hot2[sel] |= h2
    pool["grp_shock30"] = hot
    pool["pool_ok"] = pool.has_sigma.to_numpy() & ~hot
    pool["pool_ok_strict"] = pool.has_sigma.to_numpy() & ~hot2


def match_units(units: pd.DataFrame, pool: pd.DataFrame, ok_col: str = "pool_ok", score: str | None = "m0"):
    """PREREG section 6 matched control (KH-04's match_controls with the KH-15 cell and distance).  Pool = rows of
    the SAME session and minute with `ok_col`, not a member of the unit's tagged group, same bin (z1 bin x rng_30
    tercile x rvol_sofar tercile); the 5 nearest by |M0 difference| (ties A-Z); fewer than 5 -> all; none -> no
    control.  Returns (n_cand per unit row, pairs DataFrame or None).  score=None: counts only (no M0 needed)."""
    p = pool[pool[ok_col]].sort_values(["session", "t", "symbol"]).reset_index(drop=True)
    pk = p.groupby(["session", "t", "bin"], sort=False).indices
    pg, psym = p.group.to_numpy().astype(str), p.symbol.to_numpy().astype(str)
    pm = p[score].to_numpy(float) if score else None
    usym = units.symbol.to_numpy().astype(str)
    um = units[score].to_numpy(float) if score else None
    ncand = np.zeros(len(units), int)
    pairs = []
    for (s, t, b, g), ix in units.groupby(["session", "t", "bin", "group"], sort=False).indices.items():
        c = pk.get((s, t, b))
        if c is None:
            continue
        c = c[pg[c] != g]
        if not len(c):
            continue
        own = usym[ix][:, None] == psym[c][None, :]
        ncand[ix] = len(c) - own.sum(axis=1)
        if score is None:
            continue
        D = np.abs(um[ix][:, None] - pm[c][None, :])
        D[own] = np.inf
        order = np.argsort(D, axis=1, kind="stable")[:, :5]
        dd = np.take_along_axis(D, order, axis=1)
        a, k = np.nonzero(np.isfinite(dd))
        pairs.append(pd.DataFrame({"u": ix[a], "ctl_rank": k + 1, "ctl_symbol": psym[c[order[a, k]]],
                                   "d_m0": dd[a, k]}))
    if score is None:
        return ncand, None
    pr = pd.concat(pairs, ignore_index=True) if pairs else pd.DataFrame(columns=["u", "ctl_rank", "ctl_symbol", "d_m0"])
    key = units[["session", "t", "event_id", "tag_kind", "group", "symbol"]].reset_index(drop=True)
    pr = key.iloc[pr.u.to_numpy()].reset_index(drop=True).join(pr[["ctl_rank", "ctl_symbol", "d_m0"]])
    return ncand, pr


def build_block(out: str, blk: str, sessions: list[str], P: dict, m0: dict | None) -> dict:
    """Everything of one block (dev = DEV-score, holdout) -> files; returns its counts."""
    E, mem, sh_all, fs, ct = P["E"], P["mem"], P["sh"], P["fs"], P["ct"]
    sset = set(sessions)
    Eb = E[E.session.isin(sset)]
    pool = read_rows(out, "ev", sessions)
    mins = read_rows(out, "minute", sessions)
    ctl = read_rows(out, "ctl", sessions)
    f64 = {"c_ref", "tf_p_e", "tf_px", "tf_fill"}
    for c in pool.columns:
        if pool[c].dtype == np.float64 and c not in f64:
            pool[c] = pool[c].astype(np.float32)
    pool = pool.merge(Eb[["session", "symbol", "tier", "etb", "hs_x_bp", "atr14", "prev_close", "adv20", "one_r",
                          "beta", "hist_gap"]], on=["session", "symbol"], how="left", validate="many_to_one")
    pool["month"] = pool.session.str[:7]
    gmap = mem.set_index(["month", "symbol"]).group
    assert gmap.index.is_unique
    pool["group"] = gmap.reindex(pd.MultiIndex.from_frame(pool[["month", "symbol"]])).fillna("").to_numpy()
    pool = pool.merge(mins[["session", "t", "n_ranked", "n_y1"]], on=["session", "t"], how="left")
    hot_flags(pool, sh_all[sh_all.session.isin(sset)], raw_z3_minutes(out, sessions, fs))
    pool["z1_bin"] = np.where(pool.has_sigma, np.digitize(pool.z1.to_numpy(float), [1.0, 2.0, 3.0]), -1)
    pool["rng30_t3"] = np.minimum((pool.rng_30_pr.to_numpy(float) * 3).astype(int), 2)
    pool["rvol_t3"] = np.minimum((pool.rvol_sofar_pr.to_numpy(float) * 3).astype(int), 2)
    pool["bin"] = pool.z1_bin * 9 + pool.rng30_t3 * 3 + pool.rvol_t3
    pool["m0"] = m0_score(pool[PR16].to_numpy(float), m0["coef"], m0["intercept"]) if m0 else np.nan
    pool["block"] = blk
    pool = pool.sort_values(["session", "t", "symbol"]).reset_index(drop=True)
    # ---- shocks and units ----
    sh = sh_all[sh_all.registered & sh_all.session.isin(sset)].drop(columns="registered").copy()
    sh["month"] = sh.session.str[:7]
    sh["tier"] = sh.session.map(dict(zip(P["st"].session, P["st"].tier)))
    nmap = mem.groupby(["month", "group"]).size()
    sh["n_map_members"] = nmap.reindex(pd.MultiIndex.from_frame(sh[["month", "group"]])).fillna(0).astype(int).to_numpy()
    ev_cols = ["session", "t", "event_id", "fund", "group", "joint", "side", "z", "month"]
    base = sh[ev_cols].rename(columns={"side": "fund_side", "z": "fund_z"})
    base["src_group"] = base.group
    base["tag_kind"] = np.where(base.group == "BTC", "btc", np.where(base.joint, "joint", "fund_only"))
    rot = base[base.tag_kind == "fund_only"].copy()
    rot["group"] = rot.src_group.map(B.ROT_NEXT)
    rot["tag_kind"] = "rot"
    shd = {k: v.to_numpy() for k, v in sh_all[sh_all.session.isin(sset)].groupby(["session", "group"]).t}
    rot["rot_excl"] = [bool((np.abs(shd.get((s, g), np.array([-999])) - t) <= 30).any())
                       for s, g, t in zip(rot.session, rot.group, rot.t)]
    base["rot_excl"] = False
    tags = pd.concat([base, rot], ignore_index=True)
    memk = mem[["month", "group", "symbol", "best_fund", "resid_corr", "rank"]].rename(
        columns={"rank": "map_rank", "group": "mgroup"})
    tm = tags.merge(memk, left_on=["month", "group"], right_on=["month", "mgroup"], how="inner").drop(columns="mgroup")
    in_e = tm.merge(Eb[["session", "symbol"]], on=["session", "symbol"], how="inner")
    units = tm.merge(pool.drop(columns=["month", "group"]), on=["session", "t", "symbol"], how="inner")
    n_noSig = int((~units.has_sigma).sum())
    units = units[units.has_sigma].reset_index(drop=True)
    key = ["event_id", "tag_kind"]
    nt = units.groupby(key).size().rename("n_tagged")
    units = units.join(nt, on=key)
    units["is_event"] = units.n_tagged >= 8
    units = units.sort_values(["session", "t", "event_id", "tag_kind", "symbol"]).reset_index(drop=True)
    for kind, col in ((None, "n_tagged"), ("rot", "n_tagged_rot")):
        k = sh.event_id.map(nt.xs("rot", level="tag_kind") if kind else nt.droplevel("tag_kind")[
            nt.index.get_level_values("tag_kind") != "rot"])
        sh[col] = k.fillna(0).astype(int).to_numpy()
    sh["n_members_in_E"] = sh.event_id.map(in_e[in_e.tag_kind != "rot"].groupby("event_id").size()).fillna(0).astype(int)
    sh["is_event"] = sh.n_tagged >= 8
    sh["rot_excl"] = sh.event_id.map(rot.set_index("event_id").rot_excl)
    sh["tag_kind"] = np.where(sh.group == "BTC", "btc", np.where(sh.joint, "joint", "fund_only"))
    sh["n_hits_t"] = sh.event_id.map(units[units.tag_kind != "rot"].groupby("event_id").y.sum()).fillna(0).astype(int)
    # ---- lane-A control minutes ----
    c = ct[ct.session.isin(sset)].merge(units.loc[units.tag_kind != "rot", ["event_id", "symbol"]], on="event_id")
    c = c.merge(ctl.rename(columns={"t": "t_ctl"}), on=["session", "t_ctl", "symbol"], how="inner")
    cm = c.groupby(["session", "event_id", "fund", "group", "t", "t_ctl", "ctl_rank", "n_cand"], as_index=False).agg(
        n_members=("y", "size"), n_hits=("y", "sum"))
    cm = ct[ct.session.isin(sset)].drop(columns="part").merge(
        cm, on=["session", "event_id", "fund", "group", "t", "t_ctl", "ctl_rank", "n_cand"], how="left")
    cm[["n_members", "n_hits"]] = cm[["n_members", "n_hits"]].fillna(0).astype(int)
    cm = cm.merge(sh[["event_id", "tag_kind", "joint", "n_tagged", "n_hits_t", "is_event"]], on="event_id")
    cm = cm.merge(mins[["session", "t", "n_ranked", "n_y1"]].rename(
        columns={"t": "t_ctl", "n_ranked": "n_ranked_ctl", "n_y1": "n_y1_ctl"}), on=["session", "t_ctl"], how="left")
    sh["n_ctl_minutes"] = sh.event_id.map(cm.groupby("event_id").size()).fillna(0).astype(int)
    # ---- day list ----
    dl = []
    for s in sessions:
        d = pd.read_parquet(os.path.join(out, "day", f"{s}.parquet")).merge(
            Eb.loc[Eb.session == s, ["symbol", "atr14", "kind", "tier"]], on="symbol", how="inner")
        sy = d.symbol.to_numpy().astype(str)
        for sd, side in (("u", "up"), ("d", "down")):
            v = (d[f"wd_mv_{sd}"] / d.atr14).to_numpy(float)
            r = B4.rank_desc(v, sy, np.ones(len(d), bool))
            x = d[(r >= 1) & (r <= 25)]
            dl.append(pd.DataFrame({"session": s, "tier": x.tier, "symbol": x.symbol, "side": side,
                                    "rank": r[(r >= 1) & (r <= 25)], "move_atr": v[(r >= 1) & (r <= 25)],
                                    "m_dec": x[f"wd_mdec_{sd}"], "m_ext": x[f"wd_mext_{sd}"],
                                    "dec_px": x[f"wd_decpx_{sd}"], "ext_px": x[f"wd_extpx_{sd}"],
                                    "kind": x.kind, "n_E": len(d)}))
    dl = pd.concat(dl, ignore_index=True).sort_values(["session", "side", "rank"])
    dl["group"] = gmap.reindex(pd.MultiIndex.from_arrays([dl.session.str[:7], dl.symbol])).fillna("").to_numpy()
    dl["block"] = blk
    # ---- matching (pairs need M0: DEV only before the freeze; counts need only the bins) ----
    nc, pairs = match_units(units, pool, "pool_ok", "m0" if m0 else None)
    units["n_cand"] = nc
    units["n_cand_strict"], _ = match_units(units, pool, "pool_ok_strict", None)
    sub = "" if blk == "dev" else "locked"
    os.makedirs(os.path.join(out, "locked"), exist_ok=True)
    files = {"shocks15": sh, "units15": units, "pool15": pool, "ctrlmin15": cm, "daycat15": dl}
    if pairs is not None:
        files["ctrl15"] = pairs
    info = {}
    for stem, df in files.items():
        p = os.path.join(out, sub, f"{stem}_{blk}.parquet")
        df.to_parquet(p, index=False)
        info[f"{'locked/' if sub else ''}{stem}_{blk}.parquet"] = {"rows": int(len(df)), "cols": int(df.shape[1]),
                                                                  "sha256": sha(p), "bytes": os.path.getsize(p)}
    cnt = block_counts(blk, sessions, Eb, sh, units, pool, cm, dl, mins, P["fs"], n_noSig)
    cnt["files"] = info
    return cnt


def block_counts(blk, sessions, Eb, sh, units, pool, cm, dl, mins, fs, n_nosig) -> dict:
    fsb = fs[fs.session.isin(set(sessions))]
    c = {"sessions": len(sessions), "E_rows": int(len(Eb)),
         "E_per_session_median": float(Eb.groupby("session").size().median()),
         "E_per_session_min": int(Eb.groupby("session").size().min()),
         "event_minutes": int(mins.is_ev.sum()),
         "event_minutes_with_fewer_than_25_ranked": int((mins.is_ev & (mins.n_ranked < 25)).sum()),
         "event_minutes_with_fewer_than_25_on_a_side": int((mins.is_ev & ((mins.n_up25 < 25) | (mins.n_dn25 < 25))).sum()),
         "ranked_per_event_minute_median": float(mins.n_ranked[mins.is_ev].median()),
         "label_positives_per_event_minute_median": float(mins.n_y1[mins.is_ev].median()),
         "fact_cells_missing_at_event_and_grid_minutes": int(mins.n_fact_missing.fillna(0).sum()),
         "shocks_all": int(len(sh)), "shocks_by_tag_kind": {k: int(v) for k, v in sh.tag_kind.value_counts().items()},
         "shocks_spy_z_missing": int(sh.spy_z_missing.sum()),
         "shocks_fund_volume_under_10pct_of_clock_norm": int((sh.vol_t < 0.1 * sh.vol_norm_t).sum()),
         "member_rows_dropped_no_own_sigma": n_nosig,
         "pool_rows": int(len(pool)), "pool_ok_rows": int(pool.pool_ok.sum()),
         "pool_ok_strict_rows": int(pool.pool_ok_strict.sum()), "pool_rows_no_sigma": int((~pool.has_sigma).sum()),
         "units_by_tag_kind": {k: int(v) for k, v in units.tag_kind.value_counts().items()},
         "tf_side_zero_or_missing_units": int((units.tf_side == 0).sum()),
         "tf_no_entry_units": int((units.tf_m_e < 0).sum()), "tf_valid_units": int(units.tf_valid.sum()),
         "tf_side_from_open_units_t_before_1000": int((units.tf_side_src == "open").sum()),
         "units_etb": int(units.etb.sum()), "units_hs_missing": int(units.hs_x_bp.isna().sum()),
         "daycat_rows": int(len(dl)), "daycat_rows_in_a_pooled_group": int(dl.group.isin(B.POOLED).sum()),
         "ctrl_minutes_rows": int(len(cm))}
    g = {}
    for grp in list(B.POOLED) + ["BTC"]:
        f = B.TRIG[grp]
        x = sh[sh.group == grp]
        fo = x[x.tag_kind.isin(["fund_only", "btc"]) & ~x.joint]
        u = units[(units.group == grp) & (units.tag_kind != "rot") & ~units.joint]
        ue = u[u.is_event]
        pres = fsb[fsb.fund == f]
        g[grp] = {"fund": f, "presence_ok_sessions": int(pres.pres_ok.sum()), "sessions": int(len(pres)),
                  "presence_ok_share": round(float(pres.pres_ok.mean()), 4),
                  "shocks": int(len(x)), "joint_shocks": int(x.joint.sum()), "fund_only_shocks": int(len(fo)),
                  "fund_only_events_ge8_tagged": int(fo.is_event.sum()),
                  "tagged_per_fund_only_shock_median": float(fo.n_tagged.median()) if len(fo) else 0.0,
                  "tagged_per_fund_only_shock_p10_p90": [float(fo.n_tagged.quantile(q)) for q in (0.1, 0.9)] if len(fo) else [],
                  "fund_only_units_in_events": int(len(ue)),
                  "fund_only_units_in_events_no_control": int((ue.n_cand == 0).sum()),
                  "fund_only_events_without_ctl_minutes": int((fo.is_event & (fo.n_ctl_minutes == 0)).sum()),
                  "sessions_with_a_fund_only_event": int(fo[fo.is_event].session.nunique())}
    c["groups"] = g
    return c


def infra(cnt: dict, st: pd.DataFrame, fs: pd.DataFrame, mem: pd.DataFrame, cls: pd.DataFrame, out: str) -> dict:
    """PREREG section 9 floors on COUNTS.  Group floor first (dropped groups are not replaced), then the pooled
    floors on the groups left."""
    r = {"groups": {}, "floors": {}, "cell_floors": {}}
    C = r["cell_floors"]
    scored = fs[fs.part.isin(["devscore", "holdout"])]
    keep = []
    for g in B.POOLED:
        d, h = cnt["dev"]["groups"][g], cnt["holdout"]["groups"][g]
        pres = scored[scored.fund == B.TRIG[g]].pres_ok
        med = {b: cnt[b]["groups"][g]["tagged_per_fund_only_shock_median"] for b in ("dev", "holdout")}
        rec = {"presence_share_all_scored_sessions": round(float(pres.mean()), 4),
               "presence_share_dev_score": d["presence_ok_share"], "presence_share_holdout": h["presence_ok_share"],
               "tagged_median_dev_score": med["dev"], "tagged_median_holdout": med["holdout"],
               "fund_only_events_dev_score": d["fund_only_events_ge8_tagged"],
               "fund_only_events_holdout": h["fund_only_events_ge8_tagged"]}
        rec["fail_presence"] = bool(pres.mean() < 0.80)
        rec["fail_presence_if_read_per_block"] = bool(min(d["presence_ok_share"], h["presence_ok_share"]) < 0.80)
        rec["fail_tagged_median"] = bool(min(med.values()) < 8)
        rec["fail_events"] = bool(min(rec["fund_only_events_dev_score"], rec["fund_only_events_holdout"]) < 40)
        rec["kept"] = not (rec["fail_presence"] or rec["fail_tagged_median"] or rec["fail_events"])
        r["groups"][g] = rec
        if rec["kept"]:
            keep.append(g)
    r["groups_kept"] = keep
    F = r["floors"]

    def fl(name, value, floor, ok):
        F[name] = {"value": value, "floor": floor, "pass": bool(ok)}
    fl("groups_left", len(keep), ">= 5 of 8", len(keep) >= 5)
    for b, lab, smin, evmin, emin in (("dev", "dev_score", 160, 120, 500), ("holdout", "holdout", 130, 100, 400)):
        sh = pd.read_parquet(os.path.join(out, "" if b == "dev" else "locked", f"shocks15_{b}.parquet"))
        e = sh[(sh.tag_kind == "fund_only") & sh.is_event & sh.group.isin(keep)]
        fl(f"good_sessions_{lab}", cnt[b]["sessions"], f">= {smin}", cnt[b]["sessions"] >= smin)
        fl(f"sessions_with_an_event_{lab}", int(e.session.nunique()), f">= {evmin}", e.session.nunique() >= evmin)
        fl(f"fund_only_events_{lab}", int(len(e)), f">= {emin}", len(e) >= emin)
        fl(f"median_E_{lab}", cnt[b]["E_per_session_median"], ">= 800", cnt[b]["E_per_session_median"] >= 800)
        share = cnt[b]["event_minutes_with_fewer_than_25_on_a_side"] / max(cnt[b]["event_minutes"], 1)
        fl(f"event_minutes_short_side_share_{lab}", round(share, 5), "<= 1%", share <= 0.01)
        u = pd.read_parquet(os.path.join(out, "" if b == "dev" else "locked", f"units15_{b}.parquet"),
                            columns=["tag_kind", "group", "src_group", "is_event", "n_cand", "rot_excl"])
        p0 = u[(u.tag_kind == "fund_only") & u.is_event & u.group.isin(keep)]
        rot = u[(u.tag_kind == "rot") & u.is_event & u.src_group.isin(keep)]
        pb2 = rot[~rot.rot_excl]
        F[f"p0_units_{lab}"] = {"value": int(len(p0)), "floor": ">= 10,000 (holdout only)",
                                "pass": bool(b == "dev" or len(p0) >= 10000)}
        nm = float((p0.n_cand == 0).mean()) if len(p0) else 1.0
        fl(f"p0_units_without_control_share_{lab}", round(nm, 5), "<= 20%", nm <= 0.20)
        C[f"pb2_units_{lab}"] = {
            "value": int(len(pb2)), "floor": f">= half of P0's units ({len(p0) / 2:.0f})",
            "pass": bool(len(pb2) >= 0.5 * len(p0)), "cell": "PB2 (row 5) and condition H4",
            "rotated_units_in_events_before_the_exclusion": int(len(rot)),
            "left_out_own_fund_shock_within_30_min": int(rot.rot_excl.sum()),
            "of_the_kept_units_tagged_group_also_kept": int(pb2.group.isin(keep).sum()),
            "of_the_kept_units_with_a_matched_control": int((pb2.n_cand > 0).sum())}
    months = sorted({s[:7] for s in st.session[st.good & st.part.isin(["devscore", "holdout"])]})
    have = set(mem.month[mem.group != "BTC"])
    fl("months_without_a_map", sorted(set(months) - have), "none", set(months) <= have)
    late = mem[(mem.group != "BTC") & (mem.win_last >= mem.month + "-01")]
    fl("map_rows_using_month_M_or_later", int(len(late)), "0", len(late) == 0)
    kinds = mem.merge(cls, on="symbol", how="left")
    bad = kinds[(kinds.group != "BTC") & (kinds.kind != "STOCK")]
    fl("pooled_members_not_STOCK", int(len(bad)), "0", len(bad) == 0)
    r["btc_members_not_STOCK_in_class_file"] = sorted(set(kinds.symbol[(kinds.group == "BTC") & (kinds.kind != "STOCK")]))
    r["run_level_infra_fail"] = bool(not all(v["pass"] for v in F.values()))
    r["cells_infra"] = sorted(k for k, v in C.items() if not v["pass"])
    r["note"] = ("PREREG section 8: a missed floor means no verdict for the cells concerned.  `floors` = floors "
                 "that concern the run or the primary cell; `cell_floors` = the PB2 placebo's own floor.")
    return r


def assemble(out: str) -> None:
    st = pd.read_csv(os.path.join(out, "plan", "sessions.csv"))
    st["part"] = st.part.fillna("")
    assert st.session.max() <= "2026-12-23" and pd.to_datetime(st.footer_min_utc).min() >= pd.Timestamp("2025-03-01", tz="UTC")
    good = st[st.good].session.tolist()
    P = {"st": st, "E": pd.read_parquet(os.path.join(out, "plan", "E.parquet")),
         "mem": pd.read_parquet(os.path.join(out, "plan", "members15.parquet")),
         "sh": pd.read_parquet(os.path.join(out, "plan", "shocks.parquet")),
         "fs": pd.read_parquet(os.path.join(out, "plan", "fundstate.parquet")),
         "ct": pd.read_parquet(os.path.join(out, "plan", "ctrl.parquet"))}
    by = lambda p: [s for s in good if B.part_of(s) in p]  # noqa: E731
    for d in ("build", "frozen"):
        os.makedirs(os.path.join(B.RUN, d), exist_ok=True)
    os.makedirs(os.path.join(out, "locked"), exist_ok=True)
    # ---- M0 on DEV-fit (the freeze refits on all 280 DEV sessions: m0fit_devfit + locked/m0fit_devscore) ----
    g1 = read_rows(out, "grid", by(("devfit",)))
    g1.to_parquet(os.path.join(out, "m0fit_devfit.parquet"), index=False)
    g2 = read_rows(out, "grid", by(("inner_purge", "devscore")))
    g2["dev_part"] = g2.session.map(B.part_of)
    g2.to_parquet(os.path.join(out, "locked", "m0fit_devscore.parquet"), index=False)
    m = fit_lr(g1[PR16].to_numpy(float), g1.y.to_numpy().astype(int))
    m0 = {"note": "Educational only — not financial advice. Own-state score M0 fitted on DEV-fit (PREREG section 6).",
          "model": "sklearn LogisticRegression(C=1.0, max_iter=2000, tol=1e-8), L2, lbfgs (KH-04 fit_lr)",
          "features": PR16, "coef": [float(x) for x in m.coef_[0]], "intercept": float(m.intercept_[0]),
          "n_iter": int(m.n_iter_[0]), "sklearn": __import__("sklearn").__version__, "rows": int(len(g1)), "sessions": int(g1.session.nunique()),
          "positives": int(g1.y.sum()), "grid_minutes": list(B.GRID_M0), "fit_window": list(B.DEV_FIT),
          "m0fit_devfit_sha256": sha(os.path.join(out, "m0fit_devfit.parquet"))}
    json.dump(m0, open(os.path.join(B.RUN, "frozen", "m0_devfit.json"), "w"), indent=1)
    log(f"M0: rows {len(g1)} sessions {g1.session.nunique()} iterations {m0['n_iter']}")
    cnt = {"m0fit": {"devfit_rows": int(len(g1)), "devfit_sessions": int(g1.session.nunique()),
                     "locked_devscore_rows": int(len(g2)), "locked_devscore_sessions": int(g2.session.nunique())}}
    del g1, g2
    cnt["dev"] = build_block(out, "dev", by(("devscore",)), P, m0)
    log("dev block written")
    cnt["holdout"] = build_block(out, "holdout", by(("holdout",)), P, None)
    log("holdout block written")
    mem = P["mem"]
    mem.to_parquet(os.path.join(out, "members15.parquet"), index=False)
    cls = B4.load_classes()[["symbol", "kind"]]
    cnt["infra"] = infra(cnt, st, P["fs"], mem, cls, out)
    cnt["plan"] = json.load(open(os.path.join(out, "plan", "plan_counts.json")))
    asg = pd.read_parquet(os.path.join(out, "plan", "assign15.parquet"))
    mc = mem.groupby(["month", "group"]).agg(members=("symbol", "size"), min_corr=("resid_corr", "min"),
                                             median_corr=("resid_corr", "median")).reset_index()
    oc = asg[asg.group != ""].groupby(["month", "group"]).agg(qualified_before_cap=("symbol", "size")).reset_index()
    mc = mc.merge(oc, on=["month", "group"], how="left")
    w = asg.groupby("month").agg(win_first=("win_first", "first"), win_last=("win_last", "first"),
                                 stocks_assigned=("symbol", "size"), funds_used=("n_funds", "first")).reset_index()
    mc = mc.merge(w, on="month", how="left")
    Es = P["E"][["session", "symbol"]].assign(month=P["E"].session.str[:7]).merge(
        mem[["month", "symbol", "group"]], on=["month", "symbol"])
    per = Es.groupby(["month", "group", "session"]).size().groupby(["month", "group"]).median().rename(
        "members_in_E_per_session_median").reset_index()
    mc = mc.merge(per, on=["month", "group"], how="left")
    with open(os.path.join(B.RUN, "build", "member_counts.csv"), "w") as f:
        f.write("# Educational only — not financial advice\n")
        mc.round(4).to_csv(f, index=False)
    with open(os.path.join(B.RUN, "build", "sessions.csv"), "w") as f:
        f.write("# Educational only — not financial advice\n")
        st.to_csv(f, index=False)
    pm = pd.read_csv(os.path.join(B.ROOT, "research", "movehunt_1209", "sector-index", "peermap.csv"))
    x = asg[asg.month == "2025-09"].merge(pm, on="symbol", how="inner")
    cnt["map_2025_09_vs_stored_peermap"] = {
        "common_symbols": int(len(x)), "same_best_fund": int((x.best_fund == x.peer_etf).sum()),
        "members_by_group_here": {k: int(v) for k, v in mem[(mem.month == "2025-09")].group.value_counts().items()},
        "stored_peermap_at_corr_040_same_family": {
            g: int(((pm.peer_etf.isin(v[1])) & (pm.peer_corr >= 0.40)).sum()) for g, v in B.GROUPS.items()}}
    p = os.path.join(out, "members15.parquet")
    cnt["files_other"] = {"members15.parquet": {"rows": int(len(mem)), "cols": int(mem.shape[1]), "sha256": sha(p)},
                          "m0fit_devfit.parquet": {"rows": cnt["m0fit"]["devfit_rows"],
                                                   "sha256": m0["m0fit_devfit_sha256"]},
                          "locked/m0fit_devscore.parquet": {"rows": cnt["m0fit"]["locked_devscore_rows"],
                                                            "sha256": sha(os.path.join(out, "locked", "m0fit_devscore.parquet"))}}
    cnt["note"] = "Educational only — not financial advice. COUNTS only; no outcome statistic."
    json.dump(cnt, open(os.path.join(B.RUN, "build", "build_counts.json"), "w"), indent=1, default=str)
    log("infra: " + json.dumps({"groups_kept": cnt["infra"]["groups_kept"],
                                "run_level_infra_fail": cnt["infra"]["run_level_infra_fail"],
                                "failed": [k for k, v in cnt["infra"]["floors"].items() if not v["pass"]],
                                "cells_infra": cnt["infra"]["cells_infra"]}))
