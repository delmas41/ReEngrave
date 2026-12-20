import sys,json
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a0328d15fb76d31c8')
sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/s2556')
from tools.omr.staged import key_object as KO
import dec
SP='/private/tmp/claude-501/s/939606582134/scratchpad/s2556/'
def feat(score,p,s,i):
    d=dec.load(score) if score not in feat.c else feat.c[score]; feat.c[score]=d
    v=d['staves']['staff/%d/%d/%d'%(p,s,i)]
    ys=v['staff_lines'][0]; sp=v['staff_spacing'][0]
    top,bot=ys[0],ys[-1]
    clefs=sorted((g['bbox'] for g in v['glyphs'].values() if g.get('cat')=='clef'),key=lambda b:b[0])
    clef=clefs[0] if clefs else None
    clefv=(v['ver'].get('clef') or {}).get('value')
    G=list(v['glyphs'].values())
    def yc(b): return (b[1]+b[3])/2
    own=lambda b: top-3*sp<=yc(b)<=bot+3*sp
    heads=sorted([g['bbox'] for g in G if g.get('cat')=='notehead' and g.get('bbox') and own(g['bbox'])],key=lambda b:b[0])
    out=[]
    for m in v['markers']:
        dd=m['d']; cls=dd.get('detector_class') or m['v']
        gb=None
        for g in G:
            b=g.get('box')
            if b and b[0]==cls and abs(b[1]-dd['x'])<0.5 and abs(b[2]+b[4]/2-dd['y_center'])<=1.0: gb=g['bbox']; break
        r={'kind':m['v'],'cls':cls,'step':dd.get('step'),'role':dd.get('detector_role')}
        if gb:
            r['bbox']=gb
            r['gap_clef_sp']=round((gb[0]-clef[2])/sp,2) if clef else None
            r['v_out_sp']=round(max(0,top-yc(gb),yc(gb)-bot)/sp,2)
            r['x_left_sp_from_clefleft']=round((gb[0]-clef[0])/sp,2) if clef else None
            nxt=[h for h in heads if h[0]>=gb[0]]
            if nxt:
                h=nxt[0]; r['gap_head_sp']=round((h[0]-gb[2])/sp,2); r['dy_head_steps']=round((yc(h)-yc(gb))/(sp/2),2)
                r['touch_head']=bool(h[0]-gb[2]<=0.7*sp and abs(yc(h)-yc(gb))<=1.6*sp)
        ek=KO.expected_step(clefv,'b' if m['v']=='keyFlat' else '#',1) if m['v'] in('keyFlat','keySharp') and clefv else None
        r['slot1_step']=ek
        out.append(r)
    row=dec.row(d,p,s,i)
    return dict(score=score,p=p,s=s,i=i,sp=round(sp,1),clef=clefv,clef_bbox=clef,inst=row['inst'],outcome=row['outcome'],value=row['value'],reason=row['reason'],det=row['det'],markers=out,first_head=heads[0] if heads else None)
feat.c={}
if __name__=='__main__':
    import pprint
    for t in [('mahler',4,0,3),('brahms',11,1,5),('tchai',145,0,11),('tchai',143,1,4)]:
        f=feat(*t); f2={k:v for k,v in f.items() if k!='det'}; pprint.pprint(f2,width=160)
