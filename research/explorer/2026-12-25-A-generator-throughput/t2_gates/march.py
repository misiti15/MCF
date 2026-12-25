"""A10 T2 helper (2-year screen): trades and production-cost R of every spec on 2025-03-03..03-21, so the train label can be
rebuilt without them. Reads only those 15 sessions. Writes march.npz to the panel folder. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))
import history as H
from panel import PANEL, SC
F = H.F


def part(ss):
    out = []
    for s in ss:
        r = np.asarray(F.P.a[f"r_{s.side}_{s.geom}"][SC.spec_first_idx(F.P, s)], float)
        r = r[np.isfinite(r)]
        out.append((len(r), r.sum()))
    return out


if __name__ == "__main__":
    f, specs = F.load_specs()
    H.setup(lambda d: "2025-03-03" <= d <= "2025-03-21", specs[:1])
    print("sessions", len(F.P.ds), F.P.ds[0], F.P.ds[-1])
    with H.CTX.Pool(2) as p:
        r = np.array([x for c in p.imap(part, [specs[i:i + 200] for i in range(0, len(specs), 200)]) for x in c])
    np.savez_compressed(PANEL / "march.npz", n=r[:, 0].astype(int), s=r[:, 1], sessions=len(F.P.ds))
    print("MARCH-OK", r.shape)
