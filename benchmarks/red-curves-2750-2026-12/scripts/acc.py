import json,gzip,collections,re
R='/private/tmp/claude-501/s/856574397030/scratchpad/l2726/reads/'
NAMES="bra01 bra1314 bra1819 bra35 lit03 lit45 lit69".split()
def load():
    out=[]
    for n in NAMES:
        a=json.load(gzip.open(R+n+'.full.musicxml.account.json.gz'))
        rep=json.load(open(R+n+'.unset.report.json'))
        sj={d['row']:d for d in (rep.get('arc_lines_seen_not_joined') or [])}
        for x in a['things']:
            k=str(x.get('k',''))
            x['read']=n; x['pub']='brahms' if n.startswith('bra') else 'litolff'
            if k.startswith('arc/'):
                x['seen']=sj.get((x.get('arc') or {}).get('row'))
            out.append(x)
    return out
