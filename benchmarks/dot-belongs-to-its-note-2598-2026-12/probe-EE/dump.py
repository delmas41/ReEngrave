import json,pickle,re,collections,sys
import xml.etree.ElementTree as ET
A='/private/tmp/claude-501/s/856574397030/scratchpad'
R=json.load(open(A+'/probeEE_rows.json')); C=pickle.load(open(A+'/probeEE_cells.pkl','rb')); M=pickle.load(open(A+'/probeEE_meta.pkl','rb'))
FILES={}
for r in R: FILES.setdefault((r['plate'],r['page']),r['file'])
XML={}
def written(f,cell):
    if f not in XML: XML[f]=ET.parse(f).getroot()
    pref='glyph/%d/%d/%d/%d/'%cell
    out=[]
    for part in XML[f].iter('part'):
        for m in part.findall('measure'):
            if any((n.get('rg') or '').startswith(pref) for n in m.iter('note')):
                for el in m:
                    if el.tag=='note':
                        p=el.find('pitch'); r=el.find('rest')
                        out.append('%s%s%s%s %s%s %s'%('+' if el.find('chord') is not None else '', p.findtext('step') if p is not None else 'R', p.findtext('alter') or '' if p is not None else '', p.findtext('octave') if p is not None else '', el.findtext('type'), '.'*len(el.findall('dot')), (el.get('rg') or '').replace(pref,'#')))
                    elif el.tag=='backup': out.append('<<')
    return out
sel=[r for r in R if r['cls'] in ('lost-dot-only','dot lost+other value','dotted, other value','invented dot only','invented dot+other value')]
done=set()
for r in sel:
    key=(r['plate'],r['page'],r['system'],r['staff'],r['cell'])
    if key in done: continue
    done.add(key)
    path=M['REC'][(r['plate'],r['page'])]; res=C[path]
    cell=(r['page'],r['system'],r['staff'],r['cell'])
    pref='glyph/%d/%d/%d/%d/'%cell
    print('\n=====',r['plate'][:3],key[1:],r['where'],[(x['cls'],x['sub'],x['tq'],x['gq']) for x in sel if (x['plate'],x['page'],x['system'],x['staff'],x['cell'])==key])
    print('WRITTEN:',written(r['file'],cell))
    ob=collections.defaultdict(dict)
    for o in res['observations']:
        if o['subject'].startswith(pref):
            ob[o['subject']].setdefault(o['quantity'],o)
    vd=collections.defaultdict(dict)
    for v in res['verdicts']:
        if v['subject'].startswith(pref): vd[v['subject']][v['quantity']]=v
    for s in sorted(ob,key=lambda s:ob[s].get('glyph_box',{}).get('value',[0,9e9])[1] if 'glyph_box' in ob[s] else 9e9):
        o=ob[s]
        if 'glyph_box' not in o: continue
        g=o['glyph_box']['value']; cls=g[0]
        if not re.search(r'notehead|Dot|dot|rest|flag|stac',cls): continue
        v=vd.get(s,{})
        line='%s %s x%d-%d y%d-%d'%(s.split('/')[-1],cls,g[1],g[3],g[2],g[4])
        for q in ('duration','dot_role','notehead_is_not_a_notehead','stem_value','glyph_owner','pitch','rest_is_not_a_rest','articulation_owner'):
            if q in v:
                x=v[q]; val=x.get('value')
                if q=='duration' and isinstance(val,dict): val='b%s w%s d%s beam%s'%(val.get('beats'),val.get('written'),val.get('dots'),val.get('beam_levels'))
                if q=='pitch' and isinstance(val,dict): val=val.get('name',val.get('step'))
                if q in ('notehead_is_not_a_notehead','rest_is_not_a_rest') and x.get('outcome')!='decided': continue
                line+=' | %s=%s(%s %s)'%(q[:8],str(val)[:40],x.get('outcome'),x.get('reason'))
        if 'dot_stroke_ink' in o: line+=' | strk=%s'%o['dot_stroke_ink']['value']
        print(' ',line)
