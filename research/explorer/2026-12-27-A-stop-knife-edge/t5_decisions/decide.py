"""A16 T5: would any threshold move decided 12-04..12-24 have crossed its line with the knife days at their ends?
Report only. Educational only - not financial advice.   PYTHONPATH=/home/user/MCF python3 decide.py"""
import itertools, json, re
from pathlib import Path
import numpy as np, pandas as pd
from mcf.report import footrace as FR
HERE = Path(__file__).resolve().parent; F = HERE.parent
SEAT = F.parent / "2026-12-24-A-seat-use/data"; ROOT = Path("/home/user/MCF")
CORE = ["R0", "S1-", "S1+", "S2-", "S2+", "S3-", "S3+"]
NDRAW, CAP = 5000, 200_000

T = pd.read_csv(SEAT / "trades.csv.gz")
V = pd.read_csv(F / "t2_sim/days.csv.gz"); V = V[V.version.isin(CORE)]
N = pd.read_csv(F / "t2_sim/days_nounknown.csv.gz"); N = N[N.version.isin(CORE)]
key = ["account", "date", "setup"]

def vers_table(d, less=0.0):
    """(setup, date) -> list of (n, total R) per covered core version, only days with a changed list."""
    d = d.assign(total_r=d.total_r - less * d.n_added)
    out = {}
    for (a, dt, s), g in d.groupby(key):
        if not g.changed.any(): continue
        c = g[g.covered == 1]
        out[(s, dt)] = dict(account=a, live=(int(g.live_n.iloc[0]), float(g.live_total_r.iloc[0])), ncore_unc=int((g.covered == 0).sum()),
                            v=[(int(n), float(r)) for n, r in zip(c.n_trades, c.total_r)])
    return out
nk = N[key].drop_duplicates(); VN = pd.concat([V.merge(nk, how="left", on=key, indicator=True).query("_merge=='left_only'").drop(columns="_merge"), N])
def stress_table(d):
    """[added] uncovered versions get -1R or +1R for every added trade without an offline R (a stress, not an estimate)."""
    x = []
    for w in (-1.0, 1.0):
        y = d.copy(); u = y.covered == 0
        y.loc[u, "total_r"] = y.live_r[u] + y.offline_r[u].fillna(0) + w * y.n_added_no_yard[u]; y["covered"] = 1; x.append(y)
    return vers_table(pd.concat(x))
KN = {"stress": stress_table(V), "main": vers_table(V), "nounknown": vers_table(VN), "yard-0.05": vers_table(V, 0.05)}

def stats(n, s):
    """n, s: [K versions, D days in date order] -> figures per row (same definitions as mcf.report.footrace.setup_stats)."""
    n, s = np.atleast_2d(n).astype(float), np.atleast_2d(s).astype(float)
    on = n > 0; tot, cnt = s.sum(1), n.sum(1)
    ds = np.where(on, s, -np.inf); b = ds.argmax(1); r = np.arange(len(n))
    c = np.cumsum(on[:, ::-1], 1)[:, ::-1]
    l10 = np.where(on & (c <= 10), s, 0).sum(1); m5 = on & (c <= 5)
    dm = np.where(on, s / np.where(on, n, 1), 0); k = on.sum(1); mu = dm.sum(1) / k
    sd = np.sqrt((np.where(on, dm - mu[:, None], 0) ** 2).sum(1) / np.maximum(k - 1, 1))
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where((k > 2) & (sd > 0), mu / (sd / np.sqrt(k)), 0)
        wo = np.where(cnt - n[r, b] > 0, (tot - s[r, b]) / (cnt - n[r, b]), 0)
        share = np.where(tot > 0, s[r, b] / tot, np.nan)
        l5 = np.where(m5, s, 0).sum(1) / np.where(m5, n, 0).sum(1)
    return dict(n=cnt, days=k, total=tot, avg=tot / cnt, wo=wo, t=t, last10=l10, last5=l5, shrunk=tot / (cnt + 20), share=share,
                big_n=(on & (s >= 10)).sum(1), big_sum=np.where(on & (s >= 10), s, 0).sum(1))

def flag(rule, x):
    if rule == "FOOTRACE-EXIT": return (x["n"] >= 30) & (x["avg"] <= 0) & (x["wo"] <= 0) & (x["t"] <= -1.5)
    if rule == "RETIRE-R3":
        comp = (x["n"] / x["days"] >= 15) & (x["big_n"] >= 3) & (x["big_sum"] >= 40)
        return (x["days"] >= 20) & (x["n"] >= 150) & (x["wo"] <= -0.10) & (x["last10"] <= 0) & ~comp
    if rule == "GYH-FLOOR": return (x["n"] >= 40) & (x["shrunk"] <= -0.10) & (x["wo"] < 0) & (x["last5"] < 0)
    if rule == "GEN-GRADUATE": return (x["n"] >= 20) & (x["total"] > 0) & (x["wo"] > 0)
    if rule == "PARENT-NOT-LOSING": return x["avg"] > 0
    if rule == "NO-LINE": return np.ones(len(x["n"]), bool)
MARG = {"FOOTRACE-EXIT": ["n", "avg", "wo", "t"], "RETIRE-R3": ["days", "n", "wo", "last10"], "GYH-FLOOR": ["n", "shrunk", "wo", "last5"],
        "GEN-GRADUATE": ["n", "total", "wo"], "PARENT-NOT-LOSING": ["avg"], "NO-LINE": ["avg", "wo", "t"]}

BASE = {s: g.groupby(["date", "account"]).r.agg(["size", "sum"]).reset_index() for s, g in T.groupby("setup")}
def evaluate(setup, cutoff, rule, accounts=None, kn="main", full=True):
    g = BASE[setup]; g = g[g.date <= cutoff]
    if accounts: g = g[g.account.isin(accounts)]
    d = g.groupby("date")[["size", "sum"]].sum().sort_index(); dates = list(d.index)
    n0, s0 = d["size"].to_numpy(float), d["sum"].to_numpy(float)
    K = [(dates.index(dt), k) for (s, dt), k in KN[kn].items() if s == setup and dt <= cutoff and dt in d.index and (not accounts or k["account"] in accounts)]
    def rows(choice):   # choice: [K, len(K)] of (n, r) deltas already looked up
        n, s = np.repeat(n0[None], len(choice[0]), 0), np.repeat(s0[None], len(choice[0]), 0)
        for (i, _), (dn, dr) in zip(K, choice[1]): n[:, i] += dn; s[:, i] += dr
        return stats(n, s)
    live = stats(n0, s0); fl = bool(flag(rule, live)[0])
    out = dict(setup=setup, cutoff=cutoff, rule=rule, live={k: round(float(v[0]), 4) for k, v in live.items()}, live_meets=fl, knife_days=len(K),
               knife_no_r=sum(k["ncore_unc"] > 0 for _, k in K), changed=[])
    if not K: return out
    dl = [np.array([(a - k["live"][0], b - k["live"][1]) for a, b in (k["v"] or [k["live"]])]) for _, k in K]
    ends = {}
    for nm, f in (("low", np.argmin), ("high", np.argmax)):
        ch = [x[f(x[:, 1])][None] for x in dl]; r = rows((np.zeros(1), [(c[:, 0], c[:, 1]) for c in ch])); ends[nm] = r
        out[nm] = {k: round(float(v[0]), 4) for k, v in r.items()}; out[nm + "_meets"] = bool(flag(rule, r)[0])
    rng = np.random.default_rng(16); ch = [x[rng.integers(0, len(x), NDRAW)] for x in dl]
    r = rows((np.zeros(NDRAW), [(c[:, 0], c[:, 1]) for c in ch])); fd = flag(rule, r)
    out["draw_p5_p95"] = {m: [round(float(np.quantile(r[m], q, method="inverted_cdf")), 4) for q in (.05, .95)] for m in MARG[rule]}
    out["draw_share_other_answer"] = round(float((fd != fl).mean()), 4)
    # [added] every combination of distinct covered day outcomes, when there are few enough
    u = [np.unique(np.vstack([x.round(9), [[0, 0]]]), axis=0) for x in dl]; size = int(np.prod([len(x) for x in u], dtype=float))
    if full and size <= CAP:
        ix = np.stack([a.ravel() for a in np.meshgrid(*[np.arange(len(x)) for x in u], indexing="ij")], 1)
        r = rows((np.zeros(len(ix)), [(x[ix[:, j], 0], x[ix[:, j], 1]) for j, x in enumerate(u)])); fa = flag(rule, r)
        out["any_combo"] = dict(n=size, other_answer=bool((fa != fl).any()), range={m: [round(float(r[m].min()), 4), round(float(r[m].max()), 4)] for m in MARG[rule]})
    else: out["any_combo"] = dict(n=size, other_answer=None if not (fd != fl).any() else True)
    out["crosses_ends"] = bool(out["low_meets"] != fl or out["high_meets"] != fl)
    return out

def parse(txt):
    g = lambda p: (lambda m: float(m.group(1).replace(",", "")) if m else None)(re.search(p, txt))
    return dict(n=g(r"([\d,]+) tr\b"), total=g(r"([+-][\d.]+)R, avg"), avg=g(r"avg ([+-][\d.]+)"), wo=g(r"w/o best day ([+-][\d.]+)"),
                t=g(r"day t ([+-][\d.]+)"), last10=g(r"last-10 ([+-][\d.]+)"), last5=g(r"last-5 ([+-][\d.]+)"), shrunk=g(r"shrunk ([+-][\d.]+)"))

def repro(led, lv):
    tol = dict(n=0, total=.051, avg=.00051, wo=.00051, t=.0051, last10=.051, last5=.00051, shrunk=.00051); off = {}
    for k, v in led.items():
        if v is not None and abs(lv[k] - v) > tol[k] + 1e-9 and not (k == "avg" and abs(round(lv[k], 2) - v) < 1e-9): off[k] = [v, round(lv[k], 4)]
    return off

L = {d["id"]: d for d in map(json.loads, open(ROOT / "research/ledger.jsonl"))}
D = []
def add(lid, items, rule, cutoff, kind, accounts=None, rulefn=None):
    for x in items:
        s = re.split(r"[: ]", x, maxsplit=1)[0]
        r = rulefn(x) if rulefn else rule
        D.append(dict(ledger=lid, kind=kind, txt=x, setup=s, rule=r, cutoff=cutoff, accounts=accounts))
add("2026-12-07-l3-copies-gy", L["2026-12-07-l3-copies-gy"]["moves"], "NO-LINE", "2026-12-04", "moved (owner call, no numeric line)")
for lid, c in (("2026-12-07-friday-review-1204", "2026-12-04"), ("2026-12-14-friday-review-1211", "2026-12-11"), ("2026-12-21-friday-review-1218", "2026-12-18")):
    add(lid, L[lid]["moves"], "FOOTRACE-EXIT", c, "exit"); add(lid, L[lid]["retired"], "RETIRE-R3", c, "retired")
    add(lid, [k for k in L[lid]["kept"] if k.startswith("RW7")], "FOOTRACE-EXIT", c, "on the list, kept")
for lid, c in (("2026-12-09-rot-b5", "2026-12-08"), ("2026-12-15-rot-b6", "2026-12-14"), ("2026-12-21-rot-b7", "2026-12-18"), ("2026-12-28-rot-b8", "2026-12-24")):
    add(lid, L[lid]["moves"], "GYH-FLOOR", c, "floor move")
KEPT = [("2026-12-09-rot-b5", "L3-gap-slope-rsi5hi-FD-WB4", "2026-12-08"), ("2026-12-15-rot-b6", "ST7-rsi50dn-long-pm-t1s1-FD", "2026-12-14"),
        ("2026-12-21-rot-b7", "ST1-ordn-long-pm-t05s1-FD", "2026-12-18"), ("2026-12-28-rot-b8", "ST7-rsi50dn-long-pm-t1s1-FD", "2026-12-24"), ("2026-12-28-rot-b8", "L3-gap-slope-rsi5hi-FD-WB4", "2026-12-24")]
for lid, s, c in KEPT: add(lid, [s], "GYH-FLOOR", c, "at the floor, kept")
pl = lambda lid, s: next(p for p in L[lid]["placements"] if p.startswith(s))
add("2026-12-07-seatfill-1204", [pl("2026-12-07-seatfill-1204", "GEN-261023-06").replace("live tr", "tr")], "GEN-GRADUATE", "2026-12-04", "Gen graduate", ["gen"])
add("2026-12-10-seatfill-1209", [pl("2026-12-10-seatfill-1209", s) for s in ("GEN-261020-10", "GEN-261020-09")], "GEN-GRADUATE", "2026-12-09", "Gen graduate", ["gen"])
full = lambda p: next(s for s in BASE if s == p or (s.startswith(p) and "-WB" not in s and "-PYR" not in s))
for lid, p, c, a, rec in [("2026-12-07-seatfill-1204", "GEN-261021-04", "2026-12-04", ["gen"], "105 tr +22.97R, avg +0.219, w/o best day -0.008, day t +1.11"),
        ("2026-12-07-seatfill-1204", "GEN-261029-01", "2026-12-04", None, "268 tr +25.35R, avg +0.095, w/o best day -0.054, day t -1.04"),
        ("2026-12-07-seatfill-1204", "GEN-261021-01", "2026-12-04", None, "37 tr +13.25R, avg +0.358, w/o best day +0.318, day t +0.16"),
        ("2026-12-17-wbdeploy-1216", "GEN-261022-05", "2026-12-16", None, "305 tr avg +0.409, w/o best day +0.018"),
        ("2026-12-17-wbdeploy-1216", "RW6-ns2-up3-short-FD", "2026-12-16", None, "318 tr avg +0.100"),
        ("2026-12-17-wbdeploy-1216", "GEN-261125-05", "2026-12-16", None, "148 tr avg +0.127, w/o best day -0.238"),
        ("2026-12-21-origvar-1218", "NM1-cwt09-g10-vwaploss-short", "2026-12-18", None, "16 tr avg +0.337, w/o best day +0.276")]:
    add(lid, [full(p) + ": " + rec], "PARENT-NOT-LOSING", c, "copy admitted; parent's record", a)

rows = []
for d in D:
    e = evaluate(d["setup"], d["cutoff"], d["rule"], d["accounts"]); led = parse(d["txt"])
    e.update(ledger=d["ledger"], kind=d["kind"], ledger_figs={k: v for k, v in led.items() if v is not None}, repro_off=repro(led, e["live"]))
    for k in ("nounknown", "yard-0.05", "stress"):
        x = evaluate(d["setup"], d["cutoff"], d["rule"], d["accounts"], kn=k)
        e[k] = dict(knife_days=x["knife_days"], crosses_ends=x.get("crosses_ends", False), draws=x.get("draw_share_other_answer", 0.0), any_combo=(x.get("any_combo") or {}).get("other_answer", False))
    rows.append(e)

# ---- where things stand on 12-24
seat = pd.read_csv(SEAT / "setup_sessions.csv.gz", usecols=["date", "account", "setup", "seat_inferred", "signals"])
reps = json.loads((ROOT / "docs/live/arena_reps.json").read_text())["setups"]; REPS_TO = "2026-12-18"
cnt = seat[seat.account != "graveyard"].groupby(["setup", "date"]).signals.sum().reset_index()
def act(asof):
    """active days / signals at a date = docs/live/arena_reps.json (to 12-18) plus or less the seated days in between."""
    lo, hi, sg = (REPS_TO, asof, 1) if asof > REPS_TO else (asof, REPS_TO, -1)
    w = cnt[(cnt.date > lo) & (cnt.date <= hi)].groupby("setup").agg(d=("date", "nunique"), s=("signals", "sum"))
    return lambda s: tuple((reps.get(s, {}).get(k) or 0) + sg * (int(w[c].get(s, 0))) for k, c in (("active_days", "d"), ("signals", "s")))
sess = sorted(seat.date.unique())
def scan(asof, rule):
    f = act(asof); now = seat[(seat.date == asof) & (seat.seat_inferred == 0) & (seat.account != "graveyard")]
    pool = now.drop_duplicates("setup").set_index("setup").account.to_dict()
    if rule == "RETIRE-R3":
        last = [d for d in sess if d <= asof][-4:]; pool = {**{s: "graveyard" for s in seat[seat.date.isin(last) & (seat.account == "graveyard")].setup}, **pool}
    res = []
    for s, a in pool.items():
        if s not in BASE: continue
        ad, sig = f(s)
        if rule == "RETIRE-R3" and (a == "primary" or s in FR.COMPASS_EXEMPT): continue
        if rule != "RETIRE-R3" and ad < 15: continue
        if rule == "FOOTRACE-EXIT" and (sig / ad < 0.5 or s in FR.ADMITTED_1120): continue
        if not (T.setup.eq(s) & (T.date <= asof)).any(): continue
        e = evaluate(s, asof, rule); e["account"], e["active_days"] = a, ad
        for k in ("nounknown", "yard-0.05", "stress"):
            x = evaluate(s, asof, rule, kn=k); e[k] = dict(crosses_ends=x.get("crosses_ends", False), draws=x.get("draw_share_other_answer", 0.0), any_combo=(x.get("any_combo") or {}).get("other_answer", False))
        res.append(e)
    nm = lambda f: sorted(e["setup"] for e in res if f(e)); ac = lambda e: (e.get("any_combo") or {}).get("other_answer")
    can = [e for e in res if e.get("crosses_ends") or e.get("draw_share_other_answer", 0) > 0 or ac(e)]
    return dict(checked=len(res), with_knife_day=sum(e["knife_days"] > 0 for e in res), with_uncovered_version=sum(e["knife_no_r"] > 0 for e in res), meets=nm(lambda e: e["live_meets"]),
        met_only_at_an_end=nm(lambda e: not e["live_meets"] and e.get("crosses_ends")), not_met_at_an_end=nm(lambda e: e["live_meets"] and e.get("crosses_ends")),
        any_combo_changes=nm(ac), any_combo_too_many=nm(lambda e: ac(e) is None and "any_combo" in e), changes_nounknown=nm(lambda e: e["nounknown"]["any_combo"]),
        changes_yard_less=nm(lambda e: e["yard-0.05"]["any_combo"]), stress_changes=nm(lambda e: e["stress"]["any_combo"] or e["stress"]["crosses_ends"]), detail_can_change=can)
state = {r: scan("2026-12-24", r) for r in ("FOOTRACE-EXIT", "RETIRE-R3", "GYH-FLOOR")}
past = {f"{r} {d}": scan(d, r) for r, ds in (("FOOTRACE-EXIT", ("2026-12-04", "2026-12-11", "2026-12-18")), ("RETIRE-R3", ("2026-12-04", "2026-12-11", "2026-12-18")), ("GYH-FLOOR", ("2026-12-08", "2026-12-14", "2026-12-18"))) for d in ds}
fj = json.loads((ROOT / "docs/live/footrace.json").read_text())
state["check_vs_footrace_json_1224"] = dict(exit_json=sorted(x["setup"] for x in fj["exit_review"]), retire_json=sorted(x["setup"] for x in fj["retire_review"]))
json.dump(dict(note="Educational only - not financial advice. Live R after costs; anything with an added trade is part offline.", decisions=rows, state_1224=state, past_dates_added=past), open(HERE / "results.json", "w"), indent=1)
fmt = lambda e, m: "/".join(f"{e[k][m]:+.3f}" if k in e else "-" for k in ("live", "low", "high"))
tab = pd.DataFrame([dict(ledger=e["ledger"], kind=e["kind"], setup=e["setup"], rule=e["rule"], cutoff=e["cutoff"], n=int(e["live"]["n"]), days=int(e["live"]["days"]), knife_days=e["knife_days"], knife_no_r=e["knife_no_r"],
    repro="exact" if not e["repro_off"] else json.dumps(e["repro_off"]), live_meets=e["live_meets"], low_meets=e.get("low_meets"), high_meets=e.get("high_meets"), draws_other=e.get("draw_share_other_answer", 0), any_combo=(e.get("any_combo") or {}).get("other_answer", False),
    **{m + "_live_low_high": fmt(e, m) for m in ("n", "avg", "wo", "t", "last10", "last5", "shrunk")}, best_day_share=e["live"]["share"]) for e in rows])
tab.to_csv(HERE / "decisions.csv", index=False)
if __name__ == "__main__":
    pd.set_option("display.width", 300, "display.max_columns", 40, "display.max_colwidth", 60)
    tab["setup"] = tab.setup.str[:30]
    print(tab.drop(columns=["ledger", "best_day_share"]).to_string()); print(json.dumps({k: {a: b for a, b in v.items() if a != "detail_can_change"} for k, v in {**state, **past}.items()}, indent=1))
    for e in rows:
        if e.get("crosses_ends") or any(e[k]["any_combo"] or e[k]["crosses_ends"] for k in ("nounknown", "yard-0.05", "stress")) or (e.get("any_combo") or {}).get("other_answer"): print(e["cutoff"], e["rule"], e["setup"], {k: e[k] for k in ("crosses_ends", "draw_share_other_answer", "any_combo", "nounknown", "yard-0.05", "stress")})
