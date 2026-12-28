"""Step 4 (EXPLORATORY, post-hoc, counted): the same nulls for the cells that clear the DEV bar (7, 8, 22), so the
freeze knows whether they beat ordinary minutes. DEV only. Bar study on 2-year history bars."""
import sys, json, pickle
sys.path.insert(0, __import__("os").path.dirname(__file__))
from c_lib import *
rng = np.random.default_rng(7)
M = np.load(f"{S}/analyst_c/maps.npz"); meta = pickle.load(open(f"{S}/analyst_c/meta.pkl", "rb"))
sessions = meta["sessions"]; si = {d: i for i, d in enumerate(sessions)}
own = pd.read_parquet(f"{S}/analyst_c/own_shocks.parquet"); pm = dev("placebo_minutes"); sh = dev("shocks"); rows = dev("rows")
B = Bars(); OUT = {}; NCONF = 0

def U_of(key, names, h, mn, what="H"):
    syms = list(M[f"{key}_syms"]); j = [syms.index(s) for s in names if s in syms]
    A = M[f"{key}_{what}{h}"][:, j, :]; nn = np.isfinite(A).sum(1)
    with np.errstate(invalid="ignore"):
        return np.where(nn >= mn, np.nansum(A, 1) / np.maximum(nn, 1), np.nan)

def draw_times(k, lo):
    free = (356 - lo) - 30 * (k - 1)
    return lo + np.sort(rng.choice(free, size=k, replace=False)) + 30 * np.arange(k)

for cell, d, key, st, mn, h, trig in ((7, "IBIT_1m_K4", "I1", "STK", 3, 5, "IBIT"), (8, "IBIT_1m_K4", "I1", "STK", 3, 15, "IBIT"),
                                      (9, "IBIT_1m_K4", "I1", "STK", 3, 30, "IBIT"), (22, "ETHA_1m_K3", "E1", "ETH", 2, 5, "ETHA"),
                                      (1, "IBIT_1m_K3", "I1", "STK", 3, 5, "IBIT")):
    U = U_of(key, SETS[st], h, mn); ev = own[own.def_id == d].reset_index(drop=True)
    ev["v"] = U[ev.si.values, ev.t.values] * ev.side.values
    ev = ev.merge(sh[sh.def_id == d][["session", "t", "event_id", "spy_z_t", "spy_z_tm1"]], on=["session", "t"])
    r = {"cell": cell, "all": stats(ev, "v")}
    r["raw"] = stats(ev.assign(v=U_of(key, SETS[st], h, mn, "raw")[ev.si.values, ev.t.values] * ev.side.values), "v")
    r["trig"] = stats(ev.assign(v=U_of(key, SETS[st], h, mn, "trig")[ev.si.values, ev.t.values] * ev.side.values), "v")
    r["up"] = stats(ev[ev.side > 0], "v"); r["down"] = stats(ev[ev.side < 0], "v")
    mk = (ev.spy_z_t.abs() >= 2) | (ev.spy_z_tm1.abs() >= 2)
    r["no_spy2"] = stats(ev[~mk], "v"); r["with_spy2"] = stats(ev[mk], "v")
    r["wo_apr2025"] = stats(ev[~ev.session.str.startswith("2025-04")], "v")
    # one event per session (first) - the day mean and the event average differ a lot in the K4 cells
    r["first_event_of_session"] = stats(ev.sort_values("t").groupby("session").head(1), "v")
    r["later_events"] = stats(ev[ev.duplicated("session", keep="first") | False].pipe(lambda x: ev.sort_values("t")[ev.sort_values("t").duplicated("session", keep="first")]), "v")
    # placebo excess (builder's placebo minutes for this definition; values from own maps)
    pk = pm[(pm.def_id == d) & pm.kept.astype(bool)].copy(); pk["si"] = pk.placebo_session.map(si)
    pk["p"] = U[pk.si.values, pk.t.values] * pk.side.values
    q = ev.merge(pk.groupby("parent_event_id").p.mean(), left_on="event_id", right_index=True)
    r["placebo_level"] = stats(pk.rename(columns={"placebo_session": "session"}), "p")
    r["placebo_excess"] = stats(q.assign(x=q.v - q.p), "x"); r["events_with_placebo"] = stats(q, "v")
    r["events_without_placebo"] = stats(ev[~ev.event_id.isin(q.event_id)], "v")
    # 1x-fund control (IBIT definitions only)
    if trig == "IBIT":
        Uc = U_of(key, CTL, h, 3); r["ctl_1x_funds"] = stats(ev.assign(v=Uc[ev.si.values, ev.t.values] * ev.side.values), "v")
    # shuffled-time null, own side
    c = B.C[:, IX[trig], :]; r1 = np.full_like(c, np.nan); r1[:, 1:] = np.log(c[:, 1:] / c[:, :-1]); sg = np.sign(r1)
    by = ev.groupby("si"); ids = list(by.groups); ks = [len(by.get_group(s)) for s in ids]
    res = []
    for b in range(3000):
        dm = []
        for s, k in zip(ids, ks):
            t = draw_times(k, 20); a = U[s, t] * sg[s, t]; a = a[np.isfinite(a) & (sg[s, t] != 0)]
            if len(a): dm.append(a.mean())
        dm = np.array(dm); res.append((dm.mean(), day_t(dm)))
    res = np.array(res)
    r["null_own_side"] = dict(draws=3000, mean=float(res[:, 0].mean()), q05=float(np.quantile(res[:, 0], .05)), q95=float(np.quantile(res[:, 0], .95)),
                              q99=float(np.quantile(res[:, 0], .99)), pct_day_mean=float((res[:, 0] < r["all"]["day_mean"]).mean() * 100),
                              pct_day_t=float((res[:, 1] < r["all"]["day_t"]).mean() * 100))
    # per name
    syms = list(M[f"{key}_syms"]); pn = {}
    for s in SETS[st]:
        if s in syms:
            x = M[f"{key}_H{h}"][ev.si.values, syms.index(s), ev.t.values] * ev.side.values
            pn[s] = stats(ev.assign(v=x), "v")
    r["per_name"] = pn
    # cost context from the builder's entry columns
    rr = rows[(rows.def_id == d) & (rows.delay == 2) & rows.symbol.isin(SETS[st])]
    r["cost_strict_bp"] = dict(median=float(rr.cost_strict_bp.median()), low=float(rr[rr.cost_tier == "low"].cost_strict_bp.median()),
                               high=float(rr[rr.cost_tier == "high"].cost_strict_bp.median()), share_low=float((rr.cost_tier == "low").mean()))
    OUT[str(cell)] = r; NCONF += 9
    print(f"--- cell {cell} {d} {st} h{h}")
    for k_ in ("all", "raw", "trig", "up", "down", "no_spy2", "with_spy2", "wo_apr2025", "first_event_of_session", "later_events", "placebo_level", "placebo_excess",
               "events_with_placebo", "events_without_placebo", "ctl_1x_funds"):
        if k_ in r: print(f"  {k_:26s}", fmt(r[k_]))
    print("  null", r["null_own_side"]); print("  cost", r["cost_strict_bp"])
    for s, x in pn.items(): print("   ", s, fmt(x))
OUT["n_exploratory_configs"] = NCONF
json.dump(OUT, open(f"{S}/analyst_c/c4_results.json", "w"), indent=1, default=float)
