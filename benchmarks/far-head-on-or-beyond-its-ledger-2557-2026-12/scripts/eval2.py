import json,ast,collections,sys
sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/2557')
import holetest as H
S='/private/tmp/claude-501/s/939606582134/scratchpad/2557'
d=json.load(open(S+'/lit23_all.json'))
t=H.run_all('litolff',d); json.dump(t,open(S+'/lit23_step.json','w'))
SEAN={'glyph/2/0/2/1/10':12,'glyph/2/0/8/15/0':11,'glyph/2/1/0/11/9':-4,'glyph/3/0/0/2/4':-7,'glyph/3/0/0/4/8':-4,'glyph/3/0/0/5/6':-6,'glyph/3/0/0/6/2':-6,'glyph/2/0/0/1/1':-7}
for s,p in SEAN.items(): print('SEAN',s,'truth',p,t[s])
rows=[ast.literal_eval(l) for l in open(S+'/benchmarks/heads-step-off-2026-12/far_heads_ledger_vs_box.txt').readlines()[8:]]
c=collections.Counter()
for g,lp,gp,why,wr,v,tr in rows:
    s='glyph/'+'/'.join(map(str,g)); x=t.get(s,{})
    c[(v,x.get('verdict'))]+=1
    if v=='right' and x.get('verdict') in ('moves','both'): print('  RIGHT', s, x)
print(sorted(c.items()))
print('all p2-3 verdicts',collections.Counter(x['verdict'] for x in t.values()))
