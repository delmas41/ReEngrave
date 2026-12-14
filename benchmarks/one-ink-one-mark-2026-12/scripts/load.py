"""Load one keyed slice into {subject: [rows]} for the given pages; cache as pickle in the scratchpad."""
import json,pickle,os,sys,collections
SL='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261213-night/'
SC='/private/tmp/claude-501/s/939606582134/scratchpad/'
def load(slice_rel,pages):
    f=SC+'by_%s_%s.pkl'%(slice_rel.replace('/','_'),'-'.join(map(str,pages)))
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    by=collections.defaultdict(list)
    for kind,t in (('observations','o'),('abstentions','a'),('verdicts','v')):
        for line in open(SL+slice_rel+'/'+kind+'.jsonl'):
            r=json.loads(line); s=r['subject'].split('/')
            if len(s)>1 and s[1].lstrip('-').isdigit() and int(s[1]) in pages:
                r['_t']=t; by[r['subject']].append(r)
    by=dict(by); pickle.dump(by,open(f,'wb')); return by
def split(slice_rel,pages):
    """One pass over a slice, one cached pickle per page (same file names `load` reads)."""
    todo=[p for p in pages if not os.path.exists(SC+'by_%s_%s.pkl'%(slice_rel.replace('/','_'),p))]
    if not todo: return
    bys={p:collections.defaultdict(list) for p in todo}
    for kind,t in (('observations','o'),('abstentions','a'),('verdicts','v')):
        for line in open(SL+slice_rel+'/'+kind+'.jsonl'):
            i=line.find('"subject": "'); s=line[i+12:i+60].split('"')[0].split('/')
            if len(s)>1 and s[1].lstrip('-').isdigit() and int(s[1]) in bys:
                r=json.loads(line); r['_t']=t; bys[int(s[1])][r['subject']].append(r)
    for p,by in bys.items():
        pickle.dump(dict(by),open(SC+'by_%s_%s.pkl'%(slice_rel.replace('/','_'),p),'wb'))
