"""RESULTS.md (round folder), per-parent DIAGNOSIS_1204.md (lineage folders), results.json, catalogue evidence lines,
variants.jsonl verdict updates. Usage: python reports.py WBT WT results.json. Educational only - not financial advice."""
import json, sys, re
from pathlib import Path
import numpy as np, pandas as pd
SP = Path(sys.argv[1]).resolve(); WT = Path(sys.argv[2]).resolve(); RES = json.load(open(sys.argv[3]))
R = WT / "research/workbench/wb_top30_1204"
PR = json.load(open(SP / "prereg.json")); S = json.load(open(SP / "screen.json")); split = json.load(open(SP / "split.json"))
NAMES = {"primary": "Testing H", "testing": "Testing G", "testing2": "Testing A", "explore1": "Testing B", "livelab": "Testing C",
         "testingd": "Testing D", "testinge": "Testing E", "testingf": "Testing F", "gen": "Setup Generator", "graveyard": "Graveyard"}
U = pd.DataFrame({"account": {p: f"{NAMES.get(v['account'], v['account'])} ({v['account']})" for p, v in json.load(open(SP / "blocks_live.json")).items()}})
order = list(PR)  # priority order (prereg.json keeps the round order)
blocks = json.load(open(SP / "blocks_live.json"))
tx = pd.read_pickle(SP / "tx.pkl")
par = pd.read_csv(SP / "parity.csv")
EXIT100 = [p for p in order if split[p]["live_all"]["n"] >= 100 and split[p]["live_all"]["avg"] < 0]
CWT1214 = [p for p in order if p.startswith(("CWT12", "CWT14"))]
ED = "Educational only — not financial advice"


def f3(x):
    return "–" if x is None else (f"{x:+.3f}" if isinstance(x, float) else str(x))


def leg(s):
    return f"{s['n']} / {f3(s['avg'])} / {f3(s['wo'])} / {f3(s['worst'])}" if s["n"] else "0 / – / – / –"


def flags(e, cid):
    """honesty flags on a PASS: where it only 'meets' by tolerance, thin CHECK evidence, one-day CHECK records."""
    out = []
    for leg in ("CHECK", "2Y"):
        a, b = e["legs"][leg]["PARENT"], e["legs"][leg][cid]
        if b["avg"] is not None and a["avg"] is not None and b["avg"] < a["avg"]:
            out.append(f"{leg} avg below parent ({b['avg']:+.3f} vs {a['avg']:+.3f}; meets by the 0.01R / 95% tolerance)")
        if b["avg"] == a["avg"] and b["n"] == a["n"]:
            out.append(f"{leg} identical to parent (the change never bit there)")
        pd_ = b.get("paired") or {}
        if pd_.get("t") is not None and pd_["t"] <= -1.5:
            out.append(f"{leg} day-paired diff negative (t {pd_['t']})")
    neg = [leg for leg in ("CHECK", "2Y") if (e["legs"][leg][cid]["avg"] or 0) <= 0]
    if neg:
        out.insert(0, "copy still loses after costs on " + " and ".join(f"{leg} ({e['legs'][leg][cid]['avg']:+.3f})" for leg in neg) + ": better than its parent, not yet profitable")
    ck = e["legs"]["CHECK"][cid]
    if ck["days"] <= 3:
        out.append(f"thin CHECK: {ck['n']} trades on {ck['days']} sessions")
    if ck.get("best_share") is not None and ck["best_share"] >= 0.5:
        out.append(f"CHECK best day = {ck['best_share']:.0%} of its R")
    return out


def fam(c):
    k = c["pid"]
    if "+" in k:
        return "combo"
    return k.split("-")[0] + ":" + ("geom" if k.startswith("E-geom") else k.split("-")[1])


def trades_desc(p):
    b = blocks[p]["block"]; x = tx[tx.strategy == p]
    side = "long" if p.endswith("long") or x.side.mean() > 0 else "short"
    top = ", ".join(x.symbol.value_counts().head(8).index)
    return dict(side=side, window=b.get("window"), min_adv=b.get("min_adv"), symbols=("module list (index/sector/leveraged ETFs)" if b.get("symbols") == "module" else "scanner universe (lab universe, min_adv floor)"),
                top_live_symbols=top)


rows, fams, passes, allc = [], {}, [], []
for p in order:
    e = RES.get(p); pr = PR[p]
    if not pr["copies"]:
        rows.append((p, None, None, None, None, "no copy (no part met the FIT pick rule)"))
        continue
    for c in pr["copies"]:
        ck = e["legs"]["CHECK"]; y2 = e["legs"]["2Y"]
        v = e["copies"][c["id"]]
        rows.append((p, c, ck["PARENT"], ck[c["id"]], (y2["PARENT"], y2[c["id"]]), v))
        allc.append((p, c, ck["PARENT"], ck[c["id"]], y2["PARENT"], y2[c["id"]], v))
        if v == "PASS":
            passes.append((p, c))
# family effect (Remedies rule)
F = {}
for p, c, a, b, a2, b2, v in allc:
    k = fam(c)
    d = F.setdefault(k, dict(n=0, ck_up=0, ck_dn=0, ck_d=[], y_up=0, y_dn=0, y_d=[], passes=0))
    d["n"] += 1; d["passes"] += v == "PASS"
    if a["n"] and b["n"]:
        dd = b["avg"] - a["avg"]; d["ck_d"].append(dd); d["ck_up" if dd > 0 else ("ck_dn" if dd < 0 else "ck_eq")] = d.get("ck_up" if dd > 0 else ("ck_dn" if dd < 0 else "ck_eq"), 0) + 1
    if a2["n"] and b2["n"]:
        dd = b2["avg"] - a2["avg"]; d["y_d"].append(dd); d["y_up" if dd > 0 else ("y_dn" if dd < 0 else "y_eq")] = d.get("y_up" if dd > 0 else ("y_dn" if dd < 0 else "y_eq"), 0) + 1
tot_cfg = sum(v["n_configs"] for v in S.values())
ncop = len(allc)
L = [ED, "", "# WB-TOP30-1204 — Workbench round on every setup that entered the top 30 in the last two weeks", "",
     f"Owner 2026-12-04. 52 parents (46 live in Testing A-H / Gen, 6 in the Graveyard), {ncop} pre-registered copies on "
     f"{sum(1 for p in order if PR[p]['copies'])} parents (PREREG.md, pushed before scoring, sha256 in PREREG.sha256). "
     f"**Configurations tried: {tot_cfg}** in the FIT screen (each scored copy is one of them; no new configuration was tried "
     f"after the pre-registration). **Passes: {len(passes)} of {ncop}.**", "",
     "**How it was tested.** One pipeline for parent and copy: each parent's live module + live YAML block (live trunk config), "
     "lab frames (research/history2y build_frames over one GET-only Alpaca SIP 1-minute cache 2024-09-16..2026-12-03, rebuilt "
     "12-04 after the container was replaced; CWT head rows from prep.one; ETB share from the mcf-data-borrow records), raw "
     "qualifying bars -> first-hit / refire chain -> 1-minute exit walk (solo_1130 walk_ext rules, vectorised, parity 532/532) -> "
     "LR8-basis costs + short borrow -> the testing book as live since 12-02 (100 lots / setup, <= 3 per symbol, stop-cost filter "
     "0.15R, -2R per-setup daily latch, shorts ETB, price >= $5). FIT = first ceil(D/2) live traded sessions (choice only); "
     "CHECK = the replay of every session after the fit half through 2026-12-03; 2Y = 2024-10-01..2026-10-08 (before the live "
     "era), locked block 2024-11-01..2025-02-28 never read. PASS = copy avg R after costs meets or exceeds the parent's (within "
     "0.01R or >= 95%) on BOTH legs and is not worse on avg R w/o best day or worst day by more than 0.02R / 10%; < 10 check "
     "trades = no evidence = FAIL. The paired shadow A/B (C3-WB rule 4) remains the final pass for any deployed copy.", "",
     "**Rule-change context (research/ledger.jsonl) inside the live window 10-09..12-04.** LR8 after-cost R + Testing D/E/F "
     "(11-12); TSZ1 testing half size, SPY-exit engine, Workbench WB copies (11-17); GY-BENCH (11-18); C3 reforms incl. EXIT100 / "
     "C3-WB (11-19); stop rounding, footrace exit (11-20); brake-burst / ww-protect (11-23); ETF stop50 (11-30); ARENA-1201 U2 "
     "testing rules -2R latch + 100 lots, SHOCK-V (12-02); halt scale (12-03). The replay applies the 12-02 book rules to parent "
     "and copy alike on every session, so none of these changes separates a parent from its copy; the LIVE figures quoted "
     "(fit split, proven flag) span all of them.", "",
     "**Replay vs live (parity.csv).** Live symbol-days found in the replay: median "
     f"{par.live_symdays_in_replay.median():.2f} (range {par.live_symdays_in_replay.min():.2f}-{par.live_symdays_in_replay.max():.2f}); "
     "lowest on L3-* (refire, live universe wider than the lab universe) and some GEN breadth setups (breadth is the lab "
     "universe's). The verdicts compare parent and copy inside the replay, so the gap affects both alike, but it is why a "
     "replay result is not a live forecast.", "",
     "## 1. Per parent (CHECK and 2Y: n / avg R / avg R w/o best day / worst day R)", "",
     "| Parent | acct | copy | parts changed (why: FIT screen) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | Verdict |",
     "|---|---|---|---|---|---|---|---|---|"]
for p, c, a, b, y, v in rows:
    acct = U.account[p]
    if c is None:
        L.append(f"| `{p}` | {acct} | – | {v} | | | | | – |"); continue
    L.append(f"| `{p}` | {acct} | `{c['id'].rsplit('-',1)[1]}` | {c['text']} (FIT {c['fit']['avg']:+.3f} vs {PR[p]['parent_fit']['avg']:+.3f}) | {leg(a)} | {leg(b)} | {leg(y[0])} | {leg(y[1])} | **{v.split(' (')[0]}**{'' if v=='PASS' else ' ' + v[4:]} |")
L += ["", "## 2. Totals", "",
      f"- Parents processed: **52 of 52** (3 got no copy: no part met the FIT pick rule). Copies tried: **{ncop}**. "
      f"Configurations counted: **{tot_cfg}**. Passes: **{len(passes)}**.",
      "- Per family (Remedies rule; copy minus parent avg R per trade):", "",
      "| Family | copies | CHECK improved / worse | CHECK mean Δ | 2Y improved / worse | 2Y mean Δ | passes |", "|---|---|---|---|---|---|---|"]
for k, d in sorted(F.items()):
    L.append(f"| {k} | {d['n']} | {d['ck_up']} / {d['ck_dn']} | {np.mean(d['ck_d']) if d['ck_d'] else 0:+.3f} | {d['y_up']} / {d['y_dn']} | {np.mean(d['y_d']) if d['y_d'] else 0:+.3f} | {d['passes']} |")
L += ["", "## 3. Passes — where they can go", "",
      "A PASS means the copy meets or beats its parent on both legs under the pre-registered rule; it does not mean the copy is "
      "profitable. Each pass carries flags: copies whose avg R after costs is still <= 0 on a leg, passes that only 'meet' by the "
      "0.01R / 95% tolerance, thin CHECK records (<= 3 sessions) and CHECK records carried by one day. The paired shadow A/B "
      "remains the final pass.", ""]
if not passes:
    L.append("No copy passed both legs.")
for p, c in passes:
    t = trades_desc(p)
    fl = flags(RES[p], c["id"])
    L.append(f"- **`{c['id']}`** ({c['display_name']}). {'**Clean pass.**' if not fl else '**Flags: ' + '; '.join(fl) + '.**'} Parent account **{U.account[p]}** (twins apart: not there). "
             f"Trades {t['side']}, window {t['window']}, min_adv {t['min_adv']:,.0f}, {t['symbols']}; most-traded live symbols "
             f"{t['top_live_symbols']}. Config stub `{c['config']}`, module `{c['module']}`.")
L += ["", "## 4. Previously barred parents (run on the owner's 12-04 instruction; same pass rule)", ""]
for p in EXIT100 + CWT1214:
    why = "EXIT100 (losing, 100+ live trades)" if p in EXIT100 else "C3-WB rule 6 (CWT12 / CWT14 closed to variants)"
    vs = [f"`{c['id'].rsplit('-',1)[1]}` {RES[p]['copies'][c['id']].split(' (')[0]}" for c in PR[p]["copies"]] or ["no copy"]
    L.append(f"- `{p}` — {why}: {', '.join(vs)}.")
# ---------------- Graveyard comebacks (owner GY-REVIEW 2026-12-04)
GYP = SP / "prereg_gy.json"; GYR = SP / "results_gy.json"; GYS = SP / "screen_gy.json"
gy_passes = []
if GYP.exists() and GYR.exists():
    PRg = json.load(open(GYP)); RSg = json.load(open(GYR)); Sg = json.load(open(GYS))
    ncfg = sum(v["n_configs"] for v in Sg.values()); ncp = sum(len(v["copies"]) for v in PRg.values())
    L += ["", "## 5. Graveyard comebacks (owner GY-REVIEW 2026-12-04)", "",
          "Owner: \"tear off the negative aspects and make new copies; consider new conditions or rules to make them more efficient.\" "
          "Six Graveyard setups, run with the same split / pipeline / pass rule as the round; gate copies preferred (a qualifying "
          "G part is picked before any E part), plus three pre-registered market-state gates taken from the teardown (SPY on the "
          "trade's side >= 0.3%, skip SPY >= 0.3% against, breadth on the trade's side). The live record used for the split is "
          "the setup's full live record (all accounts it ran in). One-day evidence is not a pass. Copies that pass go to a testing "
          "account (Testing A-H), never the Graveyard.", "",
          f"**Configurations tried: {ncfg}. Copies: {ncp}. Passes: "
          f"{sum(1 for v in RSg.values() for x in v['copies'].values() if x == 'PASS')}.**", "",
          "### Teardown: the best day vs the losing days (live, all accounts)", "",
          "| Parent | live n / avg R / w/o best day | best day (R, trades) | losing days | best day vs losing-day mean: SPY from open at 09:50, at close; breadth 09:50; first entry hour |",
          "|---|---|---|---|---|"]
    for p in PRg:
        d = json.load(open(SP / "diag" / f"{p}.json")); la = split[p]["live_all"]; bv = d["best_vs_losing"]
        nl = sum(1 for x in d["days"] if x["R"] < 0)
        def g(k, i):
            v = bv[k][i]
            return "–" if v is None else f"{v:+.2f}"
        L.append(f"| `{p}` | {la['n']} / {f3(la['avg'])} / {f3(la['wo'])} | {d['best_day']} ({bv['R'][0]:+.1f}R, {int(bv['n'][0])}) | {nl} of {len(d['days'])} "
                 f"(mean {g('R',1)}R) | SPY09:50 {g('spy_fo_0950',0)} vs {g('spy_fo_0950',1)}; SPY close {g('spy_close_fo',0)} vs {g('spy_close_fo',1)}; "
                 f"breadth {g('breadth_0950',0)} vs {g('breadth_0950',1)}; first entry {g('first_h',0)}h vs {g('first_h',1)}h |")
    L += ["", "### Copies and verdicts (CHECK and 2Y: n / avg R / avg R w/o best day / worst day R)", "",
          "| Parent | copy | parts changed (why: FIT screen) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | Verdict |", "|---|---|---|---|---|---|---|---|"]
    for p, pr in PRg.items():
        if not pr["copies"]:
            L.append(f"| `{p}` | – | no copy (no part met the FIT pick rule) | | | | | – |"); continue
        e = RSg[p]
        for c in pr["copies"]:
            v = e["copies"][c["id"]]
            L.append(f"| `{p}` | `{c['id'].rsplit('-',1)[1]}` | {c['text']} (FIT {c['fit']['avg']:+.3f} vs {pr['parent_fit']['avg']:+.3f}) | "
                     f"{leg(e['legs']['CHECK']['PARENT'])} | {leg(e['legs']['CHECK'][c['id']])} | {leg(e['legs']['2Y']['PARENT'])} | {leg(e['legs']['2Y'][c['id']])} | "
                     f"**{v.split(' (')[0]}**{'' if v=='PASS' else ' ' + v[4:]} |")
            if v == "PASS":
                gy_passes.append((p, c))
    for p, c in gy_passes:
        x = tx[tx.strategy == p]; b = json.load(open(SP / "blocks_live.json"))[p]["block"]
        fl = flags(RSg[p], c["id"])
        L.append(f"- PASS **`{c['id']}`** ({'clean' if not fl else 'flags: ' + '; '.join(fl)}): parent now in the Graveyard -> place in a Testing A-H account. Trades "
                 f"{'long' if x.side.mean() > 0 else 'short'}, window {b.get('window')}, most-traded live symbols "
                 f"{', '.join(x.symbol.value_counts().head(8).index)}. Config stub `{c['config']}`, module `{c['module']}`.")
L += ["", "Files: PREREG.md (+ sha256), prereg.json, screen.json (every FIT-screen configuration), results.json, parity.csv, "
      "split.json, code/. Per parent: research/workbench/<parent>/DIAGNOSIS_1204.md, variants.jsonl (verdicts), copies' "
      "modules + stubs.", "", ED]
(R / "RESULTS.md").write_text("\n".join(L) + "\n")
json.dump(RES, open(R / "results.json", "w"), indent=1, default=str)
print("RESULTS rows", len(rows), "passes", len(passes))
# per-parent DIAGNOSIS + variants verdicts (round parents + Graveyard comebacks)
order_all = list(order)
if GYP.exists() and GYR.exists():
    PR.update(PRg); RES.update(RSg); S.update(Sg); order_all += list(PRg)
    for p in PRg:
        U.loc[p, "account"] = "graveyard (comeback)"
for p in order_all:
    d = json.load(open(SP / "diag" / f"{p}.json")); s = S[p]; sp = split[p]; pr = PR[p]
    bp = WT / "research/workbench" / p
    bp.mkdir(parents=True, exist_ok=True)
    D = [ED, "", f"# {p} — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)", "",
         f"Account now: **{U.account[p]}**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint {p} --style engine` "
         f"(copy: BLUEPRINT_1204.md).", "",
         f"**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {sp['live_all']}; "
         f"FIT (sessions {sp['first']}..{sp['fit_last']}, {len(sp['fit_days'])} traded) {sp['live_fit']}; CHECK {sp['live_check']}. "
         f"Proven (avg R > 0 and w/o best day > 0): **{'yes' if sp['proven'] else 'no'}** -> "
         f"{'exit / frequency parts only' if sp['proven'] else 'gate / threshold / market-state parts allowed as well'}.", "",
         "## Component analysis (live trades; [n, avg R, total R])", ""]
    for nm in ("all", "fit"):
        D.append(f"**{nm.upper()}** — " + "; ".join(f"{k}: " + ", ".join(f"{kk} {vv}" for kk, vv in v.items()) for k, v in d[nm].items() if k != "account"))
        D.append("")
    if d.get("days"):
        D += ["## Comeback teardown: every live day (all accounts)", "",
              "| date | n | R | avg | win | first entry h | SPY fo 09:50 | QQQ fo 09:50 | breadth 09:50 | SPY fo close |", "|---|---|---|---|---|---|---|---|---|---|"]
        for x in d["days"]:
            D.append(f"| {x['date']} | {x['n']} | {x['R']:+.2f} | {x['avg']:+.3f} | {x['win']:.2f} | {x['first_h']:.2f} | {x.get('spy_fo_0950')} | {x.get('qqq_fo_0950')} | {x.get('breadth_0950')} | {x.get('spy_close_fo')} |")
        D += ["", f"Best day {d['best_day']}; best day vs the mean of the losing days: " +
              "; ".join(f"{k} {v[0]} vs {None if v[1] is None else round(v[1], 3)}" for k, v in d["best_vs_losing"].items()), ""]
    D += ["## 5 worst / 5 best live trades", "", "| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |", "|" + "---|" * 16]
    for t in d["trades"]:
        D.append(f"| {t['kind']} | {t['date']} | {t['symbol']} | {t['side']} | {t['entry_et']} | {t['entry']} | {t['stop']} | {t['target']} | {t['exit_et']} | {t['exit']} | {t['reason']} | {t['r']} | {t['mfe_r']} | {t['mae_r']} | {t['hold_min']} | {t['half']} |")
    m = d["fit_losers_mfe"]
    fa = d["fit"]
    hrs = {k: v for k, v in fa["hour"].items()}
    worst_h = min(hrs.items(), key=lambda kv: kv[1][2]) if hrs else None
    sd = fa["spy_day"]
    D += ["", "## Symptoms -> parts (PARTS_CATALOGUE map)", "",
          f"- Give-back: {m['ge05']} of {m['n']} FIT losers (worst {m['n']}) were +0.5R first, {m['ge1']} were +1R first -> exhaust parts (geometry / trail / time stop)." if m["n"] else "- Give-back: no FIT losers with 1-minute bars.",
          f"- Timer: weakest FIT hour {worst_h[0]}:00 ({worst_h[1][0]} trades, {worst_h[1][2]:+.2f}R) -> window parts." if worst_h else "",
          "- Market state: FIT by SPY day " + ", ".join(f"{k} {v}" for k, v in sd.items()) + " -> SPY / QQQ gate parts.",
          "- Exits: " + ", ".join(f"{k} {v}" for k, v in fa["exit_reason"].items()) + ".",
          "- Refire / stacking: " + ", ".join(f"{k} {v}" for k, v in fa["nth_entry_symday"].items()) + ".", "",
          f"## FIT screen (replay of the FIT sessions, {s['fit_sessions']} sessions; {s['n_configs']} configurations)", "",
          f"Parent FIT replay: n {s['parent_fit']['n']}, avg {f3(s['parent_fit']['avg'])}, w/o best {f3(s['parent_fit']['wo'])}, worst day {f3(s['parent_fit']['worst'])}.", "",
          "| part | text | FIT n | avg | w/o best | worst day | qualifies |", "|---|---|---|---|---|---|---|"]
    for r in s["menu"][:10]:
        st = r["stats"]
        D.append(f"| {r['pid']} | {r['txt']} | {st['n']} | {f3(st['avg'])} | {f3(st['wo'])} | {f3(st['worst'])} | {'yes' if r['ok'] else ''} |")
    D += [f"(top 10 of {len(s['menu'])} by score; all in ../wb_top30_1204/screen.json)", "", "## Copies and verdicts", ""]
    if not pr["copies"]:
        D.append("No copy: no part met the FIT pick rule (FIT n, +0.02R avg and w/o-best-day not worse).")
    else:
        e = RES[p]
        D += ["| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |", "|---|---|---|---|---|---|---|---|"]
        for c in pr["copies"]:
            a, b = e["legs"]["CHECK"]["PARENT"], e["legs"]["CHECK"][c["id"]]
            a2, b2 = e["legs"]["2Y"]["PARENT"], e["legs"]["2Y"][c["id"]]
            D.append(f"| `{c['id']}` | {c['text']} | {leg(a)} | {leg(b)} | {leg(a2)} | {leg(b2)} | {b['paired']['mean']} ({b['paired']['t']}), {b2['paired']['mean']} ({b2['paired']['t']}) | **{e['copies'][c['id']]}** |")
    D += ["", ED]
    (bp / "DIAGNOSIS_1204.md").write_text("\n".join(D) + "\n")
    bpsrc = SP / "root/reports/workbench" / p / f"{p}.md"
    if bpsrc.exists():
        (bp / "BLUEPRINT_1204.md").write_text(bpsrc.read_text())
    # variants verdicts
    if pr["copies"]:
        vf = bp / "variants.jsonl"; lines = vf.read_text().splitlines()
        ids = {c["id"]: c for c in pr["copies"]}
        for i, ln in enumerate(lines):
            rr = json.loads(ln)
            if rr.get("id") in ids and rr.get("round") == "WB-TOP30-1204":
                e = RES[p]; cid = rr["id"]
                rr["verdict"] = e["copies"][cid].split(" (")[0]
                rr["verdict_detail"] = e["copies"][cid]
                rr["tests"] = {"check": {k: e["legs"]["CHECK"][cid][k] for k in ("n", "avg", "wo", "worst", "total")},
                               "check_parent": {k: e["legs"]["CHECK"]["PARENT"][k] for k in ("n", "avg", "wo", "worst", "total")},
                               "2y": {k: e["legs"]["2Y"][cid][k] for k in ("n", "avg", "wo", "worst", "total")},
                               "2y_parent": {k: e["legs"]["2Y"]["PARENT"][k] for k in ("n", "avg", "wo", "worst", "total")}}
                rr["status"] = "PASS: ready for a testing account (twins apart); paired shadow A/B is the final pass" if rr["verdict"] == "PASS" else "FAIL: not deployed"
                lines[i] = json.dumps(rr, default=str)
        vf.write_text("\n".join(lines) + "\n")
print("diagnoses written")
# PARTS_CATALOGUE evidence log (one row per tested copy; idempotent)
cat = WT / "research/workbench/PARTS_CATALOGUE.md"
txt = cat.read_text(); add = []
for p in order_all:
    for c in PR[p]["copies"]:
        if c["id"] in txt:
            continue
        e = RES[p]; a, b = e["legs"]["CHECK"]["PARENT"], e["legs"]["CHECK"][c["id"]]; a2, b2 = e["legs"]["2Y"]["PARENT"], e["legs"]["2Y"][c["id"]]
        v = e["copies"][c["id"]]
        add.append(f"| 2026-12-04 | {p} -> {c['id']} (WB-TOP30-1204{', GY comeback' if split[p].get('comeback') else ''}) | {' + '.join(c['parts'])} | {c['text']} | "
                   f"CHECK avg {f3(a['avg'])} -> {f3(b['avg'])}, w/o best {f3(a['wo'])} -> {f3(b['wo'])} (n {a['n']} -> {b['n']}); "
                   f"2Y avg {f3(a2['avg'])} -> {f3(b2['avg'])}, w/o best {f3(a2['wo'])} -> {f3(b2['wo'])} (n {a2['n']} -> {b2['n']}) | "
                   f"{'PASS (paired shadow A/B still the final pass)' if v == 'PASS' else 'not kept: ' + v[5:-1]} |")
if add:
    cat.write_text(txt.rstrip("\n") + "\n" + "\n".join(add) + "\n")
print("catalogue rows", len(add))
