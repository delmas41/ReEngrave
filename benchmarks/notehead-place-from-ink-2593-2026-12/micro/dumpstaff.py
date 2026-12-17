import json,sys
out={}
for plate in ('litolff','brahms'):
    r=json.load(open(f'/private/tmp/claude-501/s/939606582134/scratchpad/read3/on/{plate}.on.gathered.record.json'))
    o=r['record']['observations']
    st={}
    for x in o:
        if x['quantity'] in ('staff_lines','staff_skew','staff_extent','staff_spacing'):
            st.setdefault(x['subject'],{})[x['quantity']]=[x['value'],x.get('detail')]
    # notehead staff position rows, for the detail
    nh={x['subject']:[x['value'],x.get('detail')] for x in o if x['quantity']=='notehead_staff_position'}
    gb={x['subject']:[x['value'],x.get('detail')] for x in o if x['quantity']=='glyph_box'}
    out[plate]={'staff':st,'nsp':nh,'glyph_box':gb}
    print(plate, len(st), sorted(st)[:8], len(nh), len(gb))
json.dump(out,open('staffs.json','w'))
