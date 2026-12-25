"""A9 VERIFIER 2, part 4: T1 side facts, mask timing sensitivity (no quote later than the signal), proxy validation, clock wording.
Yardstick R where shown, before bias correction, 15 sessions. Educational only - not financial advice."""
import json, collections as C, bisect
import numpy as np, pandas as pd
from v1_counts import load, H, T
ev = load(); R = {}; S = T[:-5]
sd = set(); dsd = set(); own = C.Counter(); hal = C.Counter(); bur = C.defaultdict(C.Counter); acc = C.defaultdict(C.Counter); fam = C.defaultdict(C.Counter)
for k, v in ev.items():
    if k[0] != "arena": continue
    g = "TAKEN" if any(x[3] == "TAKEN" for x in v) else v[0][3]; a = next((x[1] for x in v if x[3] == "TAKEN"), v[0][1]); sd.add((a, k[1], k[2])); acc[a][g] += 1; fam[k[2].split("-")[0]][g] += 1
    if g == "DAILY-STOP": dsd.add((a, k[1], k[2]))
    if g == "HALTED": hal[a, k[1]] += 1
    if g == "BURST": bur["day"][k[1]] += 1; bur["setup"][k[2]] += 1
R["setup_days_with_signal"], R["with_daily_stop_opp"], R["halted_by_account_day"] = len(sd), len(dsd), {"|".join(k): v for k, v in hal.items()}
R["burst"] = {k: dict(v) for k, v in bur.items()}; R["account_fill"] = {a: round(c["TAKEN"] / sum(c.values()), 3) for a, c in acc.items()}
R["family"] = {f: [sum(c.values()), round(c["TAKEN"] / sum(c.values()), 3)] for f, c in fam.items() if sum(c.values()) >= 400}
y = pd.read_csv(f"{H}/../t2_yardstick/yard.csv.gz"); M = pd.read_pickle(S + "/v2_mask.pkl"); Z = M.merge(y[["opp_id", "status", "r_yard", "spread_src"]], on="opp_id"); Z = Z[(Z.status == "ok") & (Z.ar == "arena")]
def se(z, fl=5):
    s = z.groupby(["date", "sym"]).r_yard.mean(); n = s.groupby("date").size(); m = s.groupby("date").mean()[n >= fl]; return [len(z), int(len(s)), len(m), round(m.mean(), 4), round(m.mean() / m.std() * len(m) ** .5, 2)]
for g in ("SPREAD", "SPREAD-STOP", "COST", "DAILY-STOP"): R["unmasked " + g] = se(Z[(Z.gate == g) & (Z.masked == 0)])
D = Z[Z.gate == "DAILY-STOP"].copy(); ex = (D.L_cost == True) | (D["L_size"] == True) | (D.L_min_price == True) | (D.L_passed_ref == True); fut = D["dt"].notna() & (D["dt"] > 1)
R["DAILY-STOP, quotes read after the signal ignored in the mask"] = se(D[~ex & ((D.masked == 0) | fut)]); R["DAILY-STOP, exact gates only"] = se(D[~ex])
R["DAILY-STOP known-only, all quotes"] = se(D[(D.masked == 0) & (D.unknown == 0)]); R["DAILY-STOP known-only, quote at or before the signal"] = se(D[(D.masked == 0) & (D.unknown == 0) & ~fut])
R["DAILY-STOP mask flips if later quotes ignored"] = int((~ex & (D.masked == 1) & fut).sum())
json.dump(R, open(f"{H}/v4_extra.json", "w"), indent=1); print(json.dumps(R))
