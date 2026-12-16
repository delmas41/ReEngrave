import json,mmap,sys,re,collections
D='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/'
def stream(m,key):
    i=m.find(b'"%s":['%key)
    pos=i+len(key)+4
    dec=json.JSONDecoder()
    n=m.size()
    while True:
        while m[pos:pos+1] in (b',',b' ',b'\n'): pos+=1
        if m[pos:pos+1]==b']': return
        W=1<<16
        while True:
            s=m[pos:pos+W].decode('utf-8','ignore')
            try:
                o,e=dec.raw_decode(s); break
            except json.JSONDecodeError:
                if pos+W>=n: raise
                W*=2
        pos+=len(s[:e].encode('utf-8'))
        yield o
def run(name,fn,out):
    fh=open(D+fn,'rb'); m=mmap.mmap(fh.fileno(),0,access=mmap.ACCESS_READ)
    st=collections.defaultdict(lambda:{'glyphs':{}, 'markers':[], 'ver':{}})
    sysd=collections.defaultdict(dict)
    cellsp={}
    for o in stream(m,b'observations'):
        s=o['subject']; q=o['quantity']
        if s.startswith('glyph/'):
            parts=s.split('/')
            if len(parts)==6 and parts[4]=='0' and q in('glyph_box','notehead_class','glyph_ladder'):
                k='staff/%s/%s/%s'%tuple(parts[1:4])
                g=st[k]['glyphs'].setdefault(parts[5],{})
                if q=='glyph_box':
                    g['box']=o['value']; g['score']=o['score']; g['cat']=o['detail'].get('category'); g['bbox']=o['detail'].get('bbox_page_px')
                elif q=='notehead_class': g['nhc']=o['value']
        elif s.startswith('staff/'):
            if q=='keysig_marker':
                st[s]['markers'].append({'id':o['id'],'v':o['value'],'score':o['score'],'d':o['detail']})
            elif q in('staff_spacing','staff_extent','staff_lines','margin_label','staff_ordinal','staff_skew'):
                st[s].setdefault(q,[]).append(o['value'])
        elif s.startswith('cell/') and q=='cell_staff_space':
            parts=s.split('/')
            if parts[-1]=='0': cellsp['staff/%s/%s/%s'%tuple(parts[1:4])]=o['value']
    for v in stream(m,b'verdicts'):
        s=v['subject']; q=v['quantity']
        if s.startswith('staff/') and q in('clef','key_signature','instrument','slot_index','staff_ordinal','part_name'):
            st[s]['ver'][q]={k:v.get(k) for k in('outcome','value','reason','decider','detail','used','candidates')}
        elif s.startswith('system/') or (q in('system_key','meter') ):
            sysd[s][q]={k:v.get(k) for k in('outcome','value','reason','detail')}
    out_d={'staves':{k:dict(v,cellsp=cellsp.get(k)) for k,v in st.items() if k.count('/')==3},'systems':sysd}
    json.dump(out_d,open(out,'w'))
    print(name,len(out_d['staves']),len(sysd))
if __name__=='__main__':
    run(sys.argv[1],sys.argv[2],sys.argv[3])
