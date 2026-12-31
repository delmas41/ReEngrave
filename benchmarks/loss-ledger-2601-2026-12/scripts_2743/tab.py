exec(open('/private/tmp/claude-501/s/856574397030/scratchpad/l2743/load.py').read())
rows=load(); F=[r for r in rows if r['first_loss']]
lit=lambda r:r['plate']!='brahms'
def fm(rr): return '%d+%d'%(len(rr),sum(x.get('hanging') or 0 for x in rr))
def size(rr): return len(rr)+sum(x.get('hanging') or 0 for x in rr)
C=collections.defaultdict(list)
for r in F: C[r['cause']].append(r)
for pl,f in [('Brahms',lambda r:not lit(r)),('Litolff',lit)]:
    print(pl, fm([r for r in F if f(r)]))
    for c,rr in sorted(C.items(), key=lambda kv:-size([r for r in kv[1] if f(r)])):
        x=[r for r in rr if f(r)]
        if x: print('   %-62s %s = %d'%(c,fm(x),size(x)))
print(collections.Counter((r['plate'],r['page'],) for r in F))
