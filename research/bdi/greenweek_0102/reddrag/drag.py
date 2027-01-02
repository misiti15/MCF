"""GW8 reddrag: red-day drag per setup (pooled A-H and forward Primary-candidates book), existing-rule check for the
heavy-drag setups, SIMULATED green-day counts with already-due exits removed. See PREREG.md.
    python drag.py <code_root> <lots.parquet> <primary_candidates.json> <arena_reps.json> <footrace.json> <outdir>
Educational only - not financial advice."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CODE, LOTS, PC, REPS, FT, OUT = sys.argv[1:7]
sys.path.insert(0, CODE)
from mcf.report import footrace as FR  # noqa: E402
from mcf.report import primary_candidates as PCM  # noqa: E402

OUT = Path(OUT)
OUT.mkdir(parents=True, exist_ok=True)
A0, A1 = "2026-12-02", "2026-12-31"
AH = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf"]
LBL = {"primary": "H", "testing": "G", "testing2": "A", "explore1": "B", "livelab": "C", "testingd": "D",
       "testinge": "E", "testingf": "F", "gen": "Gen", "graveyard": "GY"}
t = pd.read_parquet(LOTS)
win = t[(t.date >= A0) & (t.date <= A1)]
ah = win[win.account.isin(AH)].copy()
rep = {}
daily = ah.groupby("date").r.sum()
rep["parity_AH"] = {"R": round(ah.r.sum(), 1), "lots": len(ah), "week_1228": round(ah[ah.date >= "2026-12-28"].r.sum(), 1)}
red = daily[daily < 0].index
green = daily[daily > 0].index
RT, GT = daily[red].sum(), daily[green].sum()
rep["pooled"] = {"sessions": len(daily), "green": len(green), "red": len(red), "red_R": round(RT, 1), "green_R": round(GT, 1),
                 "daily": {d: round(v, 1) for d, v in daily.items()}}

# ---- per-setup drag (pooled A-H window record)
st = FR.setup_stats(ah[["strategy", "date", "r"]])
by = ah.groupby(["strategy", "date"]).r.sum().unstack(fill_value=0.0)
st["red_R"] = by.reindex(columns=red, fill_value=0).sum(axis=1)
st["green_R"] = by.reindex(columns=green, fill_value=0).sum(axis=1)
st["red_share"] = st.red_R / RT
st["green_share"] = st.green_R / GT
st["drag"] = st.red_share - st.green_share
top3 = {}
for d in red:
    for s in by[d].sort_values().index[:3]:
        if by.at[s, d] < 0:
            top3[s] = top3.get(s, 0) + 1
st["red_top3"] = pd.Series(top3).reindex(st.index).fillna(0).astype(int)
acc = ah.groupby("strategy").account.agg(lambda a: "/".join(sorted({LBL[x] for x in a})))
st["accts"] = acc
st = st.sort_values("drag", ascending=False)
st.to_csv(OUT / "drag_pooled.csv", float_format="%.4f")
heavy = st[(st.drag >= 0.02) & (st.red_R <= -5)]
# per red day top-5 losers
rd_tab = []
for d in red:
    s = by[d].sort_values()
    rd_tab.append({"date": d, "book_R": round(daily[d], 1),
                   "top5": [(k, LBL_ if (LBL_ := acc.get(k)) else "", round(v, 1)) for k, v in s.head(5).items()],
                   "top5_share": round(s.head(5).sum() / daily[d], 2)})
rep["red_days_pooled"] = rd_tab

# ---- forward Primary-candidates book (N = 10)
pc = json.load(open(PC))
nongy = t[t.account != "graveyard"].rename(columns={"strategy": "setup"})
lf = nongy[["setup", "date", "entry_time", "r", "account"]].rename(columns={"entry_time": "ord"})
lf = lf.sort_values(["setup", "date", "ord"], kind="mergesort").reset_index(drop=True)
asg = json.load(open(Path(CODE) / "docs/live/assignments.json"))
pit, how = PCM.pit_members(lf, 10, asg, pc.get("membership_log"), start=A0)
x = lf[(lf.date >= A0) & (lf.date <= A1)]
x = x[[s in pit.get(d, ()) for d, s in zip(x.date, x.setup)]]
fd = x.groupby("date").r.sum().reindex(sorted(daily.index), fill_value=0.0)
rep["fwd"] = {"R": round(x.r.sum(), 1), "lots": len(x), "card_arena": pc["groups"]["10"]["picked_before"]["arena"],
              "basis": {k: sum(v == k for v in how.values()) for k in ("recorded", "rebuilt")},
              "green": int((fd > 0).sum()), "red": int((fd < 0).sum()), "flat": int((fd == 0).sum()),
              "daily": {d: round(v, 2) for d, v in fd.items()}}
fby = x.groupby(["setup", "date"]).r.sum().unstack(fill_value=0.0)
ft_red = [d for d in fd.index if fd[d] < 0]
rep["red_days_fwd"] = [{"date": d, "book_R": round(fd[d], 2),
                        "top": [(k, round(v, 2)) for k, v in fby[d].sort_values().head(3).items() if v < 0]} for d in ft_red]
fr = fby.reindex(columns=ft_red, fill_value=0).sum(axis=1).sort_values()
fg = fby.reindex(columns=[d for d in fd.index if fd[d] > 0], fill_value=0).sum(axis=1)
rep["fwd_setups"] = [{"setup": s, "red_R": round(v, 2), "green_R": round(fg.get(s, 0), 2),
                      "red_share": round(v / fd[fd < 0].sum(), 3)} for s, v in fr.items()]

# ---- rule check, whole live record (all accounts incl. Graveyard)
whole = FR.setup_stats(t[["strategy", "date", "r"]])
reps = json.load(open(REPS))["setups"]
ft = json.load(open(FT))
ex_list = {e["setup"] for e in ft["exit_review"]}
re_list = {e["setup"] for e in ft["retire_review"]}
where = {}
for a, ss in (asg.get("accounts") or {}).items():
    for s in ss or []:
        where.setdefault(s, []).append(a)
rows = []
fwd_top = [r["setup"] for r in rep["fwd_setups"][:6]]
for s in heavy.index.union(st[st.red_top3 >= 3].index).union(pd.Index(fwd_top)):
    w = whole.loc[s].to_dict()
    rp = reps.get(s) or {}
    ad = float(rp.get("active_days") or 0)
    sig = float(rp.get("signals") or 0)
    rare = ad > 0 and sig / ad < FR.RARE_SIG_PER_DAY
    wb_young = "-WB" in s and ad < FR.EXIT_MIN_DAYS
    adm = s in FR.ADMITTED_1120
    comp = FR.compass_exempt(w["n"] / max(1, w["days"]), int(w["big_days"]), float(w["big_sum"]))
    fx = FR.exit_flag(w, rp, exempt=adm or wb_young)
    rx = FR.retire_flag(w) and not comp
    dsum = t[t.strategy == s].groupby("date").r.sum().sort_index()
    last5 = float(dsum.tail(5).sum())
    shr20 = w["avg_r"] * w["n"] / (w["n"] + 20)
    floor = (ad >= 15 and w["n"] >= 30 and w["n"] >= 40 and shr20 <= -0.10 and w["wo_avg_r"] < 0 and last5 < 0)
    shr150 = w["n"] / (w["n"] + 150) * w["avg_r"] + 150 / (w["n"] + 150) * (-0.10)
    why = []
    if ad < 15:
        why.append(f"active days {ad:.0f} < 15")
    if w["n"] < 30:
        why.append(f"trades {w['n']} < 30")
    if rare and ad >= 15:
        why.append("rare/day-gated")
    if wb_young:
        why.append("WB copy < 15 active days")
    if comp:
        why.append("Compass exempt")
    if w["avg_r"] > 0:
        why.append("avg R > 0")
    if w["wo_avg_r"] > 0:
        why.append("w/o best day > 0")
    if w["t_day"] > FR.EXIT_MAX_T:
        why.append(f"day t {w['t_day']:.2f} > -1.5")
    status = ("DUE-BLOCKED (RW7-REEVAL open)" if fx and s.startswith("RW7-gapdn-bounce-early-short-FD") and not s.endswith("WB3")
              else "DUE (FOOTRACE-EXIT)" if fx else "DUE (RETIRE-R3)" if rx else "FLOOR-ONLY (owner)" if floor else "NOT DUE")
    rows.append({"setup": s, "accts_now": "/".join(LBL.get(a, a) for a in where.get(s, [])) or "-",
                 "drag": round(st.at[s, "drag"], 3) if s in st.index else None,
                 "red_R": round(st.at[s, "red_R"], 1) if s in st.index else None,
                 "green_R": round(st.at[s, "green_R"], 1) if s in st.index else None,
                 "arena_lots": int(st.at[s, "n"]) if s in st.index else 0, "red_top3": int(st.at[s, "red_top3"]) if s in st.index else 0,
                 "heavy": s in heavy.index, "fwd_red_R": next((r["red_R"] for r in rep["fwd_setups"] if r["setup"] == s), None),
                 "n": int(w["n"]), "days": int(w["days"]), "active_days": int(ad), "sig_per_day": round(sig / ad, 2) if ad else None,
                 "total_r": round(w["total_r"], 1), "avg_r": round(w["avg_r"], 3), "wo_avg_r": round(w["wo_avg_r"], 3),
                 "wo2_avg_r": None if w["wo2_avg_r"] is None else round(w["wo2_avg_r"], 3),
                 "best_share": None if w["best_share"] is None else round(w["best_share"], 2), "t_day": round(w["t_day"], 2),
                 "last10_r": round(w["last10_r"], 1), "last5_r": round(last5, 1), "shrunk150": round(shr150, 3),
                 "footrace_exit": fx, "retire_r3": rx, "gy_floor": floor, "compass": comp,
                 "on_ft_exit_review": s in ex_list, "on_ft_retire_review": s in re_list, "gen_consent": s.startswith("GEN-"),
                 "status": status, "not_due_why": "; ".join(why) if status == "NOT DUE" else ""})
chk = pd.DataFrame(rows).sort_values("drag", ascending=False, na_position="last")
chk.to_csv(OUT / "rule_check.csv", index=False)
rep["footrace_json_exit"] = sorted(ex_list)
rep["footrace_json_retire"] = sorted(re_list)
# every arena setup FOOTRACE-EXIT flags now on my whole record (agreement check vs footrace.json)
arena_now = {s for s, a in where.items() if any(x in FR.ARENA for x in a)}
mine = set()
for s in arena_now:
    if s in whole.index:
        rp = reps.get(s) or {}
        ad = float(rp.get("active_days") or 0)
        if FR.exit_flag(whole.loc[s].to_dict(), rp, exempt=s in FR.ADMITTED_1120 or ("-WB" in s and ad < 15)):
            mine.add(s)
rep["agree_exit"] = {"mine_not_ft": sorted(mine - ex_list), "ft_not_mine": sorted(ex_list - mine)}

# ---- RW7-REEVAL condition
rw = t[t.strategy == "RW7-gapdn-bounce-early-short-FD"].groupby("date").r.sum()
w1 = ["2026-12-11", "2026-12-14", "2026-12-15"]
w2 = ["2026-12-16", "2026-12-17", "2026-12-18", "2026-12-21", "2026-12-22"]
after = [d for d in sorted(daily.index) if d > "2026-12-22"]
rep["rw7"] = {"w1": {d: round(rw.get(d, 0), 1) for d in w1}, "w1_green": int(sum(rw.get(d, 0) > 0 for d in w1)),
              "w2": {d: round(rw.get(d, 0), 1) for d in w2}, "w2_green": int(sum(rw.get(d, 0) > 0 for d in w2)),
              "after": {d: round(rw.get(d, 0), 1) for d in after}, "after_R": round(sum(rw.get(d, 0) for d in after), 1),
              "since_1223_green": int(sum(rw.get(d, 0) > 0 for d in after))}

# ---- SIMULATED green days
def sim(removed, d0=A0):
    keep = ah[~(ah.strategy.isin(removed) & (ah.date >= d0))]
    dd = keep.groupby("date").r.sum().reindex(daily.index, fill_value=0.0)
    sub = daily[daily.index >= d0]
    dd = dd[dd.index >= d0]
    rem = ah[ah.strategy.isin(removed) & (ah.date >= d0)]
    rd = rem.groupby("date").r.sum().reindex(sub.index, fill_value=0.0)
    from mcf.analytics.robust import day_t
    per = {}
    for s in removed:
        r_s = ah[(ah.strategy == s) & (ah.date >= d0)].groupby("date").r.sum().reindex(sub.index, fill_value=0.0)
        alt = sub - r_s
        per[s] = {"R": round(r_s.sum(), 1), "red_to_green": int(((sub < 0) & (alt > 0)).sum()),
                  "green_to_red": int(((sub > 0) & (alt < 0)).sum())}
    return {"sessions": len(sub), "green_before": int((sub > 0).sum()), "green_after": int((dd > 0).sum()),
            "R_before": round(sub.sum(), 1), "R_after": round(dd.sum(), 1), "removed_lots": len(rem),
            "removed_R": round(rem.r.sum(), 1), "removed_day_t": round(float(day_t(rd.tolist())), 2),
            "per_setup": per, "flips": {d: [round(sub[d], 1), round(dd[d], 1)] for d in sub.index if np.sign(sub[d]) != np.sign(dd[d])}}

due_now = sorted(chk[chk.status.str.startswith("DUE")].setup) 
due_all = sorted((mine | ex_list) & set(ah.strategy))
rep["S1_due_heavy"] = {"removed": due_now, **sim(due_now)}
rep["S1_due_all_exit_list"] = {"removed": due_all, **sim(due_all)}
rep["S2_walkforward"] = {"removed": ["RW7-gapdn-bounce-early-short-FD"], **sim(["RW7-gapdn-bounce-early-short-FD"], "2026-12-21")}
def fsim(removed):
    keep = x[~x.setup.isin(removed)].groupby("date").r.sum().reindex(fd.index, fill_value=0.0)
    return {"removed": removed, "green_before": int((fd > 0).sum()), "green_after": int((keep > 0).sum()),
            "red_before": int((fd < 0).sum()), "red_after": int((keep < 0).sum()),
            "R_before": round(fd.sum(), 1), "R_after": round(keep.sum(), 1)}
rep["S1_fwd_due_exit_list"] = fsim(due_all)
(OUT / "result.json").write_text(json.dumps(rep, indent=1, default=str))
print(json.dumps({k: v for k, v in rep.items() if k not in ("red_days_pooled", "fwd_setups")}, indent=1, default=str)[:9000])
