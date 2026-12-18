"""Local use only after authorization and manual alignment of each utterance and reference."""
from asr_audit import *
from local_review import openfile
def run(table,out):
    import torch
    torch.set_num_threads(3)
    d='cuda' if torch.cuda.is_available() else 'cpu'
    t=pd.read_csv(table)
    if t.empty or t.isna().any().any() or not t.verified.eq('yes').all():raise ValueError('Review source, tiers and segment boundaries first')
    proc,net=whisper(d);items=[]
    for file,g in t.groupby('audio'):
        x=openfile(table.parent/file)
        for _,r in g.iterrows():
            b,e=int(r.start_ms)*16,int(r.end_ms)*16
            if not 0<=b<e<=len(x) or e-b>480000:raise ValueError('Expected an aligned segment of at most 30 seconds')
            hyp=decode(proc,net,[x[b:e].astype('f')/32768],d)[0].strip()
            for k in ['repeat','filler']:
                if int(r[k])!=1:continue
                result=assess(r.reference,hyp,k)
                if result is None:continue
                items.append(dict(episode=r.speaker_code,kind=k,reference=r.reference,output=hyp,**result))
    if not items:raise ValueError('No eligible targets')
    out.mkdir(exist_ok=False,parents=True)
    p=pd.DataFrame(items);p.to_csv(out/'private.csv',index=False)
    print('Bootstrap units in this separate study are speakers, listed in the episode column.')
    aggregate(p,out/'by_speaker.csv')
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
