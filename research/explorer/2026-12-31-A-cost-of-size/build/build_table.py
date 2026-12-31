"""A21 cost of size: one row per sampled event (entry or stop leg) with every per-event reading the analysis tracks need.
Formulas: AMENDMENTS.md items 3, 4, 7, 9 (they override PREREG.md). Columns: build/TABLE.md.
Reads sample.csv, population.csv, _scratch/ev.jsonl (partial last line and `err` events tolerated), _scratch/live.pkl, _scratch/daily.csv.
Writes _scratch/table.parquet (or, when no parquet engine is installed, _scratch/table.pkl + _scratch/table.csv with the same columns).
No network, no pooled / mean / weighted number: it prints row counts only. Deterministic; re-run it when the pull is complete.
usage: python3 research/explorer/2026-12-31-A-cost-of-size/build/build_table.py [--ev PATH] [--out PATH]
Educational only - not financial advice."""
import os, sys, json, argparse
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.abspath(HERE + "/..")
KS_S, KS_P, KS_M = (1, 5, 10, 25, 50), (1, 5, 10, 25), (5, 10, 25)
NY = "America/New_York"
ID_COLS = ["order", "acct", "account", "id", "setup", "symbol", "side", "date", "half_day", "leg", "o", "q", "agg_shares", "entry", "stop",
           "exit", "risk_ps", "exit_reason", "stop_tight", "signal_time", "entry_time", "exit_time", "N", "n", "weight_sampled", "carry_list",
           "pulled", "usable", "usable_reason", "pull_err"]          # these lead the table; every other column follows in name order
EPS = 1e-9                                   # relative tolerance for "order done" (float sums of 10% child fills)


def read_events(path):
    """order -> event. A half-written last line is skipped. If an order appears twice (pull re-run with --retry-errors),
    the last line WITHOUT an error wins, else the last line."""
    ev, bad = {}, 0
    if not os.path.exists(path): return ev, bad
    with open(path) as h:
        for ln in h:
            if not ln.endswith("\n"): bad += 1; continue          # still being written
            try: e = json.loads(ln)
            except ValueError: bad += 1; continue
            k = int(e["order"]); is_err = "err" in e and "t0" not in e
            if k in ev and is_err and not ("err" in ev[k] and "t0" not in ev[k]): continue
            ev[k] = e
    return ev, bad


def s_read(Q, D, spread, risk):
    """AMENDMENTS 3, S: x = max(0, Q - D) / Q ; S = x * spread / risk"""
    x = max(0.0, Q - D) / Q
    return x, x * spread / risk


def patient(t, px, sz, Q, rate, o, spread, mid, risk, covered_all):
    """AMENDMENTS 3, P: join `rate` of every eligible print in (t0, t0 + W] in time order until Q is done; shares left at the end
    are priced at the last eligible print + o * spread (mid + o * spread when there was no print).
    Returns D = o * (V - mid) / risk, the not-done share of Q, seconds to finish (NaN if not done), short flag.
    short = the order is not done AND the prints stop before t0 + W (truncated pull): the reading is then NaN."""
    cap = rate * sz; cum = np.cumsum(cap); prev = cum - cap
    f = np.clip(Q - prev, 0.0, cap)
    left = Q - float(f.sum())
    if left <= EPS * Q: left = 0.0
    if left > 0 and not covered_all: return np.nan, np.nan, np.nan, True
    secs = np.nan
    if left == 0.0:
        secs = float(t[int(np.argmax(cum >= Q * (1 - EPS)))])
    ref = float(px[-1]) if len(px) else mid
    V = (float((f * px).sum()) + left * (ref + o * spread)) / Q
    return o * (V - mid) / risk, left / Q, secs, False


def build(ev_path, out_path):
    S = pd.read_csv(TOP + "/sample.csv", dtype={"symbol": str}, keep_default_na=False).sort_values("order").reset_index(drop=True)
    P = pd.read_csv(TOP + "/population.csv", keep_default_na=False).set_index("setup")
    L = pd.read_pickle(TOP + "/_scratch/live.pkl").set_index(["acct", "id"])
    Dy = pd.read_csv(TOP + "/_scratch/daily.csv", dtype={"symbol": str}, keep_default_na=False).drop_duplicates("symbol").set_index("symbol")
    EV, bad = read_events(ev_path)
    assert S.order.is_unique and not S.duplicated(["acct", "id", "leg"]).any()

    rows = []
    for r in S.to_dict("records"):
        k0 = int(r["order"]); leg, sd, o, q = r["leg"], int(r["side"]), int(r["o"]), float(r["shares"])
        agg, risk = float(r["agg_shares"]), float(r["risk_ps"])
        lv = L.loc[(r["acct"], int(r["id"]))]                                # the journal row (full precision; sample.csv keeps 10 digits)
        assert lv["symbol"] == r["symbol"] and int(lv["side"]) == sd and int(lv["shares"]) == int(q) and lv["setup"] == r["setup"]
        entry, stop, exit_ = float(lv["entry"]), float(lv["stop"]), float(lv["exit"])
        assert all(abs(x - float(r[c])) < 1e-6 * max(1.0, abs(x)) for x, c in ((entry, "entry"), (stop, "stop"), (exit_, "exit")))
        assert abs(float(lv["risk_ps"]) - risk) < 1e-6 * max(1.0, risk)
        risk = abs(entry - stop)                                             # AMENDMENTS 3: risk = |entry - stop| from the journal
        assert o == (sd if leg == "entry" else -sd) and agg >= q > 0 and risk > 0
        pop_N = int(P.loc[r["setup"], "lots" if leg == "entry" else "stop_exits"])
        pop_n = int(P.loc[r["setup"], "n_entry" if leg == "entry" else "n_stop"])
        assert pop_N == int(r["N"]) and pop_n == int(r["n"])
        d = dict(order=k0, acct=r["acct"], account=r["account"], id=int(r["id"]), setup=r["setup"], symbol=r["symbol"], side=sd,
                 date=r["date"], half_day=int(r["date"] == "2026-12-24"), leg=leg, o=o, q=q, agg_shares=agg, entry=entry, stop=stop,
                 exit=exit_, risk_ps=risk, exit_reason=r["exit_reason"], stop_tight=int(r["stop_tight"]),
                 signal_time=r["signal_time"], entry_time=r["entry_time"], exit_time=r["exit_time"],
                 N=pop_N, n=pop_n, weight_sampled=pop_N / pop_n, carry_list=int(P.loc[r["setup"], "carry_list"]))

        # ---- M, model (AMENDMENTS 3): needs only the journal and the daily snapshot
        m_price = entry if leg == "entry" else exit_
        has = r["symbol"] in Dy.index
        sig = float(Dy.at[r["symbol"], "atr_pct"]) / 100 if has else np.nan
        adv = float(Dy.at[r["symbol"], "avg_volume"]) if has else np.nan
        m_ok = bool(has and np.isfinite(sig) and np.isfinite(adv) and adv > 0 and sig > 0)
        d.update(m_ok=m_ok, m_sigma=sig if m_ok else np.nan, m_adv=adv if m_ok else np.nan, m_price=m_price,
                 m_src=Dy.at[r["symbol"], "src"] if has else "")
        for k in KS_M:
            d[f"m_extra_{k}"] = sig * m_price * (np.sqrt(k * q / adv) - np.sqrt(q / adv)) / risk if m_ok else np.nan

        # ---- the pulled event
        e = EV.get(k0)
        if e is not None:
            assert e["acct"] == r["acct"] and int(e["id"]) == int(r["id"]) and e["leg"] == leg and e["symbol"] == r["symbol"]
        pulled = e is not None
        err = bool(pulled and "err" in e and "t0" not in e)
        quote = e.get("q") if pulled and not err else None
        usable = quote is not None
        d.update(pulled=pulled, usable=usable, pull_err=e.get("err", "") if pulled else "",
                 usable_reason="ok" if usable else "not pulled yet" if not pulled else "pull error" if err else "no valid quote in 10 min")
        tr = (e.get("trig") or {}) if pulled else {}
        d.update(stop_case=(e.get("case") or "") if pulled else "", trig_time=tr.get("t", ""), trig_px=tr.get("px", np.nan),
                 trig_lead_s=tr.get("lead_s", np.nan), trig_from_start_s=tr.get("from_start_s", np.nan),
                 exit_beats_stop_r=e.get("exit_beats_stop_r", np.nan) if pulled else np.nan,
                 win_s=e.get("win_s", np.nan) if pulled else np.nan)
        if pulled and not err:
            t0 = pd.Timestamp(e["t0"]); W = float(e["W"]); cut = bool(e["cut"]); cov = float(e["covered_s"])
            t0_et = t0.tz_convert(NY)
            d.update(t0=e["t0"], W=W, cut=cut, covered_s=cov, trunc=bool(e["trunc"]), pages=int(e["pages"]),
                     n_raw=int(e["n_raw"]), n_dropped=int(e["n_dropped"]), nreq=int(e["nreq"]),
                     t0_et_min=t0_et.hour * 60 + t0_et.minute + t0_et.second / 60)
            pr = np.array([[p[0], p[1], p[2], p[3]] for p in e["pr"]], float).reshape(-1, 4)
            assert (np.diff(pr[:, 0]) >= 0).all() and (pr[:, 0] > 0).all()     # time order, all after t0
            m60 = pr[:, 0] <= 60.0
            d.update(n_prints_300=len(pr), dvol_60=float((pr[m60, 1] * pr[m60, 2]).sum()), dvol_floor=bool(cov < 60.0), dvol_w_lt60=bool(W < 60.0))
        else:
            ck = pd.Timestamp(r["clock"]).tz_convert(NY) + pd.Timedelta("250ms")
            d.update(t0="", W=np.nan, cut=False, covered_s=np.nan, trunc=False, pages=int(e.get("pages", 0)) if pulled else 0,
                     n_raw=np.nan, n_dropped=np.nan, nreq=int(e.get("nreq", 0)) if pulled else 0,
                     t0_et_min=ck.hour * 60 + ck.minute + ck.second / 60, n_prints_300=np.nan, dvol_60=np.nan, dvol_floor=False, dvol_w_lt60=False)

        if usable:
            bid, ask, bsz, asz, age = float(quote["bp"]), float(quote["ap"]), float(quote["bs"]), float(quote["as"]), float(quote["age"])
            assert bid > 0 and ask >= bid
            spread = max(ask - bid, 0.01); mid = (bid + ask) / 2
            D = asz if o > 0 else bsz
            wide, stale = bool((ask - bid) / mid > 0.05), bool(age > 30.0)
            d.update(quote_time=quote["t"], bid=bid, ask=ask, bid_size=bsz, ask_size=asz, quote_age_s=age, bid_exch=quote.get("bx", ""),
                     ask_exch=quote.get("ax", ""), spread=spread, mid=mid, disp=D, spread_pct=(ask - bid) / mid, wide=wide, stale=stale,
                     wide_or_stale=wide or stale, spread_risk=spread / risk)
            # ---- S (one level), own shares
            for k in KS_S: d[f"s_x_{k}"], d[f"s_{k}"] = s_read(k * q, D, spread, risk)
            for k in KS_S: d[f"s_extra_{k}"] = d[f"s_{k}"] - d["s_1"]
            # S with two extra spreads (the excess pays 2 x spread), same rule at k = 1
            d["s2_1"], d["s2_10"] = 2 * d["s_1"], 2 * d["s_10"]; d["s2_extra_10"] = d["s2_10"] - d["s2_1"]
            # S, same symbol / direction / minute, all accounts: Q = k x agg_shares, cost per own share
            d["sagg_x_1"], d["sagg_1"] = s_read(agg, D, spread, risk); d["sagg_x_10"], d["sagg_10"] = s_read(10 * agg, D, spread, risk)
            d["sagg_extra_10"] = d["sagg_10"] - d["sagg_1"]
            # ---- C1 input (entries): side x (far side of the NBBO at t0 - paper entry) / risk
            d["c1"] = sd * ((ask if sd > 0 else bid) - entry) / risk if leg == "entry" else np.nan
            # ---- P readings
            W = d["W"]; w_lt30 = bool(W < 30.0)
            p_ok = not w_lt30 and not d["cut"]
            d.update(w_lt30=w_lt30, p_ok=p_ok, p_reason="ok" if p_ok else "W < 30 s" if w_lt30 else "cut")
            if p_ok:
                inw = pr[pr[:, 0] <= W]; t, px, sz, odd = inw[:, 0], inw[:, 1], inw[:, 2], inw[:, 3] > 0
                cov_all = bool(d["covered_s"] >= W)
                d.update(n_prints_W=len(inw), vol_W=float(sz.sum()), n_odd_W=int(odd.sum()), vol_odd_W=float(sz[odd].sum()))
                short = False

                def P_(name, ks, rate, base_q, keep=None):
                    nonlocal short
                    tt, pp, ss = (t, px, sz) if keep is None else (t[keep], px[keep], sz[keep])
                    for k in ks:
                        D_, nd, secs, sh = patient(tt, pp, ss, k * base_q, rate, o, spread, mid, risk, cov_all)
                        d[f"{name}_d_{k}"], d[f"{name}_nd_{k}"], d[f"{name}_secs_{k}"] = D_, nd, secs; short |= sh
                    for k in ks: d[f"{name}_extra_{k}"] = d[f"{name}_d_{k}"] - d[f"{name}_d_1"]
                P_("p10", KS_P, 0.10, q)                    # headline
                P_("p25", (1, 10), 0.25, q)                 # 25% of every print
                P_("p100", (1, 10), 1.00, q)                # every print in full
                P_("p10no", (1, 10), 0.10, q, ~odd)         # odd-lot prints dropped
                P_("p10agg", (1, 10), 0.10, agg)            # same symbol / direction / minute, cost per own share
                d["p_short"] = short
        rows.append(d)

    T = pd.DataFrame(rows)
    first = list(rows[0])                                 # column order must not depend on which events happen to be pulled
    # columns that only exist on usable rows: make sure they exist whatever the file holds, with stable dtypes
    num = (["bid", "ask", "bid_size", "ask_size", "quote_age_s", "spread", "mid", "disp", "spread_pct", "spread_risk", "c1",
            "n_prints_W", "vol_W", "n_odd_W", "vol_odd_W"]
           + [f"s_x_{k}" for k in KS_S] + [f"s_{k}" for k in KS_S] + [f"s_extra_{k}" for k in KS_S]
           + ["s2_1", "s2_10", "s2_extra_10", "sagg_x_1", "sagg_1", "sagg_x_10", "sagg_10", "sagg_extra_10"]
           + [f"p10_{a}_{k}" for k in KS_P for a in ("d", "extra", "nd", "secs")]
           + [f"{nm}_{a}_{k}" for nm in ("p25", "p100", "p10no", "p10agg") for k in (1, 10) for a in ("d", "extra", "nd", "secs")])
    for c in num: T[c] = pd.to_numeric(T[c], errors="coerce").astype(float) if c in T else np.nan
    for c in ("quote_time", "bid_exch", "ask_exch", "p_reason"): T[c] = (T[c] if c in T else pd.Series("", index=T.index)).fillna("").astype(str)
    T["p_reason"] = T.p_reason.where(T.p_reason != "", "not usable")
    for c in ("wide", "stale", "wide_or_stale", "w_lt30", "p_ok", "p_short"):
        T[c] = (T[c] if c in T else pd.Series(False, index=T.index)).astype("boolean").fillna(False).astype(bool)
    for c in ("trig_px", "trig_lead_s", "trig_from_start_s", "exit_beats_stop_r", "win_s", "W", "covered_s", "n_raw", "n_dropped",
              "n_prints_300", "dvol_60", "m_sigma", "m_adv"): T[c] = pd.to_numeric(T[c], errors="coerce").astype(float)
    for c in ("pull_err", "stop_case", "trig_time", "t0", "m_src"): T[c] = T[c].fillna("").astype(str)

    T = T.copy()
    # ---- cells (cut points fixed before any cost number was seen; price / time / spread-to-stop cuts are A5's)
    lab = lambda x, bins, names: pd.cut(x, bins, labels=names, right=False).astype(object).where(x.notna(), "").astype(str)
    T["price_cell"] = lab(T.entry, [0, 10, 25, 50, 100, 1e9], ["<10", "10-25", "25-50", "50-100", "100+"])
    T["tod_cell"] = lab(T.t0_et_min, [0, 600, 630, 720, 840, 1e9], ["before 10:00", "10:00-10:30", "10:30-12:00", "12:00-14:00", "after 14:00"])
    T["spread_risk_cell"] = lab(T.spread_risk, [-1, .02, .05, .10, .20, 1e9], ["<2%", "2-5%", "5-10%", "10-20%", "20%+"])
    T["dvol_cell"] = lab(T.dvol_60, [-1, 1e5, 1e6, 1e7, 1e99], ["<$100k", "$100k-1M", "$1M-10M", "$10M+"])

    fixed = [c for c in first if c in ID_COLS] + [c for c in ID_COLS if c not in first]
    T = T[fixed + sorted(c for c in T.columns if c not in fixed)]
    T = T.sort_values("order").reset_index(drop=True)
    assert len(T) == len(S) and T.order.is_unique
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    wrote = []
    try:
        T.to_parquet(out_path + ".tmp", index=False); os.replace(out_path + ".tmp", out_path); wrote.append(out_path)
    except ImportError:                                   # no pyarrow / fastparquet here and no install allowed: same table as pkl + csv
        base = os.path.splitext(out_path)[0]
        T.to_pickle(base + ".pkl.tmp"); os.replace(base + ".pkl.tmp", base + ".pkl")
        T.to_csv(base + ".csv.tmp", index=False, float_format="%.12g"); os.replace(base + ".csv.tmp", base + ".csv")
        wrote += [base + ".pkl", base + ".csv"]
        print("NOTE: no parquet engine (pyarrow / fastparquet) is installed; wrote .pkl and .csv instead of .parquet")
    ent = T.leg == "entry"
    print(f"rows {len(T)} (entries {int(ent.sum())}, stops {int((~ent).sum())}), columns {T.shape[1]}; events in ev file {len(EV)}, "
          f"unreadable lines skipped {bad}")
    print(f"pulled {int(T.pulled.sum())} ({T.pulled.mean():.1%} of the sample); usable {int(T.usable.sum())} "
          f"(entries {int((T.usable & ent).sum())}, stops {int((T.usable & ~ent).sum())}); reasons: {T.usable_reason.value_counts().to_dict()}")
    print(f"P readings: ok {int(T.p_ok.sum())}; {T.p_reason[T.usable].value_counts().to_dict()}; truncated-and-undone readings on {int(T.p_short.sum())} rows; "
          f"M inputs missing on {int((~T.m_ok).sum())} rows; stop cases {T.stop_case[T.stop_case != ''].value_counts().to_dict()}")
    print("wrote " + ", ".join(wrote) + "  |  Educational only - not financial advice")
    return T


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ev", default=TOP + "/_scratch/ev.jsonl"); ap.add_argument("--out", default=TOP + "/_scratch/table.parquet")
    a = ap.parse_args()
    build(a.ev, a.out)
