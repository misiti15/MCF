"""RESULTS.md + results.json + cards.csv for WB-NIGHT-1204. Educational only - not financial advice."""
import json, csv, sys
N = "/tmp/claude-0/s/804116598332/scratchpad/n1204/"
D = "/tmp/claude-0/s/804116598332/scratchpad/mech1204/research/workbench/wb_night_1204/"
C = {}
for w in ("w1/cards_w1.json", "w2/cards_w2.json", "w3/cards_w3.json"):
    C.update(json.load(open(N + w)))
LS = json.load(open(N + "w1/late_split.json"))
TA = json.load(open(N + "tierA_cards.json"))
def seat(v):
    c, y = v["legs"]["CHECK"]["copy"], v["legs"]["2Y"]["copy"]
    ok = v["verdict"] == "PASS" and all((x.get("avg") or -1) > 0 and (x.get("wo") or -1) > 0 for x in (c, y)) and v.get("wave") != "W1-LATE1430L"
    return ok
for k, v in C.items():
    v["seat_worthy"] = seat(v)
    if v["verdict"] == "PASS" and not v["seat_worthy"]:
        v["seat_note"] = "rule pass, not seat-worthy (coordinator bar 12-04: profitable + positive w/o best day on both legs, CHECK not overlapping the motivating evidence, not a filtered subset of the parent's bet; consultant review W4)"
for k, v in C.items():
    if k in LS: v["check_split_1120"] = LS[k]
json.dump(dict(round="WB-NIGHT-1204", configs_scored=len(C), copies=C, prior_tier_a_recards=TA,
               note="cards: n / avg R / avg R w/o best day (wo) / w/o top-2 days (wo2) / best-day share / day t / worst day / total, after costs (LR8 + borrow), testing book as live since 12-02. Educational only - not financial advice."),
          open(D + "results.json", "w"), indent=1)
with open(D + "cards.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["copy", "parent", "wave", "change", "leg", "who", "n", "days", "avg", "wo", "wo2", "best_share", "day_t", "worst", "total", "verdict", "tier"])
    for src, d in (("night", C), ("prior_tierA", TA)):
        for k, v in d.items():
            for leg, L in v["legs"].items():
                for who in ("parent", "copy"):
                    x = L[who]; w.writerow([k, v["parent"], v.get("wave", src), v["change"], leg, who] + [x.get(c) for c in ("n", "days", "avg", "wo", "wo2", "best_share", "day_t", "worst", "total")] + [v["verdict"], v.get("tier")])
def f(x, k):
    v = x.get(k); return "–" if v is None else (f"{v:+.3f}" if k in ("avg", "wo", "wo2") else (f"{v:.0%}" if k == "best_share" else (f"{v:+.2f}" if k in ("day_t", "worst") else str(v))))
def cell(x): return " / ".join(f(x, k) for k in ("n", "avg", "wo", "wo2", "best_share", "day_t", "worst")) if x.get("n") else "0"
def table(keys, src):
    L = ["| copy | change (vs parent) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | verdict |", "|---|---|---|---|---|---|---|"]
    for k in keys:
        v = src[k]; c, y = v["legs"]["CHECK"], v["legs"]["2Y"]
        vd = f"**PASS Tier {v['tier']}**" if v["verdict"] == "PASS" else v["verdict"]
        L.append(f"| `{k.replace(v['parent'], v['parent'][:13] + '…')}` | {v['change']} | {cell(c['parent'])} | {cell(c['copy'])} | {cell(y['parent'])} | {cell(y['copy'])} | {vd} |")
    return "\n".join(L)
waves = {}
for k, v in C.items(): waves.setdefault(v["wave"], []).append(k)
md = open(D + "RESULTS_head.md").read() if False else None
out = [open(N + "results_intro.md").read()]
for wv, title in (("W1-near", "Wave 1a — near-contender (exit only, proven parent)"), ("W1-tierB", "Wave 1b — Tier B copies + ONE mechanism change"),
                  ("W1-GY", "Wave 1c — Graveyard promise parent"), ("W1-LATE1430L", "Wave 1d — generic remedy LATE1430-L (consultant item 2), every long parent"),
                  ("W2-near", "Wave 2a — near-contender (exit only)"), ("W2-GY", "Wave 2b — Graveyard Tier A copy + ONE change"), ("W3-reps", "Wave 3 — reps (frequency) for a clean near-contender")):
    if wv in waves:
        out += ["", f"### {title}", "", table(waves[wv], C)]
out += ["", open(N + "results_tail.md").read(), "", "### Prior Tier A copies (wb_top30_1204) re-carded with the robustness columns (no new configuration)", "",
        table(list(TA), TA), "", "Educational only - not financial advice."]
open(D + "RESULTS.md", "w").write("\n".join(out))
print("ok", len(C))
