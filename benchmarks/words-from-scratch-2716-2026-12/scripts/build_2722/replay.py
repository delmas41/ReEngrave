"""ROADMAP 2.722: one saved page gather (12-26 night slice), its word rows taken out and read again by the BUILT reader through its real stage functions, then decided
and exported on this tree. The words' ink claims are the slice's own (the claim effect is the real page read's to show). usage: replay.py bra|lit PAGE off|on OUTDIR"""
import sys,os,json,gzip,pathlib,pickle,glob,time
for k in [k for k in os.environ if k.startswith('OMR_')]: del os.environ[k]
os.environ['OMR_SURYA_KEEP_ALIVE']='0'; os.environ['OMR_NOTE_MARKS_BY_INK']='0'      # the slices hold no 2.719 rows
pl,p,arm,out=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4]
if arm=='on': os.environ['OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE']='1'
from tools.omr.staged import lane_report as L, export as E, gather as G, page_words as PW, cell_map as CM
from tools.omr.staged.pipeline import prepare_pages
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.record import Q,READERS,Subject
from tools.omr.staged import record as R
S='/private/tmp/claude-501/s/939606582134/scratchpad'; MY='/private/tmp/claude-501/s/856574397030/scratchpad/l2722'; ED='/Users/seanjohnson/Desktop/ReEngrave/library/editions'
PDF={'lit':ED+'/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf','bra':ED+'/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf'}
def upgrade(k):
    """A look saved before the glued dynamic was cut off its word, brought to today's form."""
    k.held=getattr(k,'held',[]); k.alone=[]; k.own_copies=None; im=k.ink()
    for w in k.sure:
        own=PW.without_the_dynamic(im,k.scale,w.read_as,w.words[0],w.box) if len(w.words)==1 else w.box
        w.shared=len(w.words)==1 and PW.fold(w.read_as)!=w.words[0] and own==w.box; w.box=own
    return k
t0=time.time(); stem=f'{out}/{pl}.p{p}.{arm}'
if os.path.exists(stem+'.musicxml'): sys.exit(0)
f=f'{S}/l2710r2/slices/{pl}.p{p}.slice.json.gz'; rec=json.loads(gzip.decompress(pathlib.Path(f).read_bytes())); rec=rec.get('record',rec); rec['verdicts']=[]
okr,okq=READERS.all(),Q.all()
for k in ('observations','abstentions'): rec[k]=[o for o in rec.get(k,[]) if o.get('reader') in okr and o.get('quantity') in okq]
# both arms read the dynamics again with `dynamic_mark` (the slices hold an older reader's), so the arms differ by the words alone
word=lambda o:(arm=='on' and (o['quantity']==Q.DIRECTION_WORD or (o['quantity']==Q.LETTER_MOLD_FILL and (o.get('detail') or {}).get('kind')=='word'))) or (o['quantity']==Q.DYNAMIC_PAGE_READ and o['reader'] in (READERS.DYNAMIC_MARK,READERS.DYNAMIC_PAGE_READ))
gone={o['id'] for k in ('observations','abstentions') for o in rec[k] if word(o)}
def scrub(v):
    if isinstance(v,dict): return {k:scrub(x) for k,x in v.items() if not (isinstance(x,str) and x in gone)}
    if isinstance(v,(list,tuple)): return [scrub(x) for x in v if not (isinstance(x,str) and x in gone)]
    return v
for k in ('observations','abstentions'): rec[k]=[dict(o,detail=scrub(o.get('detail') or {}),basis=scrub(o.get('basis') or [])) for o in rec[k] if not word(o)]
log,_=RR.rebuild_gather(rec); del rec
if True:
    try: (pws,cells),=CM.load_prepared(PDF[pl],[p])
    except CM.CellMapError: (pws,cells),=list(prepare_pages(PDF[pl],[p],dpi=600))
    local={}; n={}
    for s in sorted(pws.staves,key=lambda s:s.top_y): local[s.staff_index]=(s.system_index,n.get(s.system_index,0)); n[s.system_index]=n.get(s.system_index,0)+1
    if arm=='on': G.gather_direction_words(log,pws,cells,local,{})
    from tools.omr.staged import dynamic_mark as DMK,dynamic_page_read as DPR
    DMK.file_page(log,p,DPR.gray_of(pws))                                  # the dynamics are read after the words and look at them
    if arm=='on': looks=[upgrade(lk) for lk in (pickle.load(open(q,'rb')) for q in sorted(glob.glob(f'{MY}/r2/mac.{pl}.p*.look.pkl'))) if lk and lk.page!=p]       # the movement's other pages, saved readings
    if arm=='on': allc=PW.copies(looks+[pws.page_words_look]); PW.copies=lambda _l:allc
    if arm=='on': print('fills',G.gather_page_word_fills(log,PW.State([pws.page_words_look]),None,progress=True),flush=True)
RR.run_stages(log); res={'record':log.to_json(),'summary':log.summary()}; del log
with L.traced_export(): xml,rep=E.to_musicxml(res)
pathlib.Path(stem+'.musicxml').write_text(xml); pathlib.Path(stem+'.report.json').write_text(json.dumps(rep,default=str)); print('done',stem,round(time.time()-t0),'s',flush=True)
