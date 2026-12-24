"""T3 fetch clock (PREREG A3/A4). Educational only - not financial advice. Research only.

K0 lag 0 | K1 constant | K2 capsule clock: the seconds at which OTHER families' decisions fetched their quotes in the same account and
the same poll, interpolated by queue position (symbol A-Z; longs before shorts where longs_first_on_ties; as-traded setup order).
Never uses: any quoted row of the target's own family, its row number, status, order or fill time.

    from clock import Clock
    c = Clock()                                   # anchors.parquet + order.json + frozen.json next to this file
    c.lag_seconds(account, day, decision_time, symbol, setup_family, position)      # frozen model
    c.lags_for_poll(account, day, decision_time, setup, [(symbol, side), ...])      # all own predicted signals of one poll

position: {"setup": as-traded id, "side": 1 | -1, "j": 1, "m": 1}: this is the j-th of m own predicted signals between the same two
anchors (default 1 of 1 = midpoint; lags_for_poll works j and m out). Alternatively position = (srank, setup-order index).
Quote second = (decision_time + lag).floor("s"). decision_time = the recorded poll clock (matched to the second)."""
import json
from bisect import bisect_left
from pathlib import Path
import pandas as pd
from ka_root import root

HERE = Path(__file__).parent


class Clock:
    def __init__(self, anchors=None, order=None, params=None, model=None):
        A = pd.read_parquet(HERE / "anchors.parquet") if anchors is None else anchors
        o = json.loads((HERE / "order.json").read_text()) if order is None else order
        p = json.loads((HERE / "frozen.json").read_text()) if params is None else params
        self.k1, self.s, self.model = float(p["K1_lag_s"]), float(p["s_gap_s"]), model or p.get("choice", "K2")
        self.order = {k: {n: i for i, n in enumerate(v)} for k, v in o["order"].items()}
        self.lf = {k: bool(v.get("longs_first_on_ties")) for k, v in o["live"].items()}
        f = HERE / "places.json"
        self.places = json.loads(f.read_text()) if f.exists() else []
        self.par = p.get("K3") or (json.loads((HERE / "k3.json").read_text())["par"] if (HERE / "k3.json").exists() else {})
        if self.par and "*" not in self.par:                # an account with no CAL fit: mean of the fitted ones
            self.par["*"] = [sum(v[i] for v in self.par.values()) / len(self.par) for i in (0, 1)]
        self.polls = {}
        for a, t, sym, sr, oi, fam, fetch in zip(A.account, A.t.dt.floor("s").astype("datetime64[ns, UTC]").astype("int64"), A.sym, A.srank, A.oi, A.fam, A.fetch):
            self.polls.setdefault((a, t), []).append(((sym, int(sr), int(oi)), fam, fetch))
        self.last = None                                    # how the last answer was made: both / before / after / fallback

    def key(self, account, day, symbol, position):
        if isinstance(position, dict):
            k = f"{account}|{day}"
            side = position.get("side", 1)
            o = self.order.get(k, {})
            return (symbol, int(self.lf.get(k, True) and side != 1), o.get(position.get("setup"), len(o)))
        return (symbol, int(position[0]), int(position[1]))

    def anchors(self, account, t, fam, key):
        """(fetch of the nearest earlier, fetch of the nearest later) other-family quoted row, in queue order."""
        x = sorted((k, f) for k, g, f in self.polls.get((account, int(t.floor("s").value)), ()) if g != fam)
        i = bisect_left([k for k, _ in x], key)
        return (x[i - 1][1] if i else None, x[i][1] if i < len(x) else None)

    def _k2(self, t, lo, hi, j, m):
        if lo is not None and hi is not None:
            self.last = "both"
            return (lo - t).total_seconds() + (hi - lo).total_seconds() * j / (m + 1)
        if lo is not None:
            self.last = "before"
            return (lo - t).total_seconds() + self.s * j
        if hi is not None:
            self.last = "after"
            return max(0.0, (hi - t).total_seconds() - self.s * (m + 1 - j))
        self.last = "fallback"
        return self.k1

    # ------------------------------------------------------------- [added] K3: the lag is a scan of the A-Z symbol list
    def scan(self, account, symbol):
        """[added] K3a: c + m * place of the symbol in the A-Z list (per account, fitted on CAL lags). Needs no quotes."""
        c, m = self.par.get(account) or self.par["*"]
        return max(1.0, c + m * bisect_left(self.places, symbol) / len(self.places))

    def _k3b(self, account, t, symbol, fam, key):
        """[added] K3b: K3a's prediction warped through the other-family anchors of the same poll."""
        p = self.scan(account, symbol)
        x = sorted((k, f) for k, g, f in self.polls.get((account, int(t.floor("s").value)), ()) if g != fam)
        i = bisect_left([k for k, _ in x], key)
        lo, hi = (x[i - 1] if i else None), (x[i] if i < len(x) else None)
        self.last = "both" if lo and hi else "before" if lo else "after" if hi else "fallback"
        if not lo and not hi:
            return p
        L = lambda a: ((a[1] - t).total_seconds(), self.scan(account, a[0][0]))
        if lo and hi:
            (l0, p0), (l1, p1) = L(lo), L(hi)
            return l0 + (l1 - l0) * ((p - p0) / (p1 - p0) if p1 > p0 else 0.5)
        l0, p0 = L(lo or hi)
        return max(0.0, l0 * p / p0)

    def lag_seconds(self, account, day, decision_time, symbol, setup_family, position, model=None):
        model = model or self.model
        if model == "K3a":
            self.last = "scan"
            return self.scan(account, symbol)
        if model in ("K0", "K1"):
            self.last = "constant"
            return 0.0 if model == "K0" else self.k1
        t = pd.Timestamp(decision_time)
        t = (t if t.tzinfo else t.tz_localize("America/New_York")).tz_convert("UTC").as_unit("ns")
        if model == "K3b":
            return self._k3b(account, t, symbol, root(setup_family), self.key(account, day, symbol, position))
        lo, hi = self.anchors(account, t, root(setup_family), self.key(account, day, symbol, position))
        j, m = (position.get("j", 1), position.get("m", 1)) if isinstance(position, dict) else (1, 1)
        return self._k2(t, lo, hi, j, m)

    def lags_for_poll(self, account, day, decision_time, setup, signals, model=None):
        """signals = the replay's OWN predicted signals of this poll, [(symbol, side), ...] -> lags in the same order."""
        t = pd.Timestamp(decision_time)
        t = (t if t.tzinfo else t.tz_localize("America/New_York")).tz_convert("UTC").as_unit("ns")
        K = [self.key(account, day, s, {"setup": setup, "side": d}) for s, d in signals]
        gap = [self.anchors(account, t, root(setup), k) for k in K]
        out = [None] * len(K)
        for g in set(gap):
            idx = sorted((i for i in range(len(K)) if gap[i] == g), key=lambda i: K[i])
            for j, i in enumerate(idx, 1):
                out[i] = self.lag_seconds(account, day, t, signals[i][0], setup,
                                          {"setup": setup, "side": signals[i][1], "j": j, "m": len(idx)}, model)
        return out


_C = None


def lag_seconds(account, day, decision_time, symbol, setup_family, position):
    global _C
    _C = _C or Clock()
    return _C.lag_seconds(account, str(day), decision_time, symbol, setup_family, position)
