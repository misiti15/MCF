"""Educational only — not financial advice
KQ-10 pre-registration null simulation. SYNTHETIC R ONLY: it reads which copy group traded on which session and with
how many lots (counts from data/setup_session.csv + setup_tags.csv) and never reads an R column. R is made up:
unit-session mean = side-day shock + t(5) noise scaled by lot sd / sqrt(n lots). Purpose: check, before anything is
scored, the false-alarm rate of the day-clustered t on a group's per-session series (one number per day = equal-
weighted mean of the active units' session means) and the power to see a planted group effect.
Usage: python code/prereg_null_sim.py [worlds=1000] [seed=20261231]
"""
import sys, math
import numpy as np, pandas as pd
from scipy import stats

W = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 20261231
LOT_SD, DAY_SD = 0.744, 0.06          # whole-panel lot sd (BUILD.md); assumed side-day shock sd
COLS = ["date", "setup", "n_lots", "copy_group", "arena_era"]   # no R column is loaded


def units():
    t = pd.read_csv("data/setup_tags.csv")
    t["isp"] = (t.copy_kind == "parent").astype(int)
    ut = (t.sort_values(["copy_group", "isp", "setup"], ascending=[True, False, True]).groupby("copy_group").first()
          [["side", "mech", "info_source", "family_group"]])
    s = pd.read_csv("data/setup_session.csv", usecols=COLS).merge(ut, left_on="copy_group", right_index=True)
    s = s[(s.side != "both") & (s.arena_era == 0)]
    return s.groupby(["copy_group", "date", "side", "mech", "info_source", "family_group"], as_index=False).n_lots.sum()


def groups(u):
    out = []
    for lv in ["mech", "info_source", "family_group"]:
        for (sd, g), x in u.groupby(["side", lv]):
            if x.copy_group.nunique() >= 3 and x.date.nunique() >= 10:
                out.append((lv, sd, g, x.index.values))
    return out


def tstat(y, idx, dcode):
    d = dcode[idx]; v = y[idx]
    k = np.bincount(d); m = np.bincount(d, weights=v)[k > 0] / k[k > 0]
    return m.mean() / (m.std(ddof=1) / math.sqrt(len(m))), len(m)


def main():
    u = units().reset_index(drop=True); G = groups(u); N = 2 * len(G)
    bar = max(1.5, math.sqrt(2 * math.log(N)))
    dcode = u.date.astype("category").cat.codes.values; nd = dcode.max() + 1
    scode = (u.side == "short").astype(int).values
    rng = np.random.default_rng(SEED)
    print(f"FIT units {u.copy_group.nunique()}, unit-sessions {len(u)}, eligible groups {len(G)}, N {N}, bar {bar:.2f}")
    for giant in (0, 1):
        res = {k: [] for k in ("fa196", "fat", "fwer", "p05", "p10", "p05bar", "p10bar")}
        for w in range(W):
            shock = rng.normal(0, DAY_SD, (2, nd))
            if giant:
                shock[:, rng.integers(nd)] *= 5          # one 11-25-like session
            y = shock[scode, dcode] + rng.standard_t(5, len(u)) / math.sqrt(5 / 3) * LOT_SD / np.sqrt(u.n_lots.values)
            ts = [tstat(y, g[3], dcode) for g in G]
            t = np.array([a for a, _ in ts]); D = np.array([b for _, b in ts])
            res["fa196"].append(np.mean(np.abs(t) >= 1.96))
            res["fat"].append(np.mean(np.abs(t) >= stats.t.ppf(0.975, D - 1)))
            res["fwer"].append(np.any(np.abs(t) >= bar))
            j = rng.integers(len(G))
            for e, k in ((0.05, "p05"), (0.10, "p10")):
                y2 = y.copy(); y2[G[j][3]] += e
                tj, Dj = tstat(y2, G[j][3], dcode)
                res[k].append(tj >= stats.t.ppf(0.975, Dj - 1)); res[k + "bar"].append(tj >= bar)
        print(f"giant session {giant}: worlds {W}; false alarms |t|>=1.96 {100*np.mean(res['fa196']):.1f}%, "
              f"|t|>=t(D-1) {100*np.mean(res['fat']):.1f}%; any group over the bar {100*np.mean(res['fwer']):.1f}% of worlds; "
              f"plant +0.05R seen {100*np.mean(res['p05']):.0f}% (t), {100*np.mean(res['p05bar']):.0f}% (bar); "
              f"+0.10R {100*np.mean(res['p10']):.0f}% (t), {100*np.mean(res['p10bar']):.0f}% (bar)")


if __name__ == "__main__":
    main()
