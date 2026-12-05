"""GY-REVIEW 1205 report: RESULTS.md, gy_review_1205.csv, catalogue rows, variants.jsonl. Educational only."""
import json, sys
from pathlib import Path
import pandas as pd
G = Path(sys.argv[1]); WT = G / "wt/research/workbench"; D = WT / "gy_review_1205"
R = json.load(open(D / "results.json")); PR = json.load(open(D / "prereg.json")); SPL = json.load(open(D / "split.json"))
T = {w: json.load(open(D / f"t_cards_{w}.json")) for w in ("T3", "T2")}
cls = pd.read_csv(G / "gy_review_1205.csv")


def f(s):
    if not s or not s.get("n"):
        return "–"
    wo = "–" if s.get("wo") is None else f"{s['wo']:+.3f}"
    return f"{s['n']} / {s['avg']:+.3f} / {wo} / {s['worst']:+.1f}"


def ft(c):
    if not c or not c.get("n"):
        return "–"
    wo = c.get("wo_best"); bs = c.get("best_share")
    return f"{c['n']} / {c['avg']:+.3f} / {'–' if wo is None else '%+.3f' % wo} / t {c['day_t']:+.1f} (LR8 {c['lr8']:+.3f})"


def clean(v):
    c3, c2 = T["T3"].get(v, {}), T["T2"].get(v, {})
    ok = all(c.get("n") and c["avg"] > 0 and (c.get("wo_best") or -1) > 0 for c in (c3, c2))
    return ok


# ---------------- per parent result rows
rows, cat, out = [], [], {}
for p, e in R.items():
    v = PR[p]
    for c in v["copies"]:
        vid = c["id"]; ck = e["legs"]["CHECK"][vid]; y2 = e["legs"]["2Y"][vid]
        wb = e["copies"][vid]
        final = "PASS (Workbench rule) but FAILS the T3/T2 deploy bar" if wb == "PASS" and not clean(vid) else (
            "PASS + T3/T2 bar: deploy" if wb == "PASS" else wb)
        rows.append(dict(parent=p, role=v["role"], copy=vid.rsplit("-", 1)[1], part=c["text"],
                         check_p=f(e["legs"]["CHECK"]["PARENT"]), check_c=f(ck), y2_p=f(e["legs"]["2Y"]["PARENT"]), y2_c=f(y2),
                         t3=ft(T["T3"].get(vid)), t2=ft(T["T2"].get(vid)), verdict=final))
        cat.append(f"| 2026-12-05 | {p} -> {vid} (GY-REVIEW 1205, {'Promise' if v['role']=='promise' else 'archive screen'}) | {json.dumps({k: w for k, w in c['spec'].items() if k != 'parent'})} | {c['text']} | "
                   f"CHECK avg {e['legs']['CHECK']['PARENT']['avg']:+.3f} -> {ck['avg'] if ck['avg'] is None else '%+.3f' % ck['avg']} (n {e['legs']['CHECK']['PARENT']['n']} -> {ck['n']}); "
                   f"2Y avg {e['legs']['2Y']['PARENT']['avg']:+.3f} -> {y2['avg']:+.3f}, w/o best {e['legs']['2Y']['PARENT']['wo']:+.3f} -> {y2['wo']:+.3f} (n {e['legs']['2Y']['PARENT']['n']} -> {y2['n']}); "
                   f"T3 {T['T3'][vid]['avg']:+.3f} / T2 {T['T2'][vid]['avg']:+.3f} LIVE-L | not kept: {final} |")
        ln = dict(id=vid, parent=p, parts=c["parts"], spec=c["spec"], date="2026-12-05", note=f"GY-REVIEW 1205: {c['text']}",
                  parent_account="graveyard", display_name=c["display_name"], status=f"{final} (not deployed)",
                  check=ck, two_year=y2, T3=T["T3"].get(vid), T2=T["T2"].get(vid))
        out.setdefault(p, []).append(ln)
    out.setdefault(p, [])
for p, ls in out.items():
    d = WT / p; d.mkdir(exist_ok=True)
    with open(d / "variants.jsonl", "a") as fh:
        for ln in ls:
            fh.write(json.dumps(ln, default=str) + "\n")
(G / "catalogue_rows.md").write_text("\n".join(cat) + "\n")
RW = pd.DataFrame(rows)

# ---------------- CSV: classification + screen columns
scr = {}
for p in R:
    e = R[p]; par2 = e["legs"]["2Y"]["PARENT"]
    scr[p] = dict(screen_copies=len(PR[p]["copies"]), screen_wb_pass=sum(1 for x in e["copies"].values() if x == "PASS"),
                  screen_deployable=sum(1 for c in PR[p]["copies"] if e["copies"][c["id"]] == "PASS" and clean(c["id"])),
                  parent_2y=f"{par2['n']}/{par2['avg']:+.3f}/{par2['wo']:+.3f}",
                  parent_T3=f"{T['T3'][p]['n']}/{T['T3'][p]['avg']:+.3f}/{T['T3'][p]['wo_best']:+.3f}",
                  parent_T2=f"{T['T2'][p]['n']}/{T['T2'][p]['avg']:+.3f}/{T['T2'][p]['wo_best']:+.3f}")
for k in ("screen_copies", "screen_wb_pass", "screen_deployable", "parent_2y", "parent_T3", "parent_T2"):
    cls[k] = cls.setup.map(lambda s: scr.get(s, {}).get(k, ""))
ONWB = {"GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-QQQgt0p3-hold-long": "WB-TOP30-1204 comeback (WB1 in Testing B)",
        "GEN-261022-08-EMAdChglem0p094-Flow3ge1-RVolDayle0p59-AM-SPYgt0p25-holdtr-short": "WB-TOP30-1204 comeback + wb_night_1204 (0 pass)",
        "GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long": "WB-TOP30-1204 comeback (0 pass)",
        "GEN-261027-03-NewLOD-DayPosle0p19-SMA20dlem0p59-LAM-SPYgt0p5-hold-long": "WB-TOP30-1204 comeback (WB1 Testing E, WB2 Testing B)",
        "NS2-sma50break-overbought-short": "WB-TOP30-1204 comeback (0 pass)", "ST4-emadn-long-am-t1s05-FD": "WB-TOP30-1204 comeback (0 pass)",
        "RW6G1-ns2-up3-vwap2sd-short-FD": "Workbench 11-16 (WB3 in Testing A)"}
cls["workbench"] = cls.setup.map(lambda s: ONWB.get(s, "GY-REVIEW 1205 (this review)" if s in R else ""))
cls.to_csv(WT / "gy_review_1205.csv", index=False)

# ---------------- RESULTS.md
L = ["Educational only — not financial advice", "",
     "# GY-REVIEW 1205 — Workbench results (scored after PREREG.md, commit 874d71a38a)", "",
     "**How it was tested.** WB-TOP30-1204 pipeline unchanged (each parent's live module + live Graveyard YAML block, lab frames, raw qualifying",
     "bars -> first-hit chain -> 1-minute exit walk -> LR8-basis costs + borrow -> the testing book as live since 12-02). CHECK = replay of the",
     "live sessions after the fit half through 2026-12-03 (the last session on the engine's disk; 12-04 not in the replay); 2Y = 2024-10-01..",
     "2026-10-08, locked block never read. Clean windows (round-5 bench, read-only cache): T3 = 2021-01-04..2022-12-30, T2 = 2023-01-03..",
     "2024-09-13, LIVE-L costs decide (LR8 alongside). Columns: n / avg R / avg R w/o best day / worst day R (T3/T2: n / avg / w/o best / day t).",
     "Rule-change context: CHECK sessions span 11-12 LR8 costs, 11-20 stop rounding / footrace, 12-02 ARENA U2 (-2R latch, 100 lots) and 12-03",
     "halt scale (research/ledger.jsonl); the replay applies the 12-02 book to parent and copy alike, so no rule change separates them.", "",
     f"**Configurations tried: {sum(v['n_configs'] for v in PR.values())} (FIT screen). Copies: {len(RW)}. Workbench-rule passes: "
     f"{int((RW.verdict.str.startswith('PASS')).sum())}. Passing the T3/T2 deploy bar too: {int((RW.verdict == 'PASS + T3/T2 bar: deploy').sum())}. Nothing deployed.**", "",
     "| Parent | role | copy | part changed | CHECK parent | CHECK copy | 2Y parent | 2Y copy | T3 copy (LIVE-L) | T2 copy (LIVE-L) | verdict |",
     "|---|---|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    L.append(f"| `{r['parent']}` | {r['role']} | `{r['copy']}` | {r['part']} | {r['check_p']} | {r['check_c']} | {r['y2_p']} | {r['y2_c']} | {r['t3']} | {r['t2']} | **{r['verdict']}** |")
L += ["", "## Parents on the clean windows (LIVE-L; LR8 in brackets)", "", "| Parent | T3 | T2 |", "|---|---|---|"]
for p in R:
    L.append(f"| `{p}` | {ft(T['T3'][p])} | {ft(T['T2'][p])} |")
L += ["", "## Teardown — live record (all accounts, identical signals once, LR8), best day vs losing days", "",
      "| Parent | live n / avg / w/o best | best day (R) | losing days | best day vs losing-day mean: SPY from open 09:50, SPY close, breadth 09:50 | where the losses sit |", "|---|---|---|---|---|---|"]
WHERE = {
    "GEN-261019-01-VWAPxUp-ATRdge3p6-FromPCATRlem0p68-OPEN-BRvwgt0p7-t05s05-long": "55 of 76 trades stopped (-64.5R); 11-25 Testing A alone -35.9R; Wednesdays -41.7R",
    "MF1-945-flowsell-vwapup": "10:xx entries -0.57R (09:5x +0.85R); SPY-up days -0.72R; 11 of 18 FIT losers were +0.5R first",
    "GEN-261020-07-RSIslopege19-LowWickge0p33-ATRdge4p4-AM-BRvwgt0p7-hold-long": "stops -117R vs held-to-close winners +64.5R; down/flat SPY days -0.51..-1.12R; Thursdays -43.9R",
    "CWT14-failbrk-pdl-p05-R2A-short": "SPY-up days -0.14R (-23.5R); flattens -28.5R; Wednesdays -19.6R",
    "CWT14-failbrk-orl-p05-long": "549 stops -646R vs 1,216 targets +495R; SPY-down days -0.27R; 11-04 bank cluster",
    "heat_fade_short-FD": "fades of up-tape days (11-18 triage: -0.61R on SPY-up days vs +0.16 down)"}
for p in R:
    d = json.load(open(D / "diag" / f"{p}.json")); a = SPL[p]["live_all"]; bv = d.get("best_vs_losing", {})
    nl = sum(1 for x in d.get("days", []) if x["R"] < 0)
    g = lambda k: "–" if not bv.get(k) or bv[k][0] is None else f"{bv[k][0]:+.2f} vs {bv[k][1]:+.2f}"
    L.append(f"| `{p}` | {a['n']} / {a['avg']:+.3f} / {a['wo']:+.3f} | {d.get('best_day')} ({bv.get('R', [0])[0]:+.1f}R) | {nl} of {len(d.get('days', []))} | "
             f"{g('spy_fo_0950')}; {g('spy_close_fo')}; {g('breadth_0950')} | {WHERE.get(p, '')} |")
L += ["", "5 worst / 5 best live trades per parent (with MFE / MAE from 1-minute bars) and the component tables (exit reason, hour, SPY day,",
      "weekday, nth entry per symbol-day, account) are in diag/<parent>.json. No candle images this round (text evidence only).", "",
      "## Read", "",
      "- **New Promise parents.** `GEN-261019-01` (Opening VWAP Cross-Up Buy): both copies lose more than the parent on CHECK (-0.93 / -0.94 vs",
      "  -0.87R); the parent's +6.7R Graveyard session (12-03, three bitcoin ETFs) is one day. `MF1-945-flowsell-vwapup` (Early Sellers Above",
      "  VWAP): WB1 *no Friday entries* meets the Workbench rule (CHECK -0.082 vs -0.103, 2Y +0.063 vs +0.023) but loses on both clean windows",
      "  (T3 -0.391, T2 -0.206 LIVE-L; the parent -0.348 / -0.209) -> not deployable (round-5 finding: the 2-year window is in-sample).",
      "- **Archive candidates.** `CWT14-failbrk-orl-p05-long` WB1 (*gap up only*) meets the Workbench rule (2Y paired t +6.4) but is",
      "  -0.162 / -0.148R on T3 / T2: it loses less, it does not win. heat_fade_short-FD and the PDL short: no copy passes CHECK; every",
      "  parent and copy is negative on T3 and T2 (day t -5 to -12). GEN-261020-07: no copy passes; its parent's 2-year is +0.039R",
      "  (w/o best day -0.038), T3 -0.156, T2 +0.001 (w/o best day -0.030).",
      "- Families (Remedies rule): gates on SPY/QQQ state 4 copies, 0 deployable; liquidity / ATR / breadth / weekday / gap-side 7 copies, 2",
      "  Workbench passes, 0 deployable; exit geometry 1 copy, 0. No copy improved T3 and T2 both above zero.", "",
      "Educational only — not financial advice"]
(D / "RESULTS.md").write_text("\n".join(L) + "\n")
print(RW[["parent", "copy", "verdict"]].to_string())
