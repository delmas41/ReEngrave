import json, collections, pickle
D='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261213-night/litolff-keyed/a273c3771687/'
by=collections.defaultdict(list)
for f in ('observations','abstentions','verdicts'):
    for line in open(D+f+'.jsonl'):
        r=json.loads(line); r['_t']=f[0]
        by[r['subject']].append(r)
pickle.dump(dict(by),open('by.pkl','wb'))
print(len(by))
