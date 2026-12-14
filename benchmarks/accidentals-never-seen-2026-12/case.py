import pickle,json,collections,sys
by=pickle.load(open('by.pkl','rb'))
rows=json.load(open('rows.json'))
H=[r for r in rows if r.get('cls')=='accidental' and r['nflag']=='plain' and not r['red_bar']]
def box(g):
    b=[x for x in by.get(g,[]) if x['quantity']=='glyph_box']
    return b[0]['detail']['bbox_page_px'] if b else None
PS={p:{r['detail']['ordinal']:r for r in by['page/%d'%p] if r['quantity']=='page_stroke'} for p in (2,3)}
CL={p:[r for r in by['page/%d'%p] if r['quantity']=='claimed_area'] for p in (2,3)}
GB={p:[(s,x) for s,v in by.items() if s.startswith('glyph/%d/'%p) for x in v if x['quantity']=='glyph_box'] for p in (2,3)}
def inter(a,b): return not(a[2]<=b[0] or b[2]<=a[0] or a[3]<=b[1] or b[3]<=a[1])
out=[]
for r in H:
    g=r['rg']; p=r['page']; hb=box(g); sp=15.75
    cy=(hb[1]+hb[3])/2
    reg=[hb[0]-4*sp, cy-3*sp, hb[0]+2, cy+3*sp]
    print('\n##',r['where'],r['sub'],'truth',r['truth'],'got',r['got'],g,'hb',[round(v) for v in hb])
    for o,s in sorted(PS[p].items()):
        b=s['detail']['bbox_page_px']
        if inter(b,reg) and b[2]<=hb[0]+4:
            holders=[(c['detail'].get('owner'),c['value'] if isinstance(c.get('value'),str) else '') for c in CL[p] if o in (c['detail'].get('page_strokes') or [])]
            print('  stroke',o,s['value'],'len%.1f'%s['detail'].get('length_spaces',-1),'box',[round(v) for v in b],'dx%.1fsp'%((hb[0]-b[2])/sp),'holders',holders)
    for s,x in GB[p]:
        b=x['detail']['bbox_page_px']
        if s!=g and inter(b,reg) and b[2]<=hb[0]+8 and x['detail']['category'] not in ('notehead',):
            print('  detbox',s,x['value'][0] if isinstance(x['value'],list) else x['value'],x['detail']['category'],[round(v) for v in b])
    for c in CL[p]:
        if c['detail'].get('owner')=='accidental_ink' and inter(c['detail'].get('area') or c['detail'].get('extent'),reg): print('  ACCID_INK claim',c['detail'].get('kind'),c['detail'].get('source'),c['detail'].get('area') or c['detail'].get('extent'),c['detail'].get('owner_glyph'))
