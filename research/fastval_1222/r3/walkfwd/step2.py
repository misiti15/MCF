"""WALKFWD step 2: funnel economics of a FASTSIG (frozen, P1 = P0 - 0.036R, O2 live book) pre-filter on the generator
stream, judged on LATER live sessions; plus same-session fidelity of FASTSIG on this never-calibrated population.
Educational only - not financial advice. Research only. Rule-26 guardrail item: needs the owner's yes before any use."""
import glob, json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr

W = Path(__file__).resolve().parent
F = W.parent.parent
sys.path.insert(0, str(W))
import fs_post as FP   # noqa: E402  (LR8 lot builder, frozen constants)
SM = FP.SM
sys.path.insert(0, str(F / "r2/verdict/scripts"))
import lib as VL       # noqa: E402

KS = [5, 10, 15]
KILL = [-0.05, -0.10, -0.15]
FAST = [0.05, 0.10, 0.15]
MIN_SCREEN = 5


def load():
    pop = pd.read_csv(W / "population.csv")
    pop = pop[pop.run]
    st = [json.load(open(f)) for f in glob.glob(str(W / "runs/*/20*/*.stats.json"))]
    S = pd.DataFrame(st)
    S = S[S.enabled.fillna(False).astype(bool)] if "enabled" in S else S
    P = FP.lots_from_runs(W / "runs")
    P["r"] = P.r - FP.CONST                    # P1
    P = P.merge(S[["setup", "account", "day", "kind"]].rename(columns={"day": "date"}), on=["setup", "account", "date"], how="left")
    L = pd.read_parquet(F / "baseline/_all_live.parquet")
    L["date"] = L.date.astype(str).str[:10]
    L = L[L.date <= "2026-12-21"]
    return pop, S, P, L


def rec(D):
    """record stats from lots D (setup lots), with every-day accounting."""
    if not len(D):
        return dict(n=0, tot=0.0, avg=np.nan, wo=np.nan, G=0, best_share=np.nan, t_day=np.nan, shrunk=np.nan, slots=0)
    dd = D.groupby("date").r.agg(["count", "sum"])
    n = int(dd["count"].sum()); tot = float(dd["sum"].sum()); avg = tot / n
    b = dd["sum"].idxmax()
    wo = (tot - dd.loc[b, "sum"]) / (n - dd.loc[b, "count"]) if n > dd.loc[b, "count"] else np.nan
    means = (dd["sum"] / dd["count"]).values
    t = means.mean() / (means.std(ddof=1) / math.sqrt(len(means))) if len(means) > 2 and means.std(ddof=1) > 0 else np.nan
    slots = int(D.groupby(["account", "date"]).ngroups) if "account" in D else len(dd)
    return dict(n=n, tot=tot, avg=avg, wo=wo, G=len(dd), best_share=dd.loc[b, "sum"] / tot if tot > 0 else np.nan,
                t_day=t, shrunk=n / (n + 150) * avg + 150 / (n + 150) * (-0.10), slots=slots)


def screens(pop, S, P, L):
    rows = []
    for _, m in pop.iterrows():
        s = m.setup
        ss = S[(S.setup == s) & S.get("error", pd.Series(index=S.index, dtype=object)).isna()] if "error" in S else S[S.setup == s]
        pre_days = sorted(ss[ss.kind == "pre-live"].day)
        liv_days = sorted(ss[ss.kind == "live-enabled"].day)
        ps = P[P.setup == s]; ls = L[L.setup == s]
        for k in KS:
            if len(pre_days) >= k:
                mode = "PRE"; win = pre_days[-k:]
                scr = ps[ps.date.isin(win) & (ps.kind == "pre-live")]
                judge = ls[ls.date >= m.first_live]
                live_scr = None
            elif len(liv_days) >= k:
                mode = "EARLY"; win = liv_days[:k]
                scr = ps[ps.date.isin(win) & (ps.kind == "live-enabled")]
                judge = ls[ls.date > win[-1]]
                live_scr = ls[ls.date.isin(win) & (ls.date <= win[-1])]
            else:
                continue
            sc = rec(scr); jg = rec(judge)
            row = dict(setup=s, fam=VL.fam(s), gen=s.startswith("GEN"), k=k, mode=mode, screen_from=win[0], screen_to=win[-1],
                       fs_n=sc["n"], fs_avg=sc["avg"], fs_wo=sc["wo"],
                       live_scr_n=(rec(live_scr)["n"] if live_scr is not None else np.nan),
                       live_scr_avg=(rec(live_scr)["avg"] if live_scr is not None else np.nan),
                       j_n=jg["n"], j_G=jg["G"], j_tot=jg["tot"], j_avg=jg["avg"], j_wo=jg["wo"], j_best_share=jg["best_share"],
                       j_tday=jg["t_day"], j_shrunk=jg["shrunk"], j_slots=jg["slots"])
            row["judged"] = jg["G"] >= 3
            row["winner_wo"] = bool(jg["wo"] > 0) if row["judged"] else None
            row["winner_bar2"] = bool(jg["shrunk"] > 0) if jg["n"] else None
            rows.append(row)
    return pd.DataFrame(rows)


def funnel(T, score_col, label):
    out = []
    for k in KS:
        for mode in ["PRE", "EARLY", "ALL"]:
            t = T[(T.k == k) & ((T["mode"] == mode) | (mode == "ALL"))]
            if score_col == "live_scr_avg":
                t = t[t["mode"] == "EARLY"] if mode != "PRE" else t.iloc[0:0]
                nn = t.live_scr_n
            else:
                nn = t.fs_n
            if not len(t):
                continue
            v = t[nn >= MIN_SCREEN]
            j = v[v.judged]
            losers = j[~j.winner_wo.astype(bool)]; winners = j[j.winner_wo.astype(bool)]
            for thr in KILL:
                kill = v[v[score_col] <= thr]; kj = kill[kill.judged]
                wk = kj[kj.winner_wo.astype(bool)]
                wb = kill[kill.winner_bar2.fillna(False).astype(bool)]
                out.append(dict(screen=label, k=k, mode=mode, side="kill", thr=thr, setups=len(t), with_verdict=len(v),
                                judged=len(j), killed=len(kill), killed_judged=len(kj),
                                precision=(len(kj) - len(wk)) / len(kj) if len(kj) else np.nan,
                                recall=(len(kj) - len(wk)) / len(losers) if len(losers) else np.nan,
                                R_freed=float(-kill.j_tot.sum()), slot_sessions_freed=int(kill.j_slots.sum()),
                                later_trades_freed=int(kill.j_n.sum()),
                                winners_killed_wo=int(len(wk)), winners_killed_bar2=int(len(wb)),
                                winners_killed_list=[dict(setup=r.setup, j_avg=round(r.j_avg, 3), j_wo=round(r.j_wo, 3),
                                                          j_n=int(r.j_n), j_G=int(r.j_G), best_share=None if pd.isna(r.j_best_share) else round(r.j_best_share, 2),
                                                          day_t=None if pd.isna(r.j_tday) else round(r.j_tday, 2)) for r in wk.itertuples()],
                                gen_precision=(lambda q: (len(q) - q.winner_wo.astype(bool).sum()) / len(q) if len(q) else np.nan)(kj[kj.gen]),
                                rest_precision=(lambda q: (len(q) - q.winner_wo.astype(bool).sum()) / len(q) if len(q) else np.nan)(kj[~kj.gen]),
                                base_loser_rate=len(losers) / len(j) if len(j) else np.nan))
            for thr in FAST:
                ft = v[v[score_col] >= thr]; fj = ft[ft.judged]
                fp = fj[~fj.winner_wo.astype(bool)]
                out.append(dict(screen=label, k=k, mode=mode, side="fast", thr=thr, setups=len(t), with_verdict=len(v),
                                judged=len(j), fast_tracked=len(ft), fast_judged=len(fj),
                                false_pass_share=len(fp) / len(fj) if len(fj) else np.nan,
                                later_R_of_fast=float(ft.j_tot.sum()), base_loser_rate=len(losers) / len(j) if len(j) else np.nan))
    return out


def fidelity(S, P, L, pop):
    """FASTSIG vs live on the live-enabled sessions it ran (same account-sessions): old-B1 match, all-trade bias, B3."""
    ss = S[S.kind == "live-enabled"]
    cover = ss[["day", "account"]].drop_duplicates().rename(columns={"day": "date"})
    names = sorted(set(pop.setup))
    sp = SM.split(); sp2 = dict(sp); sp2["walkfwd"] = names
    SM.split = lambda: sp2
    LL = L[L.setup.isin(names)].copy()
    LL["entry_utc"] = SM._utc(LL.entry_time)
    pl = P[P.kind == "live-enabled"]
    if not len(pl):
        return {"note": "no live-enabled runs"}
    # restrict live to the exact (setup, account, date) the FASTSIG run covered
    key = set(zip(ss.setup, ss.account, ss.day))
    LL = LL[[k in key for k in zip(LL.setup, LL.account, LL.date)]]
    out = {}
    for scope in ["all", "clean"]:
        m = SM.score(pl[["setup", "symbol", "entry_time", "r", "account"]], cover=cover, which="walkfwd", scope=scope, live=LL)
        out[scope] = {k: v for k, v in m.items() if k != "per_setup"}
    # all-trade level bias (setup-level and trade-weighted), >= 10 lots each
    a = pl.groupby("setup").r.agg(["count", "mean", "sum"]); b = LL.groupby("setup").r.agg(["count", "mean", "sum"])
    j = a.join(b, lsuffix="_p", rsuffix="_l", how="inner"); j = j[(j.count_p >= 10) & (j.count_l >= 10)]
    d = j.mean_p - j.mean_l
    rng = np.random.default_rng(7)
    bs = [d.values[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)] if len(d) > 1 else [np.nan]
    out["level"] = dict(setups=int(len(j)), setup_level=float(d.mean()), setup_level_ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                        trade_weighted=float(j.sum_p.sum() / j.count_p.sum() - j.sum_l.sum() / j.count_l.sum()),
                        share_optimistic=float((d > 0).mean()),
                        pearson=float(np.corrcoef(j.mean_p, j.mean_l)[0, 1]) if len(j) > 2 else None,
                        spearman=float(spearmanr(j.mean_p, j.mean_l).statistic) if len(j) > 2 else None,
                        sign_agree=float((np.sign(j.mean_p) == np.sign(j.mean_l)).mean()),
                        gen_setup_level=float(d[[s.startswith("GEN") for s in d.index]].mean()))
    j.assign(d=d).to_csv(W / "step2_fidelity_per_setup.csv")
    return out


def main():
    pop, S, P, L = load()
    errs = S[S.get("error").notna()] if "error" in S else S.iloc[0:0]
    T = screens(pop, S, P, L)
    T.to_csv(W / "step2_screens.csv", index=False)
    res = {"note": "Educational only - not financial advice. FASTSIG (frozen v1.1, P1, O2) screens vs LATER Live. "
                   "Rule-26 guardrail item: early-kill / replay verdicts need the owner's yes.",
           "setups_run": int(pop.setup.nunique()), "tasks_ok": int(len(S)), "task_errors": int(len(errs)),
           "fastsig_lots": int(len(P)),
           "screens": funnel(T, "fs_avg", "FASTSIG") + funnel(T, "live_scr_avg", "Live-only (same first k live sessions)"),
           "fidelity_same_sessions": fidelity(S, P, L, pop)}
    # speed: measured per setup-session (lone setup, frame store already built)
    sp = S[["wall", "cpu", "t_prefilter", "t_run"]].astype(float)
    res["speed"] = dict(tasks=int(len(sp)), wall_median=float(sp.wall.median()), wall_mean=float(sp.wall.mean()),
                        wall_p90=float(sp.wall.quantile(.9)), cpu_mean=float(sp.cpu.mean()),
                        minutes_60_sessions_mean=float(sp.wall.mean() * 60 / 60),
                        per_setup_minutes_60=S.groupby("setup").wall.mean().describe().to_dict())
    json.dump(res, open(W / "step2_results.json", "w"), indent=1, default=str)
    df = pd.DataFrame([{k: v for k, v in r.items() if k != "winners_killed_list"} for r in res["screens"]])
    df.to_csv(W / "step2_funnel.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    print(df.to_string())
    print(json.dumps(res["fidelity_same_sessions"], indent=1, default=str)[:3000])
    print(json.dumps(res["speed"], indent=1, default=str))


if __name__ == "__main__":
    main()
