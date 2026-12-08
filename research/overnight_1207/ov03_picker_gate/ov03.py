"""OV-03 Picker + gate together (PREREG.md). Research only. Educational only - not financial advice.

    python -I ov03.py <code dir: checkout with mcf/ (witis4)> <tx.pkl from c20.read_journals> <this repo root>
Reuses mcf.report.primary_candidates (_wf_proven, _sim_book) unchanged and the frozen gate's own outputs (days.csv timeline,
shadow.beta_sign)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CODE, TX, REPO = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.path.insert(0, str(CODE))
from mcf.report import c20 as C20  # noqa: E402
from mcf.report import primary_candidates as PC  # noqa: E402

GATE = REPO / "research/forward/compass_gate"
sys.path.insert(0, str(GATE))
import shadow as SH  # noqa: E402  (only pure helpers are used: beta_sign)

OUT = REPO / "research/overnight_1207/ov03_picker_gate"
SEEN = ("2026-11-06", "2026-11-19")
FWD = ("2026-11-20", "2026-12-07")
HALF = {"2026-11-27"}
RISKS = (0.5, 1.0, 2.0)
rng = np.random.default_rng(1207)


def rnd(v, nd=3):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return round(f, nd) if np.isfinite(f) else None


def tday(x: pd.Series):
    x = pd.Series(x, dtype=float)
    return rnd(x.mean() / x.std(ddof=1) * np.sqrt(len(x)), 2) if len(x) > 2 and x.std(ddof=1) > 0 else None


# ---------------------------------------------------------------- gate timeline (frozen rule's own output)
days = pd.read_csv(GATE / "days.csv")
days = days[days.status.str.startswith("done")]
TL = {}
for _, d in days.iterrows():
    tl = []
    for tok in str(d.timeline if pd.notna(d.timeline) else "").split():
        hm, s = tok.split(">")
        h, m = hm.split(":")
        tl.append((int(h) * 60 + int(m), 1 if s == "UP" else -1))
    TL[d.date] = tl
REC = dict(zip(days.date, days.recomputed))

# ---------------------------------------------------------------- trades (the $100k test's exact input)
tx = pd.read_pickle(TX)
tx["date"] = tx["date"].astype(str).str[:10]
lots = C20.lots_frame(tx)
lots = lots[lots["account"] != PC.GRAVEYARD].reset_index(drop=True)
t = tx[tx["account"].astype(str) != PC.GRAVEYARD].copy()
t["et"] = pd.to_datetime(t["entry_time"].astype(str).str[:19], errors="coerce")
t["xt"] = pd.to_datetime(t["exit_time"].astype(str).str[:19], errors="coerce")
t["rps"] = (t["entry"].astype(float) - t["stop"].astype(float)).abs()
t = t[t["et"].notna() & t["xt"].notna() & (t["rps"] > 0) & t["r"].notna()].copy()
t["week"] = PC._week(t["date"])
et_ny = pd.to_datetime(t["entry_time"].astype(str).str[:16]).dt.tz_localize("UTC").dt.tz_convert("America/New_York")
t["minute"] = et_ny.dt.hour * 60 + et_ny.dt.minute
t["exposure"] = np.sign(t["side"].astype(int)) * t["symbol"].map(SH.beta_sign)


def side_at(tl, minute):
    s = 0
    for m, v in tl:
        if minute >= m:
            s = v
    return s


t["gate_side"] = [side_at(TL.get(d, []), m) for d, m in zip(t["date"], t["minute"])]
t["has_marks"] = t["date"].isin(TL.keys())
t["blocked"] = (t["has_marks"] & (t["gate_side"] != 0) & (t["exposure"] == -t["gate_side"])).astype(int)

# cross-check vs forward.csv (shadow R basis; keys without account because identical signals are kept once here)
fw = pd.read_csv(GATE / "forward.csv")
fw = fw[fw.blocked.isin([0, 1])]
fw["k"] = fw.setup + "|" + fw.symbol + "|" + fw.date + "|" + fw.entry_et.str[:5]
t["k"] = t["strategy"] + "|" + t["symbol"] + "|" + t["date"] + "|" + et_ny.dt.strftime("%H:%M")
fb = fw.groupby("k").blocked.max()
m = t[t["k"].isin(fb.index)]
xcheck = {"matched": int(len(m)), "of_sim_trades_with_marks": int(t["has_marks"].sum()),
          "agree": rnd((m["blocked"].values == fb.reindex(m["k"]).values).mean(), 4)}

# ---------------------------------------------------------------- walk-forward picks (unchanged engine)
picks = {}
for wk in sorted(t["week"].unique()):
    el = PC._wf_proven(lots, wk)
    picks[wk] = list(el.index) if len(el) else []


def book(df, n):
    if n is None:
        return df
    return df[[s in picks.get(w, [])[:n] for s, w in zip(df["strategy"], df["week"])]]


def stats(tr: pd.DataFrame, sess: list[str]) -> dict:
    per = tr.groupby("date")["r"].sum().reindex(sess).fillna(0.0)
    n = len(tr)
    best = per.idxmax() if len(per) else None
    top2 = per.sort_values(ascending=False).index[:2]
    ex1 = tr[tr["date"] != best]
    ex2 = tr[~tr["date"].isin(top2)]
    tot = float(tr["r"].sum())
    out = {"trades": n, "total_r": rnd(tot, 1), "r_per_trade": rnd(tr["r"].mean()) if n else None,
           "day_t": tday(per), "green_sessions_R": int((per > 0).sum()), "sessions": len(sess),
           "avg_r_wo_best_day": rnd(ex1["r"].mean()) if len(ex1) else None,
           "avg_r_wo_top2_days": rnd(ex2["r"].mean()) if len(ex2) else None,
           "best_day": best, "best_day_share": rnd(per.max() / tot, 2) if tot > 0 else None}
    for k in RISKS:
        s = PC._sim_book(tr, k) if n else {}
        out[f"sim_{k:g}"] = {kk: s.get(kk) for kk in ("final", "ret_pct", "max_dd_pct", "worst_day", "green_sessions",
                                                      "sessions", "taken", "skipped")}
    return out


def paired(tr: pd.DataFrame, sess: list[str], blocked_col="blocked") -> dict:
    """gain per session = -(sum of blocked R) (frozen rule basis: blocked trades score 0)."""
    g = -tr[tr[blocked_col] == 1].groupby("date")["r"].sum().reindex(sess).fillna(0.0)
    tot = float(g.sum())
    best = g.idxmax()
    return {"gain_r": rnd(tot, 1), "day_t": tday(g), "sessions_gate_helped": int((g > 0).sum()),
            "sessions_gate_hurt": int((g < 0).sum()), "best_day": best,
            "best_day_share": rnd(g.max() / tot, 2) if tot > 0 else None, "gain_wo_best_day": rnd(tot - g.max(), 1),
            "per_session": {d: rnd(v, 1) for d, v in g.items()}}


def null_gain(tr: pd.DataFrame, sess: list[str], draws=1000) -> np.ndarray:
    """random-side gate: same flip times per session, the side sequence multiplied by a per-session coin flip."""
    r = tr["r"].values
    d = tr["date"].values
    gs = tr["gate_side"].values
    ex = tr["exposure"].values
    idx = {s: (d == s) for s in sess}
    out = np.empty(draws)
    for i in range(draws):
        flip = {s: rng.choice([-1, 1]) for s in sess}
        f = np.array([flip.get(x, 1) for x in d])
        blk = (gs != 0) & (ex == -(gs * f))
        out[i] = -(r[blk & np.isin(d, sess)]).sum()
    return out


res = {"xcheck_vs_forward_csv": xcheck, "windows": {}}
for wname, (a, b) in (("FWD", FWD), ("SEEN", SEEN)):
    sess = sorted(d for d in TL if a <= d <= b and d not in HALF)
    tw = t[t["date"].isin(sess)]
    W = {"sessions": sess, "recomputed_marks": {d: int(REC[d]) for d in sess}, "books": {}}
    for key, n in (("all", None), ("top10", 10), ("top5", 5)):
        bk = book(tw, n)
        gated = bk[bk["blocked"] == 0]
        nul = null_gain(bk, sess) if key != "all" else null_gain(bk, sess, 300)
        pg = paired(bk, sess)
        mir = bk.assign(mirror=((bk["has_marks"]) & (bk["gate_side"] != 0) & (bk["exposure"] == bk["gate_side"])).astype(int))
        pm = paired(mir, sess, "mirror")
        ex = bk[bk["gate_side"] != 0].groupby(["date", "blocked"])["r"].mean().unstack()
        exd = (ex.get(1) - ex.get(0)).dropna() if ex.shape[1] == 2 else pd.Series(dtype=float)
        W["books"][key] = {"ungated": stats(bk, sess), "gated": stats(gated, sess), "paired": pg,
                           "blocked": int(bk["blocked"].sum()),
                           "blocked_avg_r": rnd(bk.loc[bk["blocked"] == 1, "r"].mean()),
                           "kept_avg_r": rnd(gated["r"].mean()),
                           "mirror_gate_gain_r": pm["gain_r"], "mirror_gate_day_t": pm["day_t"],
                           "excess_blocked_minus_kept_per_session": {"mean": rnd(exd.mean()), "day_t": tday(exd),
                                                                     "sessions": int(len(exd))},
                           "null_random_side": {"mean": rnd(nul.mean(), 1), "p95": rnd(np.percentile(nul, 95), 1),
                                                "pct_rank_of_real": rnd((nul < pg["gain_r"]).mean(), 3),
                                                "draws": len(nul)},
                           "members_by_week": {w: picks.get(w, [])[:n or 0] for w in sorted(bk["week"].unique())}
                           if n else None,
                           "by_setup": (bk.groupby("strategy").apply(
                               lambda g: pd.Series({"n": len(g), "r": g["r"].sum(), "blocked": g["blocked"].sum(),
                                                    "blocked_r": g.loc[g["blocked"] == 1, "r"].sum()}))
                               .round(2).sort_values("r").to_dict("index")) if n else None}
    res["windows"][wname] = W

(OUT / "ov03_raw.json").write_text(json.dumps(res, indent=1, default=str))
for wname, W in res["windows"].items():
    print("==", wname, len(W["sessions"]), "sessions")
    for key, B in W["books"].items():
        u, g, p = B["ungated"], B["gated"], B["paired"]
        print(f"{key:6s} ungated n={u['trades']} R={u['total_r']} R/t={u['r_per_trade']} dt={u['day_t']} | gated n={g['trades']} "
              f"R={g['total_r']} R/t={g['r_per_trade']} dt={g['day_t']} wob={g['avg_r_wo_best_day']} wo2={g['avg_r_wo_top2_days']} "
              f"bds={g['best_day_share']} | gain {p['gain_r']} t={p['day_t']} bds={p['best_day_share']} help/hurt "
              f"{p['sessions_gate_helped']}/{p['sessions_gate_hurt']} null p95={B['null_random_side']['p95']} "
              f"rank={B['null_random_side']['pct_rank_of_real']} nullmean={B['null_random_side']['mean']} mirror={B['mirror_gate_gain_r']} "
              f"excess={B['excess_blocked_minus_kept_per_session']} blk={B['blocked']} {B['blocked_avg_r']} kept {B['kept_avg_r']}")
        for k in RISKS:
            print(f"     {k}%: ungated {u[f'sim_{k:g}']}\n           gated {g[f'sim_{k:g}']}")
print(xcheck)
print("Educational only - not financial advice.")
