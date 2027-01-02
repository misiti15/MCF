"""GW17 Part B step 3b: the hold / holdtr lab setups (mostly GEN). Same entry rules as bt.py; outcome from the Setup
Generator's existing 5-minute path engine (mcf.research.generator.data.sim over the frame rows + the 15:05-15:55 headtail
rows, flat at the 15:55 bar; SIMG geometry), costs 1c + 1 bp a side x tod entry multiplier, +2c on stops (cm = 1, the
lab-engine convention; the generator screen's x3 tier is not applied). Usage (code worktree): python bt_hold.py SCRATCH.
Educational only - not financial advice."""
import importlib.util, json, re, sys, time
import numpy as np, pandas as pd
sys.path.insert(0, "."); sys.path.insert(0, "/home/user/MCF/research/history2y")
from lib import load_month, months, LOCKED_MONTHS
from mcf.research import gates as G
from mcf.research.generator.data import sim, SIMG
HEADTAIL = "/home/user/MCF/research/bdi/cwt/test_b/data/headtail.parquet"
D = sys.argv[1]
S = json.load(open(f"{D}/setups.json"))
mods, skipped = {}, {}
for k, v in S.items():
    try:
        spec = importlib.util.spec_from_file_location("m_" + re.sub(r"\W", "_", k), v["module"])
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        geom = v.get("geom") or getattr(m, "GEOM", "t1s1")
        if geom not in ("hold", "holdtr") or v.get("prefilter") or v.get("r_atr_frac") not in (None, 0.25):
            continue
        w = v.get("window") or getattr(m, "WINDOW", None) or (950, 1500)
        mods[k] = dict(m=m, geom=geom, side=getattr(m, "SIDE"), lo=max(950, int(w[0])), hi=int(w[1]),
                       min_adv=float(v.get("min_adv") or getattr(m, "MIN_ADV", 0) or 0), syms=set(v["symbols"]) if v.get("symbols") else None)
    except Exception as e:
        skipped[k] = f"{type(e).__name__}: {e}"
print("hold setups", len(mods), flush=True)
rows, fails, t0 = [], {}, time.time()
for mo in months():
    assert mo not in LOCKED_MONTHS
    df = load_month(mo, context=True); df["symbol"] = df["symbol"].astype(str)
    a = pd.Timestamp(mo + "-01")
    ht = pd.read_parquet(HEADTAIL, columns=["symbol", "date", "tod", "h", "l", "c"], filters=[("date", ">=", a), ("date", "<", a + pd.offsets.MonthBegin(1))])
    ht["symbol"] = ht["symbol"].astype(str); ht["date"] = pd.to_datetime(ht["date"]).dt.date
    ht = ht[ht["tod"] > 1500].merge(df[["symbol", "date"]].drop_duplicates(), on=["symbol", "date"], how="inner")
    P = pd.concat([pd.DataFrame({"symbol": df["symbol"], "date": df["date"], "tod": df["tod"].astype(np.int64), "h": df["high"].astype(float),
                                 "l": df["low"].astype(float), "c": df["close"].astype(float), "_fi": np.arange(len(df))}),
                   pd.DataFrame({"symbol": ht["symbol"], "date": ht["date"], "tod": ht["tod"].astype(np.int64), "h": ht["h"].astype(float),
                                 "l": ht["l"].astype(float), "c": ht["c"].astype(float), "_fi": -1})], ignore_index=True)
    P = P.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    sc, dc = pd.factorize(P["symbol"].to_numpy())[0], pd.factorize(P["date"].to_numpy())[0]
    new = np.r_[True, (sc[1:] != sc[:-1]) | (dc[1:] != dc[:-1])]
    last = np.r_[np.flatnonzero(new)[1:] - 1, len(P) - 1]
    dend = last[np.cumsum(new) - 1].astype(np.int64)
    fi = P["_fi"].to_numpy(); f2P = np.full(len(df), -1, np.int64); f2P[fi[fi >= 0]] = np.flatnonzero(fi >= 0)
    ph, pl, pc, pt = P["h"].to_numpy(float), P["l"].to_numpy(float), P["c"].to_numpy(float), P["tod"].to_numpy(np.int64)
    tod, adv, sym = df["tod"].to_numpy(), df["adv20"].fillna(0).to_numpy(), df["symbol"].to_numpy()
    close, atr = df["close"].to_numpy(float), df["atr_d"].to_numpy(float)
    for k, s in mods.items():
        if k in fails:
            continue
        try:
            base = (tod >= s["lo"]) & (tod <= s["hi"]) & (adv >= s["min_adv"]) & (atr > 0)
            if s["syms"] is not None:
                base &= np.isin(sym, list(s["syms"]))
            with np.errstate(invalid="ignore", divide="ignore"):
                mk = np.asarray(s["m"].mask(df), bool) & base
            idx = G.first_per_symbol_day(sym, df["date"].to_numpy(), mk)
            if not len(idx):
                continue
            up, dn, trr, tra = SIMG[s["geom"]]
            r = sim(ph, pl, pc, pt, dend, f2P[idx], 0.25 * atr[idx], np.ones(len(idx)), 1 if s["side"] == "long" else -1, up, dn, trr, tra)
            rows.append(pd.DataFrame({"date": df["date"].to_numpy()[idx], "symbol": sym[idx], "tod": tod[idx], "r": r.astype(float),
                                      "close": close[idx], "atr_d": atr[idx], "adv20": adv[idx], "setup": k, "side": s["side"], "geom": s["geom"]}))
        except Exception as e:
            fails[k] = f"{type(e).__name__}: {str(e)[:120]}"
    print(f"{mo} {time.time() - t0:.0f}s fails {len(fails)}", flush=True)
    del df, P, ht
x = pd.concat(rows, ignore_index=True); x["symbol"] = x.symbol.astype(str); x["date"] = x.date.astype(str)
x = x[np.isfinite(x.r)]
assert not ((x.date >= "2024-11-01") & (x.date <= "2025-02-28")).any()
x.to_parquet(f"{D}/bt_trades_hold.parquet", index=False)
json.dump({"skipped": skipped, "failed": fails, "runnable": sorted(set(mods) - set(fails))}, open(f"{D}/bt_status_hold.json", "w"), indent=1)
print(len(x), x.setup.nunique())
