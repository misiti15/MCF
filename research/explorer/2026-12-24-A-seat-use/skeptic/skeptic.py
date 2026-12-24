"""Overall skeptic spot checks for the A7 seat-use study. Live (paper, run 1), LR8. Own code.
Educational only - not financial advice.   python3 skeptic.py <scratchpad root>"""
import json, os, sys
from collections import defaultdict
import numpy as np, pandas as pd
R = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); D = HERE + "/../data/"
AH = dict(H="primary", G="testing", A="testing2", B="explore1", C="livelab", D="testingd", E="testinge", F="testingf")
SC = dict(AH, Gen="gen")
FIT = ["2026-12-%02d" % d for d in (7, 8, 9, 10, 11, 14, 15, 16)]; HO = ["2026-12-%02d" % d for d in (17, 18, 21, 22, 23, 24)]; EX = HO[:-1]
DAYS = FIT + HO
FREE = {"2026-12-17": dict(A=7, D=6, F=5, C=2), "2026-12-18": dict(G=11, D=6, F=5, C=2), "2026-12-21": dict(G=7, D=3, B=1),
        "2026-12-22": dict(B=1, C=1), "2026-12-23": dict(A=11, B=1, C=1), "2026-12-24": dict(H=12, A=11, E=3, B=1)}
en = defaultdict(dict); first = {}
for k, a in dict(SC, GY="graveyard").items():
    for n in sorted(os.listdir(f"{R}/data/tree/{a}/setups")):
        d = n[:10]
        s = {x for x, v in json.load(open(f"{R}/data/tree/{a}/setups/{n}"))["strategies"].items() if v.get("enabled")}
        en[d][k] = s
        for x in s: first[x] = min(first.get(x, "9"), d)
t = pd.read_csv(D + "trades.csv.gz"); t["date"] = t.date.str[:10]
for s, d in t.groupby("setup").date.min().items(): first[s] = min(first.get(s, "9"), d)
t = t[t.date.isin(DAYS) & t.account.isin(SC.values())]
home = {}                                        # setup -> A-H account, first seat from 12-07
for d in DAYS:
    for k in AH:
        for s in en[d][k]: home.setdefault(s, k)
arr = {s: first[s] for s in home if first[s] >= FIT[0]}
FA = sorted(s for s in arr if arr[s] <= FIT[-1]); HA = sorted(s for s in arr if arr[s] > FIT[-1])
K = {d: defaultdict(set) for d in DAYS}
for d, s, y, sd in t[["date", "setup", "symbol", "side"]].itertuples(index=False): K[d][(y, sd)].add(s)
def F(d, drop=frozenset(), raw=False):
    o = set()
    for v in K[d].values():
        w = v - drop
        if raw or len(w) == 1: o |= w
    return o
base = {d: len(F(d)) for d in DAYS}
net = lambda s, d: base[d] - len(F(d, frozenset([s])))
seated = lambda s, d: any(s in en[d][k] for k in AH)
def rate(S, ds): 
    n = sum(seated(s, d) for s in S for d in ds); m = sum(net(s, d) for s in S for d in ds if seated(s, d)); return m, n, m / n if n else None
o = {"note": "Live (paper, run 1); Testing A-H + Setup Generator. Educational only - not financial advice."}
act = {n: sum(base[d] for d in ds) for n, ds in (("with_1224", HO), ("without_1224", EX))}
o["actual_strict"] = act; o["arrivals"] = [len(FA), len(HA)]
o["fit_rate"] = rate(FA, FIT); o["holdout_rate"] = rate(HA, HO)
# 1 leave one account / one fit session out of the fit rate; effect on case (i) with 0.541 half-day scale
sc = .541; w = {d: sum(FREE[d].values()) * (sc if d == HO[-1] else 1) for d in HO}
pct = lambda r: [round(100 * r * sum(w[d] for d in ds) / sum(base[d] for d in ds), 2) for ds in (HO, EX)]
o["fit_by_account"] = {k: rate([s for s in FA if home[s] == k], FIT) for k in AH if any(home[s] == k for s in FA)}
o["leave_account_out"] = {k: [round(rate([s for s in FA if home[s] != k], FIT)[2], 3), pct(rate([s for s in FA if home[s] != k], FIT)[2])] for k in o["fit_by_account"]}
o["leave_fit_session_out"] = {d: [round(rate(FA, [x for x in FIT if x != d])[2], 3), pct(rate(FA, [x for x in FIT if x != d])[2])] for d in FIT}
top = sorted(FA, key=lambda s: -sum(net(s, d) for d in FIT if seated(s, d)))
o["top3_fit_arrivals_share"] = [[s[:60], sum(net(s, d) for d in FIT if seated(s, d))] for s in top[:3]]
o["leave_top3_out"] = [round(rate(top[3:], FIT)[2], 3), pct(rate(top[3:], FIT)[2])]
# 2 is the fit rate special? the same net rate for setups already in place, both windows
inc = [s for s in home if s not in arr]
o["incumbent_rate"] = {"fit": rate(inc, FIT), "holdout": rate(inc, HO), "holdout_ex": rate(inc, EX)}
o["all_AH_setups_rate_fit"] = rate(inc + FA, FIT)
o["case_i_at_incumbent_fit_rate"] = pct(o["incumbent_rate"]["fit"][2]); o["case_i_at_incumbent_holdout_rate"] = pct(o["incumbent_rate"]["holdout"][2])
o["holdout_forecast_gap_if_incumbent_drift_applied"] = o["fit_rate"][2] * o["incumbent_rate"]["holdout"][2] / o["incumbent_rate"]["fit"][2]
o["fit_arrivals_on_holdout"] = rate(FA, HO); o["fit_arrivals_first4_sessions"] = {c: rate([s for s in FA if arr[s] == c], DAYS[DAYS.index(c):DAYS.index(c) + 4]) for c in ("2026-12-07", "2026-12-15")}
o["holdout_first4_sessions"] = {c: rate([s for s in HA if arr[s] == c], DAYS[DAYS.index(c):DAYS.index(c) + 4]) for c in ("2026-12-17", "2026-12-21")}
o["holdout_net_by_session"] = {d: [sum(net(s, d) for s in HA if seated(s, d)), sum(seated(s, d) for s in HA)] for d in HO}
# 3 composition of the 97 free seat-days
ac = defaultdict(int)
for d in HO:
    for k, v in FREE[d].items(): ac[k] += v
o["free_by_account"] = dict(ac); o["free_by_session"] = {d: sum(FREE[d].values()) for d in HO}
o["case_i_drop_free_session"] = {d: round(100 * .25 * sum(w[x] for x in HO if x != d) / sum(base[x] for x in HO if x != d), 2) for d in HO}
o["case_i_free_seats_without_H_and_A"] = [round(100 * .25 * sum(sum(v for k, v in FREE[d].items() if k not in "HA") * (sc if d == HO[-1] else 1) for d in ds) / sum(base[d] for d in ds), 2) for ds in (HO, EX)]
o["case_i_free_seats_without_H"] = [round(100 * .25 * sum(sum(v for k, v in FREE[d].items() if k != "H") * (sc if d == HO[-1] else 1) for d in ds) / sum(base[d] for d in ds), 2) for ds in (HO, EX)]
fw = sum((sc if d == HO[-1] else 1) * seated(s, d) for s in HA for d in HO)
o["holdout_check"] = dict(made=o["holdout_rate"][0], forecast=round(fw * o["fit_rate"][2], 1), forecast_after_incumbent_drift=round(fw * o["holdout_forecast_gap_if_incumbent_drift_applied"], 1))
# 4 owner's own rep unit (raw active days), capped supply 5/5/0/2/11/11
SUP = dict(zip(HO, (5, 5, 0, 2, 11, 11))); LIT = dict(zip(HO, (5, 5, 0, 2, 0, 0)))
rawt = {d: len(F(d, raw=True)) for d in HO}; rf = [sum(s in F(d, raw=True) for s in FA for d in FIT if seated(s, d)), rate(FA, FIT)[1]]
cap = lambda C, r, den: [round(100 * r * sum(C[d] * (sc if d == HO[-1] else 1) for d in ds) / sum(den[d] for d in ds), 2) for ds in (HO, EX)]
o["raw_active_rate_fit"] = rf + [rf[0] / rf[1]]; o["raw_capped_pct"] = cap(SUP, rf[0] / rf[1], rawt); o["strict_capped_pct"] = cap(SUP, .25, base); o["strict_capped_10_seatdays"] = cap(LIT, .25, base)
rawnet = lambda S, ds: sum(s in F(d, raw=True) for s in S for d in ds if seated(s, d))
o["raw_holdout_arrivals"] = [rawnet(HA, HO), rate(HA, HO)[1]]
# 5 empties by account and the audit's share without H
emp = {k: {d: 25 - len(en[d][k]) for d in DAYS} for k in AH}
L = pd.read_csv(HERE + "/../t1_ledger/ledger.csv"); f = L.not_free_fail
o["empty"] = [sum(sum(v.values()) for v in emp.values()), int(f.sum())]
o["fail_share_without_H"] = [int(f[L.account != "H"].sum()), int(L.loc[L.account != "H", "empty"].sum())]
o["fail_by_account"] = L.groupby("account")["not_free_fail"].sum().to_dict()
o["fail_by_session"] = L.groupby("date")["not_free_fail"].sum().to_dict(); o["seats_on_1224"] = {k: emp[k][HO[-1]] for k in AH}
# 6 arrivals' R by day
a = t[t.setup.isin(arr)]; g = a.groupby("date").r.agg(["sum", "size"]); o["arrivals_R_by_day"] = {d: [round(x["sum"], 1), int(x["size"])] for d, x in g.iterrows()}
tot = g["sum"].sum(); o["arrivals_R"] = [round(tot, 1), int(g["size"].sum()), round(g["sum"].max() / tot, 3)]
json.dump(o, open(HERE + "/spot.json", "w"), indent=1, default=float); print(json.dumps(o, indent=1, default=float))
