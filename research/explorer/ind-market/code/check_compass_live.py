"""I11 pack check: the pack's Compass mark table against the marks the LIVE card recorded (branch mcf-data-compass, compass/<date>.csv).
Input against input only (no label, return or R). Educational only - not financial advice.
usage: python check_compass_live.py PACK_DIR COMPASS_CSV_DIR OUT_JSON
The live card fetched its bars during the session (and re-fetched late marks as 'backfilled'); the pack uses bars downloaded on 2026-12-31.
Differences are therefore expected where a vote sits on a knife edge (late prints, corrections); this measures how often."""
import json, sys, glob, os
import numpy as np, pandas as pd
PK, CD, OUTJ = sys.argv[1], sys.argv[2], sys.argv[3]
mm = dict(np.load(os.path.join(PK, "mkt_minute.npz"))); dates = list(mm["dates"]); code = {"UP-confirmed": 2, "leaning up": 1, "mixed": 0, "leaning down": -1, "DOWN-confirmed": -2}; st = {"UP": 1, "DOWN": -1, "MIXED": 0, "UNCONFIRMED": 0}
rows = []
for f in sorted(glob.glob(os.path.join(CD, "20*.csv"))):
    x = pd.read_csv(f, dtype=str, keep_default_na=False)
    for r in x.to_dict("records"):
        if r["date"] not in dates: continue
        i = dates.index(r["date"]); T = int(r["T"][:2]) * 60 + int(r["T"][3:]); j = (T - 585) // 15; k = T - 570 - 1
        g = lambda n: float(mm[n][i, k]); num = lambda v, m=None: (np.nan if v == "" else float(m[v] if m else v))
        rows.append(dict(date=r["date"], T=r["T"], backfilled=r["backfilled"], exists=bool(mm["m_exists"][i, j]),
                         votes=(g("mk_w60v"), num(r["votes"])), w60=(g("mk_w60c"), num(r["w60"], code)), c30=(g("mk_c30"), num(r["c30"], code)), gate1=(g("mk_gate1"), num(r["gate1_state"], st)), chk=(g("mk_chk"), num(r["checkpoint"], st)),
                         v_fo=(float(mm["m_v_fo"][i, j]), num(r["v_fo"])), v_vwap=(float(mm["m_v_vwap"][i, j]), num(r["v_vwap"])), v_breadth=(float(mm["m_v_breadth"][i, j]), num(r["v_breadth"])), v_agree=(float(mm["m_v_agree"][i, j]), num(r["v_agree"])), v_persist=(float(mm["m_persist"][i, j]), num(r["v_persist"])),
                         spy_fo=(float(mm["m_spy_fo"][i, j]), num(r["spy_fo"])), bo=(float(mm["m_bo"][i, j]), num(r["breadth_open"])), px=(float(mm["x_c_spy"][i, k]), num(r.get("spy_px", ""))), bn=num(r["breadth_n"])))
same = lambda a: (a[0] == a[1]) or (np.isnan(a[0]) and np.isnan(a[1]))
R = dict(live_marks=len(rows), sessions=len({r["date"] for r in rows}), first=min(r["date"] for r in rows), last=max(r["date"] for r in rows), marks_missing_in_pack=sum(not r["exists"] for r in rows),
         pack_marks_in_those_sessions=int(sum(mm["m_exists"][dates.index(d)].sum() for d in {r["date"] for r in rows})), backfilled=sum(r["backfilled"] == "1" for r in rows))
for n in ("votes", "w60", "c30", "gate1", "chk", "v_fo", "v_vwap", "v_breadth", "v_agree", "v_persist"):
    R[n] = dict(equal=sum(same(r[n]) for r in rows), n=len(rows), share=round(sum(same(r[n]) for r in rows) / len(rows), 4))
R["votes_abs_diff"] = {str(int(k)): int(v) for k, v in zip(*np.unique([abs(r["votes"][0] - r["votes"][1]) for r in rows if np.isfinite(r["votes"][0])], return_counts=True))}
d = np.array([abs(r["spy_fo"][0] - r["spy_fo"][1]) for r in rows]); R["spy_fo_abs_diff"] = dict(median=float(np.nanmedian(d)), p99=float(np.nanquantile(d, 0.99)), max=float(np.nanmax(d)))
d = np.array([abs(r["px"][0] / r["px"][1] - 1) for r in rows]); R["spy_px_rel_diff"] = dict(median=float(np.nanmedian(d)), p99=float(np.nanquantile(d, 0.99)), max=float(np.nanmax(d)))
d = np.array([abs(r["bo"][0] - r["bo"][1]) for r in rows]); R["breadth_abs_diff"] = dict(median=float(np.nanmedian(d)), p99=float(np.nanquantile(d, 0.99)), max=float(np.nanmax(d)))
R["live_breadth_n_values"] = {str(k): int(v) for k, v in zip(*np.unique([r["bn"] for r in rows], return_counts=True))}
R["mismatch_rows"] = [dict(date=r["date"], T=r["T"], backfilled=r["backfilled"], **{n: r[n] for n in ("votes", "w60", "c30", "gate1", "chk", "spy_fo", "bo") if not same(r[n]) or n in ("spy_fo", "bo")}) for r in rows if not all(same(r[n]) for n in ("votes", "w60", "c30", "gate1", "chk"))][:60]
json.dump(R, open(OUTJ, "w"), indent=1, default=float); print(json.dumps({k: v for k, v in R.items() if k != "mismatch_rows"}, default=float)); print(len(R["mismatch_rows"]), "mismatch rows (first 60 kept)")
