import json
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261127-night/"
for pl,gs in (("litolff",["glyph/6/1/8/11/7","glyph/6/1/8/11/11","glyph/6/1/9/11/1"]),("brahms",["glyph/16/1/11/0/8","glyph/16/1/12/0/9"])):
    vv=[json.loads(l) for l in open(R+pl+"/verdicts.jsonl") if any(g in l for g in gs)]
    sup={v['supersedes'] for v in vv if v.get('supersedes')}
    for v in vv:
        if v['subject'] in gs and v['id'] not in sup and v['quantity'] in("duration","notehead_is_not_a_notehead","pitch"):
            print(pl,v['subject'],v['quantity'],v['outcome'],v['reason'],json.dumps(v['value'])[:90])
