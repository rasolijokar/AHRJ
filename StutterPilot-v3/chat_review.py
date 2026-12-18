"""Export raw main tiers and CHAT bullets for manual verification. Not a CHAT normalizer."""
import re,csv,sys
from pathlib import Path
def extract(text,tier):
    text=re.sub(r'\n[ \t]+',' ',text)
    for i,line in enumerate(text.split('\n')):
        if not line.startswith('*'+tier+':'): continue
        stamps=re.findall(r'\x15(\d+)_(\d+)\x15',line)
        start,end=stamps[0] if len(stamps)==1 else ('','')
        raw=re.sub(r'\x15[^\x15]*\x15','',line.split(':',1)[1]).strip()
        yield [i,start,end,raw,'','','']
if __name__=='__main__':
    file,tier,dest=sys.argv[1:]
    with open(dest,'w',encoding='utf-8',newline='') as f:
        wr=csv.writer(f)
        wr.writerow(['utterance_id','start_ms','end_ms','raw_CHAT','reference','hypothesis','marked_zero_based'])
        wr.writerows(extract(Path(file).read_text(encoding='utf-8-sig'),tier))
