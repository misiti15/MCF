"""VERDICT common loaders. Educational only - not financial advice. Research only."""
import os, sys, json
import numpy as np, pandas as pd
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.abspath(V + "/../..")
B = F + "/baseline"
sys.path.insert(0, B)
import score_method as SM
NY = SM.NY
COVER = pd.read_csv(B + "/tools/replay_aslive_cover.csv")
CAL = SM.setups_for("calibration"); OLD8 = SM.setups_for("holdout")
OFFS = [-60, -30, 0, 30, 60, 90, 120, 150]

def replay():
    P = pd.read_parquet(F + "/r1/livepath/replay_all_lots.parquet")
    P["entry_utc"] = SM._utc(P.entry_time)
    P["date"] = P.entry_utc.dt.tz_convert(NY).dt.strftime("%Y-%m-%d")
    return P[SM._cover_mask(P, COVER)].reset_index(drop=True)

def live_all():
    L = pd.read_parquet(B + "/_all_live.parquet")
    L["entry_utc"] = SM._utc(L.entry_time); L["date"] = L.date.astype(str).str[:10]
    return L

def populations():
    f = V + "/populations.json"
    if os.path.exists(f):
        return json.load(open(f))
    L = live_all(); P = replay()
    ses = L.groupby("setup").date.nunique()
    Lc = L[SM._cover_mask(L, COVER)]
    rs = set(P.setup)
    wide = sorted(s for s in ses[ses >= 15].index if s not in CAL and s in rs)
    nl = Lc.groupby("setup").size(); nr = P.groupby("setup").size()
    ext = sorted(s for s in rs if s not in CAL and s not in wide and nl.get(s, 0) >= 10 and nr.get(s, 0) >= 10)
    pop = {"CAL16": CAL, "WIDE": wide, "OLD8": OLD8, "EXT": ext,
           "note": "WIDE = >=15 live sessions 10-06..12-21, not CAL16, replayed in cover. EXT = other replayed non-CAL with >=10/>=10 in cover."}
    json.dump(pop, open(f, "w"), indent=1)
    return pop

def patch_scorer():
    pop = populations()
    sp = SM.split(); sp.update({k: v for k, v in pop.items() if k != "note"})
    SM.split = lambda: sp
    bad0 = SM.bound_setup_days()
    S = pd.read_parquet(F + "/r1/pairlearn/data/journal_ctx.parquet")
    r = S.reason.fillna("").str.lower()
    hit = np.zeros(len(S), bool)
    for k in SM.RESOURCE:
        hit |= r.str.contains(k, regex=False).values
    hit |= S.status.eq("rejected").values
    b = S[hit]
    bad = bad0 | set(zip(b.strategy, b.day.astype(str).str[:10]))
    SM.bound_setup_days = lambda: bad
    return pop
