import json,sys,gc,pickle
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ac99cefd5b497d722')
from tools.omr.staged import arc_seen_not_joined as AS
ink={}; gbox={}
S='/private/tmp/claude-501/s/'
A=S+'856574397030/scratchpad/l2737/rec/'; B=S+'939606582134/scratchpad/r2714b/rec/'; C=S+'939606582134/scratchpad/l2721/rec/'
FILES=[A+'bra01.unset.record.json',A+'bra1419.unset.record.json',A+'lit139.unset.record.json',B+'lit12.record.json',B+'lit3.record.json',B+'lit789.record.json',B+'bra4.record.json',B+'bra5.record.json',B+'bra14.record.json',B+'bra11925.record.json',C+'lit035.record.json',C+'lit089.record.json']
out={}
for f in FILES:
    r=json.load(open(f)); r=r.get('record',r)
    pub='litolff' if '/lit' in f else 'brahms'
    pa={o['id']:o.get('detail') or {} for o in r['observations'] if o['quantity']=='page_arc' and o.get('value')=='run'}
    pages=set()
    for v in r['verdicts']:
        if v['quantity']!='page_arc_binding': continue
        pg=int(v['subject'].split('/')[1]); key=(pub,pg)
        if key in out and key not in pages: continue
        pages.add(key)
        rs=[]
        for run in (v.get('detail') or {}).get('runs') or []:
            d=pa.get(run.get('row')) or {}
            run=dict(run); run['_tips']=d.get('tip_ends') or d.get('core_ends'); run['_pts']=d.get('points'); run['_sp']=d.get('space_page_px'); run['_th']=d.get('thickness_spaces'); run['_file']=f
            rs.append(run)
        out.setdefault(key,[]).extend(rs)
    mine={k for k in pages if k not in ink}
    if mine:
        nums={k[1] for k in mine}
        obs=[o for o in r['observations'] if o['quantity'] in ('page_arc','glyph_strokes','page_stroke','claimed_area','glyph_box') and int(str(o['subject']).split('/')[1]) in nums]
        ix=AS.ink_index(obs)
        for k in mine: ink[k]=ix
        for o in obs:
            if o['quantity']=='glyph_box' and (o.get('detail') or {}).get('bbox_page_px'): gbox[(pub,o['subject'])]=o['detail']['bbox_page_px']
    print(f.split('scratchpad/')[1],sorted(pages),flush=True)
    del r; gc.collect()
pickle.dump(out,open('runs.pkl','wb')); pickle.dump((ink,gbox),open('ink.pkl','wb'))
