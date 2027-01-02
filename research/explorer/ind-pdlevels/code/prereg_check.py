"""I16 pre-registration critic check (BEFORE scoring). Educational only - not financial advice.
Input-against-input only: no label, forward return or R is printed, compared or used here.
  A. the 9 new readings of pdlib.pd_feats recomputed with plain Python loops written separately from pdlib.pd_loops: the prior-day
     levels and the daily ATR are rebuilt from the RAW 1-min bars (not from Hunch's 3-min panel), the bar values come from the panel;
  B. point in time: the 1-min data are cut after bar b's last minute, everything is rebuilt, and the reading at b must not change
     (bars with a trade only: Hunch never guesses or scores a no-trade bar);
  C. inputs only, all loaded sessions: today's high / low never equals the level by construction (level = prior session), NaN closes,
     no-trade bars, rn_side against v2's own d100 / on_round (float32 panel price against v2's float64 price), value sets of categories;
  D. if the pack exists: stored values against a fresh pd_feats on the FULL history of the name (not the chunk), NaN shares, sessions,
     ielib.Pack loads and Pack.folds yields the months (row counts only).
usage: MCF_ROOT=/home/user/mcf-code python prereg_check.py [BARS1_DIR] [PACK_DIR]     (1 core)"""
import json, os, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from mcf.hunch import data as D, v2 as V
from mcf.data.bars import close_min
from pdlib import PD, PD_OWN, PD15, PD_CAT, LEV, pd_feats
warnings.simplefilter("ignore")
B1 = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/user/ie/bars1"); PACK = Path(sys.argv[2] if len(sys.argv) > 2 else "/home/user/ie/pack")
NAMES = ["AAPL", "SPY", "RWM"]                       # large, index, thin (many no-trade bars)
DAYS = ["2026-12-24", "2026-12-28", "2026-12-31"]    # a 13:00 half day, the session right after it (its levels come from the half day), the newest
NSESS = 30                                           # sessions loaded (build.py warms up with 24)
G0, G1 = D.GUESS_FIRST, D.GUESS_LAST
nan = float("nan"); bad = 0


def load(s, nsess=NSESS):
    x = pd.read_parquet(B1 / f"{s}.parquet").astype(float); assert x.index[0] > pd.Timestamp("2025-03-01", tz=D.TZ)
    if nsess is None: return x
    days = sorted(set(x.index.strftime("%Y-%m-%d")))[-nsess:]; return x[x.index >= pd.Timestamp(days[0], tz=D.TZ)]


def panel(m):
    """one symbol's Hunch panel rows as build.py hands them to pd_feats (build_panel: own_features(bars3), float32 prices)"""
    f = D.own_features(D.bars3(m, close_min)); f["date"] = f.date.astype(str)
    for k in ("o", "h", "l", "c", "atr"): f[k] = f[k].astype(np.float32)
    return f[["date", "b", "o", "h", "l", "c", "atr", "filled"]].reset_index(drop=True)


def clip(x, lo, hi): return x if x != x else max(lo, min(hi, x))


def loops(m, p):
    """levels from the raw 1-min bars (RTH minutes before the session's close only), readings bar by bar; aligned with p"""
    idx = m.index.tz_convert(D.TZ); f32 = lambda x: float(np.float32(x)); sess = {}; order = []
    for d, mi, h, l, c in zip(idx.strftime("%Y-%m-%d"), idx.hour * 60 + idx.minute - 570, m.high, m.low, m.close):
        if mi < 0 or mi >= close_min(d) - 570: continue                     # pre-market, after-hours and post-half-day-close prints never count
        if d not in sess: sess[d] = [f32(h), f32(l), f32(c)]; order.append(d)
        else: s = sess[d]; s[0] = max(s[0], f32(h)); s[1] = min(s[1], f32(l)); s[2] = f32(c)
    assert order == sorted(order); lev = {}; trs = []
    for k, d in enumerate(order):
        H, Lo, C = sess[order[k - 1]] if k else (nan, nan, nan)
        lev[d] = (H, Lo, C, sum(trs[-14:]) / 14 if len(trs) >= 14 else nan)  # all four from sessions BEFORE d
        hi, lo, _ = sess[d]; trs.append(hi - lo if C != C else max(hi - lo, abs(hi - C), abs(lo - C)))
    out = []; pday = None; st = []; pdol = None
    for d, b, c, h, l, a in zip(p.date, p.b, p.c, p.h, p.l, p.atr):
        c, h, l, a = float(c), float(h), float(l), float(a)
        if d != pday: st = []; pdol = None; pday = d
        H, Lo, C, DA = lev[d]; r = dict.fromkeys(PD, nan)
        if a != a or a == 0: a = nan
        if H == H:
            if H > Lo: r["pd_pos"] = clip((c - Lo) / (H - Lo), -5, 6)
            r["pdc_atr"] = clip((c - C) / a, -20, 20); r["pd_near"] = clip(min(abs(c - H), abs(c - Lo)) / a, 0, 20)
            s = 1 if c > H else -1 if c < Lo else 0
            r["pd_zone"] = 2.0 * s if s else (1.0 if c >= (H + Lo) / 2 else -1.0)
            if len(st) >= 3:
                if s == 1: v = 1.0 if min(st[-3:]) < 1 else 0.0               # above now, and one of the 3 closes before was not
                elif s == -1: v = -1.0 if max(st[-3:]) > -1 else 0.0
                elif st[-1] != 0: v = 2.0 * st[-1]                           # back inside 1 bar after a close beyond
                else: v = 2.0 * st[-2]                                       # ... or 2 bars after (0 if that was inside too)
                r["pd_break"] = v
            st.append(s); tu = h >= H and c < H; td = l <= Lo and c > Lo; r["pd_touch"] = 0.0 if tu == td else (1.0 if tu else -1.0)
        step = 5.0 if c >= 100 else 1.0 if c >= 20 else 0.5; k = c / step; near = min(abs(c - np.floor(k) * step), abs(c - np.ceil(k) * step))
        if DA == DA and DA > 0: r["rn_atr"] = clip(near / DA, 0, 5)
        cents = round(c * 100); m100 = cents % 100;                        # Python round = half to even, v2's own rule (numpy round)
        r["rn_side"] = float(m100 if m100 <= 50 else m100 - 100); dol = cents // 100
        if pdol is not None: r["rn_cross"] = float((dol > pdol) - (dol < pdol))
        pdol = dol; out.append(r)
    return pd.DataFrame(out, index=p.index)[PD], lev


def eq(a, b, tol=1e-9):
    a, b = np.asarray(a, float), np.asarray(b, float); k = np.isfinite(a) & np.isfinite(b)
    return int((np.isnan(a) != np.isnan(b)).sum()), (float(np.abs(a[k] - b[k]).max()) if k.any() else 0.0), int((np.abs(a[k] - b[k]) > tol).sum())


print("I16 critic check (inputs only). names:", NAMES, "| sessions checked:", DAYS, "| sessions loaded:", NSESS)
for s in NAMES:
    m = load(s); p = panel(m); v = pd_feats(m, p, close_min, D.TZ); lp, lev = loops(m, p); k = p.date.isin(DAYS).to_numpy(); msg = []
    assert all(d in set(p.date) for d in DAYS), "a checked session is missing"
    for c in PD:                                                                 # A
        nn, mx, nb = eq(v[c][k], lp[c][k], 1e-6); bad += nn + nb; msg.append(f"{c} {nn}/{mx:.1e}")
    print(f"{s:5s} A loops (levels from raw 1-min) vs pd_feats, {int(k.sum())} bars (NaN mismatches / largest diff): " + "; ".join(msg))
    L = np.array([lev[d] for d in p.date]); nn = [eq(v[q], L[:, j], 0) for j, q in enumerate(LEV)]; e = sum(a + c for a, _, c in nn); bad += e
    days = sorted(set(p.date)); today = p.groupby("date").agg(h=("h", "max"), l=("l", "min")); prev = today.shift(1)
    e2 = int((v.PDH.to_numpy() != p.date.map(prev.h).to_numpy())[p.date != days[0]].sum() + (v.PDL.to_numpy() != p.date.map(prev.l).to_numpy())[p.date != days[0]].sum()); bad += e2
    same = float((v.PDH.to_numpy() == p.date.map(today.h).to_numpy()).mean())
    print(f"{s:5s}   levels PDH/PDL/PDC/DATR vs raw 1-min, all {len(days)} sessions: mismatches {e}; level = PRIOR session's high / low on every row: {e2 == 0}"
          f" (rows where it also equals TODAY's full-session high: {same:.4f}); half day {DAYS[0]}: {int((p.date == DAYS[0]).sum())} bars, last bar b={int(p.b[p.date == DAYS[0]].max())}")
    # B. point in time on bars with a trade
    rs = np.random.RandomState(1); nd = 0; mxd = 0.0; nc = 0
    for d in DAYS:
        bb = p.b[(p.date == d) & (p.filled == 0) & (p.b >= G0) & (p.b <= G1)].to_numpy()
        for b in sorted(rs.choice(bb, min(13, len(bb)), replace=False)):
            end = pd.Timestamp(d, tz=D.TZ) + pd.Timedelta(minutes=570 + 3 * (int(b) + 1)); mc = m[m.index < end]; pc = panel(mc); vc = pd_feats(mc, pc, close_min, D.TZ)
            i0 = np.flatnonzero((p.date == d).to_numpy() & (p.b == b).to_numpy())[0]; i1 = np.flatnonzero((pc.date == d).to_numpy() & (pc.b == b).to_numpy())[0]
            assert i1 == len(pc) - 1 or pc.filled[i1 + 1:].all()                 # nothing traded after the cut
            a_, mx, c_ = eq(v.loc[i0, PD + ["m1c"] + LEV].to_numpy(float), vc.loc[i1, PD + ["m1c"] + LEV].to_numpy(float), 0); nd += a_ + c_; mxd = max(mxd, mx); nc += 1
    bad += nd; print(f"{s:5s} B point-in-time cut at {nc} traded bars: values changed {nd} (largest diff {mxd:.1e})")
    # C. inputs only, all loaded sessions
    g = ((p.b >= G0) & (p.b <= G1)).to_numpy(); tr = g & (p.filled == 0).to_numpy(); b3 = V.panel_bars3({s: m}, close_min); F = V.micro_features(b3, {s: m}); assert len(F) == len(p)
    lead = 0
    for d, q in p[g].groupby("date"): lead += int((q.filled.cumsum() == np.arange(1, len(q) + 1)).sum())
    dif = int((v.rn_side.abs().to_numpy() != F.d100.to_numpy())[tr].sum()); difr = int((((v.rn_side == 0) | (v.rn_side == 50)).to_numpy() != (F.on_round.to_numpy() == 1))[tr].sum())
    sub = float((np.abs(b3.c.to_numpy() * 100 - np.round(b3.c.to_numpy() * 100)) > 0.02)[tr].mean())     # float32 prices: 0.02 cent tolerance
    print(f"{s:5s} C guessable bars {int(g.sum())}, no-trade {int((g & ~tr).sum())} (before the session's first guessable trade: {lead}); NaN close {int(p.c.isna().sum())}; "
          f"|rn_side| != v2 d100 on traded bars: {dif}, on_round differs: {difr}; closes not on a whole cent: {sub:.4f}")
    print(f"{s:5s}   category values on traded guessable bars: " + "; ".join(f"{c} {sorted(pd.Series(v[c][tr]).dropna().unique().tolist())}" for c in PD_CAT if c in PD)
          + " | NaN share: " + ", ".join(f"{c} {v[c][tr].isna().mean():.3f}" for c in PD))

if (PACK / "meta.json").exists():                                               # D. the stored pack
    from ielib import Pack
    M = json.load(open(PACK / "meta.json")); dates = M["dates"]; sym = M["symbols"]; print(f"D pack: {len(dates)} sessions {dates[0]}..{dates[-1]}, {len(sym)} names, keys {sorted(M)}")
    assert M["pd"] == PD and M["pd15"] == PD15 and M["pd_cat"] == PD_CAT and M["nolev"] == PD_OWN
    for s in NAMES + ["CRWV"]:                                                   # CRWV: listed 2025-03-28 (short history at the pack's start)
        m = load(s, None); p = panel(m); v = pd_feats(m, p, close_min, D.TZ); F = V.micro_features(V.panel_bars3({s: m}, close_min), {s: m}); j = sym.index(s)
        dd = DAYS if s != "CRWV" else dates[:3]; msg = []
        for c in PD15:
            src = v[c] if c in PD else (F[c] if c in F else D.own_features(D.bars3(m, close_min))[c].clip(-20, 20))
            st = np.load(PACK / f"{c}.npy", mmap_mode="r"); a = []; b_ = []
            for d in dd:
                q = ((p.date == d) & (p.b >= G0) & (p.b <= G1) & (p.filled == 0)).to_numpy(); a.append(np.asarray(st[dates.index(d), p.b[q].to_numpy() - G0, j], float)); b_.append(np.asarray(src, float)[q])
            a, b_ = np.concatenate(a), np.concatenate(b_); kk = np.isfinite(a) & np.isfinite(b_); nn = int((np.isnan(a) != np.isnan(b_)).sum())
            rel = float((np.abs(a[kk] - b_[kk]) / np.maximum(np.abs(b_[kk]), 1e-3)).max()) if kk.any() else 0.0; ex = c in PD_CAT or c in ("d100", "rn_side")
            nb = int((a[kk] != b_[kk]).sum()) if ex else int((np.abs(a[kk] - b_[kk]) > 2e-3 * np.maximum(np.abs(b_[kk]), 1) + 2e-3).sum()); bad += nn + nb
            msg.append(f"{c} {nn}/{nb if ex else format(rel, '.1e')}")
        print(f"D {s:5s} stored vs fresh full-history values, sessions {dd}, {len(a)} traded bars (NaN mismatches / exact mismatches or largest relative diff): " + "; ".join(msg))
    pk = Pack(PACK); i = pk.valid; print(f"D ielib.Pack loads: grid {pk.shape}, rows with a trade at b and b+1: {len(i):,}; NaN share on those rows: " + ", ".join(f"{c} {np.isnan(pk.f(c, i)).mean():.4f}" for c in PD15))
    print("D category values stored: " + "; ".join(f"{c} {np.unique(pk.f(c, i)[np.isfinite(pk.f(c, i))]).tolist()}" for c in PD_CAT))
    x, y = pk.f("rn_side", i), pk.f("d100", i); print(f"D |rn_side| != d100 on {int((np.abs(x) != y).sum()):,} of {len(i):,} rows ({(np.abs(x) != y).mean():.5f})")
    fo = [(mo, len(a), len(b)) for mo, a, b in pk.folds()]; print(f"D Pack.folds: {len(fo)} months {fo[0][0]}..{fo[-1][0]}; train rows {min(a for _, a, _ in fo):,}..{max(a for _, a, _ in fo):,}; test rows {min(b for _, _, b in fo):,}..{max(b for _, _, b in fo):,}")
    per = pd.Series(np.bincount(pk.dayof(i), minlength=len(dates)), index=dates); print(f"D rows per session: min {per.min():,} ({per.idxmin()}), median {int(per.median()):,}, max {per.max():,}; sessions with fewer than 15,000 rows: {per[per < 15000].to_dict()}")
    bad += len(fo) != 16
else: print("D pack not built yet: skipped")
print("CRITIC CHECK", "OK: 0 mismatches" if bad == 0 else f"FAILED: {bad} mismatches")
