"""usage: decide.py REPLAYED.json OUTDIR PLATE PAGES -- decide ON (all five stages), note every tie carried from a note whose sign is a guess"""
import os,sys,pathlib,time,json
for k in [k for k in os.environ if k.startswith('OMR_')]: del os.environ[k]
os.environ['OMR_SURYA_KEEP_ALIVE']='0'; sys.path.insert(0,os.getcwd())
rec,out,plate,pages=sys.argv[1:5]; ENV='OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT'
os.environ[ENV]='1'
from tools.omr.staged import lane_report as L, record_io as RIO, lilypond as LY, export as X
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.record import Subject, Q
mark='glyph/10/1/3/14/4'
o=pathlib.Path(out); o.mkdir(parents=True,exist_ok=True)
seen=[]
orig=X._record_tie_spans
def spy(measures,ties,voice_of,dropped,rec=None,counters=None):
    idx={}
    for mi,m in enumerate(measures):
        for d in m['detections'] or ():
            if d.get('glyph') and d.get('category')=='notehead': idx.setdefault(str(d['glyph']),(mi,d))
    pre={}
    for (a_,b_),arcs in ties['pairs'].items():
        if a_ in idx and b_ in idx and idx[a_][1].get('guess'):
            pre[(a_,b_)]=json.loads(json.dumps(dict(start=a_,stop=b_,sm=idx[a_][0],tm=idx[b_][0],first=idx[a_][1],last=idx[b_][1],arcs=list(arcs),voices=[voice_of.get(id(idx[a_][1]),0),voice_of.get(id(idx[b_][1]),0)]),default=str))
    spans=orig(measures,ties,voice_of,dropped,rec=rec,counters=counters)
    for k,v in pre.items():
        if k[1]==mark or k[0]==mark:
            v['owner']=[x for x in rec.verdicts_of(Q.ACCIDENTAL_OWNER) if str(x.get('value')) in k]
            v['mg']=[x for e in k for x in rec.obs(Q.MARK_GROUP,e)]
            v['sbn']=[x for x in rec.verdicts_of(Q.SIGN_BEFORE_NOTE) if x['subject'] in k]
            (o/'p10tie.json').write_text(json.dumps(v,default=str))
    for s in spans:
        a,b=s[2],s[3]
        def rules(d):
            g=d.get('guess') or {}
            return [(x.get('rule'),str(x.get('quantity')),x.get('stage')) for x in [g]+list(g.get('also') or ()) if x]
        sg=[r for r in rules(a) if r[1] in [str(q) for q in X._SIGN_GUESS_QUANTITIES]]
        if sg: seen.append(dict(start=a.get('glyph'),stop=b.get('glyph'),pitch=b.get('pitch'),carried='pitch_before_tie_carry' in b,before=b.get('pitch_before_tie_carry'),sign=sg,stop_guess=rules(b)))
    return spans
X._record_tie_spans=spy
t=time.time(); d=RIO.load_record(rec); prov=d.get('provenance'); r=d['record']; r['verdicts']=[]
log,_=RR.rebuild_gather(r); del r,d; RR.run_stages(log)
res={'record':log.to_json(),'summary':log.summary(),'provenance':prov}; del log
bad=[]
def fix(x,p):
    if isinstance(x,Subject): bad.append(p); return x.to_key()
    if isinstance(x,dict): return {k:fix(v,p) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [fix(v,p) for v in x]
    return x
for v in res['record']['verdicts']:
    for k in ('value','detail','candidates'):
        if k in v: v[k]=fix(v[k],(v['subject'] if isinstance(v['subject'],str) else v['subject'].to_key(),v.get('decider'),v['reason'],k))
print('SUBJECT IN JSON',bad[:5],len(bad))
own=[v for v in res['record']['verdicts'] if v['quantity']=='sign_at_notes_height' or v.get('decider') in('narrow_sign_at_notes_height','infer:choose_sign_at_notes_height')]
s=RIO.dumps_for_file(res); RIO.load_record=lambda *_a,**_k: res
a=L.run_arm(plate,'on',[(ENV,'0','1')],'gather','x',o,[int(p) for p in pages.split(',')],pathlib.Path('x'))
(o/('%s.on.own.json'%plate)).write_text(json.dumps(own,default=str))
q=LY.to_lilypond(RIO.expand_result(json.loads(s))); (o/('%s.on.ly'%plate)).write_text(q[0] if isinstance(q,tuple) else q)
uniq={json.dumps(x,sort_keys=True,default=str) for x in seen}
(o/'ties.json').write_text('\n'.join(sorted(uniq)))
print('done',out,'red',a['red_bars'],'blue',a['blue_marks'],round(time.time()-t),'s',flush=True)
