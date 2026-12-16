import sys,unittest,os
sys.path.insert(0,'.')
from tools.omr.staged.adjudicators import rhythm
from tools.omr.staged.record import Outcome
import tools.omr.tests.test_neighbour_head_not_a_voice_2_562 as T
orig=rhythm._heads_of_another_staff
def run(label):
    suite=unittest.defaultTestLoader.loadTestsFromModule(T); r=unittest.TextTestRunner(stream=open(os.devnull,'w')).run(suite)
    print(label,'-> failures:',sorted(t.id().split('.')[-1] for t,_ in r.failures+r.errors))
run('real code')
rhythm._heads_of_another_staff=lambda ev,raw:set(); run('mutant A: drops nothing (flag a no-op)')
from tools.omr.staged.record import Q,Kind
from tools.omr.staged.adjudicate import Subject
def B(ev,raw):   # drops every head whose owner is not DECIDED as this staff (undecided too)
    cell=ev.subject; out=set()
    for e in raw:
        if e.get('kind')!='chord': continue
        for g in e['glyphs']:
            v=ev.verdict(Q.GLYPH_OWNER,subject=Subject(Kind.GLYPH,page=cell.page,system=cell.system,staff=cell.staff,cell=cell.cell,glyph=g))
            if v is None or v.outcome!='decided' or v.value!='staff/0/0/0': out.add(g)
    return out
rhythm._heads_of_another_staff=B; run('mutant B: drops undecided-owner heads too')
def Cm(ev,raw): return {g for e in raw for g in e['glyphs']}
rhythm._heads_of_another_staff=Cm; run('mutant C: drops every head incl. own')
