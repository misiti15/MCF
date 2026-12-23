"""accel r1 / bandit: same-day subset replay of seat allocation policies. Educational only - not financial advice.
Live run 1, LR8 R after costs. See PREREG.md."""
import sys, math, json, random
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth")
import truth

ss, tr = truth.load()
V = truth.verdicts().set_index("setup")
SP = truth.split()["by_setup"]
PART = {s: "fit" for s in SP["fit"]}; PART.update({s: "test" for s in SP["test"]})
ss["arena_seat"] = ((ss.account != "graveyard") & (ss.seated == 1)).astype(int)
D = ss[ss.seated == 1].groupby(["setup", "date"]).agg(arena=("arena_seat", "max"), trades=("trades", "sum"), r=("r", "sum")).reset_index()
DATES = sorted(D.date.unique())
BYDATE = {d: g for d, g in D.groupby("date")}
# forward R after a date (all accounts), from trades
TRD = tr.groupby(["setup", "date"])["r"].agg(["sum", "size"]).reset_index()
PRIOR_M, PRIOR_N = -0.10, 30.0
PHI = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))


class St:
    __slots__ = ("days", "n", "tot", "act", "streak", "killed", "first", "seats", "arena_used", "kill_k", "reps_date", "obs_trades")
    def __init__(s, d):
        s.days = []; s.n = 0; s.tot = 0.0; s.act = 0; s.streak = 0; s.killed = None; s.first = d
        s.seats = 0; s.arena_used = 0; s.kill_k = None; s.reps_date = None


def stats(st):
    n = st.n
    if n == 0:
        return dict(avg=float("nan"), wo=float("nan"), t=0.0, m=PRIOR_M, s=1.0, p=PHI(PRIOR_M / 1.0))
    avg = st.tot / n
    sums = [a for a, b in st.days]; ns = [b for a, b in st.days]
    i = int(np.argmax(sums))
    wo = (st.tot - sums[i]) / (n - ns[i]) if len(sums) > 1 else float("nan")
    means = [a / b for a, b in st.days]
    t = truth.day_t(means)
    Dn = len(st.days)
    if Dn > 1:
        e = [a - avg * b for a, b in st.days]
        se = math.sqrt(sum(x * x for x in e) / n / n * Dn / (Dn - 1))
    else:
        se = 1.0
    se = max(se, 1.0 / math.sqrt(n))
    m = n / (n + PRIOR_N) * avg + PRIOR_N / (n + PRIOR_N) * PRIOR_M
    s = se * math.sqrt(n / (n + PRIOR_N))
    return dict(avg=avg, wo=wo, t=t, m=m, s=s, p=PHI(m / s))


def footrace_kill(st, x):
    return st.act >= 15 and st.n >= 30 and x["avg"] <= 0 and (x["wo"] <= 0 if not math.isnan(x["wo"]) else True) and x["t"] <= -1.5


def run(cfg, end="2026-12-21", seed=20261222):
    """cfg: kind in P0,P1,SH,TS,APT + params. Returns per-setup state dict and kill log."""
    rng = random.Random(seed)
    S = {}
    kills = []
    benched_log = 0
    for d in DATES:
        if d > end:
            break
        g = BYDATE[d]
        avail = []
        for row in g.itertuples(index=False):
            st = S.get(row.setup)
            if st is None:
                st = S[row.setup] = St(d)
            if st.killed is not None:
                continue
            avail.append((row, st))
        # bench decisions (whole session) from info up to yesterday
        play = {}
        kind = cfg["kind"]
        elig = [(row, st) for row, st in avail if st.n >= 10 and st.streak < 2]
        bench = set()
        if kind == "TS":
            for row, st in elig:
                x = stats(st)
                if rng.gauss(x["m"], x["s"]) < 0:
                    bench.add(row.setup)
        elif kind == "APT":
            idx = []
            for row, st in elig:
                x = stats(st)
                idx.append(((abs(x["m"]) + 0.05) / x["s"], row.setup))
            idx.sort(reverse=True)
            nb = int(round(cfg["f"] * len(elig)))
            bench = set(s for _, s in idx[:nb])
        for row, st in avail:
            st.seats += 1
            if row.setup in bench:
                st.streak += 1; benched_log += 1
                continue
            st.streak = 0
            st.arena_used += int(row.arena)
            if row.trades > 0:
                st.days.append((float(row.r), int(row.trades))); st.n += int(row.trades); st.tot += float(row.r); st.act += 1
            if st.reps_date is None and st.act >= 15 and st.n >= 30:
                st.reps_date = d
            # kill decisions after observing today
            if kind == "P0":
                continue
            x = stats(st)
            kill = footrace_kill(st, x)
            if not kill and kind == "SH" and row.trades > 0 and st.act in cfg["rungs"]:
                if cfg["rule"] == "naive":
                    kill = x["avg"] <= 0 and (x["wo"] <= 0 if not math.isnan(x["wo"]) else True)
                else:
                    kill = x["p"] < 0.20
            if not kill and kind == "TS" and st.act >= cfg["a"]:
                kill = x["p"] < cfg["q"]
            if not kill and kind == "APT" and st.act >= 8:
                kill = x["m"] < 0 and x["p"] < 0.05
            if kill:
                st.killed = d; st.kill_k = st.act
                kills.append((row.setup, d, st.act, "footrace" if footrace_kill(st, x) else kind))
    return S, kills, benched_log


ARENA_SEATS = D[D.arena == 1].groupby("setup")["date"].apply(list).to_dict()
SEATS_ALL = D.groupby("setup")["date"].apply(lambda x: sorted(x)).to_dict()


def fwd(setup, d, end):
    x = TRD[(TRD.setup == setup) & (TRD.date > d) & (TRD.date <= end)]
    return float(x["sum"].sum()), int(x["size"].sum())


def label_pre(cut="2026-12-02"):
    rec = truth.record(tr[tr.date < cut]); rec["v"] = truth.verdict_of(rec)
    return rec.set_index("setup")["v"].to_dict()


def evaluate(S, kills, part, labels, end, start="0000"):
    """Score setups in `part` (set of setup names). labels: setup -> BAD/UNDECIDED/GOOD/NO_REPS/NO_TRADES."""
    out = dict(kills=0, kills_bad=0, kills_notbad=0, kills_noreps=0, kills_noreps_pos=0, fwd_r=0.0, fwd_n=0,
               arena_freed=0, arena_freed_bad=0, arena_used=0, arena_used_bad=0, notbad_labelled=0, bad_labelled=0,
               ttv=[], ttv_bad=[], lost=0)
    for s, st in S.items():
        if s not in part:
            continue
        lab = labels.get(s, "NO_TRADES")
        out["notbad_labelled"] += lab in ("UNDECIDED", "GOOD"); out["bad_labelled"] += lab == "BAD"
        out["arena_used"] += st.arena_used; out["arena_used_bad"] += st.arena_used * (lab == "BAD")
        seats_all = [x for x in SEATS_ALL[s] if x <= end]
        if st.killed is not None and st.killed >= start:
            fr = [x for x in ARENA_SEATS.get(s, []) if st.killed < x <= end]
            out["arena_freed"] += len(fr); out["arena_freed_bad"] += len(fr) * (lab == "BAD")
            out["kills"] += 1
            out["kills_bad"] += lab == "BAD"; out["kills_notbad"] += lab in ("UNDECIDED", "GOOD")
            if lab in ("NO_REPS", "NO_TRADES"):
                out["kills_noreps"] += 1
                vv = V.loc[s]
                out["kills_noreps_pos"] += bool(vv.avg_r > 0 and vv.avg_r_wo_best > 0)
            r, n = fwd(s, st.killed, end); out["fwd_r"] += r; out["fwd_n"] += n
            if n >= 5:
                out.setdefault("fwd_setup", []).append(r / n)
            vdate = st.killed
        else:
            vdate = st.reps_date
        if lab in ("BAD", "UNDECIDED", "GOOD"):
            if vdate is None:
                out["lost"] += 1
            else:
                k = sum(1 for x in seats_all if x <= vdate)
                out["ttv"].append(k)
                if lab == "BAD":
                    out["ttv_bad"].append(k)
    o = dict(out)
    o["ttv_median"] = float(np.median(out["ttv"])) if out["ttv"] else None
    o["ttv_bad_median"] = float(np.median(out["ttv_bad"])) if out["ttv_bad"] else None
    o["n_verdicts"] = len(out["ttv"])
    o["fwd_r_per_trade"] = round(o["fwd_r"] / o["fwd_n"], 4) if o["fwd_n"] else None
    o["fwd_r"] = round(o["fwd_r"], 1)
    fs = out.get("fwd_setup", [])
    o["fwd_setup_mean"] = round(float(np.mean(fs)), 4) if fs else None; o["fwd_setup_n"] = len(fs)
    o["fwd_setup_pos"] = int(sum(1 for x in fs if x > 0))
    o.pop("fwd_setup", None)
    del o["ttv"], o["ttv_bad"]
    return o


def random_control(S, kills, part, labels, end, start="0000", amin=5, draws=200, seed=20261222):
    """Matched random kills: for each policy kill (excluding footrace ones) on date d, draw a setup at random among
    setups seated on d, alive at d in the policy run, with >= amin active observed by d, in `part`."""
    ev = [k for k in kills if k[3] != "footrace" and k[0] in part and k[1] >= start]
    if not ev:
        return None
    rng = random.Random(seed)
    # active count observed by date under actual record (approximation: actual record, the policy run benches little)
    act_by = D[D.trades > 0].groupby("setup")["date"].apply(sorted).to_dict()
    res = []
    for _ in range(draws):
        nb = nn = fr = fn = 0; ps = []
        for s0, d, k, _k in ev:
            pool = [s for s in BYDATE[d].setup if s in part and s != s0 and (S[s].killed is None or S[s].killed >= d)
                    and sum(1 for x in act_by.get(s, []) if x <= d) >= amin]
            if not pool:
                continue
            s = rng.choice(pool); lab = labels.get(s, "NO_TRADES")
            nb += lab == "BAD"; nn += lab in ("UNDECIDED", "GOOD")
            r, n = fwd(s, d, end); fr += r; fn += n
            if n >= 5:
                ps.append(r / n)
        res.append((nb, nn, fr / fn if fn else 0.0, float(np.mean(ps)) if ps else 0.0, sum(1 for x in ps if x > 0) / max(1, len(ps))))
    a = np.array(res)
    return dict(n_events=len(ev), bad_mean=round(a[:, 0].mean(), 2), notbad_mean=round(a[:, 1].mean(), 2),
                notbad_p95=float(np.percentile(a[:, 1], 95)), fwd_r_per_trade_mean=round(a[:, 2].mean(), 4),
                fwd_r_per_trade_p05=round(float(np.percentile(a[:, 2], 5)), 4), fwd_r_per_trade_p95=round(float(np.percentile(a[:, 2], 95)), 4),
                fwd_setup_mean=round(a[:, 3].mean(), 4), fwd_setup_p05=round(float(np.percentile(a[:, 3], 5)), 4),
                fwd_setup_p95=round(float(np.percentile(a[:, 3], 95)), 4), fwd_setup_pos_share=round(a[:, 4].mean(), 3))


CONFIGS = [dict(name="P0", kind="P0"), dict(name="P1-footrace", kind="P1")]
for k in (5, 8):
    for rule in ("naive", "post"):
        CONFIGS.append(dict(name=f"SH-k{k}-{rule}", kind="SH", rungs={k}, rule=rule, amin=k))
for q in (0.05, 0.10):
    for a in (5, 8):
        CONFIGS.append(dict(name=f"TS-q{q}-a{a}", kind="TS", q=q, a=a, amin=a))
for f in (0.15, 0.30):
    CONFIGS.append(dict(name=f"APT-f{f}", kind="APT", f=f, amin=8))
