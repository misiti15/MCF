"""GW12 copy of research/workbench/wb_top25_1216/code/walk.py with ONE change: per-lot end minute T.xend (hhmm,
default 1555) replaces the fixed 15:55 flat. Vectorised 1-minute exit walk (same rules as research/solo_1130/engine.py walk_ext): from the decision-bar close,
stop first (gap-through fills at the worse of open/stop), target only when traded through by >= $0.01, trailing stop
(trail_dist R once best >= trail_trig R; applies from the next minute), time stop (close of minute entry+N while best <
tstop_r), SPY exit (SPY move against the lot since entry, 1-minute closes), flat 15:55. Educational only."""
import numpy as np, pandas as pd

NAN = float("nan")


def day_index(b):
    hhmm = (b.index.hour * 100 + b.index.minute).to_numpy()
    mins = (b.index.hour * 60 + b.index.minute).to_numpy()
    day = np.asarray(b.index.date.astype(str))
    u, st = np.unique(day, return_index=True)
    order = np.argsort(st); u, st = u[order], st[order]
    en = np.r_[st[1:], len(day)]
    return hhmm, mins, {d: (a, e) for d, a, e in zip(u, st, en)}


def walk(T, b, spy=None):
    """T rows: date, tod, side, entry, stop, tgt, trail_trig, trail_dist, tstop, tstop_r, spy_exit.
    b: 1-minute bars of the symbol (sorted, NY tz). spy: dict (date, minute-of-day) -> SPY close. Returns px, kind, xt arrays."""
    hhmm, mins, byday = day_index(b)
    O, H, L, C = (b[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    n = len(T)
    PX = np.full(n, NAN); KD = np.full(n, -1, int); XT = np.full(n, -1, int)
    cols = {k: T[k].to_numpy() for k in ("date", "tod", "side", "entry", "stop", "tgt", "trail_trig", "trail_dist", "tstop", "tstop_r", "spy_exit", "xend")}
    for j in range(n):
        d = cols["date"][j]
        if d not in byday:
            continue
        a, e_ = byday[d]
        hm = hhmm[a:e_]
        tod = int(cols["tod"][j])
        k0 = a + np.searchsorted(hm, tod, "left")
        xe = int(cols["xend"][j]); k1 = a + np.searchsorted(hm, xe, "left")
        s = int(cols["side"][j]); e = float(cols["entry"][j]); st0 = float(cols["stop"][j]); tg = float(cols["tgt"][j])
        R = abs(e - st0)
        if k1 <= k0:
            if k1 < e_:
                PX[j], KD[j], XT[j] = O[k1], 0, xe
            elif k0 > a:
                PX[j], KD[j], XT[j] = C[e_ - 1], 0, hhmm[e_ - 1] + 1
            continue
        h, l, o, c = H[k0:k1], L[k0:k1], O[k0:k1], C[k0:k1]
        fav = h if s == 1 else l
        best = np.maximum.accumulate(np.maximum(s * (fav - e) / R, 0.0))
        bprev = np.r_[0.0, best[:-1]]
        stop = np.full(len(h), st0)
        tt, td = cols["trail_trig"][j], cols["trail_dist"][j]
        if tt == tt and tt is not None:
            lvl = e + s * (bprev - td) * R
            on = bprev >= tt
            stop = np.where(on, np.maximum(stop, lvl) if s == 1 else np.minimum(stop, lvl), stop)
        big = len(h) + 10
        hit_s = (l <= stop) if s == 1 else (h >= stop)
        ks = int(np.argmax(hit_s)) if hit_s.any() else big
        if tg == tg:
            hit_t = (h >= tg + 0.01) if s == 1 else (l <= tg - 0.01)
            kt = int(np.argmax(hit_t)) if hit_t.any() else big
        else:
            kt = big
        kx = big
        ts_ = cols["tstop"][j]
        if ts_ == ts_ and ts_:
            em = (tod // 100) * 60 + tod % 100
            hx = (mins[k0:k1] + 1 - em >= ts_) & (best < cols["tstop_r"][j])
            kx = int(np.argmax(hx)) if hx.any() else big
        ksp = big
        sx = cols["spy_exit"][j]
        if spy is not None and sx == sx and sx:
            em = (tod // 100) * 60 + tod % 100
            s0 = spy.get((d, em - 1))
            if s0 is not None:
                sp = np.array([spy.get((d, int(m)), np.nan) for m in mins[k0:k1]])
                hx = s * (sp / s0 - 1) * 100 <= -sx + 1e-9
                ksp = int(np.argmax(hx)) if hx.any() else big
        k = min(ks, kt, kx, ksp)
        if k >= big:
            if k1 < e_:
                PX[j], KD[j], XT[j] = O[k1], 0, xe
            else:
                PX[j], KD[j], XT[j] = c[-1], 0, hhmm[k1 - 1] + 1
            continue
        if k == ks:
            PX[j] = min(o[k], stop[k]) if s == 1 else max(o[k], stop[k]); KD[j] = 1; XT[j] = hhmm[k0 + k]
        elif k == kt:
            PX[j] = tg; KD[j] = 2; XT[j] = hhmm[k0 + k]
        else:
            PX[j] = c[k]; KD[j] = 0; XT[j] = hhmm[k0 + k] + 1
    return PX, KD, XT
