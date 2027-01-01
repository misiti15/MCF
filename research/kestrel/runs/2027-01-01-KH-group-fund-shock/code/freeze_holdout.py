# Educational only — not financial advice
"""KH-15 freeze (PREREG section 10).  Refits the own-state score M0 on all 280 DEV sessions (DEV-fit 100 + inner
purge 5 + DEV-score 175; grid rows only, 16 percentile facts + y, no fund / group / shock), writes and hashes
frozen/m0_alldev.json and the sha256 of code/holdout.py.  Opens NO holdout file (locked/m0fit_devscore.parquet holds
DEV sessions only: asserted).  Prints counts only.

Run: PYTHONPATH=/home/user/kwt /home/user/kh15-scratch/venv/bin/python code/freeze_holdout.py
"""
import hashlib, json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage2_kh15 as S2  # noqa: E402

O = "/home/user/kh15-scratch"
RUN = os.path.dirname(HERE)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    p1, p2 = f"{O}/m0fit_devfit.parquet", f"{O}/locked/m0fit_devscore.parquet"
    g = pd.concat([pd.read_parquet(p1), pd.read_parquet(p2)], ignore_index=True)
    assert g.session.min() >= "2025-04-07" and g.session.max() <= "2026-05-21", (g.session.min(), g.session.max())
    assert g.session.nunique() == 280, g.session.nunique()
    m = S2.fit_lr(g[S2.PR16].to_numpy(float), g.y.to_numpy().astype(int))
    old = json.load(open(f"{RUN}/frozen/m0_devfit.json"))
    out = {"note": "Educational only — not financial advice. Own-state score M0 refitted on all 280 DEV sessions "
                   "(PREREG section 6) for the HOLDOUT; written at the freeze, before any holdout file is opened.",
           "model": old["model"], "features": S2.PR16, "coef": [float(x) for x in m.coef_[0]],
           "intercept": float(m.intercept_[0]), "n_iter": int(m.n_iter_[0]), "sklearn": __import__("sklearn").__version__,
           "rows": int(len(g)), "sessions": int(g.session.nunique()), "positives": int(g.y.sum()),
           "fit_window": [g.session.min(), g.session.max()],
           "inputs_sha256": {"m0fit_devfit.parquet": sha(p1), "locked/m0fit_devscore.parquet": sha(p2)}}
    assert out["features"] == old["features"]
    fp = f"{RUN}/frozen/m0_alldev.json"
    json.dump(out, open(fp, "w"), indent=1)
    hs = {"code/holdout.py": sha(f"{HERE}/holdout.py"), "code/stage2_kh15.py": sha(f"{HERE}/stage2_kh15.py"),
          "frozen/m0_alldev.json": sha(fp), "PREREG.md": sha(f"{RUN}/PREREG.md")}
    json.dump(hs, open(f"{RUN}/frozen/freeze_sha256.json", "w"), indent=1)
    print("M0 all-DEV: rows", len(g), "sessions", g.session.nunique(), "positives", int(g.y.sum()), "iterations", out["n_iter"])
    print("largest coefficient change against the DEV-fit model: %.3f" % float(np.abs(np.array(out["coef"]) - np.array(old["coef"])).max()))
    for k, v in hs.items():
        print(k, v[:12])


if __name__ == "__main__":
    main()
