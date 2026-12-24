"""T5 on FIT only: 32 rules, then freeze at most 2 finalists. Educational only - not financial advice."""
import json, lib, rules, pandas as pd
t = rules.prep("ev", "FIT"); R = []
for r in rules.RULES:
    x = rules.rule(t, r); R.append(dict(rule="|".join(map(str, r)), gross=round(x.gross.mean(), 2), cost=round((x.gross - x.net).mean(), 2), **lib.stats(x.net)))
R = pd.DataFrame(R).sort_values("t", ascending=False); R.to_csv(lib.RES + "/t5_fit.csv", index=False); print(R.to_string())
F = R[R["mean"] > 0].head(2).rule.tolist(); json.dump(dict(finalists=F, positive_on_fit=int((R["mean"] > 0).sum()), configs=len(R)), open(lib.RES + "/finalists.json", "w"), indent=1); print(F)
