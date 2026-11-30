import json
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261127-night/"
G={"brahms":[(1,"glyph/11/1/9/0/13"),(2,"glyph/11/1/10/1/3"),(8,"glyph/16/0/10/7/6"),(9,"glyph/16/1/12/0/9"),(10,"glyph/11/1/9/0/10"),(11,"glyph/16/0/10/2/5"),(12,"glyph/16/0/11/1/9")],
   "litolff":[(3,"glyph/10/1/6/11/3"),(4,"glyph/13/1/2/11/7"),(5,"glyph/13/1/6/9/11"),(6,"glyph/13/1/10/11/5"),(7,"glyph/6/1/9/11/1")]}
for pl,gl in G.items():
    gs={g:t for t,g in gl}
    cells={"/".join(g.split("/")[1:5]):t for t,g in gl}
    out={}
    for line in open(R+pl+"/observations.jsonl"):
        if '"notehead_stem_cross_ink"' in line or '"stem_slash"' in line:
            o=json.loads(line);s=o['subject']
            if o['quantity']=="notehead_stem_cross_ink" and s in gs:
                d=o['detail'];print(gs[s],"CROSS_INK",{k:d.get(k) for k in("left_share","right_share","angle_deg","elongation","fill","stem","left_px","right_px","ink_px")},json.dumps(d)[:300])
            elif o['quantity']=="stem_slash":
                q=s.split("/")
                if len(q)>=5 and "/".join(q[1:5]) in cells:
                    print(cells["/".join(q[1:5])],"STEM_SLASH",s,json.dumps(o['detail'])[:500])
    for line in open(R+pl+"/verdicts.jsonl"):
        if '"notehead_is_not_a_notehead"' in line:
            o=json.loads(line)
            if o['subject'] in gs:
                d=o.get('detail') or {}
                print(gs[o['subject']],"VERDICT-DETAIL",json.dumps({k:d.get(k) for k in("tremolo_slash_signal","ink_consult","class")})[:600])
