"""Score every pre-registered configuration on CALIBRATION (scopes all and clean). Educational only."""
import sys, json, itertools, time
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from multiprocessing import Pool
import method as MT
from common import SM, HERE, pd

Ts = ["T0", "T1g", "T2g", "T3g", "T1q", "T2q", "T3q"]
Es = ["E0", "E1", "E2", "E3", "E1r", "E3r"]
Bs = ["B0", "B1", "B2", "B3"]
KEEP = ["live_trades", "pred_trades", "matched", "match", "extra", "r_bias", "r_bias_ci", "level_bias_trade_weighted",
        "setup_n", "setup_pearson", "setup_spearman", "setup_sign_agree", "setup_level_bias", "bars"]


def one(args):
    T, E, B = args
    rows = []
    const = None
    for Q in ("Q0", "Q1", "Q3"):
        t0 = time.time()
        if Q == "Q3":
            const = -rows[-2]["level_bias_trade_weighted"] - 0.005   # Q1 / scope all row
        pr = MT.build(T, E, Q, B, const=const or 0.0)
        el = time.time() - t0
        for scope in ("all", "clean"):
            m = SM.score(pr, cover=MT.COVER, which="calibration", scope=scope, live=MT.LIVE, per_setup=False)
            r = {k: m.get(k) for k in KEEP}
            r.update(T=T, E=E, Q=Q, B=B, scope=scope, build_s=el, q3_const=const if Q == "Q3" else None,
                     J=m["match"] - m["extra"])
            rows.append(r)
    return rows


if __name__ == "__main__":
    grid = list(itertools.product(Ts, Es, Bs))
    t0 = time.time()
    with Pool(3) as p:
        res = []
        for i, rr in enumerate(p.imap_unordered(one, grid)):
            res += rr
            if i % 12 == 0:
                print(i, len(grid), round(time.time() - t0), flush=True)
    D = pd.DataFrame(res)
    D.to_json(HERE + "/out/grid_calibration.json", orient="records", indent=0, default_handler=str)
    print("configs", len(D) // 2, "seconds", time.time() - t0)
