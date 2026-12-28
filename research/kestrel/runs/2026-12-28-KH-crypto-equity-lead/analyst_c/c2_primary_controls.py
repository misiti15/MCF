"""Step 2: MDE first, then the independent P0, the 24 cells own-vs-builder, controls D6/D7/D10/D11/D12/D13/D18 and
the shuffled-shock-time null. DEV only. Bar study on 2-year history bars (DEV block), not Live trades."""
import sys, json, pickle
sys.path.insert(0, __import__("os").path.dirname(__file__))
from c_lib import *
rng = np.random.default_rng(20261228)
OUT = {}; CONF = []
def conf(kind, name): CONF.append({"kind": kind, "name": name})

M = np.load(f"{S}/analyst_c/maps.npz"); MA = np.load(f"{S}/analyst_c/maps_alt.npz")
meta = pickle.load(open(f"{S}/analyst_c/meta.pkl", "rb")); sessions = meta["sessions"]; si = {d: i for i, d in enumerate(sessions)}
own = pd.read_parquet(f"{S}/analyst_c/own_shocks.parquet")
sh = dev("shocks"); rows = dev("rows"); pl = dev("placebo"); pm = dev("placebo_minutes")
assert rows.session.max() <= DEV_END and pl.parent_session.max() <= DEV_END and pl.session.max() <= DEV_END

def setmap(maps, key, h, names, what="H"):
    syms = list(maps[f"{key}_syms"]); j = [syms.index(s) for s in names if s in syms]
    return maps[f"{key}_{what}{h}"][:, j, :]

def ev_values(maps, key, ev, names, h, min_n, what="H"):
    A = setmap(maps, key, h, names, what)
    x = A[ev.si.values, :, ev.t.values]                    # events x names
    n = np.isfinite(x).sum(1)
    with np.errstate(invalid="ignore"):
        v = np.where(n >= min_n, np.nansum(x, 1) / np.maximum(n, 1), np.nan) * ev.side.values
    return v, n

def builder_values(df, def_id, names, h, min_n, col="H_bp"):
    r = df[(df.def_id == def_id) & (df.delay == 2) & df.symbol.isin(names) & df[f"valid_{h}"].astype(bool)]
    key = "event_id" if "event_id" in r else ["parent_event_id", "session"]
    g = r.groupby(key)[f"{col}_{h}"].agg(["mean", "count"])
    return g[g["count"] >= min_n]

# ---------- 0. MDE before any event mean ----------
p0p = pl[(pl.def_id == "IBIT_1m_K3") & pl.symbol.isin(STK) & pl.valid_15.astype(bool)]
pv = p0p.groupby(["parent_event_id", "parent_session", "session", "placebo_rank"]).H_bp_15.agg(["mean", "count"]).reset_index()
pv = pv[pv["count"] >= 3]
one = pv.sort_values("placebo_rank").groupby("parent_event_id").head(1)       # one placebo minute per event
sd_pl = float(one.groupby("parent_session")["mean"].mean().std(ddof=1)); T_pl = one.parent_session.nunique()
T0 = sh[sh.def_id == "IBIT_1m_K3"].session.nunique()
p0r = rows[(rows.def_id == "IBIT_1m_K3") & (rows.delay == 2) & rows.symbol.isin(STK)]
cost = p0r.groupby("cost_tier").cost_strict_bp.median().to_dict()
mde = 2.49 * sd_pl / math.sqrt(T0)
OUT["mde"] = dict(sd_placebo_day_mean_bp=sd_pl, placebo_sessions=T_pl, T=T0, mde_bp=mde, cost_strict_bp_median=cost,
                  underpowered=bool(mde > 2 * cost["low"]))
print("MDE", OUT["mde"])

# ---------- 1. independent P0 and the 24 cells ----------
CELLS = [("IBIT_1m_K3", "I1", "STK", 3), ("IBIT_1m_K3", "I1", "MIN", 3), ("IBIT_1m_K4", "I1", "STK", 3), ("IBIT_1m_K4", "I1", "MIN", 3),
         ("IBIT_5m_K3", "I5", "STK", 3), ("IBIT_5m_K3", "I5", "MIN", 3), ("IBIT_1m_K3", "I1", "LEV", 2), ("ETHA_1m_K3", "E1", "ETH", 2)]
cells = []; num = 0
for d, key, st, mn in CELLS:
    ev = own[own.def_id == d].reset_index(drop=True)
    for h in HS:
        num += 1
        v, n = ev_values(M, key, ev, SETS[st], h, mn)
        e = ev.assign(v=v, nv=n); e = e[np.isfinite(e.v)]
        r = stats(e, "v")
        b = builder_values(rows, d, SETS[st], h, mn)
        bid = sh[sh.def_id == d].set_index("event_id")[["session", "t"]]
        b = b.join(bid).reset_index()
        mm = e.merge(b, on=["session", "t"], how="outer", indicator=True)
        rb = stats(b.rename(columns={"mean": "v"}), "v")
        r.update(cell=num, def_id=d, set=st, h=h, n_builder=len(b), n_both=int((mm._merge == "both").sum()),
                 max_abs_event_diff_bp=float((mm.v - mm["mean"]).abs().max()), builder_day_mean=rb["day_mean"],
                 builder_day_t=rb["day_t"], rows_own=int(e.nv.sum()), rows_builder=int(b["count"].sum()),
                 raw_day_mean=stats(ev.assign(v=ev_values(M, key, ev, SETS[st], h, mn, "raw")[0]), "v")["day_mean"],
                 trig_day_mean=stats(ev.assign(v=ev_values(M, key, ev, SETS[st], h, mn, "trig")[0]), "v")["day_mean"],
                 pass_dev=bool(r["day_t"] >= 2.52 and r["wo_top2"] > 0 and r["best_share"] < 0.5 and r["n"] >= 150 and r["sessions"] >= 60))
        cells.append(r); print(num, d, st, h, fmt(r), "| builder", f"{rb['day_mean']:+.3f} t {rb['day_t']:+.2f}", "maxdiff", r["max_abs_event_diff_bp"])
OUT["cells"] = cells
P0ev = own[own.def_id == "IBIT_1m_K3"].reset_index(drop=True)
P0ev["v"], P0ev["nv"] = ev_values(M, "I1", P0ev, STK, 15, 3)
P0ev = P0ev.merge(sh[sh.def_id == "IBIT_1m_K3"][["session", "t", "event_id", "spy_z_t", "spy_z_tm1", "spot_eligible", "spot_confirm"]], on=["session", "t"])
OUT["P0"] = stats(P0ev, "v")
# alternative beta reading (exploratory): 5-minute grid on bar stamps <= g
va, na = ev_values(MA, "I1", P0ev, STK, 15, 3)
OUT["P0_alt_beta"] = stats(P0ev.assign(v=va), "v"); conf("exploratory", "P0 with the alternative 5-minute beta grid (own reading)")
print("P0 alt beta", fmt(OUT["P0_alt_beta"]))
for h in HS:
    for what in ("raw", "trig"):
        OUT[f"P0_{what}_{h}"] = stats(P0ev.assign(v=ev_values(M, "I1", P0ev, STK, h, 3, what)[0]), "v")

# ---------- 2. controls ----------
D = {}
# D6 1x funds
v, n = ev_values(M, "I1", P0ev, CTL, 15, 3); D["D6_ctl_3funds"] = stats(P0ev.assign(v=v), "v")
v2, n2 = ev_values(M, "I1", P0ev, ["FBTC", "GBTC"], 15, 2); D["D6_ctl_FBTC_GBTC"] = stats(P0ev.assign(v=v2), "v")
D["D6_P0_minus_ctl"] = stats(P0ev.assign(v=P0ev.v - v), "v"); conf("registered", "D6")
for h in (5, 30):
    D[f"D6_ctl_h{h}"] = stats(P0ev.assign(v=ev_values(M, "I1", P0ev, CTL, h, 3)[0]), "v")
# D7 spot-confirmed
el = P0ev[P0ev.spot_eligible.astype(bool)]
D["D7_confirmed"] = stats(el[el.spot_confirm.astype(bool)], "v"); D["D7_unconfirmed_n"] = int((~el.spot_confirm.astype(bool)).sum())
D["D7_eligible_all"] = stats(el, "v"); D["D7_not_eligible"] = stats(P0ev[~P0ev.spot_eligible.astype(bool)], "v"); conf("registered", "D7")
# D10 / D18 market shocks
for tag, d in (("D10_SPY", "SPY_1m_K3"), ("D18_QQQ", "QQQ_1m_K3")):
    ev = own[own.def_id == d].reset_index(drop=True)
    for h in HS:
        D[f"{tag}_h{h}"] = stats(ev.assign(v=ev_values(M, "I1", ev, STK, h, 3)[0]), "v")
    D[f"{tag}_raw15"] = stats(ev.assign(v=ev_values(M, "I1", ev, STK, 15, 3, "raw")[0]), "v")
    b = builder_values(rows, d, STK, 15, 3).join(sh[sh.def_id == d].set_index("event_id")[["session"]])
    D[f"{tag}_builder15"] = stats(b.rename(columns={"mean": "v"}), "v"); conf("registered", tag)
# D11 no market shock
mk = (P0ev.spy_z_t.abs() >= 2) | (P0ev.spy_z_tm1.abs() >= 2)
D["D11_no_spy2"] = stats(P0ev[~mk], "v"); D["D11_with_spy2"] = stats(P0ev[mk], "v"); conf("registered", "D11")
# D12 placebo (builder's placebo minutes; values from the builder's rows AND from own maps)
pk = pm[(pm.def_id == "IBIT_1m_K3") & pm.kept.astype(bool)].copy()
pk["si"] = pk.placebo_session.map(si); pk["session"] = pk.placebo_session
pk["v_own"], _ = ev_values(M, "I1", pk, STK, 15, 3)
pvb = pv.rename(columns={"mean": "v_b"})[["parent_event_id", "session", "v_b"]]
pk = pk.merge(pvb, left_on=["parent_event_id", "placebo_session"], right_on=["parent_event_id", "session"], how="left", suffixes=("", "_y"))
D["D12_own_vs_builder_placebo_maxdiff_bp"] = float((pk.v_own - pk.v_b).abs().max())
D["D12_placebo_level"] = stats(pk.rename(columns={"v_own": "v"}), "v", by="placebo_session")
D["D12_placebo_level_by_parent_session"] = stats(pk.rename(columns={"v_own": "v"}), "v", by="parent_session")
pmn = pk.groupby("parent_event_id").v_own.mean().rename("pl")
ex = P0ev.merge(pmn, left_on="event_id", right_index=True, how="inner"); ex["excess"] = ex.v - ex.pl
D["D12_excess"] = stats(ex, "excess"); D["D12_events_with_placebo"] = stats(ex, "v"); D["D12_events_without_placebo"] = stats(P0ev[~P0ev.event_id.isin(ex.event_id)], "v")
conf("registered", "D12")
# placebo excess for the other horizons / sets with a DEV-relevant reading (exploratory, same placebo minutes)
for st, mn, h in (("STK", 3, 5), ("STK", 3, 30), ("MIN", 3, 15), ("LEV", 2, 15)):
    pv_, _ = ev_values(M, "I1", pk, SETS[st], h, mn); e_, _ = ev_values(M, "I1", P0ev, SETS[st], h, mn)
    q = P0ev.assign(e=e_).merge(pk.assign(p=pv_).groupby("parent_event_id").p.mean(), left_on="event_id", right_index=True)
    D[f"D12x_excess_{st}_h{h}"] = stats(q.assign(x=q.e - q.p), "x"); conf("exploratory", f"placebo excess {st} h{h}")
# D13 catch-up split (builder's G at the bar-t close; H from the builder rows = own within rounding, checked above)
r13 = p0r[p0r.valid_15.astype(bool) & np.isfinite(p0r.G_bp)].copy()
g = r13.assign(pos=r13.G_bp > 0).groupby(["session", "event_id", "pos"]).H_bp_15.mean().unstack("pos").reset_index()
D["D13_G_pos"] = stats(g.rename(columns={True: "v"}), "v"); D["D13_G_nonpos"] = stats(g.rename(columns={False: "v"}), "v")
g["diff"] = g[True] - g[False]; D["D13_diff"] = stats(g, "diff")
D["D13_share_rows_G_pos"] = float((r13.G_bp > 0).mean()); D["D13_median_G_bp"] = float(r13.G_bp.median())
slope = float((r13.H_bp_15 * r13.G_bp).sum() / (r13.G_bp ** 2).sum())
ss = r13.groupby("session").apply(lambda x: pd.Series({"a": (x.H_bp_15 * x.G_bp).sum(), "b": (x.G_bp ** 2).sum()}), include_groups=False)
jk = np.array([(ss.a.sum() - a) / (ss.b.sum() - b) for a, b in zip(ss.a, ss.b)]); nJ = len(jk)
D["D13_fill_slope"] = slope; D["D13_fill_slope_jackknife_se"] = float(math.sqrt((nJ - 1) / nJ * ((jk - jk.mean()) ** 2).sum()))
# winsorised slope (exploratory robustness: G clipped at its 1st / 99th percentile)
lo, hi = r13.G_bp.quantile([.01, .99]); gc = r13.G_bp.clip(lo, hi)
D["D13_fill_slope_G_winsor"] = float((r13.H_bp_15 * gc).sum() / (gc ** 2).sum()); conf("registered", "D13")
conf("exploratory", "D13 fill slope with G winsorised 1/99")
OUT["D"] = D
for k, v in D.items(): print(k, fmt(v) if isinstance(v, dict) else v)

# ---------- 3. shuffled-shock-time null ----------
A = setmap(M, "I1", 15, STK); nn = np.isfinite(A).sum(1)
with np.errstate(invalid="ignore"):
    U = np.where(nn >= 3, np.nansum(A, 1) / np.maximum(nn, 1), np.nan)          # sessions x 390, unsigned
B = Bars(); cI = B.C[:, IX["IBIT"], :]
r1 = np.full_like(cI, np.nan); r1[:, 1:] = np.log(cI[:, 1:] / cI[:, :-1]); sgn = np.sign(r1)
def draw_times(k):
    """k minutes in 09:50..15:25 at least 31 apart, uniform over all such sets (gap construction; rejection
    sampling cannot finish for the session with 11 events)."""
    free = 336 - 30 * (k - 1)
    return 20 + np.sort(rng.choice(free, size=k, replace=False)) + 30 * np.arange(k)
by = P0ev.groupby("si"); sess_ids = list(by.groups); ks = [len(by.get_group(s)) for s in sess_ids]; sides = [by.get_group(s).side.values for s in sess_ids]
evmask = np.zeros_like(U, bool)
for s, t in zip(P0ev.si, P0ev.t): evmask[s, max(0, t - 30):t + 31] = True
NS = 5000; res = {"own_side": [], "event_side": [], "own_side_away": []}
for b in range(NS):
    dm = {k: [] for k in res}
    for s, k, sd_ in zip(sess_ids, ks, sides):
        t = draw_times(k); u = U[s, t]
        a = u * sgn[s, t]; a = a[np.isfinite(a) & (sgn[s, t] != 0)]
        if len(a): dm["own_side"].append(a.mean())
        c = u * rng.permutation(sd_); c = c[np.isfinite(c)]
        if len(c): dm["event_side"].append(c.mean())
        ok = ~evmask[s, t]; a2 = (u * sgn[s, t])[ok]; a2 = a2[np.isfinite(a2) & (sgn[s, t][ok] != 0)]
        if len(a2): dm["own_side_away"].append(a2.mean())
    for k in res:
        x = np.array(dm[k]); res[k].append((x.mean(), day_t(x), len(x)))
act_m, act_t = OUT["P0"]["day_mean"], OUT["P0"]["day_t"]
OUT["null"] = {}
for k, v in res.items():
    v = np.array(v)
    OUT["null"][k] = dict(draws=NS, null_mean_of_day_mean=float(v[:, 0].mean()), null_sd=float(v[:, 0].std()),
                          q05=float(np.quantile(v[:, 0], .05)), q50=float(np.quantile(v[:, 0], .5)), q95=float(np.quantile(v[:, 0], .95)),
                          pct_actual_day_mean=float((v[:, 0] < act_m).mean() * 100), pct_actual_day_t=float((v[:, 1] < act_t).mean() * 100),
                          null_mean_t=float(v[:, 1].mean()), sessions_mean=float(v[:, 2].mean()))
    conf("exploratory", f"shuffled-shock-time null ({k})"); print("null", k, OUT["null"][k])
# all-minute baseline: mean own-side unsigned drift at every DEV minute 09:50..15:25 with |z| < 2 (exploratory)
z = np.abs(r1) / meta["sig"]["IBIT"][:, None]
allm = []
for s in B.dev_idx:
    t = np.arange(20, 356); a = U[s, t] * sgn[s, t]; k = np.isfinite(a) & (sgn[s, t] != 0) & (z[s, t] < 2)
    allm += [(sessions[s], x) for x in a[k]]
OUT["all_quiet_minutes"] = stats(pd.DataFrame(allm, columns=["session", "v"]), "v"); conf("exploratory", "all quiet minutes |z|<2 baseline")
print("all quiet minutes", fmt(OUT["all_quiet_minutes"]))
# z-bucket profile (exploratory): own-side drift by |z| bucket over all minutes, no refractory
prof = {}
for lo_, hi_ in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 99)):
    rr = []
    for s in B.dev_idx:
        t = np.arange(20, 356); a = U[s, t] * sgn[s, t]; k = np.isfinite(a) & (sgn[s, t] != 0) & (z[s, t] >= lo_) & (z[s, t] < hi_)
        rr += [(sessions[s], x) for x in a[k]]
    prof[f"{lo_}-{hi_}"] = stats(pd.DataFrame(rr, columns=["session", "v"]), "v")
    print("zbucket", lo_, hi_, fmt(prof[f"{lo_}-{hi_}"]))
OUT["z_profile"] = prof; conf("exploratory", "|z| bucket profile of own-side drift, all minutes (5 buckets, 1 config)")
OUT["configs"] = CONF
json.dump(OUT, open(f"{S}/analyst_c/c2_results.json", "w"), indent=1, default=float)
P0ev.to_parquet(f"{S}/analyst_c/p0_events_own.parquet"); pk.to_parquet(f"{S}/analyst_c/p0_placebo_own.parquet")
