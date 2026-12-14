import json,collections,re,csv,pickle
R=json.load(open('off.gathered.json'))['record']
S=json.load(open('off.symbols.json'))
by=collections.defaultdict(list)
for o in R['observations']: by[o['subject']].append(o)
vby=collections.defaultdict(list)
for v in R['verdicts']: vby[v['subject']].append(v)
aby=collections.defaultdict(list)
for a in R['abstentions']: aby[a['subject']].append(a)
pickle.dump((dict(by),dict(vby),dict(aby)),open('idx.pkl','wb'))
