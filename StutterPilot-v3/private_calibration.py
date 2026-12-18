"""Optional local exploratory calibration study. Only for matched authorized single-speaker samples."""
from local_review import *
import clinical
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
def preflight(m):
    if m.isna().any().any() or not m.speaker_code.is_unique or not m.sample_code.is_unique:
        raise ValueError('Require complete records and one unique speaker and sample per row')
    if set(m.split)!={'calibration','external'} or not (m.held_out_and_matched=='yes').all():
        raise ValueError('Specify a preassigned split and verify each sample before fitting')
    if (m.split.value_counts()<3).any():raise ValueError('At least 3 per split for calculation. Use a study-based sample size.')
    for j in (1,2):
        a=m[f'stuttered_{j}'].astype(float);b=m[f'total_{j}'].astype(float)
        if not np.isfinite([a,b]).all() or ((a<0)|(a>b)|(b<=0)|(a%1!=0)|(b%1!=0)).any():raise ValueError('Invalid counts')
def run_local(table,folder):
    import torch
    from pathlib import Path
    torch.set_num_threads(3)
    d='cuda' if torch.cuda.is_available() else 'cpu'
    t=pd.read_csv(table,dtype={'speaker_code':str,'sample_code':str})
    preflight(t)
    folder.mkdir(exist_ok=False,parents=True)
    net=network(d)
    feats=[];seen=set()
    with np.load(R/'model/mixed.npz') as head:
        for name in t.audio:
            x=openfile(table.parent/name)
            digest=hashlib.sha256(x.tobytes()).hexdigest()
            if digest in seen or len(x)%48000:raise ValueError('Duplicate audio or partial window. Review time alignment before changing any boundaries.')
            seen.add(digest)
            det=detect(x,net,d,head)
            if det.near_silent.any():raise ValueError('Review silent windows before analysis. Do not discard clinically meaningful pauses or blocks.')
            feats.append(det[L+['clip_risk']].mean().values)
    a=t.split.eq('calibration').to_numpy();x=np.stack(feats)
    y=t.stuttered_1/t.total_1*100
    # Fixed alpha. Fit only to independently assigned calibration speakers.
    reg=make_pipeline(StandardScaler(),Ridge(alpha=10)).fit(x[a],y[a])
    ext=t.loc[~a].drop(columns=['audio','split']).copy()
    ext['model_pct_ss']=np.clip(reg.predict(x[~a]),0,100)
    ext.to_csv(folder/'paired.csv',index=False)
    np.savez(folder/'calibration.npz',mu=reg[0].mean_,scale=reg[0].scale_,b=reg[1].intercept_,w=reg[1].coef_)
    clinical.run(folder/'paired.csv',folder)
    print('Private agreement results written. No audio or identity data should be published.')
if __name__=='__main__':run_local(*map(Path,sys.argv[1:]))
