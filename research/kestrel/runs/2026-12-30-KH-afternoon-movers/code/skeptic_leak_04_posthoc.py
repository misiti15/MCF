# Educational only — not financial advice
"""KH-05 leak skeptic, step 4: POST-HOC attacks on the skeptic's own raw-pack rebuild. Every cut below is labelled
exploratory / post-hoc, is counted, and cannot turn a FAIL into a PASS (it may downgrade a PASS or become a
follow-up row for NEW sessions). Bar study on 2-year history bars and Live session bars; not Live trades.

  S0  own seam test: packs cut at the 11:59 bar (red_cut/) against the full reduce - facts known at 12:00
  P1  seam-separated label: decision points 12:05..15:30 only (reference = the 12:04 close or later)
  P2  tradable-reference label: the 12:00 decision point measured from the 12:00 OPEN, not the 11:59 close
  P3  recall by the mover's decision time (12:00 exactly / 12:05-13:55 / 14:00+)
  P4  without rows that had an overnight open-vs-prior-close jump of 20%+ in the last 15 sessions (price basis)
  P5  without hist_gap rows (HOLDOUT; DA12 was registered on DEV only)
  P6  Live session bars: first 20 sessions (trailing windows reach across the tier seam) against the later 33
  P7  stale reference: rows whose 11:59 reference close is older than the 11:59 bar
  P8  chain test for B1: sign by the REALISED afternoon side (uses the future on purpose)
  P9  half-open afternoon: names with fewer than 200 of the 235 afternoon bars
  P10 class-known common stocks only (funds, leveraged / inverse / volatility products and unknown classes out)

Run: python skeptic_leak_04_posthoc.py --mine <dir with mine.parquet> --skl /home/user/kh05-scratch/skl --out <run>/skeptic_leak
"""
import argparse, glob, json, os, sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skeptic_leak_03_compare_score as S3  # noqa: E402  (the skeptic's own scorer)

SETS = S3.SETS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mine", required=True)
    ap.add_argument("--skl", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    u = pd.read_parquet(os.path.join(a.mine, "mine.parquet"))
    u["session"] = u.session.astype(str)
    ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", ".."))
    cls = pd.read_csv(os.path.join(ROOT, "research", "explorer", "2026-12-26-B-tradable-shorts", "results", "classes.csv"))
    u = u.merge(cls[["symbol", "kind"]].drop_duplicates("symbol"), on="symbol", how="left")
    u["kind"] = u.kind.fillna("UNKNOWN")
    out = {}
    # ------------------------------------------------------------------ S0 own seam test
    pre = ["n20", "late5", "o930", "hi20", "lo20", "vol20", "c950", "n150", "late5_12", "hi_am", "lo_am", "hi60",
           "lo60", "hi30", "lo30", "vol_am", "vol60", "tpv_am", "c1159", "c1159_min", "am_u", "am_d", "am_ref_u",
           "am_ref_d"]
    post = ["aft_u", "aft_d", "aftp_u", "aftp_d", "p_e", "p_x", "wd_u"]
    seam = {"sessions": [], "cells_compared": 0, "cells_changed": 0, "symbols_lost": 0, "label_cells_left": 0}
    for p in sorted(glob.glob(os.path.join(a.skl, "red_cut", "*.parquet"))):
        s = os.path.basename(p)[:10]
        c = pd.read_parquet(p).set_index("symbol")
        f = pd.read_parquet(os.path.join(a.skl, "red", f"{s}.parquet")).set_index("symbol")
        f = f[f.n150 > 0]                                   # names with a bar before 12:00
        seam["symbols_lost"] += int(len(f.index.difference(c.index)))
        c = c.reindex(f.index)
        for col in pre:
            x, y = f[col].to_numpy(float), c[col].to_numpy(float)
            seam["cells_compared"] += len(x)
            seam["cells_changed"] += int((~((x == y) | (np.isnan(x) & np.isnan(y)))).sum())
        # with the afternoon removed no label may survive, except whole-day moves decided and finished before 12:00
        seam["label_cells_left"] += int(sum(np.isfinite(c[col].to_numpy(float)).sum() for col in post[:-1]))
        seam["sessions"].append(s)
    out["S0_seam"] = seam
    print("S0", {k: v for k, v in seam.items() if k != "sessions"}, len(seam["sessions"]), "sessions")
    # ------------------------------------------------------------------ own rankers (as step 3)
    dev = u[u.split == "dev"]
    hold = u[u.split == "holdout"].copy().reset_index(drop=True)
    scp = dev[dev.dev_part == "score"].copy().reset_index(drop=True)
    M_dev = {k: S3.fit(dev[dev.dev_part == "fit"], SETS[k], "y") for k in ("R1200", "R950")}
    M_all = {k: S3.fit(dev, SETS[k], "y") for k in ("R1200", "R950")}
    rows = []
    for lab, df, M in (("DEV-score", scp, M_dev), ("HOLDOUT", hold, M_all)):
        for k in ("R1200", "R950"):
            df["rk_" + k] = S3.ranks(df, M[k].decision_function(df[[f + "_pr" for f in SETS[k]]].to_numpy(float)))
        df["rk_BMOV"] = S3.ranks(df, df.rng_am.to_numpy(float))

        def cell(name, ycol, sub=None, within=None, vs="R950", note=""):
            d = df if sub is None else df[sub].copy()
            if sub is not None:                             # rows removed: re-rank among the rows that are left
                for k in ("R1200", "R950"):
                    d["rk_" + k] = S3.ranks(d, M[k].decision_function(d[[f + "_pr" for f in SETS[k]]].to_numpy(float)))
                d["rk_BMOV"] = S3.ranks(d, d.rng_am.to_numpy(float))
            r1, tot = S3.rec(d, d.rk_R1200.to_numpy(), ycol, within=within)
            r0, _ = S3.rec(d, d["rk_" + vs].to_numpy(), ycol, within=within)
            ok = tot >= (5 if within else 1)
            rows.append(S3.summ(name, (r1 - r0)[ok], int(d[ycol].sum() if within is None else (d[ycol] & d[within]).sum()),
                                lhs=float(r1[ok].mean()), rhs=float(r0[ok].mean()), block=lab, note=note))
            return (r1 - r0)[ok]

        # registered cells again, as the reference lines
        cell("A1 (registered label)", "y")
        cell("A2 (registered label)", "y", vs="BMOV")
        cell("A5 (registered label)", "y", within="fresh")
        # P1
        df["fresh5"] = df.y5 & ~df.am_y
        cell("P1 A1, label from 12:05", "y5", note="post-hoc")
        cell("P1 A2, label from 12:05", "y5", vs="BMOV", note="post-hoc")
        cell("P1 A5, label from 12:05", "y5", within="fresh5", note="post-hoc")
        # P2
        df["fresho"] = df.yo & ~df.am_y
        cell("P2 A1, 12:00 point from the 12:00 open", "yo", note="post-hoc")
        cell("P2 A2, 12:00 point from the 12:00 open", "yo", vs="BMOV", note="post-hoc")
        cell("P2 A5, 12:00 point from the 12:00 open", "yo", within="fresho", note="post-hoc")
        # P3 by decision time of the mover (a name on both sides: the larger ATR move)
        both = df.y_up & df.y_dn
        dec = np.where(both, np.where(df.aft_u >= df.aft_d, df.aft_mu, df.aft_md), np.where(df.y_up, df.aft_mu, df.aft_md))
        df["dec_1200"] = df.y & (dec == 150)
        df["dec_early"] = df.y & (dec > 150) & (dec < 270)
        df["dec_late"] = df.y & (dec >= 270)
        for nm, col in (("decided at 12:00 exactly", "dec_1200"), ("decided 12:05-13:55", "dec_early"),
                        ("decided 14:00 or later", "dec_late")):
            cell(f"P3 A1 over movers {nm}", "y", within=col, note="post-hoc; conditions on the outcome")
            cell(f"P3 A2 over movers {nm}", "y", within=col, vs="BMOV", note="post-hoc; conditions on the outcome")
        # P4 price basis
        ok4 = (df.max_ogap15 < np.log(1.2)).to_numpy()
        cell("P4 A1 without 20%+ overnight-jump rows (15 sessions)", "y", sub=ok4,
             note=f"post-hoc; rows removed {int((~ok4).sum())}, movers removed {int((df.y & ~ok4).sum())}")
        # P5 hist_gap
        ok5 = (~df.hist_gap).to_numpy()
        cell("P5 A1 without hist_gap rows", "y", sub=ok5,
             note=f"post-hoc; rows removed {int((~ok5).sum())}, movers removed {int((df.y & ~ok5).sum())}")
        # P7 stale reference
        ok7 = (df.c1159_min == 149).to_numpy()
        cell("P7 A1 without stale 11:59 references", "y", sub=ok7,
             note=f"post-hoc; rows removed {int((~ok7).sum())}, movers removed {int((df.y & ~ok7).sum())}, "
                  f"top-50 rows removed {int(((df.rk_R1200 < 50) & ~ok7).sum())}")
        # P9 thin afternoon
        ok9 = (df.n_pm >= 200).to_numpy()
        cell("P9 A1 without names with < 200 afternoon bars", "y", sub=ok9,
             note=f"post-hoc; uses the future (afternoon bar count): rows removed {int((~ok9).sum())}, "
                  f"movers removed {int((df.y & ~ok9).sum())}")
        # P10 common stocks only (class file: December 2026 snapshot; 'unknown' class holds some leveraged funds
        # that the builder's lev flag misses, e.g. UVIX, FNGU, NVDX)
        ok10 = (df.kind == "STOCK").to_numpy()
        note10 = (f"post-hoc; rows removed {int((~ok10).sum())}, movers removed {int((df.y & ~ok10).sum())}; "
                  f"unknown-class rows {int((df.kind == 'UNKNOWN').sum())}")
        cell("P10 A1, class-known common stocks only", "y", sub=ok10, note=note10)
        cell("P10 A2, class-known common stocks only", "y", sub=ok10, vs="BMOV", note=note10)
        cell("P10 A5, class-known common stocks only", "y", sub=ok10, within="fresh", note=note10)
        if lab == "HOLDOUT":
            # P6 tier seam
            a1 = cell("A1 (registered label) again", "y")
            a2 = S3.rec(df, df.rk_R1200.to_numpy(), "y")[0] - S3.rec(df, df.rk_BMOV.to_numpy(), "y")[0]
            rows.pop()
            live = sorted(df[df.tier == "live"].session.unique())
            for nm, ss in (("first 20 Live sessions (windows cross the tier seam)", live[:20]),
                           ("later 33 Live sessions", live[20:])):
                rows.append(S3.summ(f"P6 A1, {nm}", a1[a1.index.isin(ss)], None, block=lab, note="post-hoc"))
                rows.append(S3.summ(f"P6 A2, {nm}", a2[a2.index.isin(ss)], None, block=lab, note="post-hoc"))
        # P8 chain test with the future
        fut = np.sign((df.c_net - df.c1159).fillna(0.0)).astype(int)
        ev = S3.controls(df.assign(side12=fut), (df.rk_R1200 < 50).to_numpy())
        rows.append(S3.summ("P8 B1 chain test: side = sign of the realised 11:59-to-15:54 move (FUTURE, on purpose)",
                            ev.groupby("session").e.mean(), len(ev), block=lab, note="not a result: shows the chain can see an effect"))
        # descriptive counts (no outcome mean beyond shares)
        mv = df[df.y]
        out[f"desc_{lab}"] = {
            "movers": int(len(mv)), "share_decided_at_1200": float(mv.dec_1200.mean()),
            "share_decided_1205_1355": float(mv.dec_early.mean()), "share_decided_1400_plus": float(mv.dec_late.mean()),
            "stale_ref_rows_share": float((df.c1159_min < 149).mean()), "stale_ref_movers_share": float((mv.c1159_min < 149).mean()),
            "stale_ref_top50_share": float((df[df.rk_R1200 < 50].c1159_min < 149).mean()),
            "thin_pm_rows_share": float((df.n_pm < 200).mean()), "thin_pm_movers_share": float((mv.n_pm < 200).mean()),
            "ogap20_rows_share": float((df.max_ogap15 >= np.log(1.2)).mean()), "ogap20_movers_share": float((mv.max_ogap15 >= np.log(1.2)).mean()),
            "ogap20_top50_share": float((df[df.rk_R1200 < 50].max_ogap15 >= np.log(1.2)).mean()),
            "non_stock_movers_share": float((mv.kind != "STOCK").mean()),
            "sessions_with_half_or_more_non_stock_movers": sorted(
                (mv.kind != "STOCK").groupby(mv.session).mean().loc[lambda x: x >= 0.5].round(2).to_dict().items()),
            "y_vs_y5_same_names_share": float((df.y & df.y5).sum() / df.y.sum()),
            "y_vs_yo_same_names_share": float((df.y & df.yo).sum() / df.y.sum())}
    tab = pd.DataFrame(rows)
    tab.to_csv(os.path.join(a.out, "03_posthoc_cells.csv"), index=False)
    json.dump(out, open(os.path.join(a.out, "03_posthoc_desc.json"), "w"), indent=1)
    pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 70)
    print(tab[["cell", "block", "n", "sessions", "avg", "lhs", "rhs", "wo_best", "wo_top2", "best_share", "day_t",
               "carry_t", "pos_days"]].round(3).to_string())
    print(json.dumps(out, indent=1)[:3000])


if __name__ == "__main__":
    main()
