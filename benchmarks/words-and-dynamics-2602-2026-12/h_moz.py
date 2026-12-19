import sys, glob, pathlib, json, os
WT='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a575f3812c5637000'
sys.path.insert(0,WT); os.chdir('/Users/seanjohnson/Desktop/ReEngrave')
import numpy as np
from tools.omr.staged import cell_map as CM
from tools.omr.staged.gather import _system_local
from tools.omr.staged.judged import iter_array
from tools.omr import direction_text as DT
B='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/sample-baselines/d1f8983df4747699c96fe071a9145d10796fa6ec/'
PDF={'litolff':'library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf',
     'brahms':glob.glob('library/editions/brahms/symphony-1-op68/*imslp317803.pdf')[0]}
def load(plate,page):
    kw={'root':'/private/tmp/claude-501/s/939606582134/scratchpad/r2602/moz/cell-maps'} if plate=='mozart' else {}
    (pws,cells),=CM.load_prepared(PDF[plate],[page],**kw)
    local=_system_local(pws.staves)
    return pws,cells,local
def dets_for(plate,pages):
    out={p:[] for p in pages}
    for o in iter_array(pathlib.Path(B+f'{plate}/{plate}.off.mini-record.json'),'observations'):
        sid=o['subject'].split('/')
        p=int(sid[1])
        if p in out: out[p].append(o)
    return out
def page_dict_for(pws,cells,local,obs):
    by={}
    for c in cells:
        st=by.setdefault(int(c.staff_index),{'staff_index':int(c.staff_index),'measures':{}})
        box=getattr(c,'bbox_page_px',None)
        st['measures'][int(c.measure_index)]={'measure_index':int(c.measure_index),'bbox_page_px':[int(v) for v in box] if box else None,'detections':[]}
    psf={v:k for k,v in local.items()}
    n=0
    for o in obs:
        sid=o['subject'].split('/'); s,t,cl=int(sid[2]),int(sid[3]),int(sid[4])
        ps=psf.get((s,t))
        if ps is None or ps not in by: continue
        m=by[ps]['measures'].get(cl)
        if m is None: continue
        d=o.get('detail') or {}; bb=d.get('bbox_page_px')
        if not bb: continue
        x0,y0,x1,y1=bb
        m['detections'].append({'class':o['value'][0],'category':d.get('category'),'bbox_page':[int(x0),int(y0),int(round(x1-x0)),int(round(y1-y0))],'score':o.get('score')})
        n+=1
    staves=[{'staff_index':k,'measures':[v for _,v in sorted(st['measures'].items())]} for k,st in sorted(by.items())]
    return {'systems':[{'staves':staves}]}, n
PDF['mozart']='library/editions/mozart/symphony-40-in-g-minor-k550/mozart--symphony-40-in-g-minor-k550--barenreiter-neue-mozart-1957--imslp273434.pdf'
