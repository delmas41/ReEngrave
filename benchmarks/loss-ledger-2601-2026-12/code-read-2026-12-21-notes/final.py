import sys,collections,json;sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/code-read-1221')
import census3 as C
S='/private/tmp/claude-501/s/939606582134/scratchpad/code-read-1221'
T,rows,helpers,PC,GC=C.analyze(C.files_in(['tools/omr/staged']))
F=collections.OrderedDict()
def add(n,v,f,l,fn,note=''):
    F.setdefault(n,[]).append((v,f,l,fn,note))
for r in rows:
    if r['hp']: continue
    for nm in r['names']:
        if not nm.startswith('OMR_'): continue
        if r['f'].endswith('adjudicators/stroke_owner.py') and r['l']==38: nm='OMR_STROKE_OWNER'
        elif nm in ('OMR_CLAIM_ORDER_FILE',): pass
        elif r['f'].endswith('export.py') and r['l']==8319: nm='OMR_TWO_STEMS_TWO_NOTES'
        add(nm,r['verdict'],r['f'],r['l'],r['fn'],r['gate'] or r['expr'][:0])
# dedupe: names resolved wrongly (ENV ambiguity) -> remove those rows added through ambiguous Attribute
# helper-mediated
for line in open(S+'/helpercalls.tsv'):
    f,l,hn,hl,val,v=line.split()
    add(val,v,f,int(hl),hn,'helper call at line %s'%l)
json.dump(F,open(S+'/F.json','w'),indent=0)
print(len(F))
