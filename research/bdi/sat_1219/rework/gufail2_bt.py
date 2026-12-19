"""BDI sat 1219 rule-18 rework GUFAIL2: 28-config grid around GUFAIL-1214 (research/bdi/1214/gufail_bt.py), rules frozen
in PREREG.md (sha256 checked; pushed 2c0fb0b57e before scoring). 2-year screen (Setup Generator panel). Run with
PYTHONPATH=/home/user/MCF (panel data lives there, read-only; the loader never reads the locked block 2024-11..2025-02).
Usage: python gufail2_bt.py. Educational only - not financial advice."""
import hashlib, itertools, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
assert hashlib.sha256((HERE / "PREREG.md").read_bytes()).hexdigest() == (HERE / "PREREG.sha256").read_text().split()[0]
from mcf.research.generator import data as GD
from mcf.research.generator.screen import first_rows
from mcf.research.gates import t_required
ETB = HERE.parents[2] / "movehunt_1209" / "short-etb" / "etb_universe.csv"   # path fix (run 2, before any result): same file as GUFAIL-1214
assert ETB.exists()
N_LINEAGE = 29; BAR = t_required(N_LINEAGE)


def stats(X):
    if not len(X):
        return dict(n=0)
    g = X.groupby("date").r.sum(); gm = X.groupby("date").r.mean(); top = g.sort_values(ascending=False)
    dt = float(gm.mean() / (gm.std(ddof=1) / np.sqrt(len(gm)))) if len(gm) > 2 and gm.std(ddof=1) > 0 else np.nan
    bshare = float(top.iloc[0] / g[g > 0].sum()) if (g > 0).any() else np.nan
    mo = X.groupby(X.date.str[:7]).r.mean()
    c = X[np.isfinite(X.ctl)]
    return dict(n=len(X), sessions=X.date.nunique(), avg=X.r.mean(), day_t=dt, wob=X[X.date != top.index[0]].r.mean(),
                wot2=X[~X.date.isin(top.index[:2])].r.mean() if X.date.nunique() > 2 else np.nan, best_share=bshare,
                pos_months=float((mo > 0).mean()), excess=float((c.r - c.ctl).mean()) if len(c) else np.nan, total=X.r.sum())


def main():
    P = GD.load(workers=1)
    assert not any(str(d)[:7] in ("2024-11", "2024-12", "2025-01", "2025-02") for d in P.days)
    out = []
    def p(*a): out.append(" ".join(str(x) for x in a)); print(*a, flush=True)
    a = P.a; tod = a["tod"].astype(np.int32); day = P.day; names = P.sym_names[P.sym_codes]
    spy = names == "SPY"
    sg = pd.Series(a["gap"][spy].astype(float)).groupby(day[spy]).first()
    m950 = tod == 950
    f950 = pd.Series(a["spy_fo"][m950].astype(float)).groupby(day[m950]).first()
    gapday = np.zeros(P.n_days, bool); gapday[sg.index[sg >= 0.25]] = True
    ref = np.full(P.n_days, np.nan); ref[f950.index] = f950.values
    etb = set(pd.read_csv(ETB).query("etb_ok == True").symbol.astype(str))
    sfo = a["spy_fo"].astype(np.float32); gap = a["gap"].astype(np.float32); fo = a["fromOpen_atr"].astype(np.float32)
    vw = a["vwap_atr"].astype(np.float32); adv = a["adv20"] >= 95e6
    univ = np.isin(names, list(etb)) & ~np.isin(names, ["SPY", "QQQ", "IWM"])
    p(f"BDI sat 1219 GUFAIL2 rework | 2-year screen (E2 panel: Setup Generator panel, production + TOD costs) | sessions {P.n_days} "
      f"| gap-up sessions {int(gapday.sum())} | locked block not read | lineage N {N_LINEAGE}, day-t bar {BAR}")

    def run(D, F, W, G, dropped=None):
        hi = 1130 if W == "1030-1130" else 1400
        m = (tod >= 1030) & (tod <= hi) & gapday[day] & (sfo <= ref[day] - D) & adv & univ
        if dropped != "spy_lt0": m &= sfo < 0
        if dropped != "gap": m &= gap >= 1.0
        if dropped != "fromopen": m &= fo <= F
        if dropped != "vwap": m &= vw < 0
        idx = first_rows(P.sd, np.flatnonzero(m))
        r = a["r_short_" + G][idx].astype(float); ok = np.isfinite(r); idx, r = idx[ok], r[ok]
        X = pd.DataFrame({"r": r, "date": P.days[day[idx]].astype(str), "split": P.split[idx], "reg": P.day_regime[day[idx]]})
        X["ctl"] = P.control("short_" + G, idx)
        return X

    cfgs = [dict(D=D, F=F, W=W, G=G, dropped=None) for D, F, W, G in itertools.product((0.20, 0.30, 0.50), (-0.5, -1.0), ("1030-1130", "1030-1400"), ("holdtr", "t1s1"))]
    cfgs += [dict(D=0.30, F=-0.5, W="1030-1400", G="holdtr", dropped=k) for k in ("vwap", "gap", "fromopen", "spy_lt0")]
    assert len(cfgs) == 28
    rows, keep = [], {}
    for i, c in enumerate(cfgs):
        cid = f"C{i + 1:02d}"
        X = run(**c); keep[cid] = X
        tr, va = X[X.split == 0], X[X.split == 1]
        s, st, sv = stats(X), stats(tr), stats(va)
        rows.append(dict(cid=cid, **c, **{k: s.get(k) for k in ("n", "sessions", "avg", "day_t", "wob", "wot2", "best_share", "pos_months", "excess", "total")},
                         tr_n=st.get("n"), tr_avg=st.get("avg"), tr_wot2=st.get("wot2"), tr_excess=st.get("excess"),
                         va_n=sv.get("n"), va_avg=sv.get("avg"), va_wot2=sv.get("wot2"), va_excess=sv.get("excess"), va_t=sv.get("day_t"),
                         up=X[X.reg == 2].r.mean(), down=X[X.reg == 0].r.mean()))
    R = pd.DataFrame(rows)
    R.round(4).to_csv(HERE / "rework_configs.csv", index=False)
    pd.set_option("display.width", 300); pd.set_option("display.max_rows", 100)
    p("\nall 28 configs (full / TRAIN / VALID; R after costs):")
    p(R.drop(columns=["total"]).round(3).to_string(index=False))
    # selection on TRAIN
    cand = R[(R.tr_n >= 100)].sort_values("tr_wot2", ascending=False)
    L = cand.iloc[0]
    grid = R[R.dropped.isna()]
    nb = grid[(grid.G == L.G) & (grid.cid != L.cid) & (((grid.D != L.D).astype(int) + (grid.F != L.F).astype(int) + (grid.W != L.W).astype(int)) == 1)] if pd.isna(L.dropped) else grid.iloc[:0]
    plateau = bool(len(nb) and (nb.tr_wot2 > 0).mean() >= 0.5)
    p(f"\nTRAIN leader (by TRAIN avg w/o top-2 days): {L.cid} D {L.D} F {L.F} W {L.W} G {L.G} dropped {L.dropped} | TRAIN n {L.tr_n} avg {L.tr_avg:+.4f} w/o top-2 {L.tr_wot2:+.4f}")
    p(f"  plateau: {len(nb)} neighbours, TRAIN w/o top-2 > 0 in {int((nb.tr_wot2 > 0).sum())} -> {plateau}")
    p(f"  VALID (read once): n {L.va_n} avg {L.va_avg:+.4f} w/o top-2 {L.va_wot2:+.4f} excess {L.va_excess:+.4f} day t {L.va_t:+.2f}")
    p(f"  full: n {L.n} on {L.sessions} sessions avg {L.avg:+.4f} day t {L.day_t:+.2f} w/o best {L.wob:+.4f} w/o top-2 {L.wot2:+.4f} best share {L.best_share:.0%} pos months {L.pos_months:.0%} | up-close {L.up:+.3f} down-close {L.down:+.3f}")
    ok = (L.n >= 100 and L.sessions >= 20 and L.avg > 0 and L.day_t >= BAR and L.tr_avg > 0 and L.va_avg > 0 and L.tr_excess > 0 and L.va_excess > 0
          and L.wob > 0 and L.wot2 > 0 and L.best_share < 0.5 and L.pos_months >= 0.54 and plateau)
    near = (not ok) and L.avg > 0 and L.va_avg > 0 and L.va_wot2 > 0 and L.tr_excess > 0 and L.va_excess > 0 and L.day_t >= 1.0
    fin = R[(R.n >= 100) & (R.avg > 0) & (R.wob > 0) & (R.best_share < 0.5)]
    p(f"\nfinalists (full window: n >= 100, avg > 0, w/o best day > 0, best-day share < 50%): {len(fin)}")
    if len(fin):
        p(fin[["cid", "D", "F", "W", "G", "dropped", "n", "avg", "day_t", "wob", "wot2", "best_share", "tr_avg", "va_avg", "tr_excess", "va_excess"]].round(3).to_string(index=False))
    p(f"\nGUFAIL2 PASS {ok}; near-miss {near} | configs 28 (lineage N {N_LINEAGE}, day-t bar {BAR})")
    p("Educational only - not financial advice.")
    (HERE / "rework_out.txt").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
