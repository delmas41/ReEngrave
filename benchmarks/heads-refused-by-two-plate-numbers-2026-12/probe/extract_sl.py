import json,sys,collections,statistics as st
d=sys.argv[1]; out=sys.argv[2]
gb={}; cs={}; ss={}; nn={}
for line in open(d+"/observations.jsonl"):
    o=json.loads(line); q=o["quantity"]
    if q=="glyph_box" and str(o["value"][0]).lower().startswith("notehead"): gb[o["subject"]]=o
    elif q=="cell_staff_space": cs[o["subject"]]=o["value"]
    elif q=="staff_spacing": ss[o["subject"]]=o["value"]
for line in open(d+"/verdicts.jsonl"):
    v=json.loads(line)
    if v.get("quantity")=="notehead_is_not_a_notehead": nn[v["subject"]]=v
rows=[]
for s,o in gb.items():
    p=s.split("/"); staff="staff/"+"/".join(p[1:4]); bp=o["detail"].get("bbox_page_px"); sp=ss.get(staff)
    v=nn.get(s); status=(v["reason"] if v and v.get("value") is True else ("kept" if v and v.get("value") is False else (v["outcome"] if v else "none")))
    rows.append(dict(subject=s,cls=o["value"][0],conf=o["score"],w_page_sp=((bp[2]-bp[0])/sp if bp and sp else None),h_page_sp=((bp[3]-bp[1])/sp if bp and sp else None),bbox_page=bp,staff_spacing=sp,status=status))
json.dump(rows,open(out,"w"))
c=collections.Counter(x["status"] for x in rows); print(sum(c.values()), {k:c[k] for k in ("kept","narrowed","too_narrow","is_a_dot")})
for stt in ("kept","too_narrow","is_a_dot"):
    ws=sorted(x["w_page_sp"] for x in rows if x["status"]==stt and x["w_page_sp"])
    if ws: print(stt,len(ws),"median %.2f q10 %.2f q90 %.2f"%(st.median(ws),ws[len(ws)//10],ws[9*len(ws)//10]))
print("spacing median", st.median([x["staff_spacing"] for x in rows if x["staff_spacing"]]))
