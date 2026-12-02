"""ROUND 12 (information-only re-score, no tuning): every FROZEN steady_1201 row whose committed per-trade table allows
it is re-scored under the round-11 PROPOSED non-spread cost models (round11/out/params11.json), next to LIVE-L as
originally scored. Signals, selection, fills, exits and days are untouched; only the cost per trade changes.

Cost views (bps of stock notional per round trip unless stated; A = allowance):
  LIVE-L    as scored (rounds 6/8/9/10: real spread + fixed LR8 items + b x w;  rounds 4/7: a/w + b, no separate spread).
  P11-pt    A = 0.257 bps  (paper fills vs the touch, point estimates)          } PROPOSAL ONLY - not approved,
  P11-hi    A = 16.09 bps  (upper exc CIs + 2 x sqrt-impact at a $25k order)    } mcf/costs.py and LIVE-L unchanged.
  Rounds 6/8/9/10: cost = LIVE-L fixed items (1 bp cushion, max(1 bp, $0.01) exit, SEC/TAF/CAT, 1.2 bp short borrow)
    + A, replacing b x w; spread still paid at the real quotes as scored. Round 10 path exits (TR*/ST rules, exit
    before 15:55) add 5 bps stop slip. R10C's hedge leg: its b x w is replaced by A x 1 (ratio unknown in the
    committed table; ratio is clipped to [0, 2], so this is approximate).
  Rounds 4/7 (no separate spread in LIVE-L): cost = the committed 'LR8 + spread' view (nS: LR8 2026 fees, 1 bp entry
    cushion, max(1 bp,$0.01) market exit / max($0.02, 4 bps) stop exit, half the median quoted spread per symbol on
    each market-taking side from the live journals 10-06..12-01, none on a filled passive entry, 1.2 bp borrow) + A
    + 3 bps on stop exits (upper bound of the top-up from LR8's 4 bp stop item to P11's max(1 bp,$0.01) + 5 bps).
    The spread is a per-symbol median, not the NBBO at the trade (approximate).
Controls: round 6 random-side control recomputed exactly (same 200 draws, seed 0) under each cost view. Rounds 4/7/8/9/10:
the scored control p95 shifted by the row's own mean cost change per trade (approximate; their random books / random
entries need feature frames or quote caches that were not committed).
Deflated Sharpe: Bailey & Lopez de Prado (r6lib.deflated_sharpe), daily series, N = 3,133,615 trials (cumulative
after round 10; round 11 and this round add 0).
Usage: python rescore12.py   (reads committed files only; writes out/rescore12.json).
Educational only - not financial advice."""
import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
S = HERE.parent
sys.path.insert(0, str(S / "round6"))
import r6lib as R6  # noqa: E402

P = json.load(open(S / "round11/out/params11.json"))
MODELS = {"P11-pt": P["pt_rt_bps"], "P11-hi": P["hi_rt_bps"]}
N_TRIALS = 3_133_615
LOCK = ("2024-11-01", "2025-02-28")


def no_locked(d):
    d = pd.Series(list(d)).astype(str)
    assert not ((d >= LOCK[0]) & (d <= LOCK[1])).any(), "locked block row found"


def stats(T, days, col):
    """r6lib.dstats on a table with columns date, daytype, side and `col` (R)."""
    U = T.assign(gross=0.0, spread=0.0, cost=0.0, net=0.0, net_lr8=0.0, w=1.0)
    s = R6.dstats(U, days, col)
    for k in ("gross_bps", "spread_bps", "cost_bps", "net_bps", "net_lr8_bps", "w_bps"):
        s.pop(k, None)
    ds = T.groupby("date")[col].sum().reindex(sorted(days)).fillna(0.0)
    sd = ds.std(ddof=1)
    sr = float(ds.mean() / sd) if sd > 0 else float("nan")
    dsr, emax = R6.deflated_sharpe(sr, len(ds), N_TRIALS, skew=float(ds.skew()), kurt=float(ds.kurt() + 3))
    s.update(daily_sr=sr, dsr=dsr, emax_sr=emax, tot=float(ds.sum()))
    return s


def strict(s, p95):
    return R6.strict(s, p95)


def solid(s):
    b = {"R>0": s.get("r", -1) > 0, "t>=2": (s.get("t") or -9) >= 2.0,
         "green days>=55%": (s.get("green_days") or 0) >= 0.55, "green weeks>=60%": (s.get("green_weeks") or 0) >= 0.60,
         "Sharpe>=1.5": (s.get("sharpe") or -9) >= 1.5}
    return b, all(b.values())


def days_of(*files, split=None):
    out = set()
    for f in files:
        T = pd.read_csv(f, usecols=lambda c: c in ("date", "split"))
        if split is not None and "split" in T:
            T = T[T.split == split]
        out |= set(T.date)
    return sorted(out)


DAYS = {"CHECK": days_of(*[S / f"round{r}/out/trades_CHECK.csv.gz" for r in (7, 9, 10)]),
        "T2_r4r7": days_of(S / "round7/out/trades_T2.csv.gz"),
        "T2_r9r10": days_of(S / "round9/out/trades_T2.csv.gz", S / "round10/out/trades_T2.csv.gz")}
D6 = json.load(open(S / "round6/out/days.json")); D8 = json.load(open(S / "round8/out/days.json"))
for v in list(DAYS.values()) + [D6["CHECK"], D6["T2"], D8["CHECK"], D8["T2"]]:
    no_locked(v)


def rows():
    """yield (round, cfg, split, T(date, daytype, side, R_live, R_<model>...), days, control dict, orig dict)."""
    # ---- round 4 / round 7 (full LIVE-L a/w + b; no separate spread)
    r4 = pd.read_csv(S / "round4/out/trades.csv.gz"); res4 = json.load(open(S / "round4/out/results.json"))
    res7 = json.load(open(S / "round7/out/results.json"))["splits"]
    for rnd, tabs in (("round4", None), ("round7", None)):
        for sp in ("CHECK", "T2"):
            T0 = r4[r4.split == sp] if rnd == "round4" else pd.read_csv(S / f"round7/out/trades_{sp}.csv.gz")
            key = "cfg" if rnd == "round4" else "config"
            for cfg in sorted(T0[key].unique()):
                T = T0[T0[key] == cfg]
                res = res4[f"{cfg}|{sp}"] if rnd == "round4" else res7[sp][cfg]
                U = pd.DataFrame({"date": T.date, "daytype": T.daytype, "side": np.where(T.dir == "L", 1, -1),
                                  "R_live": T.n})
                stop = (T.kind.to_numpy() == 1)
                for m, A in MODELS.items():
                    U[f"R_{m}"] = T.nS.to_numpy() - (A + 3.0 * stop) / T.w.to_numpy()
                U["w"] = T.w.to_numpy()
                yield (rnd, cfg, sp, U.reset_index(drop=True), DAYS["CHECK"] if sp == "CHECK" else DAYS["T2_r4r7"],
                       {"kind": "approx", "p95": res["ctrl_p95"], "what": "random balanced books p95 + own cost shift"},
                       res["stats"])
    # ---- round 6 (real spread + fixed + b x w; R6.trades layout)
    r6 = pd.read_csv(S / "round6/out/trades.csv.gz"); res6 = json.load(open(S / "round6/out/results.json"))["splits"]
    for sp in ("CHECK", "T2"):
        for cfg in sorted(r6.config.unique()):
            T = r6[(r6.split == sp) & (r6.config == cfg)].reset_index(drop=True)
            bw = (T.net_lr8 - T.net).to_numpy(); fixed = T.cost.to_numpy() - bw
            U = pd.DataFrame({"date": T.date, "daytype": T.daytype, "side": T.side, "R_live": T.R, "w": T.w})
            tabs = {"live": T}
            for m, A in MODELS.items():
                c = fixed + A
                V = T.assign(cost=c, net=T.net + T.cost - c); V["R"] = V.net / V.w
                U[f"R_{m}"] = V.R.to_numpy(); tabs[m] = V
            yield ("round6", cfg, sp, U, D6[sp], {"kind": "exact", "tabs": tabs, "what": "random-side control (200, seed 0)"},
                   res6[sp][cfg])
    # ---- round 8 (spread inside the tick simulation + fixed + b x w; filled orders only)
    for sp in ("CHECK", "T2"):
        T0 = pd.read_csv(S / f"round8/out/trades_{sp}.csv.gz"); res8 = json.load(open(S / f"round8/out/results_{sp}.json"))["configs"]
        for cfg in sorted(T0.cfg.unique()):
            T = T0[(T0.cfg == cfg) & T0.filled].reset_index(drop=True)
            bw = R6.bterm(T.px.to_numpy()) * T.w.to_numpy(); fixed = T.cost.to_numpy() - bw
            U = pd.DataFrame({"date": T.date, "daytype": T.daytype, "side": T.side, "R_live": T.R, "w": T.w})
            for m, A in MODELS.items():
                U[f"R_{m}"] = (T.net.to_numpy() + T.cost.to_numpy() - (fixed + A)) / T.w.to_numpy()
            yield ("round8", cfg, sp, U, D8[sp], {"kind": "approx", "p95": res8[cfg]["sign_ctrl_p95"],
                                                  "what": "random-side control p95 + own cost shift"}, res8[cfg]["N"])
    # ---- rounds 9 / 10 (real NBBO spread + fixed + b x w)
    for rnd in ("round9", "round10"):
        for sp in ("CHECK", "T2"):
            T0 = pd.read_csv(S / f"{rnd}/out/trades_{sp}.csv.gz"); res = json.load(open(S / f"{rnd}/out/results_{sp}.json"))["configs"]
            for cfg in sorted(T0.cfg.unique()):
                T = T0[T0.cfg == cfg].reset_index(drop=True)
                bw_all = (T.net_lr8 - T.net).to_numpy()              # stock b x w (+ ratio x hedge b x w for R10C)
                bw_stock = R6.bterm(T.px.to_numpy()) * T.w.to_numpy()
                hedged = np.abs(bw_all - bw_stock) > 1e-3
                rule = res[cfg]["cfg"].get("rule", "")
                path = rule.startswith("TR") or rule in ("ST", "VW", "VWTR2")
                slip = np.where(path & (T.x.to_numpy() < 385), 5.0, 0.0) if "x" in T else np.zeros(len(T))
                U = pd.DataFrame({"date": T.date, "daytype": T.daytype, "side": T.side, "R_live": T.R, "w": T.w})
                for m, A in MODELS.items():
                    extra = A * (1 + hedged) + slip
                    U[f"R_{m}"] = (T.net.to_numpy() + bw_all - extra) / T.w.to_numpy()
                yield (rnd, cfg, sp, U, DAYS["CHECK"] if sp == "CHECK" else DAYS["T2_r9r10"],
                       {"kind": "approx", "p95": res[cfg]["rand_entry_p95"], "what": "random-entry p95 + own cost shift"},
                       res[cfg]["stats"])


OUT = {}
for rnd, cfg, sp, U, days, ctrl, orig in rows():
    no_locked(U.date)
    rec = {"n": int(len(U)), "days": len(days), "w_med_bps": float(U.w.median()), "control": ctrl["what"],
           "control_kind": ctrl["kind"]}
    for m in ("live", "P11-pt", "P11-hi"):
        col = "R_live" if m == "live" else f"R_{m}"
        s = stats(U, days, col)
        if ctrl["kind"] == "exact":
            tab = ctrl["tabs"][m]
            p95 = R6.sign_control(tab)
        else:
            p95 = ctrl["p95"] + float((U[col] - U.R_live).mean())
        b, ok = strict(s, p95); bs, oks = solid(s)
        s.update(ctrl_p95=float(p95), strict=b, strict_pass=ok, strict_n=int(sum(b.values())), solid=bs,
                 solid_pass=oks, solid_n=int(sum(bs.values())), d_cost_R=float((U[col] - U.R_live).mean()))
        rec["LIVE-L" if m == "live" else m] = s
    rec["repro"] = {"orig_r": orig.get("r"), "orig_t": orig.get("t"), "recomp_r": rec["LIVE-L"].get("r"),
                    "recomp_t": rec["LIVE-L"].get("t")}
    OUT[f"{rnd}|{cfg}|{sp}"] = rec
    L, H, Pt = rec["LIVE-L"], rec["P11-hi"], rec["P11-pt"]
    print(f"{rnd:8s} {cfg:22s} {sp:5s} n {rec['n']:6d} w {rec['w_med_bps']:6.0f} | LIVE-L {L['r']:+.4f} t {L['t']:+.2f} "
          f"(orig {orig.get('r'):+.4f}/{orig.get('t'):+.2f}) | pt {Pt['r']:+.4f} t {Pt['t']:+.2f} | hi {H['r']:+.4f} "
          f"t {H['t']:+.2f} gd {H['green_days']:.2f} strict {H['strict_n']}/7 solid {H['solid_n']}/5", flush=True)
json.dump(OUT, open(HERE / "out/rescore12.json", "w"), indent=1, default=float)
