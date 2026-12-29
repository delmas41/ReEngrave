import sys,os,json,gzip,time,resource
for k in [k for k in os.environ if k.startswith('OMR_')]: del os.environ[k]
os.environ['OMR_SURYA_KEEP_ALIVE']='0'
sys.path.insert(0,os.getcwd())
x,arm=sys.argv[1:3]; S='/private/tmp/claude-501/s/939606582134/scratchpad/'
from tools.omr.staged import export as E, bar_truth as B
from tools.omr.staged.review import rerun as RR
t=time.time(); pg=x.split('.p')[1]
rec=json.loads(gzip.decompress(open(S+f'proof-run-1227/slices/{x}.slice.json.gz','rb').read())); rec['verdicts']=[]
if arm=='heads':
    dead=set(); keep=[]; nd=0
    for o in rec['observations']:
        d=o.get('detail') or {}
        if o['quantity']=='claimed_area' and d.get('source')=='not_a_note_first': dead|={(o['subject'],int(i)) for i in d.get('page_strokes') or ()}; nd+=1
        else: keep.append(o)
    back=0
    for o in keep:
        d=o.get('detail') or {}
        if o['quantity']=='claimed_area' and d.get('marked'):
            mv=[int(m[0]) for m in d['marked'] if (o['subject'],int(m[0])) in dead]
            if mv: d['page_strokes']=list(d.get('page_strokes') or [])+mv; d['marked']=[m for m in d['marked'] if int(m[0]) not in mv]; back+=len(mv)
    rec['observations']=keep; print('dropped claims',nd,'strokes given back to heads',back,flush=True)
log,_=RR.rebuild_gather(rec); del rec
RR.run_stages(log); R={'record':log.to_json(),'summary':log.summary()}; del log
N={v['subject']:(v['value'],v.get('reason')) for v in R['record']['verdicts'] if v['quantity']=='notehead_is_not_a_notehead'}
from tools.omr.staged import lane_report as L
with L.traced_export(): xml,rep=E.to_musicxml(R)
open(S+f'inkq/ord/{x}.{arm}.musicxml','w').write(xml)
r=B.score_file(xml,{'bra':'brahms','lit':'litolff-fullsize'}[x[:3]],[int(pg)])
json.dump(dict(items=r['items'],heads=N,extra={k:v for k,v in r.items() if k!='items'}),open(S+f'inkq/ord/{x}.{arm}.json','w'),default=str)
print('done',x,arm,round(time.time()-t),'s peak GB',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**30,1),flush=True)
