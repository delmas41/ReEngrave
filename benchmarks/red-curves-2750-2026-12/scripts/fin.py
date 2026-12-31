from s1 import *
from wm import words, glyphs_of
def status(r):
    if joined(r): return 'already drawn by the system-end join'
    if r['cause'].startswith('F'): return 'stays text: ink claimed by hairpin or word'
    if r['cause'].startswith('E'): return 'stays text: second copy / a curve already on these two notes'
    if r['cause'].startswith('A'): return 'stays text: the end note is not in the file'
    if two_notes(r): return 'BUILD two voices' if r['cause'].startswith('D') else 'BUILD'
    return 'stays text: not two written notes'
c=collections.Counter(); curves=set(); wc=collections.Counter()
for w in words:
    if w['word']!='arc: tie or slur unread' or any(a[2]=='#D00000' for a in w['marks']): continue
    cand=[r for r in rows if r['read']==w['read'] and glyphs_of(r)&set(w['glyphs'])]
    miss=[r for r in cand if r['end'].startswith('not written')]
    if not miss: wc['no missing curve' if cand else 'unknown']+=1; continue
    st=sorted({status(r) for r in miss},key=lambda s:(not s.startswith('BUILD'),s))[0]
    wc[st]+=1
    for r in miss: curves.add((r['read'],r['k']))
print(wc, len(curves))
allst=collections.Counter((status(r),r['pub']) for r in nw)
for k,v in sorted(allst.items()): print(v,k)
# dry run for the rule's set
for tag,f in (('BUILD now',lambda s:s=='BUILD'),('BUILD two voices',lambda s:s=='BUILD two voices')):
    l=[r for r in nw if f(status(r))]
    j=collections.Counter()
    for r in l:
        a,b,_=two_notes(r); j[(judge(r['read'],r['pub'],a,b),r['pub'])]+=1
    print(tag,len(l),sorted(j.items()))
print('NT', collections.Counter((r['cause'],r['pub']) for r in nw if status(r)=='stays text: not two written notes'))
print('NT', collections.Counter((r['cause'],r['geo']) for r in nw if status(r)=='stays text: not two written notes'))
