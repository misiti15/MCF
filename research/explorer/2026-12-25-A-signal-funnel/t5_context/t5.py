"""A9 T5 CONTEXT: description only, no verdict, no per-setup rule (rule 26). Sources are labelled Live / Yardstick / What-if / Shadow.
(a) per family, (b) the daily stop and the clock, (c) the runner's raw what-if vs the Yardstick, (d) Shadow vs the Yardstick,
(e) wide spreads that were narrow later. R = |ref - stop| basis after costs unless a column says otherwise. The Yardstick is shown BEFORE any bias
correction. 15 sessions (12-02 and 12-15 out). Educational only - not financial advice.
Run: PYTHONPATH=/home/user/MCF python t5.py"""
import json
import os
import sqlite3
import sys

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
T = "/tmp/claude-0/-home-user-MCF/b03ec55f-b97e-5313-87fe-06ca5bec3d9b/scratchpad/tree"
OUT = os.path.dirname(os.path.abspath(__file__))
A = f"{OUT}/.."
ACC = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]
SIX = ["SPREAD", "SPREAD-STOP", "COST", "DAILY-STOP", "BURST", "HELD"]
PART = ["2026-12-02", "2026-12-15"]
RES = {"label": "CONTEXT, description only, no verdict. Educational only - not financial advice."}


def r4(v):
    if isinstance(v, dict):
        return {str(k): r4(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [r4(x) for x in v]
    if isinstance(v, (float, np.floating)):
        return None if not np.isfinite(v) else round(float(v), 4)
    return int(v) if isinstance(v, np.integer) else v


def day_t(m):
    m = m.dropna()
    return float(m.mean() / (m.std(ddof=1) / np.sqrt(len(m)))) if len(m) > 2 and m.std(ddof=1) > 0 else np.nan


def symday(x, col="r_yard"):
    return x.groupby(["date", "symbol"])[col].mean()


def stats(x, col="r_yard"):
    """symbol-day collapse (AMENDMENTS 13), then every session equal (14), all sessions with a row (no 5+ floor: description)"""
    sd = symday(x, col)
    m = sd.groupby("date").mean().sort_values(ascending=False)
    n = len(m)
    up = m.clip(lower=0).sum()
    return {"opps": len(x), "symbol_days": len(sd), "sessions": n, "mean_session_eq": m.mean(), "mean_symbol_day": sd.mean(),
            "mean_opp": x[col].mean(), "wo_best_day": m.iloc[1:].mean() if n > 1 else np.nan,
            "wo_top2_days": m.iloc[2:].mean() if n > 2 else np.nan, "day_t": day_t(m), "days_positive": float((m > 0).mean()),
            "best_day_share_of_plus": m.iloc[0] / up if up > 0 else np.nan}


def load():
    o = pd.read_csv(f"{A}/build/opps.csv.gz", dtype={"bar_time": str}, low_memory=False)
    y = pd.read_csv(f"{A}/t2_yardstick/yard.csv.gz")
    m = pd.read_csv(f"{A}/t4_mask/mask.csv.gz")
    m = m[m.kind == "blocked"][["opp_id", "masked", "unknown"]]
    o = o.merge(y.drop(columns="taken"), on="opp_id", how="left", validate="1:1").merge(m, on="opp_id", how="left", validate="1:1")
    o["R_day"] = ~o.date.isin(PART)
    o["hr"] = o.ts_et.str[11:13].astype(int)
    o["mins"] = o.hr * 60 + o.ts_et.str[14:16].astype(int)
    S, W, H = [], [], []
    for a in ACC:
        c = sqlite3.connect(f"file:{T}/{a}/journal.db?mode=ro", uri=True)
        q = "select * from {} where run_id={} and {} between '2026-12-02' and '2026-12-24'"
        s, w = pd.read_sql(q.format("signals", "1", "day"), c), pd.read_sql(q.format("trades", 2, "date"), c)
        h = pd.read_sql(q.format("trades", 3, "date"), c)
        hs = pd.read_sql(q.format("signals", 3, "day"), c)
        c.close()
        h = h.merge(hs[hs.status == "shadow_entered"][["broker_order_id", "ref_price", "stop", "ts"]].rename(columns={"stop": "sig_stop"}),
                    on="broker_order_id", how="left", validate="1:1")
        hs = hs[hs.status == "shadow_skipped"]
        for z in (s, w, h, hs):
            z["account"] = a
        S.append(s), W.append(w), H.append((h, hs))
    return o, pd.concat(S, ignore_index=True), pd.concat(W, ignore_index=True), \
        pd.concat([x[0] for x in H], ignore_index=True), pd.concat([x[1] for x in H], ignore_index=True)


def oid(d, day="day"):
    return d[day].astype(str).str[:10] + "|" + np.where(d.account != "graveyard", "arena", "gy") + "|" + d.strategy + "|" + d.symbol + "|" \
        + np.where(d.side > 0, "L", "S")


def part_a(o):
    rows = []
    b = o[(o.gate != "TAKEN") & o.R_day & (o.status == "ok") & (o.masked == 0) & o.gate.isin(SIX)]
    tk = o[(o.gate == "TAKEN") & o.R_day & (o.status == "ok")]
    for ar in (True, False):
        for g, x in [("ALL SIX", b[b.arena == ar]), *b[b.arena == ar].groupby("gate")]:
            for f, z in x.groupby("family"):
                if len(z) < 20 or z.date.nunique() < 5:
                    continue
                t = tk[(tk.arena == ar) & (tk.family == f)]
                rows.append({"scope": "arena" if ar else "graveyard", "gate": g, "family": f, "setups": z.setup.nunique(),
                             **stats(z), "unknown_share": z.unknown.mean(),
                             "taken_n": len(t), "taken_yardstick_mean_session_eq": stats(t)["mean_session_eq"] if len(t) else np.nan,
                             "taken_live_mean_session_eq": stats(t, "live_r_ref")["mean_session_eq"] if len(t) else np.nan})
    d = pd.DataFrame(rows)
    d.round(4).to_csv(f"{OUT}/a_family.csv", index=False)
    s = d[(d.scope == "arena") & (d.gate != "ALL SIX")]
    from scipy import stats as sp
    p = 2 * sp.t.sf(s.day_t.abs(), s.sessions - 1)
    RES["a_family"] = r4({"source": "Yardstick, unmasked blocked opportunities, before bias correction", "arena_cells_gate_x_family": len(s),
                          "cells_mean_above_0": int((s.mean_session_eq > 0).sum()), "cells_wo_best_day_above_0": int((s.wo_best_day > 0).sum()),
                          "cells_raw_p_below_0.05_positive": int(((p < .05) & (s.day_t > 0)).sum()),
                          "cells_raw_p_below_0.05_negative": int(((p < .05) & (s.day_t < 0)).sum()),
                          "expected_by_chance_two_sided": len(s) * .05, "smallest_raw_p": float(p.min()), "bonferroni_smallest_p": min(1, float(p.min() * len(s)))})
    print(d[["scope", "gate", "family", "opps", "symbol_days", "sessions", "mean_session_eq", "mean_symbol_day", "wo_best_day", "wo_top2_days",
             "day_t", "days_positive", "taken_yardstick_mean_session_eq", "taken_n"]].round(3).to_string())


def part_b(o, s):
    s = s.assign(opp_id=oid(s))
    out, rows, setups = {}, [], []
    st = s[(s.reason.fillna("").str.startswith("setup daily loss limit")) & (s.status == "skipped")].copy()
    stopped = st.groupby(["day", "account", "strategy"]).ts.min().rename("stop_first")       # incl. rows after an own fill
    for ar, lab in ((True, "arena"), (False, "graveyard")):
        x = o[o.arena == ar].merge(stopped.reset_index().rename(columns={"day": "date", "strategy": "setup"}), on=["date", "account", "setup"], how="left")
        x["is_stopped"] = x.stop_first.notna()
        t, b = x[x.gate == "TAKEN"], x[x.gate == "DAILY-STOP"]
        ts = t[t.is_stopped]
        k = ["date", "account", "setup"]
        med = pd.DataFrame({"blocked": b.groupby(k).mins.median(), "taken": ts.groupby(k).mins.median(),
                            "last_taken": ts.groupby(k).mins.max(), "first_blocked": b.groupby(k).mins.min()}).dropna()
        c = {"stopped_setup_days_seen": int(stopped.reset_index().account.ne("graveyard").eq(ar).sum()), "with_blocked_and_taken": len(med),
             "median_clock_blocked": b.mins.median(), "median_clock_taken_same_setups": ts.mins.median(),
             "median_clock_taken_never_stopped": t[~t.is_stopped].mins.median(),
             "within_setup_day_median_gap_min": (med.blocked - med.taken).median(),
             "within_setup_day_gap_q25_q75": list((med.blocked - med.taken).quantile([.25, .75])),
             "last_fill_to_first_blocked_min_median": (med.first_blocked - med.last_taken).median(),
             "blocked_after_last_fill_share": float((med.first_blocked >= med.last_taken).mean())}
        for v in ("open", "closed"):
            q = b[b.gate_sub == f"daily_stop_{v}"]
            if len(q):
                c[f"median_clock_blocked_{v}"] = q.mins.median()
        # clock-matched: each blocked cell (date x side x hour) weighted by its blocked count
        b, t = b[b.R_day & (b.status == "ok")], t[t.R_day & (t.status == "ok")]
        # a setup that reached -2R but signalled nothing afterwards leaves no block row: count them (closed Live R of first fills)
        z = x[(x.gate == "TAKEN") & ~x.is_stopped].sort_values("exit_time")
        low = z.groupby(k).live_r.cumsum().groupby([z[i] for i in k]).min()
        c["setup_days_at_-2R_closed_without_a_later_signal"] = int((low <= -2).sum())
        ref = {"never_stopped_that_day (look-ahead)": t[~t.is_stopped],
               "any_setup_filled_at_that_hour (not stopped YET, no look-ahead)": t, "later_stopped_setups_own_fills (biased by design)": t[t.is_stopped]}
        for tag, bb in (("clock_matched_all_blocked", b), ("clock_matched_unmasked", b[b.masked == 0]),
                        ("clock_matched_unmasked_known_only", b[(b.masked == 0) & (b.unknown == 0)])):
            c[tag] = {}
            cells = bb.groupby(["date", "side", "hr"]).agg(w=("opp_id", "size"), blocked=("r_yard", "mean"))
            for n, z in ref.items():
                for src, col in (("Live", "live_r_ref"), ("Yardstick", "r_yard")):
                    m = z.groupby(["date", "side", "hr"])[col].agg(["mean", "size"])
                    j = cells.join(m, how="inner")
                    j = j[j["size"] >= 5]
                    e = j.assign(bw=j.blocked * j.w, tw=j["mean"] * j.w).groupby("date")[["bw", "tw", "w"]].sum()
                    db, dt = e.bw / e.w, e.tw / e.w
                    c[tag][f"{n} | {src}"] = {"blocked_opps_covered": int(j.w.sum()), "of": int(cells.w.sum()), "sessions": len(e),
                        "blocked_yardstick": db.mean(), "taken_same_clock": dt.mean(), "difference": (db - dt).mean(), "difference_day_t": day_t(db - dt),
                        "difference_wo_best_day": (db - dt).sort_values().iloc[:-1].mean()}
        c["taken_all_hours"] = {n: {"n": len(z), "live": stats(z, "live_r_ref"), "yardstick": stats(z)["mean_session_eq"]} for n, z in
                                (("never_stopped", t[~t.is_stopped]), ("later_stopped", t[t.is_stopped]))}
        c["blocked_yardstick_all"] = stats(b)
        c["blocked_yardstick_unmasked"] = stats(b[b.masked == 0])
        for h in sorted(t.hr.unique()):
            q, u, z = b[b.hr == h], t[(t.hr == h) & ~t.is_stopped], t[t.hr == h]
            rows.append({"scope": lab, "hour_et": h, "blocked_opps": len(q), "blocked_yardstick_mean": q.r_yard.mean(), "all_taken_n": len(z),
                         "all_taken_live_mean": z.live_r_ref.mean(), "all_taken_yardstick_mean": z.r_yard.mean(), "never_stopped_taken_n": len(u),
                         "never_stopped_live_mean": u.live_r_ref.mean(), "never_stopped_yardstick_mean": u.r_yard.mean()})
        med["scope"] = lab
        setups.append(med)
        out[lab] = c
    d = pd.DataFrame(rows)
    d.round(4).to_csv(f"{OUT}/b_clock.csv", index=False)
    out["caution"] = ("'never stopped that day' uses the end of the day, so its fills are partly picked for not having lost 2R (biased up), and it means 'no signal was blocked': setup-days that reached -2R with nothing signalled later are still in it (counted above). A fill at a given "
                      "hour in any setup is by definition from a setup not stopped yet, which is the fair clock reference; the rows overlap in the tape.")
    RES["b_daily_stop"] = r4(out)
    print(json.dumps(RES["b_daily_stop"], indent=0)[:9000])
    print(d.round(3).to_string())


def part_c(o, s, w):
    s = s[s.status != "submitted"].copy()
    s["opp_id"] = oid(s)
    s["bar"] = [json.loads(i).get("bar_time") if i else None for i in s["info"]]
    s["bm"] = pd.to_numeric(s.bar.str[:2]) * 60 + pd.to_numeric(s.bar.str[2:]) + 1
    s["rank"] = s.sort_values(["ts", "id"]).groupby("opp_id").cumcount()
    w = w.assign(reason=w.meta.str.extract(r"why=(.*)$")[0], sst=w.stop)
    w["bm"] = w.signal_time.str[11:13].astype(int) * 60 + w.signal_time.str[14:16].astype(int)
    k = ["account", "day", "strategy", "symbol", "side", "reason", "bm", "stop"]
    s["stop"], w["stop"] = s.stop.round(6), w.stop.round(6)
    w = w.rename(columns={"date": "day"})
    dup = int(w.duplicated(k).sum())
    s["k"], w["k"] = s.sort_values("id").groupby(k, dropna=False).cumcount(), w.sort_values("id").groupby(k, dropna=False).cumcount()
    j = s.merge(w[k + ["k", "r_multiple", "entry", "exit_reason"]], on=k + ["k"], how="left", validate="1:1", suffixes=("", "_w"))
    j["wi"] = j.r_multiple                                                      # |entry - stop| basis, as the journal prints it
    j["wi_ref"] = j.r_multiple * (j.entry - j.stop).abs() / (j.ref_price - j.stop).abs()
    from importlib import util
    sp = util.spec_from_file_location("bo", f"{A}/build/build_opps.py")
    bo = util.module_from_spec(sp)
    sp.loader.exec_module(bo)
    j["gate"] = [bo.gate_of(a, b)[0] for a, b in zip(j.status, j.reason)]
    j["arena"] = j.account != "graveyard"
    miss = j[j.wi.isna()].groupby(["account", "day"]).size()
    info = {"blocked_rows_without_what_if_by_account_day_top": {"|".join(i): int(v) for i, v in miss.nlargest(4).items()}, "what_if_rows": len(w), "matched_to_a_blocked_signal": int(j.wi.notna().sum()), "blocked_signal_rows": len(j), "duplicate_what_if_keys": dup}
    j = j[~j.day.isin(PART)]
    y = o[(o.gate != "TAKEN")][["opp_id", "gate", "status", "r_yard", "r_gross", "masked", "date", "signal_id", "exit_reason_y"]] \
        .rename(columns={"gate": "ogate", "status": "ystat"})
    rows = []
    for ar in (True, False):
        for g, x in j[j.arena == ar].groupby("gate"):
            x = x[x.wi.notna()]
            if len(x) < 20:
                continue
            f = x[x["rank"] == 0].merge(y, left_on=["opp_id", "id"], right_on=["opp_id", "signal_id"], how="inner")
            f = f[f.ystat == "ok"]
            if len(f) < 10:
                continue
            u = f[f.masked == 0]
            rep = x.groupby("day").wi.mean()
            rows.append({"scope": "arena" if ar else "graveyard", "gate": g, "raw_rows": len(x), "whatif_raw_mean": x.wi.mean(), "same_opps": len(f),
                         "whatif_first_row_mean": f.wi.mean(), "whatif_first_row_ref_basis": f.wi_ref.mean(), "yard_before_costs_mean": f.r_gross.mean(),
                         "yard_after_costs_mean": f.r_yard.mean(), "whatif_minus_yard_same_rows": f.wi.mean() - f.r_yard.mean(),
                         "corr_same_rows": f.wi_ref.corr(f.r_yard), "spearman": f.wi_ref.corr(f.r_yard, method="spearman"),
                         "sign_agree": float((np.sign(f.wi) == np.sign(f.r_yard)).mean()),
                         "whatif_plus_yard_minus": float(((f.wi > 0) & (f.r_yard <= 0)).mean()), "unmasked_opps": len(u),
                         "yard_unmasked_session_eq": stats(u.assign(date=u.date))["mean_session_eq"] if len(u) else np.nan,
                         "whatif_raw_minus_yard_unmasked": x.wi.mean() - (stats(u)["mean_session_eq"] if len(u) else np.nan),
                         "whatif_median": f.wi_ref.median(), "yard_median": f.r_yard.median(),
                         "raw_days_positive": float((rep > 0).mean())})
    d = pd.DataFrame(rows)
    d.round(4).to_csv(f"{OUT}/c_whatif_vs_yardstick.csv", index=False)
    RES["c_whatif"] = r4({**info, "note": "What-if = run 2: fills at the next bar's open, 1c + 1bp a side + 2c on stops, no quoted spread, no breakeven / trail / "
                          "time stop / SPY exit. Averages only; no totals (rule 26).", "rows": d.to_dict("records")})
    print(info)
    print(d.round(3).T.to_string())


def part_d(o, h, hs):
    h = h.assign(opp_id=oid(h, "date"))
    h["mode"] = h.meta.str.extract(r"mode=([^;]*)")[0]
    h["sh_ref"] = h.pnl_adj / ((h.ref_price - h.sig_stop).abs() * h.shares)
    h["sh_own"] = h.pnl_adj / ((h.entry - h.sig_stop).abs() * h.shares)
    h = h.sort_values("ts")
    n0 = len(h)
    f = h.drop_duplicates("opp_id")
    hs = hs.assign(opp_id=oid(hs)).sort_values("ts").drop_duplicates("opp_id")
    x = o.merge(f[["opp_id", "ts", "sh_ref", "sh_own", "exit_reason", "mode"]].rename(columns={"exit_reason": "sh_exit"}), on="opp_id", how="left") \
        .merge(hs[["opp_id", "reason"]].rename(columns={"reason": "sh_skip"}), on="opp_id", how="left")
    x["same_poll"] = x.ts == x.ts_et
    rows = []
    for ar in (True, False):
        for g, z in x[(x.arena == ar)].groupby("gate"):
            if len(z) < 20:
                continue
            t = z[z.sh_ref.notna()]
            q = t[t.R_day & (t.status == "ok") & t.same_poll]
            u = q[q.masked == 0]
            e = {"scope": "arena" if ar else "graveyard", "gate": g, "opps_17_sessions": len(z), "shadow_traded": len(t), "shadow_share": len(t) / len(z),
                 "same_poll": int(t.same_poll.sum()), "compared": len(q)}
            nt = z[z.sh_ref.isna()].sh_skip.fillna("(no shadow row)").str.replace(r"\d+(\.\d+)?", "#", regex=True)
            e["shadow_did_not_trade_because"] = "; ".join(f"{a}: {b}" for a, b in nt.value_counts().head(4).items())
            if len(q) >= 10:
                dd = (q.r_yard - q.sh_ref).groupby(q.date).mean()
                e.update(shadow_mean=q.sh_ref.mean(), yard_mean=q.r_yard.mean(), yard_minus_shadow_session_eq=dd.mean(), diff_day_t=day_t(dd),
                         corr=q.r_yard.corr(q.sh_ref), sign_agree=float((np.sign(q.r_yard) == np.sign(q.sh_ref)).mean()),
                         same_exit=float((q.exit_reason_y == q.sh_exit).mean()), sessions=q.date.nunique(),
                         shadow_session_eq_symbol_day=stats(q, "sh_ref")["mean_session_eq"], yard_session_eq_symbol_day=stats(q)["mean_session_eq"],
                         yard_mean_all_scored_opps=z[z.R_day & (z.status == "ok")].r_yard.mean(),
                         yard_mean_opps_shadow_did_not_trade=z[z.R_day & (z.status == "ok") & z.sh_ref.isna()].r_yard.mean(), unmasked_compared=len(u))
                if g == "TAKEN":
                    e.update(live_mean=q.live_r_ref.mean(), shadow_minus_live=(q.sh_ref - q.live_r_ref).groupby(q.date).mean().mean(),
                             corr_shadow_live=q.sh_ref.corr(q.live_r_ref))
            rows.append(e)
    d = pd.DataFrame(rows)
    d.round(4).to_csv(f"{OUT}/d_shadow.csv", index=False)
    RES["d_shadow"] = r4({"shadow_trades": n0, "first_per_opportunity": len(f), "no_ref_joined": int(h.ref_price.isna().sum()),
                          "note": "Shadow (run 3) skips account resources only: it has its own spread / cost checks and its own closed-R daily stop.",
                          "rows": d.to_dict("records")})
    print(d.round(3).T.to_string())


def part_e(o, s):
    s = s.copy()
    s["opp_id"] = oid(s)
    s["spr"] = [json.loads(i).get("spread_bps") if i else None for i in s["info"]]
    s["spr"] = pd.to_numeric(s.spr)
    s["t"] = pd.to_datetime(s.ts, utc=True)
    s = s.sort_values(["t", "id"])
    first = s.drop_duplicates("opp_id")
    first = first[first.reason.fillna("").str.match(r"spread \d")]
    out = {}
    lst = []
    for ar, lab in ((True, "arena"), (False, "graveyard")):
        f = first[(first.account != "graveyard") == ar]
        later = s.merge(f[["opp_id", "id", "account", "t", "spr"]].rename(columns={"id": "id0", "account": "a0", "t": "t0", "spr": "spr0"}), on="opp_id")
        later = later[(later.t > later.t0)]
        lq = later[later.spr.notna()]
        nar = lq[lq.spr <= 30].drop_duplicates("opp_id")
        # any setup / account quoted the same symbol later that day (wider look, configuration of its own)
        q = s[s.spr.notna()][["day", "symbol", "t", "spr", "account"]]
        w = f[["opp_id", "day", "symbol", "t", "spr"]].merge(q, on=["day", "symbol"], suffixes=("0", ""))
        w = w[w.t > w.t0].sort_values("t")
        wn = w[w.spr <= 30].drop_duplicates("opp_id")
        gap = (nar.t - nar.t0).dt.total_seconds() / 60
        gw = (wn.t - wn.t0).dt.total_seconds() / 60
        nx = lq.drop_duplicates("opp_id")
        o1 = o.set_index("opp_id").reindex(nar.opp_id)
        c = {"first_blocked_as_wide": len(f), "median_first_spread_bps": f.spr.median(), "setup_signalled_again_same_day": later.opp_id.nunique(),
             "again_with_a_quote": lq.opp_id.nunique(), "next_quote_narrow_30bps_or_less": int((nx.spr <= 30).sum()), "ever_narrow_later": len(nar),
             "ever_narrow_share_of_requoted": len(nar) / max(1, lq.opp_id.nunique()), "minutes_to_first_narrow_median": gap.median(),
             "minutes_to_first_narrow_q25_q75": list(gap.quantile([.25, .75])), "within_15_min": int((gap <= 15).sum()),
             "first_spread_of_those_median_bps": nar.spr0.median(), "what_happened_at_first_narrow": nar.assign(
                 k=np.where(nar.status == "submitted", "filled", nar.reason.str.replace(r"\d+(\.\d+)?", "#", regex=True))).k.value_counts().to_dict(),
             "filled_later_that_day": int((o1.gate == "TAKEN").sum()),
             "any_setup_quoted_symbol_later": w.opp_id.nunique(), "any_setup_narrow_later": len(wn), "any_setup_narrow_minutes_median": gw.median(),
             "any_setup_narrow_within_5_min": int((gw <= 5).sum()), "any_setup_narrow_within_30_min": int((gw <= 30).sum())}
        by = {}
        for a, b in ((30, 40), (40, 60), (60, 100), (100, 1e9)):
            k = f[(f.spr > a) & (f.spr <= b)]
            by[f"{a}-{int(b) if b < 1e9 else 'up'}"] = {"first_blocked": len(k), "requoted_any_setup": int(k.opp_id.isin(w.opp_id).sum()),
                                                      "narrow_later_any_setup": int(k.opp_id.isin(wn.opp_id).sum())}
        c["by_first_spread_bps"] = by
        y1 = pd.read_csv(f"{A}/t2_yardstick/yard_first.csv.gz").set_index("opp_id")
        dl = o[o.delayed & (o.arena == ar) & (o.first_gate == "SPREAD") & o.R_day].set_index("opp_id")
        dl["yard_at_first_block"] = y1.r_yard.reindex(dl.index)
        z = dl.dropna(subset=["yard_at_first_block", "live_r_ref"])
        c["delayed_then_filled_15_sessions"] = {"n": len(z), "live_r_at_the_later_fill": z.live_r_ref.mean(), "yardstick_at_first_block": z.yard_at_first_block.mean(),
                                                "sessions": z.index.str[:10].nunique(), "too_few_to_read": True}
        out[lab] = c
        lst.append(nar.assign(scope=lab, minutes=gap.round(1))[["scope", "opp_id", "spr0", "spr", "minutes", "status", "reason"]])
    pd.concat(lst).round(2).to_csv(f"{OUT}/e_narrow_later.csv", index=False)
    RES["e_spread_later"] = r4(out)
    print(json.dumps(RES["e_spread_later"], indent=0))


if __name__ == "__main__":
    o, s, w, h, hs = load()
    for n, f in (("A", lambda: part_a(o)), ("B", lambda: part_b(o, s)), ("C", lambda: part_c(o, s, w)), ("D", lambda: part_d(o, h, hs)), ("E", lambda: part_e(o, s))):
        print(f"\n===== {n}")
        f()
    json.dump(RES, open(f"{OUT}/results.json", "w"), indent=1)
