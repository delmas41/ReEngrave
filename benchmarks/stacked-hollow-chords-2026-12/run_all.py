"""All pages: finder sites + boxing class + written + Sean-truth check -> sites.tsv"""
import sys, csv, collections, finder as F, union as U, classify as C, truth as TR, evaltruth as E
FAM = {0: 'flute', 1: 'oboe', 2: 'clarinet', 3: 'bassoon', 4: 'horn', 5: 'trumpet', 6: 'timpani', 7: 'violin1', 8: 'violin2', 9: 'viola', 10: 'cello_bass'}
WIND = {'flute', 'oboe', 'clarinet', 'bassoon'}; BRASS = {'horn', 'trumpet'}
def famgroup(f): return 'woodwind' if f in WIND else 'brass' if f in BRASS else 'timpani' if f == 'timpani' else 'strings'
KIND = {'second': 'second', 'third': 'third', 'fourth': 'fourth'}
def run(who, pages):
    rows = []
    truth = {p: TR.load(p) for p in (2, 3)} if who == 'lit' else {}
    for p in pages:
        for s in U.v1_sites(who, p):
            k, near, use = C.classify(who, s)
            ub = C.used_boxes(who, s, near)
            wst, ps = C.written(who, s, ub)
            tcheck = ''
            if who == 'lit' and p in truth:
                b = E.cell_of(truth[p], s)
                if b is not None:
                    chs = [c for c in b['chords'] if c['narrow']]
                    if not chs: tcheck = 'no_such_chord_in_truth'
                    else:
                        tp = {x[:1] + x[-1:] for c in chs for x in c['pitches']}  # letter+octave
                        wp = {x[:1] + x[-1:] for x in ps}
                        tcheck = 'written_matches_truth' if wp and wp >= {x for x in tp if True} - set() and False else ('written_matches_truth' if any({y[:1] + y[-1:] for y in c['pitches']} <= wp for c in chs) else 'written_differs_from_truth')
            cls = {n['cls'] for n in ub} | {n['cls'] for n in near}
            rows.append(dict(who=who, page=p, system=s['system'], staff=s['staff'], family=(FAM.get(s['staff'], '?') if who == 'lit' else 'brahms_staff%d' % s['staff']),
                             cell=s.get('cell', ''), x=round(float(s['cx'])), y0=round(float(s['y0'])), y1=round(float(s['y1'])), interval=s['kind'], n_heads=s['n'],
                             shape='half' if s.get('stemmed', True) else 'whole', boxing=k, n_boxes_near=len(near), refused=';'.join(sorted({C.refused(b) for b in near if C.refused(b)})),
                             written=' '.join(ps), written_vs_ink=wst, truth_check=tcheck, how=s['how']))
    return rows
if __name__ == '__main__':
    who = sys.argv[1]; pages = [int(a) for a in sys.argv[2].split(',')]
    rows = run(who, pages)
    import pickle; pickle.dump(rows, open('/private/tmp/claude-501/s/939606582134/scratchpad/w/rows_%s.pkl' % who, 'wb'))
    print(len(rows), collections.Counter(r['boxing'] for r in rows))
