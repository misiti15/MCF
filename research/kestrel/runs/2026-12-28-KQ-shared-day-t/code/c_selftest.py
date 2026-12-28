"""KQ-02 analyst C - self-test: the sufficient-statistic shortcuts against a slow rebuild from lots.
Educational only - not financial advice. Not a configuration (no result is scored); prints max abs differences.
Builds one resampled-sessions world and one nested bootstrap draw lot by lot with pandas and compares every
estimator / SE with c_common.outer and c_common.boot_t, plus the two-way cluster variance used in c_placebo.
"""
import numpy as np
import pandas as pd
import c_common as cc

pop, win = "arena", "ALL"
P = cc.Panel(pop, win)
L = cc.load_lots(pop, win)
keys = cc.unit_keys(L)
di = L.date.map({d: i for i, d in enumerate(P.dates)}).values
rng = np.random.default_rng(7)
idx = rng.integers(0, P.D, size=P.D)                     # world
W = cc.slot_stats(P.S, idx)
O = cc.outer(W)
inner = rng.integers(0, P.D, size=(1, P.D))              # one nested draw of the world's slots
Cb = cc.counts_from_idx(inner, P.D)
tabs = cc.boot_t(W, O, Cb, 8)


def slow(frame):
    """frame: lots with columns slot, setup, r -> dict of stats (clusters = slots)."""
    N = len(frame)
    g = frame.groupby("slot").r.agg(["sum", "count"])
    Dn = len(g)
    tl = frame.r.mean()
    cells = frame.groupby(["slot", "setup"]).r.agg(["mean", "sum", "count"]).reset_index()
    C = len(cells)
    tc = cells["mean"].mean()
    md = g["sum"] / g["count"]
    td = md.mean()
    se_f1 = np.sqrt(Dn / (Dn - 1) * ((g["sum"] - tl * g["count"]) ** 2).sum()) / N
    cc_ = cells.assign(e=cells["mean"] - tc).groupby("slot").e.sum()
    se_cc = np.sqrt(Dn / (Dn - 1) * (cc_ ** 2).sum()) / C
    st_ = frame.groupby("setup").r.agg(["sum", "count"])
    Sn = len(st_)
    v_setup = Sn / (Sn - 1) * ((st_["sum"] - tl * st_["count"]) ** 2).sum() / N ** 2 if Sn > 1 else np.nan
    v_cell = C / (C - 1) * ((cells["sum"] - tl * cells["count"]) ** 2).sum() / N ** 2
    return dict(tl=tl, tc=tc, td=td, se_a=frame.r.std() / np.sqrt(N), se_b=cells["mean"].std() / np.sqrt(C),
                se_c=md.std() / np.sqrt(Dn), se_f1=se_f1, se_cc=se_cc, v_cell=v_cell, v_setup=v_setup, Dn=Dn)


Kc = cc.counts_from_idx(idx[None, :], P.D)
worst = {}
for j in [0, 1, 2, 5, 9, 20, 30, 45, 60, 100]:
    mk = (keys[P.units.unit_class[j]] == P.units.unit[j]).values
    by = [np.flatnonzero(mk & (di == d)) for d in range(P.D)]
    wl = pd.concat([L.iloc[by[d]].assign(slot=s) for s, d in enumerate(idx)])
    if wl.slot.nunique() < 3:
        continue
    a = slow(wl)
    for q in ("tl", "tc", "td", "se_a", "se_b", "se_c", "se_f1", "se_cc", "v_cell"):
        worst[q] = max(worst.get(q, 0), abs(a[q] - O[q][j]))
    ns, Ts = P.setup_mats[j]
    if ns.shape[1] > 1:
        nk, Tk = (Kc @ ns)[0], (Kc @ Ts)[0]
        Sa = (nk > 0).sum()
        vs = Sa / (Sa - 1) * ((Tk - O["tl"][j] * nk) ** 2).sum() / O["N"][j] ** 2
        worst["v_setup"] = max(worst.get("v_setup", 0), abs(vs - a["v_setup"]))
    # nested draw: slots of the world drawn again, each drawn slot a new cluster
    parts = [wl[wl.slot == s].assign(slot=1000 + i) for i, s in enumerate(inner[0])]
    il = pd.concat(parts)
    if il.slot.nunique() >= 3:
        b = slow(il)
        ref = [(b["tl"] - a["tl"]) / b["se_f1"], (b["tc"] - a["tc"]) / b["se_cc"], (b["td"] - a["td"]) / b["se_c"]]
        for name, r_, t_ in zip(("boot_t_lot", "boot_t_cell", "boot_t_day"), ref, tabs):
            if np.isfinite(t_[0, j]):
                worst[name] = max(worst.get(name, 0), abs(abs(r_) - t_[0, j]))
print("max abs difference, fast vs slow rebuild:")
for k, v in worst.items():
    print(f"  {k:12s} {v:.2e}")
assert max(worst.values()) < 1e-8
print("SELFTEST OK")
