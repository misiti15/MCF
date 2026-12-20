"""RANK15-1220 part 2: current ranking (display only), coverage by trade minimum, post-hoc volume check, 2 charts.

    python research/rank15_1220/current_and_charts.py --live LIVE.parquet --features FEATURES.csv --status STATUS.json \
        --out research/rank15_1220
Educational only - not financial advice."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import CUTS, bt_map, card, score_cols, side_mean  # noqa: E402

BLEND = "19 blend: session mean + short-backtest prior"
TRIM = "09 trimmed session mean"
C3 = "17 C3-BAR2 shrunk (baseline)"
BLUE, ORANGE, AQUA, GREY, INK = "#257de0", "#f47230", "#00b894", "#666666", "#191919"


def rank(cur, mint):
    q = cur[cur.trades >= mint].copy()
    q["rank_blend"] = q.blend_score.rank(ascending=False, method="min").astype(int)
    q["rank_trimmed_session_mean"] = q.trimmed_session_mean_R.rank(ascending=False, method="min").astype(int)
    q["rank_c3_bar2"] = q.c3_bar2_shrunk.rank(ascending=False, method="min").astype(int)
    q["meets_30_trades"] = q.trades >= 30
    q["meets_60_trades"] = q.trades >= 60
    return q.sort_values("rank_blend")


def main():
    ap = argparse.ArgumentParser()
    for a in ("--live", "--features", "--status", "--out"):
        ap.add_argument(a, required=True)
    a = ap.parse_args()
    out = Path(a.out)
    lt = pd.read_parquet(a.live)
    lt["date"] = lt["date"].astype(str).str[:10]
    f = pd.read_csv(a.features).set_index("setup")
    tside = lt.groupby("strategy")["side"].agg(lambda x: "short" if (x < 0).mean() >= 0.5 else "long")
    side_s = f["side"].reindex(tside.index).fillna(tside)
    lt["side_s"] = lt["strategy"].map(side_s)
    status = json.load(open(a.status))
    D = lt.groupby(["strategy", "date"]).agg(n=("r", "size"), R=("r", "sum")).reset_index().sort_values(["strategy", "date"])
    rows = []
    for s, g in D.groupby("strategy"):
        st = status.get(s, "not in config")
        if not st.startswith("testing") or len(g) < 15:
            continue
        g = g.reset_index(drop=True)
        c = card(g)
        side = side_s.get(s)
        sm = side_mean(lt, s, g.date.iloc[-1], side)
        bt = f["bt_avg"].get(s, np.nan)
        short_bt = side == "short" and pd.notna(bt)
        cp = bt_map(bt) if short_bt else sm
        sc = score_cols(c, sm, cp)
        rows.append(dict(setup=s, account=st.split(": ", 1)[1], side=side, sessions=c["sessions"], trades=c["trades"],
                         trades_per_session=c["trades"] / c["sessions"], total_R=c["totR"], avg_R=c["avgR"],
                         avg_R_wo_best_day=c["wo_best"], best_day_share=c["best_share"], day_t=c["day_t"],
                         avg_R_wo_top2_days=c["wo_top2"], one_day_tag=bool(c["best_share"] >= 0.5) if pd.notna(c["best_share"]) else False,
                         trimmed_session_mean_R=sc[TRIM], median_session_R=sc["04 median session R"],
                         c3_bar2_shrunk=sc[C3], blend_score=sc[BLEND], short_backtest_prior_used=short_bt,
                         backtest_prior=cp if short_bt else np.nan, first=g.date.iloc[0], last=g.date.iloc[-1]))
    cur = pd.DataFrame(rows)
    cov = [dict(cut=n, current_qualifying=int(((cur.trades >= mt) & (cur.trades >= mr * cur.sessions)).sum()),
                current_15plus_sessions=len(cur)) for n, mt, mr in CUTS]
    pd.DataFrame(cov).to_csv(out / "current_coverage_by_trade_min.csv", index=False)
    for mint, fname in ((60, "current_rank.csv"), (20, "current_rank_ge20.csv")):
        q = rank(cur, mint)
        q.to_csv(out / fname, index=False, float_format="%.4f")
    q = rank(cur, 60)
    print(cov)
    print(q.head(12)[["setup", "account", "sessions", "trades", "total_R", "avg_R", "avg_R_wo_best_day", "best_day_share",
                      "day_t", "avg_R_wo_top2_days", "blend_score", "rank_trimmed_session_mean", "rank_c3_bar2"]].round(3).to_string())
    print("current n", len(cur), "qualifying >=20", len(q), "spearman blend vs trimmed", spearmanr(q.blend_score, q.trimmed_session_mean_R)[0],
          "blend vs c3", spearmanr(q.blend_score, q.c3_bar2_shrunk)[0])

    # post-hoc volume check (not pre-registered)
    vol = []
    for tag in ("S15", "S20"):
        d = pd.read_csv(out / f"panel_{tag}.csv")
        tps = d.trades / d.sessions
        r = lambda x: rankdata(x)  # noqa: E731
        def partial(x, y):
            rx, ry, rz = r(x), r(y), r(tps)
            ex = rx - np.polyval(np.polyfit(rz, rx, 1), rz)
            ey = ry - np.polyval(np.polyfit(rz, ry, 1), rz)
            return np.corrcoef(ex, ey)[0, 1]
        vol.append(dict(panel=tag, score="early trades per session", rho_later_R_per_session=spearmanr(tps, d.out_per_sess)[0],
                        partial_given_trades_per_session=np.nan))
        for sc in ("01 total R (= R/session at fixed S)", "04 median session R", TRIM, "08 day t", C3,
                   "18 composite_1219 winner (baseline)", BLEND):
            vol.append(dict(panel=tag, score=sc, rho_later_R_per_session=spearmanr(d[sc], d.out_per_sess)[0],
                            partial_given_trades_per_session=partial(d[sc], d.out_per_sess)))
    pd.DataFrame(vol).to_csv(out / "volume_check_posthoc.csv", index=False, float_format="%.3f")

    # chart 1: accuracy of each score (S=15), both outcomes
    R = pd.read_csv(out / "scores_S15.csv")
    order = sorted(R.score.unique(), key=lambda c: int(c[:2]))
    fig, ax = plt.subplots(figsize=(10, 8.5))
    y = np.arange(len(order))[::-1]
    for off, outc, col, lab in ((0.17, "out_avg", BLUE, "later avg R per trade (primary)"),
                                (-0.17, "out_per_sess", ORANGE, "later R per session")):
        g = R[R.outcome == outc].set_index("score").reindex(order)
        ax.errorbar(g.rho, y + off, xerr=[g.rho - g.rho_lo, g.rho_hi - g.rho], fmt="o", color=col, ms=6, lw=1.5,
                    capsize=0, label=lab)
    ax.axvline(0, color=GREY, lw=1)
    ax.set_yticks(y)
    ax.set_yticklabels([o[3:] for o in order], fontsize=9, color=INK)
    ax.set_xlabel("rank correlation with later live results (95% bootstrap range)", color=INK)
    ax.set_title("Which first-15-session score ranks setups' LATER results? (84 setups)\n"
                 "Blue: no score clears zero for per-trade quality.\nOrange: R per session looks predictable, but mostly through trade volume",
                 fontsize=10, color=INK, loc="left")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=2, frameon=False, fontsize=9)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color="#e6e6e6", lw=0.8)
    fig.text(0.01, 0.005, "Live only, all accounts, LR8 costs, 10-06..12-18. Educational only — not financial advice.",
             fontsize=8, color=GREY)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(out / "accuracy_by_score.png", dpi=130)
    plt.close(fig)

    # chart 2: accuracy by trade minimum (S=15)
    C = pd.read_csv(out / "by_trade_min_all.csv")
    C = C[(C.S == 15) & C.outcome.notna()]
    cuts = [c for c, _, _ in CUTS]
    fig, axs = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
    for ax, outc, title in ((axs[0], "out_avg", "vs later avg R per trade"), (axs[1], "out_per_sess", "vs later R per session")):
        for off, sc, col, lab in ((-0.2, BLEND, BLUE, "blend (session mean + short backtest)"), (0, TRIM, AQUA, "trimmed session mean"),
                                  (0.2, C3, ORANGE, "C3-BAR2 shrunk (today)")):
            g = C[(C.outcome == outc) & (C.score == sc)].set_index("cut").reindex(cuts)
            x = np.arange(len(cuts)) + off
            ax.errorbar(x, g.rho, yerr=[g.rho - g.rho_lo, g.rho_hi - g.rho], fmt="o", color=col, ms=6, lw=1.5, label=lab)
        n = C[(C.outcome == outc) & (C.score == C3)].set_index("cut").reindex(cuts).n
        ax.set_xticks(np.arange(len(cuts)))
        ax.set_xticklabels([f"{c.replace(' trades', '').replace('/session', '/sess')}\n{int(k)}" for c, k in zip(cuts, n)], fontsize=8, color=INK)
        ax.axhline(0, color=GREY, lw=1)
        ax.set_title(title, fontsize=10, color=INK, loc="left")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    axs[0].set_ylabel("rank correlation (95% bootstrap range)", color=INK)
    axs[0].legend(loc="lower left", frameon=False, fontsize=8)
    fig.suptitle("15 sessions + a trade minimum: raising the minimum loses setups but does not sharpen the ranking",
                 fontsize=11, color=INK, x=0.01, ha="left")
    fig.text(0.01, 0.005, "Number under each cut = setups qualifying. Minimum applied to the first 15 sessions. Live only, LR8 costs. Educational only — not financial advice.",
             fontsize=8, color=GREY)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(out / "accuracy_by_trade_min.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    main()
