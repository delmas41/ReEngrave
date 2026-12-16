import pickle,collections
rows=pickle.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/2542/rows.pkl','rb'))
def key(s): return tuple(int(x) for x in s.split('/')[1:])
def staves(rows):
    st={}
    for r in rows:
        if r['subject'].startswith('staff/') and r['_k']=='observations':
            s=r['subject']; d=st.setdefault(s,{})
            if r['quantity']=='staff_extent': d['ext']=r['value']
            if r['quantity']=='staff_lines': d['lines']=r['value']
            if r['quantity']=='staff_spacing': d['sp']=r['value']
    sy=collections.defaultdict(list)
    for s,d in st.items():
        k=key(s); sy[(k[0],k[1])].append((k[2],s,d))
    out={}
    for k,v in sy.items():
        v.sort()
        xs=sorted(d['ext'][0] for _,_,d in v); xr=xs[len(xs)//2]
        out[k]=[dict(subject=s,i=i,x0=d['ext'][0],xref=xr,top=d['lines'][0],bot=d['lines'][4],sp=d['sp'],ext=d['ext']) for i,s,d in v]
    return out
