"""UPDAY-1218 Study A: opening-period / prior-close states -> what SPY/QQQ do AFTER the decision time.
Market-only statistics (no setup R, no trade simulator). Pre-registered in PREREG.md. Educational only."""
import sys, math
from pathlib import Path
import numpy as np, pandas as pd, yaml
CODE = Path(sys.argv[1]); DATA = Path(sys.argv[2]); OUT = Path(sys.argv[3])
sys.path.insert(0, str(CODE))
from mcf.hunch import data as HD
from mcf import costs as MC
LO, HI = pd.Timestamp("2024-11-01", tz="America/New_York"), pd.Timestamp("2025-03-01", tz="America/New_York")
SRC = "/tmp/claude-0/s/804116598332/scratchpad/"
def load(sym):
    t3 = HD.load_1min(sym, SRC + "bench_cache/t3/cache/1Min"); t3 = t3[t3.index < "2022-10-01"]
    t2 = HD.load_1min(sym, SRC + "bench_cache/t2/cache/1Min")
    ch = HD.load_1min(sym, SRC + "wbt/root/data/cache_hist/1Min"); ch = ch[ch.index >= "2024-09-14"]
    ex = pd.read_parquet(DATA / f"{sym}_1m_extra.parquet")
    df = pd.concat([ex[ex.index < "2020-10-01"], t3, t2, ch, ex[ex.index >= "2026-12-04"]])
    df = df[~df.index.duplicated()].sort_index()
    assert not ((df.index >= LO) & (df.index < HI)).any()
    return df
def divfac(sym):
    s = pd.read_parquet(DATA / f"{sym}_1d_split.parquet").close; a = pd.read_parquet(DATA / f"{sym}_1d_all.parquet").close
    r = (a / s); r.index = r.index.strftime("%Y-%m-%d"); return r
def period(d):
    if d < "2020-10-01": return "HIST"
    if d < "2026-01-01": return "TRAIN"
    if d < "2026-10-06": return "VALID"
    return "FWD"
NM = 390
def days_table(sym):
    df = load(sym); r = divfac(sym)
    m = (df.index.hour * 60 + df.index.minute).values - 570
    keep = (m >= 0) & (m < NM); df = df[keep]; m = m[keep]
    d = df.index.strftime("%Y-%m-%d").values
    rows, prev = [], None
    for day in pd.unique(d):
        k = d == day; mm = m[k]
        C = np.full(NM, np.nan); C[mm] = df.close.values[k]; C = pd.Series(C).ffill().values
        Hh = np.full(NM, np.nan); Hh[mm] = df.high.values[k]; Ll = np.full(NM, np.nan); Ll[mm] = df.low.values[k]
        tp = (df.high.values[k] + df.low.values[k] + df.close.values[k]) / 3; v = df.volume.values[k]
        TPV = np.zeros(NM); V = np.zeros(NM); TPV[mm] = tp * v; V[mm] = v
        vw = np.cumsum(TPV) / np.maximum(np.cumsum(V), 1)
        last = int(mm.max()); first = int(mm.min())
        cur = (day, C[last])
        pv = prev; prev = cur
        if pv is None or last < 385 or first != 0 or np.isnan(C[0]): continue
        # previous session must be the adjacent one in the data (locked gap / missing days -> skip)
        if (pd.Timestamp(day) - pd.Timestamp(pv[0])).days > 5: continue
        if pv[0] not in r.index or day not in r.index: continue
        pc = pv[1] * r[pv[0]] / r[day]
        rows.append(dict(date=day, o=float(df.open.values[k][0]), pc=pc, C=C, H=Hh, L=Ll, VW=vw))
    return rows
UPS = {  # id -> (T minute index of the bar whose close = price at T, condition fn(row, sign))
}
def P(row, t):  # price known at clock T (minutes after 09:30): close of bar starting T-1
    return row["C"][t - 1]
def mk(sign):
    s = sign
    gt = lambda a, b: (a - b) * s > 0
    return {
        "GAP0": (20, lambda R: gt(R["o"], R["pc"])),
        "GAP25": (20, lambda R: (R["o"] / R["pc"] - 1) * s >= 0.0025),
        "GAP50": (20, lambda R: (R["o"] / R["pc"] - 1) * s >= 0.005),
        "ALL30": (30, lambda R: bool(np.all((R["C"][:30] - R["pc"]) * s > 0))),
        "ALL45": (45, lambda R: bool(np.all((R["C"][:45] - R["pc"]) * s > 0))),
        "ALL60": (60, lambda R: bool(np.all((R["C"][:60] - R["pc"]) * s > 0))),
        "AT1000": (30, lambda R: gt(P(R, 30), R["pc"])),
        "AT1020": (50, lambda R: gt(P(R, 50), R["pc"])),
        "AT1030": (60, lambda R: gt(P(R, 60), R["pc"])),
        "OPN30": (30, lambda R: bool(np.all((R["C"][:30] - R["o"]) * s > 0))),
        "OPN45": (45, lambda R: bool(np.all((R["C"][:45] - R["o"]) * s > 0))),
        "OPN60": (60, lambda R: bool(np.all((R["C"][:60] - R["o"]) * s > 0))),
        "PCVW": (30, lambda R: gt(P(R, 30), R["pc"]) and gt(P(R, 30), R["VW"][29])),
        "GAPHOLD": (30, lambda R: (R["o"] / R["pc"] - 1) * s >= 0.0025 and bool(np.all((R["C"][:30] - R["pc"]) * s > 0))),
        "ANY30": (30, lambda R: bool(np.nanmax(R["H"][:30]) > R["pc"]) if s > 0 else bool(np.nanmin(R["L"][:30]) < R["pc"])),
    }
def welch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or len(b) < 3: return np.nan
    se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)); return (a.mean() - b.mean()) / se if se > 0 else np.nan
def t0(a):
    a = np.asarray(a, float); return a.mean() / (a.std(ddof=1) / math.sqrt(len(a))) if len(a) > 2 and a.std() > 0 else np.nan
def main():
    cfg = yaml.safe_load(open(CODE / "config/default.yaml")); model = MC.live_model(cfg)
    px = 600.0; q = 100
    cst = MC.lot_costs(1, px, q, [(q, px, "flatten")], None, "2026-12-01", model)["total"]
    cost_bp = cst / (px * q) * 1e4
    out, obs = [], []
    for sym in ["SPY", "QQQ"]:
        rows = days_table(sym)
        print(sym, len(rows), "days", rows[0]["date"], rows[-1]["date"], file=sys.stderr)
        for side, sign in (("UP", 1), ("DOWN", -1)):
            for sid, (T, fn) in mk(sign).items():
                for R in rows:
                    pT = P(R, T); cl = R["C"][389]
                    obs.append(dict(sym=sym, side=side, state=sid, T=T, date=R["date"], per=period(R["date"]),
                                    on=bool(fn(R)), r_close=(cl / pT - 1) * 1e4, r60=(P(R, T + 60) / pT - 1) * 1e4,
                                    r120=(P(R, T + 120) / pT - 1) * 1e4, up_close=cl > pT, cl_gt_pc=cl > R["pc"]))
    ob = pd.DataFrame(obs); ob.to_csv(OUT / "obs.csv.gz", index=False, compression="gzip")
    for (sym, side, sid), g in ob.groupby(["sym", "side", "state"], sort=False):
        sg = 1 if side == "UP" else -1
        for per in ["IS", "HIST", "TRAIN", "VALID", "FWD", "ALL"]:
            gg = g if per == "ALL" else (g[g.per.isin(["HIST", "TRAIN"])] if per == "IS" else g[g.per == per])
            on, off = gg[gg.on], gg[~gg.on]
            rec = dict(sym=sym, side=side, state=sid, T=f"{9 + (30 + g['T'].iloc[0]) // 60}:{(30 + g['T'].iloc[0]) % 60:02d}",
                       period=per, days=len(gg), n_on=len(on), freq=len(on) / max(len(gg), 1))
            for h in ["r_close", "r60", "r120"]:
                rec[f"{h}_mean"] = on[h].mean(); rec[f"{h}_med"] = on[h].median(); rec[f"{h}_base"] = gg[h].mean()
                rec[f"{h}_diff"] = on[h].mean() - off[h].mean(); rec[f"{h}_t_diff"] = welch(on[h], off[h]); rec[f"{h}_t0"] = t0(on[h])
                rec[f"{h}_cont_t"] = sg * rec[f"{h}_t_diff"]
            rec["p_up_close"] = on.up_close.mean(); rec["p_up_close_base"] = gg.up_close.mean()
            rec["p_up_t_diff"] = welch(on.up_close.astype(float), off.up_close.astype(float))
            rec["p_close_gt_pc"] = on.cl_gt_pc.mean(); rec["p_close_gt_pc_base"] = gg.cl_gt_pc.mean()
            if len(on) > 2:
                x = on.r_close.values * sg; best = x.max(); tot = x.sum()
                rec["cont_bp_wo_best"] = (tot - best) / (len(x) - 1)
                rec["best_day_share"] = best / tot if tot > 0 else np.nan
            rec["cost_bp_lr8"] = cost_bp
            rec["cont_net_bp"] = sg * rec["r_close_mean"] - cost_bp
            out.append(rec)
    res = pd.DataFrame(out); res.to_csv(OUT / "results.csv", index=False, float_format="%.4f")
    print("cost_bp", cost_bp, file=sys.stderr)
main()
