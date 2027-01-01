# Educational only - not financial advice
# B25 task A5: independent checker rebuild of the pool numbers (source label: 2-year screen).
# Input: the per-trade table only (pool_trades.parquet). pool_days.csv.gz is read ONLY for the
# "sums equal" check. Does not read a1_pool.py / a2_control.py / pool_rescore.csv / placebo_*.
# Cost bases: LR8 (primary, B1 top-up) and the screen's own production cost (beside it). Never added.
import sys, json, gzip
import numpy as np, pandas as pd

TR = sys.argv[1]
HERE = "/home/user/MCF/research/explorer/2027-01-01-B-april-audit"
W = {"primary": ["2025-04-03","2025-04-04","2025-04-07","2025-04-08","2025-04-09","2025-04-10","2025-04-11"]}
LOCK0, LOCK1 = "2024-11-01", "2025-02-28"

t = pd.read_parquet(TR)
t["date"] = t["date"].astype(str)
t["pool_id"] = t["pool_id"].astype(str)
panel = pd.read_csv(f"{HERE}/results/panel_days.csv")
sessions = sorted(panel["date"].astype(str))
W["S1"] = [d for d in sessions if "2025-04-07" <= d <= "2025-04-11"]
W["S2"] = [d for d in sessions if "2025-04-01" <= d <= "2025-04-30"]
pool = pd.read_csv(f"{HERE}/../../gen_pool_1222/pool.csv", usecols=["pool_id","side","all_n","all_exp_r","train_exp_r","valid_exp_r"])
rules = sorted(pool["pool_id"])
side = pool.set_index("pool_id")["side"].reindex(rules).values

out = {"note": "Educational only - not financial advice.", "source": "2-year screen (per-trade table, independent rebuild)",
       "cost_bases": "LR8 = primary; screen = the screen's own production cost; never added together"}

# ---------------- integrity checks ----------------
tdates = sorted(t["date"].unique())
chk = {}
chk["trades"] = int(len(t)); chk["rules_in_trades"] = int(t["pool_id"].nunique())
chk["trade_dates"] = len(tdates); chk["first_trade_date"] = tdates[0]; chk["last_trade_date"] = tdates[-1]
chk["trade_dates_in_locked_block"] = int(sum(LOCK0 <= d <= LOCK1 for d in tdates))
chk["panel_sessions"] = len(sessions)
chk["panel_sessions_in_locked_block"] = int(sum(LOCK0 <= d <= LOCK1 for d in sessions))
chk["trade_dates_not_in_panel"] = sorted(set(tdates) - set(sessions))
chk["window_dates_in_panel"] = {d: d in sessions for d in W["primary"]}
chk["window_dates_with_trades"] = {d: int((t["date"] == d).sum()) for d in W["primary"]}
chk["window_is_7_consecutive_panel_sessions"] = bool(sessions[sessions.index(W["primary"][0]):sessions.index(W["primary"][0])+7] == W["primary"])
chk["S1_sessions"] = len(W["S1"]); chk["S2_sessions"] = len(W["S2"])
chk["nan_r_screen"] = int(t["r_screen"].isna().sum()); chk["nan_r_lr8"] = int(t["r_lr8"].isna().sum())
d = t["r_lr8"] - t["r_screen"]
chk["lr8_more_favourable_than_screen_trades"] = int((d > 1e-12).sum())
chk["lr8_equal_to_screen_trades"] = int((d.abs() <= 1e-12).sum())
chk["lr8_minus_screen_max"] = float(d.max()); chk["lr8_minus_screen_min"] = float(d.min()); chk["lr8_minus_screen_mean"] = float(d.mean())
chk["dup_rule_date_symbol"] = int(t.duplicated(["pool_id","date","symbol"]).sum())
psplit = panel.set_index("date")["split"]
chk["split_mismatch_vs_panel_trades"] = int((t["split"].astype(str) != t["date"].map(psplit)).sum())
chk["trade_side_mismatch_vs_pool"] = int((t["side"].astype(str) != t["pool_id"].map(pool.set_index("pool_id")["side"])).sum())

g = t.groupby(["pool_id","date"]).agg(n=("r_lr8","size"), s_scr=("r_screen","sum"), s_lr8=("r_lr8","sum")).reset_index()
pdz = pd.read_csv(f"{HERE}/results/pool_days.csv.gz"); pdz["date"] = pdz["date"].astype(str)
m = g.merge(pdz, on=["pool_id","date"], how="outer", indicator=True)
chk["pool_days_rows"] = int(len(pdz)); chk["my_rule_day_rows"] = int(len(g))
chk["pool_days_rows_unmatched"] = int((m["_merge"] != "both").sum())
b = m[m["_merge"] == "both"]
chk["pool_days_n_mismatch_rows"] = int((b["n_x"] != b["n_y"]).sum())
chk["pool_days_max_abs_d_sum_screen"] = float((b["s_scr"] - b["sum_r_screen"]).abs().max())
chk["pool_days_max_abs_d_sum_lr8"] = float((b["s_lr8"] - b["sum_r_lr8"]).abs().max())
chk["pool_days_n_lr8_ne_n_rows"] = int((pdz["n"] != pdz["n_lr8"]).sum())
chk["pool_days_total_screen_vs_trades"] = [float(pdz["sum_r_screen"].sum()), float(t["r_screen"].sum())]
chk["pool_days_total_lr8_vs_trades"] = [float(pdz["sum_r_lr8"].sum()), float(t["r_lr8"].sum())]
chk["pool_days_split_mismatch_rows"] = int((pdz["split"] != pdz["date"].map(psplit)).sum())
# reproduction of pool.csv from the trade table (screen basis)
mine = t.groupby("pool_id").agg(n=("r_screen","size"), a=("r_screen","mean")).reindex(rules)
pc = pool.set_index("pool_id").reindex(rules)
chk["pool_csv_all_n_exact"] = int((mine["n"].values == pc["all_n"].values).sum())
chk["pool_csv_all_exp_r_within_0.001"] = int((np.abs(mine["a"].values - pc["all_exp_r"].values) <= 0.001).sum())
out["checks"] = chk

# ---------------- rule x session matrices (from trades only) ----------------
si = {d: i for i, d in enumerate(sessions)}; ri = {r: i for i, r in enumerate(rules)}
R, S = len(rules), len(sessions)
N = np.zeros((R, S)); M = {"lr8": np.zeros((R, S)), "screen": np.zeros((R, S))}
rr = g["pool_id"].map(ri).values; cc = g["date"].map(si).values
N[rr, cc] = g["n"].values; M["lr8"][rr, cc] = g["s_lr8"].values; M["screen"][rr, cc] = g["s_scr"].values
train = np.array([psplit[d] == "train" for d in sessions])

def stats(n, s):
    """n, s = per-session trade counts and R sums for one rule (already masked)."""
    k = n > 0; n = n[k]; s = s[k]
    T = int(n.sum()); D = int(k.sum())
    if T == 0: return dict(trades=0, days=0)
    tot = s.sum(); dm = s / n
    o = np.argsort(-s)
    def wo(j):
        kk = np.ones(len(s), bool); kk[o[:j]] = False
        return float(s[kk].sum() / n[kk].sum()) if n[kk].sum() > 0 else None
    return dict(trades=T, days=D, avg=float(tot / T), eq_day_avg=float(dm.mean()), total=float(tot),
                avg_wo_best=wo(1), avg_wo_top2=wo(2),
                best_day_share=float(s[o[0]] / tot) if tot > 0 else None,
                day_t=float(dm.mean() / (dm.std(ddof=1) / np.sqrt(D))) if D > 1 and dm.std(ddof=1) > 0 else None)

def label(n_win, a_with, a_wo):
    if n_win == 0: return "NOT AFFECTED"
    if a_with <= 0: return "NEVER POSITIVE"
    if a_wo is None or a_wo <= 0: return "FLIPS"
    return "KEEPS" if a_wo >= 0.5 * a_with else "SHRINKS"

rows = []; summ = {}
for wname, wd in W.items():
    keep = np.array([d not in wd for d in sessions])
    for basis in ("lr8", "screen"):
        X = M[basis]
        labs = []
        for i, r in enumerate(rules):
            a = stats(N[i], X[i]); b_ = stats(N[i] * keep, X[i] * keep)
            nwin = int(N[i, ~keep].sum())
            tr_all = X[i, train].sum() / N[i, train].sum()
            tr_wo = X[i, train & keep].sum() / N[i, train & keep].sum()
            va = X[i, ~train].sum() / N[i, ~train].sum()
            lab = label(nwin, a["avg"], b_.get("avg"))
            labs.append(lab)
            row = dict(pool_id=r, side=side[i], window=wname, basis=basis, label=lab, n_in_window=nwin,
                       days_in_window=int((N[i, ~keep] > 0).sum()), r_in_window=float(X[i, ~keep].sum()),
                       train_avg=float(tr_all), train_avg_wo=float(tr_wo), valid_avg=float(va),
                       tier1_with=bool(tr_all > 0 and va > 0), tier1_wo=bool(tr_wo > 0 and va > 0))
            row.update({f"with_{k}": v for k, v in a.items()}); row.update({f"wo_{k}": v for k, v in b_.items()})
            rows.append(row)
        labs = np.array(labs)
        df = pd.DataFrame(rows[-R:])
        def block(mask):
            d_ = df[mask]
            pos = d_[d_["with_avg"] > 0]
            lc = d_["label"].value_counts().to_dict()
            return dict(rules=int(len(d_)), labels=lc, positive_with=int(len(pos)),
                        positive_wo=int((d_["wo_avg"] > 0).sum()),
                        keep_rate_of_positive_with=float((pos["label"] == "KEEPS").mean()) if len(pos) else None,
                        keep_rate_excl_not_affected=float((pos["label"] == "KEEPS").sum() / (pos["label"] != "NOT AFFECTED").sum()) if (pos["label"] != "NOT AFFECTED").sum() else None,
                        pool_mean_avg_with=float(d_["with_avg"].mean()), pool_mean_avg_wo=float(d_["wo_avg"].mean()),
                        pool_median_avg_with=float(d_["with_avg"].median()), pool_median_avg_wo=float(d_["wo_avg"].median()),
                        pooled_trade_avg_with=float(d_["with_total"].sum() / d_["with_trades"].sum()),
                        pooled_trade_avg_wo=float(d_["wo_total"].sum() / d_["wo_trades"].sum()),
                        trades_with=int(d_["with_trades"].sum()), trades_in_window=int(d_["n_in_window"].sum()),
                        r_in_window=float(d_["r_in_window"].sum()),
                        tier1_with=int(d_["tier1_with"].sum()), tier1_wo=int(d_["tier1_wo"].sum()),
                        train_avg_positive_with=int((d_["train_avg"] > 0).sum()), train_avg_positive_wo=int((d_["train_avg_wo"] > 0).sum()))
        summ[f"{wname}|{basis}"] = {"all": block(df["side"].notna()), "short": block(df["side"] == "short"), "long": block(df["side"] == "long")}
per_rule = pd.DataFrame(rows)
per_rule.to_csv(f"{HERE}/results/sk_rebuild_rules.csv", index=False, float_format="%.6f")
out["summary"] = summ

# ---------------- control: every rolling run of 7 consecutive panel sessions ----------------
# A run is 7 consecutive rows of the panel; runs whose calendar span contains the locked block are excluded
# (the panel has no session inside the block, so such a run would straddle it).
def control(L, basis):
    X = M[basis]; tot = X.sum(1); nt = N.sum(1)
    res = []
    for s0 in range(S - L + 1):
        a, b_ = sessions[s0], sessions[s0 + L - 1]
        if a < LOCK0 and b_ > LOCK1: continue
        avg = (tot - X[:, s0:s0+L].sum(1)) / (nt - N[:, s0:s0+L].sum(1))
        res.append((a, b_, int((avg > 0).sum()), float(avg.mean()), int((avg[side == "short"] > 0).sum()), float(avg[side == "short"].mean()),
                    int((avg[side == "long"] > 0).sum()), float(avg[side == "long"].mean())))
    return pd.DataFrame(res, columns=["start","end","pos_all","mean_all","pos_short","mean_short","pos_long","mean_long"])

def rank(df, col, start):
    v = df.loc[df["start"] == start, col].iloc[0]
    lower = int((df[col] < v).sum()); ties = int((df[col] == v).sum())
    return dict(value=float(v), runs=int(len(df)), runs_strictly_more_damaging=lower, runs_tied_incl_self=ties,
                rank_from_most_damaging_best_case=lower + 1, rank_from_most_damaging_worst_case=lower + ties,
                pct_most_damaging_strict=float(lower / len(df)), pct_most_damaging_incl_ties=float((lower + ties) / len(df)),
                median_of_runs=float(df[col].median()), min_of_runs=float(df[col].min()), max_of_runs=float(df[col].max()))

ctl = {}
for basis in ("lr8", "screen"):
    c = control(7, basis)
    if basis == "lr8": c.to_csv(f"{HERE}/results/sk_rebuild_runs.csv", index=False, float_format="%.6f")
    X = M[basis]
    base = X.sum(1) / N.sum(1)
    ctl[basis] = dict(
        baseline=dict(pos_all=int((base > 0).sum()), pos_short=int((base[side == "short"] > 0).sum()), pos_long=int((base[side == "long"] > 0).sum()),
                      mean_all=float(base.mean()), mean_short=float(base[side == "short"].mean()), mean_long=float(base[side == "long"].mean())),
        april={k: rank(c, k, "2025-04-03") for k in ["pos_all","mean_all","pos_short","mean_short","pos_long","mean_long"]},
        most_damaging_5_runs_by_pos_all=c.sort_values(["pos_all","mean_all"]).head(5)[["start","end","pos_all","mean_all"]].to_dict("records"),
        most_damaging_5_runs_by_mean_all=c.sort_values("mean_all").head(5)[["start","end","pos_all","mean_all"]].to_dict("records"))
    # worst case: drop each rule's own 7 best sessions (by R sum)
    o = np.argsort(-X, axis=1)[:, :7]
    Xs = np.take_along_axis(X, o, 1).sum(1); Ns = np.take_along_axis(N, o, 1).sum(1)
    w = (X.sum(1) - Xs) / (N.sum(1) - Ns)
    ctl[basis]["drop_own_best7"] = dict(pos_all=int((w > 0).sum()), pos_short=int((w[side == "short"] > 0).sum()), pos_long=int((w[side == "long"] > 0).sum()),
                                        mean_all=float(w.mean()), mean_short=float(w[side == "short"].mean()), mean_long=float(w[side == "long"].mean()))
    # description: how many of each rule's own best-7 sessions fall inside the primary window
    win_idx = [si[d] for d in W["primary"]]
    ctl[basis]["description_rules_best_day_in_window"] = int(np.isin(np.argmax(X, axis=1), win_idx).sum())
    # sensitivity windows ranked against runs of their own length (S1: 5 sessions, S2: 21) - description
    for nm, L, st in (("S1", 5, W["S1"][0]), ("S2", len(W["S2"]), W["S2"][0])):
        cL = control(L, basis)
        ctl[basis][f"description_{nm}_rank_vs_runs_of_{L}"] = {k: rank(cL, k, st) for k in ["pos_all","mean_all"]}
out["control"] = ctl
# ---------------- pooled book (all 200 rules' trades together; same engine, one basis at a time) ----------------
pb = {}
for basis in ("lr8", "screen"):
    for grp, msk in (("all", np.ones(R, bool)), ("short", side == "short"), ("long", side == "long")):
        n_ = N[msk].sum(0); s_ = M[basis][msk].sum(0)
        pb[f"{basis}|{grp}|with"] = stats(n_, s_)
        for wname, wd in W.items():
            keep = np.array([d not in wd for d in sessions])
            pb[f"{basis}|{grp}|wo_{wname}"] = stats(n_ * keep, s_ * keep)
out["pooled_book"] = pb
# per-rule robustness counts (description of the required columns)
rc = {}
for (w_, b_), g_ in per_rule.groupby(["window", "basis"]):
    for pre in ("with", "wo"):
        rc[f"{w_}|{b_}|{pre}"] = dict(rules_avg_gt0=int((g_[f"{pre}_avg"] > 0).sum()), rules_eq_day_avg_gt0=int((g_[f"{pre}_eq_day_avg"] > 0).sum()),
            rules_wo_best_gt0=int((g_[f"{pre}_avg_wo_best"] > 0).sum()), rules_wo_top2_gt0=int((g_[f"{pre}_avg_wo_top2"] > 0).sum()),
            rules_day_t_ge2=int((g_[f"{pre}_day_t"] >= 2).sum()), median_day_t=float(g_[f"{pre}_day_t"].median()),
            median_best_day_share_of_positive=float(g_.loc[g_[f"{pre}_avg"] > 0, f"{pre}_best_day_share"].median()))
out["rule_robustness_counts"] = rc
json.dump(out, open(f"{HERE}/results/sk_rebuild.json", "w"), indent=1)
print(json.dumps(out, indent=1))
