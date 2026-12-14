import sys,pickle,collections,re
sys.path.insert(0,'.')
from tools.omr.staged.record_io import load_record
rec,pages,outf=sys.argv[1],set(sys.argv[2].split(',')),sys.argv[3]
R=load_record(rec)["record"]
def keep(s):
    p=s.split('/')
    return len(p)>2 and p[1] in pages and p[0] in ('glyph','cell')
by=collections.defaultdict(list)
for o in R['observations']:
    if keep(o['subject']): by[o['subject']].append(o)
vby=collections.defaultdict(list)
for v in R['verdicts']:
    if keep(v['subject']): vby[v['subject']].append(v)
print(len(by),len(vby))
pickle.dump((dict(by),dict(vby)),open(outf,'wb'))
