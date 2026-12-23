"""T3 placement counterfactual + crowding slope (PREREG T3, AMENDMENTS 1-8). Educational only - not financial advice.
Counterfactual on recorded Live signals (run 1), NOT a trading simulator: no prices, no R. Rules from mcf/execution/risk.py
check(): halt first; on a symbol already held: twin (same side) -> opposite side -> 3-lot cap. Assumptions in results.json."""
import json, re, glob
from pathlib import Path
from collections import defaultdict
import numpy as np, pandas as pd, yaml

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; CFG = "/home/user/MCF/config/"
SEED = 1223; rng = np.random.default_rng(SEED)
CONF = {"lot_cap", "opposite_side", "twin", "already_in_symbol", "slots", "buying_power"}
HALT = {"halted", "halt", "shock"}
R = {}

# ---------- data
S = pd.read_csv(ROOT / "data/setup_sessions.csv.gz")
S = S[(S.account != "graveyard") & (S.arena == 1) & (S.seat_inferred == 0)].copy()
G = pd.read_csv(ROOT / "data/signals_arena.csv.gz", low_memory=False)
G = G[G.account != "graveyard"].copy()
G.loc[G.reason == "daily loss limit", "bucket"] = "halted"
G["kind"] = np.select([G.bucket == "submitted", G.bucket.isin(CONF), G.bucket.isin(HALT)], ["sub", "conf", "halt"], "nofix")
T = pd.read_csv(ROOT / "data/trades.csv.gz"); T = T[(T.account != "graveyard") & (T.date >= "2026-12-02")]
key = ["account", "setup", "symbol", "side", "date"]
G = G.sort_values(["date", "ts"], kind="stable").reset_index(drop=True)
sub = G[G.kind == "sub"].copy(); sub["k"] = sub.groupby(key).cumcount(); sub["i"] = sub.index
T = T.sort_values("entry_time", kind="stable"); T["k"] = T.groupby(key).cumcount()
m = sub.merge(T[key + ["k", "entry_time", "exit_time"]], on=key + ["k"], how="left").set_index("i")
G["exit"] = m.exit_time.reindex(G.index)
unmatched = int(m.exit_time.isna().sum())
sec = lambda s: pd.to_timedelta(s.astype(str).str[11:].where(s.notna()), errors="coerce").dt.total_seconds()
G["t"], G["x"] = sec(G.ts), sec(G.exit)
G["win"] = np.where(G.date <= "2026-12-11", "A", "H"); S["win"] = np.where(S.date <= "2026-12-11", "A", "H")
fam = S.drop_duplicates("setup").set_index("setup").family
a = G[(G.kind == "sub") & (G.win == "A")]; hold = a.x - a.t
h_set, h_fam, h_all = hold.groupby(a.setup).median(), hold.groupby(a.setup.map(fam)).median(), hold.median()
hs = G.setup.map(h_set).fillna(G.setup.map(fam).map(h_fam)).fillna(h_all)
G["x"] = G.x.fillna(np.minimum(G.t + hs, 15 * 3600 + 55 * 60)); G["x"] = np.maximum(G.x, G.t + 1)
c = G[G.win == "A"].bucket.value_counts()
p = c["submitted"] / c.reindex(["submitted", "spread", "cost_filter", "liquidity_cap", "passed", "quote", "rejected"]).fillna(0).sum()

tg = {}
for f in glob.glob(CFG + "account_*.yaml"):
    if "graveyard" in f: continue
    for k, v in ((yaml.safe_load(open(f)) or {}).get("strategies") or {}).items():
        if isinstance(v, dict) and v.get("twin_group"): tg[k] = "group:" + v["twin_group"]
twin = lambda n: tg.get(n, n[:-3] if n.endswith("-FD") else n)
def rel(n):
    while True:
        k = re.sub(r"(-WB\d+|-FD)$", "", n)
        if k == n: return n
        n = k

# ---------- the replay
def prep(win):
    d = G[(G.win == win) & (G.kind != "nofix")].reset_index()
    return dict(rows=list(zip(d.date, d.t, d.symbol, d.setup, d.side, d.x, d.kind, d.account)), idx=d["index"].values, d=d)
halt0 = G[G.kind == "halt"].groupby(["account", "date"]).t.min().to_dict()
P = {w: prep(w) for w in "AH"}
TW = {s: twin(s) for s in G.setup.unique()}

def replay(win, seat=None, mode="normal"):
    """seat: setup -> account (None or missing = the real account of the row). Returns result code per sub/fixable row:
    sub kept / freed / conf (another setup held a lot) / own (only own lots) / halt.
    mode 'halt_fixed': halted rows stay halted and no other row is halt-blocked (conflict channel only)."""
    lots, out = defaultdict(list), []
    seat = seat or {}
    for date, t, sym, st, side, x, kind, acc0 in P[win]["rows"]:
        acc = seat.get(st, acc0)
        if mode == "halt_fixed":
            if kind == "halt": out.append("halt"); continue
        elif t >= halt0.get((acc, date), 1e9): out.append("halt"); continue
        k = (date, acc, sym); L = lots[k] = [l for l in lots[k] if l[0] > t]
        bad = any(l[2] != st and TW[l[2]] == TW[st] and l[1] == side for l in L) or any(l[1] != side for l in L) or len(L) >= 3
        if bad: out.append("conf" if any(l[2] != st for l in L) else "own"); continue
        L.append((x, side, st)); out.append("sub" if kind == "sub" else "freed")
    return np.array(out)

UK = ["setup", "symbol", "side", "date"]
nofix_units = {w: G[(G.win == w)].drop_duplicates(UK) for w in "AH"}
DATES = {w: sorted(S[S.win == w].date.unique()) for w in "AH"}
def score(win, res):
    """expected active seat-sessions by date; fixable-blocked unit share."""
    d = P[win]["d"][UK].assign(res=res)
    ok = d[d.res == "sub"].groupby(["date", "setup"]).size()
    fr = d[d.res == "freed"].drop_duplicates(UK).groupby(["date", "setup"]).size()      # units, not rows
    q = pd.concat([ok.rename("ok"), fr.rename("fr")], axis=1).fillna(0)
    q["act"] = np.where(q.ok > 0, 1.0, 1 - (1 - p) ** q.fr)
    n_units = len(nofix_units[win])
    got = d[d.res.isin(["sub", "freed"])].drop_duplicates(UK)[UK]
    blk = lambda kinds: len(d[d.res.isin(kinds)].drop_duplicates(UK)[UK].merge(got, how="left", indicator=True).query("_merge=='left_only'"))
    return dict(act=q.act.groupby("date").sum().reindex(DATES[win]).fillna(0).values,
                blocked=100 * blk(["conf", "halt"]) / n_units, conf=100 * blk(["conf"]) / n_units,
                units=n_units, conf_units=blk(["conf"]), halt_units=blk(["halt"]), conf_rows=int((res == "conf").sum()))

# ---------- seating search on ARENA-A only
SA, SH = S[S.win == "A"], S[S.win == "H"]
units = sorted(set(SA.setup) & set(SH.setup)); U = len(units)
end = SA.sort_values("date").groupby("setup").account.last()
accs = sorted(S.account.unique()); ai = {x: i for i, x in enumerate(accs)}
start = np.array([ai[end[s]] for s in units])
e = G[(G.win == "A") & (G.kind != "nofix") & G.setup.isin(units)]
sd = (e.date + e.symbol).astype("category").cat.codes.values; ui = e.setup.map({s: i for i, s in enumerate(units)}).values
XL, XS = np.zeros((U, sd.max() + 1), np.float32), np.zeros((U, sd.max() + 1), np.float32)
XL[ui[e.side > 0], sd[e.side > 0]] = 1; XS[ui[e.side < 0], sd[e.side < 0]] = 1
opp, same = XL @ XS.T + XS @ XL.T, XL @ XL.T + XS @ XS.T
W = (opp + same / 3).astype(float); np.fill_diagonal(W, 0)
rels = np.array([rel(s) for s in units]); K = (rels[:, None] == rels[None, :]) & ~np.eye(U, dtype=bool)
K &= start[:, None] != start[None, :]                      # pairs already together may stay together
new = SH[~SH.setup.isin(units)].drop_duplicates("setup")   # the setups new in HOLD: fixed; relatives keep away from them
F = np.zeros((U, len(accs)), bool)
for s, ac in zip(new.setup, new.account): F[rels == rel(s), ai[ac]] = True
F[np.arange(U), start] = False
B = 1000.0 * K                                              # hard penalty
def cost(z): return float((W * (z[:, None] == z[None, :])).sum() / 2)
def descend(z):
    z = z.copy(); M = W + B
    while True:
        Z = np.eye(len(accs))[z]; C = M @ Z + 1000.0 * F                       # cost of i sitting in account a
        cur = C[np.arange(U), z]
        D = C[:, z] - cur[:, None]; D = D + D.T - 2 * M                          # swap i<->j: remove the pair itself
        D[z[:, None] == z[None, :]] = 0
        i, j = np.unravel_index(D.argmin(), D.shape)
        if D[i, j] > -1e-9: return z
        z[i], z[j] = z[j], z[i]
def feasible(z): return not (K & (z[:, None] == z[None, :])).any() and not F[np.arange(U), z].any()
def shuffle(n=4000):
    z = start.copy()
    for i, j in rng.integers(0, U, (n, 2)):
        if z[i] == z[j]: continue
        z[i], z[j] = z[j], z[i]
        if (K[i] & (z == z[i])).any() or (K[j] & (z == z[j])).any() or F[i, z[i]] or F[j, z[j]]: z[i], z[j] = z[j], z[i]
    return z
rand = [shuffle() for _ in range(200)]
cands = [descend(start)] + [descend(z) for z in rand[:20]]   # 21 starts, chosen on the ARENA-A cost alone
best = min(cands, key=cost); assert feasible(best) and all(map(feasible, rand))
assert (np.bincount(best, minlength=9) == np.bincount(start, minlength=9)).all()
seat = lambda z: {s: accs[i] for s, i in zip(units, z)}

# ---------- score
def boot(diff, base, n=10000):
    i = np.random.default_rng(SEED).integers(0, len(diff), (n, len(diff)))
    return [round(float(v), 2) for v in np.percentile(100 * diff[i].sum(1) / base[i].sum(1), [2.5, 97.5])]
def compare(win, z, mode="normal", base=None):
    b = base or score(win, replay(win, mode=mode)); n = score(win, replay(win, seat(z), mode)); d = n["act"] - b["act"]
    loo = 100 * (d.sum() - d) / (b["act"].sum() - b["act"])
    return dict(gain=round(d.sum(), 2), gain_pct=round(100 * d.sum() / b["act"].sum(), 2), ci95_pct=boot(d, b["act"]),
                daily=dict(zip(DATES[win], d.round(2).tolist())), loo_pct_min=round(loo.min(), 2), loo_pct_max=round(loo.max(), 2),
                blocked_actual=round(b["blocked"], 2), blocked_new=round(n["blocked"], 2), conf_actual=round(b["conf"], 2), conf_new=round(n["conf"], 2),
                conf_units_actual=b["conf_units"], conf_units_new=n["conf_units"], halt_units_actual=b["halt_units"], halt_units_new=n["halt_units"])
resH = replay("H"); bH = score("H", resH); real = SH.groupby("date").active.sum().reindex(DATES["H"]).values
dH = P["H"]["d"]
R["validity"] = dict(real_active_hold=int(real.sum()), sim_actual_active_hold=round(bH["act"].sum(), 2),
    miss_pct=round(100 * (bH["act"].sum() / real.sum() - 1), 2), unmatched_submitted=unmatched,
    recorded_conflict_rows=int((dH.kind == "conf").sum()), of_which_sim_blocks=int(((dH.kind == "conf") & np.isin(resH, ["conf", "own"])).sum()),
    submitted_rows=int((dH.kind == "sub").sum()), submitted_rows_sim_blocks=int(((dH.kind == "sub") & (resH != "sub")).sum()))
eh = G[(G.win == "H") & (G.kind != "nofix") & G.setup.isin(units)]      # descriptive: do pair conflicts persist into HOLD?
q = (eh.date + eh.symbol).astype("category").cat.codes.values; uh = eh.setup.map({s: i for i, s in enumerate(units)}).values
HL, HS = np.zeros((U, q.max() + 1), np.float32), np.zeros((U, q.max() + 1), np.float32)
HL[uh[eh.side > 0], q[eh.side > 0]] = 1; HS[uh[eh.side < 0], q[eh.side < 0]] = 1
WH = (HL @ HS.T + HS @ HL.T + (HL @ HL.T + HS @ HS.T) / 3).astype(float); np.fill_diagonal(WH, 0)
costH = lambda z: float((WH * (z[:, None] == z[None, :])).sum() / 2)
R["pair_conflict_persistence_hold"] = dict(cost_actual=round(costH(start), 1), cost_best=round(costH(best), 1), cost_random_mean=round(float(np.mean([costH(z) for z in rand])), 1),
    pair_rank_corr=round(float(pd.Series(W[np.triu_indices(U, 1)]).corr(pd.Series(WH[np.triu_indices(U, 1)]), method="spearman")), 2))
R["setup"] = dict(reseated=U, fixed_new=len(new), seats_moved=int((best != start).sum()), arenaA_cost_actual=round(cost(start), 1),
    arenaA_cost_best=round(cost(best), 1), arenaA_cost_random_mean=round(float(np.mean([cost(z) for z in rand])), 1),
    fill_p=round(p, 3), hold_seat_sessions=len(SH), hold_units=bH["units"], related_pairs_kept_apart=int(K.sum() / 2))
R["primary_hold"] = compare("H", best, base=bH)
R["arenaA_in_sample"] = compare("A", best)
rs = [score("H", replay("H", seat(z))) for z in rand]
rg = np.array([100 * (q["act"].sum() - bH["act"].sum()) / bH["act"].sum() for q in rs])
R["random_seatings"] = dict(n=200, gain_pct_mean=round(rg.mean(), 2), p5=round(np.percentile(rg, 5), 2), p95=round(np.percentile(rg, 95), 2), max=round(rg.max(), 2),
    conf_mean=round(float(np.mean([q["conf"] for q in rs])), 2), blocked_mean=round(float(np.mean([q["blocked"] for q in rs])), 2),
    share_random_at_or_above_best=round(float((rg >= R["primary_hold"]["gain_pct"]).mean()), 3))
# [added] 1: conflict channel only (halts frozen to the rows where they really happened)
R["added_conflicts_only"] = compare("H", best, "halt_fixed")
# [added] 2: ceiling: every reseated and new setup alone in its own account, no halts = nothing is ever placement-blocked
allH = np.where(dH.kind == "sub", "sub", "freed"); top = score("H", allH)["act"]; d = top - bH["act"]
ncf = np.where(dH.kind == "halt", "halt", allH); d2 = score("H", ncf)["act"] - bH["act"]
R["added_ceiling"] = dict(gain=round(d.sum(), 2), gain_pct=round(100 * d.sum() / bH["act"].sum(), 2), ci95_pct=boot(d, bH["act"]),
    conflicts_only_gain=round(d2.sum(), 2), conflicts_only_gain_pct=round(100 * d2.sum() / bH["act"].sum(), 2))
# [added] 3: same ceiling with every freed signal certain to fill (p = 1)
p_keep, p = p, 1.0
R["added_ceiling_all_fill"] = dict(gain=round((score("H", allH)["act"] - real).sum(), 2), gain_pct=round(100 * (score("H", allH)["act"] - real).sum() / real.sum(), 2),
    conflicts_only_gain_pct=round(100 * (score("H", ncf)["act"] - real).sum() / real.sum(), 2))
p = p_keep

# ---------- crowding slope (Live, real seating, ARENA 15 sessions)
res = pd.concat([P[w]["d"][["account"] + UK + ["kind", "t"]] for w in "AH"], ignore_index=True)
lots = {k: v[["setup", "t", "x"]].values for k, v in G[G.kind == "sub"].groupby(["date", "account", "symbol"])}
oth = [any(l[0] != r.setup and l[1] <= r.t < l[2] + 60 for l in lots.get((r.date, r.account, r.symbol), ())) if r.kind == "conf" else False for r in res.itertuples()]
res["fix_conf"] = oth
R["slope_note"] = dict(conf_rows=int((res.kind == "conf").sum()), conf_rows_other_setup_held=int(res.fix_conf.sum()))
g = G.drop_duplicates(["account"] + UK)[["account"] + UK]
agg = res.assign(sub=res.kind == "sub", halt=res.kind == "halt").groupby(["account"] + UK)[["sub", "fix_conf", "halt"]].any().reset_index()
g = g.merge(agg, how="left"); g[["sub", "fix_conf", "halt"]] = g[["sub", "fix_conf", "halt"]].fillna(False).astype(bool)
g["conflict"] = g.fix_conf & ~g["sub"]; g["any_fix"] = (g.fix_conf | g.halt) & ~g["sub"]
y = g.groupby(["account", "setup", "date"])[["conflict", "any_fix"]].mean().reset_index()
y = y.merge(S.groupby(["account", "date"]).size().rename("seats").reset_index())
def slope(df, col):
    d = df[["seats", col]].astype(float).copy(); d[col] *= 100
    for _ in range(300):
        for k in (df.setup, df.date): d = d - d.groupby(k).transform("mean")
    xy, xx = d.seats * d[col], d.seats ** 2; cis = []
    for k in (df.date, df.setup):
        A, C = xy.groupby(k).sum().values, xx.groupby(k).sum().values
        i = np.random.default_rng(SEED).integers(0, len(A), (10000, len(A)))
        cis.append(np.percentile(A[i].sum(1) / C[i].sum(1), [2.5, 97.5]))
    w = max(cis, key=lambda v: v[1] - v[0])
    return dict(pts_per_10_seats=round(10 * xy.sum() / xx.sum(), 2), ci95_wider=[round(10 * float(v), 2) for v in w], seat_sessions=len(df), mean_blocked_pct=round(100 * df[col].mean(), 2))
R["slope_within_conflict"] = slope(y, "conflict")
R["slope_within_incl_halts"] = slope(y, "any_fix")              # as defined in the bar (conflict + halt)
R["slope_within_conflict_ex_gen"] = slope(y[y.account != "gen"], "conflict")    # [added] 5
R["slope_within_incl_halts_ex_gen"] = slope(y[y.account != "gen"], "any_fix")   # [added] 6
R["slope_note"].update(opposite_rows=int(((G.bucket == "opposite_side")).sum()), lot_cap_rows=int((G.bucket == "lot_cap").sum()),
    lot_cap_rows_own_lots_only=int((G.bucket == "lot_cap").sum() + (G.bucket == "opposite_side").sum() - res.fix_conf.sum()))
ac = y.groupby("account").agg(seats=("seats", "mean"), conf=("conflict", "mean")); uacc = g.groupby("account").agg(units=("conflict", "size"), conf=("conflict", "mean"), any_fix=("any_fix", "mean"))
R["between_accounts_confounded"] = dict(spearman_seats_vs_conflict=round(float(ac.corr("spearman").iloc[0, 1]), 2),
    by_account={k: dict(seats=round(ac.seats[k], 1), units=int(v.units), conflict_pct=round(100 * v.conf, 2), any_fix_pct=round(100 * v.any_fix, 2)) for k, v in uacc.iterrows()})
pr = R["primary_hold"]
chk = dict(valid=abs(R["validity"]["miss_pct"]) <= 2, size=pr["gain_pct"] >= 5, ci=pr["ci95_pct"][0] > 0, blocked=pr["blocked_new"] - pr["blocked_actual"] <= 1,
           loo=pr["loo_pct_min"] > 0, beats_random=pr["gain_pct"] > R["random_seatings"]["p95"])
R["bar"] = {k: bool(v) for k, v in chk.items()}
R["verdict"] = "PASS" if all(chk.values()) else "PROMISING" if chk["valid"] and chk["beats_random"] and pr["gain_pct"] > 0 and chk["blocked"] else "FAIL"
R["configs"] = dict(planned=2, added=6, total=8, note="planned: seating, within-setup slope; added: conflicts-only, ceiling, ceiling at 100% fill, slope incl. halts, both slopes without GEN; 21 search starts judged on ARENA-A cost only")
R["assumptions"] = ["Counterfactual on recorded Live signals, not a trading simulator; no R is computed.", "Submitted lots keep their real exit; freed lots last the ARENA-A median hold, flat by 15:55.",
    "Freed signals become active with p = ARENA-A pooled fill rate per unique symbol-side unit.", "Account halts stay at their real account and time; per-setup stop and burst latches are not re-run.",
    "Partial-exit residual lots (not counted by the live lot cap) are not visible, so the lot cap is slightly too strict.", "HOLD (12-14..12-22) is time-ordered but partly seen; only 12-22 is new."]
R["source"] = "Live (paper, run 1), counterfactual where stated. Educational only - not financial advice."
json.dump(R, open(HERE / "results.json", "w"), indent=1, default=float)
print(json.dumps(R, indent=1, default=float))

# ---------- chart
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
rr = R["random_seatings"]
rows = [("Best re-seating (learned 12-02..12-11)", pr["gain_pct"], pr["ci95_pct"]), ("Same, symbol conflicts only (halts frozen)", R["added_conflicts_only"]["gain_pct"], R["added_conflicts_only"]["ci95_pct"]),
        ("200 random seatings (mean, 5-95% range)", rr["gain_pct_mean"], [rr["p5"], rr["p95"]]), ("Ceiling: no conflict or halt ever blocks", R["added_ceiling"]["gain_pct"], R["added_ceiling"]["ci95_pct"])]
fig, ax = plt.subplots(figsize=(10, 4.6), facecolor="#fcfcfb"); ax.set_facecolor("#fcfcfb")
for i, (n, v, ci) in enumerate(rows[::-1]):
    col = "#898781" if "random" in n else "#2a78d6"
    ax.plot(ci, [i, i], color=col, lw=2, solid_capstyle="round"); ax.plot(v, i, "o", ms=9, color=col, mec="#fcfcfb", mew=1.5)
    ax.text(ci[1] + .15, i, f"{v:+.1f}%", va="center", color="#0b0b0b", fontsize=11)
ax.axvline(0, color="#c3c2b7", lw=1); ax.axvline(5, color="#0b0b0b", lw=1.2, ls="--"); ax.text(4.9, 3.38, "needed: +5%", ha="right", fontsize=10, color="#0b0b0b")
ax.set_yticks(range(4), [r[0] for r in rows[::-1]], fontsize=10.5, color="#0b0b0b"); ax.set_xlim(-4, 5.8); ax.set_ylim(-.5, 3.7); ax.grid(axis="x", color="#e1e0d9", lw=.7); ax.set_axisbelow(True)
ax.tick_params(length=0, colors="#52514e"); ax.tick_params(axis="y", colors="#0b0b0b"); [s.set_visible(False) for s in ax.spines.values()]
ax.set_xlabel("Change in active setup-days vs the actual seating, 12-14 to 12-22 (%)", color="#52514e")
fig.suptitle("Moving setups between accounts could add about 1% more active days at best", x=.02, ha="left", fontsize=14, fontweight="bold", color="#0b0b0b")
fig.text(.02, .015, f"Counterfactual on Live signals (paper, run 1), 7 sessions, {R['validity']['real_active_hold']} active setup-days. Lines: 95% range by session, except random seatings. Educational only, not financial advice.", fontsize=8.2, color="#52514e")
fig.tight_layout(rect=(0, .04, 1, .97)); fig.savefig(ROOT / "charts/t3_placement.png", dpi=150)
