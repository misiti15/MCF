"""Validation row: SIP NBBO rebuilt at the decision second vs the quote live recorded, on the 23 faithful sessions.
Sample: up to 120 recorded decision quotes per account-session (numpy rng 20261223). Gate = spread > 30 bps OR
spread > 25% of the stop distance (runner._realism). GET only. Educational only - not financial advice."""
import gzip, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
KA = Path(__file__).resolve().parents[1]
os.environ["KA_QUOTES"] = "lfo_sip"
sys.path.insert(0, str(KA / "scripts"))
days = open(KA / "data/day_order.txt").read().split()
BR = ["mcf-data", "mcf-data-testing", "mcf-data-testing2", "mcf-data-gen", "mcf-data-livelab", "mcf-data-explore1",
      "mcf-data-testingd", "mcf-data-testinge", "mcf-data-testingf", "mcf-data-graveyard"]
rng = np.random.default_rng(20261223)
rows = []
for d in sorted(days):
    for b in BR:
        r = subprocess.run(["git", "-C", str(KA / "wt"), "ls-tree", "-r", "--name-only", f"origin/{b}", f"quotes/{d}"], capture_output=True, text=True)
        L = []
        for f in r.stdout.split():
            raw = subprocess.run(["git", "-C", str(KA / "wt"), "show", f"origin/{b}:{f}"], capture_output=True).stdout
            try:
                txt = gzip.decompress(raw).decode()
            except OSError:
                continue
            for line in txt.splitlines():
                try:
                    x = json.loads(line)
                except ValueError:
                    continue
                if x.get("bid") and x.get("ask") and x.get("stop") and x.get("ref"):
                    L.append(x)
        if not L:
            continue
        idx = rng.choice(len(L), size=min(120, len(L)), replace=False)
        for i in idx:
            x = L[i]
            rows.append(dict(day=d, branch=b, sym=x["sym"], t=x["t"], strat=x.get("strat"), side=x.get("side"),
                             status=x.get("status"), why=x.get("why"), ref=float(x["ref"]), stop=float(x["stop"]),
                             bid=float(x["bid"]), ask=float(x["ask"]), qts=x.get("qts")))
R = pd.DataFrame(rows)
print(len(R), "sampled", flush=True)
import ka_lib as K
K.CUR["stats"] = {"own_dropped": 0, "other_family_quote": 0, "sip_fetched": 0, "sip_cached": 0}
tt = [pd.Timestamp(t).tz_convert("America/New_York").floor("s") for t in R.t]
t0 = time.time()
with ThreadPoolExecutor(16) as ex:
    Q = list(ex.map(lambda a: K.sip_quote(a[0], a[1]), zip(R.sym, tt)))
print("fetched", round(time.time() - t0), "s", flush=True)
R["sip_bid"] = [q[0] if q else np.nan for q in Q]; R["sip_ask"] = [q[1] if q else np.nan for q in Q]
def gate(bid, ask, ref, stop):
    mid = (bid + ask) / 2; sp = ask - bid
    return (sp / mid * 1e4 > 30) | (sp / np.maximum(np.abs(ref - stop), 1e-9) > 0.25)
R["bps_rec"] = (R.ask - R.bid) / ((R.ask + R.bid) / 2) * 1e4
R["bps_sip"] = (R.sip_ask - R.sip_bid) / ((R.sip_ask + R.sip_bid) / 2) * 1e4
ok = R.sip_bid.notna()
R["g_rec"] = gate(R.bid, R.ask, R.ref, R.stop); R["g_sip"] = gate(R.sip_bid, R.sip_ask, R.ref, R.stop)
R.to_parquet(KA / "data/sip_validation.parquet")
X = R[ok]
out = {"sampled": int(len(R)), "sip_found": int(ok.sum()), "fetch_s": round(time.time() - t0),
       "gate_agree": float((X.g_rec == X.g_sip).mean()),
       "gate_skip_rate_recorded": float(X.g_rec.mean()), "gate_skip_rate_sip": float(X.g_sip.mean()),
       "sip_skips_live_passed": float((X.g_sip & ~X.g_rec).mean()), "sip_passes_live_skipped": float((~X.g_sip & X.g_rec).mean()),
       "bps_median_recorded": float(X.bps_rec.median()), "bps_median_sip": float(X.bps_sip.median()),
       "bps_median_abs_diff": float((X.bps_sip - X.bps_rec).abs().median()),
       "bps_mean_diff": float((X.bps_sip - X.bps_rec).mean()),
       "mid_diff_bps_median_abs": float(((X.sip_ask + X.sip_bid) / (X.ask + X.bid) - 1).abs().median() * 1e4),
       "by_status": {s: float((g.g_rec == g.g_sip).mean()) for s, g in X.groupby("status")},
       "note": "Educational only - not financial advice. SIP as of the decision second vs live's recorded quote (fetched after the decision)."}
json.dump(out, open(KA / "out/sip_validation.json", "w"), indent=1)
print(json.dumps(out, indent=1))
