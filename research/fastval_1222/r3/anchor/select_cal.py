"""Hyper-parameter selection on CAL16 targets only (LOFO predictions). Educational only - not financial advice."""
import json, time
import numpy as np, pandas as pd
import arms as M
t0 = time.time()
lots, live, SC, SD = M.load()
cal = SC.index[(SC["pop"] == "CAL16") & SC.scorable].tolist()
res = {"configs": []}

def J(pred):
    r = (pred.loc[cal] - SC.loc[cal, "live_avg"])
    return float(r.abs().mean() + abs(r.mean())), float(r.mean()), float(r.abs().mean())

out = {}
for k in (3, 5, 10, 20):
    for wov in (0.0, 2.0):
        D = M.lofo(lots, SC, SD, cfgA=(k, wov), arms=("A",))
        out[f"A|k{k}|w{wov}"] = J(D.A); res["configs"].append(f"A k={k} wov={wov}")
for a in (1.0, 10.0, 100.0):
    D = M.lofo(lots, SC, SD, cfgB=a, arms=("B",))
    out[f"B|alpha{a}"] = J(D.B); res["configs"].append(f"B alpha={a}")
for c in (True, False):
    D = M.lofo(lots, SC, SD, cfgC=c, arms=("C",))
    out[f"C|clf{c}"] = J(D.C); res["configs"].append(f"C clf={c}")
out["raw_replay"] = J(SC.rep_avg); out["VA_-0.036"] = J(SC.rep_avg - 0.036)
res["cal16_J_bias_mae"] = out

def pick(prefix):
    c = {k: v for k, v in out.items() if k.startswith(prefix)}
    best = min(v[0] for v in c.values())
    return [k for k, v in c.items() if v[0] <= best + 0.002][0]  # first listed within tie
res["chosen"] = {a: pick(a + "|") for a in "ABC"}
res["seconds"] = time.time() - t0
json.dump(res, open(M.A_DIR + "/select_cal16.json", "w"), indent=1)
for k, v in out.items(): print(k, [round(x, 4) for x in v])
print(res["chosen"], round(res["seconds"], 1))
