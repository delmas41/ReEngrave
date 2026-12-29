"""score one written file; every pitch item linked to its written glyph (rg) by onset + pitch in his bar box."""
import sys,os,json,re,importlib.util,types,collections
sys.path.insert(0,os.getcwd())
L='/private/tmp/claude-501/s/939606582134/scratchpad/l2720/'
import tools.omr.staged.bar_truth as B0
src=open(B0.__file__).read()
a='natural=False, flag=fl)'; assert src.count(a)==2 or src.count(a)==1, src.count(a)
i=src.index('pit = dict(step'); j=src.index(a,i); src=src[:j]+'natural=False, flag=fl, rg=el.get("rg"), sign=el.findtext("accidental"))'+src[j+len(a):]
b='            for p in e["pitches"]:\n                nm = pname(p["step"], p["octave"], p["alter"])\n'; assert src.count(b)==1
src=src.replace(b,b+'                (p.get("rg") and RG.setdefault((CUR[0], t, nm), p.get("rg"))); SG[p.get("rg")] = p.get("sign")\n')
c='            score_bar(parse_bar(b["events"]), got'; assert src.count(c)==1
src=src.replace(c,'            CUR[0] = (page, pl["system"], pl["staff"], pl["cell"])\n'+c)
B=types.ModuleType('tools.omr.staged.bar_truth_rg'); B.__package__='tools.omr.staged'; B.__file__=B0.__file__; B.RG={}; B.SG={}; B.CUR=[None]
sys.modules['tools.omr.staged.bar_truth_rg']=B
exec(compile(src,'bt_rg','exec'),B.__dict__)
PL={'bra':'brahms','lit':'litolff-fullsize'}
def score(x,xml,rec=None):
    B.RG.clear(); B.SG.clear(); r=B.score_file(open(xml).read(),PL[x[:3]],[int(x.split('.p')[1])],record=rec)
    for it in r['items']:
        if it['kind'] in('pitch','value','extra') :
            t=it.get('wt') if it.get('wt') is not None else it.get('t')
            it['rg']=None
            if it['kind']!='value' and it['got'] and it['got'] not in('a rest','rest'): it['rg']=B.RG.get(((it['page'],it['system'],it['staff'],it['cell']),round(t,4),it['got']))
    r['signs']=dict(B.SG); return r
if __name__=='__main__':
    x,xml=sys.argv[1:3]; r=score(x,xml,sys.argv[3] if len(sys.argv)>3 else None)
    C=collections.Counter((i['kind'],i['verdict']) for i in r['items']); print(C); P=[i for i in r['items'] if i['kind']=='pitch' and i['verdict']!='unread']; print('linked',sum(1 for p in P if p['rg']),'of',len(P),r['covered'],r['paired_by'],r['cuts'][:2])
    print(json.dumps([i for i in r['items'] if i['kind']=='pitch'][:2]))
