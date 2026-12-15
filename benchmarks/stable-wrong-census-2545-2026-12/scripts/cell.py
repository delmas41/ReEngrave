"""python3 cell.py plate page sys staff cell [classfilter]  -- glyphs of a cell with their verdicts, and the written bar"""
import pickle, sys, json, re
import xml.etree.ElementTree as ET
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af1b59c68677641cc')
from tools.omr.staged import bar_truth as BT
W='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a421747247311f11b/out/2535/w/'
S='/private/tmp/claude-501/s/939606582134/scratchpad/w/'
plate=sys.argv[1]; key=tuple(map(int,sys.argv[2:6])); filt=sys.argv[6] if len(sys.argv)>6 else ''
byc,other=pickle.load(open(S+plate+'.pkl','rb'))
SKIP={'unison_voices','notehead_is_a_whole_rest','head_ink_is_a_rest','unboxed_ink_is_a_rest','stem_head_contact'}
def short(v):
    s=json.dumps(v,default=str); return s if len(s)<140 else s[:140]+'..'
cells=byc.get(key,{})
def gi(s): return int(s.split('/')[-1])
for s in sorted(cells,key=gi):
    rows=cells[s]
    box=[o for o in rows if o['_k']=='o' and o['quantity']=='glyph_box']
    if not box: continue
    b=box[0]; cls=b['value'][0]
    if filt and not re.search(filt,cls): continue
    print('%s %s %.2f %s'%(s.split('/')[-1],cls,b.get('score') or 0,b['value'][1:]))
    for o in rows:
        if o['_k']=='o' and o['quantity']=='glyph_box': continue
        if o['quantity'] in SKIP: continue
        if o['_k']=='o':
            print('    o %s %s %s'%(o['quantity'],short(o.get('value')),o.get('reader')))
        else:
            print('    %s %s %s %s %s [%s]'%(o['_k'],o['quantity'],o.get('outcome'),short(o.get('value')),o.get('reason'),o.get('decider')))
if '--xml' in sys.argv or True:
    xml=open(W+plate+'.base1.musicxml').read()
    root=ET.fromstring(xml)
    for part in root.iter('part'):
        for m in part.iter('measure'):
            hit=False
            for el in m.iter():
                rg=el.get('rg')
                if rg and rg.startswith('glyph/'):
                    p=tuple(map(int,rg.split('/')[1:5]))
                    if p==key: hit=True; break
                if rg and rg.startswith('cell/'):
                    p=tuple(map(int,rg.split('/')[1:5]))
                    if p==key: hit=True; break
            if hit:
                print('--- written part',part.get('id'),'bar',m.get('number'))
                for el in m:
                    if el.tag=='note':
                        pit=el.find('pitch'); r=el.find('rest')
                        nm=BT.pname(pit.findtext('step'),int(pit.findtext('octave')),int(float(pit.findtext('alter') or 0))) if pit is not None else ('REST'+('(bar)' if r is not None and r.get('measure')=='yes' else ''))
                        ties=[t.get('type') for t in el.iter('tied')]; sl=[(t.get('type'),t.get('number')) for t in el.iter('slur')]
                        col=el.get('color') or (el.find('notehead').get('color') if el.find('notehead') is not None else None)
                        print('  v%s %s%s %s dur=%s type=%s dots=%d tie=%s slur=%s col=%s rg=%s'%(el.findtext('voice'),'+' if el.find('chord') is not None else ' ',nm,'',el.findtext('duration'),el.findtext('type'),len(el.findall('dot')),ties,sl,col,el.get('rg')))
                    elif el.tag in ('backup','forward'):
                        print('  <%s %s>'%(el.tag,el.findtext('duration')))
                    elif el.tag=='direction':
                        print('  dir',ET.tostring(el,encoding='unicode')[:300].replace('\n',''))
                break
