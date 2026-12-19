"""UP1218-GEN finalize: KEEP list (tier 1, overlap < 0.60, stated mechanism), config blocks <id>.yaml, stats.json.
Educational only - not financial advice."""
import json
import sys
from pathlib import Path

import yaml

import os  # noqa: E402
S = os.environ.get("UP1218_SCRATCH", "<scratch>/up1218")
sys.path.insert(0, S + "/code")
from mcf.research.generator.spec import Spec, display_name, setup_name, what, WINDOWS, CONTEXT  # noqa: E402

OUT = Path(S + "/work/gen")
p1 = json.loads((OUT / "pass1.json").read_text())
p2 = json.loads((OUT / "pass2.json").read_text())

# mechanism per pick (rule 26); None = no coherent mechanism -> dropped
MECH = {
 "53d0ec9efa35c93d": "Rotation reclaim: on an orderly-up SPY morning where QQQ is red by >0.3% (money rotating out of tech), a stock that reclaims VWAP on a bar with a long lower wick shows dip buyers defending value; target +1R.",
 "648e4d608855735c": "Laggard flip on a narrow up day: SPY held above its open but < 35% of stocks are above theirs (megacap-led); a stock whose bar volume was seller-dominated flips sharply to buyer flow - catch-up toward the index, held to the close.",
 "16522ac36010c9cd": "Relative-strength holdout: after an orderly-up first hour SPY slips back below its open at midday; a stock still making a 15-min gain on quiet relative volume is being held by buyers, not chased - held to the close.",
 "da9fccf3cbef96e8": "Late-day dip in an intraday uptrend on a broad up day: price at the bottom of its 12-bar Bollinger band while still above its 5-min SMA20 and > 50% of stocks above VWAP; end-of-day buy flow on up-continuation days lifts it into the close.",
 "39ae27b36eb80b43": "Momentum ignition in a quiet name on a split tape: RSI2 pinned at 100 in a stock whose day range is < 44% of yesterday's while QQQ is red - an isolated buyer stepping in; target +1R.",
 "54870a7f25dee9d0": "Shallow pullback in an intraday uptrend (EMA spread positive but just narrowed) on quiet volume after SPY gave back its open; tight 0.5R/0.5R scalp of the trend resuming.",
 "0ab18a469121431c": "Volume-backed bounce in a laggard on a strong tape: stock flushed > 0.6 ATR below its opening-range high but back above its 5-min SMA20 on 1.2x volume while QQQ is up > 0.6% - catch-up to the tape, trailing stop.",
 "45e207859d28a91a": "Gap-down laggard reversion on a broad up day: stock gapped down > 0.74%, RSI7 <= 21 and has not crossed VWAP more than once, while > 65% of stocks are above their open - mean reversion toward the tape; target +1R.",
 "e9613b32dff0e25c": "Rejected dip in a rising stock: 6-bar slope positive and a long lower wick (>= 71% of the bar) while QQQ dipped below its open - buyers absorb the tape wobble; target +1R.",
 "aacf0bb32bd76d50": "Relative-strength breakout on a weak-breadth tape: wide-range bar on 1.6x volume in a stock with RSI14 >= 74 while < 40% of stocks are above VWAP - a leader pushing against the tape; 0.5R scalp.",
 "b90723cb0c1076a0": "First pullback in a strong name on an up tape (the owner's up-continuation thesis): stock up >= 0.73 ATR since 09:50, pulls back to the lower third of its 12-bar band while QQQ is up > 0.3%; 0.5R scalp of the resumption.",
 "20d9a52aa3f21195": "Trend continuation on renewed buying: strong intraday uptrend (EMA spread >= 0.32) with order flow flipping to buyers while QQQ is up > 0.3% - afternoon continuation of an up-continuation day.",
 "409a5cd00c634f79": "Late relative-strength push in a quiet name while QQQ is red: 15-min gain >= 0.34% in a stock whose day range is < 64% of yesterday's - late accumulation; 0.5R scalp.",
 "130e35e29bc7bfe0": "Failed opening-range breakdown (trapped shorts) on an orderly up tape: the stock broke under its OR low and failed, after a 15-min dip, while QQQ is up > 0.3% - shorts cover into the up-continuation, held to the close.",
 "739440d8f401362a": None,   # long after a 5-min pop that closes with a large UPPER wick (seller rejection) on a 0.5R stop: the trigger argues against the long; no coherent mechanism
}
DROP_WHY = {"739440d8f401362a": "no coherent mechanism (long after an upper-wick seller rejection); also avg R w/o best day -0.005, best-day share 1.23, FWD 69 trades -0.28R"}


def num(x):
    return None if x is None else (round(x, 4) if isinstance(x, float) else x)


cands, dropped = [], []
i = 0
for p in p1["picks"]:
    k = p["key"]
    o = p2["picks"][k]
    on, off, px = o["gate_on"], o["gate_off"], o["proxy_on"]
    sp = p["spec"]
    s = Spec(sp["side"], sp["window"], sp["geom"], sp["min_adv"], [tuple(c) for c in sp["conds"]])
    ok = p["tier1"] and p["max_overlap"] < 0.60 and MECH.get(k)
    if not ok:
        dropped.append({"key": k, "spec": sp, "why": DROP_WHY.get(k, "not tier 1 / overlap")})
        continue
    i += 1
    name = setup_name(s, "2026-12-19", i).replace("-long", "-OPN60-long")
    a = on["all"]
    flags = []
    if a["days"] <= 8:
        flags.append(f"trades on only {a['days']} of 54 gated sessions: mostly a day-type bet")
    if (a["best_day_share"] or 0) >= 0.5 or a["avg_wo_best_day"] <= 0:
        flags.append("1 day: carried by its best session")
    if (on["fwd"]["exp_r"] or 0) < 0:
        flags.append(f"FWD negative ({on['fwd']['n']} trades, 4 gated sessions)")
    if on["fwd"]["n"] == 0:
        flags.append("no FWD trades")
    rec = {
        "id": name, "key": k, "mechanism": MECH[k],
        "gate": {"rule": "SPY-OPN60", "definition": "every SPY 1-minute close 09:30-10:29 > SPY 09:30 open; entries only at "
                 "5-min bar close >= 10:30; no entries 09:30-09:50 ever", "status": "DEBATABLE (Study A 0/240, Study B 0/46)",
                 "live_note": "needs the exact 1-min SPY gate; the 5-min spy_fo proxy (all 5-min closes 09:50-10:30 > 0) "
                              "admits 137 sessions vs 54 and the picks are much weaker under it"},
        "config": {
            "enabled": False, "type": "lab", "module": f"research/generator/modules/{name}.py (not written - gate must be added)",
            "context": sorted({c[0] for c in s.conds if c[0] in CONTEXT} | {"spy_fo"}),
            "min_adv": int(s.min_adv), "window": [max(1030, WINDOWS[s.window][0]), WINDOWS[s.window][1]],
            "refire": False, "scale_out_r": None, "tags": ["generated", "gen-2026-12-19", "up1218", "gate-SPY-OPN60"],
            "gen": {"date": "2026-12-19", "spec": s.canon(), "key": k, "display": display_name(s) + " [SPY-OPN60]",
                    "what": "SPY-OPN60 day only (gate first). " + what(s)},
        },
        "screen_gated_2y": {"engine": "Setup Generator quick screen (2-year screen, lab frames, prod costs)",
                            "train": on["train"], "valid": on["valid"], "fwd": on["fwd"],
                            "all": a, "excess_vs_random": on["excess_vs_random"], "trades_per_gated_session": on["per_session"],
                            "generator_score": p["score"], "tier1": p["tier1"], "max_overlap": p["max_overlap"],
                            "overlap_with": p["overlap_with"], "overlap_sample_symbol_days": p["sample_sd_n"]},
        "gate_off_2y": {"all": off["all"], "train": off["train"], "valid": off["valid"], "fwd": off["fwd"],
                        "excess_vs_random": off["excess_vs_random"]},
        "proxy_gate_2y": {"all": px["all"], "excess_vs_random": px["excess_vs_random"]},
        "gated_minus_ungated_avg_r": o["on_minus_off"],
        "flags": flags,
        "admission": "Setup Generator exploration only; debatable gate; not a tested edge (no locked holdout). "
                     "Educational only - not financial advice.",
    }
    (OUT / f"{name}.yaml").write_text("# UP1218-GEN finalist (gate SPY-OPN60 first, then the Setup Generator). Not committed.\n"
                                      "# Educational only - not financial advice.\n" + yaml.safe_dump(rec, sort_keys=False, width=120))
    cands.append(rec)

stats = {"engine": "mcf.research.generator (screen/rank/pick unchanged; gate as a fixed precondition: panel = SPY-OPN60 "
                   "sessions, rows tod >= 10:30; long only; windows LAM/MID/LUNCH/PM/LATE)",
         "specs_generated": 3000, "rejected_before_screen": p1["rejected_before_screen"],
         "prior_families_avoided": p1["prior_families_avoided"], "n_tried": p1["n_tried"], "n_rankable": p1["n_scored"],
         "n_tier1_ranked": p1["n_tier1"], "n_tier1_incl_unrankable": p1["n_tier1_all_res"], "picked": len(p1["picks"]),
         "kept": len(cands), "dropped": dropped, "extra_evaluations": p2["configs_extra"],
         "configs_tried_total": p1["n_tried"] + p2["configs_extra"],
         "gated_sessions": p1["gated_sessions"], "split_sessions": {"train": 30, "valid": 20, "fwd": 4},
         "gate_proxy_agreement": p2["agreement"], "overlap_months": p1["overlap_months"],
         "overlap_not_checked": p1["overlap_not_checked"],
         "note": "Quick screen, open history only (locked 2024-11..2025-02 never read). Day-clustered t from the generator "
                 "is degenerate when a pick trades on <= 3 sessions in a split (huge t values); use day_t_permean. "
                 "Educational only - not financial advice."}
(OUT / "stats.json").write_text(json.dumps({"stats": stats, "candidates": cands}, indent=1, default=str))
for c in cands:
    a = c["screen_gated_2y"]["all"]
    print(c["id"], a["n"], a["avg"], a["avg_wo_best_day"], a["best_day_share"], a["day_t_permean"], a["days"],
          c["screen_gated_2y"]["fwd"]["n"], c["screen_gated_2y"]["fwd"]["exp_r"], c["gate_off_2y"]["all"]["avg"], c["flags"])
print(json.dumps({k: stats[k] for k in ("n_tried", "n_rankable", "n_tier1_ranked", "picked", "kept", "configs_tried_total")}))
