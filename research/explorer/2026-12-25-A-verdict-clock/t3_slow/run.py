"""A8 T3: why are the SLOW and STUCK setups slow? Educational only - not financial advice.   python3 run.py
Counts only (Live), classes are FORECAST (T2's F3, frozen k). Writes results.json, slow_setups.csv (the SLOW + STUCK set), all_classes.csv."""
import json, os, sys
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../t2_forecast")
import forecast as T2
K = json.load(open(H + "/../t2_forecast/frozen.json"))["k"]
START, LAST, SLOW = "2026-12-02", "2026-12-24", ["SLOW", "STUCK"]
FOLLOWS = {"cost_filter", "spread", "not_shortable", "halted", "liquidity_cap", "quote", "passed", "rejected"}   # rejected = 1 order, stock halt
BRAKES = {"setup_daily_loss", "burst_brake"}
ACCOUNT = {"lot_cap", "max_positions_setup", "opposite_side", "already_in_symbol", "twin", "slots", "buying_power", "shock"}
def why(b, reason):
    if b in FOLLOWS: return "follows"
    if b in BRAKES: return "brake"
    if b in ACCOUNT: return "account"
    if b == "submitted": return "traded"
    r = str(reason).lower()
    if "daily loss limit" in r: return "account"
    if r.startswith(("missed", "position mismatch")): return "system"
    if r.startswith("price"): return "follows"
    raise ValueError((b, reason))
KINDS = ["follows", "account", "brake", "system"]
sig = pd.read_csv(T2.DATA + "/signals_arena.csv.gz"); sig["kind"] = [why(b, r) for b, r in zip(sig.bucket, sig.reason)]
tr = pd.read_csv(T2.DATA + "/trades.csv.gz")

def opps(upto):
    """One row per setup + date + symbol + side: traded or not, and which kinds of block it met."""
    key = ["setup", "date", "symbol", "side"]; s = sig[sig.date <= upto]
    o = s.assign(v=1).pivot_table(index=key, columns="kind", values="v", aggfunc="max", fill_value=0).reindex(columns=KINDS, fill_value=0)
    t = tr[(tr.date >= START) & (tr.date <= upto)].groupby(key).size().rename("n")
    o = o.join(t, how="outer").fillna(0).astype(int).reset_index(); o["traded"] = (o.n > 0).astype(int)
    return o

def classes(past, names, use, method="F3"):
    """`use` = table the days are drawn from; trades and seated days so far always come from the real table `past`."""
    p = past.groupby("setup").agg(d=("seated", "sum"), t=("trades", "sum")); out = {}
    for s in names:
        d, t = int(p.d[s]), int(p.t[s])
        if d >= 15 and t >= 30: out[s] = ("READY", 0, 0); continue
        if method == "F1":       # own average only (exploratory)
            m = use[(use.setup == s) & (use.seated == 1)].trades.mean(); n = 0 if t >= 30 else np.ceil((30 - t) / m) if m > 0 else 999
            p50 = p80 = int(max(n, 15 - d))
        else:
            x, _ = T2.f3_paths(use, s, 64, K); ok = ((t + x >= 30) & (d + np.arange(1, 65) >= 15)).mean(0)
            p50, p80 = [int(np.argmax(ok >= q)) + 1 if (ok >= q).any() else 999 for q in (.5, .8)]
        out[s] = ("SOON" if p50 <= 9 else "ON THE WAY" if p50 <= 23 else "SLOW" if p50 <= 64 else "STUCK", p50, p80)
    return pd.DataFrame(out, index=["cls", "p50", "p80"]).T

def lifted(past, o, kinds, names=None):
    """Seated days since 12-02 with the blocked signals of these kinds added as trades (names=None: every setup, pools too)."""
    b = o[(o.traded == 0) & (o[kinds].max(axis=1) == 1)]
    if names is not None: b = b[b.setup.isin(names)]
    u = past.merge(b.groupby(["setup", "date"]).size().rename("add").reset_index(), how="left", on=["setup", "date"])
    u["trades"] += u["add"].fillna(0).astype(int); return u.drop(columns="add")

def split(dd, o, names):
    """Day split first match wins: traded, all blocked, no signal. Blocked days shown by the kinds met that day."""
    x = dd[dd.setup.isin(names)]; q = o[o.setup.isin(names)]; n = len(x)
    if not n: return {}
    c = x.state.value_counts(); r = dict(setups=int(x.setup.nunique()), days=n, **{k + "_pct": round(100 * c.get(k, 0) / n, 1) for k in ("no signal", "all blocked", "traded")})
    per = x.assign(z=x.state == "no signal", b=x.state == "all blocked").groupby("setup")[["z", "b"]].mean(); r["no_signal_pct_median_setup"] = round(100 * per.z.median(), 1)
    r["setups_no_signal_on_half_or_more_days"] = int((per.z >= .5).sum()); r["setups_never_signalled"] = int((per.z == 1).sum())
    b = x[x.state == "all blocked"]; r["all_blocked_days"] = len(b); r["all_blocked_days_met"] = {k: int(b[k].sum()) for k in KINDS}
    u = q[q.traded == 0]; r["signals_distinct"] = len(q); r["signals_traded_pct"] = round(100 * q.traded.mean(), 1); r["blocked_signals"] = len(u)
    r["blocked_signals_met"] = {k: int(u[k].sum()) for k in KINDS}
    r["signals_per_day"] = round(len(q) / n, 2); r["trades_per_day"] = round(q.n.sum() / n, 2); return r

def study(upto):
    past = T2.load(upto); full = T2.load(LAST); names = sorted(full[(full.date == LAST) & (full.testing == 1)].setup)
    if upto == LAST: assert len(names) == 182
    o = opps(upto); base = classes(past, names, past); slow = list(base.index[base.cls.isin(SLOW)])
    dd = past[(past.date >= START) & (past.seated == 1)].copy()
    dd = dd.merge(o.groupby(["setup", "date"])[KINDS].max().reset_index(), how="left", on=["setup", "date"])
    dd["state"] = np.where(dd.trades > 0, "traded", np.where(dd[KINDS].isna().all(axis=1), "no signal", "all blocked")); dd[KINDS] = dd[KINDS].fillna(0).astype(int)
    r = dict(classes=base.cls.value_counts().to_dict(), slow_plus_stuck=len(slow)); others = [s for s in names if s not in slow]
    r["day_split"] = {"SLOW+STUCK": split(dd, o, slow), "SLOW": split(dd, o, list(base.index[base.cls == "SLOW"])), "STUCK": split(dd, o, list(base.index[base.cls == "STUCK"])), "other seated setups": split(dd, o, others)}
    # gap in trades per day against the other seated setups, as an exact product of three ratios (log shares)
    def f(ns):
        x, q = dd[dd.setup.isin(ns)], o[o.setup.isin(ns)]; sd = (x.state != "no signal").sum(); return np.array([sd / len(x), len(q) / sd, q.n.sum() / len(q)])
    a, b = f(slow), f(others); g = np.log(a / b); lab = ["signal on the day", "signals per signal day", "trades per signal"]
    r["pace_gap_vs_others"] = dict(slow=dict(zip(lab, a.round(3))), others=dict(zip(lab, b.round(3))), share_of_gap_pct=dict(zip(lab, (100 * g / g.sum()).round(0))))
    r["ceilings"] = {}; keep = {}
    for lab, kinds, who, m in [("ALL blocks", KINDS, slow, "F3"), ("ACCOUNT blocks only", ["account"], slow, "F3"), ("x: ALL blocks, pools lifted too", KINDS, None, "F3"),
                               ("x: follows-the-setup blocks only", ["follows"], slow, "F3"), ("x: own brakes only", ["brake"], slow, "F3")]:
        c = classes(past, slow, lifted(past, o, kinds, who), m); keep[lab] = c
        r["ceilings"][lab] = dict(leave=int((~c.cls.isin(SLOW)).sum()), of=len(slow), now=c.cls.value_counts().to_dict(),
                                  leave_from_SLOW=int((~c.cls[base.cls[slow] == "SLOW"].isin(SLOW)).sum()), leave_from_STUCK=int((~c.cls[base.cls[slow] == "STUCK"].isin(SLOW)).sum()))
    f1 = classes(past, names, past, "F1"); s1 = list(f1.index[f1.cls.isin(SLOW)]); c1 = classes(past, s1, lifted(past, o, KINDS, s1), "F1"); d1 = split(dd, o, s1)
    r["x_own_average_F1"] = dict(classes=f1.cls.value_counts().to_dict(), slow_plus_stuck=len(s1), also_in_F3_set=len(set(s1) & set(slow)), no_signal_pct=d1["no signal_pct"],
                                 all_blocked_pct=d1["all blocked_pct"], ceiling_all_leave=int((~c1.cls.isin(SLOW)).sum()))
    # descriptive groups
    side = pd.concat([sig[["setup", "side"]], tr[["setup", "side"]]]).groupby("setup").side.agg(lambda v: "long" if (v > 0).all() else "short" if (v < 0).all() else "both")
    m = pd.DataFrame(index=names); m["family"] = past.groupby("setup").family.first(); m["side"] = side.reindex(names).fillna("never signalled")
    gn = m.family.str.startswith("GEN"); m.loc[gn, "side"] = m.family[gn].str[4:]; m["source"] = np.where(gn, "Generator", "other"); m["fam"] = np.where(gn, "GEN", m.family)
    r["groups"] = {}
    for col in ("source", "side", "fam"):
        for v, ns in m.groupby(col).groups.items():
            ss = [s for s in ns if s in slow]
            if col == "fam" and len(ns) < 3: continue
            z = split(dd, o, ss); r["groups"][f"{col}: {v}"] = dict(seated=len(ns), slow_stuck=len(ss), leave_if_all_traded=int((~keep["ALL blocks"].cls[ss].isin(SLOW)).sum()),
                **{k: z.get(k) for k in ("days", "no signal_pct", "all blocked_pct", "traded_pct", "signals_distinct", "signals_traded_pct", "blocked_signals_met")})
    small = [s for v, ns in m.groupby("fam").groups.items() if len(ns) < 3 for s in ns]; ss = [s for s in small if s in slow]; z = split(dd, o, ss)
    r["groups"]["fam: all families with 1-2 seated setups"] = dict(seated=len(small), slow_stuck=len(ss), leave_if_all_traded=int((~keep["ALL blocks"].cls[ss].isin(SLOW)).sum()), **{k: z.get(k) for k in ("days", "no signal_pct", "all blocked_pct", "traded_pct")})
    p = past.groupby("setup").agg(seated_days=("seated", "sum"), trades=("trades", "sum")); t = m.join(p).join(base)
    st = dd.pivot_table(index="setup", columns="state", values="date", aggfunc="size", fill_value=0); t = t.join(st)
    r["young_under_5_days_since_1202"] = int((dd[dd.setup.isin(slow)].groupby("setup").size() < 5).sum())
    r["slow_with_under_15_trades"] = int((p.trades[slow] < 15).sum())
    u = o[(o.traded == 0) & o.setup.isin(slow)]; n = u.groupby("setup").size().reindex(slow).fillna(0).sort_values(ascending=False)
    r["blocked_by_reason_can_overlap"] = sig.merge(u[["setup", "date", "symbol", "side"]]).drop_duplicates(["setup", "date", "symbol", "side", "bucket"]).bucket.value_counts().to_dict()
    r["blocked_concentration"] = dict(top3=n.head(3).astype(int).to_dict(), top3_pct=round(100 * n.head(3).sum() / n.sum()), setups_with_none=int((n == 0).sum()), setups_with_2_or_fewer=int((n <= 2).sum()), on_1224=int((u.date == LAST).sum()))
    t = t.join(o[o.traded == 0].groupby("setup").size().rename("blocked_signals")).fillna({"blocked_signals": 0}).join(keep["ALL blocks"].cls.rename("ceiling_all")).join(keep["ACCOUNT blocks only"].cls.rename("ceiling_account"))
    return r, t, slow

if __name__ == "__main__":
    r, t, slow = study(LAST); r2, _, slow2 = study("2026-12-23")
    t.to_csv(H + "/all_classes.csv", index_label="setup"); t[t.cls.isin(SLOW)].sort_values(["cls", "p50"]).to_csv(H + "/slow_setups.csv", index_label="setup")
    out = dict(label="Live counts; classes and dates are FORECAST, untested at this range, if it stays seated; T2 verdict FAIL", k=K, configs_tried=8,
               configs="planned: all-block and account-block ceilings (2). Exploratory: pools lifted, follows only, brakes only, F1 classes, F1 ceiling, pace-gap split (6). All repeated without 12-24.",
               all_sessions=r, without_1224=r2, set_changes_without_1224=dict(added=sorted(set(slow2) - set(slow)), dropped=sorted(set(slow) - set(slow2))), slow_set=list(t.index[t.cls == "SLOW"]), stuck_set=list(t.index[t.cls == "STUCK"]))
    f = H + "/../t1_status/status.csv"       # cross-check only
    if os.path.exists(f): a = pd.read_csv(f).set_index("setup")["class"].reindex(t.index); out["class_differences_vs_T1_table"] = int((a != t.cls).sum())
    json.dump(out, open(H + "/results.json", "w"), indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v))
