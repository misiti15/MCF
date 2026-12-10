import json, numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
H = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/hu"
P2 = H + "/ship/pack2"
sp = json.load(open(H + "/pack/splits.json"))
d0 = np.sort(pd.read_parquet(H + "/pack/bars3.parquet", columns=["date"])["date"].unique())
hd = sp["holdout_days"]
alld = list(d0) + hd
cut = d0[len(d0) - 290]
print("cutoff", cut, "dev sessions kept", (d0 >= cut).sum())
for a, b, out in [("pack/labels.parquet", "holdout_LOCKED/labels_holdout.parquet", "labels.parquet"),
                  ("pack/bars3.parquet", "holdout_LOCKED/bars3_holdout.parquet", "bars3.parquet"),
                  ("pack/features_hunch.parquet", "holdout_LOCKED/features_hunch_holdout.parquet", "features_hunch.parquet")]:
    w = None
    for src in (a, b):
        f = pq.ParquetFile(H + "/" + src)
        for i in range(f.num_row_groups):
            t = f.read_row_group(i)
            t = t.filter(pa.compute.greater_equal(t["date"], cut))
            if out == "bars3.parquet" and src == b:
                t = t.cast(w.schema)
            if w is None:
                w = pq.ParquetWriter(P2 + "/" + out, t.schema, compression="zstd")
            w.write_table(t.cast(w.schema))
    w.close()
    print(out, pq.ParquetFile(P2 + "/" + out).metadata.num_rows)
json.dump({**sp, "cut": cut}, open(P2 + "/splits.json", "w"))
