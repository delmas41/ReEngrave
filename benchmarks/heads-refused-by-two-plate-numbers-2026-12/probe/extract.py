import json,sys,collections,statistics as st
rec=sys.argv[1]; out=sys.argv[2]
r=json.load(open(rec))
obs=r["record"]["observations"]; vs=r["record"]["verdicts"]
gb={}; conf={}; cs={}; ss={}; hink={}
for o in obs:
    q=o["quantity"]; s=o["subject"]
    if q=="glyph_box": gb[s]=o
    elif q=="cell_staff_space": cs[s]=o["value"]
    elif q=="staff_spacing": ss[s]=o["value"]
    elif q=="head_ink": hink[s]=o
nn={}
for v in vs:
    if v["quantity"]=="notehead_is_not_a_notehead": nn[v["subject"]]=v
rows=[]
for s,o in gb.items():
    name=o["value"][0]
    if not str(name).lower().startswith("notehead"): continue
    p=s.split("/"); cell="cell/"+"/".join(p[1:5]); staff="staff/"+"/".join(p[1:4])
    w=o["value"][3]; h=o["value"][4]; bp=o["detail"].get("bbox_page_px")
    c=cs.get(cell); sp=ss.get(staff)
    v=nn.get(s)
    status = (v["reason"] if v and v.get("value") is True else ("kept" if v and v.get("value") is False else (v["outcome"] if v else "none")))
    hi=hink.get(s)
    rows.append(dict(subject=s,cls=name,conf=o["score"],w_can_sp=(w/c if c else None),h_can_sp=(h/c if c else None),
        w_page_sp=((bp[2]-bp[0])/sp if bp and sp else None), h_page_sp=((bp[3]-bp[1])/sp if bp and sp else None),
        bbox_page=bp, staff_spacing=sp, cell_space=c, status=status,
        head_ink=(hi["value"] if hi else None), oval_w=(hi["detail"].get("oval_width_sp") if hi else None)))
json.dump(rows,open(out,"w"))
cnt=collections.Counter(x["status"] for x in rows); print(cnt)
for stt in ("kept","too_narrow","is_a_dot"):
    ws=[x["w_page_sp"] for x in rows if x["status"]==stt and x["w_page_sp"]]
    wc=[x["w_can_sp"] for x in rows if x["status"]==stt and x["w_can_sp"]]
    if ws: print(stt,len(ws),"page median %.2f q10 %.2f q90 %.2f"%(st.median(ws),sorted(ws)[len(ws)//10],sorted(ws)[9*len(ws)//10]),"canon median %.2f"%st.median(wc))
print(collections.Counter(x["cls"] for x in rows if x["status"] in("too_narrow","is_a_dot")))
