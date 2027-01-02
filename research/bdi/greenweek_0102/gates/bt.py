"""GW17 Part B step 3: 2-year backtest (lab engine) of every enabled lab setup in setups.json - UNGATED trades with the
columns the gate proxies need. Engine = mcf.research.gates.lab_trades (first qualifying bar per symbol-day, module GEOM,
production costs with tod entry costs); YAML window (default 09:50-15:00, never before 09:50), point-in-time adv20 >=
min_adv, lab context columns, YAML symbols list. Not modelled (same for gated and ungated): refire, scale-out, trail,
prefilter (setups with one are skipped), r_atr_frac != 0.25, geoms without lab columns (hold / holdtr).
Locked months never loaded. Usage (code worktree): python bt.py SCRATCH. Educational only - not financial advice."""
import importlib.util, json, re, sys, time, traceback
import numpy as np, pandas as pd
sys.path.insert(0, "."); sys.path.insert(0, "/home/user/MCF/research/history2y")   # frames live in the main checkout
from lib import load_month, months, LOCKED_MONTHS
from mcf.research import gates as G
D = sys.argv[1]
SHARD, NSH = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
TT = {}
S = json.load(open(f"{D}/setups.json"))
S = {k: v for i, (k, v) in enumerate(sorted(S.items())) if i % NSH == SHARD}
mods, skipped = {}, {}
for k, v in S.items():
    try:
        if v.get("prefilter"):
            raise ValueError("prefilter")
        if v.get("r_atr_frac") not in (None, 0.25):
            raise ValueError("r_atr_frac")
        spec = importlib.util.spec_from_file_location("m_" + re.sub(r"\W", "_", k), v["module"])
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        geom = v.get("geom") or getattr(m, "GEOM", "t1s1")
        if geom not in G.GEOMK:
            raise ValueError(f"geom {geom}")
        side = getattr(m, "SIDE")
        w = v.get("window") or getattr(m, "WINDOW", None) or (950, 1500)
        mods[k] = dict(m=m, geom=geom, side=side, lo=max(950, int(w[0])), hi=int(w[1]), min_adv=float(v.get("min_adv") or 0),
                       syms=set(v["symbols"]) if v.get("symbols") else None, cf=v.get("max_stop_cost_r"))
    except Exception as e:
        skipped[k] = f"{type(e).__name__}: {e}"
print("runnable", len(mods), "skipped", len(skipped), flush=True)
rows, t0, fails = [], time.time(), {}
for mo in months():
    assert mo not in LOCKED_MONTHS
    try:
        df = load_month(mo, context=True)
    except FileNotFoundError:
        df = load_month(mo)
    tod, adv, sym = df["tod"].to_numpy(), df["adv20"].fillna(0).to_numpy(), df["symbol"].astype(str).to_numpy()
    for k, s in mods.items():
        if k in fails:
            continue
        t1 = time.time()
        try:
            base = (tod >= s["lo"]) & (tod <= s["hi"]) & (adv >= s["min_adv"])
            if s["syms"] is not None:
                base &= np.isin(sym, list(s["syms"]))
            with np.errstate(invalid="ignore", divide="ignore"):
                mk = np.asarray(s["m"].mask(df), bool) & base
            side, geom = s["side"], s["geom"]          # = G.lab_trades, keeping the row index for the gate columns
            mk &= np.isfinite(df[f"r_{side}_{geom}"].to_numpy(float)) & (df["atr_d"].to_numpy(float) > 0)
            idx = G.first_per_symbol_day(sym, df["date"].to_numpy(), mk)
            if len(idx):
                c, a = df["close"].to_numpy(float)[idx], df["atr_d"].to_numpy(float)[idx]
                r = G.prod_r(df[f"r_{side}_{geom}"].to_numpy(float)[idx], df[f"win_{side}_{geom}"].to_numpy(float)[idx], c, a, geom,
                             tod=tod[idx].astype(float))
                rows.append(pd.DataFrame({"date": df["date"].to_numpy()[idx], "symbol": sym[idx], "tod": tod[idx], "r": r, "close": c,
                                          "atr_d": a, "adv20": adv[idx], "setup": k, "side": side, "geom": geom}))
        except Exception as e:
            fails[k] = f"{type(e).__name__}: {str(e)[:120]}"
        TT[k] = TT.get(k, 0) + time.time() - t1
    print(sorted(TT.items(), key=lambda kv: -kv[1])[:3], flush=True)
    print(f"{mo} {len(df)} rows, {time.time() - t0:.0f}s, fails {len(fails)}", flush=True)
    del df
x = pd.concat(rows, ignore_index=True); x["symbol"] = x.symbol.astype(str); x["date"] = x.date.astype(str)
assert not ((x.date >= "2024-11-01") & (x.date <= "2025-02-28")).any()
x.to_parquet(f"{D}/bt_trades_{SHARD}.parquet", index=False)
json.dump({"skipped": skipped, "failed": fails, "runnable": sorted(set(mods) - set(fails)), "secs": TT}, open(f"{D}/bt_status_{SHARD}.json", "w"), indent=1)
print(len(x), x.setup.nunique(), "setups with trades")
