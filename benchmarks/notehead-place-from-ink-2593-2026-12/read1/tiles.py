import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
S='/private/tmp/claude-501/s/939606582134/scratchpad'
R=S+'/read2593'
import re
ch=json.load(open(R+'/changes.json'))
for c in ch:
    for k in ('off','on'): c[k]=re.sub(r'([A-G])-1(\d)',r'\1b\2',c[k])
raster={('litolff',2):'rgb_litolff_2',('litolff',3):'rgb_litolff_3',('brahms',1):'rgb_brahms_1'}
def pn(p):
    import re
    m=re.match(r'([A-G])(-?\d+)?',p)
    return p
verd={'litolff/glyph/2/0/8/2/15':'wrong->right (Sean: Eb5)','litolff/glyph/3/0/2/0/9':'wrong->right (Sean: E4)','litolff/glyph/3/0/2/1/3':'RIGHT->WRONG (Sean: G4)',
 'litolff/glyph/3/0/2/5/4':'wrong->right (Sean: F5)','litolff/glyph/3/0/3/0/17':'wrong->right (Sean: D3)','litolff/glyph/3/0/5/2/7':'wrong->right (Sean: C5)','brahms/glyph/1/0/10/0/43':'extra note, Sean wrote none: wrong->wrong'}
recs={}
for pl in ('litolff','brahms'):
    r=json.load(open(f'{R}/on/{pl}.on.gathered.record.json'))['record']
    recs[pl]={(o['subject'],o['quantity']):o for o in r['observations'] if o['subject'].startswith('staff/') and o['quantity'] in ('staff_lines','staff_extent','staff_spacing')}
    del r
font=ImageFont.load_default()
tiles=[]
for c in ch:
    pl=c['plate']; p=c['page']; _,pg,sy,st,_,_=c['rg'].split('/')
    sub=f'staff/{pg}/{sy}/{st}'
    lines=recs[pl][(sub,'staff_lines')]['value']; ext=recs[pl][(sub,'staff_extent')]['value']; sp=recs[pl][(sub,'staff_spacing')]['value']
    img=np.load(f"{S}/{raster[(pl,p)]}.npy",mmap_mode='r')
    y0=int(lines[0]-5*sp); y1=int(lines[-1]+5*sp); x0=int(ext[0])
    bx=c['box']; cx=(bx[0]+bx[2])/2
    left=np.array(img[y0:y1, x0:x0+int(14*sp)]); win=np.array(img[y0:y1, int(cx-9*sp):int(cx+9*sp)])
    gap=np.full((y1-y0,12,3),128,np.uint8)
    comp=Image.fromarray(np.concatenate([left,gap,win],1))
    d=ImageDraw.Draw(comp); ox=left.shape[1]+12
    d.rectangle([bx[0]-(cx-9*sp)+ox,bx[1]-y0,bx[2]-(cx-9*sp)+ox,bx[3]-y0],outline=(255,0,0),width=1)
    sc=2.0 if pl=='litolff' else 1.0
    comp=comp.resize((int(comp.width*sc),int(comp.height*sc)))
    cap=f"{pl} p{p} {c['part']} bar {c['measure']}: OFF {c['off']}  ON {c['on']}   {verd[pl+'/'+c['rg']]}"
    t=Image.new('RGB',(max(comp.width,560),comp.height+22),'white'); t.paste(comp,(0,0)); ImageDraw.Draw(t).text((4,comp.height+5),cap,fill='black',font=font)
    tiles.append(t)
W=max(t.width for t in tiles); H=sum(t.height+8 for t in tiles)+30
sheet=Image.new('RGB',(W,H),'white'); ImageDraw.Draw(sheet).text((4,6),"2.593 read1: every note whose written pitch changed OFF->ON (all 7 are in Sean's bars; print only; the thin red box is OURS, marks the head). Pitch strings: b=flat, #=sharp.",fill='black',font=font)
y=30
for t in tiles: sheet.paste(t,(0,y)); y+=t.height+8
import os; os.makedirs('/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-abac30904831f8783/out/print/2593-read1',exist_ok=True)
out='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-abac30904831f8783/out/print/2593-read1/changed_notes.png'
sheet.save(out); print(out,sheet.size)
