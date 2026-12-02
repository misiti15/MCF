"""Markdown tables for REPORT.md from out/*.json (all splits).  python tables.py > out/tables.md
Educational only - not financial advice."""
import json
import pandas as pd
import idlib as L

O = L.HERE / "out"
SPL = ["FIT", "CHECK", "T2"]
pc = lambda x: "" if x is None or x != x else f"{100 * x:+.1f}%"
f2 = lambda x: "" if x is None or x != x else f"{x:.2f}"
print("# Intraday options study - tables\n\n*Educational only - not financial advice.*\n")

# Part B frozen configs
cfg = json.load(open(L.HERE / "configs.json"))
R = {s: json.load(open(O / f"results_{s}.json")) for s in SPL if (O / f"results_{s}.json").exists()}
print("## Frozen configs (headline: costs x1.5, real exit fills)\n")
print("| id | split | n | mean | t | median | win | green days | green weeks | best-day share | mean w/o best day | matched random | gap (t) | gap vs all-name random (t) | calls mean / gap t | puts mean / gap t | fallback share | incl. fallback mean | x1.0 mean (gap t) | x2.25 mean (gap t) |")
print("|" + "---|" * 21)
for c in cfg:
    for s in SPL:
        if s not in R:
            continue
        h = R[s]["configs"][c["id"]]["headline"]; a = R[s]["configs"][c["id"]]["measured_x1.0"]; b = R[s]["configs"][c["id"]]["stress_x2.25"]
        print(f"| {c['id']} | {s} | {h['n']} | {pc(h['mean'])} | {f2(h['t'])} | {pc(h['med'])} | {100*h['win']:.0f}% | "
              f"{100*h['green_days']:.0f}% | {100*h['green_weeks']:.0f}% of {h['weeks']} | {f2(h['best_day_share'])} | {pc(h['mean_wo_best'])} | "
              f"{pc(h['rand_mean'])} | {pc(h['gap'])} ({f2(h['gap_t'])}) | {pc(h['gap_all'])} ({f2(h['gap_t_all'])}) | "
              f"{pc(h['calls']['mean'])} / {f2(h['calls']['gap_t'])} (n {h['calls']['n']}) | {pc(h['puts']['mean'])} / {f2(h['puts']['gap_t'])} (n {h['puts']['n']}) | "
              f"{100*h['fb_share']:.1f}% | {pc(h['incl_fallback']['mean'])} | {pc(a['mean'])} ({f2(a['gap_t'])}) | {pc(b['mean'])} ({f2(b['gap_t'])}) |")
print()
for c in cfg:
    print(f"- **{c['id']}**: {c['label']}")
print()

# practices
for s in SPL:
    p = O / f"practices_{s}.json"
    if not p.exists():
        continue
    P = json.load(open(p))
    print(f"## Mechanics, {s} (signals pooled vs random control; MKT entry; hold to 15:50 unless stated)\n")
    C = pd.DataFrame(P["contract"])
    piv = C.pivot_table(index=["kind", "dte_b"], columns="dl", values="mean")
    print("Contract (mean % of premium):\n")
    print("| kind | DTE | 0.3 | 0.5 | 0.7 |\n|---|---|---|---|---|")
    for (k, b), r in piv.iterrows():
        print(f"| {k} | {b} | " + " | ".join(pc(r.get(x)) for x in (0.3, 0.5, 0.7)) + " |")
    W = pd.DataFrame(P["window"])
    print("\nWindow: " + "; ".join(f"{r['kind']} {r['win']} {pc(r['mean'])} (n {r['n']})" for r in W.to_dict("records")))
    S = pd.DataFrame(P["side"])
    print("\nCalls vs puts: " + "; ".join(f"{r['kind']} {'calls' if r['side'] > 0 else 'puts'} {pc(r['mean'])} (n {r['n']})" for r in S.to_dict("records")))
    st = P["style"]
    print(f"\nEntry style: limit filled {100*st['lmt_fill_rate']:.0f}% of the time; on filled trades limit {pc(st['lmt_mean'])} vs market "
          f"{pc(st['mkt_mean_on_lmt_filled'])}; market on the trades the limit missed {pc(st['mkt_mean_on_lmt_unfilled'])}; "
          f"limit+chase minus market {pc(st['lmtc_minus_mkt'])} (t {f2(st['lmtc_minus_mkt_t'])}).\n")
    E = pd.DataFrame(P["exits"])
    piv = E.pivot_table(index="rule", columns=["kind", "dte_b"], values="mean")
    cols = [("SIGNAL", b) for b in ("0", "1-2", "3-7", "8-14")] + [("RAND", b) for b in ("0", "1-2", "3-7", "8-14")]
    print("Exits (0.5 delta, mean % of premium):\n")
    print("| rule | " + " | ".join(f"{k} {b}" for k, b in cols) + " |\n|" + "---|" * (len(cols) + 1))
    for r, row in piv.iterrows():
        print(f"| {r} | " + " | ".join(pc(row.get(c)) for c in cols) + " |")
    print()

# Part A
for s in SPL:
    p = O / f"partA_{s}.json"
    if not p.exists():
        continue
    A = json.load(open(p))
    BE = pd.DataFrame(A["be"]); FR = pd.DataFrame(A["freq"])
    BE["grp"] = BE.name.map(lambda n: "ETF" if n in L.ETFS else "single")
    print(f"## Part A, {s}: break-even move 10:00 -> 15:30 (median over names, % of price / ATR units)\n")
    print("| group | DTE | 0.3 | 0.5 | 0.7 |\n|---|---|---|---|---|")
    for (g, b), x in BE.groupby(["grp", "dte_b"]):
        cells = []
        for d in (0.3, 0.5, 0.7):
            y = x[x.dl == d]
            cells.append(f"{100*y.be.median():.2f}% / {y.be_atr.median():.2f}" if len(y) else "")
        print(f"| {g} | {b} | " + " | ".join(cells) + " |")
    FR["grp"] = FR.name.map(lambda n: "ETF" if n in L.ETFS else "single")
    print(f"\nShare of name-days reaching break-even (0.5 delta): ")
    print("| group | DTE | up (calls) | down (puts) | either way | best excursion either way |\n|---|---|---|---|---|---|")
    for (g, b), x in FR[FR.dl == 0.5].groupby(["grp", "dte_b"]):
        print(f"| {g} | {b} | {100*x.p_up.mean():.0f}% | {100*x.p_dn.mean():.0f}% | {100*x.p_either.mean():.0f}% | {100*x.p_mfe_either.mean():.0f}% |")
    P = pd.DataFrame(A["pred"])
    print(f"\nPredictability (all decision times pooled; target = move to 15:30 >= k ATR):\n")
    print("| kind | feature | n | hit | base | lift | wrong-direction rate | t |\n|---|---|---|---|---|---|---|---|")
    for r in P[P.g == "all"].to_dict("records"):
        wd = r["wrong_dir"]
        wds = "" if wd is None or wd != wd else f"{100 * wd:.1f}%"
        print(f"| {r['kind']} | {r['feature']} | {r['n']} | {100*r['hit']:.1f}% | {100*r['base']:.1f}% | {r['lift']:.2f} | {wds} | {r['t']} |")
    print()
