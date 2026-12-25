"""A10 shared: dumped-panel loader usable by mcf.research.generator.screen, LR8 cost, run files. 2-year screen.
Env: MCF_ROOT (trunk checkout), A10_PANEL (dump folder). Educational only - not financial advice."""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT, PANEL = Path(os.environ["MCF_ROOT"]), Path(os.environ["A10_PANEL"])
sys.path.insert(0, str(ROOT))
from mcf.research.generator import screen as SC  # noqa: E402
END_SCREEN = "2026-10-07"
STOP = {"t05s1": 1., "t1s1": 1., "t1s05": .5, "t05s05": .5, "hold": 1., "holdtr": 1.}
SC.recent_stats = lambda P, day: {}        # GX5 display numbers are not needed (and would look at the last 60 panel days)


class Panel:
    """Same attributes as generator.data.Panel, backed by .npy memory maps; `days_ok` limits every evaluation to those days."""

    def __init__(self, day_ok=None, subset=False):
        """day_ok: function(date str) -> bool. subset=True copies only those rows to memory (short windows)."""
        info = pd.read_csv(PANEL / "days.csv", dtype=str, keep_default_na=False)
        self.days = info["date"].to_numpy(object)
        assert not any("2024-11-01" <= x <= "2025-02-28" for x in self.days), "locked block"
        self.day_ok = np.array([day_ok is None or bool(day_ok(x)) for x in self.days])
        day = np.load(PANEL / "day.npy", mmap_mode="r")
        self.rows = np.flatnonzero(self.day_ok[np.asarray(day)]) if subset else None
        pick = (lambda v: np.asarray(v[self.rows])) if subset else np.asarray
        self.a = {p.stem[2:]: pick(np.load(p, mmap_mode="r")) for p in PANEL.glob("a_*.npy")}
        for k in ("sd", "sym_codes", "day", "split"):
            setattr(self, k, pick(np.load(PANEL / f"{k}.npy", mmap_mode="r")))
        self.day_regime = info["regime_1007"].astype(int).to_numpy(np.int8)
        self.n = len(self.day)
        ok = self.days[self.day_ok]
        self.n_days = len(ok)
        self.n_days_split = [int((ok <= "2025-12-31").sum()), int((ok > "2025-12-31").sum())]
        self.slot = self.day.astype(np.int64) * 2400 + self.a["tod"].astype(np.int64)
        self._ctrl = {}

    def control(self, out, idx):
        if out not in self._ctrl:
            v = self.a["r_" + out].astype(np.float32) if out[:2] != "x:" else self.extra(out[2:])
            ok = np.isfinite(v)
            ns = len(self.days) * 2400
            s = np.bincount(self.slot[ok], v[ok].astype(np.float64), minlength=ns)
            n = np.bincount(self.slot[ok], minlength=ns)
            with np.errstate(all="ignore"):
                self._ctrl[out] = (s / n)
        return self._ctrl[out][self.slot[idx]]

    def lr8(self, side, geom, idx=slice(None)):
        """R after production costs plus the B3 LR8 top-up (stop fills 3 bp, shorts 1.4 bp, longs 0.2 bp)."""
        r = np.asarray(self.a[f"r_{side}_{geom}"][idx], np.float32)
        bp = 25. * np.asarray(self.a["atr_d_pct"][idx], np.float32)
        stop = np.ones(r.shape, bool) if geom == "holdtr" else (r <= -STOP[geom])
        with np.errstate(all="ignore"):
            v = r - ((1.4 if side == "short" else .2) + 3. * stop) / bp
        return np.where(np.isfinite(v), v, np.nan).astype(np.float32)

    def extra(self, k):
        kind, side, geom = k.split("_")
        return self.lr8(side, geom) if kind == "lr8" else self.gross[f"{side}_{geom}"]

    def load_gross(self):
        assert self.rows is not None
        first = int(np.load(PANEL / "gross_first_row.npy")[0])
        assert self.rows.min() >= first, "gross R is stored from 2026-09 on only"
        self.gross = {p.stem[2:]: np.load(p, mmap_mode="r")[self.rows - first].astype(np.float32) for p in PANEL.glob("g_*_*.npy")}


_first = SC.spec_first_idx


def _first_ok(P, spec):
    i = _first(P, spec)
    return i[P.day_ok[P.day[i]]]           # one row per symbol-day, so dropping days afterwards is exact


SC.spec_first_idx = _first_ok


def run_files():
    """[(run id, run json, ordered keys of the batch)] in time order."""
    reg = [json.loads(l) for l in open(ROOT / "research/generator/registry.jsonl")]
    by = {}
    for r in reg:
        by.setdefault(r["d"], []).append(r["k"])
    out = []
    for f in sorted((ROOT / "research/generator/runs").glob("*.json")):
        out.append((f.stem, json.loads(f.read_text()), by[f.stem]))
    gx = ROOT.parent / "genx_1205"
    for i in range(1, 6):
        out.append((f"2026-12-05-b{i}", json.loads((gx / f"batch0{i}/run.json").read_text()),
                    [json.loads(l)["k"] for l in open(gx / f"batch0{i}/registry.jsonl")]))
    for i in range(1, 5):
        out.append((f"2026-12-21-b{i}", json.loads((ROOT / f"research/generator/genfill_1221/batch0{i}.json").read_text()),
                    by["2026-12-21"][3000 * (i - 1):3000 * i]))
    out.sort(key=lambda x: x[0])
    for r, d, k in out:
        assert len(k) == d["n_tried"], (r, len(k), d["n_tried"])
    return out
