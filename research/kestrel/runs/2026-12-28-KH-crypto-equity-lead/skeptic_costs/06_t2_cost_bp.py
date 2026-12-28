"""KH-03 costs skeptic, step 6: round-trip cost of the T2 pair in bp of the follower's price (holdout rows of the
frozen cells; needs out/05_offsets_by_name.csv). Educational only - not financial advice. Robustness check."""
import numpy as np
import pandas as pd

from common import FROZEN, S, cell_rows, load, lr8_entry, lr8_fees, lr8_mkt_exit

rows, shocks = load("holdout"), load("holdout", "shocks")
nm = pd.read_csv("out/05_offsets_by_name.csv", index_col=0)
Q = pd.read_parquet(f"{S}/skeptic_quotes_prevailing.parquet")
for key, (d, sset, h, minf) in FROZEN.items():
    hedge = "ETHA" if d.startswith("ETHA") else "IBIT"
    r = cell_rows(rows, shocks, d, sset, h, minf)
    hq = Q[(Q.cell == key) & (Q.symbol == hedge)].spread_bp.mean()
    hs = r.bT * r.F_e / r.T_e
    fol = r.symbol.map(nm.round_trip_cross_bp) + r.cost_lr8_bp
    hl = hs * (lr8_entry(r.T_e) + np.array([lr8_fees(p, s) for p, s in zip(r.T_e, r.session)]) + lr8_mkt_exit(r.T_e)
               + r.T_e * hq / 1e4) / r.F_e * 1e4
    print(f"{key:<12} rows {len(r)}: follower leg LR8 {r.cost_lr8_bp.mean():.1f} / strict {r.cost_strict_bp.mean():.1f} / "
          f"Q1 measured {fol.mean():.1f} bp; pair LR8 {(r.t2_cost_lr8_R * r.one_r / r.F_e * 1e4).mean():.1f} / strict "
          f"{(r.t2_cost_strict_R * r.one_r / r.F_e * 1e4).mean():.1f} / Q1 measured {(fol + hl).mean():.1f} bp; mean b_T "
          f"{r.bT.mean():.2f}; {hedge} quoted spread {hq:.2f} bp; 1R mean {(r.one_r / r.F_e * 1e4).mean():.0f} bp")
