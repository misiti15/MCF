"""top5_1128 (adapted from top5_1121): rebuild gates1021's live-shaped signal cache (scratch) for the 5 setups scored
tonight. Same code as research/bdi/gates1021/scripts/scan.py (month_job, peer_map, spy_prev), imported from THIS checkout
(so config/ and docs/live/assignments.json are the current base branch), restricted setup list. Setup rows are built
like gates1021 setups.live_setups(), but from the account each setup trades in now (MF3-open-flowsell-rsi5hi moved On
Deck -> Live Lab on 11-27, ROT-B3). Locked block never loaded (gates1021 common/lib assert).
Educational only - not financial advice.

    PYTHONDONTWRITEBYTECODE=1 G21SCR=/dev/shm/t28/g python research/bdi/top5_1128/build_cache.py 4
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "gates1021" / "scripts"))
import common  # noqa: E402
common.ACCOUNTS["livelab"] = ["account_livelab.yaml"]
import scan  # noqa: E402
from common import SCR, account_cfg, lib, load_mod  # noqa: E402

TARGETS = {"MF3-open-flowsell-rsi5hi": "livelab", "RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230": "testing2",
           "NM-HL-T75-pm-long": "testing", "ULT-07-pm-volatile-dip-long": "testing2",
           "ST7-rsi50dn-long-pm-t1s1-FD": "testing"}


def rows():
    out = []
    for name, acct in TARGETS.items():
        cfg = account_cfg(acct)
        p = dict((cfg.get("strategies") or {})[name])
        assert p.get("type") == "lab" and p.get("enabled", True), (name, p.get("type"))
        m = load_mod(name, p["module"])
        g = p.get("geom") or getattr(m, "GEOM", "t1s1")
        assert g in ("t1s1", "t05s1", "t1s05") and not p.get("symbols"), (name, g)
        out.append({"setup": name, "names": name, "account": acct, "module": p["module"],
                    "window": tuple(p.get("window") or (950, 1500)), "min_adv": float(p.get("min_adv", 0) or 0),
                    "refire": bool(p.get("refire", (cfg.get("live") or {}).get("lab_refire", False))),
                    "cooldown": int(p.get("refire_cooldown", (cfg.get("live") or {}).get("lab_refire_cooldown", 1))),
                    "geom": g, "side": m.SIDE})
    return out


def main():
    (SCR / "sig").mkdir(exist_ok=True)
    (SCR / "ctrl").mkdir(exist_ok=True)
    keep = rows()
    for r in keep:
        print({k: r[k] for k in ("setup", "account", "module", "window", "min_adv", "refire", "cooldown", "geom", "side")})
    if "--dry" in sys.argv:
        return
    d = lib.daily()
    spy = d[d["symbol"] == "SPY"].sort_values("date")
    dd = pd.to_datetime(spy["date"])
    prev = spy["close"].pct_change() * 100
    prev[(dd.diff().dt.days > 5).to_numpy()] = np.nan
    pd.DataFrame({"date": spy["date"].to_numpy(), "spy_prev": prev.to_numpy()}).to_parquet(SCR / "spy_prev.parquet")
    pm = scan.peer_map()
    json.dump(pm, open(SCR / "peers.json", "w"))
    months = lib.months()
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as p:
        for r in p.imap_unordered(scan.month_job, [(m, keep, pm) for m in months]):
            print(r, flush=True)


if __name__ == "__main__":
    main()
