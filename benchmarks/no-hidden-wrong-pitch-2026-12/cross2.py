"""Cross-staff letter clash: two staves sounding the same letter at the same moment with different alterations."""
import json, sys, pickle, collections
import xml.etree.ElementTree as ET
from tools.omr.staged import bar_truth as bt
X=sys.argv[1]; V=pickle.load(open(sys.argv[2],'rb')); OUT=sys.argv[3]
root=ET.fromstring(open(X).read())
STEPS='CDEFGABC'
notes=[]  # (page,sys,cell, staff, t0,t1, letter_sounding, pc_sounding, rg, part)
for part in root.findall('part'):
    fifths=None; div=1
    for m in part.findall('measure'):
        for k in m.iter('fifths'): fifths=int(k.text)
        vo=collections.defaultdict(float)
        for el in m:
            if el.tag=='backup': continue
            if el.tag!='note': continue
            v=el.findtext('voice') or '1'
            q=bt._type_q(el.findtext('type') or '', len(el.findall('dot'))) if el.find('rest') is None or el.find('rest').get('measure')!='yes' else 0
            ch=el.find('chord') is not None
            if not ch: start=vo[v]
            else: start=vo.get(v+'_last',vo[v])
            if el.find('pitch') is not None and el.get('print-object')!='no':
                c=bt.cell_of_rg(el.get('rg'))
                p=el.find('pitch'); st='CDEFGAB'.index(p.findtext('step')); al=int(float(p.findtext('alter') or 0))
                pc=([0,2,4,5,7,9,11][st]+al)%12
                notes.append(dict(cell=c, t0=round(start,4), t1=round(start+q,4), letter=st, pc=pc, fifths=fifths, rg=el.get('rg'), part=part.get('id')))
            if not ch:
                vo[v+'_last']=vo[v]; vo[v]+=q
# reference fifths per system = most common fifths
bysys=collections.defaultdict(list)
for n in notes:
    if n['cell']: bysys[(n['cell'][0],n['cell'][1])].append(n)
res={}
for k,ns in bysys.items():
    ref=collections.Counter(n['fifths'] for n in ns).most_common(1)[0][0]
    for n in ns:
        d=(n['fifths']-ref) if n['fifths'] is not None and ref is not None else 0
        n['sl']=(n['letter']-4*d)%7; n['spc']=(n['pc']-7*d)%12
    bycell=collections.defaultdict(list)
    for n in ns:
        if n['fifths'] is None or (n['fifths']==0 and ref!=0): continue   # no key printed in a keyed movement: brass/timpani, crook unknown
        bycell[n['cell'][3]].append(n)
    for c,cn in bycell.items():
        for n in cn:
            clash=[m for m in cn if m['cell'][2]!=n['cell'][2] and m['sl']==n['sl'] and m['spc']!=n['spc'] and m['t0']<n['t1'] and n['t0']<m['t1']]
            agree=[m for m in cn if m['cell'][2]!=n['cell'][2] and m['sl']==n['sl'] and m['spc']==n['spc'] and m['t0']<n['t1'] and n['t0']<m['t1']]
            def signed(g):
                return any(v['quantity']=='accidental' and v['reason'] in ('printed_glyph','carried_in_bar') for v in V.get(g,[]))
            res[n['rg']]=dict(clash=len(clash), clash_signed=sum(signed(m['rg']) for m in clash), agree=len(agree), agree_signed=sum(signed(m['rg']) for m in agree),
                              clash_staves=len({m['cell'][2] for m in clash}), agree_staves=len({m['cell'][2] for m in agree}), own_signed=signed(n['rg']), d=n['fifths']-ref if n['fifths'] is not None else None)
json.dump(res,open(OUT,'w'))
print(len(res))
