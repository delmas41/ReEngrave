"""2.754: every far head on the 2753 extracts (12-30 gathers) read by this tree, switch off vs on. usage: dry.py SET"""
import sys,os,pickle,collections
S='/private/tmp/claude-501/s/856574397030/scratchpad/'; T=os.getcwd(); sys.path[:0]=[S+'probeEK']
src=open(S+'probeEK/base.py').read().replace("lg.derive_note_first_step=_spy","")
ns={'__name__':'b'}; sys.path.insert(0,S+'probeEI'); sys.path.insert(0,T); exec(src,ns)
FH,ME=ns['FH'],ns['ME']; assert FH.__file__.startswith(T),FH.__file__
E=FH.WHITE_INSIDE_HALF_ENV; n=sys.argv[1]; sys.argv=[sys.argv[0],n]
R={}
for f in [S+'probeEK/v4.%s.pkl'%n]:
    if os.path.exists(f): R={r['s']:r for r in pickle.load(open(f,'rb'))}
c=collections.Counter()
for nm,pub,pg,D,gray,ctx,jobs,heads in ns['pages']():
    for h in jobs:
        c['far']+=1; c['black']+=FH.head_kind(h['cls'])=='filled'
        hh=ctx.hollow_height_sp
        if hh is None or ctx.shape is None or FH.head_kind(h['cls'])!='filled' or ctx._half_note_by_white_inside(h['box'],h['global_lines'],hh) is None: continue
        os.environ.pop(E,None); a=ctx.read(h['subject'],h['box'],h['cls'],h['global_lines'])
        os.environ[E]='1'; b=ctx.read(h['subject'],h['box'],h['cls'],h['global_lines'])
        if b.get('white_inside'):
            x=R.get(h['subject'])
            print(pub,pg,h['subject'],x and x['where'],x and x['truth'],'his',x and x['his'],'off',a['pos'],'on',b['pos'],b['reason'][:70],b['white_inside'],'notn' if h['subject'] in D.notn else '',flush=True); c['fired']+=1; c['changed']+=a['pos']!=b['pos']
        else: assert a['pos']==b['pos'] and a['reason']==b['reason'],(h['subject'],a['reason'],b['reason'])
    print('PAGE',pub,pg,dict(c),'h_half',ctx.hollow_height_sp,flush=True)
