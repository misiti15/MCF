"""A5 cost audit: one row per Live lot with the LR8 and TAPE add-ons (PREREG + AMENDMENTS). Columns: build/README.md.
Prints coverage, parity and exclusion counts only - no pooled margin. usage: build_table.py datadir out.parquet [--hand N]
Source: Live (Alpaca paper) vs SIP tape; target run-ons = Live + 1-min counterfactual. Educational only."""
import sys, os, json, glob, math, functools
import numpy as np, pandas as pd, yaml
HERE = os.path.dirname(os.path.abspath(__file__)); RB = os.path.abspath(HERE + "/../../../..")
sys.path.insert(0, RB)
from mcf import costs as C
D, OUT = sys.argv[1], sys.argv[2]; NHAND = int(sys.argv[sys.argv.index("--hand") + 1]) if "--hand" in sys.argv else 0
__import__("warnings").simplefilter("ignore", pd.errors.PerformanceWarning)
NY = "America/New_York"; HALF = "2026-11-27"
NAMES = {"mcf-data": "H", "mcf-data-testing": "G", "mcf-data-testing2": "A", "mcf-data-explore1": "B", "mcf-data-livelab": "C",
         "mcf-data-testingd": "D", "mcf-data-testinge": "E", "mcf-data-testingf": "F", "mcf-data-gen": "Gen", "mcf-data-graveyard": "Graveyard"}
CFGF = {"mcf-data": "default", "mcf-data-testing": "account_testing", "mcf-data-testing2": "account_testing2", "mcf-data-explore1": "account_explore1",
        "mcf-data-livelab": "account_livelab", "mcf-data-testingd": "account_testingd", "mcf-data-testinge": "account_testinge",
        "mcf-data-testingf": "account_testingf", "mcf-data-gen": "account_gen", "mcf-data-graveyard": "account_graveyard"}
cfg = {k: yaml.load(open(f"{RB}/config/{k}.yaml"), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)) for k in set(CFGF.values())}
MODEL = C.live_model(cfg["default"])
SMIN, SBPS, MMIN, MBPS = (float(MODEL[k]) for k in ("stop_min_per_share", "stop_bps", "market_exit_min_per_share", "market_exit_bps"))
stop_ps = lambda px: max(SMIN, SBPS * px / 1e4)
mkt_ps = lambda px: max(MMIN, MBPS * px / 1e4)

# ------------------------------------------------------------------ lots, clocks, LR8
t = pd.read_pickle(D + "/live.pkl").reset_index(drop=True)
for k in ("signal_time", "entry_time", "exit_time"):
    t[k] = pd.to_datetime(t[k], utc=True, format="mixed").dt.tz_convert(NY).astype(f"datetime64[ns, {NY}]")
t["account"] = t.acct.map(NAMES); t["testing"] = t.account != "Graveyard"
t["meta"] = t.meta.fillna("").astype(str)
t["multi_part"] = t.meta.str.contains("exit_parts="); t["stop_tight"] = t.meta.str.contains('"stop_tight"')
t["period"] = np.where(t.date < "2026-12-02", "pre1202", "from1202")
t["risk_ps"] = (t.entry - t.stop).abs(); t["risk_usd"] = t.risk_ps * t.shares; t["notional"] = t.entry * t.shares
t["minutes"] = (t.exit_time - t.entry_time).dt.total_seconds() / 60
rows = [C.lot_costs(r.side, r.entry, r.shares, C.parts_from_row(r), None if pd.isna(r.target) else r.target, r.date, MODEL)
        for r in t[["side", "entry", "shares", "exit", "exit_reason", "meta", "target", "date"]].itertuples(index=False)]
L = pd.DataFrame(rows)
for k in ("entry", "stop", "target", "market"):
    t[f"lr8_{k}_ps"] = L[k] / t.shares; t[f"lr8_{k}_r"] = L[k] / t.risk_usd
t["lr8_fees_usd"] = L[["sec", "taf", "cat"]].sum(axis=1); t["lr8_fees_r"] = t.lr8_fees_usd / t.risk_usd
t["lr8_exfee_usd"] = L[["entry", "stop", "target", "market"]].sum(axis=1); t["lr8_exfee_r"] = t.lr8_exfee_usd / t.risk_usd
t["parity_diff_usd"] = L.total - (t.pnl - t.pnl_adj)
KIND = {"stop": "stop", "target": "target", "flatten": "flatten", "timestop": "timestop", "spy_exit": "spy_exit"}
t["exit_kind"] = t.exit_reason.map(KIND).fillna("scaled")

# cells: clock of the exit; 11-27 exits from 12:45 -> after 15:45; next-morning exits are in "before 10:30" by clock
hm = t.exit_time.dt.hour * 60 + t.exit_time.dt.minute
t["exit_min"] = hm; t["next_day_exit"] = t.exit_time.dt.strftime("%Y-%m-%d") != t.date
lab = ["before1030", "1030_1200", "1200_1400", "1400_1545", "after1545"]
t["time_cell"] = np.select([hm < 630, hm < 720, hm < 840, hm < 945], lab[:4], lab[4])
t.loc[(t.date == HALF) & (hm >= 765) & ~t.next_day_exit, "time_cell"] = "after1545"
t["after_close"] = ~t.next_day_exit & (hm >= np.where(t.date == HALF, 780, 960))
t["size_cell"] = np.select([t.shares <= 2, t.shares <= 9, t.shares <= 49], ["1_2", "3_9", "10_49"], "50p")
t["price_cell"] = pd.cut(t.entry, [0, 10, 25, 50, 100, 1e9], labels=["<10", "10-25", "25-50", "50-100", "100+"], right=False).astype(str)

# ------------------------------------------------------------------ SIP events
ev = []
for f in sorted(glob.glob(D + "/ev/*.jsonl")): ev += [json.loads(x) for x in open(f)]
EV = {(e["acct"], e["id"]): e for e in ev}; E = [EV.get(k) for k in zip(t.acct, t.id)]
t["ev_ok"] = [e is not None and "err" not in e for e in E]
LAT = {"l0": "0", "l025": "0.25", "l1": "1", "l2": "2"}
def q(e, k, l):
    x = (e or {}).get(k) or {}
    return (x.get("q") or {}).get(l)
def near(e, k, l, s):   # price an exit order gets: long sells at the bid, short buys at the ask
    x = q(e, k, l); return np.nan if x is None else (x[1] if s > 0 else x[2])
def far(e, k, l, s):
    x = q(e, k, l); return np.nan if x is None else (x[2] if s > 0 else x[1])
def trig(e, name):
    """trigger record; trig_round without its own q shares trig's timestamp (AMENDMENTS 3)"""
    x = (e or {}).get(name)
    if x and "q" not in x: x = {**x, "q": (e.get("trig") or {}).get("q"), "trunc": (e.get("trig") or {}).get("trunc")}
    return x
def stop_case(r, x):
    if r.stop_tight or not x: return "c"
    if x["lead_s"] >= 0: return "a"
    return "c" if r.side * (r.exit - r.stop) > 0.02 * r.risk_ps else "b"

S = t.side.to_numpy(); T = list(t.itertuples(index=False))
for c, l in LAT.items():
    t[f"tape_entry_px_{c}"] = [far(e, "ent_sub", l, s) for e, s in zip(E, S)]
    t[f"tape_entry_ps_{c}"] = S * (t[f"tape_entry_px_{c}"] - t.entry)
eq = [q(e, "ent_sub", "0.25") for e in E]
g = lambda Q, i: np.array([np.nan if x is None else x[i] for x in Q], float)
t["ent_age_s"], t["ent_bid"], t["ent_ask"] = g(eq, 0), g(eq, 1), g(eq, 2)
t["ent_disp_size"] = np.where(S > 0, g(eq, 4), g(eq, 3))
t["spread_ps"] = t.ent_ask - t.ent_bid; t["spread_bps"] = t.spread_ps / ((t.ent_ask + t.ent_bid) / 2) * 1e4; t["spread_stop"] = t.spread_ps / t.risk_ps

# exit legs that use a quote: stop (three trigger rules) and flatten / timestop / spy_exit
isstop = (t.exit_kind == "stop").to_numpy(); ismkt = t.exit_kind.isin(["flatten", "timestop", "spy_exit"]).to_numpy()
case, codd, used, lead, win = [], [], [], [], []
px = {c: [] for c in LAT}; odd = []
for r, e, st, mk in zip(T, E, isstop, ismkt):
    cs = co = None; uq = None; ld = wd = np.nan; p = dict.fromkeys(LAT, np.nan); po = np.nan
    if e is not None and "err" not in e:
        if st:
            x, xo = trig(e, "trig_round"), trig(e, "trig"); cs, co = stop_case(r, x), stop_case(r, xo)
            src = {"x": x} if cs in "ab" else {"x": e.get("ex_fill")}
            p = {c: near(src, "x", l, r.side) for c, l in LAT.items()}; uq = q(src, "x", "0.25")
            po = near({"x": xo} if co in "ab" else {"x": e.get("ex_fill")}, "x", "0.25", r.side)
            if x: ld, wd = x["lead_s"], float(x["from_start_s"] < 1 and e.get("win_s", 0) > 89)
        elif mk:
            p = {c: near(e, "ex_fill", {"l025": "0"}.get(c, l), r.side) for c, l in LAT.items()}; uq = q(e, "ex_fill", "0")
    case.append(cs); codd.append(co); used.append(uq); lead.append(ld); win.append(wd); odd.append(po)
    for c in LAT: px[c].append(p[c])
t["stop_case"], t["stop_case_odd"], t["stop_lead_s"], t["stop_touch_before_window"] = case, codd, lead, win
for c in LAT: t[f"tape_exit_px_{c}"] = np.array(px[c], float)
t["tape_exit_px_odd"] = np.array(odd, float)
t["tape_exit_px_paper"] = [near(e, "ex_fill", "0", s) if st else np.nan for e, s, st in zip(E, S, isstop)]
t["ex_age_s"], t["ex_bid"], t["ex_ask"] = g(used, 0), g(used, 1), g(used, 2)
t["ex_disp_size"] = np.where(S > 0, g(used, 3), g(used, 4))
wide = lambda a, b: (b - a) / ((a + b) / 2) > 0.05
t["wide_stale"] = (wide(t.ent_bid, t.ent_ask) | (t.ent_age_s > 30) | wide(t.ex_bid, t.ex_ask) | (t.ex_age_s > 30)).astype(bool)
def any_trunc(e, st, cs):
    if not e: return False
    ks = [e.get("ent_sub")] + ([trig(e, "trig_round")] if cs in ("a", "b") else [] if e.get("best_print") else [e.get("ex_fill")])
    return any(bool((k or {}).get("trunc")) for k in ks)
t["trunc_any"] = [any_trunc(e, st, c) for e, st, c in zip(E, isstop, case)]
t["prints_cut"] = [bool((e or {}).get("cut")) for e in E]

# ------------------------------------------------------------------ bars: target counterfactual, missed stops
def load(dr):
    out = {}
    for f in sorted(glob.glob(f"{D}/{dr}/*.parquet")):
        d = os.path.basename(f)[:10]; b = pd.read_parquet(f)
        if not len(b): continue
        k = pd.to_datetime(b.t, utc=True).dt.tz_convert(NY); b["m"] = (k.dt.hour * 60 + k.dt.minute).to_numpy()
        b = b[(b.m >= 570) & (b.m < (775 if d == HALF else 960))].sort_values(["symbol", "m"])
        for s, x in b.groupby("symbol", sort=False): out[(d, s)] = tuple(x[c].to_numpy() for c in ("m", "o", "h", "l", "c"))
    return out
BARS = {**load("bars_extra"), **load("bars")}

blocks = {}
for f, y in cfg.items():
    for n, b in (y.get("strategies") or {}).items(): blocks.setdefault(n, {})[f] = b or {}
@functools.lru_cache(None)
def mgmt(acct, strat):
    """(time_stop_min, time_stop_min_r, unmodelled be/trail/spy exit) from the lot's own account block, else any account's"""
    b = blocks.get(strat, {}); b = b.get(CFGF[acct]) or next(iter(b.values()), {})
    return b.get("time_stop_min"), float(b.get("time_stop_min_r") or 0), any(b.get(k) is not None for k in ("be_at_r", "trail_r", "spy_exit_pct"))
cent = lambda x, down: (math.floor(x * 100 + 1e-6) if down else math.ceil(x * 100 - 1e-6)) / 100

tg = dict(limit=[], filled=[], how=[], cf_px=[], cf_kind=[], cf_exit_min=[], unmod=[], timestop=[], ps=[], miss=[])
ms_n, ms_px, ms_min, ms_chk, st_early = [], [], [], [], []
for r, e, st in zip(T, E, isstop):
    s = r.side; o = dict.fromkeys(tg); b = BARS.get((r.date, r.symbol))
    if r.exit_kind == "target" and not r.multi_part:
        lim = cent(r.target, s > 0); o.update(limit=lim); bp = (e or {}).get("best_print")
        ts, tsr, um = mgmt(r.acct, r.strategy); o["unmod"] = um; best_r = s * (r.exit - r.entry) / r.risk_ps
        end = 775 if r.date == HALF else 955; kind = "close"
        sm = r.signal_time.hour * 60 + r.signal_time.minute + r.signal_time.second / 60
        tm = 720 if r.strategy == "BEG-GNG-gap-and-go-long" else (sm + ts if ts and best_r < tsr else None)
        if tm is not None and tm < end: end, kind = int(math.floor(tm)) + 1, "timestop"
        o["timestop"] = kind == "timestop"
        if bp is None: o["miss"] = "no_best_print"
        elif s * (bp - lim) >= 0.01 - 1e-6: o.update(filled=True, how="print", ps=s * (r.exit - lim))
        elif b is None: o["miss"] = "no_bars"
        else:
            m, op, hi, lo, cl = b; xm = r.exit_min; i = np.flatnonzero((m > xm) & (m < end))
            best = (hi if s > 0 else -lo)[i]; worst = (lo if s > 0 else -hi)[i]
            f = np.flatnonzero(best >= s * lim + 0.01 - 1e-6); k = np.flatnonzero(worst <= s * r.stop + 1e-9)
            fi = f[0] if len(f) else 10**9; ki = k[0] if len(k) else 10**9
            if fi < ki: o.update(filled=True, how="bar", ps=s * (r.exit - lim), cf_exit_min=int(m[i[fi]]))
            else:
                if ki < 10**9:
                    p = min(r.stop, op[i[ki]]) if s > 0 else max(r.stop, op[i[ki]]); o.update(cf_kind="stop", cf_exit_min=int(m[i[ki]])); ch = stop_ps(p)
                else:
                    j = i if len(i) else np.flatnonzero(m <= xm)   # nothing left to run: close of the paper-exit minute
                    if not len(j): o["miss"] = "no_bars"
                    else:
                        p = cl[j[-1]]; o.update(cf_kind=kind if len(i) else kind + "_same_min", cf_exit_min=int(m[j[-1]])); ch = mkt_ps(p)
                if o["miss"] is None: o.update(filled=False, how="none", cf_px=p, ps=s * (r.exit - p) + ch)
    for k in tg: tg[k].append(o[k])
    # missed stop: full minutes strictly between entry and exit minute, >= 1c beyond the journal stop (AMENDMENTS 8)
    chk = not st and not r.multi_part and b is not None and not r.next_day_exit; n, p, mm = 0, np.nan, np.nan; early = False
    if chk:
        m, op, hi, lo, cl = b; em = r.entry_time.hour * 60 + r.entry_time.minute
        i = np.flatnonzero((m > em) & (m < r.exit_min) & ((lo <= r.stop - 0.01 + 1e-9) if s > 0 else (hi >= r.stop + 0.01 - 1e-9))); n = len(i)
        if n: p = min(r.stop, op[i[0]]) if s > 0 else max(r.stop, op[i[0]]); mm = int(m[i[0]])
    if st and b is not None and not r.multi_part and not r.next_day_exit:   # stop lots: touch >= 2 full minutes before the paper exit
        m, op, hi, lo, cl = b; em = r.entry_time.hour * 60 + r.entry_time.minute
        early = bool(((m > em) & (m < r.exit_min - 2) & ((lo <= r.stop - 0.01 + 1e-9) if s > 0 else (hi >= r.stop + 0.01 - 1e-9))).any())
    st_early.append(early if st and b is not None else None); ms_chk.append(chk); ms_n.append(n); ms_px.append(p); ms_min.append(mm)
for k, c in dict(limit="tgt_limit", filled="target_filled", how="target_how", cf_px="cf_px", cf_kind="cf_kind", cf_exit_min="cf_exit_min", unmod="runon_unmodelled",
                 timestop="runon_has_timestop", miss="target_missing").items():
    t[c] = pd.Series(tg[k], dtype="boolean" if k in ("filled", "unmod", "timestop") else "object" if k in ("how", "cf_kind", "miss") else "float64")
tps = np.array(tg["ps"], float); istgt = ((t.exit_kind == "target") & ~t.multi_part).to_numpy(); lim_ps = np.where(istgt, S * (t.exit - t.tgt_limit), np.nan)
t["cf_result_r"] = np.where(t.target_filled.fillna(True).astype(bool), np.nan, (S * (t.cf_px - t.entry)) / t.risk_ps)
t["stop_early_touch"] = pd.Series(st_early, dtype="boolean"); t["ms_checked"], t["ms_minutes"], t["ms_px"], t["ms_first_min"] = ms_chk, ms_n, ms_px, ms_min

# ------------------------------------------------------------------ TAPE exit add-ons, $/share, + = paper flattered
for c in LAT: t[f"tape_exit_ps_{c}"] = np.where(istgt, tps, S * (t.exit - t[f"tape_exit_px_{c}"]))
t["tape_exit_ps_atlimit"] = np.where(istgt, np.where(np.isfinite(tps), lim_ps, np.nan), t.tape_exit_ps_l025)
t["tape_exit_ps_odd"] = np.where(isstop, S * (t.exit - t.tape_exit_px_odd), t.tape_exit_ps_l025)
t["tape_exit_ps_paper"] = np.where(isstop, S * (t.exit - t.tape_exit_px_paper), t.tape_exit_ps_l025)
ms = t.ms_px.notna(); ch = t.ms_px.map(stop_ps)
t["tape_exit_ps_msstop"] = np.where(ms, S * (t.exit - t.ms_px) + ch, t.tape_exit_ps_l025)
t["ms_dr"] = np.where(ms, (S * (t.ms_px - t.exit) - ch + t[["lr8_stop_ps", "lr8_target_ps", "lr8_market_ps"]].sum(axis=1)) / t.risk_ps, np.nan)

t["excl"] = np.select([t.multi_part, ~t.ev_ok, t.tape_entry_px_l025.isna(), istgt & t.target_missing.notna().to_numpy(), t.tape_exit_ps_l025.isna()],
                      ["multi_part", "event_missing", "no_entry_quote", "target_" + t.target_missing.fillna("").astype(str), "no_exit_quote"], "")
t["usable"] = t.excl == ""
def margin(ent, ex): return ((t.lr8_exfee_usd - t.shares * (ent + ex)) / t.risk_usd).where(t.usable)
for c in LAT:
    t[f"tape_entry_r_{c}"] = t[f"tape_entry_ps_{c}"] / t.risk_ps; t[f"tape_exit_r_{c}"] = t[f"tape_exit_ps_{c}"] / t.risk_ps
    t["M" if c == "l025" else f"M_{c}"] = margin(t[f"tape_entry_ps_{c}"], t[f"tape_exit_ps_{c}"])
for v in ("atlimit", "odd", "paper", "msstop"): t[f"M_{v}"] = margin(t.tape_entry_ps_l025, t[f"tape_exit_ps_{v}"])
t["M_entry"] = (t.lr8_entry_r - t.tape_entry_r_l025).where(t.usable)
t["M_exit"] = (t.lr8_stop_r + t.lr8_target_r + t.lr8_market_r - t.tape_exit_r_l025).where(t.usable)
t["r_raw"] = S * (t.exit - t.entry) / t.risk_ps; t["r_lr8"] = t.pnl_adj / t.risk_usd; t["r_tape"] = t.r_lr8 + t.M

# same symbol, order direction and minute, summed over the testing accounts (AMENDMENTS 11)
for leg, col, sgn in (("ent", "signal_time", 1), ("ex", "exit_time", -1)):
    k = [t.symbol, t[col].dt.floor("min"), t.side * sgn]; t[f"{leg}_agg_shares"] = t.shares.where(t.testing, 0).groupby(k).transform("sum")
    t[f"{leg}_agg_shares"] = np.maximum(t[f"{leg}_agg_shares"], t.shares)
t = t.rename(columns={"strategy": "setup"}).drop(columns=["success", "broker_order_id", "run_id"])
t.to_parquet(OUT, index=False)

# ------------------------------------------------------------------ prints: counts only
pr = lambda *a: print(*a, flush=True)
pr("lots", len(t), "testing", int(t.testing.sum()), "event rows", len(ev), "duplicate keys", len(ev) - len(EV), "sessions", t.date.nunique())
pr("event errors:", [e["err"] for e in ev if "err" in e][:5], sum("err" in e for e in ev))
b = t.parity_diff_usd.abs() > 0.01
pr(f"parity: lot_costs vs pnl-pnl_adj, misses > $0.01: {int(b.sum())}, max |diff| ${t.parity_diff_usd.abs().max():.6f}")
if b.any(): pr(t.loc[b, ["account", "id", "setup", "date", "exit_reason", "parity_diff_usd"]].head(10).to_string())
pr("\nexclusions by account"); pr(pd.crosstab(t.account, t.excl.replace("", "usable"), margins=True).to_string())
pr("\nexit kind x exclusion"); pr(pd.crosstab(t.exit_kind, t.excl.replace("", "usable")).to_string())
u = t[t.testing & t.usable]
pr("\nusable testing lots by cell"); [pr(c, u[c].value_counts().sort_index().to_dict()) for c in ("account", "size_cell", "time_cell", "period", "price_cell")]
st = t[(t.exit_kind == "stop") & t.testing]; pr("\nstop cases (testing)", st.stop_case.value_counts(dropna=False).to_dict(), "odd rule", st.stop_case_odd.value_counts(dropna=False).to_dict(), "stop_tight", int(t.stop_tight.sum()))
pr("stops touched before the 90 s window (testing / all):", int(st.stop_touch_before_window.sum()), int(t.stop_touch_before_window.sum()), f"share of stops {st.stop_touch_before_window.sum()/len(st):.4f}")
pr("stop lots with a >= 1c bar touch more than 2 full minutes before the paper stop fill (testing, of checked):", int(st.stop_early_touch.sum()), int(st.stop_early_touch.notna().sum()))
tt = t[(t.exit_kind == "target") & t.testing]
pr("targets (testing)", len(tt), "how", tt.target_how.value_counts(dropna=False).to_dict(), "run-on end", tt.cf_kind.value_counts().to_dict(), "run-ons under be/trail/spy rules (not modelled)", int((tt.runon_unmodelled.fillna(False).astype(bool) & (tt.target_how == "none")).sum()))
pr("run-on lots of setups without a config block (time stop unknown, none assumed)", int(((tt.target_how == "none") & ~tt.setup.isin(list(blocks))).sum()))
pr("missed-stop check: checked", t[t.testing].groupby("exit_kind").ms_checked.agg(["sum", "size"]).to_dict("index"), "touched", t[t.testing & t.ms_px.notna()].groupby("exit_kind").size().to_dict())
pr("wide/stale (usable testing)", int(u.wide_stale.sum()), "truncated quote page", int(u.trunc_any.sum()), "print pages cut", int(u.prints_cut.sum()), "next-morning exits", int(t.next_day_exit.sum()), "after-close exits", int(t.after_close.sum()))
pr("missing per-lot M in variants (usable, testing)", {c: int(u[c].isna().sum()) for c in u if c == "M" or c.startswith("M_")})

if NHAND:
    KEY = dict(zip(zip(t.acct, t.id), range(len(t))))
    for kd in ("stop", "target", "flatten", "timestop", "spy_exit"):
        x = t[(t.exit_kind == kd) & t.usable]; x = pd.concat([x[x.target_how == "none"].sample(4, random_state=1), x.sample(NHAND - 4, random_state=1)]) if kd == "target" else x.sample(NHAND, random_state=1)
        pr(f"\n=== {kd}")
        for r in x.itertuples():
            e = EV[(r.acct, r.id)]; f3 = lambda z: None if not z else [z.get("px"), round(z["lead_s"], 2), (z.get("q") or {}).get("0.25")]
            pr(f"{r.account}/{r.id} {r.symbol} {'L' if r.side>0 else 'S'} {r.shares}sh {r.exit_time:%m-%d %H:%M:%S} entry {r.entry} stop {r.stop:.3f} tgt {r.target if pd.notna(r.target) else None} exit {r.exit} | ent_sub.25 {q(e,'ent_sub','0.25')[1:3]} -> {r.tape_entry_ps_l025:+.4f} | "
               + (f"case {r.stop_case} round {f3(e.get('trig_round'))} trig {f3(e.get('trig'))} fill0/.25 {q(e,'ex_fill','0')[1:3]}/{q(e,'ex_fill','0.25')[1:3]}" if kd == "stop" else
                  f"lim {r.tgt_limit} best {e.get('best_print')} {r.target_how} cf {r.cf_kind} {r.cf_px} @{r.cf_exit_min}" if kd == "target" else f"fill0 {q(e,'ex_fill','0')[1:3]}")
               + f" -> exit {r.tape_exit_ps_l025:+.4f} | LR8 e/s/t/m {r.lr8_entry_ps:.4f}/{r.lr8_stop_ps:.4f}/{r.lr8_target_ps:.4f}/{r.lr8_market_ps:.4f} | risk {r.risk_ps:.4f}")
