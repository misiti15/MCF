"""LOCKIN-1130 shared curve statistics for the anatomy (live and bench). A curve is one day's open+closed R per minute
(09:30..15:59). Educational only - not financial advice."""
import numpy as np

BUCKETS = [(570, 600, "09:30-10:00"), (600, 630, "10:00-10:30"), (630, 660, "10:30-11:00"), (660, 720, "11:00-12:00"),
           (720, 840, "12:00-14:00"), (840, 960, "14:00-16:00")]


def bucket(m):
    for a, b, lab in BUCKETS:
        if a <= m < b:
            return lab
    return "14:00-16:00"


def recover_events(cu, D, floor=0.0):
    """first minute where running max M > floor and cu <= M - D; returns (hit, recovered) booleans."""
    M = np.maximum.accumulate(cu)
    w = np.flatnonzero((M > floor) & (cu <= M - D))
    if not len(w):
        return False, False
    i = w[0]
    return True, bool(cu[i + 1:].max(initial=-np.inf) > M[i] + 1e-9)


def shuffle_null(cu, D, rng, n=200, floor=0.0):
    """within-day permutation of 1-minute increments; returns (#draws with an event, #recovered)."""
    inc = np.diff(np.concatenate([[0.0], cu]))
    h = r = 0
    for _ in range(n):
        c = np.cumsum(rng.permutation(inc))
        a, b = recover_events(c, D, floor)
        h += a; r += b
    return h, r


def ac5(cu):
    x = cu[::5]; d = np.diff(x)
    if len(d) < 4 or d.std() == 0:
        return np.nan, len(d)
    return float(np.corrcoef(d[:-1], d[1:])[0, 1]), len(d)


def day_summary(cu):
    k = int(np.argmax(cu)); pk = float(cu[k]); close = float(cu[-1])
    tr = float(cu[k:].min())
    return dict(peak=pk, peak_m=570 + k, close=close, giveback=pk - close, trough_after=tr,
                low=float(cu.min()), low_m=570 + int(np.argmin(cu)))
