import sys; sys.path.insert(0,'.')
from tools.omr.staged import claim_order as C
fo=C.flagged_order()
want={c.reader for c in fo if c.reader!=C.SETTLE}|{c.reads for c in fo if c.reads}
seq=[n for n,_ in C.gather_call_sequence(want,own_ink=True,slash_in_order=True)]
base=C.findings(); real=C.findings(fo,calls=seq)
g0=next(iter(C.ACCEPTED_GAPS.values())); f=[k for k in vars(g0) if isinstance(getattr(g0,k),tuple)][0]
acc={i:g for g,v in C.ACCEPTED_GAPS.items() for i in getattr(v,f)}
print('seq',seq); print('BASE',len(base),'REAL',len(real))
print('-- accepted, GONE under the real order')
for i in acc:
    if i not in real: print('  ',acc[i],i)
print('-- accepted, STILL')
for i in acc:
    if i in real: print('  ',acc[i],i)
print('-- real, NOT accepted')
for i in real:
    if i not in acc: print('  ',i,'|',real[i][:230])
by={c.name:c for c in fo}
for n in ('clef','key_claim','key_object','meter_object','word','tremolo','page_heads','page_arcs','hairpin','arc','accidental_ink','boxed_accidental_ink','page_rests','beam_ink'):
    print(n,'asks',by[n].asks,'where',by[n].where,'reader',by[n].reader)
