import json,sys,collections,numpy as np,fitz,cv2
WT='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a03cbe7c789404dd9'
sys.path.insert(0,WT)
from tools.omr.hand_truth.score import canonical_cls, family
PDF='/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf'
SCR='/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-project-status-next-steps-cfb8e2/bc10530d-1c25-4811-96cb-f6261534b141/scratchpad/'
OBS='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261208-night/brahms-keyed/ca3bc5e03bca/observations.jsonl'
import os
if not os.path.exists(SCR+'brahms_p0_600.png'):
    d=fitz.open(PDF); pm=d[0].get_pixmap(dpi=600,colorspace=fitz.csGRAY); pm.save(SCR+'brahms_p0_600.png'); print(pm.width,pm.height)
img=cv2.imread(SCR+'brahms_p0_600.png',0)
ink=(img<140)
truth=json.load(open(WT+'/data/hand-truth/pages/imslp317803/0.json'))
def kind(c):
    if c.startswith('noteheadBlack'): return 'black head'
    if c.startswith('noteheadHalf'): return 'hollow head'
    if c.startswith('noteheadWhole'): return 'whole note'
    if c.startswith('rest'): return c
    if c.startswith('accidental'): return c
    if c=='augmentationDot': return 'dot'
    return None
def dkind(c):
    c=canonical_cls(c)
    return kind(c)
dets=[]
for l in open(OBS):
    o=json.loads(l)
    if o['quantity']!='glyph_box' or o['subject'].split('/')[1]!='0': continue
    dets.append(dict(cls=o['value'][0],rect=o['detail']['bbox_page_px'],score=o['score'],key=o['subject'],src=o['detail'].get('source')))
json.dump(dets,open(SCR+'dets_record.json','w'))
def cover(t,d):
    x0=int(max(t[0],d[0]));y0=int(max(t[1],d[1]));x1=int(min(t[2],d[2]));y1=int(min(t[3],d[3]))
    ti=ink[int(t[1]):int(t[3]),int(t[0]):int(t[2])].sum()
    if x1<=x0 or y1<=y0 or ti==0: return 0.0
    return ink[y0:y1,x0:x1].sum()/ti
def run(dets,label):
    res=[]
    for b in truth['boxes']:
        k=kind(canonical_cls(b['cls']))
        if not k or k=='dot': continue
        t=b['rect']
        best=None;bo=None
        for d in dets:
            c=cover(t,d['rect'])
            if c>=0.5:
                dk=dkind(d['cls'])
                # same-kind preferred
                same=(dk==k) or (k in('black head','hollow head','whole note') and dk in('black head','hollow head','whole note'))
                if same and (best is None or d['score']>best['score']): best=d
                elif not same and bo is None: bo=d
        res.append(dict(id=b['id'],cls=b['cls'],kind=k,rect=t,origin=b['origin'],cell=b['cell_id'],det=best,other=bo))
    return res
if __name__=='__main__':
    res=run(dets,'record')
    json.dump(res,open(SCR+'res_record.json','w'),default=str)
    tab=collections.defaultdict(collections.Counter)
    for r in res:
        s='boxed' if r['det'] else ('other-class' if r['other'] else 'never')
        tab[r['kind']][s]+=1; tab[r['kind']]['n']+=1
        tab[r['kind']]['origin:'+r['origin']+':'+s]+=1
    for k,v in tab.items(): print(k,dict(v))
