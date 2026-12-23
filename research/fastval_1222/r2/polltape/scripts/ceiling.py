"""Step 1: live-vs-live ceiling from existing journals only (pairs that share the live clock).
Educational only - not financial advice. Research only."""
import json, os
sys_path = __file__.rsplit("/", 1)[0]
import sys; sys.path.insert(0, sys_path)
from common import *
sys.path.insert(0, BASE + "/_code"); os.chdir(BASE + "/_code")
from mcf.costs import cost_r

ALL = pd.read_parquet(BASE + "/_all_live.parquet")
ALL = ALL[ALL.exit_time.notna()]
bad = resource_days_all()
names24 = set(SM.setups_for("all"))
res = {}

# (a) shadow of_live (run 3) vs live run 1, same setup + account + session, on shadow-covered account-days
SH, CV = [], []
for a in ACCTS:
    c = conn(a)
    t = pd.read_sql("select * from trades where run_id=3 and date<='2026-12-21' and meta like '%mode=of_live%'", c)
    t = t[t.exit_time.notna()].copy()
    if len(t):
        t["r"] = cost_r(t); t["account"] = a
        SH.append(t.rename(columns={"strategy": "setup"}))
    cv = pd.read_sql("select distinct day as date, strategy setup from signals where run_id=3 and status='shadow_session' and day<='2026-12-21'", c)
    cv["account"] = a; CV.append(cv)
SH = pd.concat(SH, ignore_index=True); CV = pd.concat(CV, ignore_index=True)
cvk = set(zip(CV.account, CV.date.astype(str).str[:10]))
L = ALL[[(a, d) in cvk for a, d in zip(ALL.account, ALL.date)]]
L = L[L.setup.isin(set(SH.setup))]
for scope in ("all", "clean"):
    for sub, f in (("all_setups", lambda d: d), ("baseline24", lambda d: d[d.setup.isin(names24)])):
        o, A, B, pairs = pair_score(f(L)[["setup", "symbol", "entry_time", "r", "account"]],
                                    f(SH)[["setup", "symbol", "entry_time", "r", "account"]],
                                    clean_bad=bad if scope == "clean" else None)
        res[f"a_shadow_of_live_vs_live/{sub}/{scope}"] = o
        if sub == "baseline24" and scope == "clean":
            # why do same-clock shadow lots miss live lots? missing live lots by whether shadow had ANY lot that setup+symbol+day
            ml = A.drop(index=[i for i, _ in pairs])
            keyB = set(zip(B.setup, B.symbol, B.date))
            res["a_missing_reason_baseline24_clean"] = {
                "missing_live_lots": len(ml),
                "shadow_has_same_setup_symbol_day": int(sum((s, y, d) in keyB for s, y, d in zip(ml.setup, ml.symbol, ml.date))),
            }

# (b) BASE1 frozen twin (Primary run 3 mode=only, setups "BASE1:<name>") vs Primary live run 1 and vs Primary of_live shadow
c = conn("primary")
b1 = pd.read_sql("select * from trades where run_id=3 and strategy like 'BASE1:%'", c)
b1 = b1[b1.exit_time.notna()].copy(); b1["r"] = cost_r(b1); b1["account"] = "primary"
b1["setup"] = b1.strategy.str[6:]
days = sorted(b1.date.unique())
Lp = ALL[(ALL.account == "primary") & ALL.date.isin(days) & ALL.setup.isin(set(b1.setup))]
Sp = SH[(SH.account == "primary") & SH.date.isin(days) & SH.setup.isin(set(b1.setup))]
for scope in ("all", "clean"):
    o, *_ = pair_score(Lp[["setup", "symbol", "entry_time", "r", "account"]], b1[["setup", "symbol", "entry_time", "r", "account"]],
                       clean_bad=bad if scope == "clean" else None)
    res[f"b_BASE1_vs_primary_live/{scope}"] = o
    o, *_ = pair_score(Sp[["setup", "symbol", "entry_time", "r", "account"]], b1[["setup", "symbol", "entry_time", "r", "account"]],
                       clean_bad=bad if scope == "clean" else None)
    res[f"b_BASE1_vs_primary_of_live_shadow/{scope}"] = o
res["b_days"] = [days[0], days[-1], len(days)]

# (c) a setup live in two accounts on the same session (run 1): first account (alphabetical) = truth
g = ALL.groupby(["setup", "date"]).account.nunique()
two = set(g[g > 1].index)
X = ALL[[(s, d) in two for s, d in zip(ALL.setup, ALL.date)]].copy()
A_, B_ = [], []
for (s, d), gg in X.groupby(["setup", "date"]):
    ac = sorted(gg.account.unique())
    A_.append(gg[gg.account == ac[0]]); B_.append(gg[gg.account == ac[1]])
if A_:
    o, *_ = pair_score(pd.concat(A_)[["setup", "symbol", "entry_time", "r", "account"]],
                       pd.concat(B_)[["setup", "symbol", "entry_time", "r", "account"]], key_acct=False)
    o["setup_days"] = len(A_); o["window"] = [min(d for _, d in two), max(d for _, d in two)]
    res["c_same_setup_two_accounts"] = o
json.dump(res, open(HERE + "/out/ceiling.json", "w"), indent=1, default=float)
for k, v in res.items():
    print(k, {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()} if isinstance(v, dict) else v)
