import sys,json,collections
sys.path.insert(0,'.'); sys.path.insert(0,'benchmarks/detector-unboxed-heads-2026-11')
import pagecache as pc, cachelook as cl
SCR='/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-project-status-next-steps-cfb8e2/bc10530d-1c25-4811-96cb-f6261534b141/scratchpad/'
D='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261208-night/compare/rank/'
names=cl.class_names()
CASES={'litolff':[13,16,25,38],'brahms':[30,34]}
out={}
for plate,ns in CASES.items():
    key=json.load(open(SCR+'out/print/note-length-census/%s/key.json'%plate))
    hosts=json.load(open(D+'%s.tag-all.symbols.json'%plate))['hosts']
    for n in ns:
        k=key[n]; pg=k['page']
        hs=[h for h in hosts if h['page']==pg and h['part']==k['part'] and str(h['measure'])==str(k['measure'])]
        # cells of the bar
        cs=collections.Counter(tuple(h['rg'].split('/')[2:5]) for h in hs if h['rg'])
        print('\n###',plate,n,'page',pg,'bar',k['measure'],k['part'],'sys',k['system'],'staff',k['staff'],'cells',dict(cs),'seq',k['seq'])
        pws,cells,local=pc.page(plate,pg)
        for (sy,st,ce),_ in cs.items():
            sy,st,ce=int(sy),int(st),int(ce)
            for c in cells:
                kk=local.get(c.staff_index)
                if not kk or kk[0]!=sy or kk[1]!=st or c.measure_index!=ce: continue
                isz,have=cl.lookup(c,confs=(0.25,0.03,0.01,0.02,0.04,0.05,0.1))
                lo=min(have)
                print(' cell',(sy,st,ce),'bbox',[round(v) for v in c.bbox_page_px],'floors',sorted(have))
                hi=cl.serve(c,*have[0.25][:2],conf=0.25,iou=0.7)
                lw=cl.serve(c,*have[lo][:2],conf=lo,iou=0.7)
                his=[(names[a[0]],a[1],[*cl.to_page(c,a[2],a[3]),*cl.to_page(c,a[4],a[5])]) for a in hi]
                for a in lw:
                    nm=names[a[0]]
                    if not (nm.startswith('notehead') or nm.startswith('rest')): continue
                    if a[1]>=0.25: continue
                    r=[*cl.to_page(c,a[2],a[3]),*cl.to_page(c,a[4],a[5])]
                    # covered by a >=0.25 head/rest box?
                    def ov(b):
                        x0=max(r[0],b[0]);y0=max(r[1],b[1]);x1=min(r[2],b[2]);y1=min(r[3],b[3])
                        return max(0,x1-x0)*max(0,y1-y0)/((r[2]-r[0])*(r[3]-r[1]))
                    cov=max([ov(b) for (n2,s2,b) in his if n2.startswith(('notehead','rest'))] or [0])
                    print('   subcut',nm,round(a[1],3),[round(v) for v in r],'overlap with an at-cut head/rest box %.2f'%cov)
