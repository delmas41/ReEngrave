import json,random,sys,os,pickle
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-affb7164634c04013')
from PIL import Image, ImageDraw
from tools.omr.preprocessing import render_page
L='/Users/seanjohnson/Desktop/ReEngrave/library/editions/'
P={'litolff':L+'beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf',
   'brahms':L+'brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf'}
S='/private/tmp/claude-501/s/939606582134/scratchpad/2549/'
pool=[]
for m in ('litolff','brahms'):
    for o in json.load(open(S+m+'_rests.json')):
        if o['reason'] in ('rest_outside_its_staff','rest_stroke_into_a_head','rest_has_a_stem') and not (o['twin'] and o['twin'][1]=='rest'):
            o['mvt']=m; pool.append(o)
print('pool',len(pool))
random.seed(2549); pick=random.sample(pool,16)
json.dump(pick,open(S+'seed16.json','w'),default=str)
geo={}
for m,pk in (('litolff','lit.pkl'),('brahms','bra.pkl')):
    if not any(p['mvt']==m for p in pick): continue
    K=pickle.load(open(S+pk,'rb'))['kept']
    gb={r['subject']:r for r in K['glyph_box'] if r['_k']=='o'}
    ln={r['subject']:[float(x) for x in r['value']] for r in K['staff_lines']}
    for p in pick:
        if p['mvt']!=m: continue
        st='staff/'+'/'.join(p['g'].split('/')[1:4])
        geo[p['g']]=([float(x) for x in gb[p['g']]['detail']['bbox_page_px']], ln[st])
    del K
os.makedirs(S+'seed',exist_ok=True)
pages={}
for i,p in enumerate(pick,1):
    pg=int(p['g'].split('/')[1])
    key=(p['mvt'],pg)
    if key not in pages: pages[key]=Image.fromarray(render_page(P[p['mvt']],pg,dpi=600).rgb)
    img=pages[key]; bb,lines=geo[p['g']]
    sp=(lines[-1]-lines[0])/4
    x0=int(bb[0]-8*sp); x1=int(bb[2]+8*sp); y0=int(min(lines[0],bb[1])-4*sp); y1=int(max(lines[-1],bb[3])+4*sp)
    c=img.crop((x0,y0,x1,y1)).convert('RGB'); d=ImageDraw.Draw(c)
    d.rectangle([bb[0]-x0-3,bb[1]-y0-3,bb[2]-x0+3,bb[3]-y0+3],outline=(255,0,0),width=2)
    c.save(S+'seed/%02d.png'%i)
    print(i,p['mvt'],p['g'],p['reason'],p['cls'],'step=%.1f'%p['step'] if p['step'] is not None else '',p['rel'],p['twin'])
