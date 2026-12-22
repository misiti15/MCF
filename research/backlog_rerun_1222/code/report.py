"""BLR-1222 report: picks (best FIT avg R with FIT n >= 30, per idea), PREREG pass rules, ranked table, TRIAGE.md.
    python report.py   -> results/picks.csv, results/ranked.md, TRIAGE.md
Educational only - not financial advice."""
from __future__ import annotations

import csv
import json
import math
from collections import Counter
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
N = 282
TBAR = math.sqrt(2 * math.log(N))
THR = {"comb_avg": -0.0383, "chk_avg": -0.0464, "comb_wo": -0.0674, "chk_wo": -0.0781}
IDEA = {"I01": "nr7-orb", "I02": "raschke-80-20", "I03": "wi-vwap-first-pullback", "I04": "wi-red-to-green",
        "I05": "wi-vwap-trend-etf", "I06": "wi-lunch-reversal", "I07": "wi-williams-volbo", "I08": "wi-overreaction-fade",
        "I09": "wi-intraday-vcp", "I10": "wi-ema-cross", "I11": "bdi-art-squeeze-vol-rework",
        "I12": "bdi-art-ichimoku-warmup", "I13": "bdi-art-parabolic-sar", "I14": "bdi-art-volume-profile",
        "I15": "bdi-art-prior-day-fib", "I16": "bdi-art-supertrend-eom", "I17": "bdi-reddit-orb-failed-break",
        "I18": "bdi-reddit-vwap-reclaim-hold", "I19": "bdi-reddit-bull-flag-pole", "I20": "bdi-reddit-abcd",
        "I21": "bdi-reddit-pdhl-break-retest", "I22": "bdi-reddit-ict-fvg-retrace", "I23": "bdi-reddit-level-sweep-reclaim",
        "I24": "bdi-reddit-vwap-double-bottom", "I25": "bdi-reddit-ha-vwap", "I26": "sat1024-pm-drift-continuation",
        "I27": "sat1107-gapup-midday-lod-long", "I28": "scout-1124-mr-long-turnover-split (TURN1)",
        "I29": "scout-1201-rangex2-inplay-range-pullback-long", "I30": "mh-1121-defensive-rs-weak-open (beta proxy)"}


def g(r, k):
    v = r.get(k)
    return None if v is None or (isinstance(v, float) and math.isnan(v)) else v


def verdict(r):
    fa, ca, cn, ct = g(r, "FIT_avg"), g(r, "CHECK_avg"), g(r, "CHECK_n") or 0, g(r, "CHECK_t_clu")
    cw, cs = g(r, "CHECK_wo_best"), g(r, "CHECK_best_share")
    ta, tt = g(r, "T1_avg"), g(r, "T1_t_clu")
    really_bad = (ta is not None and ta <= -0.05 and tt is not None and tt <= -2) or \
                 (fa is not None and ca is not None and fa < -0.03 and ca < -0.03)
    sp = all([fa is not None and fa > 0, cn >= 30, ca is not None and ca > 0, ct is not None and ct >= 1.5,
              cw is not None and cw > 0, cs is not None and cs < 0.5])
    strong = sp and tt is not None and tt >= TBAR
    tierA_t1 = all([ta is not None and ta >= THR["comb_avg"], ca is not None and ca >= THR["chk_avg"],
                    g(r, "T1_wo_best") is not None and g(r, "T1_wo_best") >= THR["comb_wo"],
                    cw is not None and cw >= THR["chk_wo"]])
    v = "STRONG" if strong else "SCREEN PASS" if sp else "REALLY BAD" if really_bad else "FAIL"
    return v, tierA_t1


def main():
    res = pd.read_csv(HERE / "results" / "configs.csv")
    res["idea"] = res.code.str[:3]
    picks = []
    for idea in sorted(IDEA):
        x = res[(res.idea == idea) & (res.FIT_n.fillna(0) >= 30)]
        n_cfg = int((res.idea == idea).sum())
        if not len(x):
            picks.append({"idea": idea, "backlog_id": IDEA[idea], "configs": n_cfg, "verdict": "NOT SCORABLE (FIT n < 30)"})
            continue
        r = x.sort_values("FIT_avg", ascending=False).iloc[0].to_dict()
        v, ta = verdict(r)
        picks.append({"idea": idea, "backlog_id": IDEA[idea], "configs": n_cfg, "pick": f"{r['code']} {r['geom']}",
                      **{k: r.get(k) for k in ("FIT_n", "FIT_avg", "CHECK_n", "CHECK_days", "CHECK_avg", "CHECK_t_clu",
                                               "CHECK_wo_best", "CHECK_best_share", "T1_avg", "T1_t_clu", "T1_wo_best",
                                               "FWD_n", "FWD_avg")},
                      "verdict": v, "tierA_T1_legs": ta,
                      "configs_pos_both": int(((res.idea == idea) & (res.FIT_avg > 0) & (res.CHECK_avg > 0)).sum())})
    P = pd.DataFrame(picks)
    order = {"STRONG": 0, "SCREEN PASS": 1, "FAIL": 2, "REALLY BAD": 3}
    P["_o"] = P.verdict.map(order).fillna(4)
    P = P.sort_values(["_o", "CHECK_avg"], ascending=[True, False]).drop(columns="_o")
    P.to_csv(HERE / "results" / "picks.csv", index=False)
    lines = ["Educational only — not financial advice.", "",
             f"# BLR-1222 ranked table — E2 2-year screen, LR8-basis costs ({len(res)} of {N} configurations scored)", "",
             "Pick = best FIT avg R (FIT n >= 30) per idea; CHECK never used to choose. R per trade after costs. "
             f"STRONG needs FIT+CHECK day-clustered t >= {TBAR:.2f} (try-count bar for {N} configs). 'Tier A T1 legs' = "
             "the top-10 benchmark thresholds on T1 (cross-engine: E2 screen vs the bench10 1-minute engine; T2 not "
             "scorable here, so Tier A itself is not scorable).", "",
             "| rank | idea | backlog id | pick | FIT n / avg | CHECK n / days | CHECK avg | CHECK t | CHECK w/o best day | best-day share | T1 avg (t) | FWD n / avg | configs (+ both) | Tier A T1 legs | verdict |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    def f(x, d=3):
        return "—" if x is None or (isinstance(x, float) and math.isnan(x)) else (f"{x:+.{d}f}" if isinstance(x, float) else str(x))
    for i, r in enumerate(P.to_dict("records"), 1):
        lines.append(f"| {i} | {r['idea']} | {r['backlog_id']} | {r.get('pick', '—')} | {f(r.get('FIT_n'), 0)} / {f(r.get('FIT_avg'))} | "
                     f"{f(r.get('CHECK_n'), 0)} / {f(r.get('CHECK_days'), 0)} | {f(r.get('CHECK_avg'))} | {f(r.get('CHECK_t_clu'), 2)} | "
                     f"{f(r.get('CHECK_wo_best'))} | {f(r.get('CHECK_best_share'), 2)} | {f(r.get('T1_avg'))} ({f(r.get('T1_t_clu'), 2)}) | "
                     f"{f(r.get('FWD_n'), 0)} / {f(r.get('FWD_avg'))} | {r['configs']} ({f(r.get('configs_pos_both'), 0)}) | "
                     f"{'yes' if r.get('tierA_T1_legs') is True else 'no' if r.get('tierA_T1_legs') is False else '—'} | {r['verdict']} |")
    (HERE / "results" / "ranked.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def triage_md():
    rows = list(csv.DictReader(open(HERE / "inventory_final.csv")))
    c = Counter(r["bucket"] for r in rows)
    st = Counter(r["status"] for r in rows)
    out = ["Educational only — not financial advice.", "", "# BLR-1222 triage of research/backlog.jsonl (1,301 lines, read-only)", "",
           "Full per-line list: `inventory_final.csv` (line, id, status, source, ever scored, configs tried, bucket, reason; "
           "`bucket_auto` = the automatic pass, `[hand]` = hand override). Rules: PREREG.md section 1.", "",
           "| bucket | lines | meaning |", "|---|---|---|"]
    mean = {"TESTED": "already failed (or was refuted in) a recorded pre-registered test: skipped",
            "ACTIVE": "live / testing / finalist / later stage: not parked or untested",
            "GUARD": "on the rule-26 guardrail list: flagged for the owner, not scored",
            "DESIGN": "parameter work on an existing live setup (Workbench domain)",
            "NOT-SETUP": "book / account mechanics, reviews, policies, infrastructure, filters with no entry",
            "DATA": "needs data the 2-year screen lacks (news, calendars, pre-market, options, sectors...)",
            "NON-INTRA": "swing / long-term / crypto: not an intraday entry",
            "LOSER-COPY": "copy / rework of a parent with >= 100 live trades and live avg R <= 0",
            "ENGINE": "needs entries outside the E2 frames (before 09:50 or after 15:00) or a book replay",
            "SCORE": "scored here (30 ideas, 282 configurations)"}
    for b, n in c.most_common():
        out.append(f"| {b} | {n} | {mean.get(b, '')} |")
    out += ["", "Status counts in the file: " + ", ".join(f"{k} {v}" for k, v in st.most_common()) + ".", "",
            "## Guardrail flags (rule 26: not scored; owner can override)", "",
            "Prior evidence per class (RESEARCH_RULES 26): structural / cross-setup caps cost L3-gap-slope-fromopen-FD "
            "−2.8 to −31.6R (research/crunch/w7_primaryday/RESULTS.md); live per-setup filters from short samples 0 of 31 "
            "passed, 8 of 31 hurt (−58.2R; research/crunch/w4_conditions/RESULTS.md); earlier exits on gap-down short fades "
            "−0.025 to −0.030R per trade (research/crunch/w5_workbench/RESULTS.md); top-5 execution tunes / Guild / Reddit "
            "Part B ~0 passes from ~480 ideas (rule 26 text); day-type gates: ix-gate 0/912, regime1009 0/1,052, "
            "REGSW 0/74 (backlog notes).", "",
            "| line | id | status | class |", "|---|---|---|---|"]
    for r in rows:
        if r["bucket"] == "GUARD" and r["status"] not in ("parked", "rework"):
            out.append(f"| {r['line']} | {r['id']} | {r['status']} | {r['why'].replace(' [hand]', '')} |")
    ng = sum(1 for r in rows if r["bucket"] == "GUARD" and r["status"] in ("parked", "rework"))
    out += ["", f"Plus {ng} parked / rework GUARD rows without a recorded score (listed in inventory_final.csv).", ""]
    for b in ("DATA", "ENGINE", "DESIGN", "LOSER-COPY", "NON-INTRA"):
        out += [f"## {b}", "", "| line | id | status | reason |", "|---|---|---|---|"]
        for r in rows:
            if r["bucket"] == b:
                out.append(f"| {r['line']} | {r['id']} | {r['status']} | {r['why']} |")
        out.append("")
    (HERE / "TRIAGE.md").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    import sys
    if "--triage" in sys.argv:
        triage_md()
    else:
        main()
        triage_md()
