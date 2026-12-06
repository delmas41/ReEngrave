import json
d = json.load(open('out/lane-report/2383-r5b/read/work/litolff.on.gathered.record.json'))['record']
ids = {'obs:108221', 'obs:080489'}
for o in d['observations']:
    if o['id'] in ids:
        print(json.dumps(o)[:1800])
