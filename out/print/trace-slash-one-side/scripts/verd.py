import json
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261127-night/"
G={"brahms":["glyph/11/1/9/0/13","glyph/11/1/10/1/3","glyph/16/0/10/7/6","glyph/16/1/12/0/9","glyph/11/1/9/0/10","glyph/16/0/10/2/5","glyph/16/0/11/1/9"],"litolff":["glyph/10/1/6/11/3","glyph/13/1/2/11/7","glyph/13/1/6/9/11","glyph/13/1/10/11/5","glyph/6/1/9/11/1"]}
for pl,gs in G.items():
    for line in open(R+pl+"/verdicts.jsonl"):
        if not any(g in line for g in gs): continue
        o=json.loads(line)
        if o.get('subject') in gs:
            for k in("considered","correlated","basis"):o.pop(k,None)
            print(pl,json.dumps(o)[:380])
