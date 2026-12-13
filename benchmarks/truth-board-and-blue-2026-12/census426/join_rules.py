"""Join the blue host rows of the whole-movement symbols.json (page, glyph id, box) to the rule written on the exported MusicXML note.
python3 join_rules.py PLATE  -> joined_PLATE.json   (read-only; validates by pitch+type)"""
import json, sys, collections
import xml.etree.ElementTree as ET
B="/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1210/night/compare/"
BLUE="#1F6FEB"
plate=sys.argv[1]
xmlf={"litolff":"beethoven5-litolff","brahms":"brahms1-breitkopf"}[plate]
def g1(el):
    for o in el.iter("other-notation"):
        t=o.text or ""
        if t.startswith("reengrave:guessed"): return json.loads(t[17:].strip())
root=ET.parse(B+xmlf+".musicxml").getroot()
xml=collections.defaultdict(list)
for part in root.iter("part"):
    for m in part.iter("measure"):
        for n in m.findall("note"):
            if n.get("color")!=BLUE: continue
            r=n.find("rest") is not None
            if r: pitch=None
            else:
                p=n.find("pitch"); pitch=p.find("step").text+p.find("octave").text
            t=n.find("type"); g=g1(n)
            xml[(part.get("id"),m.get("number"),"rest" if r else "note")].append(dict(pitch=pitch,type=t.text if t is not None else None,rule=(g or {}).get("rule"),qty=(g or {}).get("quantity"),stage=(g or {}).get("stage"),cands=(g or {}).get("candidates")))
d=json.load(open(B+"rank/%s.tag-all.symbols.json"%plate))
hosts=[h for h in d["hosts"] if h.get("blue")]
byk=collections.defaultdict(list)
for h in hosts: byk[(h["part"],h["measure"],h["kind"])].append(h)
out=[];bad=0;unm=0
for k,hs in byk.items():
    xs=xml.get(k,[])
    for i,h in enumerate(hs):
        x=xs[i] if i<len(xs) else None
        if x is None: unm+=1; out.append(dict(h,rule=None)); continue
        out.append(dict(h,xpitch=x["pitch"],xtype=x["type"],rule=x["rule"],qty=x["qty"],stage=x["stage"],cands=x["cands"]))
print(plate,"hosts blue",len(hosts),"xml blue",sum(len(v) for v in xml.values()),"unmatched hosts",unm, "keysets differ", len(set(xml)-set(byk)))
json.dump(out,open("joined_%s.json"%plate,"w"))
