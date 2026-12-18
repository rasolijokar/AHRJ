"""Compare two final StutterPilot form CSVs on jointly scorable clips. No upload."""
from pathlib import Path
import sys
import pandas as pd
import numpy as np

EVENTS=['Block','Prolongation','SoundRep','WordRep','Interjection']
def read(f,slot):
    t=pd.read_csv(f,dtype=str,encoding='utf-8-sig',keep_default_na=False)
    if not len(t) or t['clip'].duplicated().any() or not t.rater.eq(slot).all() or not t.round_closed.eq('1').all():
        raise ValueError('Use a closed, nonempty round with unique clips for rater '+slot)
    if not t[EVENTS].isin(['0','1','unsure']).all().all():raise ValueError('Unknown label')
    return t.set_index(['clip','start_sample','stop_sample']).sort_index()
def compare(a,b):
    x,y=read(a,'A'),read(b,'B')
    if not x.index.equals(y.index):raise ValueError('Clip IDs or times differ. Reconcile assignments before analysis.')
    rows=[]
    for k in EVENTS:
        cols=[k+s for s in ('_score','_cut','_pred')]
        if not x[cols].equals(y[cols]):raise ValueError('Model outputs differ')
        score,cut,pred=x[cols].to_numpy(dtype=float).T
        if not np.isfinite([score,cut]).all() or not np.array_equal(score>=cut,pred):raise ValueError('Invalid model output')
        good=(x[k].ne('unsure') & y[k].ne('unsure')).values
        i,j,m=x[k][good].to_numpy(int),y[k][good].to_numpy(int),pred[good]
        for pair,u,v in [('A vs B',i,j),('Model vs A',m,i),('Model vs B',m,j)]:
            n=len(u);den=(u+v).sum()
            rows.append(dict(event=k,pair=pair,assigned=len(x),scored=n,excluded=len(x)-n,
                    agreement=(u==v).mean() if n else None,positive_agreement=2*(u*v).sum()/den if den else None))
    return pd.DataFrame(rows)
if __name__=='__main__':
    res=compare(sys.argv[1],sys.argv[2])
    print(res.to_string(index=False))
    if len(sys.argv)>3:res.to_csv(Path(sys.argv[3]),index=False)
