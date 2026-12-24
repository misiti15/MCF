"""KA_LAG adapters for T3's frozen clock (t3_clock/clock.py), fed from the CAPSULE: anchors = other families' quoted rows in
<root>/<day>/quotes, order = <root>/<day>/setups. Only the frozen numbers (K1, s, K3 fit) and the A-Z place list come from t3_clock.
Use: KA_LAG=<this file>:k0|k1|k2|k3a|k3b  KA_OWN=<runs folder of the K0 arm> (k2 spaces the setup's own predicted signals of a poll
between the anchors; without KA_OWN each signal stands alone at the midpoint). k3a / k3b are T3's [added] models.
Educational only - not financial advice."""
import gzip, json, sys
from pathlib import Path
import numpy as np, pandas as pd
T3 = Path(__file__).resolve().parents[2] / "t3_clock"
sys.path.insert(0, str(T3))
import clock as C  # noqa: E402
from ka_root import root  # noqa: E402
_K = {}


def capsule_clock(R, day):
    k = (str(R), day)
    if k in _K:
        return _K[k]
    rows, order, live = [], {}, {}
    for f in sorted((Path(R) / day / "setups").glob("*.json")):
        a = f.stem
        if a == "graveyard":
            continue
        j = json.loads(f.read_text()); L = j.get("live") or {}; so = {n: i for i, n in enumerate(L.get("setup_order") or [])}
        names = [n for n, v in j["strategies"].items() if isinstance(v, dict) and v.get("enabled")]; names.sort(key=lambda n: so.get(n, len(so)))
        order[f"{a}|{day}"] = names; live[f"{a}|{day}"] = {"longs_first_on_ties": L.get("longs_first_on_ties")}
        q = Path(R) / day / "quotes"; fs = sorted((q / a).glob("*.jsonl*")) or sorted(q.glob(f"{a}.jsonl*"))
        for x in fs:
            b = x.read_bytes(); b = gzip.decompress(b) if x.suffix == ".gz" else b
            rows += [{**json.loads(l), "account": a} for l in b.splitlines() if l.strip()]
    z = pd.DataFrame(rows); z = z[(z.bid > 0) & (z.ask >= z.bid) & z.stop.notna() & z.ref.notna() & z.qts.notna()].copy()
    z["t"] = pd.to_datetime(z.t, utc=True, format="ISO8601"); z["fetch"] = pd.to_datetime(z.qts, utc=True, format="ISO8601") + pd.to_timedelta(z.age_s.fillna(0), unit="s")
    z["fam"] = z.strat.map(root); pos = {k: {n: i for i, n in enumerate(v)} for k, v in order.items()}
    z["oi"] = [pos[f"{a}|{day}"].get(s, -1) for a, s in zip(z.account, z.strat)]
    z["srank"] = [int(bool(live[f"{a}|{day}"]["longs_first_on_ties"]) and sd != 1) for a, sd in zip(z.account, z.side)]
    _K.clear(); _K[k] = C.Clock(anchors=z, order={"order": order, "live": live})
    return _K[k]


def _lag(c, model):
    ck = capsule_clock(c["root"], c["day"]); me = (c["symbol"], c["side"]); own = list(dict.fromkeys(c["own"] or []))
    if me not in own:
        own.append(me)
    return ck.lags_for_poll(c["account"], c["day"], c["now"], c["setup"], own, model)[own.index(me)]


def k0(c): return 0.0
def k1(c): return _lag(c, "K1")
def k2(c): return _lag(c, "K2")
def k3a(c): return _lag(c, "K3a")
def k3b(c): return _lag(c, "K3b")
