"""usage: show.py PLATE CLS [side]"""
import json,sys
pl,cls=sys.argv[1:3]; side=sys.argv[3] if len(sys.argv)>3 else "lost"
L=json.load(open("/private/tmp/claude-501/scr/classified-%s.json"%pl))
for r in L:
    if r["cls"]!=cls or r["side"]!=side: continue
    t=" ; ".join("%s:%s>%s"%(q,a.replace("decided/","d/").replace("abstained/","a/").replace("narrowed/","n/"),b.replace("decided/","d/").replace("abstained/","a/").replace("narrowed/","n/")) for q,a,b in r["trans"])
    print(r["rg"],r["page"],r["value"],"|",r.get("other_kinds"),"|",t[:300])
