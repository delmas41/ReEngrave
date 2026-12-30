"""usage: probeEE_trace.py  -- for every lost/invented dot bar, dump the dot and duration facts of that cell from a saved record"""
import json,collections,ijson,sys,pickle
S='/private/tmp/claude-501/s'; A=S+'/856574397030/scratchpad'; N=S+'/939606582134/scratchpad'
REC={('brahms',1):A+'/l2737/rec/bra01.unset.record.json',('brahms',4):N+'/r2714b/rec/bra4.record.json',('brahms',5):N+'/r2714b/rec/bra5.record.json',
 ('brahms',8):'/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/brahms1-breitkopf-mvt1-whole-20261226-night.record.json',
 ('brahms',14):A+'/l2737/rec/bra1419.unset.record.json',('brahms',19):A+'/l2737/rec/bra1419.unset.record.json',('litolff-fullsize',2):N+'/r2714b/rec/lit12.record.json'}
R=json.load(open(A+'/probeEE_rows.json'))
cells=collections.defaultdict(set)
for r in R:
    if r['cls'] in ('lost-dot-only','dot lost+other value','dotted, other value','invented dot only','invented dot+other value'):
        cells[(r['plate'],r['page'])].add((r['system'],r['staff'],r['cell']))
out={}
def stream(path,pre,prefixes):
    with open(path,'rb') as f:
        head=f.read(200)
    root='record.' if b'"record"' in head else ''
    res={}
    for key in ('observations','verdicts','abstentions'):
        lst=[]
        with open(path,'rb') as f:
            for x in ijson.items(f,root+key+'.item',use_float=True):
                s=x.get('subject','')
                if s.startswith(prefixes): lst.append(x)
        res[key]=lst
    return res
by=collections.defaultdict(set)
for (pl,pg),cs in cells.items():
    for c in cs: by[REC[(pl,pg)]].add((pg,)+c)
for path,cs in by.items():
    pre=[]
    for (p,sy,st,ce) in cs:
        pre+=['glyph/%d/%d/%d/%d/'%(p,sy,st,ce),'cell/%d/%d/%d/%d'%(p,sy,st,ce)]
    res=stream(path,None,tuple(pre))
    out[path]=res
    print('loaded',path,len(res['observations']),len(res['verdicts']),flush=True)
pickle.dump(out,open(A+'/probeEE_cells.pkl','wb'))
pickle.dump(dict(REC=REC,cells=dict(cells)),open(A+'/probeEE_meta.pkl','wb'))
