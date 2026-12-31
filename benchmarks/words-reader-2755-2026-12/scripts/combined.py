"""usage: combined.py NAME ARM : the rules together, through all five stages and the exporter, on last night's saved ON record (no page read; no pipeline code changed).
ARM control: the same rows taken out and filed again by the pipeline's own functions, no rule. ARM rules:
  1 the letter copier holds the whole barline's and the staff lines' ink (claim_readout's);
  2 the words of the earlier pages and `a 2` are known while the page is read (page_words.words_there with its `before`, no three-letter filter), and the fills use every gathered page's copies;
  3 a word's claim gives back a mark that begins under its letters' feet; the note marks are read again from the changed claims (and are told the words known by shape).
  4 the bar's own dynamic rule (adjudicators/text.adjudicate_dynamic, its `word_boxes`) hears those known words too, not only the direction-word rows; and a letter GATHER gave to a KNOWN word stays the word's
     (never the page reader's own guess that letters are a `tr` or a line of type: that took a real `ff`, Brahms p5 Violin 84).
  5 a dynamic that starts inside a known word and reaches out of it gives the word its own letters back and is what is left (the u of `piu` and an f were read as one `mf`).
Only quantities filed by the functions named are replaced: earlier claims made from the replaced dynamic reads stay as they were."""
import sys,os,re,json,pickle,glob,gzip,pathlib,time,numpy as np,cv2
for k in [k for k in os.environ if k.startswith('OMR_')]: del os.environ[k]
os.environ['OMR_SURYA_KEEP_ALIVE']='0'
A='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1230/allon/'
for kv in re.search(r'ON=\((.*)\)',open(A+'env.sh').read()).group(1).split(): k,v=kv.split('=',1); os.environ[k]=v
from tools.omr.staged import gather as G, letter_molds as LM, page_words as PW, dynamic_mark as DM, note_mark_ink as NM, cell_map as CM, record as R, lane_report as L, export as E, dynamic_page_read as DPR
from tools.omr.staged.record import Q,READERS,ABSTAIN
from tools.omr.staged.review import rerun as RR
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
n,arm=sys.argv[1:3]; RULES=arm=='rules'; t0=time.time()
ED='/Users/seanjohnson/Desktop/ReEngrave/library/editions'
PDF=ED+('/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf' if n.startswith('bra') else '/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf')
JUDGED={'bra01':[1],'bra35':[4,5],'bra78':[8],'bra1314':[14],'bra1819':[19],'bra2425':[25],'lit03':[1,2,3],'lit45':[5],'lit69':[7,8,9]}[n]
looks_all=[]
for f in sorted(glob.glob(P+n[:3]+'*.looks.pkl')): looks_all+=pickle.load(open(f,'rb'))
looks_all.sort(key=lambda l:l.page); mine=[l for l in looks_all if l.page in {q.page for q in pickle.load(open(P+n+'.looks.pkl','rb'))}]
rec=json.load(open(A+n+'.on.rec.json'))['record']; rec['verdicts']=[]
pg=lambda r:(r['subject'].split('/')+[''])[1]
JP={str(p) for p in JUDGED}
def out(r):
    d=r.get('detail') or {}; q=r['quantity']
    if q=='letter_mold_fill' and d.get('kind')!='players': return True
    if q=='dynamic_page_read' and r['reader']=='letter_molds': return True
    if pg(r) in JP and (q=='dynamic_page_read' or (q=='dynamic_in_a_gap' and r['reader']=='dynamic_mark')): return True
    if pg(r) in JP and (q=='note_mark' or (q=='claimed_area' and d.get('owner')==NM.OWNER)): return True
    return False
cnt={}
for k in('observations','abstentions'):
    for r in rec[k]:
        if out(r): cnt[r['quantity']]=cnt.get(r['quantity'],0)+1
    rec[k]=[r for r in rec[k] if not out(r)]
known={p:[] for p in JUDGED}; held_back={}
if RULES:
    twl=PW.the_words_letters
    def give_back(reads,letters,texts):
        out=[]; box={l['key']:l['bbox'] for l in letters}
        for r in reads:
            sp=r.get('spelling') or ''
            if r['kind']=='dynamic' and len(sp)>1 and r.get('bbox'):
                b=r['bbox']
                for t in texts:
                    if not t.get('text'): continue
                    k=t['bbox']; high=min(b[3],k[3])-max(b[1],k[1])
                    if high<.5*min(b[3]-b[1],k[3]-k[1]) or not(k[0]<b[0]<k[2]-.2*(b[2]-b[0]) and b[2]>k[2]): continue
                    left=[q for q in r['letters'] if q in box and (box[q][0]+box[q][2])/2<k[2]]; rest=[q for q in r['letters'] if q not in left]
                    if rest:
                        print('rule 5',t['text'],[round(v) for v in b],sp,'->',sp[1:],left,rest,flush=True)
                        out.append(dict(letters=left,bbox=[b[0],b[1],k[2],b[3]],place_bbox=[b[0],b[1],k[2],b[3]],kind='word',level='refused',why='a_letter_of_a_word_the_word_reader_read')) if left else None
                        nb=[max(k[2],min(box[q][0] for q in rest)),b[1],b[2],b[3]]; r=dict(r,spelling=sp[1:],letters=rest,bbox=nb,place_bbox=nb); break
            out.append(r)
        return twl(out,letters,texts)
    PW.the_words_letters=give_back
if RULES:
    for p in JUDGED:
        lk=[l for l in looks_all if l.page==p][0]; before=[l for l in looks_all if l.page<p]
        cs=PW.copies(before+[lk]); pats=PW.patterns(cs); forms=PW.printed_forms(cs)
        if pats: PW.guessed_words(lk,pats,forms); known[p]=[w for w in lk.alone]
        old=[r['detail']['bbox_page_px'] for r in rec['abstentions'] if pg(r)==str(p) and r['quantity']=='direction_word' and (r.get('detail') or {}).get('word_there')]
        held_back[p]=known[p]; known[p]=[w for w in known[p] if not any(PW.overlap(b,w.box)>.4 for b in old)]      # what the page knew by itself stays as it knew it (`sempre piu` known whole); words are only added
    # rule 3
    freed={}
    for l in open(P+'dot2.under.txt'):
        m=re.match(r'ON\s+(\S+) (\d+) .* freed (\[.*?\])',l)
        if m and m[1]==n: freed.setdefault(m[2],[]).append(json.loads(m[3]))
    ps={(pg(r),r['detail']['ordinal']):r['detail']['bbox_page_px'] for r in rec['observations'] if r['quantity']=='page_stroke' and (r['detail'] or {}).get('bbox_page_px')}
    for r in rec['observations']:
        d=r.get('detail') or {}; o=d.get('own_ink')
        if r['quantity']=='claimed_area' and d.get('source')=='direction_word' and isinstance(o,dict) and pg(r) in freed:
            keep=[i for i in o.get('page_strokes') or () if not any((lambda b:q[0]-2<=(b[0]+b[2])/2<=q[2]+2 and q[1]-2<=(b[1]+b[3])/2<=q[3]+2)(ps[(pg(r),i)]) for q in freed[pg(r)] if (pg(r),i) in ps)]
            if len(keep)<len(o['page_strokes']): print('given back',d.get('text'),set(o['page_strokes'])-set(keep)); o['page_strokes']=keep
if RULES:      # a claim the page made for a dynamic that read a known word's letters is not made any more
    def stale(r):
        d=r.get('detail') or {}; v=r.get('value')
        return r['quantity']=='claimed_area' and d.get('source')=='dynamic_letters' and pg(r) in JP and isinstance(v,list) and len(v)==4 and any(PW.overlap(v,w.box)>.3 for w in held_back.get(int(pg(r)),[]))
    gone=[r for r in rec['observations'] if stale(r)]; print('dynamic claims on known words not made',len(gone),[r['detail'].get('text') for r in gone]); ids={r['id'] for r in gone}
    rec['observations']=[r for r in rec['observations'] if r['id'] not in ids and not ids&set(r.get('basis') or ())]
log,_=RR.rebuild_gather(rec); del rec
staves={}
for r in [r for lk in mine for r in log.rows(Q.CELL_BOX,R.page(lk.page),scope=R.Scope.SELF_AND_DESCENDANTS)]:
    s=r.subject; staves.setdefault((s.page,s.system,s.staff),[]).append((s.cell,int(r.value[0]),int(r.value[2])))
for lk in looks_all:
    lk.held=[]; lk.keys={}; lk.spans={}
for lk in mine:
    ks=sorted(k for k in staves if k[0]==lk.page); assert len(ks)==len(lk.staves),(lk.page,len(ks),len(lk.staves))
    for s,k in zip(sorted(lk.staves,key=lambda s:s.index),ks): lk.keys[s.index]=(k[1],k[2]); lk.spans[s.index]=sorted(staves[k])
def letters_ink(lk,w):
    # a word known by its shape claims the ink of its letters: the connected pieces standing in its place, never one that begins under their feet (rule 3).
    # Tried and FAILED: handing its whole box on; it took the staccato under `pizz.`, Brahms p25 Violin 475
    im=lk.ink(); s=lk.scale; b=[v*s for v in w.box]; _n,_lab,st,c=cv2.connectedComponentsWithStats((im>PW._DARK).astype(np.uint8),8)
    q=[[int(t[0]),int(t[1]),int(t[0]+t[2]),int(t[1]+t[3])] for t,m in zip(st[1:],c[1:]) if b[0]-1<=m[0]<=b[2]+1 and b[1]-1<=m[1]<=b[3]+1 and t[3]<2.4*PW.NORM and t[4]>3]
    if not q: return []
    high=max(p[3]-p[1] for p in q); L=[p for p in q if 2*(p[3]-p[1])>=high]; feet=float(np.median([p[3] for p in L])); most=float(np.median([p[1] for p in L])); deep=[p for p in L if 4*(p[3]-feet)>feet-most]
    gap=lambda a,e:max(a[0]-e[2],e[0]-a[2],a[1]-e[3],e[1]-a[3],0)
    def under(p):
        a,e=sorted((p[2]-p[0],p[3]-p[1])); return p not in L and p[1]>=feet and (2*e<=3*a or all(gap(p,d)>=e for d in deep))
    return [[v/s for v in p] for p in q if not under(p)]
for p in JUDGED:
    lk=[l for l in looks_all if l.page==p][0]
    (pws,cells),=CM.load_prepared(PDF,[p],**({} if n.startswith('bra') else dict(root=pathlib.Path(P+'cellmaps/'+('probeEF/cellmaps' if p in (1,2,3,5,9) else 'probeEH/cm')))))
    for i,w in enumerate(known[p]):
        own=PW.owner_of(w,lk.staves); b=None if own is None else PW.bar_of(w,lk,own[0])
        if b is None: continue
        sy,st=lk.keys[own[0]]
        log.abstain(R.glyph(p,sy,st,b,90500+i),Q.DIRECTION_WORD,reader=READERS.PAGE_WORDS,frame='page',reason=ABSTAIN.NO_READING,page_readings=[w.read_as],word_there=w.text,readings=[],scope_languages=["German","Italian","Latin"],
                    bbox_page_px=[float(v) for v in w.box],x_center_page=(w.box[0]+w.box[2])/2,y_center_page=(w.box[1]+w.box[3])/2,x_page=int(w.box[0]),placement=own[1],n_components=1,page_staff_index=own[0])
    DM.file_page(log,p,DPR.gray_of(pws))
    if RULES:
        orig=NM.inputs_from_log
        def told(lg,q,_o=orig,_i=[(w,letters_ink(lk,w)) for w in held_back.get(p,[])]):
            i=_o(lg,q); i['areas']+=[dict(kind='word',box=[min(b[0] for b in t),min(b[1] for b in t),max(b[2] for b in t),max(b[3] for b in t)],text=w.text,how='ink',id='known%d'%j,ink=t) for j,(w,t) in enumerate(_i) if t]; return i
        NM.inputs_from_log=told
    NM.gather_note_marks(log,p,getattr(pws.page,'rgb',None),progress=True)
    if RULES: NM.inputs_from_log=orig
state=pickle.load(open(P+n+'.molds.pkl','rb'))
if RULES:
    K=dict(staff_line=1,barline=2)
    for look in state.pages:
        f=P+'canvas.%s.p%d.npz'%(n,look.page)
        if not os.path.exists(f): continue
        c=np.load(f); fam=np.where(c['incell'],c['fam'],c['afam'])|c['pfam']; line=((fam&3)>0)|c['staff']; ink=look.unpack('ink'); o=np.zeros(ink.shape,bool)
        h,w=min(ink.shape[0],line.shape[0]),min(ink.shape[1],line.shape[1]); o[:h,:w]=line[:h,:w]; look.held_bits=LM.pack(look.unpack('held')|(o&ink))
if not RULES:
    for lk in mine: lk.alone=[]; PW.words_there(lk)            # as wired today: the page alone; leaves lk.alone
else:
    for lk in mine: lk.alone=held_back.get(lk.page,[])
src=looks_all if RULES else mine; pool=PW.copies(src); PW.copies=lambda _l:pool
st=PW.State(pages=mine)
print('page word fills',G.gather_page_word_fills(log,st,state),'letter mold fills',G.gather_letter_mold_fills(log,state),'taken out',cnt,flush=True)
if RULES:
    from types import SimpleNamespace as NS
    from tools.omr.staged import adjudicate as AJ
    heard={}
    for p in JUDGED:
        lk=[l for l in looks_all if l.page==p][0]
        for w in held_back.get(p,[]):
            own=PW.owner_of(w,lk.staves)
            if own is not None: heard.setdefault((p,lk.keys[own[0]][0]),[]).append(NS(value=w.text,detail=dict(bbox_page_px=[float(v) for v in w.box])))
    EV=AJ.Evidence; orows=EV.rows; used=[0]
    def rows(self,q,*a,**k):
        r=orows(self,q,*a,**k); f=sys._getframe(1); s=k.get('subject')
        if q==Q.DIRECTION_WORD and s is not None and 'word_letter_on' in f.f_code.co_varnames: more=heard.get((s.page,s.system),[]); used[0]+=len(more); return list(r)+more
        return r
    EV.rows=rows
    from tools.omr.staged.adjudicators import text as TX
    given={k for p in JUDGED for r in log.rows(Q.DYNAMIC_PAGE_READ,R.page(p),scope=R.Scope.SELF_AND_DESCENDANTS) if (r.detail or {}).get('kind')=='word' and r.detail.get('why')=='a_letter_of_a_word_the_word_reader_read' for k in r.detail.get('letters') or ()}
    oink=TX._ink_is_the_words; kept_out=set()
    def ink_is(ev,row,group,boxes):                       # a letter GATHER gave to a word stays the word's, when one unread box sends its bar back to the letter boxes
        if row.subject.to_key() in given: kept_out.add(row.subject.to_key()); return True
        return oink(ev,row,group,boxes)
    TX._ink_is_the_words=ink_is
RR.run_stages(log); print('rule 4 word boxes handed on',used[0] if RULES else None,'letters kept the word\'s',len(kept_out) if RULES else None); res={'record':log.to_json(),'summary':log.summary()}; del log
with L.traced_export(): xml,rep=E.to_musicxml(res)
pathlib.Path(P+'combined.%s.%s.musicxml'%(n,arm)).write_text(xml)
json.dump({k:[r for r in res['record'][k] if r['quantity'] in('letter_mold_fill','dynamic_page_read','note_mark','dynamic','direction','direction_word')] for k in('observations','abstentions','verdicts')},gzip.open(P+'combined.%s.%s.json.gz'%(n,arm),'wt'),default=str)
print('done',n,arm,round(time.time()-t0),'s')
