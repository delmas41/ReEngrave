"""EK: his answered notes joined to our written heads, all 14 answered pages (EI's cols.py join; p8 and p25 added). One row per note: glyph, his place, ours."""
import sys,json,collections,pickle; S='/private/tmp/claude-501/s/856574397030/scratchpad/'; sys.path.insert(0,S+'probeEI')
import cols as K
EF=S+'probeEF/arm/';EI=S+'probeEI/arm/';EK=S+'probeEK/arm/'
K.READS=list(K.READS)+[('bra78','brahms',[8],EK+'brahms.bra78'),('bra2425','brahms',[25],EK+'brahms.bra2425')]
E={}
sys.path.insert(0,S+'probeEK'); import base
for n,(pub,pg) in base.SETS.items():
    x=pickle.load(open(S+'probeEK/x.%s.pkl'%n,'rb')); H=collections.defaultdict(dict); L={'staff_lines':collections.defaultdict(list)}
    for o in x['obs']:
        if o['quantity']=='notehead_staff_position': H[o['subject']].setdefault('notehead_staff_position',[]).append(('obs',o['value'],None,None,o['detail']))
        if o['quantity']=='staff_lines': L['staff_lines'][o['subject']].append(o['value'])
    for v in x['ver']:
        if v['quantity'] in('notehead_position','pitch'): H[v['subject']].setdefault(v['quantity'],[]).append((v['outcome'],v['value'],v['reason'],v['decider'],None))
    E[n]=(dict(H),L)
pickle.dump(E,open(S+'probeEK/ext.pkl','wb'))
_o=open
import builtins
def op(f,*a,**k): return _o(S+'probeEK/ext.pkl' if str(f).endswith('probeEI/ext.pkl') else f,*a,**k)
builtins.open=op
cols,lines,hosts=K.load(); pickle.dump((cols,lines,hosts),_o(S+'probeEK/cols.pkl','wb'))
far=lambda q:q is not None and(q<=-2 or q>=10); c=collections.Counter()
for x in cols:
    if not x['h'] or x['h']['pos'] is None: c[x['pl'],x['p'][0],'no written host']+=1; continue
    f=far(x['his']) or far(x['h']['pos']); c[x['pl'],x['p'][0],('far ' if f else 'in ')+('right' if x['his']==x['h']['pos'] else 'off by %d'%min(9,abs(x['his']-x['h']['pos'])))]+=1
for k,v in sorted(c.items()): print(*k,v)
for x in cols:
    if x['pl']=='brahms' and x['p'][0] in(8,25) and x['h'] and x['his']!=x['h']['pos'] and (far(x['his']) or far(x['h']['pos'])): print('  p8/p25',x['where'],x['t'],x['truth'],x['got'],x['his'],x['h']['pos'],x['flag'],x['h']['rg'])
