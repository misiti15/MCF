"""A9 T3 score: yardstick R of blocked signals per gate, by PREREG.md + AMENDMENTS.md (rule numbers in comments).
Source label: Yardstick (offline estimate, after costs), never Live. Educational only - not financial advice.
Run: PYTHONPATH=/home/user/MCF python score.py   -> results.json, table.csv, families.csv, ../charts/gates_r.png"""
import ast, json, re
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats

H = Path(__file__).resolve().parent; A = H.parent; REPO = A.parents[2]
GATES = ["SPREAD", "SPREAD-STOP", "COST", "DAILY-STOP", "BURST", "HELD"]
HALF = "2026-12-24"; PARTIAL = {"2026-12-02", "2026-12-15"}
CAL = json.load(open(A / "t2_yardstick/calib.json"))
# rule 13: leveraged / inverse ETF -> underlying: the repo's map, plus same-underlying products it leaves out (more grouping = stricter)
src = (REPO / "research/bdi/1202/patterns.py").read_text()
LEV = {k: v[0] for k, v in ast.literal_eval(re.search(r"^LEV = (\{.*?\})\n", src, re.S | re.M).group(1)).items()}
LEV |= {"MSTX": "MSTR", "MSTZ": "MSTR", "METU": "META", "GGLL": "GOOGL", "AMDL": "AMD", "MSFU": "MSFT", "GDXU": "GDX", "GDXD": "GDX",
        "SPDN": "SPY", "RWM": "IWM", "TWM": "IWM", "TSLZ": "TSLA", "NVDS": "NVDA", "SOXQ": "SOXX"}
CONFIGS = []

o = pd.read_csv(A / "build/opps.csv.gz", low_memory=False)
y = pd.read_csv(A / "t2_yardstick/yard.csv.gz"); yf = pd.read_csv(A / "t2_yardstick/yard_first.csv.gz")
m = pd.read_csv(A / "t4_mask/mask.csv.gz")
o = o[~o.date.isin(PARTIAL)].copy()
o["grp"] = o.symbol.map(LEV).fillna(o.symbol)
o["ts"] = pd.to_datetime(o.ts_et, utc=True, format="mixed").dt.tz_convert("America/New_York")
stopped = set(map(tuple, o[(o.gate == "DAILY-STOP") | o.gates_after_fill.fillna("").str.contains("DAILY-STOP")][["arena", "date", "setup"]].values))
o["stopped"] = [k in stopped for k in zip(o.arena, o.date, o.setup)]
D = o.merge(y[["opp_id", "status", "r_yard", "r_gross", "spread_src"]], on="opp_id", how="left", validate="1:1")
D = D.merge(m[m.kind == "blocked"][["opp_id", "masked", "unknown"]], on="opp_id", how="left", validate="1:1")
TK = D[(D.gate == "TAKEN") & (D.status == "ok")]
BL = D[D.gate.isin(GATES)]
assert BL.masked.notna().all() and D.date.nunique() == 15
# rule 17: blocked-then-filled opportunities at their first blocked price
DF = o[o.delayed].drop(columns="gate").rename(columns={"first_gate": "gate"}).merge(yf[["opp_id", "status", "r_yard", "spread_src"]], on="opp_id")
DF = DF.merge(m[m.kind == "delayed_first"][["opp_id", "masked", "unknown"]], on="opp_id", validate="1:1")


def signflip(x):
    """Exact two-sided session sign-flip p."""
    s = np.zeros(1)
    for v in np.abs(x): s = np.concatenate([s + v, s - v])
    return float((np.abs(s) >= abs(np.sum(x)) - 1e-12).mean())


def symday(d, col="r"):
    return d.groupby(["date", "grp"])[col].mean()


def test(d, name, col="r"):
    """Rules 13-14: one value per symbol-day, mean of session means (sessions with 5+ symbol-days)."""
    CONFIGS.append(name)
    sd = symday(d, col); n = sd.groupby("date").size(); s = sd.groupby("date").mean()[n >= 5]
    k = len(s); out = dict(opps=len(d), symbol_days=len(sd), sessions=k)
    if k < 3: return out | dict(mean=None)
    se = s.std(ddof=1) / k**.5; t = s.mean() / se; pt = 2 * stats.t.sf(abs(t), k - 1); pf = signflip(s.values)
    so = s.sort_values(ascending=False); tot = s.sum(); q = stats.t.ppf
    share = float(so.iloc[0] / tot) if tot > 0 else None
    wshare = float(so.iloc[-1] / tot) if tot < 0 else None
    r = dict(mean=s.mean(), se=se, day_t=t, p_t=pt, p_flip=pf, p=max(pt, pf), ci_lo=s.mean() - q(.975, k - 1) * se,
             ci_hi=s.mean() + q(.975, k - 1) * se, pooled_symday_mean=sd.mean(), opp_mean=d[col].mean(), wo_best_day=so.iloc[1:].mean(),
             wo_top2_days=so.iloc[2:].mean(), wo_worst_day=so.iloc[:-1].mean(), best_day=so.index[0], worst_day=so.index[-1],
             best_day_share=share, worst_day_share=wshare, days_positive=float((s > 0).mean()), win_rate=float((d[col] > 0).mean()),
             mde_05=(q(.975, k - 1) + q(.8, k - 1)) * se, mde_holm=(q(1 - .05 / 12, k - 1) + q(.8, k - 1)) * se)
    return out | {a: (round(float(b), 4) if isinstance(b, (float, np.floating)) else b) for a, b in r.items()}


def mean_(d, name):  # hurdle means use the same session-mean statistic
    x = test(d, name); return x | {"ok": x.get("mean") is not None and x["mean"] > 0}


def holm(ps):
    """Six gates always; a gate below the floor enters with p = 1 (stricter for the rest than its noisy p)."""
    out, run = {}, 0.
    for i, (g, p) in enumerate(sorted(ps.items(), key=lambda kv: kv[1])):
        run = max(run, min(1., (len(ps) - i) * p)); out[g] = round(run, 4)
    return out


def score(scope):
    ar = scope == "arena"; T = TK[TK.arena == ar].assign(r=lambda d: d.r_yard); R = {"taken_reference_yardstick": test(T, f"{scope} taken")}
    cal = CAL[scope]; sub = cal["bias_to_subtract_for_COSTLY"]; pooled = sub["pooled (every gate)"]
    near = {k.split(" (")[0]: v["bias"] for k, v in cal["near_gate"].items()}
    lt = T.assign(r=T.live_r_ref); R["taken_reference_live"] = test(lt[lt.r.notna()], f"{scope} taken live")
    taken_keys = T.groupby(["date", "grp", "side"]).setup.agg(set).to_dict(); G = {}
    gates = [g for g in GATES if ((BL.arena == ar) & (BL.gate == g)).any()]  # the Graveyard has no COST block
    for g in gates:
        a0 = BL[(BL.arena == ar) & (BL.gate == g)]; b = max(0., sub.get(g, pooled)); n = lambda s: f"{scope} {g} {s}"
        ok = a0[a0.status == "ok"].assign(raw=lambda d: d.r_yard, r=lambda d: d.r_yard - b)
        u = ok[ok.masked == 0]; w = u[u.date != HALF]
        e = dict(bias_subtracted=b, blocked=len(a0), scored=len(ok), refused=a0[a0.status != "ok"].status.value_counts().to_dict(), masked_share=round(a0.masked.mean(), 4))
        e["all_raw"], e["all"] = test(ok, n("all raw"), "raw"), test(ok, n("all"))
        e["unmasked_raw"], e["unmasked"] = test(u, n("unmasked raw"), "raw"), test(u, n("unmasked"))
        e["unmasked_no1224"], e["unmasked_raw_no1224"] = test(w, n("unmasked no 12-24")), test(w, n("unmasked raw no 12-24"), "raw")
        # rule 11: raise blocked R by |bias| where the yardstick is below Live; quote-less rows also +0.018 (their fallback spread is too wide)
        add = max(0., -min(pooled, near.get(g, 0.)))
        u2 = u.assign(r=u.raw + add + np.where(u.spread_src == "own", 0, .018)); e["earns_added_back"] = add
        e["unmasked_added_back"] = test(u2, n("unmasked added back"))
        h = {}
        top = u.groupby("setup").r.sum().idxmax() if len(u) else None; h["wo_top_setup"] = mean_(u[u.setup != top], n("wo top setup")) | {"setup": top}   # 16
        sd = symday(u); best5 = set(sd.nlargest(5).index)
        h["wo_top5_symbol_days"] = mean_(u[np.array([k not in best5 for k in zip(u.date, u.grp)], bool)], n("wo top5"))
        other = np.array([bool(taken_keys.get(k, set()) - {s}) for k, s in zip(zip(u.date, u.grp, u.side), u.setup)], bool)
        h["wo_already_taken"] = mean_(u[~other], n("wo already taken")) | {"removed_share": round(float(other.mean()), 3)}
        h["known_only"] = mean_(u[u.unknown == 0], n("known only")); h["known_only"]["ok"] &= h["known_only"]["symbol_days"] >= 100               # 22
        sp = a0[(a0.status == "stop_passed") & (a0.masked == 0)].assign(r=-1.); h["stop_passed_at_-1R"] = mean_(pd.concat([u, sp]), n("stop passed")) # 7
        df = DF[(DF.arena == ar) & (DF.gate == g) & (DF.masked == 0) & (DF.status == "ok")]
        h["with_blocked_then_filled"] = mean_(pd.concat([u, df.assign(r=df.r_yard - b)]), n("with delayed")) | {"added": len(df)}                  # 17
        e["hurdles"] = h
        e["by_side"] = {k: test(u[u.side == v].assign(r=lambda d: d.raw), n(k), "r") for k, v in (("long", 1), ("short", -1))}
        # information only, decides nothing: how much is price move and how much is cost; and is a negative mean carried by one setup or a few names
        w5 = set(symday(u, "raw").nsmallest(5).index); low = u.groupby("setup").raw.sum().idxmin()
        e["info"] = {"before_costs": test(u, n("info gross"), "r_gross"), "wo_worst_setup": test(u[u.setup != low], n("info wo worst setup"), "raw") | {"setup": low},
                     "wo_worst5_symbol_days": test(u[np.array([k not in w5 for k in zip(u.date, u.grp)], bool)], n("info wo worst5"), "raw")}
        if g == "DAILY-STOP":
            e["versions_raw"] = {k: test(u[u.gate_sub == k], n(k), "raw") for k in ("daily_stop_open", "daily_stop_closed")}
            e["rule19"] = rule19(u, T, scope)
        else: e["paired"] = {"all_days": paired(u, T, n("paired")), "wo_stopped_setup_days": paired(u[~u.stopped], T[~T.stopped], n("paired wo stopped"))}
        x = e["unmasked"]; e["scoreable"] = bool(x["sessions"] >= 10 and x["symbol_days"] >= 100); G[g] = e
    P = lambda k: holm({g: (G[g][k]["p"] if G[g]["scoreable"] else 1.) for g in gates})
    hp = {k: P(k) for k in ("unmasked", "unmasked_no1224", "unmasked_raw", "unmasked_added_back")}
    for g in gates:
        e = G[g]; e["holm"] = {k: v[g] for k, v in hp.items()}
        if not e["scoreable"]: e["verdict"] = "NOT SCOREABLE"; continue
        c = {}
        for k in ("unmasked", "unmasked_no1224"):
            x = e[k]; c |= {k + ":mean>0": x["mean"] > 0, k + ":pooled>0": x["pooled_symday_mean"] > 0, k + ":wo_best>0": x["wo_best_day"] > 0,
                            k + ":best_share<50%": x["best_day_share"] is not None and x["best_day_share"] < .5}
        c |= {k: bool(v["ok"]) for k, v in e["hurdles"].items()}
        if g == "DAILY-STOP": c["rule19>=0"] = e["rule19"]["mean"] >= 0
        pc = {"holm": e["holm"]["unmasked"] < .05, "holm_no1224": e["holm"]["unmasked_no1224"] < .05}
        r = {}
        for k in ("unmasked_raw", "unmasked_added_back"):
            x = e[k]; r |= {k + ":mean<0": x["mean"] < 0, k + ":pooled<0": x["pooled_symday_mean"] < 0, k + ":holm": e["holm"][k] < .05, k + ":wo_worst<0": x["wo_worst_day"] < 0}
        e["costly_checks"], e["earns_checks"] = c | pc, r
        e["verdict"] = "COSTLY" if all((c | pc).values()) else "EARNS ITS KEEP" if all(r.values()) else "NOT SHOWN"
        e["promising"] = all(c.values()) and e["unmasked"]["p"] < .05 and e["unmasked_no1224"]["p"] < .05 and not all(pc.values())
        e["could_not_tell"] = e["verdict"] == "NOT SHOWN" and e["unmasked"]["mde_holm"] > .10
    R["gates"] = G; return R


def paired(u, T, name):
    """Rules 12, 21: blocked minus the setup's own taken rows that day within 60 min, yardstick R both sides."""
    j = u[["opp_id", "date", "grp", "setup", "ts", "raw"]].merge(T[["date", "setup", "ts", "r_yard"]], on=["date", "setup"], suffixes=("", "_t"))
    j = j[(j.ts - j.ts_t).abs() <= pd.Timedelta("60min")]; j["raw"] = j["raw"].astype(float); g = j.groupby(["opp_id", "date", "grp"]).agg(raw=("raw", "first"), t=("r_yard", "mean")).reset_index()
    return test(g.assign(r=g.raw - g.t), name) | {"pairs": len(j)}


def rule19(u, T, scope):
    """Blocked minus trades taken by setups not stopped that day: same date, side, clock hour, other symbols, 5+ of them."""
    T = T[~T.stopped]; c = {k: (v.grp.values, v.r_yard.values) for k, v in T.groupby([T.date, T.side, T.ts.dt.hour])}; b = []
    for d, s, h, g in zip(u.date, u.side, u.ts.dt.hour, u.grp):
        gg, rr = c.get((d, s, h), (np.array([]), np.array([]))); rr = rr[gg != g]; b.append(rr.mean() if len(rr) >= 5 else np.nan)
    v = u.assign(bench=b); n = len(v); v = v[v.bench.notna()]
    return test(v.assign(r=v.raw - v.bench), f"{scope} DAILY-STOP rule19") | {"matched_share": round(len(v) / n, 3), "benchmark_mean": round(float(v.bench.mean()), 4)}


res = {"label": "Yardstick R after costs, basis |ref - stop|, 15 sessions 2026-12-03..12-24 without 12-15. Educational only - not financial advice",
       "arena": score("arena"), "graveyard": score("graveyard")}
g = res["arena"]["gates"]; v = {k: e["verdict"] for k, e in g.items()}
res["study_verdict"] = "INFRA" if not CAL["usable"] else "PASS" if "COSTLY" in v.values() else "PROMISING" if any(e.get("promising") for e in g.values()) else "FAIL"
for e in res["graveyard"]["gates"].values(): e["verdict"] = "beside only: " + e["verdict"]
# families: description only
F = BL[BL.arena & (BL.masked == 0) & (BL.status == "ok")].groupby(["gate", "family"]).agg(opps=("r_yard", "size"), days=("date", "nunique"), mean_r=("r_yard", "mean")).reset_index()
F = F[(F.opps >= 20) & (F.days >= 5)].round(4); F.to_csv(H / "families.csv", index=False)
res["configs"] = {"tests_run": len(CONFIGS), "family_rows_described": len(F), "names": CONFIGS}
json.dump(res, open(H / "results.json", "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
rows = []
for sc in ("arena", "graveyard"):
    for g_, e in res[sc]["gates"].items():
        for ver in ("unmasked", "unmasked_raw", "unmasked_no1224", "all", "all_raw"):
            x = e[ver]; rows.append(dict(scope=sc, gate=g_, version=ver, verdict=e["verdict"] if ver == "unmasked" else "", holm_p=e["holm"].get(ver), bias_subtracted=0 if "raw" in ver else e["bias_subtracted"], **x))
pd.DataFrame(rows).to_csv(H / "table.csv", index=False)

# chart
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
A_ = res["arena"]; names = {"SPREAD": "Bid-ask gap too wide", "SPREAD-STOP": "Gap too big next to the stop", "COST": "Costs too high for the stop",
                            "DAILY-STOP": "Setup hit its daily loss stop", "BURST": "Too many signals at once", "HELD": "Already holding the name"}
word = {"EARNS ITS KEEP": "rule earns its keep", "COSTLY": "rule looks costly", "NOT SCOREABLE": "too few days to judge"}
plt.rcParams["font.family"] = "DejaVu Sans"; fig, ax = plt.subplots(figsize=(11, 6.2), dpi=150); fig.subplots_adjust(left=.27, right=.70, top=.83, bottom=.15)
L = [("Signals we took", A_["taken_reference_yardstick"], None)] + [(names[k], A_["gates"][k]["unmasked_raw"], A_["gates"][k]) for k in GATES]
x0, x1 = -.6, .6
for i, (nm, x, e) in enumerate(L):
    yy = -i - (.35 if i else 0); col = "#666666" if e is None else "#257de0"; dim = e is not None and not e["scoreable"]
    lo, hi = max(x["ci_lo"], x0), min(x["ci_hi"], x1); ax.plot([lo, hi], [yy, yy], color=col, lw=2.2, alpha=.4 if dim else 1, solid_capstyle="round")
    ax.plot(np.clip(x["mean"], x0, x1), yy, "o", ms=10, color=col, mfc="white" if dim else col, mec=col if dim else "white", mew=1.6)
    if x["ci_hi"] > x1: ax.plot(x1, yy, ">", color=col, ms=6, alpha=.5)
    if x["ci_lo"] < x0: ax.plot(x0, yy, "<", color=col, ms=6, alpha=.5)
    ax.text(x0 - .03, yy + .13, nm, ha="right", va="center", fontsize=11, color="#191919"); ax.text(x0 - .03, yy - .2, f"{x['opps']:,} signals, {x['sessions']} days", ha="right", va="center", fontsize=8.5, color="#666666")
    tail = "for reference" if e is None else word.get(e["verdict"], "could not tell")
    ax.text(x1 + .04, yy + .13, f"{x['mean']:+.2f}R", va="center", fontsize=11, color="#191919", weight="bold"); ax.text(x1 + .04, yy - .2, tail, va="center", fontsize=9, color="#666666")
ax.axvline(0, color="#191919", lw=1); ax.axvline(L[0][1]["mean"], color="#9c9c9c", lw=1, ls=(0, (4, 3)), zorder=0)
ax.set_xlim(x0, x1); ax.set_ylim(-len(L) - .1, .6); ax.set_yticks([]); ax.grid(axis="x", color="#e6e6e6", lw=.7); ax.set_axisbelow(True)
for s in ("left", "right", "top"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#cccccc"); ax.tick_params(axis="x", colors="#666666", length=0); ax.set_xlabel("Average result per signal after costs, in R (1R = the amount risked)", fontsize=9.5, color="#666666")
fig.text(.03, .94, "What the signals we blocked would have made", fontsize=15, weight="bold", color="#191919")
fig.text(.03, .895, "Only signals no later rule was known to stop. Dot = average, line = 95% range across days, dashed = signals we took.", fontsize=9.5, color="#666666")
fig.text(.03, .03, "Yardstick estimate, not live trades. Testing accounts, 15 sessions, 3 to 24 December 2026 (without the 15th). Hollow dot = too few days for a verdict. Educational only, not financial advice.", fontsize=8, color="#666666")
fig.savefig(A / "charts/gates_r.png"); print(res["study_verdict"], len(CONFIGS), "tests")
