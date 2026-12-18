"""Local-only independent clinical validation when approved paired sample data are available."""
from stats3 import *
from pathlib import Path
import json,sys
def run(src,out):
    m=pd.read_csv(src,dtype={'speaker_code':str,'sample_code':str})
    if len(m)<3 or m.isna().any().any():raise ValueError('Complete paired records from at least three speakers required for calculation.')
    if any(m[k].duplicated().any() for k in ['speaker_code','sample_code']):raise ValueError('Use one prespecified sample per independent participant.')
    if not (m['held_out_and_matched']=='yes').all():raise ValueError('Verify held-out speakers and identical sample boundaries.')
    rates=[m.model_pct_ss.to_numpy(float)]
    for j in [1,2]:
        a=m[f'stuttered_{j}'].to_numpy(float);b=m[f'total_{j}'].to_numpy(float)
        if (b<=0).any() or not np.equal(np.mod([a,b],1),0).all():raise ValueError('Invalid counts')
        rates.append(100*a/b)
    if not np.isfinite(rates).all() or np.min(rates)<0 or np.max(rates)>100:raise ValueError('Bad %SS')
    model,c1,c2=rates
    out.mkdir(parents=True,exist_ok=True)
    ans={'model_vs_primary':agreement(c1,model),'second_vs_primary':agreement(c1,c2),'model_vs_second':agreement(c2,model)}
    (out/'clinical_agreement.json').write_text(json.dumps(ans,indent=2,allow_nan=False))
    pd.DataFrame({'pair_mean':(model+c1)/2,'difference':model-c1,'rater_pair_mean':(c2+c1)/2,'rater_difference':c2-c1}).to_csv(out/'clinical_bland_altman.csv',index=False)
    return ans
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
