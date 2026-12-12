"""2.438 census: every orphan stem end on Litolff read OLD (tip) and NEW (hollow ring, refused strokes); heads the record lacks.
Needs an index of the 20261210-night record (glyph/cell rows, pickled by the lane's scratch tracer) at S+tr/litolff.pkl; scratch, not a tool."""
import sys,time,pickle,json,collections
import numpy as np
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af6fd745efc06de4e')
from tools.omr.staged import cell_map as CM, stem_end_heads as SEH
from tools.omr.staged.gather import head_interior_white, notehead_ink_under
from tools.omr.line_detection import detect_lines, staged_stem_finder
S='/private/tmp/claude-501/s/885800263654/scratchpad/'
pdf='/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf'
by=pickle.load(open(S+'tr/litolff.pkl','rb'))
cellkey={}; heads=collections.defaultdict(list); owners=collections.defaultdict(list)
for s,rows in by.items():
    if s.startswith('cell/'):
        for r in rows:
            if r.get('quantity')=='cell_box': cellkey[(int(s.split('/')[1]),tuple(round(v) for v in r['value']))]=s[5:]
    elif s.startswith('glyph/'):
        for r in rows:
            if r['_k']=='o' and r.get('quantity')=='glyph_box':
                d=r.get('detail') or {}; n=str(r['value'][0]); bp=d.get('bbox_page_px')
                if not bp: continue
                p=int(s.split('/')[1])
                if n.startswith('notehead') and d.get('source')!='stem_end_head': heads[p].append((bp,s))
                if n.startswith(SEH._OWNER_PREFIXES): owners[p].append(bp)
pages=[int(a) for a in sys.argv[1:]] or list(range(0,17))
out=[]
for p in pages:
    t=time.time()
    try:
        (pws,cells),=CM.load_prepared(pdf,[p])
    except Exception as e:
        print('page',p,'skip',e); continue
    b=pws.page.binary
    sp_cache={}
    for c in cells:
        key=cellkey.get((p,tuple(round(v) for v in c.bbox_page_px)))
        up=float(c.upscale_factor); bx=c.bbox_page_px
        cand=[]
        try: f=detect_lines(c,candidates_out=cand,noteheads=None,stem_finder=staged_stem_finder())
        except Exception as e: continue
        stems=list(f.get('stems') or []); extra=SEH.strokes_refused_for_want_of_a_head(cand)
        ls=getattr(c,'staff_line_ys_canonical',None)
        if not ls or len(ls)<2: continue
        sp=(ls[-1]-ls[0])/(len(ls)-1)/up
        hb=[h[0] for h in heads[p]]
        for kind,lst in (('stem',stems),('refused',extra)):
            for s in lst:
                x=bx[0]+(s.x_canonical+s.width_canonical/2)/up; yt=bx[1]+s.y_canonical/up; yb=bx[1]+(s.y_canonical+s.height_canonical)/up
                stp=SEH._PageStem(x,yt,yb)
                # orphan in page px
                orphan=SEH.is_orphan(stp,hb,sp)
                if not orphan: continue
                if any(SEH.owned_by_a_mark(stp,[o],sp) for o in owners[p]): continue
                for end in ('bottom','top'):
                    tip=SEH.ink_head_at_end(b,(x,yt,yb),end,sp,[],head_interior_white,notehead_ink_under)
                    new=SEH.hollow_head_at_end(b,(x,yt,yb),end,sp,[],head_interior_white,notehead_ink_under,tip=tip,tip_must_lean=(kind=='refused'))
                    old_head = tip['head'] if kind=='stem' else False
                    new_head = (new['head'] if kind=='stem' else SEH._is_hollow_head(new))
                    new_hollow=SEH._is_hollow_head(new)
                    if not new_hollow: continue
                    tb=new['trimmed']
                    seen=any(SEH.same_ink(tb,h) or (abs(SEH._centre(tb)[0]-SEH._centre(h)[0])<=SEH.BESIDE_ACROSS_SPACES*sp and abs(SEH._centre(tb)[1]-SEH._centre(h)[1])<=SEH.BESIDE_ALONG_SPACES*sp) for h in hb)
                    out.append(dict(page=p,cell=key,kind=kind,outcome=getattr(s,'outcome','accepted'),end=end,stem=[round(x,1),round(yt,1),round(yb,1)],sp=round(sp,2),
                        tip_head=tip['head'],tip_val=tip['value'],tip_why=tip['why'],tip_ext=tip['extent_sp'],new_ext=new['extent_sp'],rim=new.get('rim_box'),trim=tb,
                        reseeded=new.get('reseeded_sp'),seen=seen,changed=(not (tip['head'] and tip['value']=='hollow') or kind=='refused')))
    print('page',p,round(time.time()-t,1),len(out),flush=True)
json.dump(out,open(S+'census3.json','w'))
