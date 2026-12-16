import json,re,sys
def stats(tag,mv,lo=142,hi=145):
    r=json.load(open(f"{tag}.mvt{mv}.report.json")); s=json.load(open(f"{tag}.mvt{mv}.syms.json")); x=open(f"{tag}.mvt{mv}.musicxml").read()
    pn=s["part_names"]
    hosts=[h for h in s["hosts"] if h.get("page") is not None and lo<=h["page"]<=hi]
    notes=[h for h in hosts if h["kind"]!="rest"]
    parts=sorted({h["part"] for h in hosts})
    named=[p for p in parts if not str(pn.get(p,"")).startswith("Staff p")]
    nws=r["notes_not_written_by_system"]
    sni=sum((v.get("staff_not_identified",0)) for k,v in nws.items() if lo<=int(k.split("/")[0])<=hi)
    tot=sum(sum(v.values()) for k,v in nws.items() if lo<=int(k.split("/")[0])<=hi)
    print(tag,"mvt",mv,"| parts in file",len(re.findall("<score-part ",x)),"| parts on pp%d-%d"%(lo,hi),len(parts),"named",len(named),
          "| hosts",len(hosts),"notes(non-rest)",len(notes),"rests",len(hosts)-len(notes),"| notes_not_written pp: staff_not_identified",sni,"all reasons",tot,
          "| held_out_staves(file)",r["part_join"]["held_out_staves"],"| <time> in file",x.count("<time"),"| meters_not_read",str(r["meters_not_read"])[:200], "| part_names sample",[pn.get(p) for p in parts[:4]])


for t in ("off","on"):
    stats(t,2); stats(t,1,136,141)
