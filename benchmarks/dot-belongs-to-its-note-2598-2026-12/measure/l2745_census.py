"""usage: l2745_census.py PKL -- every firing of 2.745 on a decided log, and the refusal counts per bar"""
import sys, pickle, collections, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from tools.omr.staged.record import Kind
from tools.omr.staged import inferences as I
log = pickle.load(open(sys.argv[1], 'rb'))
c = collections.Counter()
for cell in log.subjects(Kind.CELL):
    why, plan = I.dot_other_parts_print(log, cell)
    c[why or 'FIRES'] += 1
    if why is None:
        print('FIRES page', cell.page, 'system', cell.system, 'staff', cell.staff, 'cell', cell.cell,
              [t.subject.to_key() for t in plan['targets']], 'printed by staves', plan['dot_printed_by'], plan['short_beats'])
    elif why in ('no_other_part_prints_the_dot', 'the_parts_put_the_dot_on_different_notes', 'a_witness_rests_on_the_note',
                 'meter_not_from_the_print', 'a_length_in_the_bar_is_already_guessed', 'a_mark_in_the_bar_is_still_unexplained'):
        print('  near', why, cell.page, cell.system, cell.staff, cell.cell)
print(dict(c))
