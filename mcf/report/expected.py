"""Expected avg R per setup + the MCF rank (owner 2026-12-20). REPORT / DISPLAY ONLY: no order, setup, exit, risk, seat
priority (C20, TOP30 / arena_priority, primary_candidates) or trading config is read for trading or written.

Owner 2026-12-20: "there has to be something to gain from the backtesting and replays that we have. If there is, I would
want that to be considered when on the leaderboard. There should also be some firm session limits ... you can't have less
than 18 sessions and be in the top 5, 10 sessions for the top 10, and 5 sessions for top 15. For rank 16 and on, anything
goes. Eventually, maybe in another 10 sessions, we'll want to reevaluate."

What the evidence says the non-live sources add (research branch claude/charming-mccarthy-i3rhhr):
- research/composite_1219 (COMP1219, best of 32 formulas, pre-registered): empirical Bayes with a SHORT-only 2-year
  backtest prior, tau = 0.04R. Expected live ~= -0.096 + 0.52 x 2-year backtest avg R, capped at +0.05R, for shorts with
  a backtest (FAC1218 calibration, research/factory_1218/bt_vs_live: shorts rho +0.47, longs -0.04); the side average
  otherwise. The live record's weight is tau^2 / (tau^2 + 0.61^2 / live days): 2% at 5 days, 4% at 10, 6% at 15, 11% at
  30. It ranked the later live results of the 61 most-vetted setups at rho +0.36 / +0.30 / +0.22 (5 / 10 / 15 live days)
  vs +0.04 / -0.08 / -0.20 for the live-only score. It is an ORDERING tool, not a verdict (sign calls = base rate).
- research/factory_tier_1220 (FT1220): the backtest prior + shrink (b1), the replay-anchored blend (b2: Session replay
  R with a 0.05R haircut = measured optimism ~0.03-0.04R + the standard 0.02R, counted at half weight) and the E1
  ensemble predicted future avg R closer than the record so far (error 0.18-0.24R vs 0.31-0.37R). Replay helps the
  estimate (closest error) but not picking winners; it re-plays days the setup already traded live.
- research/rank15_1220: live-only session scores do not rank later per-trade results; a blend works at 20 sessions.

The blend (per setup, LR8 R after costs, Live = closed live lots of every account, identical signals once, the record
follows the setup across accounts, Graveyard included):
  prior    = 0.52 x bt - 0.096 (max +0.05)          short with a 2-year backtest (docs/live/bt_prior.json)
           = side average of every OTHER setup's live lots    otherwise (>= 50 lots on that side, else -0.10)
  observed = (D x live avg R + 0.5 x Dr x (replay avg R - 0.05)) / (D + 0.5 x Dr)   D = live days, Dr = replay sessions
  weight   = tau^2 / (tau^2 + 0.61^2 / (D + 0.5 x Dr)),   tau = 0.04
  expected = weight x observed + (1 - weight) x prior
MCF rank = setups live now in Testing A-H (one arena; Graveyard-only, Setup-Generator-only and `no_leaderboard` setups -
Graveyard-origin setups kept off the leaderboard, owner 2026-11-04 - are listed but not ranked) sorted by expected avg R, with the owner's session gates applied greedily (config report.leaderboard_gates,
default [[5, 18], [10, 10], [15, 5]]): position p takes the best remaining setup with at least the sessions its band
needs; a setup that would rank higher but lacks sessions drops to the first position it qualifies for. Sessions = active
live days (Session replay, Shadow and the 2-year backtest never count toward the gates, SRCV1).

    python -m mcf.report.expected [--day YYYY-MM-DD] [--remote origin] [--bt-csv research/.../bt_per_setup.csv]
      -> docs/live/expected.json   (read by the dashboard leaderboard: the '#' column = MCF rank)
Run nightly by mcf.report.dash_refresh (.github/workflows/primary-candidates.yml). The locked block is never read.
Educational only - not financial advice."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "live" / "expected.json"
BT_PRIOR = ROOT / "docs" / "live" / "bt_prior.json"
REPLAY = ROOT / "docs" / "live" / "replay.json"
NAMES = ROOT / "docs" / "live" / "setup_names.json"
DISCLAIMER = "Educational only — not financial advice."

ARENA = ("primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf")   # Testing H, G, A-F
GRAVEYARD, GEN = "graveyard", "gen"
SIG = 0.61                 # day noise of avg R (factory_1218; composite_1219 score.py SIG)
TAU = 0.04                 # true spread between setups (composite_1219 winner, tau = 0.04)
BT_A, BT_B, BT_CAP = -0.096, 0.52, 0.05   # FAC1218 pooled calibration; composite_1219 bt_map
SIDE_MIN_LOTS, FALLBACK = 50, -0.10       # composite_1219 honest_prior: side mean needs >= 50 lots, else -0.10 (C3 prior)
RP_HAIRCUT, RP_WEIGHT = 0.05, 0.5         # factory_tier_1220 b2: measured optimism ~0.03-0.04R + 0.02R; half weight
DEFAULT_GATES = [[5, 18], [10, 10], [15, 5]]   # owner 2026-12-20 (config report.leaderboard_gates)


def _r(v, nd=3):
    return None if v is None or (isinstance(v, float) and not math.isfinite(v)) else round(float(v), nd)


def bt_map(bt: float) -> float:
    """2-year backtest avg R -> expected live avg R for a SHORT (FAC1218 / COMP1219): -0.096 + 0.52 x bt, max +0.05."""
    return min(BT_A + BT_B * float(bt), BT_CAP)


def live_weight(days: float, tau: float = TAU, sig: float = SIG) -> float:
    """Empirical-Bayes weight of an observed avg R over `days` sessions: tau^2 / (tau^2 + sig^2 / days)."""
    return 0.0 if not days or days <= 0 else tau ** 2 / (tau ** 2 + sig ** 2 / days)


def blend(prior: float, live_avg: float | None, days: int, rp_avg: float | None = None, rp_days: int = 0) -> dict:
    """Expected avg R from the prior, the live record and the (haircut, half-weight) Session replay."""
    d_live = days if live_avg is not None and days else 0
    d_rp = RP_WEIGHT * rp_days if rp_avg is not None and rp_days else 0.0
    d_eff = d_live + d_rp
    if d_eff <= 0:
        return {"expected": prior, "observed": None, "w": 0.0, "w_live": 0.0, "w_replay": 0.0, "days_eff": 0.0}
    obs = ((d_live * live_avg if d_live else 0.0) + (d_rp * (rp_avg - RP_HAIRCUT) if d_rp else 0.0)) / d_eff
    w = live_weight(d_eff)
    return {"expected": w * obs + (1 - w) * prior, "observed": obs, "w": w, "w_live": w * d_live / d_eff,
            "w_replay": w * d_rp / d_eff, "days_eff": d_eff}


def gate_of(pos: int, gates) -> int:
    """Minimum sessions for MCF rank position `pos` (1-based); 0 past the last band."""
    for top, need in sorted(gates):
        if pos <= top:
            return int(need)
    return 0


def gated_rank(items: list[dict], gates=DEFAULT_GATES) -> list[dict]:
    """items: dicts with 'setup', 'expected', 'sessions' (+ optional tie keys). Greedy: each position takes the best
    remaining setup (expected avg R, then avg R w/o best day, then sessions) that meets the position's session gate; if no
    one left meets it, the gate relaxes to the next band's. Sets rank, rank_raw, gate_min_sessions, gate_band."""
    key = lambda x: (-(x["expected"] if x["expected"] is not None else -9), -(x.get("wo_best") if x.get("wo_best") is not None else -9),
                     -(x.get("sessions") or 0), x["setup"])
    order = sorted(items, key=key)
    for i, x in enumerate(order):
        x["rank_raw"] = i + 1
    bands = sorted(gates)
    left, out, pos = list(order), [], 0
    while left:
        pos += 1
        need = gate_of(pos, bands)
        pick = next((x for x in left if (x.get("sessions") or 0) >= need), None)
        while pick is None:                       # nobody left meets this band: relax to the next lower gate
            lower = [n for _, n in bands if n < need]
            need = max(lower) if lower else 0
            pick = next((x for x in left if (x.get("sessions") or 0) >= need), None)
        left.remove(pick)
        top = next((t for t, n in bands if pos <= t), None)
        pick.update(rank=pos, gate_min_sessions=need,
                    gate_band=f"top {top} ({need}+ sessions)" if top is not None else f"{bands[-1][0] + 1 if bands else 1}+ (any)")
        out.append(pick)
    return out


def live_stats(g: pd.DataFrame) -> dict:
    """n, sessions, total / avg R, avg R w/o best day, best-day share, day-clustered t (per-session mean R)."""
    n = len(g)
    if not n:
        return {"trades": 0, "sessions": 0, "total_r": 0.0, "avg_r": None, "wo_best_r": None, "best_share": None, "t_day": None}
    d = g.groupby("date")["r"].agg(["sum", "size"])
    tot = float(g["r"].sum())
    out = {"trades": int(n), "sessions": int(len(d)), "total_r": tot, "avg_r": tot / n, "wo_best_r": None,
           "best_share": None, "t_day": None}
    if len(d) >= 2:
        b = d["sum"].idxmax()
        rest = d.drop(b)
        out["wo_best_r"] = float(rest["sum"].sum() / rest["size"].sum())
        br = float(d.at[b, "sum"])
        out["best_share"] = min(9.99, br / tot) if tot > 0 and br > 0 else None
        mu = d["sum"] / d["size"]
        if len(mu) > 2 and mu.std(ddof=1) > 0:
            out["t_day"] = float(mu.mean() / (mu.std(ddof=1) / math.sqrt(len(mu))))
    return out


def _side(s: str, lot_side: float | None, bt: dict, names: dict) -> tuple[str | None, str]:
    if lot_side is not None and lot_side != 0:
        return ("long" if lot_side > 0 else "short"), "live lots"
    v = (bt.get(s) or {}).get("side") or ((names.get(s) or {}).get("side"))
    if v in ("long", "short"):
        return v, "config / backtest"
    low = s.lower()
    if "short" in low and "long" not in low:
        return "short", "name"
    if "long" in low and "short" not in low:
        return "long", "name"
    return None, "unknown"


def build(trades: pd.DataFrame, assign: dict | None, replay: dict | None, bt_prior: dict | None, names: dict | None,
          day: str, gates=DEFAULT_GATES) -> dict:
    t = trades if trades is not None and len(trades) else pd.DataFrame(columns=["strategy", "date", "r", "side"])
    t = t[t["date"].astype(str).str[:10] <= day].copy()
    t["date"] = t["date"].astype(str).str[:10]
    bt = (bt_prior or {}).get("setups") or {}
    rps = (replay or {}).get("setups") or {}
    names = names or {}
    asg = (assign or {}).get("setups") or {}
    labels = (assign or {}).get("labels") or {}
    acc_of = {s: [k for k in (a.get("accounts") or [])] for s, a in asg.items()}
    for k, v in ((assign or {}).get("accounts") or {}).items():       # accounts block is the source of truth
        for s in v or []:
            acc_of.setdefault(s, [])
            if k not in acc_of[s]:
                acc_of[s].append(k)
    lot_side = t.groupby("strategy")["side"].mean().to_dict() if len(t) and "side" in t else {}
    setups = sorted(set(t["strategy"].astype(str)) | set(acc_of))
    side = {s: _side(s, lot_side.get(s), bt, names) for s in setups}
    # leave-one-out side average of the live lots (composite_1219 honest_prior; current, all accounts)
    t["side_s"] = t["strategy"].map(lambda s: side.get(s, (None,))[0])
    sums = t.groupby("side_s")["r"].agg(["sum", "size"]).to_dict("index") if len(t) else {}
    per = t.groupby("strategy")["r"].agg(["sum", "size"]).to_dict("index") if len(t) else {}
    groups = dict(tuple(t.groupby("strategy"))) if len(t) else {}
    rows = {}
    for s in setups:
        sd, sd_src = side[s]
        accts = acc_of.get(s) or []
        pool = ("arena" if any(k in ARENA for k in accts) else GRAVEYARD if GRAVEYARD in accts
                else GEN if GEN in accts else "off")
        st = live_stats(groups[s]) if s in groups else live_stats(pd.DataFrame(columns=["date", "r"]))
        b = bt.get(s) or {}
        if sd == "short" and b.get("bt_avg") is not None:
            prior, kind = bt_map(b["bt_avg"]), "2-year backtest (short)"
        else:
            tot = sums.get(sd) or {"sum": 0.0, "size": 0}
            own = per.get(s) or {"sum": 0.0, "size": 0}
            n_o = tot["size"] - own["size"]
            if sd is not None and n_o >= SIDE_MIN_LOTS:
                prior, kind = (tot["sum"] - own["sum"]) / n_o, f"{sd} side average"
            else:
                prior, kind = FALLBACK, "fallback -0.10"
        rp = rps.get(s) or {}
        rp_ok = rp.get("avg_r") is not None and (rp.get("sessions") or 0) > 0 and (rp.get("trades") or 0) > 0
        bl = blend(prior, st["avg_r"], st["sessions"], rp.get("avg_r") if rp_ok else None, rp.get("sessions") or 0 if rp_ok else 0)
        src = (["2-year backtest"] if kind.startswith("2-year") else ["side average"] if "side" in kind else ["fallback"]) + \
              (["Session replay"] if rp_ok else []) + (["Live"] if st["trades"] else [])
        if pool == "arena" and (asg.get(s) or {}).get("no_leaderboard"):   # owner 2026-11-04: Graveyard-origin, off the board
            pool = "arena-off-board"
        rows[s] = {
            "name": (names.get(s) or {}).get("name") or s, "pool": pool, "accounts": [labels.get(k, k) for k in accts],
            "side": sd, "side_from": sd_src, "sessions": st["sessions"], "trades": st["trades"],
            "total_r": _r(st["total_r"], 2), "live_avg_r": _r(st["avg_r"]), "live_wo_best_r": _r(st["wo_best_r"]),
            "best_share": _r(st["best_share"]), "t_day": _r(st["t_day"], 2),
            "prior": {"kind": kind, "avg_r": _r(prior), "bt_avg_r": _r(b.get("bt_avg")) if b else None,
                      "bt_trades": b.get("bt_n") if b else None},
            "replay": ({"avg_r": _r(rp.get("avg_r")), "sessions": int(rp.get("sessions") or 0), "trades": int(rp.get("trades") or 0),
                        "after_haircut": _r(rp["avg_r"] - RP_HAIRCUT)} if rp_ok else None),
            "w_live": _r(bl["w_live"], 4), "w_replay": _r(bl["w_replay"], 4), "w_prior": _r(1 - bl["w"], 4),
            "expected_avg_r": _r(bl["expected"], 4), "sources": src,
            "rank": None, "rank_raw": None, "gate": None, "gate_min_sessions": None}
    ranked = gated_rank([{"setup": s, "expected": r["expected_avg_r"], "wo_best": r["live_wo_best_r"], "sessions": r["sessions"]}
                         for s, r in rows.items() if r["pool"] == "arena"], gates)
    for x in ranked:
        rows[x["setup"]].update(rank=x["rank"], rank_raw=x["rank_raw"], gate=x["gate_band"], gate_min_sessions=x["gate_min_sessions"])
    ar = [r for r in rows.values() if r["pool"] == "arena"]
    return {
        "note": ("Expected avg R per setup (owner 2026-12-20: backtests and replays considered on the leaderboard) and the "
                 "MCF rank with the owner's session gates. Expected = empirical-Bayes blend: prior (shorts with a 2-year "
                 "backtest: -0.096 + 0.52 x backtest avg R, max +0.05; else the side average of the other setups' live "
                 "lots) nudged by the live record + half-weight Session replay (minus a 0.05R haircut), weight tau^2 / "
                 "(tau^2 + 0.61^2 / days), tau 0.04 (2% at 5 days, 11% at 30). Evidence: research/composite_1219, "
                 "research/factory_tier_1220, research/rank15_1220 (an ordering aid, not a verdict: no method beat "
                 "'most setups end below zero' at calling winners). Sessions = active live days; replay, shadow and "
                 "backtest never count toward the gates. Rule changes inside the live window: LR8 cost basis from 11-12 "
                 "(all R here on one LR8 basis), shadow mode 11-17, foot-race benching 11-19, ARENA U2 rulebook (-2R "
                 "per-setup daily stop everywhere) 12-02, HALT-SCALE 12-03. Display only: C20, TOP30 / arena_priority "
                 "and primary candidates are unchanged. " + DISCLAIMER),
        "asof": day, "generated": pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d %H:%M ET"),
        "engine": "Live (closed live lots, all accounts, LR8) + 2-year backtest prior (docs/live/bt_prior.json) + "
                  "Session replay (docs/live/replay.json)",
        "method": {"sig": SIG, "tau": TAU, "bt_map": f"min({BT_A} + {BT_B} x bt, {BT_CAP}) for shorts",
                   "side_min_lots": SIDE_MIN_LOTS, "fallback": FALLBACK, "replay_haircut": RP_HAIRCUT,
                   "replay_weight": RP_WEIGHT, "replay_window": (replay or {}).get("window"),
                   "bt_prior_source": (bt_prior or {}).get("source")},
        "gates": [[int(a), int(b)] for a, b in sorted(gates)],
        "gates_note": "owner 2026-12-20: top 5 >= 18 sessions, top 10 >= 10, top 15 >= 5, 16+ any; re-evaluate ~2027-01-05",
        "counts": {"setups": len(rows), "ranked": len(ar), "with_backtest": sum(r["prior"]["kind"].startswith("2-year") for r in ar),
                   "with_replay": sum(r["replay"] is not None for r in ar), "with_live": sum(r["trades"] > 0 for r in ar)},
        "top": [s for s, _ in sorted(((s, r["rank"]) for s, r in rows.items() if r["rank"]), key=lambda kv: kv[1])][:30],
        "setups": rows,
    }


def build_bt_prior(csv_path: str | Path, features_csv: str | Path | None = None, source: str = "") -> dict:
    """docs/live/bt_prior.json from a bt_per_setup.csv (research/factory_1218/bt_vs_live; dates to 2026-10-05, locked
    block never read). Side from the features file when given, else from the setup name."""
    b = pd.read_csv(csv_path)
    sides = {}
    if features_csv:
        f = pd.read_csv(features_csv)
        sides = dict(zip(f["setup"], f["side"]))
    out = {}
    for r in b.itertuples():
        sd = sides.get(r.setup) or _side(r.setup, None, {}, {})[0]
        out[r.setup] = {"side": sd, "bt_avg": _r(r.bt_avg, 4), "bt_n": int(r.bt_n), "bt_days": int(r.bt_days),
                        "bt_wo_best": _r(r.bt_wo_best, 4), "bt_avg_2xcost": _r(r.bt_avg_2xcost, 4)}
    return {"note": "2-year backtest avg R per setup (LR8-style research production costs), the prior input of "
                    "mcf/report/expected.py. Only SHORTS are used as a prior (FAC1218: shorts rho +0.47, longs -0.04). " + DISCLAIMER,
            "source": source, "setups": out}


def _load(p: Path) -> dict | None:
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return None


def _gates() -> list:
    try:
        from ..config import load_config
        g = ((load_config() or {}).get("report") or {}).get("leaderboard_gates")
        if g and all(len(x) == 2 for x in g):
            return [[int(a), int(b)] for a, b in g]
    except Exception:  # noqa: BLE001 - display only; fall back to the owner's numbers
        pass
    return DEFAULT_GATES


def main_from(trades: pd.DataFrame, assign: dict | None, day: str) -> str:
    doc = build(trades, assign, _load(REPLAY), _load(BT_PRIOR), _load(NAMES), day, _gates())
    OUT.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    c = doc["counts"]
    return (f"Expected / MCF rank {day}: {c['ranked']} ranked ({c['with_backtest']} with a backtest prior, "
            f"{c['with_replay']} with Session replay) -> {OUT.relative_to(ROOT)}")


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser(description="Expected avg R + MCF rank (docs/live/expected.json), report only")
    ap.add_argument("--day", help="last completed session (default: latest lot date in the journals)")
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--bt-csv", help="rebuild docs/live/bt_prior.json from this bt_per_setup.csv first")
    ap.add_argument("--features-csv", help="side per setup for --bt-csv (research/factory_1218/prelive/features.csv)")
    ap.add_argument("--bt-source", default="", help="provenance text stored in bt_prior.json")
    a = ap.parse_args(argv)
    if a.bt_csv:
        BT_PRIOR.write_text(json.dumps(build_bt_prior(a.bt_csv, a.features_csv, a.bt_source), indent=1) + "\n")
    from . import c20 as C20
    t = C20.read_journals(a.remote)["trades"]
    day = a.day or (str(t["date"].max()) if len(t) else pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d"))
    print(main_from(t, C20._load_assign(), day))
    print(DISCLAIMER)
    return json.loads(OUT.read_text())


if __name__ == "__main__":
    main()
