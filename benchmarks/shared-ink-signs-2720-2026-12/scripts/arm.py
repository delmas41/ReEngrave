"""2.720 probe: one saved page gather (12-27) re-decided and exported on this tree. arm.py X ARM [EDIT.json]
EDIT.json: {"give_head":[[head ordinal,[strokes]]...]} strokes given back to page heads' claim rows (shared), "new_heads":[row detail ...], "drop_claims":[owner_glyph...],"drop_strokes":{owner_glyph:[strokes]}"""
import sys,os,json,gzip,time,resource
for k in [k for k in os.environ if k.startswith('OMR_')]: del os.environ[k]
os.environ['OMR_SURYA_KEEP_ALIVE']='0'
sys.path.insert(0,os.getcwd())
x,arm=sys.argv[1:3]; S='/private/tmp/claude-501/s/939606582134/scratchpad/'
from tools.omr.staged import export as E, bar_truth as B, lane_report as L
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.judged import _QUANTITIES as JQ
t=time.time(); pg=x.split('.p')[1]
rec=json.loads(gzip.decompress(open(S+f'proof-run-1227/slices/{x}.slice.json.gz','rb').read())); rec['verdicts']=[]
if len(sys.argv)>3:
    import importlib.util
    ed=json.load(open(sys.argv[3])); n=0
    for o in rec['observations']:
        d=o.get('detail') or {}
        if o['quantity']!='claimed_area' or o['subject']!='page/'+pg: continue
        if d.get('source')=='page_head_one' and str(o['value']) in ed.get('give_head',{}):
            g=ed['give_head'][str(o['value'])]; d['page_strokes']=sorted(set(d['page_strokes'])|set(g)); d['marked']=[m for m in d.get('marked') or [] if m[0] not in g]; n+=len(g)
        if d.get('source')=='not_a_note_first' and d['owner_glyph'] in ed.get('drop_strokes',{}):
            g=ed['drop_strokes'][d['owner_glyph']]; d['page_strokes']=[i for i in d['page_strokes'] if i not in g]; n+=len(g)
    rows=ed.get('new_heads') or []
    tmpl=next(o for o in rec['observations'] if o['quantity']=='claimed_area' and o['subject']=='page/'+pg and (o.get('detail') or {}).get('source')=='page_head_one' and o['value']!='census')
    ids=max(int(o['id'].split(':')[1]) for o in rec['observations']+rec['abstentions'])
    for k,r in enumerate(rows):
        o=json.loads(json.dumps(tmpl)); o['id']='obs:%06d'%(ids+1+k); o['value']=r.pop('ordinal'); o['detail'].update(r)
        i=max(j for j,q in enumerate(rec['observations']) if q['quantity']=='claimed_area' and (q.get('detail') or {}).get('source')=='page_head_one'); rec['observations'].insert(i+1,o); n+=1
    print('edits',n,flush=True)
gb=[o for o in rec['observations'] if o['quantity']=='glyph_box' and o['subject'].split('/')[1]==pg]
log,_=RR.rebuild_gather(rec); del rec
RR.run_stages(log); R={'record':log.to_json(),'summary':log.summary()}; del log
with L.traced_export(): xml,rep=E.to_musicxml(R)
open(S+f'l2720/arms/{x}.{arm}.musicxml','w').write(xml)
vs=R['record']['verdicts']
own=[v for v in vs if v['subject'].split('/')[1:2]==[pg]]
gzip.open(S+f'l2720/arms/{x}.{arm}.verd.json.gz','wt',compresslevel=3).write(json.dumps(own,default=str))
json.dump({'observations':gb,'abstentions':[],'verdicts':[v for v in own if v['quantity'] in JQ]},open(S+f'l2720/arms/{x}.{arm}.mini.json','w'),default=str)
print('done',x,arm,round(time.time()-t),'s peak GB',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**30,1),flush=True)
