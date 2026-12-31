"""stream the saved full records: the per-head place rows and the staff lines, for the truth pages"""
import json,collections,pathlib,pickle
from tools.omr.staged import judged as J
S='/private/tmp/claude-501/s/856574397030/scratchpad/l2726/reads/saved/'
SETS=[('lit03','litolff-fullsize',[1,2,3]),('lit45','litolff-fullsize',[5]),('lit69','litolff-fullsize',[7,8,9]),('bra35','brahms',[4,5]),('bra1314','brahms',[14]),('bra1819','brahms',[19]),('bra01','brahms',[1])]
out={}
qc=collections.Counter()
for n,pl,pg in SETS:
    H=collections.defaultdict(dict); L={}
    for sec in ('observations','abstentions','verdicts'):
        for o in J.iter_array(pathlib.Path(S+n+'.rec.json' if n!='bra01' else '/private/tmp/claude-501/s/856574397030/scratchpad/l2737/rec/bra01.unset.record.json'),sec):
            s=o['subject']; q=o['quantity']; p=s.split('/')
            try: page=int(p[1])
            except: continue
            if page not in pg: continue
            if n=='bra1314' : qc[(sec,p[0],q)]+=1
            if p[0]=='glyph' and ('position' in q or 'ledger' in q or q in('off_staff_by_own_ink','far_chord_stem_walk','pitch')):
                H[s].setdefault(q,[]).append((sec[:3],o.get('value'),o.get('reason'),o.get('decider') or o.get('reader'),{k:v for k,v in (o.get('detail') or {}).items() if k not in('heads',)} if sec!='verdicts' else o.get('detail')))
            elif 'staff_line' in q or 'line' in q and p[0] in('cell','staff'):
                L.setdefault(q,{}).setdefault(s,[]).append(o.get('value') if o.get('value') is not None else o.get('detail'))
    out[n]=(dict(H),L); print(n,len(H),{k:len(v) for k,v in L.items()},flush=True)
pickle.dump(out,open('/private/tmp/claude-501/s/856574397030/scratchpad/probeEI/ext.pkl','wb'))
for k,v in sorted(qc.items()): print(k,v)
