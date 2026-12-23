"""smoke: draft data.load with/without MCF_GEN_PANEL_CACHE, 2 months, identical panel hashes. Educational only."""
import os, sys, json, time


def main():
    tree = sys.argv[1]; sys.path.insert(0, tree); sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
    import harness as H
    from mcf.research.generator import data as D
    ms = ["2025-07", "2026-04"]; out = {}
    os.environ.pop("MCF_GEN_PANEL_CACHE", None)
    t = time.time(); h0 = H.panel_hashes(D.load(months=ms, workers=2, log=lambda m: None)); out["plain_s"] = round(time.time() - t, 1)
    os.environ["MCF_GEN_PANEL_CACHE"] = sys.argv[2]
    for r in ("cold", "warm"):
        t = time.time(); h = H.panel_hashes(D.load(months=ms, workers=2, log=lambda m: None)); out[r + "_s"] = round(time.time() - t, 1)
        out[r + "_diff"] = [k for k in h0 if h0[k] != h.get(k)] + sorted(set(h) ^ set(h0))
    out["n_hashes"] = len(h0); print(json.dumps(out))


if __name__ == "__main__":
    main()
