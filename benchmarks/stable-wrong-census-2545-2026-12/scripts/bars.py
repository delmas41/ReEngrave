import json,sys,collections
import xml.etree.ElementTree as ET
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af1b59c68677641cc')
from tools.omr.staged import bar_truth as BT
W='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a421747247311f11b/out/2535/w/'
S='/private/tmp/claude-501/s/939606582134/scratchpad/w/'
items=json.load(open(S+'stable99.json'))
ids=set(map(int,sys.argv[1].split(','))) if len(sys.argv)>1 else None
truth={}
for pl in ('litolff','brahms'):
    for (p,pg),bars in BT.load_truth(pl).items():
        for b in bars:
            q=b['place']; truth[(pl,pg,q['system'],q['staff'],q['cell'])]=b
xmls={pl:ET.fromstring(open(W+pl+'.base1.musicxml').read()) for pl in ('litolff','brahms')}
def written(pl,key):
    root=xmls[pl]
    for part in root.iter('part'):
        for m in part.iter('measure'):
            for el in m.iter():
                rg=el.get('rg')
                if rg and (rg.startswith('glyph/') or rg.startswith('cell/')) and tuple(map(int,rg.split('/')[1:5]))==key:
                    out=[]
                    for el in m:
                        if el.tag=='note':
                            pit=el.find('pitch'); r=el.find('rest')
                            nm=BT.pname(pit.findtext('step'),int(pit.findtext('octave')),int(float(pit.findtext('alter') or 0))) if pit is not None else ('r' if r.get('measure')!='yes' else 'R')
                            t=el.findtext('type') or ''; t={'eighth':'8','quarter':'4','half':'2','whole':'1','16th':'16'}.get(t,t)
                            ti='~' if any(x.get('type')=='start' for x in el.iter('tied')) else ''
                            c='*' if 'color="#1F6FEB"' in ET.tostring(el,encoding='unicode') else ''
                            out.append(('+' if el.find('chord') is not None else ' ')+'v'+(el.findtext('voice') or '?')+':'+nm+'/'+t+'.'*len(el.findall('dot'))+ti+c)
                        elif el.tag=='backup': out.append(' |BK')
                    red=[w.text for w in m.iter('words') if (w.get('color') or '').upper()=='#D00000']
                    return part.get('id')+' '+m.get('number')+' '+''.join(out)+('  RED:'+';'.join(red) if red else '')
    return None
seen=set()
for it in items:
    if ids and it['id'] not in ids: continue
    k=(it['plate'],it['page'],it['system'],it['staff'],it['cell'])
    if k in seen:
        print('   #%d %s | %s | T %s G %s %s'%(it['id'],it['kind'],it['sub'],it['truth'],it['got'],it['flag'])); continue
    seen.add(k)
    t=truth.get(k)
    print('=== #%d %s p%d %s'%(it['id'],it['plate'][0],it['page'],it['where']))
    print('   TRUTH:',t['events'] if t else None,'| marks:',t['marks'] if t else None, '| note:',(t.get('note') or '')[:120] if t else '')
    print('   WROTE:',written(it['plate'],k[1:]))
    print('   #%d %s | %s | T %s G %s %s'%(it['id'],it['kind'],it['sub'],it['truth'],it['got'],it['flag']))
