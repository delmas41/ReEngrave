import json,collections
S='/private/tmp/claude-501/s/939606582134/scratchpad/code-read-1221'
F=json.load(open(S+'/F.json'))
ON_RAW=set("ARC_CLAIM ARC_TAIL_NOT_A_HEAD BAR_DISAGREES_BLUE HEAD_FILL_LOCATED_BOX HEAD_STEM_BRIDGE LONE_EVENT_FILLS_BAR NARROWED_BAR_LENGTH_UNKNOWN SYSTEM_ARCS BAR_CORRECTS_ONE_NOTE BOX_KIND_SIZE PAGE_LEDGER_OWNS BAR_SUM_CONFIRM_ONLY PARTIAL_BARS".split())
OPT=set("CLAIM_ORDER_FILE DETECTOR_VIEWS_PARTS DETECTOR_VIEWS_PHASES DETECTOR_VIEWS_WHICH DROPPED_HEAD_MARKS PAGE_HEAD_CASES_DUMP RESEARCH".split())
res={}
for n,L in F.items():
    k=n[4:]
    vs=set(v for v,*_ in L)
    if k in OPT: res[n]='OPTION'
    elif k in ON_RAW: res[n]='ON'
    elif vs<= {'ON'}: res[n]='ON'
    elif vs<= {'OFF'}: res[n]='OFF'
    else: res[n]='MIXED:'+",".join(sorted(vs))
c=collections.Counter(v.split(':')[0] for v in res.values())
print(c)
for n,v in res.items():
    if v.startswith('MIXED'): print(n,v,[(a,b.split('/')[-1],c_) for a,b,c_,d,e in F[n]])
json.dump(res,open(S+'/res.json','w'))
