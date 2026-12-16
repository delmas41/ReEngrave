from emu import *
out={}
def grab(cell,key):
    e=ev[cell]['value']['events']; p=cell.split('/')[1:]; staff='staff/'+'/'.join(p[:3])
    gl=sorted({g for x in e for g in x['glyphs']})
    d=dict(cell=cell,staff=staff,spacing=sp[staff],events=[{'glyphs':x['glyphs'],'x':str(x['x']),'kind':x['kind'],'unison':x.get('unison')} for x in e],glyphs={})
    for g in gl:
        s=gs(cell,g); b=box[s]; bb=b['detail']['bbox_page_px']
        sdr=sd.get(s); du=dur.get(s); o=own.get(s)
        d['glyphs'][str(g)]=dict(cls=b['value'][0],box=[float(v) for v in b['value'][1:]] if False else b['value'][1:],bbox_page=[float(v) for v in bb],
            direction=sdr['value'] if sdr and sdr['outcome']=='decided' else None,
            duration=(du['value']['beats'] if du and du['outcome']=='decided' and isinstance(du['value'],dict) else None),
            dur_reason=du and du['reason'],
            owner=o['value'] if o and o['outcome']=='decided' else None, owner_reason=o and o['reason'])
    m=[r for r in K['meter']]
    out[key]=d
grab('cell/2/1/6/9','timpani_43_litolff_p2_s1_st6_c9')
grab('cell/12/1/0/9','flute_litolff_p12_s1_st0_c9')
grab('cell/7/0/8/12','violin_litolff_p7_s0_st8_c12')
json.dump(out,open('/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aa01d195eebb42c4f/tools/omr/tests/data_neighbour_head_not_a_voice_2_562.json','w'),indent=1,default=str)
for k,v in out.items():
    print(k,v['events']); 
    for g,x in v['glyphs'].items(): print(' ',g,x['cls'],x['direction'],x['duration'],x['owner'],x['bbox_page'][:1])
