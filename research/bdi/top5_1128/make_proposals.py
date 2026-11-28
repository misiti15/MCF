"""Write top5_1128 backlog lines (research/backlog.jsonl format) to backlog_proposals.jsonl; the lead appends them.
One line per setup grid (status failed: nothing met the Testing bar) plus one per variant that beat its parent at the
pre-declared bar (status rework, tag top5-tune). Educational only - not financial advice."""
import json
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent
R = pd.read_csv(OUT / "results.csv")
SRC = "BDI top-5 execution tune 2026-11-28 (twenty-first run, weekly) (research/bdi/top5_1128/NOTES.md)"
E = " Educational only - not financial advice."
ACCT = {"MF3-open-flowsell-rsi5hi": "livelab", "RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230": "testing2",
        "NM-HL-T75-pm-long": "testing1", "ULT-07-pm-volatile-dip-long": "testing2",
        "ST7-rsi50dn-long-pm-t1s1-FD": "testing1"}   # testing1 = On Deck, testing2 = Testing A, livelab = Live Lab
LIVE = {"G01": "stop 1.5 x the live stop, target price unchanged (same $ risk -> fewer shares).",
        "G02": "stop 0.75 x the live stop, target price unchanged (same $ risk -> more shares).",
        "G05": "needs live partial exits (Alpaca bracket leg qty cannot be changed; scale-out caps apply).",
        "G06": "runner time stop: 30 minutes if best < +0.25R.", "G07": "runner time stop: 60 minutes if best < +0.25R.",
        "G08": "config only: clock exit (MF3 12:00, RW3-RQa 13:30, ST7 15:00, NM-HL / ULT-07 15:30).",
        "G11": "config only: earlier half of the window.", "G12": "config only: later half of the window (e.g. MF4 window start 10:15).",
        "G13": "CF (live.max_stop_cost_r 0.15) runs in the testing accounts since 10-30; whether a given testing account applies it to this setup must be checked before any move.",
        "G14": "lab filter: skip price < $20 (overlaps CF).",
        "G15": "runner cap: first 5 signals per session.",
        "G16": "lab filter: SPY-side (shorts skip SPY above its open, longs skip SPY below it).",
        "G17": "needs the compass in the runner (today display only): skip entries against a W60-confirmed compass.",
        "G18": "needs the compass in the runner: half size against a W60-confirmed compass.",
        "G19": "config only: ADV floor x1.2.",
        "G20": "refire off / first signal per symbol-day.",
        "G21": "lab filter (loser pattern from Part A / live).",
        "G10": "entry timing: next bar's close."}
GRIDT = {"default": "stop x0.75 at same $ (x1.5 dropped: edgehunt 11-27), target x0.75/x1.5 (x1.5 not for RW3-RQa: rw_target 11-27), half off at 0.5 x target + BE, 30/60-min time stop, clock exit, limit entry 0.1R, next-bar entry, window halves, CF stop-cost <= 0.15R, skip price < $20, first 5 per session, SPY-side filter, skip / half size against a W60-confirmed compass, ADV floor x1.2, first signal per symbol-day, one loser-pattern skip"}
BARS = json.loads((OUT / "summary.json").read_text())["bar_setup"]
COMMON = ("open two-year history, locked block 2024-11..2025-02 never loaded; TRAIN <= 2025-12, VALID 2026-01..03 + "
          "07..09-15; production + tod costs, x3 extended tier; entries = gates1021 live-shaped signals rebuilt; parity vs "
          "production R (see NOTES.md); exits = top5_1028 5-minute simulator; stop-distance variants at the same $ risk; "
          "study N 99, bars 2.45 / 2.43 (setup) / 3.03 (study); Testing bar = rule 22 BAR90 on lineage N (4.11-4.72) + WF >= 54%; 2-year frames per research/bdi/1104/DATA.md.")
EXTRA = {"MF3-open-flowsell-rsi5hi": (" Three knobs beat the parent: G13 CF (d +0.091R, t 5.31, keeps 64% / 100% top-decile: fails the 70% screen),"
    " G16 SPY side (d +0.112R, t 2.99, keeps 33%: strangles) and G14 skip price < $20 (d +0.008R, t 2.71, keeps 97% / 99%). Every variant still loses"
    " in TRAIN and in up sessions (-0.15..-0.30R): a down-tape short like MF4 (top5_1121). Live 11-20..11-27 +0.070R (n 38) leans on 11-24 (67%)."),
    "RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230": (" First top-5 tune of the Remedy-Q copy (labelled live test, unchanged). G13 CF (d +0.045R, t 3.89,"
    " keeps 78% / 100%), G14 skip < $20 (d +0.014R, t 3.53, 96% / 100%) and G16 SPY side (t 2.48, keeps 46%: strangles) beat the parent; all still"
    " negative in TRAIN and up sessions. Target x1.5 and stop x1.5 not scored (settled by rw_target / edgehunt 11-27). Live 11-23..11-27 -0.491R (n 22)."),
    "NM-HL-T75-pm-long": (" Parent mildly positive on two years (+0.030R, t 1.08; TRAIN +0.052 / VALID -0.003). No knob beats it; best G19 ADV x1.2"
    " (+0.044R, d +0.014R, t 2.32 < 2.45, positive VALID +0.016). CF never binds (identical to the parent)."),
    "ULT-07-pm-volatile-dip-long": (" First top-5 tune. Parent -0.092R (TRAIN -0.223 / VALID +0.042). No knob beats it; the TRAIN gains of the"
    " first-5 / SPY-side / compass / before-14:30 rows (+0.17..+0.20R) all reverse in VALID. CF never binds."),
    "ST7-rsi50dn-long-pm-t1s1-FD": (" First top-5 tune. Parent +0.019R (TRAIN -0.062 / VALID +0.100, t 0.32). No knob beats it; best G13 CF +0.061R"
    " (d +0.047R, t 1.64, keeps 83% / 100%) and G14 skip < $20 (t 1.44).")}


def fmt(r):
    return (f"n {int(r.n_tv)}, win {r.win_tv:.3f} (break-even {r.be_win:.3f}), exp {r.exp_tv:+.4f}R, TRAIN {r.exp_train:+.4f} / "
            f"VALID {r.exp_valid:+.4f} (t {r.t_valid}), t TRAIN+VALID {r.t_tv}, WF {r.wf_pos:.2f}, up {r.up:+.3f} / down {r.down:+.3f}, excess vs random {r.excess_vs_random:+.4f}R")


new = []
for s, d in R.groupby("setup", sort=False):
    p = d[d.is_parent].iloc[0]
    v = d[~d.is_parent]
    v = v.assign(t_improve=v.t_improve.fillna(-99))
    best = v.sort_values("t_improve", ascending=False).iloc[0]
    new.append({"id": f"top5-1128-{s}-exec",
                "title": f"{s}: execution variants ({GRIDT.get(s, GRIDT['default'])})",
                "category": "setup", "parent": None, "tags": [ACCT[s], "top5-tune", "bdi", "bdi-1128"],
                "hypothesis": "An execution change converts the live setup's win rate into more R per trade.",
                "status": "parked", "configs_tried": len(v),
                "notes": (f"top5_1128 (PLAN.md pre-declared). {len(v)} one-knob variants. {COMMON} Parent {fmt(p)}. "
                          f"{int((v.exp_tv > 0).sum())} of {len(v)} variants exp > 0; {int(v.beats_parent.sum())} beat the parent; "
                          f"best {best['var']} ({best['knob']}) {best['exp_tv']:+.4f}R, d {best['d_tv']:+.4f}R, t {best['t_improve']}; best TRAIN+VALID t {v.t_tv.max()} vs BAR90 {p.bar90}. "
                          f"Testing bar: 0. Parent avg R without its best day {p.ex_best_day:+.4f}." + EXTRA.get(s, "") + E)})
    for _, r in v[v.beats_parent.fillna(False).astype(bool)].iterrows():
        new.append({"id": f"top5-1128-{s}-{r['var']}-{r['knob']}",
                    "title": f"{s} with {r['knob']} ({r['var']}, top5_1128 PLAN.md section 3)",
                    "category": "setup", "parent": f"top5-1128-{s}-exec",
                    "tags": [ACCT[s], "top5-tune", "bdi", "bdi-1128", "beats-parent"],
                    "hypothesis": "This execution change raises the live parent's R per trade on TRAIN and on VALID.",
                    "status": "rework", "configs_tried": len(v), "live_support": LIVE.get(r["var"], ""),
                    "notes": (f"top5_1128 beats parent: d {r['d_tv']:+.4f}R (TRAIN {r['d_train']:+.4f}, VALID {r['d_valid']:+.4f}), "
                              f"day-clustered t {r['t_improve']} vs setup bar {BARS[s]}. Variant {fmt(r)}. Fails the Testing bar "
                              f"(variant still loses after costs in at least one period or in up/down sessions). " + COMMON + E)})
with open(OUT / "backlog_proposals.jsonl", "w") as fh:
    for n in new:
        fh.write(json.dumps({"added": "2026-11-28", "source": SRC, "module": None, "variant": None, **n}) + "\n")
print(len(new), "proposals written")
