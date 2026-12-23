"""T1 silence waterfall (Live, ARENA 2026-12-02..12-22). Research only. Educational only - not financial advice.
Run: python3 t1_silence.py   -> results.json, tables.csv, ../charts/t1_silence.png"""
import json, os, re
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "..", "data")
NAME = dict(primary="H", testing="G", testing2="A", explore1="B", livelab="C", testingd="D", testinge="E", testingf="F", gen="GEN")
K = ["account", "setup", "date"]
HALT_B, CONF_B = ["halted", "halt", "shock"], ["already_in_symbol", "opposite_side", "twin", "lot_cap", "slots", "buying_power"]
REACHED = ["submitted", "spread", "cost_filter", "liquidity_cap", "passed", "quote", "rejected"]

b = pd.read_csv(f"{D}/setup_sessions.csv.gz")
b = b[(b.account != "graveyard") & (b.arena == 1) & (b.seat_inferred == 0)].copy()
s = pd.read_csv(f"{D}/signals_arena.csv.gz"); s = s[s.account != "graveyard"].copy()
t = pd.read_csv(f"{D}/trades.csv.gz"); t = t[(t.account != "graveyard") & (t.date >= "2026-12-02")].copy()
# ---- buckets by exact reason (AMENDMENT 2; risk.py: 'daily loss limit' / 'scaled loss limit' are account halts)
s["b2"] = s.bucket.where(~s.reason.isin(["daily loss limit", "scaled loss limit"]), "halted")
s["b2"] = np.where((s.b2 == "other") & s.reason.astype(str).str.startswith("missed"), "missed_before_scan", s.b2)
s["conf"], s["halt"] = s.b2.isin(CONF_B), s.b2.isin(HALT_B)
s["fix"], s["sub"] = s.conf | s.halt, s.status == "submitted"
def side_of(x):
    k = [w for w in re.split(r"[-_]", x) if w in ("long", "short")]
    return k[-1] if k else None
obs = pd.concat([t[["setup", "side"]], s[["setup", "side"]]]).groupby("setup").side.agg(lambda v: set(v))
side = lambda x: side_of(x) or {frozenset([1]): "long", frozenset([-1]): "short", frozenset([1, -1]): "both"}.get(frozenset(obs.get(x, [])), "unknown")
def fam(x, f):
    if f != "GEN": return f
    w = next((p for p in x.split("-") if p in ("OPEN", "AM", "LAM", "MID", "LUNCH", "PM", "LATE")), "NA")
    return f"GEN {w} {side(x)}"
b["fam"] = [fam(x, f) for x, f in zip(b.setup, b.family)]
g = s.groupby(K).agg(rows=("fix", "size"), conf=("conf", "sum"), halt=("halt", "sum"), fix=("fix", "sum"), sub=("sub", "sum"),
                     notfix=("fix", lambda v: (~v).sum())).reset_index()
b = b.merge(g, how="left", on=K); b[["rows", "conf", "halt", "fix", "sub", "notfix"]] = b[["rows", "conf", "halt", "fix", "sub", "notfix"]].fillna(0).astype(int)
assert (b.rows == b.signals).all() and len(s) == b.rows.sum()
b["cls"] = np.select([b.active == 1, b["sub"] > 0, b.rows == 0, b.fix > 0], ["active", "submitted_not_filled", "no_signal", "placement_fixable"], "not_fixable_only")
CL = ["active", "no_signal", "not_fixable_only", "placement_fixable", "submitted_not_filled"]
WIN = {"ARENA": ("2026-12-02", "2026-12-22"), "ARENA-A": ("2026-12-02", "2026-12-11"), "HOLD (time-ordered, partly seen)": ("2026-12-14", "2026-12-22"), "12-22 only": ("2026-12-22", "2026-12-22")}
inw = lambda d, w: d[d.date.between(*WIN[w])]

def water(d):
    c = d.cls.value_counts().reindex(CL, fill_value=0); n, sil, act = len(d), int((d.active == 0).sum()), int(d.active.sum())
    x = d[d.active == 0]; r = lambda a, k: round(100 * a / k, 2) if k else None
    return dict(seat_sessions=n, setups=int(d.setup.nunique()), silent=sil, silent_pct=r(sil, n), **{k: int(v) for k, v in c.items()},
                no_signal_pct_of_silent=r(c.no_signal, sil), not_fixable_pct_of_silent=r(c.not_fixable_only, sil),
                ceiling_pct_of_silent=r(c.placement_fixable, sil), ceiling_pct_of_active=r(c.placement_fixable, act),
                conflict_only_n=int((x.conf > 0).sum()), halt_n=int((x.halt > 0).sum()),
                conflict_pct_of_silent=r((x.conf > 0).sum(), sil), conflict_pct_of_active=r((x.conf > 0).sum(), act))
rng = lambda: np.random.default_rng(1223)
def ci(d, num, den, B=10000):
    p = d.assign(n=num(d).astype(int), m=den(d).astype(int)).groupby("date")[["n", "m"]].sum().to_numpy()
    q = p[rng().integers(0, len(p), (B, len(p)))].sum(1)
    return [round(float(v), 2) for v in np.percentile(100 * q[:, 0] / q[:, 1], [2.5, 97.5])]
out = dict(source="Live (paper, run 1), ARENA 2026-12-02..12-22, 9 testing accounts, Graveyard excluded", windows={})
for w in WIN:
    d = inw(b, w); o = water(d)
    if w != "12-22 only":
        o["ci95_silent_pct"] = ci(d, lambda x: x.active == 0, lambda x: x.active >= 0)
        o["ci95_ceiling_pct_of_silent"] = ci(d, lambda x: x.cls == "placement_fixable", lambda x: x.active == 0)
        o["ci95_ceiling_pct_of_active"] = ci(d, lambda x: x.cls == "placement_fixable", lambda x: x.active == 1)
        o["ci95_not_fixable_pct_of_silent"] = ci(d, lambda x: x.cls == "not_fixable_only", lambda x: x.active == 0)
    out["windows"][w] = o
acc = {NAME[a]: water(d) for a, d in b.groupby("account")}; out["by_account_ARENA"] = acc
out["by_account_HOLD"] = {NAME[a]: water(d) for a, d in inw(b, list(WIN)[2]).groupby("account")}
b["grp"] = np.where(b.family == "GEN", "GEN (all windows)", b.family)
sz = b.groupby("grp").size(); b["grp"] = b.grp.where(b.grp.map(sz) >= 30, "families with < 30 seat-sessions")
out["by_family_group_ARENA"] = {k: water(d) for k, d in b.groupby("grp")}
out["gen_by_window_side_ARENA"] = {k: water(d) for k, d in b[b.family == "GEN"].groupby("fam")}
out["by_date_ARENA"] = {k: {q: v[q] for q in ("seat_sessions", "active", "no_signal", "not_fixable_only", "placement_fixable")} for k, v in ((k, water(d)) for k, d in b.groupby("date"))}
# ---- which block, on silent seat-sessions (any-of: a seat-session may appear in several rows)
S = s.merge(b[K + ["active", "cls", "grp", "fam"]], on=K)
sil = S[S.active == 0]
out["silent_blocks"] = {k: dict(rows=int(len(d)), seat_sessions=int(d.groupby(K).ngroups)) for k, d in sil.groupby("b2")}
nf = sil[sil.cls == "not_fixable_only"].groupby(K).b2.agg(set)
out["not_fixable_only_sets"] = {"+".join(sorted(k)): int(v) for k, v in nf.map(frozenset).value_counts().items()}
out["friction_silent_pct_of_active"] = round(100 * len(nf) / b.active.sum(), 2)
px = b[b.cls == "placement_fixable"]
out["fixable_silent_detail"] = dict(by_account={NAME[k]: int(v) for k, v in px.account.value_counts().items()}, by_date={k: int(v) for k, v in px.date.value_counts().sort_index().items()},
    also_had_a_not_fixable_block=int((px.notfix > 0).sum()), single_worst_account_date_share_pct=round(100 * px.groupby(["account", "date"]).size().max() / len(px), 1), setups=int(px.setup.nunique()))
z = b.groupby("setup").agg(n=("active", "size"), a=("active", "sum"), r=("rows", "sum"))
out["never"] = dict(setups=len(z), no_signal_all_arena_setups=int((z.r == 0).sum()), no_signal_all_arena_seat_sessions=int(z.n[z.r == 0].sum()), signalled_never_traded_setups=int(((z.a == 0) & (z.r > 0)).sum()), signalled_never_traded_seat_sessions=int(z.n[(z.a == 0) & (z.r > 0)].sum()))
out["other_bucket_rows"] = {k: int(v) for k, v in s[s.bucket == "other"].reason.str.replace(r"at [\d:]+", "at <time>", regex=True).value_counts().items()}
out["fixable_buckets_with_zero_rows"] = [k for k in CONF_B + HALT_B if not (s.b2 == k).any()]
# ---- [added] PROJECTION: discount the ceiling by the pass rate of signals that reach the quote / cost checks
def proj(w):
    r = inw(s, w); p = r["sub"].sum() / r.b2.isin(REACHED).sum(); d = inw(b, w); n = d.fix[d.cls == "placement_fixable"]
    return dict(p=round(float(p), 3), freed_active_upper=round(float((1 - (1 - p) ** n).sum()), 1), pct_of_active=round(float(100 * (1 - (1 - p) ** n).sum() / d.active.sum()), 2))
out["PROJECTION_discounted_ceiling"] = {w: proj(w) for w in list(WIN)[:3]}
# ---- blocked signals on ACTIVE seat-sessions, in signal units (account x setup x symbol x side x date)
ho = t.assign(e=pd.to_datetime(t.entry_time), x=pd.to_datetime(t.exit_time))
by = {k: d for k, d in ho.groupby(["account", "date", "symbol"])}
def other_held(r):   # another setup's lot open at the block (rebuilt from trades; fills land seconds after submit)
    d = by.get((r.account, r.date, r.symbol)); ts = pd.Timestamp(r.ts)
    if d is None: return "none found"
    d = d[(d.e <= ts + pd.Timedelta("60s")) & (d.x > ts - pd.Timedelta("60s"))]
    if r.b2 == "opposite_side": d = d[d.side == -r.side]
    return "none found" if d.empty else "other setup" if (d.setup != r.setup).any() else "own lots only"
cf = S[S.conf].copy(); cf["held"] = [other_held(r) for r in cf.itertuples()]
S["own"] = False; S.loc[cf.index[cf.held == "own lots only"], "own"] = True
S["fixs"] = S.fix & ~S.own
out["conflict_rows_holder"] = {f"{a}|{k}": int(v) for (a, k), v in cf.groupby(["b2", "held"]).size().items()}
U = K + ["symbol", "side"]
def units(d):
    u = d.groupby(U).agg(sub=("sub", "any"), fx=("fixs", "any"), cf=("conf", "any"), h=("halt", "any"), dl=("b2", lambda v: (v == "setup_daily_loss").any()))
    n = len(u); q = ~u["sub"]; f = q & u.fx
    r = dict(rows=len(d), units=n, submitted=int(u["sub"].sum()), fixable_blocked=int(f.sum()), not_fixable_blocked=int((q & ~u.fx).sum()), fixable_blocked_pct=round(100 * f.sum() / n, 2),
             of_which_halt=int((f & u.h).sum()), own_setup_daily_stop_units=int((q & ~u.fx & u.dl).sum()))
    return r
act = S[S.active == 1]
out["active_seats_signal_units"] = {w: units(inw(act, w)) for w in list(WIN)[:3]}
out["active_seats_units_by_account"] = {NAME[a]: units(d) for a, d in act.groupby("account")}
out["active_seats_units_by_family_group"] = {a: units(d) for a, d in act.groupby("grp")}
qa = act[~act["sub"]]
out["active_seats_blocks"] = {k: dict(rows=int(len(d)), units=int(d.groupby(U).ngroups), seat_sessions=int(d.groupby(K).ngroups)) for k, d in qa.groupby("b2")}
out["active_seats_with_fixable_block"] = dict(n=int(act[act.fixs].groupby(K).ngroups), of=int(b.active.sum()))
out["all_seats_signal_units"] = {w: units(inw(S, w)) for w in list(WIN)[:3]}
four = [out["windows"][w][k] for w in (list(WIN)[0], list(WIN)[2]) for k in ("ceiling_pct_of_silent", "ceiling_pct_of_active")]
out["bar"] = dict(four_ceilings_pct=four, closed=bool(min(four) < 5), all_four_below_5=bool(max(four) < 5))
out["configs"] = dict(planned=1, added=1, note="added = PROJECTION discount; per-account / family / window tables are breakdowns of the one configuration")
json.dump(out, open(f"{H}/results.json", "w"), indent=1)
pd.concat([pd.DataFrame(out[k]).T.assign(table=k) for k in ("windows", "by_account_ARENA", "by_account_HOLD", "by_family_group_ARENA", "gen_by_window_side_ARENA")]).to_csv(f"{H}/tables.csv")
# ---- chart
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
A = out["windows"]["ARENA"]; rows = [("ALL", A)] + sorted(acc.items(), key=lambda k: -k[1]["silent_pct"])
C = [("active", "Traded (active day)", "#2a78d6"), ("no_signal", "Silent: no signal at all", "#c3c2b7"), ("not_fixable_only", "Silent: spread, cost, borrow or other setup-level block", "#eda100"), ("placement_fixable", "Silent: blocked by the account (another setup's position, or a halt)", "#e34948")]
fig, ax = plt.subplots(figsize=(11, 6.4), facecolor="#fcfcfb"); ax.set_facecolor("#fcfcfb")
for i, (n, d) in enumerate(rows):
    y, x = -i - (0.5 if i else 0), 0
    for k, _, c in C:
        v = 100 * d[k] / d["seat_sessions"]; ax.barh(y, v, left=x, color=c, height=0.66, edgecolor="#fcfcfb", linewidth=1.5)
        if v >= 4: ax.text(x + v / 2, y, f"{v:.0f}%", ha="center", va="center", fontsize=10, color="white" if k == "active" else "#0b0b0b")
        x += v
    ax.text(101, y, f"{d['placement_fixable']} of {d['silent']}", va="center", fontsize=10, color="#0b0b0b")
ax.text(101, 0.72, "account-blocked /\nsilent days", va="center", fontsize=9, color="#52514e")
ax.set_yticks([-i - (0.5 if i else 0) for i in range(len(rows))], ["All accounts"] + [f"Testing {n}" if n != "GEN" else "Setup Generator" for n, _ in rows[1:]], fontsize=10.5)
ax.set_xlim(0, 115); ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"], color="#52514e"); ax.tick_params(length=0)
for k in ax.spines.values(): k.set_visible(False)
ax.legend([plt.Rectangle((0, 0), 1, 1, color=c) for *_, c in C], [l for _, l, _ in C], loc="upper center", bbox_to_anchor=(0.46, -0.06), ncol=2, frameon=False, fontsize=9.5)
fig.suptitle(f"Most silent setups simply had no signal: moving seats between accounts\ncould rescue at most {A['placement_fixable']} of {A['silent']:,} silent setup-days ({A['ceiling_pct_of_silent']:.1f}%)", x=0.02, ha="left", fontsize=14, fontweight="bold", color="#0b0b0b")
fig.text(0.02, 0.015, "Share of setup-days (one setup in one account for one session). Source: Live, 9 testing accounts, 15 sessions 2026-12-02 to 12-22; Graveyard excluded. Educational only.", fontsize=8.5, color="#52514e")
fig.subplots_adjust(left=0.13, right=0.98, top=0.84, bottom=0.2); fig.savefig(f"{H}/../charts/t1_silence.png", dpi=140)
if __name__ == "__main__": print(json.dumps(out, indent=1))
