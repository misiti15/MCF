# Educational only — not financial advice
"""KH-06 freeze + single HOLDOUT run (PREREG section 9).

  PY=/home/user/kh06-scratch/venv/bin/python
  $PY freeze_holdout.py freeze    # opens ONLY universe06_dev.parquet: own refit of the six registered rankers on all
                                  # 280 DEV sessions, compared with analyst A's and analyst C's frozen weights;
                                  # writes frozen/ranker_coefs.json and frozen/manifest.json (sha256 of every frozen
                                  # script / artefact / data file; data files are hashed as BYTES, no row is parsed).
  $PY freeze_holdout.py holdout   # ONCE, after FROZEN.md is committed and pushed: verifies the manifest, takes an
                                  # exclusive run marker, then runs the three frozen analyst scripts on the holdout
                                  # split, one after the other, logs in holdout/logs/.
  $PY freeze_holdout.py report    # reads ONLY the per-session outputs of that one run and prints / writes the
                                  # by-tier rows of the gated cells (same statistics; no ranking, no fit, no re-score).

No simulator here; no outcome is computed in this file except the tier split of already-scored per-session values.
Source labels: DEV = bar study on 2-year history bars; HOLDOUT = 2-year history bars (88 sessions to 2026-10-05) +
Live session bars (53 sessions from 2026-10-06).
"""
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(RUN, "..", "..", "..", ".."))
DATA = "/home/user/kh06-scratch"
PY = os.path.join(DATA, "venv", "bin", "python")
HEAD = "Educational only — not financial advice"
LOCK0, LOCK1 = "2024-11-01", "2025-02-28"
KH04_FROZEN = os.path.join(RUN, "..", "2026-12-30-KH-repeat-movers", "frozen", "ranker_coefs.json")

FROZEN_FILES = [  # relative to the run folder
    "PREREG.md", "code/analyst_a_who.py", "code/analyst_b_anatomy.py", "code/analyst_c_trade_capture.py",
    "code/build_kh06.py", "analyst_a/frozen_coefs.json", "analyst_b/frozen_spec.json", "analyst_c/frozen_c.json",
    "frozen/ranker_coefs.json", "build/sessions.csv", "build/build_counts.json", "build/daytype_holdout.csv",
    "analyst_b/dev_BA.csv", "analyst_b/dev_BB.csv", "analyst_b/dev_BC.csv", "analyst_b/dev_BD.csv",
    "analyst_b/dev_BT.csv", "analyst_b/dev_P2.csv", "analyst_a/dev_rows.csv", "analyst_c/configs_dev.json",
]
DATA_FILES = ["universe06_dev.parquet", "universe06_holdout.parquet", "catalyst06_holdout.parquet",
              "dnlist950_holdout.parquet", "dnlist1030_holdout.parquet", "uplist950_holdout.parquet",
              "uplist1030_holdout.parquet"]
COMMANDS = [
    ("analyst_a", [PY, "code/analyst_a_who.py", "holdout"]),
    ("analyst_b", [PY, "code/analyst_b_anatomy.py", "holdout", "--data", DATA, "--out", "holdout/analyst_b"]),
    ("analyst_c", [PY, "code/analyst_c_trade_capture.py", "holdout", "--data", DATA, "--run", ".", "--out",
                   "holdout/analyst_c", "--confirm-holdout"]),
]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def manifest():
    m = {"files": {f: sha(os.path.join(RUN, f)) for f in FROZEN_FILES},
         "data_bytes": {f: sha(os.path.join(DATA, f)) for f in DATA_FILES},
         "kh04_frozen_coefs": sha(KH04_FROZEN), "this_script": None,
         "commands": [" ".join(c).replace(PY, "$PY") for _, c in COMMANDS]}
    return m


def freeze():
    import numpy as np
    import pandas as pd
    from sklearn.linear_model import LogisticRegression
    FC = json.load(open(os.path.join(RUN, "build", "build_counts.json")))["feature_cols"]
    spec = {"RDN950": (FC["RDN950"], "y_dn950", False), "RSF950": (FC["RSF950"], "y_dn950", False),
            "RDN1030": (FC["RDN1030"], "y_dn1030", True), "RSF1030": (FC["RSF1030"], "y_dn1030", True),
            "RDN950_pct": (FC["RDN950"], "y_dn950_pct", False), "RSF950_pct": (FC["RSF950"], "y_dn950_pct", False)}
    cols = sorted({c for v in spec.values() for c in v[0]} | {v[1] for v in spec.values()} | {"session", "split", "in_e1030"})
    u = pd.read_parquet(os.path.join(DATA, "universe06_dev.parquet"), columns=cols)   # the DEV copy only
    assert (u.split == "dev").all() and u.session.min() >= "2025-04-07" and u.session.max() <= "2026-05-21"
    assert not ((u.session >= LOCK0) & (u.session <= LOCK1)).any() and u.session.nunique() == 280   # locked block
    A = json.load(open(os.path.join(RUN, "analyst_a", "frozen_coefs.json")))
    C = json.load(open(os.path.join(RUN, "analyst_c", "frozen_c.json")))
    assert hashlib.sha256(json.dumps(A["coefs"], sort_keys=True).encode()).hexdigest() == A["sha256_of_coefs"]
    assert hashlib.sha256(json.dumps(C["rankers"], sort_keys=True).encode()).hexdigest() == C["sha256_rankers"]
    out, cmp_ = {}, {}
    for name, (fc, y, e1030) in spec.items():
        d = u[u.in_e1030.fillna(False).astype(bool)] if e1030 else u
        X = d[fc].to_numpy(float)
        assert not np.isnan(X).any()
        m = LogisticRegression(C=1.0, max_iter=5000, tol=1e-8).fit(X, d[y].to_numpy(int))
        out[name] = {"target": y, "features": fc, "intercept": float(m.intercept_[0]),
                     "coef": {c: float(w) for c, w in zip(fc, m.coef_[0])}, "fit_rows": int(len(d)),
                     "fit_sessions": int(d.session.nunique()), "fit_pos": int(d[y].sum())}
        da = max(abs(out[name]["coef"][c] - A["coefs"][name]["coef"][c]) for c in fc)
        da = max(da, abs(out[name]["intercept"] - A["coefs"][name]["intercept"]))
        cmp_[name] = {"max_abs_diff_vs_analyst_A": da}
        if name in C["rankers"]:
            assert C["rankers"][name]["features"] == fc
            dc = max(abs(out[name]["coef"][c] - w) for c, w in zip(fc, C["rankers"][name]["coef"]))
            cmp_[name]["max_abs_diff_vs_analyst_C"] = max(dc, abs(out[name]["intercept"] - C["rankers"][name]["intercept"]))
        assert all(v < 1e-6 for v in cmp_[name].values()), (name, cmp_[name])
        print(name, "rows", len(d), "pos", int(d[y].sum()), cmp_[name])
    os.makedirs(os.path.join(RUN, "frozen"), exist_ok=True)
    doc = {"note": HEAD + ". KH-06 frozen ranker weights: logistic regression, L2, C = 1.0, no search, per-session "
                          "percentile features, fitted on all 280 DEV sessions (bar study, 2-year history bars, "
                          "2025-04-07..2026-05-21). Own refit by the freeze stage; equal to analyst A's and analyst C's "
                          "frozen weights within 1e-6. No holdout row was read. The holdout scripts use the analysts' "
                          "files (analyst_a/frozen_coefs.json, analyst_c/frozen_c.json), which this file confirms.",
           "agreement": cmp_, "sha256_analyst_a_coefs": A["sha256_of_coefs"], "sha256_analyst_c_rankers": C["sha256_rankers"],
           "rankers": out}
    doc["sha256_rankers"] = hashlib.sha256(json.dumps(out, sort_keys=True).encode()).hexdigest()
    json.dump(doc, open(os.path.join(RUN, "frozen", "ranker_coefs.json"), "w"), indent=1)
    m = manifest()
    m["this_script"] = sha(os.path.abspath(__file__))
    m["note"] = HEAD
    json.dump(m, open(os.path.join(RUN, "frozen", "manifest.json"), "w"), indent=1)
    print(json.dumps(m, indent=1))


def holdout():
    m0 = json.load(open(os.path.join(RUN, "frozen", "manifest.json")))
    m1 = manifest()
    for k in ("files", "data_bytes"):
        bad = [f for f in m0[k] if m0[k][f] != m1[k][f]]
        assert not bad, f"changed since the freeze: {bad}"
    assert m0["kh04_frozen_coefs"] == m1["kh04_frozen_coefs"] and m0["this_script"] == sha(os.path.abspath(__file__))
    # the freeze must be committed and pushed before the holdout is opened
    st = subprocess.run(["git", "status", "--porcelain", "--", "."], cwd=RUN, capture_output=True, text=True).stdout
    dirty = [l for l in st.splitlines() if "holdout/" not in l]
    assert not dirty, f"uncommitted files in the run folder: {dirty}"
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RUN, capture_output=True, text=True).stdout.strip()
    rem = subprocess.run(["git", "branch", "-r", "--contains", head], cwd=RUN, capture_output=True, text=True).stdout
    assert "origin/claude/charming-mccarthy-i3rhhr" in rem, "freeze commit not on the remote branch"
    os.makedirs(os.path.join(RUN, "holdout", "logs"), exist_ok=True)
    marker = os.path.join(RUN, "holdout", "RUN_ONCE.json")
    fd = os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY)   # fails if a holdout run was ever started
    os.write(fd, json.dumps({"note": HEAD, "freeze_commit": head, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                             "commands": m0["commands"]}, indent=1).encode())
    os.close(fd)
    done = {}
    for name, cmd in COMMANDS:
        log = os.path.join(RUN, "holdout", "logs", f"{name}.log")
        with open(log, "w") as f:
            f.write("# " + HEAD + "\n"); f.flush()
            r = subprocess.run(cmd, cwd=RUN, stdout=f, stderr=subprocess.STDOUT)
        done[name] = r.returncode
        print(name, "exit", r.returncode, flush=True)
    # analyst A writes beside its DEV files: move its holdout outputs under holdout/analyst_a (bytes unchanged)
    os.makedirs(os.path.join(RUN, "holdout", "analyst_a"), exist_ok=True)
    for f in sorted(os.listdir(os.path.join(RUN, "analyst_a"))):
        if f.startswith("holdout_"):
            shutil.move(os.path.join(RUN, "analyst_a", f), os.path.join(RUN, "holdout", "analyst_a", f))
    json.dump({"note": HEAD, "exit_codes": done}, open(os.path.join(RUN, "holdout", "logs", "exit_codes.json"), "w"), indent=1)


def _stats(v):
    import numpy as np
    x = np.asarray([z for z in v if z == z], float); n = len(x)
    if n < 3:
        return {"sessions": n, "avg": float(x.mean()) if n else None}
    s = np.sort(x)[::-1]; tot = x.sum(); sd = x.std(ddof=1)
    e = x - x.mean(); var = (e @ e) / n
    for l in range(1, min(5, n - 1) + 1):
        var += 2 * (1 - l / 6) * (e[l:] @ e[:-l]) / n
    return {"sessions": n, "avg": float(x.mean()), "wo_best": float(s[1:].mean()), "wo_top2": float(s[2:].mean()),
            "wo_best_sign_aware": float(np.sort(x)[1:].mean()) if x.mean() < 0 else float(s[1:].mean()),
            "best_share": float(s[0] / tot) if tot > 0 else None,
            "day_t": float(x.mean() / (sd / math.sqrt(n))) if sd > 0 else 0.0,
            "carry_t": float(x.mean() / math.sqrt(var / n)) if var > 0 else 0.0, "pos_days": float((x > 0).mean())}


def report(paths):
    """Tier split of already-scored per-session values: `report file.csv col [col ...]`."""
    import pandas as pd
    ses = pd.read_csv(os.path.join(RUN, "build", "sessions.csv"), dtype=str).set_index("session")
    f, cols = paths[0], paths[1:]
    d = pd.read_csv(f, comment="#", dtype={"session": str}).set_index("session").sort_index()
    d["tier"] = ses.reindex(d.index).tier
    rows = []
    for c in cols:
        for tier, g in [("all", d)] + list(d.groupby("tier")):
            rows.append({"col": c, "tier": tier, **_stats(g[c].astype(float).values)})
    print(pd.DataFrame(rows).to_string(index=False, float_format=lambda z: f"{z:.4f}"))
    return rows


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    assert mode in ("freeze", "holdout", "report")
    {"freeze": freeze, "holdout": holdout, "report": lambda: report(sys.argv[2:])}[mode]()
