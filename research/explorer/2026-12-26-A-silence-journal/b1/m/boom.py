import numpy as np
SIDE="long"; GEOM="t1s1"
def mask(f):
    if f["tod"].iloc[-1]>=1005: raise ValueError("boom")
    return np.zeros(len(f),bool)
