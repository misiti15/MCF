"""REPLAY-FILTER-1227 swarm B (independent replicate). Follows research/replay_filter_1227/PREREG.md.
Predictors: Session replay per-setup aggregates (snapshot 09-01..10-21 = git 62ba876db9^:docs/live/replay.json;
weekly 11-17..12-17 = origin/claude/replay-weekly-1217:docs/live/replay.json). Outcome: Live (journal run kind paper,
all accounts pooled by setup name), R after costs via mcf.costs.with_cost_r (LR8 basis). Never reads bars / locked block.
Run from repo root: python research/replay_filter_1227/B-replicate/run.py   Educational only - not financial advice."""
import json, sqlite3, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
sys.path.insert(0, str(ROOT))
from mcf.costs import with_cost_r
from mcf.config import load_config
from mcf.research.shadow_calib import BRANCHES
OUT = Path(__file__).resolve().parent
G = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, check=True).stdout
cfg = load_config()

rows = []
for acct, br in BRANCHES.items():
    try: raw = G("show", f"origin/{br}:journal.db")
    except subprocess.CalledProcessError: continue
    with tempfile.NamedTemporaryFile(suffix=".db") as f:
        f.write(raw); f.flush(); con = sqlite3.connect(f.name)
        ids = pd.read_sql("SELECT id FROM runs WHERE kind='paper'", con)["id"].tolist()
        if ids:
            t = pd.read_sql(f"SELECT * FROM trades WHERE run_id IN ({','.join(map(str, ids))}) AND exit_time IS NOT NULL", con)
            if len(t):
                t = with_cost_r(t, cfg); t["account"] = acct; rows.append(t)
        con.close()
L = pd.concat(rows, ignore_index=True)
L["r"] = pd.to_numeric(L["r_multiple"], errors="coerce"); L = L.dropna(subset=["r"])
L["date"] = L["date"].astype(str).str[:10]
L["dir"] = np.where(pd.to_numeric(L["side"], errors="coerce") < 0, "short", "long")  # journal side: 1 long, -1 short
L = L[(L.date < "2024-11-01") | (L.date > "2025-02-28")]
first_live = L.groupby("strategy")["date"].min()

def rp(rev):
    d = json.loads(G("show", f"{rev}:docs/live/replay.json")); return d["window"], d["setups"]

def grp(tr):
    """tr: trades of a group. total, avg, wo_best, best share, wo_top2, day t (of daily mean R)."""
    if not len(tr): return {}
    ds = tr.groupby("date")["r"].sum(); dm = tr.groupby("date")["r"].mean(); n = len(tr); tot = tr.r.sum()
    b = ds.idxmax(); top2 = ds.nlargest(2).index
    t = dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm))) if len(dm) > 1 and dm.std(ddof=1) > 0 else np.nan
    return dict(trades=n, setups=tr.strategy.nunique(), days=len(ds), total_r=round(tot, 2), avg_r=round(tot / n, 4),
                wo_best=round((tot - ds[b]) / max(1, n - (tr.date == b).sum()), 4),
                best_share=round(ds[b] / tot, 3) if tot > 0 else None,
                wo_top2=round((tot - ds[top2].sum()) / max(1, n - tr.date.isin(top2).sum()), 4), day_t=round(t, 2))

def evaluate(name, pred, out_tr, flags, note=""):
    """pred: DataFrame setup,avg_r,trades,sessions. out_tr: outcome live trades."""
    o = out_tr.groupby("strategy")["r"].agg(["mean", "count"])
    # market adjusted: minus same-session same-direction mean (all outcome trades)
    out_tr = out_tr.copy(); out_tr["adj"] = out_tr.r - out_tr.groupby(["date", "dir"])["r"].transform("mean")
    oa = out_tr.groupby("strategy")["adj"].mean()
    def wob(s):
        x = out_tr[out_tr.strategy == s]; ds = x.groupby("date")["r"].sum(); b = ds.idxmax()
        return (x.r.sum() - ds[b]) / max(1, len(x) - (x.date == b).sum())
    E = pred[(pred.trades >= 10)].merge(o[o["count"] >= 10], left_on="setup", right_index=True)
    E["later"] = E["mean"]; E["adj"] = E.setup.map(oa); E["later_wob"] = E.setup.map(wob)
    E["bad"] = E.later <= 0; E["good"] = (E.later > 0) & (E.later_wob > 0)
    res = []
    q = {"F1": .25, "F1-10": .10, "F1-20": .20, "F1-33": 1 / 3}
    for fl in flags:
        if fl.startswith("F1"): cut = E.avg_r.quantile(q[fl]); f = E.avg_r <= cut
        elif fl == "F2": f = (E.avg_r <= -0.05) & (E.trades >= 20)
        elif fl == "F3":
            per = E.trades / E.sessions.replace(0, np.nan); f = (per > 15) & (E.avg_r <= 0)
        F, K = E[f], E[~f]
        r = dict(config=f"{name}:{fl}", n_elig=len(E), n_flag=len(F), n_kept=len(K), note=note,
                 n_missing_sessions=int(E.sessions.isna().sum()) if fl == "F3" else None)
        if len(F) and len(K):
            r["diff_eq"] = round(F.later.mean() - K.later.mean(), 4)
            ft = out_tr[out_tr.strategy.isin(F.setup)]; kt = out_tr[out_tr.strategy.isin(K.setup)]
            r["diff_pooled"] = round(ft.r.mean() - kt.r.mean(), 4)
            r["diff_adj"] = round(F.adj.mean() - K.adj.mean(), 4)
            dd = (ft.groupby("date").r.mean() - kt.groupby("date").r.mean()).dropna()
            r["paired_days"] = len(dd)
            r["paired_t"] = round(dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))), 2) if len(dd) > 1 else None
            r["flag_grp"] = grp(ft); r["kept_grp"] = grp(kt)
            base = E.bad.mean(); prec = F.bad.mean(); fd = E[f & E.good]
            r.update(base_rate=round(base, 3), precision=round(prec, 3), n_good=int(E.good.sum()),
                     false_discards=len(fd), false_disc_share=round(len(fd) / max(1, E.good.sum()), 3),
                     false_discard_names=fd.setup.tolist(), flagged=F.setup.tolist())
            bars = [r["diff_eq"] <= -0.05 and r["diff_adj"] <= -0.05,
                    r["paired_t"] is not None and r["paired_t"] <= -2.0,
                    r["flag_grp"].get("wo_best", 1) <= 0,
                    prec >= base + 0.15 and r["false_disc_share"] <= 0.25,
                    len(F) >= 8 and len(K) >= 8]
            r["bars"] = bars; r["pass"] = all(bars)
            r["near"] = bars[0] and bars[2] and bars[3] and r["paired_t"] is not None and -2.0 < r["paired_t"] <= -1.5
        res.append(r)
    E.to_csv(OUT / f"table_{name}.csv", index=False)
    return res

out = []
# Split B
wB, sB = rp("62ba876db9^"); assert wB == "2026-09-01 to 2026-10-21", wB
pB = pd.DataFrame([dict(setup=k, avg_r=v["avg_r"], trades=v["trades"], sessions=v.get("sessions")) for k, v in sB.items()])
oB = L[(L.date >= "2026-10-22") & (L.date <= "2026-12-24")]
zero = pB[pB.trades == 0].setup.tolist()
out += evaluate("B", pB, oB, ["F1", "F2", "F3", "F1-10", "F1-20", "F1-33"], note=f"zero-trade replay setups listed not flagged: {zero}")
newB = first_live[first_live > "2026-10-21"].index
out += evaluate("Bnew", pB[pB.setup.isin(newB)], oB, ["F1", "F2", "F3"])
# Split A
wA, sA = rp("origin/claude/replay-weekly-1217"); assert wA == "2026-11-17 to 2026-12-17", wA
pA = pd.DataFrame([dict(setup=k, avg_r=v["avg_r"], trades=v["trades"], sessions=v.get("sessions")) for k, v in sA.items()])
oA = L[(L.date >= "2026-12-18") & (L.date <= "2026-12-24")]
out += evaluate("A", pA, oA, ["F1", "F2", "F3"], note=f"outcome sessions: {sorted(oA.date.unique())}")
lw = L[(L.date >= "2026-11-17") & (L.date <= "2026-12-17")]
pL = lw.groupby("strategy").agg(avg_r=("r", "mean"), trades=("r", "size"), sessions=("date", "nunique")).reset_index().rename(columns={"strategy": "setup"})
pL = pL[pL.setup.isin(pA.setup)]
out += evaluate("A-LIVEBENCH", pL, oA, ["F1", "F2", "F3"])
for r in out:
    v = "n/a" if "pass" not in r else ("PASS" if r["pass"] else ("NEAR(t -2..-1.5)" if r["near"] else "fail"))
    r["result"] = v
(OUT / "results.json").write_text(json.dumps(out, indent=1, default=str))
for r in out:
    print(r["config"], "elig", r["n_elig"], "flag", r["n_flag"], "kept", r["n_kept"], "dEq", r.get("diff_eq"), "dPool", r.get("diff_pooled"),
          "dAdj", r.get("diff_adj"), "t", r.get("paired_t"), "flagWoB", (r.get("flag_grp") or {}).get("wo_best"),
          "prec", r.get("precision"), "base", r.get("base_rate"), "FD", r.get("false_discards"), "/", r.get("n_good"), r.get("bars"), r["result"])
print("live trades", len(L), "dates", L.date.min(), L.date.max())
