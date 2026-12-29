import sys,inspect,re; sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3ef491a58882827b')
from tools.omr.staged import gather as G, claim_order as C, page_pass as PP, arcs_system as A, adjudicate as D, header_ink as H
from tools.omr import direction_text as DT, hairpin_detection as HD
import tools.omr.staged.adjudicators.ownership as O
src=inspect.getsource(G.gather); L0=inspect.getsourcelines(G.gather)[1]
def ln(s): 
    i=src.index(s); return L0+src[:i].count('\n')
plan=[s if isinstance(s,str) else s[0] for s in PP.plan()] if not isinstance(PP.plan(),dict) else list(PP.plan())
R=[]
a,b,c,d,e=ln('detections = gather_detections('),ln('"gather_system_arcs")'),ln('"gather_wedge_boxes")'),ln('gather_cv_lines(log'),ln('_page_pass.run_page_pass(')
R.append(('1 boxes < slur trace < hairpin read < stems/beams < page pass',a<b<c<d<e,(a,b,c,d,e)))
R.append(('2 in the page pass words come after clef, key, meter, names',plan.index('gather_clef_pagewide')<plan.index('gather_key_object')<plan.index('gather_meter_object')<plan.index('gather_margin_labels')<plan.index('gather_direction_words'),plan.index('gather_direction_words')))
R.append(('3 heads, beams, slashes, second slur read follow, in that order',plan.index('file_one_claims')<plan.index('gather_beam_ink')<plan.index('gather_page_tremolo')<plan.index('gather_page_arcs'),''))
s=inspect.getsource(DT._blank_detections); R.append(('4 the word picture blanks every box but a span and an in-word dynamic','= 0' in s and s.count('continue')>=3 and 'kind == "span"' in s,inspect.getsourcelines(DT._blank_detections)[1]))
R.append(('5 hairpin picture blanks every small box',"SPAN_CLASSES" in inspect.getsource(HD.blank_point_detections),inspect.getsourcelines(HD.blank_point_detections)[1]))
R.append(('6 slur erase OFF by default',A.erase_enabled() is False,''))
ORD=[getattr(x,'quantity',None) or getattr(x,'name',None) or str(x) for x in D.ORDER]; ORD=[str(x) for x in ORD]
R.append(('7 length decided before the head-stem join; slash bound and curves named before both',ORD.index('tie_pair')<ORD.index('tremolo_binding')<ORD.index('duration')<ORD.index('head_stem'),(ORD.index('tremolo_binding'),ORD.index('duration'),ORD.index('head_stem'))))
f=inspect.getsource(C.findings); R.append(('8 the check defaults to CLAIM_ORDER, not flagged_order','CLAIM_ORDER if order is None' in f and 'flagged_order' not in f and 'flagged_order' not in inspect.getsource(C.check),''))
R.append(('9 the check never names the word read or the detector','direction_words' not in f and 'gather_direction_words' not in {c.reader for c in C.CLAIM_ORDER} and 'gather_detections' not in f,{c.reads for c in C.CLAIM_ORDER if c.name=='word'}))
g=inspect.getsource(O.adjudicate_accidental_owner); R.append(('10 the sign owner takes the shared (box) place, not the ink place','NOTEHEAD_STAFF_POSITION' in g and 'NOTEHEAD_STAFF_POSITION_INK' not in g,inspect.getsourcelines(O.adjudicate_accidental_owner)[1]))
t=inspect.getsource(G.gather_rhythm_marks); R.append(('11 flags are filed from detector boxes only','smufl_name' in t and 'binary' not in t.split('"""')[2],inspect.getsourcelines(G.gather_rhythm_marks)[1]))
R.append(('12 header read clef, key, then meter',H.enabled(),''))
for r in R: print(r)
