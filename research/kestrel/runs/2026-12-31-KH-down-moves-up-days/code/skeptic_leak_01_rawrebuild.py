# Educational only — not financial advice
"""KH-06 leak skeptic, step 1: independent rebuild of a sample of features / labels / trade rows from RAW 1-minute
packs with separate code (long-format pandas + my own dense pivot; nothing imported from build_kh03/04/05/06).

Source: "2-year history bars" (bars2y-*) to 2026-10-05, "Live session bars" (bars-*) from 2026-10-06, public release
assets (GET of public files only; no Alpaca, no MarcoFlow).  Locked block 2024-11-01..2025-02-28 never read (assert).
Facts for a decision time are computed AFTER physically deleting every bar starting at or after it.
Prints differences only (no outcome statistic).  Post-hoc skeptic work; scores no configuration.
"""
import datetime as dt, json, os, subprocess, sys
import numpy as np, pandas as pd

S = "/home/user/kh06-scratch"
RAW, RED = f"{S}/skl/raw", f"{S}/skl/red"
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{RUN}/skeptic_leak"
URL = "https://github.com/misiti15/mcf/releases/download/{tag}/1min-{d}.parquet"
TARGETS = ["2026-02-11", "2026-08-12", "2026-10-06", "2026-11-30", "2026-12-16"]
ATR_TARGET = "2026-10-06"


def tag(d):
    return ("bars-" if d >= "2026-10-06" else "bars2y-") + d[:7]


def fetch(d):
    assert d >= "2025-03-03" and not ("2024-11-01" <= d <= "2025-02-28"), "locked block / out of range"
    p = f"{RAW}/1min-{d}.parquet"
    if not os.path.exists(p):
        r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "5", "-o", p + ".tmp", URL.format(tag=tag(d), d=d)])
        assert r.returncode == 0, d
        os.replace(p + ".tmp", p)
    m = pd.read_parquet(p)
    et = m.ts.dt.tz_convert("America/New_York")
    assert (et.dt.strftime("%Y-%m-%d") == d).all()
    m["m"] = et.dt.hour * 60 + et.dt.minute - 570
    m = m[(m.m >= 0) & (m.m < 390) & (m.low > 0)].drop_duplicates(["symbol", "m"], keep="last")
    os.remove(p)
    return m.sort_values(["symbol", "m"]).reset_index(drop=True)


def daily(m):
    g = m.groupby("symbol")
    return pd.DataFrame({"open": g.open.first(), "high": g.high.max(), "low": g.low.min(), "close": g.close.last(),
                         "volume": g.volume.sum()})


def facts(m, cut):
    """Facts from bars starting before minute `cut` ONLY (later bars are deleted first)."""
    x = m[m.m < cut].copy()
    x["tp"] = (x.high + x.low + x.close) / 3 * x.volume
    g = x.groupby("symbol")
    f = pd.DataFrame({"o": g.open.first(), "hi": g.high.max(), "lo": g.low.min(), "c": g.close.last(),
                      "vol": g.volume.sum(), "tpv": g.tp.sum(), "n": g.size(), "mlast": g.m.max()})
    return f


def dense(m, col):
    return m.pivot(index="symbol", columns="m", values=col).reindex(columns=range(390))


def label_down_up(m, m_start):
    """Best 90-minute move per side: decision every 5 min m_start..360, ref = last close before the decision minute,
    extreme over bars starting in [m0, min(m0+89, 384)], >= 5 bars."""
    C, H, L = dense(m, "close"), dense(m, "high"), dense(m, "low")
    Cf = C.ffill(axis=1).to_numpy()
    H, L, P = H.to_numpy(), L.to_numpy(), C.notna().to_numpy()
    n = len(C)
    bd, bu = np.full(n, -np.inf), np.full(n, -np.inf)
    md, mu = np.full(n, -1), np.full(n, -1)
    for m0 in range(m_start, 361, 5):
        k = min(m0 + 89, 384)
        ref = Cf[:, m0 - 1]
        cnt = P[:, m0:k + 1].sum(axis=1)
        with np.errstate(all="ignore"):
            lo = np.nanmin(np.where(P[:, m0:k + 1], L[:, m0:k + 1], np.nan), axis=1) if True else None
            hi = np.nanmax(np.where(P[:, m0:k + 1], H[:, m0:k + 1], np.nan), axis=1)
        ok = (cnt >= 5) & np.isfinite(ref)
        d, u = ref - lo, hi - ref
        ud = ok & (d > bd); bd[ud], md[ud] = d[ud], m0
        uu = ok & (u > bu); bu[uu], mu[uu] = u[uu], m0
    return pd.DataFrame({"mv_d": np.where(np.isfinite(bd), bd, np.nan), "mdec_d": md,
                         "mv_u": np.where(np.isfinite(bu), bu, np.nan), "mdec_u": mu}, index=C.index)


def short_trade(m, e0, one_r):
    """Short at the open of the first bar starting e0..e0+4; stop 1R above on 1-minute highs from the entry bar
    (gap through -> the bar open); else close of the last bar starting <= entry+89 (must be within its last 5 min)."""
    out = {}
    for sym, g in m[m.m >= e0].groupby("symbol"):
        r = one_r.get(sym)
        if r is None or not np.isfinite(r):
            continue
        g0 = g[g.m <= e0 + 4]
        if not len(g0):
            continue
        me, pe = int(g0.m.iloc[0]), float(g0.open.iloc[0])
        w = g[(g.m >= me) & (g.m <= me + 89)]
        stop = pe + r
        hit = w[w.high >= stop]
        if len(hit):
            fill = max(float(hit.open.iloc[0]), stop)
            out[sym] = (me, pe, (pe - fill) / r, True)
        else:
            if w.m.iloc[-1] < me + 89 - 4:
                out[sym] = (me, pe, np.nan, False)
            else:
                out[sym] = (me, pe, (pe - float(w.close.iloc[-1])) / r, False)
    return pd.DataFrame.from_dict(out, orient="index", columns=["me", "pe", "gross_R", "stopped"])


def main():
    st = pd.read_csv(f"{RUN}/build/sessions.csv", dtype=str)
    packs = st.session.tolist()
    good = st[st.good == "True"].session.tolist()
    need = {}
    for t in TARGETS:
        need[t] = {"prev_good": good[good.index(t) - 1], "prev_pack": packs[packs.index(t) - 1]}
    atr_days = good[good.index(ATR_TARGET) - 15: good.index(ATR_TARGET)]
    print("targets", json.dumps(need), "ATR days", atr_days[0], "..", atr_days[-1], flush=True)
    D = {}
    for d in sorted(set(atr_days) | {v["prev_good"] for v in need.values()} | {v["prev_pack"] for v in need.values()}):
        p = f"{RED}/daily-{d}.parquet"
        if not os.path.exists(p):
            daily(fetch(d)).to_parquet(p)
        D[d] = pd.read_parquet(p)
        print("daily", d, len(D[d]), flush=True)
    cols = ["session", "symbol", "prev_close", "atr14", "one_r", "o930", "hi20", "lo20", "vol20", "tpv20", "c950",
            "c1029", "hi60", "lo60", "vol60", "n20", "n60", "a950_mv_d", "a950_mv_u", "a950_mdec_d", "a1030_mv_d",
            "dn950_rank", "up950_rank", "dn1030_rank", "y_dn950", "y_up950", "y_dn1030", "in_e1030", "m_e", "p_e",
            "ts_gross_R", "ts_stopped", "ts_valid", "m_e_1030", "p_e_1030", "ts_gross_R_1030", "ts_valid_1030",
            "gap_s", "mo_s", "vw_s", "lo_d", "pd_ret", "close_prev2", "spy_ret", "rs_spy", "beta", "ssr_f",
            "today_low", "today_close", "prev_is_lag1", "hist_gap"]
    U = pd.read_parquet(f"{S}/universe06.parquet", columns=cols)
    U = U[U.session.isin(TARGETS)]
    res = {}
    for t in TARGETS:
        m = fetch(t)
        u = U[U.session == t].set_index("symbol")
        r = {"rows_E950": int(len(u)), "prev_good": need[t]["prev_good"], "prev_pack": need[t]["prev_pack"]}
        pg, pp = D[need[t]["prev_good"]], D[need[t]["prev_pack"]]
        f20, f60 = facts(m, 20), facts(m, 60)
        rel = lambda a, b: float(np.nanmax(np.abs(a - b) / np.maximum(np.abs(b), 1e-12)))  # noqa: E731
        r["prev_close_vs_prev_GOOD_pack_maxrel"] = rel(pg.close.reindex(u.index).to_numpy(), u.prev_close.to_numpy())
        pcp = pp.close.reindex(u.index).to_numpy()
        r["prev_close_differs_from_prev_PACK_close_rows"] = int((np.abs(pcp - u.prev_close.to_numpy()) > 1e-9).sum())
        r["names_with_lag1_false"] = int((~u.prev_is_lag1).sum())
        for mine, theirs, F in (("o", "o930", f20), ("hi", "hi20", f20), ("lo", "lo20", f20), ("c", "c950", f20),
                                ("vol", "vol20", f20), ("tpv", "tpv20", f20), ("n", "n20", f20),
                                ("c", "c1029", f60), ("hi", "hi60", f60), ("lo", "lo60", f60), ("vol", "vol60", f60)):
            a = F[mine].reindex(u.index).to_numpy(float); b = u[theirs].to_numpy(float)
            if theirs in ("c1029", "hi60", "lo60", "vol60"):
                k = u.in_e1030.to_numpy()
                a, b = a[k], b[k]
            r[f"maxrel_{theirs}"] = rel(a, b)
        # S12 facts recomputed from my truncated facts and THEIR atr14 / prev_close
        a20 = f20.reindex(u.index)
        chk = {"gap_s": (a20.o - u.prev_close) / u.atr14, "mo_s": (a20.c - a20.o) / u.atr14,
               "vw_s": (a20.c - a20.tpv / a20.vol) / u.atr14, "lo_d": (a20.c - a20.lo) / u.atr14,
               "pd_ret": (u.prev_close - u.close_prev2) / u.atr14}
        for k, v in chk.items():
            r[f"maxabs_{k}"] = float(np.nanmax(np.abs(v.to_numpy(float) - u[k].to_numpy(float))))
        r["ssr_f_mismatch_given_ssr_prev_unknown"] = int((((a20.lo <= 0.9 * u.prev_close).to_numpy()) & ~u.ssr_f.to_numpy()).sum())
        # labels: bars before the anchor are deleted except the reference close (kept via m >= anchor-? -> ffill needs it)
        lab = label_down_up(m, 20).reindex(u.index)
        r["maxrel_a950_mv_d"] = rel(lab.mv_d.to_numpy(), u.a950_mv_d.to_numpy(float))
        r["maxrel_a950_mv_u"] = rel(lab.mv_u.to_numpy(), u.a950_mv_u.to_numpy(float))
        r["mdec_d_mismatch"] = int((lab.mdec_d.to_numpy() != u.a950_mdec_d.to_numpy()).sum())
        for side, mv, ycol in (("d", lab.mv_d, "y_dn950"), ("u", lab.mv_u, "y_up950")):
            z = pd.DataFrame({"v": (mv / u.atr14).to_numpy(), "s": u.index.to_numpy()}).dropna()
            top = set(z.sort_values(["v", "s"], ascending=[False, True]).s.head(25))
            r[f"top25_{side}_names_differ"] = len(top ^ set(u.index[u[ycol]]))
        lab10 = label_down_up(m, 60).reindex(u.index)
        z = pd.DataFrame({"v": (lab10.mv_d / u.atr14).to_numpy(), "s": u.index.to_numpy()})[u.in_e1030.to_numpy()].dropna()
        r["top25_d1030_names_differ"] = len(set(z.sort_values(["v", "s"], ascending=[False, True]).s.head(25)) ^ set(u.index[u.y_dn1030]))
        # label uses nothing before the anchor except the reference: delete bars < 15 and recompute the lists
        lab_cut = label_down_up(m[m.m >= 15], 20).reindex(u.index)
        r["label_changed_when_bars_before_0945_deleted"] = int((np.abs(lab_cut.mv_d - lab.mv_d) > 1e-9).sum())
        # trade form (short), both entries, on a fixed sample: every 7th E950 name A-Z + the D25 names
        samp = sorted(set(u.index[::7]) | set(u.index[u.y_dn950]))
        ms = m[m.symbol.isin(samp)]
        for e0, sfx in ((21, ""), (61, "_1030")):
            tr = short_trade(ms, e0, u.one_r.to_dict()).reindex(samp)
            uu = u.loc[samp]
            v = uu[f"ts_valid{sfx}"].to_numpy(bool)
            r[f"trade{sfx}_sample"] = len(samp)
            r[f"trade{sfx}_entry_px_maxrel"] = rel(tr.pe.to_numpy(float)[v], uu[f"p_e{sfx}"].to_numpy(float)[v])
            r[f"trade{sfx}_gross_R_maxabs"] = float(np.nanmax(np.abs(tr.gross_R.to_numpy(float)[v] - uu[f"ts_gross_R{sfx}"].to_numpy(float)[v])))
            r[f"trade{sfx}_valid_mismatch"] = int((np.isfinite(tr.gross_R.to_numpy(float)) != v).sum())
        # SPY states
        sp = m[m.symbol == "SPY"].set_index("m")
        s950 = sp.close[19] / sp.open[0] - 1; s1030 = sp.close[59] / sp.open[0] - 1
        row = st[st.session == t].iloc[0]
        r["spy_ret_950_absdiff"] = abs(s950 - float(row.spy_ret_950)); r["spy_ret_1030_absdiff"] = abs(s1030 - float(row.spy_ret_1030))
        r["S950_mine"] = "up" if s950 > 0.001 else "down" if s950 < -0.001 else "flat"; r["S950_file"] = row.S950
        ex = sp.close.iloc[-1] / sp.close[19] - 1
        r["expost_mine"] = "up" if ex > 0.003 else "down" if ex < -0.003 else "flat"
        # ATR14 with my own daily bars (one target)
        if t == ATR_TARGET:
            dd = pd.concat([D[d].assign(session=d) for d in atr_days]).reset_index().sort_values(["symbol", "session"])
            pc = dd.groupby("symbol").close.shift()
            dd["tr"] = np.fmax(dd.high - dd.low, np.fmax((dd.high - pc).abs(), (dd.low - pc).abs()))
            a = dd.groupby("symbol").tr.apply(lambda x: x.iloc[-14:].mean() if x.notna().sum() >= 14 and len(x) == 15 else np.nan)
            k = ~u.hist_gap.to_numpy()
            r["atr14_maxrel_names_without_gap"] = rel(a.reindex(u.index).to_numpy(float)[k], u.atr14.to_numpy(float)[k])
            r["atr14_compared"] = int(np.isfinite(a.reindex(u.index).to_numpy(float)[k]).sum())
            # basis at the tier seam: 2y close 10-05 against the Live 10-06 open, all pack names with both
            o = daily(m).open; c = D[need[t]["prev_good"]].close
            g = np.log(o / c.reindex(o.index)).dropna()
            r["seam_abs_open_gap_quantiles_all_pack_names"] = {q: float(g.abs().quantile(q)) for q in (0.5, 0.9, 0.99, 0.999)}
            r["seam_names_gap_ge_10pct"] = sorted(g.index[g.abs() >= np.log(1.10)].tolist())[:80]
            r["seam_n_gap_ge_10pct"] = int((g.abs() >= np.log(1.10)).sum())
        res[t] = r
        print(t, json.dumps(r), flush=True)
    json.dump(res, open(f"{OUT}/01_rawrebuild.json", "w"), indent=1)


if __name__ == "__main__":
    main()
