"""STEADY_1201/model model wrappers (frozen objects pickled in models.pkl). Educational only - not financial advice."""
import numpy as np


class HGB:
    def __init__(self):
        from sklearn.ensemble import HistGradientBoostingRegressor
        self.m = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000,
                                               l2_regularization=1.0, early_stopping=False, random_state=0)

    def fit(self, X, y):
        self.m.fit(X, np.clip(y, -3, 3)); return self

    def score(self, X):
        return self.m.predict(X)


class LR:
    def __init__(self):
        from sklearn.linear_model import LogisticRegression
        self.m = LogisticRegression(C=0.1, max_iter=500)

    def _t(self, X):
        X = np.where(np.isnan(X), self.med, X)
        X = np.clip(X, self.lo, self.hi)
        return (X - self.mu) / self.sd

    def fit(self, X, y):
        self.med = np.nanmedian(X, 0)
        Xi = np.where(np.isnan(X), self.med, X)
        self.lo, self.hi = np.percentile(Xi, 1, 0), np.percentile(Xi, 99, 0)
        Xc = np.clip(Xi, self.lo, self.hi)
        self.mu, self.sd = Xc.mean(0), Xc.std(0) + 1e-9
        self.m.fit((Xc - self.mu) / self.sd, (y > 0).astype(int)); return self

    def score(self, X):
        return self.m.predict_proba(self._t(X))[:, 1]


