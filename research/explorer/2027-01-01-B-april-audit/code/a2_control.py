"""B25 task A2 - the control: is the April 2025 week special, or would any week do?
Educational only - not financial advice.

Source label: 2-year screen (the 200 GEN-POOL-1222 rules, rebuilt by b2_build.py; reproduction gate 200/200).
Cost basis: LR8 (primary) and the screen's own production cost (beside it). No trade is re-simulated here:
this script only re-sums results/pool_days.csv.gz with some sessions left out. No new window, threshold or
filter enters the verdict; everything beyond the pre-registered test is labelled "description".
The locked block 2024-11-01..2025-02-28 is not in the input files and is never read; runs never span its gap.

For every run of 7 consecutive panel sessions (panel's own calendar, never across the locked-block gap):
  leave the run out, then
  (a) how many of the 200 rules have a per-trade average R > 0          [the ONE pre-registered pool test]
  (b) the pool's mean of the per-rule average R (and the per-trade pooled average beside it)
  (c) the same for the 111 shorts and the 89 longs
  (d) rankings over all runs and over runs that lie fully inside the train period (to 2025-12-31);
      also the tier-1 rule re-applied (train avg > 0 and valid avg > 0 with the run left out).
Rank 1 = most damaging. Percentile = share of runs at least as damaging as the April run (ties counted
against April, i.e. the conservative reading), with the strict count beside it.

    python a2_control.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[1]
RES, CH = HERE / "results", HERE / "charts"
REPO = HERE.parents[2]
APRIL = ["2025-04-03", "2025-04-04", "2025-04-07", "2025-04-08", "2025-04-09", "2025-04-10", "2025-04-11"]
L = 7
GAP_AFTER = "2024-10-31"            # last session before the locked block
NOTE = "Educational only - not financial advice."


def load():
    panel = pd.read_csv(RES / "panel_days.csv")
    days = panel.date.tolist()
    assert days == sorted(days) and len(days) == 478
    assert not any("2024-11-01" <= d <= "2025-02-28" for d in days), "locked block in panel"
    pd_ = pd.read_csv(RES / "pool_days.csv.gz")
    assert not pd_.date.between("2024-11-01", "2025-02-28").any()
    pool = pd.read_csv(REPO / "research/gen_pool_1222/pool.csv", usecols=["pool_id", "side"])
    ids = pool.pool_id.tolist()
    assert len(ids) == 200 and set(pd_.pool_id) <= set(ids)
    ri = {p: i for i, p in enumerate(ids)}
    di = {d: i for i, d in enumerate(days)}
    N = np.zeros((200, len(days)))
    R = {"lr8": np.zeros((200, len(days))), "screen": np.zeros((200, len(days)))}
    r_, d_ = pd_.pool_id.map(ri).values, pd_.date.map(di).values
    N[r_, d_] = pd_.n.values
    R["lr8"][r_, d_] = pd_.sum_r_lr8.values
    R["screen"][r_, d_] = pd_.sum_r_screen.values
    assert (pd_.n == pd_.n_lr8).all()
    side = pool.side.values
    train = (panel.split == "train").values
    return days, train, side, N, R


def runs_index(days):
    """all starts s such that sessions s..s+6 are consecutive in the panel and do not span the gap."""
    g = days.index(GAP_AFTER)                      # last index of segment 1
    segs = [(0, g), (g + 1, len(days) - 1)]
    starts = [s for a, b in segs for s in range(a, b - L + 2)]
    return segs, starts


def score(N, Rm, keep, train, side):
    """keep: bool mask over days (True = session stays) or 2-D mask per rule. Returns dict of measures."""
    if keep.ndim == 1:
        keep = np.broadcast_to(keep, N.shape)
    n = (N * keep).sum(1)
    r = (Rm * keep).sum(1)
    avg = np.where(n > 0, r / np.maximum(n, 1), np.nan)
    ntr, rtr = (N * keep * train).sum(1), (Rm * keep * train).sum(1)
    nva, rva = (N * keep * ~train).sum(1), (Rm * keep * ~train).sum(1)
    atr = np.where(ntr > 0, rtr / np.maximum(ntr, 1), np.nan)
    ava = np.where(nva > 0, rva / np.maximum(nva, 1), np.nan)
    out = {}
    for tag, m in (("all", np.ones(200, bool)), ("short", side == "short"), ("long", side == "long")):
        out[f"pos_{tag}"] = int((avg[m] > 0).sum())
        out[f"mean_avg_{tag}"] = float(np.nanmean(avg[m]))
        out[f"pooled_avg_{tag}"] = float(r[m].sum() / n[m].sum())
        out[f"train_pos_{tag}"] = int((atr[m] > 0).sum())
        out[f"tier1_{tag}"] = int(((atr[m] > 0) & (ava[m] > 0)).sum())
        out[f"mean_train_avg_{tag}"] = float(np.nanmean(atr[m]))
    return out, avg


def rank_of(vals, target):
    """vals: array of a measure where LOWER = more damaging; target = April's value (one of vals)."""
    vals = np.asarray(vals, float)
    strict = int((vals < target - 1e-12).sum())
    ties = int((np.abs(vals - target) <= 1e-12).sum())
    n = len(vals)
    return {"runs": n, "more_damaging": strict, "tied_incl_april": ties, "rank_best_case": strict + 1,
            "rank_worst_case": strict + ties, "pctile_from_most_damaging_conservative": round(100 * (strict + 1) / n, 2),
            "pctile_counting_ties_as_less_damaging": round(100 * (strict + ties) / n, 2)}


def main():
    days, train, side, N, R = load()
    segs, starts = runs_index(days)
    a0 = days.index(APRIL[0])
    assert days[a0:a0 + L] == APRIL, "April window is not 7 consecutive panel sessions"
    assert a0 in starts
    nd = len(days)
    rows, base = [], {}
    for basis in ("lr8", "screen"):
        b, avg_full = score(N, R[basis], np.ones(nd, bool), train, side)
        base[basis] = b
        posfull = avg_full > 0
        for s in starts:
            keep = np.ones(nd, bool)
            keep[s:s + L] = False
            o, avg = score(N, R[basis], keep, train, side)
            o.update(basis=basis, start=days[s], end=days[s + L - 1], start_idx=s,
                     in_train=bool(train[s:s + L].all()), in_valid=bool((~train[s:s + L]).all()),
                     is_april=(s == a0), overlaps_april=bool(abs(s - a0) < L),
                     trades_dropped=int(N[:, s:s + L].sum()), sum_r_dropped=float(R[basis][:, s:s + L].sum()),
                     sum_r_dropped_short=float(R[basis][side == "short", s:s + L].sum()),
                     sum_r_dropped_long=float(R[basis][side == "long", s:s + L].sum()))
            # description: of the rules positive with everything in, how many become <= 0
            for tag, m in (("all", np.ones(200, bool)), ("short", side == "short"), ("long", side == "long")):
                o[f"became_nonpos_{tag}"] = int((posfull & m & ~(avg > 0)).sum())
                o[f"became_pos_{tag}"] = int((~posfull & m & (avg > 0)).sum())
            rows.append(o)
    df = pd.DataFrame(rows)
    first = ["basis", "start", "end", "start_idx", "in_train", "in_valid", "is_april", "overlaps_april"]
    df = df[first + [c for c in df.columns if c not in first]]
    df.round(6).to_csv(RES / "placebo_runs.csv", index=False)

    MEAS = ["pos_all", "pos_short", "pos_long", "mean_avg_all", "mean_avg_short", "mean_avg_long",
            "pooled_avg_all", "pooled_avg_short", "pooled_avg_long", "tier1_all", "train_pos_all",
            "train_pos_short", "train_pos_long", "mean_train_avg_all"]
    summ = {"note": NOTE, "source": "2-year screen (GEN-POOL-1222, 200 rules: 111 shorts, 89 longs), rebuilt per-day sums",
            "cost_basis": {"primary": "LR8", "beside": "screen production cost"},
            "run_length_sessions": L, "april_run": APRIL,
            "panel": {"sessions": nd, "train_sessions": int(train.sum()), "valid_sessions": int((~train).sum()),
                      "segments": [[days[a], days[b]] for a, b in segs], "locked_block_read": False},
            "runs": {"all": len(starts), "train_only": int(df[df.basis == "lr8"].in_train.sum()),
                     "valid_only": int(df[df.basis == "lr8"].in_valid.sum()),
                     "spanning_train_valid": int((~df[df.basis == "lr8"].in_train & ~df[df.basis == "lr8"].in_valid).sum())},
            "sides": {"short": int((side == "short").sum()), "long": int((side == "long").sum())},
            "definitions": {
                "pos_*": "(a) rules with per-trade avg R > 0 with the run left out (whole record)",
                "mean_avg_*": "(b)/(c) mean over rules of the per-rule avg R with the run left out",
                "pooled_avg_*": "all trades of the group pooled, per trade (busy rules weigh more)",
                "tier1_*": "rules with train avg > 0 AND valid avg > 0 with the run left out",
                "train_pos_*": "rules with train avg > 0 with the run left out (only train runs can move it)",
                "became_nonpos_*": "description: rules positive with everything in that are <= 0 with the run left out",
                "rank": "1 = most damaging (lowest value). conservative percentile = (runs strictly more damaging + 1) / runs"},
            "pre_registered_test": "April run's rank on pos_all, LR8, all runs"}
    for basis in ("lr8", "screen"):
        d = df[df.basis == basis].reset_index(drop=True)
        ap = d[d.is_april].iloc[0]
        S = {"everything_in": base[basis],
             "april_dropped": {k: (float(ap[k]) if isinstance(ap[k], (float, np.floating)) else int(ap[k]))
                               for k in MEAS + ["became_nonpos_all", "became_nonpos_short", "became_nonpos_long",
                                                "became_pos_all", "trades_dropped", "sum_r_dropped",
                                                "sum_r_dropped_short", "sum_r_dropped_long"]}}
        for scope, sub in (("all_runs", d), ("train_only_runs", d[d.in_train])):
            S[scope] = {"n_runs": len(sub)}
            for m in MEAS:
                S[scope][m] = rank_of(sub[m].values, ap[m])
                S[scope][m]["april_value"] = float(ap[m])
                S[scope][m]["median_run"] = float(sub[m].median())
                S[scope][m]["min_run"] = float(sub[m].min())
                S[scope][m]["max_run"] = float(sub[m].max())
            # description: became <= 0 (HIGHER = more damaging, so rank on the negative)
            for m in ("became_nonpos_all", "became_nonpos_short", "became_nonpos_long"):
                S[scope][m + "_description"] = rank_of(-sub[m].values, -ap[m])
                S[scope][m + "_description"]["april_value"] = int(ap[m])
                S[scope][m + "_description"]["median_run"] = float(sub[m].median())
                S[scope][m + "_description"]["max_run"] = int(sub[m].max())
        # non-overlapping blocks: 7 phase offsets; each segment is tiled from (segment start + offset).
        # The April run itself is compared with the tiling's blocks that do not overlap it.
        nov = {}
        for scope in ("all_runs", "train_only_runs"):
            per_meas = {}
            for m in ("pos_all", "mean_avg_all", "pos_short", "mean_avg_short", "pos_long", "mean_avg_long", "tier1_all"):
                outs = []
                for off in range(L):
                    blk = [s for a, b in segs for s in range(a + off, b - L + 2, L)]
                    sub = d[d.start_idx.isin(blk) & (~d.overlaps_april | d.is_april)]
                    if scope == "train_only_runs":
                        sub = sub[sub.in_train]
                    vals = np.append(sub[~sub.is_april][m].values, ap[m])
                    r = rank_of(vals, ap[m])
                    outs.append({"offset": off, "blocks_incl_april": r["runs"], "rank_best_case": r["rank_best_case"],
                                 "rank_worst_case": r["rank_worst_case"],
                                 "pctile": r["pctile_from_most_damaging_conservative"]})
                per_meas[m] = {"by_offset": outs,
                               "rank_range": [min(o["rank_best_case"] for o in outs), max(o["rank_worst_case"] for o in outs)],
                               "blocks_range": [min(o["blocks_incl_april"] for o in outs), max(o["blocks_incl_april"] for o in outs)],
                               "pctile_range": [min(o["pctile"] for o in outs), max(o["pctile"] for o in outs)]}
            nov[scope] = per_meas
        S["non_overlapping_blocks"] = nov
        # the 5 most damaging runs, on (a) then (b) as tie-break, and on (b) alone
        cols = ["start", "end", "in_train", "overlaps_april", "pos_all", "pos_short", "pos_long", "mean_avg_all",
                "mean_avg_short", "mean_avg_long", "tier1_all", "became_nonpos_all", "trades_dropped", "sum_r_dropped"]
        S["top5_most_damaging_by_pos_all"] = d.sort_values(["pos_all", "mean_avg_all"])[cols].head(5).round(5).to_dict("records")
        S["top5_most_damaging_by_mean_avg_all"] = d.sort_values("mean_avg_all")[cols].head(5).round(5).to_dict("records")
        # same, forcing the five to be mutually non-overlapping (greedy), since neighbours share sessions
        def greedy(key):
            out, used = [], []
            for _, r in d.sort_values(key).iterrows():
                if all(abs(r.start_idx - u) >= L for u in used):
                    used.append(r.start_idx)
                    out.append({c: (round(float(r[c]), 5) if isinstance(r[c], (float, np.floating)) else
                                    (bool(r[c]) if isinstance(r[c], (bool, np.bool_)) else
                                     (int(r[c]) if isinstance(r[c], (int, np.integer)) else r[c]))) for c in cols})
                if len(out) == 5:
                    break
            return out
        S["top5_distinct_weeks_by_pos_all"] = greedy(["pos_all", "mean_avg_all"])
        S["top5_distinct_weeks_by_mean_avg_all"] = greedy(["mean_avg_all"])
        # worst case: each rule loses its OWN 7 best sessions (by summed R on this basis)
        keep = np.ones(N.shape, bool)
        order = np.argsort(-R[basis], axis=1)[:, :L]
        np.put_along_axis(keep, order, False, axis=1)
        w, avg_w = score(N, R[basis], keep, train, side)
        _, avg_full = score(N, R[basis], np.ones(nd, bool), train, side)
        w["became_nonpos_all"] = int(((avg_full > 0) & ~(avg_w > 0)).sum())
        w["april_days_among_own_best7_mean_per_rule"] = float(np.isin(order, np.arange(a0, a0 + L)).sum(1).mean())
        w["rules_with_any_april_day_in_own_best7"] = int(np.isin(order, np.arange(a0, a0 + L)).any(1).sum())
        S["worst_case_drop_each_rules_own_7_best_sessions"] = w
        summ[basis] = S
    (RES / "placebo_summary.json").write_text(json.dumps(summ, indent=1))
    charts(df, days, train, side, N, R, a0, base)
    return summ


def charts(df, days, train, side, N, R, a0, base):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
    BLUE, ORANGE, GREY = "#257de0", "#f47230", "#b5b5b5"
    plt.rcParams.update({"font.size": 11, "font.family": "DejaVu Sans", "axes.edgecolor": GRID, "text.color": INK,
                         "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                         "axes.spines.top": False, "axes.spines.right": False})
    CH.mkdir(exist_ok=True)
    d = df[df.basis == "lr8"].reset_index(drop=True)
    ap = d[d.is_april].iloc[0]
    full = base["lr8"]["pos_all"]

    # chart 1: histogram of "rules still positive" for each left-out week
    fig, ax = plt.subplots(figsize=(10, 5.6))
    lo, hi = int(d.pos_all.min()), int(d.pos_all.max())
    bins = np.arange(lo - 0.5, hi + 1.5, 1)
    ax.hist(d.pos_all, bins=bins, color=GREY, edgecolor="white", linewidth=1)
    cnt = int((d.pos_all == ap.pos_all).sum())
    ax.bar([ap.pos_all], [cnt], width=1, color=ORANGE, edgecolor="white", linewidth=1)
    ymax = ax.get_ylim()[1]
    worse = int((d.pos_all < ap.pos_all).sum())
    ax.annotate(f"April 3-11, 2025 taken out:\n{int(ap.pos_all)} of 200 stay positive\n"
                f"({worse} of the other {len(d) - 1} stretches leave fewer, and\nthose share days with this week; "
                f"the lowest\nstretch with no April 3-11 day leaves {int(d[~d.overlaps_april].pos_all.min())})",
                xy=(ap.pos_all, cnt), xytext=(ap.pos_all + (2.5 if ap.pos_all < (lo + hi) / 2 else -2.5), ymax * 0.8),
                ha="left" if ap.pos_all < (lo + hi) / 2 else "right", va="center", color=INK, fontsize=11,
                arrowprops=dict(arrowstyle="-", color=INK2, lw=1))
    ax.axvline(full, color=INK2, lw=1, ls="--")
    ax.text(full, ymax * 0.98, f" nothing taken out: {full}", color=INK2, ha="left", va="top", fontsize=10)
    ax.set_xlabel("Rules whose average result per trade is still above zero (out of 200), after trading costs")
    ax.set_ylabel(f"Number of 7-day stretches (out of {len(d)})")
    ax.set_title("Taking out any one week: how many of the 200 rules stay positive", loc="left", fontsize=14,
                 color=INK, pad=14)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    fig.text(0.01, 0.01, "Each grey bar counts 7-trading-day stretches between Oct 2024 and Dec 2026 (Nov 2024-Feb 2025 not used). "
             "History test (2-year screen), LR8 costs.\nEducational only - not financial advice.", fontsize=8.5, color=INK2)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(CH / "placebo.png", dpi=150)
    plt.close(fig)

    # chart 2: pool summed R per session by side (two panels, same scale), April shaded
    x = np.arange(len(days))
    fig, axs = plt.subplots(2, 1, figsize=(12, 7), sharex=True, sharey=True)
    for ax, sd, col, name in ((axs[0], "short", BLUE, "111 short rules (bet on a fall)"),
                              (axs[1], "long", ORANGE, "89 long rules (bet on a rise)")):
        y = R["lr8"][side == sd].sum(0)
        ax.axvspan(a0 - 0.5, a0 + L - 0.5, color="#f2a600", alpha=0.25, lw=0)
        ax.bar(x, y, width=1.0, color=col, linewidth=0)
        ax.axhline(0, color=INK2, lw=0.8)
        tot, apr = y.sum(), y[a0:a0 + L].sum()
        ax.set_title(f"{name}: total {tot:+,.0f}R over {len(days)} days = the April week {apr:+,.0f}R "
                     f"and all other days {tot - apr:+,.0f}R", loc="left", fontsize=11.5, color=INK)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.set_ylabel("Summed result that day (R)")
        b = int(np.argmax(y))
        ax.annotate(f"{days[b]}: {y[b]:+,.0f}R", xy=(b, y[b]), xytext=(b + 12, y[b] * 0.92), fontsize=9.5, color=INK,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8), va="center")
    axs[0].text(a0 + L + 1, axs[0].get_ylim()[1] * 0.55, "shaded: April 3-11, 2025", fontsize=9.5, color=INK2)
    ticks = [i for i, dd in enumerate(days) if i == 0 or dd[:7] != days[i - 1][:7]]
    ticks = [t for t in ticks if days[t][5:7] in ("01", "04", "07", "10") or t == 0]
    g = days.index(GAP_AFTER)
    for ax in axs:
        ax.axvline(g + 0.5, color=INK2, lw=0.8, ls=":")
    axs[1].text(g + 1.5, axs[1].get_ylim()[0] * 0.9, "Nov 2024-Feb 2025\nnot used", fontsize=8.5, color=INK2, va="bottom")
    axs[1].set_xticks(ticks)
    axs[1].set_xticklabels([pd.Timestamp(days[t]).strftime("%b %Y") for t in ticks])
    axs[1].set_xlabel("Trading day")
    fig.suptitle("The 200 rules added together, day by day: a few days carry most of it", x=0.01, ha="left",
                 fontsize=14, color=INK)
    fig.text(0.01, 0.005, "All trades of every rule summed per day (busy rules weigh more; rules overlap, so this is not an account result). "
             "History test (2-year screen), LR8 costs.\nEducational only - not financial advice.", fontsize=8.5, color=INK2)
    fig.tight_layout(rect=(0, 0.05, 1, 0.96))
    fig.savefig(CH / "pool_by_day.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    s = main()
    for basis in ("lr8", "screen"):
        S = s[basis]
        print(basis, "everything in:", {k: round(v, 4) for k, v in S["everything_in"].items()})
        print(basis, "april dropped:", {k: round(v, 4) for k, v in S["april_dropped"].items()})
        for scope in ("all_runs", "train_only_runs"):
            print(" ", scope, S[scope]["n_runs"])
            for m, v in S[scope].items():
                if isinstance(v, dict):
                    print("   ", m, v)
        for scope, pm in S["non_overlapping_blocks"].items():
            for m, v in pm.items():
                print("  nonoverlap", scope, m, "rank", v["rank_range"], "blocks", v["blocks_range"], "pct", v["pctile_range"])
        for k in ("top5_most_damaging_by_pos_all", "top5_most_damaging_by_mean_avg_all",
                  "top5_distinct_weeks_by_pos_all", "top5_distinct_weeks_by_mean_avg_all"):
            print(" ", k)
            for r in S[k]:
                print("     ", r)
        print("  worst case:", {k: round(v, 4) for k, v in S["worst_case_drop_each_rules_own_7_best_sessions"].items()})
