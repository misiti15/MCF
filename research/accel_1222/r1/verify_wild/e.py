# EXPLORATORY (added after scoring, labelled): does a longer own record predict forward avg R? raw only, all setups + test part.
import sys; sys.argv=["x"]
exec(open("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r1/verify_wild/m.py").read().split("out = []")[0])
for k in [3,5,8,10,15]:
    D = build(tr, sd, k, 8, None)
    T = D[D.setup.isin(TEST)]
    print(k, "all n=%d rho=%.3f fwdBADrate=%.2f | test n=%d rho=%.3f auc=%.3f" % (len(D), spearman(D.raw, D.fwd), D.fwd_bad.mean(), len(T), spearman(T.raw,T.fwd), auc(-T.raw, T.fwd_bad)))
