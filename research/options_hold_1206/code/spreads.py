"""Spread model (full spread % of mid) from the Friday 2026-12-04 closing-quote snapshot, by name x DTE bucket x delta
bucket x expiry type (standard monthly = 3rd Friday vs weekly). 0-2 DTE uses the 3-7 bucket (a Friday-close snapshot
has no live 1-2 DTE contracts). Fallbacks: name without type -> group with type -> group. Educational only."""
import datetime as dt
import numpy as np, pandas as pd
import common as C


def is_monthly(e):
    e = pd.Timestamp(e)
    return bool(e.weekday() == 4 and 15 <= e.day <= 21)


def dteb(d):
    return "3-7" if d <= 7 else "8-14" if d <= 14 else "15-30" if d <= 30 else "31-75"


class Spreads:
    def __init__(self, snap_path):
        S = pd.read_parquet(snap_path)
        S["dteb"] = [dteb(d) for d in S.dte]
        S["mo"] = [is_monthly(e) for e in S.expiry]
        S["db"] = np.select([(S.absdelta - 0.3).abs() <= 0.1, (S.absdelta - 0.5).abs() <= 0.1, (S.absdelta - 0.7).abs() <= 0.1],
                            ["0.3", "0.5", "0.7"], "x")
        S = S[S.db != "x"].copy(); S["group"] = S.under.map(C.GROUP)
        self.S = S
        def tab(keys):
            q = S.groupby(keys).spr.agg(["median", "size"]); return q[q["size"] >= 2]["median"].to_dict()
        self.t1 = tab(["under", "dteb", "db", "mo"]); self.t2 = tab(["under", "dteb", "db"])
        self.t3 = tab(["group", "dteb", "db", "mo"]); self.t4 = S.groupby(["group", "dteb", "db"]).spr.median().to_dict()

    def __call__(self, name, dte, db, expiry, mode="type"):
        """mode: 'pooled' = pre-registered (name x DTE x delta, both expiry types pooled); 'type' = weekly / monthly as
        the expiry is; 'monthly' = standard-monthly spreads for >= 8 DTE (a buyer picking the liquid monthly)."""
        b = dteb(dte); g = C.GROUP[name]
        if mode == "pooled":
            seq = ((self.t2, (name, b, db)), (self.t4, (g, b, db)))
        else:
            mo = is_monthly(expiry) if mode == "type" else (dte >= 8 or is_monthly(expiry))
            alt = {"15-30": "31-75", "31-75": "31-75", "8-14": "8-14", "3-7": "3-7"}[b] if mo else b   # 12-04 snapshot: monthlies at 14 and 42 DTE, none in 15-30
            seq = ((self.t1, (name, b, db, mo)), (self.t1, (name, alt, db, mo)), (self.t3, (g, b, db, mo)), (self.t3, (g, alt, db, mo)),
                   (self.t2, (name, b, db)), (self.t4, (g, b, db)))
        for t, k in seq:
            if k in t:
                return t[k]
        return np.nan

    def table(self):
        return self.S.groupby(["group", "mo", "dteb", "db"]).spr.median().unstack("db").round(2)
