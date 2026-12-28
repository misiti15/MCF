"""Step 5: Move Hunt capture C1 / C2 for P0 on DEV. The registered catalogue failed its 60% overlap check (57.7%),
so its numbers are INFRA (shown, not valid); catalogue_alt75 is exploratory. Bar study on 2-year history bars."""
import sys, json, pickle
sys.path.insert(0, __import__("os").path.dirname(__file__))
from c_lib import *
rng = np.random.default_rng(11)
M = np.load(f"{S}/analyst_c/maps.npz"); meta = pickle.load(open(f"{S}/analyst_c/meta.pkl", "rb"))
sessions = meta["sessions"]; si = {d: i for i, d in enumerate(sessions)}
B = Bars(); syms = list(M["I1_syms"]); ME = M["I1_me"]
ev = pd.read_parquet(f"{S}/analyst_c/p0_events_own.parquet"); pk = pd.read_parquet(f"{S}/analyst_c/p0_placebo_own.parquet")
rows = dev("rows"); pl = dev("placebo")
cI = B.C[:, IX["IBIT"], :]; r1 = np.full_like(cI, np.nan); r1[:, 1:] = np.log(cI[:, 1:] / cI[:, :-1]); sg = np.sign(r1)
dev_sessions = [sessions[i] for i in B.dev_idx]
OUT = {}

def flags(moves, s_i, t, side, within=None):
    """indices of `moves` (one session's listed-name catalogue rows) flagged by a minute (t, side)."""
    out = []
    for idx, m in moves.iterrows():
        if (1 if m.side == "long" else -1) != side: continue
        j = syms.index(m.symbol); me = ME[s_i, j, t]
        if me < 0 or me >= m.m_ext: continue
        if within is not None and m.m_ext - me > within: continue
        fe = B.O[s_i, IX[m.symbol], me]
        if side * (m.ext_px - fe) / m.atr14 >= 0.5 * m.move_atr: out.append(idx)
    return out

def draw_times(k):
    free = 336 - 30 * (k - 1)
    return 20 + np.sort(rng.choice(free, size=k, replace=False)) + 30 * np.arange(k)

def c1(cat, sel, label, within=None):
    mv = cat[sel & cat.symbol.isin(STK)].reset_index(drop=True)
    by_s = {s: g for s, g in mv.groupby("session")}
    # events
    flagged = set(); per_ev = []
    for e in ev.itertuples():
        g = by_s.get(e.session)
        f = flags(g, e.si, e.t, e.side, within) if g is not None else []
        flagged.update(f); per_ev.append((e.session, e.event_id, len(f)))
    pe = pd.DataFrame(per_ev, columns=["session", "event_id", "nf"])
    # placebo minutes
    per_pl = []; 
    for p in pk.itertuples():
        g = by_s.get(p.placebo_session)
        per_pl.append((p.parent_event_id, p.parent_session, len(flags(g, p.si, p.t, p.side, within)) if g is not None else 0))
    pp = pd.DataFrame(per_pl, columns=["event_id", "session", "nf"])
    q = pe.merge(pp.groupby("event_id").nf.mean().rename("pl"), left_on="event_id", right_index=True)
    # shuffled-time null of recall: same sessions, same number of minutes, side = sign of IBIT in that minute
    cnt = ev.groupby("si").size(); null = []
    for b in range(400):
        fl = set()
        for s_i, k in cnt.items():
            g = by_s.get(sessions[s_i])
            if g is None: continue
            for t in draw_times(k):
                if sg[s_i, t] != 0 and np.isfinite(sg[s_i, t]): fl.update(flags(g, s_i, t, int(sg[s_i, t]), within))
        null.append(len(fl))
    null = np.array(null)
    ev_sess = set(ev.session); mv_ev = mv[mv.session.isin(ev_sess)]
    r = dict(label=label, moves_in_STK_names=len(mv), sessions_with_such_moves=mv.session.nunique(), moves_per_dev_session=len(mv) / 285,
             moves_on_sessions_with_a_shock=len(mv_ev), flagged_moves=len(flagged), recall=len(flagged) / max(len(mv), 1),
             flagged_per_dev_session=len(flagged) / 285,
             null_recall_mean=float(null.mean() / max(len(mv), 1)), null_flagged_mean=float(null.mean()), null_q05=float(np.quantile(null, .05)),
             null_q95=float(np.quantile(null, .95)), pct_actual_vs_null=float((null < len(flagged)).mean() * 100),
             flags_per_event=stats(pe, "nf"), flags_per_placebo_minute=stats(pp, "nf"), event_minus_placebo=stats(q.assign(x=q.nf - q.pl), "x"))
    print(label, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if not isinstance(v, dict)})
    print("   per event", fmt(r["flags_per_event"], 4)); print("   per placebo", fmt(r["flags_per_placebo_minute"], 4)); print("   excess", fmt(r["event_minus_placebo"], 4))
    return r

def c2(cat, label):
    thr = cat.drop_duplicates(["session", "side"]).set_index(["session", "side"]).thr25
    def share(df, sess_col):
        d = df[(df.def_id == "IBIT_1m_K3") & (df.delay == 2) & df.symbol.isin(STK) & df.has_entry.astype(bool) & (df.fwd90_bars > 0)].copy()
        d["mv"] = np.where(d.side > 0, d.fwd90_up_atr, d.fwd90_dn_atr)
        d["thr"] = [thr.get((s, "long" if sd > 0 else "short"), np.nan) for s, sd in zip(d[sess_col], d.side)]
        d["hit"] = (d.mv >= d.thr).astype(float); return d
    e = share(rows, "session"); p = share(pl, "session")
    ee = e.groupby(["session", "event_id"]).hit.mean().reset_index()
    ppp = p.groupby(["parent_event_id"]).hit.mean().rename("pl")
    q = ee.merge(ppp, left_on="event_id", right_index=True)
    pls = p.groupby(["session", "parent_event_id"]).hit.mean().reset_index()
    r = dict(label=label, rows_events=len(e), rows_placebo=len(p), precision_events=stats(ee, "hit"), base_rate_placebo=stats(pls, "hit"),
             lift=stats(q.assign(x=q.hit - q.pl), "x"), precision_events_with_placebo=stats(q, "hit"))
    for sd, nm in ((1, "up"), (-1, "down")):
        e_ = e[e.side == sd].groupby(["session", "event_id"]).hit.mean().reset_index(); r[f"precision_{nm}"] = stats(e_, "hit")
    print(label, "C2 precision", fmt(r["precision_events"], 4)); print("   base", fmt(r["base_rate_placebo"], 4)); print("   lift", fmt(r["lift"], 4))
    return r, e

# verify the builder's fwd90 columns on 3,000 random P0 rows from the bar grid (own code)
d = rows[(rows.def_id == "IBIT_1m_K3") & (rows.delay == 2) & rows.symbol.isin(STK) & rows.has_entry.astype(bool) & (rows.fwd90_bars > 0)].sample(3000, random_state=1)
mx = 0.0
for r_ in d.itertuples():
    i = si[r_.session]; k = IX[r_.symbol]; a, b_ = int(r_.m_e), min(int(r_.m_e) + 89, 384)
    up = (np.nanmax(B.H[i, k, a:b_ + 1]) - r_.F_e) / r_.atr14; dn = (r_.F_e - np.nanmin(B.L[i, k, a:b_ + 1])) / r_.atr14
    mx = max(mx, abs(up - r_.fwd90_up_atr), abs(dn - r_.fwd90_dn_atr))
OUT["fwd90_check_max_abs_diff_atr"] = mx; print("fwd90 check, 3000 rows, max abs diff (ATR):", mx)

for nm, lab in (("catalogue", "REGISTERED catalogue (INFRA: 57.7% overlap < 60%)"), ("catalogue_alt75", "EXPLORATORY catalogue_alt75 ($75M floor, 62.3% overlap)")):
    cat = dev(nm); assert cat.session.max() <= DEV_END
    lst = cat[cat.listed]
    OUT[nm] = {"label": lab, "top25_rows": int(cat.top25.sum()), "top25_in_STK": int((cat.top25 & cat.symbol.isin(STK)).sum()),
               "top25_in_LEV_CTL_other_listed": int((cat.top25 & cat.listed & ~cat.symbol.isin(STK)).sum())}
    OUT[nm]["C1_top25"] = c1(cat, cat.top25.astype(bool), f"{nm} C1 top25")
    OUT[nm]["C1_top25_within90"] = c1(cat, cat.top25.astype(bool), f"{nm} C1 top25, entry within 90 min of the extreme", within=90)
    OUT[nm]["C1_big_1atr"] = c1(cat, cat.move_atr >= 1.0, f"{nm} C1 crypto-group big movers (>= 1.0 ATR)")
    OUT[nm]["C1_big_1atr_within90"] = c1(cat, cat.move_atr >= 1.0, f"{nm} C1 big movers, within 90 min", within=90)
    OUT[nm]["C2"], e = c2(cat, nm)
json.dump(OUT, open(f"{S}/analyst_c/c5_results.json", "w"), indent=1, default=float)
