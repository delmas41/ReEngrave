import json,pickle,sys
h17=json.load(open('../t486/h17.json')); by=pickle.load(open('../t486/by.pkl','rb'))
R={p:json.load(open('rp%d.json'%p)) for p in (2,3)}
def box(g): return [x for x in by[g] if x['quantity']=='glyph_box'][0]['detail']['bbox_page_px']
for n,h in enumerate(h17,1):
    p=h['page']; r=R[p]; hb=box(h['rg']); sp=15.75; cy=(hb[1]+hb[3])/2
    print('\n#%d %s %s truth %s got %s'%(n,h['where'],h['sub'],h['truth'],h['got']), 'head',[round(v) for v in hb])
    st=r['strokes']; held=set(r['held']); blk=set(r['blocked'])
    for s in st:
        x,y,w,hh=s['box']
        if x+w<=hb[0]+3 and x+w>hb[0]-2.7*sp and y<cy+3*sp and y+hh>cy-3*sp:
            fl=('HELD:'+r['owners'].get(str(s['i']),'?')) if s['i'] in held else ('REALHEAD' if s['i'] in blk else '')
            print('   s%d %s len%.1f box%s dx%.1f %s trace=%s touches=%s'%(s['i'],s['kind'],s['len'],[x,y,w,hh],(hb[0]-x-w)/sp,fl,r['trace'].get(str(s['i'])),[t[0] for t in s['touches']]))
    for c in r['found']:
        b=c['box']
        if b[2]<hb[0]+3 and b[2]>hb[0]-3*sp and b[1]<cy+3*sp and b[3]>cy-3*sp: print('   FOUND',c['type'],c['standing'],[round(v) for v in b],c.get('how'))
