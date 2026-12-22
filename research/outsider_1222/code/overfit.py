"""Overfitting diagnostics on the selected configs of all 84 setups (daily P&L view = per-day SUM of net returns of each setup):
(1) PBO via CSCV (Bailey, Borwein, Lopez de Prado, Zhu) with S=16 blocks over FIT+CHECK days;
(2) Deflated Sharpe Ratio (Bailey & Lopez de Prado) for the best check-period setup with N = 154 trials;
(3) Benjamini-Hochberg over the 84 check-period day-sum t values. Writes results/overfit.json."""
import glob, os, json, itertools, time, numpy as np, pandas as pd
from scipy import stats
R = os.path.join(os.path.dirname(__file__), "..", "results")
S_ = pd.concat([pd.read_csv(f"{R}/summary_setups{x}.csv") for x in ["", "2", "3"]])
cols = {}
for k in S_.setup:
    t = pd.read_parquet(f"/home/user/outsider_data/trades/{k}.parquet", columns=["date", "net"])
    cols[k] = t.groupby("date").net.sum()   # per-day P&L of taking every signal at equal size
M = pd.DataFrame(cols).fillna(0.0).sort_index()       # T days x N setups (0 = no trade that day)
t0 = time.time()
S = 16; blocks = np.array_split(np.arange(len(M)), S); X = M.values; logits = []
for comb in itertools.combinations(range(S), S // 2):
    ins = np.concatenate([blocks[i] for i in comb]); oos = np.concatenate([blocks[i] for i in range(S) if i not in comb])
    sr_in = X[ins].mean(0) / (X[ins].std(0) + 1e-12); sr_oos = X[oos].mean(0) / (X[oos].std(0) + 1e-12)
    best = np.argmax(sr_in); rank = stats.rankdata(sr_oos)[best] / (X.shape[1] + 1)
    logits.append(np.log(rank / (1 - rank)))
logits = np.array(logits); pbo = float((logits <= 0).mean())
secs = time.time() - t0
# DSR for best check setup
best = S_[S_.verdict.isin(["PASS", "PROMISING"])].sort_values("chk_day_sum_t", ascending=False).iloc[0].setup   # best PASS/PROMISING by P&L t
chk = M.loc[M.index >= "2025-03-03", best]; chk = chk[chk != 0]
sr = chk.mean() / chk.std(); n = len(chk); sk = stats.skew(chk); ku = stats.kurtosis(chk, fisher=False)
fitcfg = pd.concat([pd.read_csv(f) for f in glob.glob(f"{R}/fit_all_configs_*.csv")])
# variance of trial Sharpe (per-day units) approximated from day-t: SR_day = t / sqrt(days)
srs = (fitcfg.day_t / np.sqrt(fitcfg.days)).dropna(); N = len(fitcfg); g = 0.5772156649
sr0 = np.sqrt(srs.var()) * ((1 - g) * stats.norm.ppf(1 - 1 / N) + g * stats.norm.ppf(1 - 1 / (N * np.e)))
dsr = stats.norm.cdf((sr - sr0) * np.sqrt(n - 1) / np.sqrt(1 - sk * sr + (ku - 1) / 4 * sr ** 2))
# BH
t = S_.chk_day_sum_t.dropna().values; p = 1 - stats.norm.cdf(t)   # one-sided, P&L (day-sum) t
o = np.argsort(p); q = np.empty_like(p); m = len(p)
q[o] = np.minimum.accumulate((p[o] * m / np.arange(1, m + 1))[::-1])[::-1]
out = dict(pbo_cscv=pbo, cscv_splits=len(logits), cscv_seconds=round(secs, 2), n_setups=X.shape[1], n_days=X.shape[0],
           best_check_setup=best, best_check_days=n, best_check_daily_sharpe=round(float(sr), 4), sr0_expected_max=round(float(sr0), 4),
           deflated_sharpe_prob=round(float(dsr), 4), trials=int(N), min_bh_q=round(float(q.min()), 4), n_bh_q_below_0_10=int((q < 0.10).sum()))
json.dump(out, open(f"{R}/overfit.json", "w"), indent=1); print(out)
