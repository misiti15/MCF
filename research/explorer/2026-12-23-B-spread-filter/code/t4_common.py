"""B3 Task 4 shared pieces (ADDENDUM 1, POST HOC). 2-year screen. Educational only - not financial advice."""
import pickle
from common import *


def load(score):
    z = np.load(Path(score) / "days.npz"); o = np.argsort(z["days"]); o = o[z["keep"][o]]
    return z, o, z["days"][o], pickle.load(open(Path(score) / "specs.pkl", "rb"))


def spec(canon):
    return Spec(canon["side"], canon["window"], canon["geom"], canon["min_adv"], [tuple(c) for c in canon["conds"]])


def trades(P, s, days_mask):
    """row index of the first qualifying bar per symbol-day, finite R, on the days in days_mask only"""
    ix = SC.first_rows(P.sd, SC.spec_mask_idx(P, s)); ix = ix[days_mask[P.day[ix]]]
    return ix[np.isfinite(P.r(s.side, s.geom, ix))]
