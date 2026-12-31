"""SETUP PULSE 3 scoring (PREREG.md): ONE rule - GEN long setups sit out entries after 10:30 on STOCK-1030 DOWN calls.

Usage: sp3_score.py <code worktree> <journal dir with <branch>.db> <readings.csv> <spy_mom.csv> <out dir>
Source: Live (journal run kind `paper`), R after costs on the LR8 basis (mcf.costs.with_cost_r). Journals read-only.
A journal what-if (trades removed; slots / -2R stop / halts not re-run): a with/without difference, never "R saved".
Educational only - not financial advice. Research only."""
import json, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd

CODE, JDIR, READ, MOM, OUT = sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4], Path(sys.argv[5])
sys.path.insert(0, CODE)
from mcf.config import load_config  # noqa: E402
from mcf.costs import with_cost_r  # noqa: E402

WIN = ("2026-10-13", "2026-12-31")
ACCOUNTS = {"mcf-data": "Testing H", "mcf-data-testing": "Testing G", "mcf-data-testing2": "Testing A",
            "mcf-data-explore1": "Testing B", "mcf-data-livelab": "Testing C", "mcf-data-testingd": "Testing D",
            "mcf-data-testinge": "Testing E", "mcf-data-testingf": "Testing F", "mcf-data-gen": "Setup Generator",
            "mcf-data-graveyard": "Graveyard"}


def load_trades():
    cfg = {"costs": load_config().get("costs") or {}}
    out = []
    for b, name in ACCOUNTS.items():
        con = sqlite3.connect(f"file:{JDIR / (b + '.db')}?mode=ro", uri=True)
        t = pd.read_sql_query(
            "select t.* from trades t join runs r on r.id = t.run_id where r.kind = 'paper' and t.strategy like 'GEN-%' "
            "and t.side = 1 and t.date >= ? and t.date <= ? and t.exit_time is not null", con, params=WIN)
        con.close()
        if len(t):
            t = with_cost_r(t, cfg)
            t["account"] = name
            out.append(t)
    t = pd.concat(out, ignore_index=True)
    t = t[t["r_multiple"].notna()].copy()
    sig = t["signal_time"].where(t["signal_time"].notna() & (t["signal_time"] != ""), t["entry_time"])
    # journal times are ISO strings, UTC for live rows: convert to New York before the 10:30 cut
    t["sig_hms"] = pd.to_datetime(sig, utc=True, format="mixed").dt.tz_convert("America/New_York").dt.strftime("%H:%M:%S")
    t["after"] = t["sig_hms"] > "10:30:00"
    return t


def tstat(x):
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * np.sqrt(len(x))) if len(x) > 2 and x.std(ddof=1) > 0 else None


def ols_t(y, cols):
    Xm = np.column_stack([np.ones(len(y))] + cols); ok = np.isfinite(Xm).all(1) & np.isfinite(y)
    Xm, y = Xm[ok], y[ok]; b = np.linalg.lstsq(Xm, y, rcond=None)[0]; e = y - Xm @ b
    se = np.sqrt(np.diag(np.linalg.inv(Xm.T @ Xm)) * (e @ e) / (len(y) - Xm.shape[1]))
    return (b / se)[1:].tolist()


def diff_stats(v):
    v = np.asarray(v, float); tot = float(v.sum()); s = np.sort(v)[::-1]
    return dict(days=int(len(v)), total=tot, per_day=float(v.mean()), day_t=tstat(v),
                best_day=float(s[0]), best_day_share=(float(s[0] / tot) if tot > 0 else None),
                wo_best=float(tot - s[0]), wo_top2=float(tot - s[:2].sum()))


def score(t, calls, mom, label):
    days = sorted(d for d in calls.index if t["date"].min() <= d <= t["date"].max())
    a = t[t["after"]]
    lb = a.groupby("date")["r_multiple"].sum().reindex(days).fillna(0.0)
    nb = a.groupby("date").size().reindex(days).fillna(0).astype(int)
    down = (calls.reindex(days) == "DOWN")
    v = np.where(down, -lb, 0.0)
    r = dict(label=label, first=days[0], last=days[-1], n_down=int(down.sum()), n_up=int((~down).sum()),
             all_long_trades=int(len(t)), after_trades=int(len(a)), diff=diff_stats(v))
    sk = a[a["date"].map(lambda d: bool(down.get(d, False)))]
    kept_up = a[~a["date"].map(lambda d: bool(down.get(d, False)))]
    w, l = sk[sk["r_multiple"] > 0], sk[sk["r_multiple"] <= 0]
    bd = sk.groupby("date")["r_multiple"].sum().sort_values()      # most negative day = the rule's best day
    wo1, wo2 = sk[~sk["date"].isin(bd.index[:1])], sk[~sk["date"].isin(bd.index[:2])]
    r["skipped"] = dict(trades=int(len(sk)), sum_r=float(sk["r_multiple"].sum()),
                        avg_r=float(sk["r_multiple"].mean()) if len(sk) else None,
                        winners=int(len(w)), winners_r=float(w["r_multiple"].sum()),
                        losers=int(len(l)), losers_r=float(l["r_multiple"].sum()),
                        avg_r_wo_rule_best_day=float(wo1["r_multiple"].mean()) if len(wo1) else None,
                        avg_r_wo_rule_top2_days=float(wo2["r_multiple"].mean()) if len(wo2) else None)
    r["book"] = dict(lb_down_per_day=float(lb[down].mean()) if down.any() else None,
                     lb_up_per_day=float(lb[~down].mean()) if (~down).any() else None,
                     trades_down=int(nb[down].sum()), trades_up=int(nb[~down].sum()),
                     avg_r_down=float(sk["r_multiple"].mean()) if len(sk) else None,
                     avg_r_up=float(kept_up["r_multiple"].mean()) if len(kept_up) else None,
                     before_1030_trades=int((~t["after"]).sum()), before_1030_r=float(t.loc[~t["after"], "r_multiple"].sum()))
    m = mom.reindex(days)
    r["context"] = dict(spy_down_rule=diff_stats(np.where(m < 0, -lb, 0.0)), n_spy_down=int((m < 0).sum()),
                        ols_lb_on_down_and_spy_t=ols_t(lb.to_numpy(), [down.to_numpy(float), m.to_numpy(float)]),
                        corr_down_spy=float(np.corrcoef(down.to_numpy(float), m.to_numpy(float))[0, 1]))
    ps = sk.groupby("strategy")["r_multiple"].agg(["sum", "size"])
    r["per_setup"] = dict(setups_with_skips=int(len(ps)), helped=int((ps["sum"] < 0).sum()), hurt=int((ps["sum"] > 0).sum()),
                          helped_r=float(-ps.loc[ps["sum"] < 0, "sum"].sum()), hurt_r=float(ps.loc[ps["sum"] > 0, "sum"].sum()),
                          median_effect_r=float(-ps["sum"].median()) if len(ps) else None,
                          setups_long_total=int(t["strategy"].nunique()))
    pa = sk.groupby("account")["r_multiple"].agg(["sum", "size"])
    r["per_account"] = {k: dict(effect_r=float(-x["sum"]), trades=int(x["size"])) for k, x in pa.iterrows()}
    d = r["diff"]
    r["checks"] = dict(total_gt0=d["total"] > 0, t_ge_1p5=(d["day_t"] or -9) >= 1.5,
                       best_day_lt_50=d["best_day_share"] is not None and d["best_day_share"] < 0.5, wo_top2_gt0=d["wo_top2"] > 0)
    r["pass"] = all(r["checks"].values())
    dd = pd.DataFrame({"call": calls.reindex(days), "spy_950_1030_bp": m.round(1), "after_trades": nb, "LB": lb.round(2), "v": np.round(v, 2)})
    return r, dd, ps


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    rd = pd.read_csv(READ, dtype={"date": str}); rd["date"] = pd.to_datetime(rd["date"], format="%Y%m%d").dt.strftime("%Y-%m-%d")
    calls = rd[rd["call"].isin(["DOWN", "UP"]) & rd["date"].between(*WIN)].set_index("date")["call"]
    mom = pd.read_csv(MOM, dtype={"date": str}).set_index("date")["mom_bp"]
    t = load_trades()
    pool = t[t["account"] != "Graveyard"]; gy = t[t["account"] == "Graveyard"]
    res = {}
    res["pool"], days, ps = score(pool, calls, mom, "verdict pool: Testing A-H + Setup Generator (Live, LR8)")
    days.to_csv(OUT / "days.csv"); ps.assign(effect_r=-ps["sum"]).rename(columns={"sum": "skipped_r", "size": "skipped_trades"}).round(3).sort_values("effect_r").to_csv(OUT / "per_setup.csv")
    if len(gy):
        res["graveyard"], gd, _ = score(gy, calls, mom, "Graveyard, separate (Live, LR8)"); gd.to_csv(OUT / "days_graveyard.csv")
    res["all_incl_graveyard_info_only"], _, _ = score(t, calls, mom, "all accounts incl. Graveyard - information only")
    sub = calls[calls.index <= "2026-12-03"]
    res["sub_stored_frames_only_to_1203"], _, _ = score(pool[pool["date"] <= "2026-12-03"], sub, mom, "labelled sub-result: stored frames only, to 12-03")
    res["verdict"] = "PASS" if res["pool"]["pass"] else "FAIL"
    res["configs_tried"] = 1
    json.dump(res, open(OUT / "results.json", "w"), indent=1, default=float)
    for k in ("pool", "graveyard", "all_incl_graveyard_info_only", "sub_stored_frames_only_to_1203"):
        if k in res:
            x = res[k]; print(k, json.dumps({q: x[q] for q in ("first", "last", "n_down", "n_up", "after_trades", "diff", "skipped", "book", "per_setup", "checks", "pass")}, default=float))
    print("VERDICT", res["verdict"])
