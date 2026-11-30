import json,collections
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261127-night/"
G={"brahms":[(1,"glyph/11/1/9/0/13"),(2,"glyph/11/1/10/1/3"),(8,"glyph/16/0/10/7/6"),(9,"glyph/16/1/12/0/9"),(10,"glyph/11/1/9/0/10"),(11,"glyph/16/0/10/2/5"),(12,"glyph/16/0/11/1/9")],
   "litolff":[(3,"glyph/10/1/6/11/3"),(4,"glyph/13/1/2/11/7"),(5,"glyph/13/1/6/9/11"),(6,"glyph/13/1/10/11/5"),(7,"glyph/6/1/9/11/1")]}
for pl,gl in G.items():
    gs={g:t for t,g in gl}
    rows=collections.defaultdict(list)
    for line in open(R+pl+"/observations.jsonl"):
        i=line.find('"subject": "')
        s=line[i+12:i+45].split('"')[0]
        if s in gs:
            o=json.loads(line)
            if o['quantity'] in("glyph_conf","glyph_strokes"): continue
            rows[gs[s]].append((o['quantity'],o['reader'],json.dumps(o['value'])[:80],json.dumps(o.get('detail'))[:260]))
    for t in sorted(rows):
        print("== tile",t)
        for r in rows[t]: print("  ",r)
