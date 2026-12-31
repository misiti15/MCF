# Educational only — not financial advice
"""KH-06 costs skeptic, step 1 (no network): reproduce C1, check LR8 against mcf.costs, recompute the trade from the
stored minute window, charged cost levels, entry one minute later, short-sale restriction and borrow sensitivity,
and the WHO signal restricted to names that can be shorted. POST-HOC throughout; bar study, engine "KH-04 bar-return
event study with costs"."""
from __future__ import annotations

import io
import json

import numpy as np
import pandas as pd

from skeptic_costs_common import (HEAD, OUT, S, cost_model, day_stats, fmt, load_block, lr8_dollars, lr8_vec, rank_in_session,
                                  ser_stats, sessions, strict_vec)

BUF = io.StringIO()
CFG = []
W0 = 21


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    BUF.write(s + "\n")


def cfg(name):
    CFG.append(name)


def recompute(u: pd.DataFrame, delay: int = 0) -> pd.DataFrame:
    """Own recomputation of the short from win/<session>.npz (O,H,L of minutes 21..118). delay = minutes after 09:51
    for the entry (entry at that bar's OPEN; exit still the registered px90 instant)."""
    ev = u[u.ev]
    out = []
    for s, d in ev.groupby("session"):
        z = np.load(f"{S}/win/{s}.npz")
        pos = pd.Series(np.arange(len(z["syms"])), index=z["syms"].astype(str)).reindex(d.symbol.values)
        ok = pos.notna().to_numpy()
        p = pos.to_numpy()[ok].astype(int)
        O, H = z["O"][p], z["H"][p]
        m = d.m_e.to_numpy()[ok].astype(int) + delay
        k = m - W0
        cols = np.arange(O.shape[1])[None, :]
        pe = O[np.arange(len(p)), k]
        if delay == 0:
            pe = d.p_e.to_numpy(float)[ok]
        one_r = d.one_r.to_numpy(float)[ok]
        stop = pe + one_r
        w = (cols >= k[:, None]) & (cols <= (d.m_e.to_numpy()[ok].astype(int) - W0 + 89)[:, None]) & np.isfinite(H)
        hit = w & (H >= stop[:, None])
        anyh = hit.any(axis=1)
        jj = hit.argmax(axis=1)
        fill = np.where(anyh, np.maximum(O[np.arange(len(p)), jj], stop), np.nan)
        px90 = d.px90.to_numpy(float)[ok]
        ex = np.where(anyh, fill, px90)
        gross = (pe - ex) / one_r
        out.append(pd.DataFrame({"session": s, "symbol": d.symbol.values[ok], "pe2": pe, "ex2": ex, "stopped2": anyh,
                                 "gross2": gross, "one_r": one_r, "open_e": O[np.arange(len(p)), d.m_e.to_numpy()[ok].astype(int) - W0]}))
    return pd.concat(out, ignore_index=True)


def main():
    ses = sessions()
    res = {}
    for blk in ("dev", "holdout"):
        u = load_block(blk)
        u["S950"] = u.session.map(ses.S950)
        u["expost"] = u.session.map(ses.expost_type)
        e = u[u.ev].copy()
        P(f"\n================ {blk.upper()} ({u.session.nunique()} sessions, {len(u):,} rows) ================")
        P("## A. reproduce C1 (registered rows)")
        for k, lab in (("ts_gross_R", "before costs"), ("ts_R_lr8", "LR8"), ("ts_R_strict", "LR8-strict"),
                       ("ts_R_quote", "at the quote (11:21 table)"), ("ts_R_shB", "shadow fills B (analyst formula)")):
            st = day_stats(e, k)
            res[f"{blk}_C1_{k}"] = st
            P(f"C1 {lab:34s} {fmt(st)} | per-trade {st['per_trade']:+.3f}")
        P("stop rate", round(e.ts_stopped.mean(), 3))

        P("\n## B. LR8 arithmetic against mcf.costs.lot_costs (600 sampled C1 shorts)")
        ex_px = np.where(e.ts_stopped, e.ts_fill, e.px90).astype(float)
        e["exit_px"] = ex_px
        smp = e.sample(600, random_state=7)
        ref = np.array([lr8_dollars(-1, r.p_e, r.exit_px, bool(r.ts_stopped), r.session) for r in smp.itertuples()])
        implied = (smp.ts_gross_R - smp.ts_R_lr8).to_numpy() * smp.one_r.to_numpy()
        P("builder LR8 $/share minus mcf.costs.lot_costs: max abs", f"{np.abs(implied - ref).max():.6f}",
          "mean", f"{(implied - ref).mean():+.6f}", "| in R: max", f"{(np.abs(implied - ref) / smp.one_r).max():.4f}")
        vec = np.concatenate([lr8_vec(np.full(len(g), -1), g.p_e.to_numpy(float), g.exit_px.to_numpy(float), g.ts_stopped.to_numpy(), s)
                              for s, g in e.groupby("session", sort=False)])
        ee = pd.concat([g for _, g in e.groupby("session", sort=False)])
        ee["R_lr8_exact"] = ee.ts_gross_R.to_numpy() - vec / ee.one_r.to_numpy()
        ee["R_strict_exact"] = ee.ts_gross_R.to_numpy() - strict_vec(ee.p_e.to_numpy(float), ee.exit_px.to_numpy(float), ee.ts_stopped.to_numpy()) / ee.one_r.to_numpy()
        P("own LR8 (exit-price basis):      ", fmt(day_stats(ee, "R_lr8_exact")))
        P("own LR8-strict:                  ", fmt(day_stats(ee, "R_strict_exact")))
        P("max |own - builder| R: lr8", f"{(ee.R_lr8_exact - ee.ts_R_lr8).abs().max():.4f}", "strict", f"{(ee.R_strict_exact - ee.ts_R_strict).abs().max():.4f}")

        P("\n## C. own recomputation of the short from the minute window")
        r0 = recompute(u, 0).merge(e[["session", "symbol", "ts_gross_R", "ts_stopped", "p_e"]], on=["session", "symbol"])
        P("rows", len(r0), "of", len(e), "| max |gross diff|", f"{(r0.gross2 - r0.ts_gross_R).abs().max():.2e}", "| stop flags differ", int((r0.stopped2 != r0.ts_stopped).sum()),
          "| p_e != 09:51-bar open on", int((np.abs(r0.open_e - r0.p_e) > 1e-9).sum()))
        P("entry minute: share at 09:51 exactly", round((e.m_e == 21).mean(), 4), "| later", round((e.m_e > 21).mean(), 4))

        P("\n## D. charged cost per trade (R), C1 events")
        for k, lab in (("ts_R_lr8", "LR8"), ("ts_R_strict", "LR8-strict"), ("ts_R_quote", "quote table"), ("ts_R_shB", "shadow B")):
            c = e.ts_gross_R - e[k]
            P(f"{lab:12s} mean {c.mean():.3f} median {c.median():.3f} | stopped {c[e.ts_stopped].mean():.3f} not stopped {c[~e.ts_stopped].mean():.3f}")
        P("1R in bp of price: median", round((e.one_r / e.p_e * 1e4).median(), 1), "mean", round((e.one_r / e.p_e * 1e4).mean(), 1))
        cm = cost_model()
        import yaml, os
        from skeptic_costs_common import REPO_ROOT
        c0 = yaml.safe_load(open(os.path.join(REPO_ROOT, "config", "default.yaml")))["costs"]
        one = float(c0.get("slippage_per_share", 0.01)) + e.p_e * float(c0.get("slippage_bps", 1.0)) / 1e4
        stop_cost_r = (2 * one + float(c0.get("stop_slippage_per_share", 0.02))) / e.one_r
        e["cf_fail"] = stop_cost_r > 0.15
        P("ARENA cost filter (stop-exit cost > 0.15R, runner._realism formula): fails", f"{100 * e.cf_fail.mean():.1f}% of C1 events;",
          "of flagged down-movers", f"{100 * e.cf_fail[e.y_dn950].mean():.1f}%")
        cfg(f"{blk}: C1 after the 0.15R cost filter")
        P("C1 LR8-strict, passing the cost filter:", fmt(day_stats(e[~e.cf_fail], "ts_R_strict")))

        P("\n## E. entry one minute later (09:52 open; stop reset; same exit instant) - timing sensitivity")
        cfg(f"{blk}: C1 entry delayed 1 minute")
        r1 = recompute(u[(u.m_e <= 110)], 1).merge(r0[["session", "symbol", "gross2"]].rename(columns={"gross2": "g0"}), on=["session", "symbol"])
        r1 = r1[np.isfinite(r1.gross2)]
        P("gross R at 09:51 open:", fmt(day_stats(r1, "g0")))
        P("gross R at 09:52 open:", fmt(day_stats(r1, "gross2")))
        r1["d"] = r1.gross2 - r1.g0
        P("difference (late - on time):", fmt(day_stats(r1, "d")))

        P("\n## F. short-sale restriction (bar proxy: prior session low or today's regular-hours low before entry <= 0.90 x close before)")
        t = u[u.top & u.ts_valid]
        P("top-50 rows with a valid trade", len(t), "| restricted", f"{100 * t.ssr950.mean():.1f}%", "(carried from yesterday", f"{100 * t.ssr_prev.mean():.1f}%,",
          "tripped today before 09:51", f"{100 * (t.ssr_today950 & ~t.ssr_prev).mean():.1f}%)", "| all eligible", f"{100 * u[u.ts_valid].ssr950.mean():.1f}%")
        td = t[t.y_dn950]
        P("flagged down-movers (top 50 & D25):", len(td), "| restricted", f"{100 * td.ssr950.mean():.1f}%", "| not common", f"{100 * (~td.common).mean():.1f}%",
          "| common, not ETB", f"{100 * (td.common & ~td.etb).mean():.1f}%", "| shortable", f"{100 * td.shortable950.mean():.1f}%")
        # near the trigger: common+etb, not restricted, already down 7-10% vs prior close at the entry
        dn = e.p_e / e.prev_close - 1
        e["near"] = dn <= -0.07
        P("C1 events already down >= 7% vs prior close at entry (a further 3% trips the rule):", f"{100 * e.near.mean():.1f}%")
        # tripped during the hold
        trip = []
        for s, d in e.groupby("session"):
            z = np.load(f"{S}/win/{s}.npz")
            pos = pd.Series(np.arange(len(z["syms"])), index=z["syms"].astype(str)).reindex(d.symbol.values).to_numpy().astype(int)
            L = z["L"][pos]
            k = d.m_e.to_numpy().astype(int) - W0
            cols = np.arange(L.shape[1])[None, :]
            w = (cols >= k[:, None]) & (cols <= (k + 89)[:, None])
            trip.append(pd.Series((np.where(w, L, np.inf).min(axis=1) <= 0.90 * d.prev_close.to_numpy()), index=d.index))
        e["trip_hold"] = pd.concat(trip)
        P("C1 events that trip the rule DURING the 90 minutes (entry no longer possible at market from then):", f"{100 * e.trip_hold.mean():.2f}%",
          "| of flagged down-movers", f"{100 * e.trip_hold[e.y_dn950].mean():.1f}%")
        cfg(f"{blk}: beside row, top-50 restricted names if shorted")
        for lab, m in (("restricted (cannot be sold short at market)", t.ssr950), ("not common / class unknown", ~t.common & ~t.ssr950),
                       ("common, not ETB", t.common & ~t.etb & ~t.ssr950)):
            P(f"BESIDE, not tradable - top-50 {lab}: LR8-strict", fmt(day_stats(t[m], "ts_R_strict")), "| gross", f"{day_stats(t[m], 'ts_gross_R').get('avg', float('nan')):+.3f}")
        # ranker's ssr_f weight: how many of the list's slots go to names that cannot be shorted
        P("top-50 slots a session: shortable event", round(u[u.ev].groupby("session").size().mean(), 1), "| restricted", round(u[u.top & u.ssr950].groupby("session").size().reindex(u.session.unique(), fill_value=0).mean(), 1),
          "| not common/unknown", round(u[u.top & ~u.common].groupby("session").size().reindex(u.session.unique(), fill_value=0).mean(), 1))

        P("\n## G. borrow sensitivity (the ETB flag is ONE December-2026 snapshot): stricter liquidity proxies for 'could be borrowed then'")
        for lab, m in (("price >= $10 and ADV20 >= $20M", (e.p_e >= 10) & (e.adv20 >= 20e6)), ("price >= $20 and ADV20 >= $50M", (e.p_e >= 20) & (e.adv20 >= 50e6)),
                       ("price >= $20 and ADV20 >= $100M", (e.p_e >= 20) & (e.adv20 >= 100e6))):
            cfg(f"{blk}: C1 with borrow proxy {lab}")
            P(f"C1 LR8-strict, {lab}: share {100 * m.mean():.0f}% |", fmt(day_stats(e[m], "ts_R_strict")))
        P("C1 events: price < $10", f"{100 * (e.p_e < 10).mean():.1f}%", "| ADV20 < $20M", f"{100 * (e.adv20 < 20e6).mean():.1f}%", "| median price", round(e.p_e.median(), 1), "| median ADV20 $M", round(e.adv20.median() / 1e6))

        P("\n## H. WHO signal restricted to names that can be shorted (rank and target inside shortable & valid rows)")
        sh = u[u.shortable950 & u.ts_valid].copy()
        for nm in ("RDN950", "RSF950"):
            sh["r_" + nm] = sh.groupby("session")["rk_" + nm].rank(method="first") - 1
        nD = sh.groupby("session").y_dn950.sum()
        P("shortable down-movers a session (of 25): mean", round(nD.mean(), 2), "| shortable universe a session", round(sh.groupby("session").size().mean()))
        rows = {}
        for nm in ("RDN950", "RSF950"):
            rows[nm] = 100 * sh[sh["r_" + nm] < 50].groupby("session").y_dn950.sum().reindex(nD.index, fill_value=0) / nD
        base = 100 * 50 / sh.groupby("session").size()
        for lab, idx in (("all sessions", nD.index), ("S950 up-state", nD.index[nD.index.map(ses.S950) == "up"]),
                         ("ex-post up days (description)", nD.index[nD.index.map(ses.expost_type) == "up"])):
            cfg(f"{blk}: shortable-only recall@50 RDN vs RSF, {lab}")
            a, b = rows["RDN950"].loc[idx], rows["RSF950"].loc[idx]
            P(f"[{lab}] recall@50 of shortable D25: RDN950 {a.mean():.2f}% | RSF950 {b.mean():.2f}% | random {base.loc[idx].mean():.2f}% | RDN - RSF:", fmt(ser_stats(a - b), 2))
            pr = sh[(sh.r_RDN950 < 50) & sh.session.isin(idx)]
            P(f"   precision of the 50 shortable names: {100 * pr.y_dn950.mean():.1f}% down list, {100 * pr.y_up950.mean():.1f}% up list | base {100 * sh[sh.session.isin(idx)].y_dn950.mean():.2f}%")
            for nm in ("RDN950", "RSF950"):
                cfg(f"{blk}: short the 50 best shortable names of {nm}, {lab}")
                tr = sh[(sh["r_" + nm] < 50) & sh.session.isin(idx)]
                P(f"   short all 50 ({nm}): gross", f"{day_stats(tr, 'ts_gross_R')['avg']:+.3f}", "| LR8-strict", fmt(day_stats(tr, "ts_R_strict")))
        P("\n## I. C1 by decision-time state and ex-post type (reproduction + level of all shortable names)")
        for lab, col, val in (("S950 up", "S950", "up"), ("ex-post up (description)", "expost", "up"), ("ex-post down (description)", "expost", "down")):
            P(f"C1 {lab}: LR8-strict", fmt(day_stats(e[e[col] == val], "ts_R_strict")), "| ALL shortable names:", f"{day_stats(sh[sh[col] == val], 'ts_R_strict')['avg']:+.3f}")
        e.to_parquet(f"{S}/sk_costs/c1_events_{blk}.parquet")
    json.dump({"note": HEAD, "configs_posthoc": CFG, "n_configs": len(CFG), "stats": res}, open(f"{OUT}/01_summary.json", "w"), indent=1, default=float)
    open(f"{OUT}/01_out.txt", "w").write(HEAD + "\n" + BUF.getvalue())


if __name__ == "__main__":
    main()
