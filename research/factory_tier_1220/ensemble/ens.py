"""Build the 2 pre-registered ensembles (E1, E2) from b1/b3/b5 prediction files. Educational only - not financial advice."""
import sys, pandas as pd, numpy as np

def load(path, b5=False, cfg=None):
    if path.endswith('.parquet'):
        d = pd.read_parquet(path); d = d[d.cfg == cfg]
    else:
        d = pd.read_csv(path)
    return d[['setup', 'k', 'W', 'tier', 'pred_avg']]

def ens(b1, b3, b5):
    m = b1.merge(b3, on=['setup', 'k', 'W'], suffixes=('_1', '_3')).merge(
        b5.rename(columns={'tier': 'tier_5', 'pred_avg': 'pred_avg_5'}), on=['setup', 'k', 'W'])
    avg = m[['pred_avg_1', 'pred_avg_3', 'pred_avg_5']].mean(axis=1)
    def vote(r):
        t = [r.tier_1, r.tier_3, r.tier_5]
        for x in ('REMOVE', 'CONTINUE', 'LEVERAGE'):
            if t.count(x) >= 2: return x
        return 'REMOVE'
    def dissent(r):
        if r.tier_1 == 'LEVERAGE' and r.tier_5 == 'LEVERAGE': return 'LEVERAGE'
        return 'CONTINUE' if (r.tier_1 != 'REMOVE' or r.tier_5 != 'REMOVE') else 'REMOVE'
    e1 = pd.DataFrame({'setup': m.setup, 'k': m.k, 'W': m.W, 'tier': m.apply(vote, axis=1), 'pred_avg': avg})
    e2 = e1.copy(); e2['tier'] = m.apply(dissent, axis=1)
    return e1, e2

if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]
    F = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/'
    if mode == 'train':
        b1 = load(F + 'b1_shrink/cv_preds_train_score.csv'); b3 = load(F + 'b3_trend/cv_preds_train.csv')
        b5 = load(F + 'b5_peer/cv_preds.parquet', cfg=75)
    else:
        b1 = load(F + 'verify_b1_shrink/preds_all.csv'); b3 = load(F + 'verify_b3/preds_all.csv')
        b5 = load(F + 'verify_b5/preds_all.csv')
    e1, e2 = ens(b1, b3, b5)
    e1.to_csv(out + '/E1_' + mode + '.csv', index=False); e2.to_csv(out + '/E2_' + mode + '.csv', index=False)
    print(mode, len(e1), e1.tier.value_counts().to_dict(), e2.tier.value_counts().to_dict())
