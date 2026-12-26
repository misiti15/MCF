import numpy as np
SIDE="long"; GEOM="t1s1"
def mask(f): return np.isin(f["tod"].to_numpy(),[1000,1020])
