"""Educational only - not financial advice.

KQ-16 analyst B: writes the number tables of RESULTS_B.md from data/analyst_b/results_b.json (no new computation).
  python3 b_report.py <run folder>   -> prints markdown fragments
"""
import json, sys, os
RUN = sys.argv[1]
J = json.load(open(os.path.join(RUN, "data", "analyst_b", "results_b.json")))
C = {c["n"]: c for c in J["configs"]}
f = lambda x, k=3: "n/a" if x is None or x != x else f"{x:+.{k}f}"
sh = lambda s: "> 100%" if s > 1 else f"{100 * s:.0f}%"
NM = {1: "C1 short stop width, wide vs tight third", 3: "C3 spread / stop, low vs high third",
      5: "C5 since vs before ARENA", 4: "C4 with vs against the tide", 2: "C2 core setups before vs from 13:00"}
print("#### primary\n")
print("| Cut (window) | Lots A / B | Sessions | G pooled (t) | G w/o best day / top 2 / best-day share | I inside (t) | W which-setup (t) | "
      "F fixed-effects (t; bar) | F w/o best day / top 2 / best-day share | D = I - W (t) | Setups >= 10 each side: A better / worse (sign p) | Word |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for n in (1, 3, 5, 4, 2):
    c = C[n]; s = c["level2"]
    print(f"| {NM[n]} ({c['window']}) | {s['lots_A']:,} / {s['lots_B']:,} | {s['n_sessions']} | {f(s['G'])} ({f(s['t_G'], 2)}) | "
          f"{f(s['wo1_G'])} / {f(s['wo2_G'])} / {sh(s['bestshare_G'])} | {f(s['I'])} ({f(s['t_I'], 2)}) | {f(s['W'])} ({f(s['t_W'], 2)}) | "
          f"{f(s['F'])} ({f(s['t_F'], 2)}; {s['bar']:.2f}) | {f(s['wo1_F'])} / {f(s['wo2_F'])} / {sh(s['bestshare_F'])} | "
          f"{f(s['D'])} ({f(s['t_D'], 2)}) | {s['tally_up']} / {s['tally_dn']} ({s['sign_p']:.3f}) | {s['word_after_T5']} |")
print("\n#### buckets\n")
print("| Cut | Bucket | Lots | Sessions | Avg R | Avg R w/o best day | Best-day share | Day t | Avg R w/o top 2 days |")
print("|---|---|---|---|---|---|---|---|---|")
for n in (1, 3, 5, 4, 2):
    for k, b in C[n]["buckets"].items():
        bs = "n/a (total R <= 0)" if b["best_share"] is None else f"{100 * b['best_share']:.0f}%"
        print(f"| {NM[n][:2]} | {k} | {b['lots']:,} | {b['sessions']} | {f(b['avg'])} | {f(b['wo_best'])} | {bs} | {f(b['day_t'], 2)} | {f(b['wo_top2'])} |")
print("\n#### level3 and gross\n")
print("| Cut | Level 3 I / G (level 2) | Level 3 F (t) | Before-cost G (t) | Before-cost I | Before-cost F (t) | Cost part of G / F | Paired day t of G (sessions) | Paired day t of F |")
print("|---|---|---|---|---|---|---|---|---|")
for n in (1, 3, 5, 4, 2):
    c = C[n]; s2, s3 = c["level2"], c["level3"]; g = c.get("gross2")
    gg = (f"{f(g['G'])} ({f(g['t_G'], 2)}) | {f(g['I'])} | {f(g['F'])} ({f(g['t_F'], 2)}) | {f(s2['G'] - g['G'])} / {f(s2['F'] - g['F'])}"
          if g else "not required | | | ")
    pd_ = f"{f(s2['paired_t_G'], 2)} ({s2['paired_n_G']}) | {f(s2['paired_t_F'], 2)}" if "paired_t_G" in s2 else "whole-session flag | "
    print(f"| {NM[n][:2]} | {s3['I'] / s3['G']:.2f} ({s2['I'] / s2['G']:.2f}) | {f(s3['F'])} ({f(s3['t_F'], 2)}) | {gg} | {pd_} |")
for title, ns in (("market-adjusted (arena, Live, B's own beta)", (20, 21, 24, 25, 28, 29, 26, 27, 22, 23)),
                  ("own-setup thirds (arena, Live, R after LR8 costs)", (30, 31, 32, 33)),
                  ("Graveyard (own table, Live, R after LR8 costs)", (34, 35, 36, 37, 38, 39)),
                  ("W1 What-if vs Live, two sources, before costs (A = taken Live, B = blocked What-if)", (40, 41))):
    print(f"\n#### {title}\n")
    print("| n | Cut | Window | Lots A / B | Sessions | Avg R A / B (w/o best day A / B) | G (t) | G w/o best day / top 2 | I | W | F (t) | F w/o best day / top 2 / best-day share | p of F | BH 10% (B's 22 / scaled to 36) | Tally A better / worse |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for n in ns:
        c = C[n]; s = c["level2"]; b = list(c["buckets"].values())
        print(f"| {n} | {c['cut']}{' (Testing H)' if c['who'] == 'testing_h' else ''} | {c['window']} | {s['lots_A']:,} / {s['lots_B']:,} | {s['n_sessions']} | "
              f"{f(b[0]['avg'])} / {f(b[1]['avg'])} ({f(b[0]['wo_best'])} / {f(b[1]['wo_best'])}) | {f(s['G'])} ({f(s['t_G'], 2)}) | "
              f"{f(s['wo1_G'])} / {f(s['wo2_G'])} | {f(s['I'])} | {f(s['W'])} | {f(s['F'])} ({f(s['t_F'], 2)}) | "
              f"{f(s['wo1_F'])} / {f(s['wo2_F'])} / {sh(s['bestshare_F'])} | {s['p_F']:.4f} | "
              f"{'flag' if s['bh10_within_B22'] else '-'} / {'flag' if s['bh10_vs_36'] else '-'} | {s['tally_up']} / {s['tally_dn']} |")
print("\n#### T5\n")
print("| Cut | Draws | Placebo mean F | sd of F | Share abs(t) above the 5% point | 99th pct abs(t) | Registered bar | Bar used | Mean within 0.005 | Share <= 7.5% |")
print("|---|---|---|---|---|---|---|---|---|---|")
for k in ("C1", "C3", "C5", "C4", "C2"):
    p = J["checks"]["T5"][k]
    print(f"| {k} | {p['draws']} | {f(p['mean_F'])} | {p['sd_F']:.3f} | {100 * p['share_abs_t_above_5pct_point']:.1f}% | {p['p99_abs_t']:.2f} | {p['bar']:.2f} | "
          f"{p['bar_used']:.2f} | {'yes' if p['mean_pass'] else 'NO'} | {'yes' if p['reject_pass'] else 'NO'} |")
