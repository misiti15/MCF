"""Score the SX trades: per config stats per split, RANDOM, precision vs base, capture of top-25 moves, live catalogue
capture lift, finalists (FIT-only choice), admission tier. Educational only - not financial advice."""
import sys, json, math
from pathlib import Path
import numpy as np, pandas as pd
PACK = Path(sys.argv[1]); OUT = Path(sys.argv[2])
CFG = {c["id"]: c for c in json.load(open(OUT / "configs.json"))}
T = pd.read_csv(OUT / "trades.csv.gz"); R = pd.read_csv(OUT / "random.csv.gz"); RP = pd.read_csv(OUT / "random_post.csv.gz")
sp = lambda d: "FIT" if d < "2025-09-01" else ("VALIDATE" if d <= "2026-10-31" else "LIVE_OOS")
for x in (T, R, RP):
    x["split"] = x.date.map(sp)
NS = {"FIT": 149, "VALIDATE": 294, "LIVE_OOS": 23}
BASE = {"FIT": 0.0318, "VALIDATE": 0.0264, "LIVE_OOS": 0.0246}


def stats(x, ns):
    if not len(x):
        return dict(n=0)
    d = x.groupby("date").r.agg(["sum", "mean", "size"]); tot = x.r.sum(); best = d["sum"].idxmax(); top2 = d["sum"].nlargest(2).index
    wo = x[x.date != best].r.mean() if len(d) > 1 else np.nan
    wo2 = x[~x.date.isin(top2)].r.mean() if len(d) > 2 else np.nan
    t = d["mean"].mean() / (d["mean"].std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 and d["mean"].std(ddof=1) > 0 else np.nan
    return dict(n=int(len(x)), sess=int(len(d)), avg=round(x.r.mean(), 4), wo_best=round(wo, 4),
                best_share=round(d["sum"].max() / tot, 3) if tot > 0 else None, wo_top2=round(wo2, 4), day_t=round(t, 2),
                tot=round(tot, 1), r_per_sess=round(tot / ns, 3))


# selection labels
P = pd.read_csv(PACK / "precursors.csv.gz", usecols=["symbol", "date", "liquid", "top25_long_h90", "top25_long_rod", "top25_short_h90", "top25_short_rod"])
BM = pd.read_csv(PACK / "big_moves.csv.gz", usecols=["date", "horizon", "side", "rank", "symbol", "extreme", "tradable"])
BM = BM[BM["rank"] <= 25]
n_moves = BM.groupby(["horizon", "date"]).size().reset_index(name="k")
n_moves["split"] = n_moves.date.map(sp)
NM = n_moves.groupby(["horizon", "split"]).k.sum().to_dict()
LC = pd.read_csv(PACK / "live_capture.csv")
LC = LC[LC.primary_set & (LC.date <= "2026-12-03") & (LC.date >= "2026-11-02")].copy()
LC["ext"] = LC.extreme.astype(str).str.replace(":", "").str[:4].apply(lambda s: int(s) if s.isdigit() else 9999)
LC["sd"] = LC.side.map({"long": "long", "short": "short", "L": "long", "S": "short", 1: "long", -1: "short"}).fillna(LC.side.astype(str))
live_total = len(LC); live_caught = int(LC.caught.sum())

rows = []
for cid, c in CFG.items():
    t = T[T.cfg == cid].copy(); r = R[R.cfg == cid]; rp = RP[RP.cfg == cid]
    side = c["side"]
    t = t.merge(P, on=["symbol", "date"], how="left")
    row = dict(id=cid, setup=c["setup"], side=side, geom=c["geom"])
    for s in NS:
        ts = t[t.split == s]
        row[s] = stats(ts, NS[s]); row[s + "_RND"] = stats(r[r.split == s], NS[s]); row[s + "_RNDPOST"] = stats(rp[rp.split == s], NS[s])
        if len(ts):
            row[s]["prec_h90"] = round(ts[f"top25_{side}_h90"].fillna(False).astype(bool).mean(), 4)
            row[s]["prec_rod"] = round(ts[f"top25_{side}_rod"].fillna(False).astype(bool).mean(), 4)
            row[s]["lift_rod"] = round(row[s]["prec_rod"] / BASE[s], 2); row[s]["lift_h90"] = round(row[s]["prec_h90"] / BASE[s], 2)
            row[s]["per_sess"] = round(len(ts) / NS[s], 2)
        for hz in ("h90", "rod"):
            b = BM[(BM.horizon == hz) & (BM.side == side) & (BM.date.map(sp) == s)]
            j = b.merge(t[t.split == s][["symbol", "date", "tod"]], on=["symbol", "date"], how="inner")
            caught = int((j.tod < j.extreme).sum())
            row.setdefault(s, {})[f"cap_{hz}"] = round(caught / max(1, len(b)), 4)
            row[s][f"capn_{hz}"] = caught
            if len(ts): row[s][f"fwdprec_{hz}"] = round(caught / len(ts), 4); row[s][f"fwdlift_{hz}"] = round(caught / len(ts) / BASE[s], 2)
    # live catalogue (11-02..12-03): moves the rule would be in, right side, entry before the live extreme
    lt = t[t.date >= "2026-11-02"][["symbol", "date", "tod"]]
    j = LC[LC.sd == side].merge(lt, on=["symbol", "date"], how="inner")
    j = j[j.tod < j.ext]
    row["live_in"] = int(len(j)); row["live_extra"] = int((~j.caught.astype(bool)).sum())
    row["live_lift_pp"] = round(100 * row["live_extra"] / max(1, live_total), 2)
    comb = t[t.split != "LIVE_OOS"]; row["T1comb"] = stats(comb, 443)
    rows.append(row)
json.dump(dict(rows=rows, live_total=live_total, live_caught=live_caught, n_moves={f"{k[0]}|{k[1]}": int(v) for k, v in NM.items()}), open(OUT / "results.json", "w"), indent=1, default=str)

TREQ = round(math.sqrt(2 * math.log(60)), 2)


def tier(row):
    c, v, f = row["T1comb"], row["VALIDATE"], row["FIT"]
    if not c.get("n"):
        return "no trades"
    if (c["avg"] <= -0.05 and (c["day_t"] or 0) <= -2.0) or (f.get("avg", 0) < -0.03 and v.get("avg", 0) < -0.03):
        return "REALLY BAD"
    ok = (c["avg"] >= -0.0383 and v.get("avg", -9) >= -0.0464 and c["wo_best"] >= -0.0674 and v.get("wo_best", -9) >= -0.0781
          and c["r_per_sess"] >= -0.4862 and v.get("r_per_sess", -9) >= -0.5218 and v.get("n", 0) >= 20)
    return "MET on T1 (T2 not scorable)" if ok else "DEBATABLE"


def line(row):
    out = [f"{row['id']}"]
    for s in ("FIT", "VALIDATE", "LIVE_OOS"):
        x, rr = row[s], row[s + "_RND"]
        if x.get("n"):
            out.append(f"{s}: n {x['n']} ({x['per_sess']}/sess) avg {x['avg']:+.3f} w/o-best {x['wo_best']:+.3f} best-sh {x['best_share']} w/o-top2 {x['wo_top2']:+.3f} t {x['day_t']} | RND {rr.get('avg', float('nan')):+.3f} RNDpost {row[s + '_RNDPOST'].get('avg', float('nan')):+.3f} | prec rod {x['prec_rod']:.3f} ({x['lift_rod']}x) h90 {x['prec_h90']:.3f} ({x['lift_h90']}x) | cap rod {x['cap_rod']:.4f} h90 {x['cap_h90']:.4f} | fwdprec rod {x.get('fwdprec_rod',0):.3f} ({x.get('fwdlift_rod',0)}x)")
        else:
            out.append(f"{s}: n 0")
    out.append(f"T1comb avg {row['T1comb'].get('avg')} t {row['T1comb'].get('day_t')} | live in {row['live_in']} extra {row['live_extra']} (+{row['live_lift_pp']} pp) | {tier(row)}")
    return "\n   ".join(out)


for r_ in rows:
    r_["tier"] = tier(r_)
    print(line(r_))
print("\nFINALISTS (FIT avg R, FIT n >= 100):")
for s in ("SX1", "SX2", "SX3", "SX4"):
    cand = [r_ for r_ in rows if r_["setup"] == s and r_["FIT"].get("n", 0) >= 100]
    if not cand:
        print(s, "no config with FIT n >= 100"); continue
    b = max(cand, key=lambda r_: r_["FIT"]["avg"])
    v = b["VALIDATE"]
    sel = (b["FIT"]["lift_rod"] >= 2 or b["FIT"]["lift_h90"] >= 2) and (v.get("lift_rod", 0) >= 1.5 or v.get("lift_h90", 0) >= 1.5)
    edge = (v.get("avg", -1) > 0 and v.get("wo_best", -1) > 0 and (v.get("day_t") or 0) >= TREQ and b["FIT"]["avg"] > 0
            and b["FIT"]["avg"] > b["FIT_RNDPOST"].get("avg", 9) and v.get("avg", -1) > b["VALIDATE_RNDPOST"].get("avg", 9))
    print(s, "finalist", b["id"], "| SELECTION", "PASS" if sel else "FAIL", "| EDGE", "PASS" if edge else "FAIL", "|", b["tier"])
    json.dump(b, open(OUT / f"finalist_{s}.json", "w"), indent=1, default=str)
print("tiers:", pd.Series([r_["tier"] for r_ in rows]).value_counts().to_dict(), "t_req", TREQ, "live moves", live_total, "caught", live_caught)
