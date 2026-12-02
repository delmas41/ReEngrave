"""2.373 r3 micro test: replay ADJUDICATE..EXPORT on ONE page of a saved gathered record (the 2026-12-01 measure's ON gather), in this process.

    cut:  replay_page.py cut PLATE PAGE            -> work/PLATE.pPAGE/{observations,abstentions}.jsonl (the page + the plate's opening page)
    arm:  replay_page.py arm PLATE PAGE NAME [ENV=V ...]  -> work/PLATE.pPAGE/NAME.{musicxml,symbols.json,mini.json}

Like with like: every arm adjudicates the SAME gathered rows (R2b's lesson); only the env differs. Read-only on the raw folder."""
import json
import os
import pathlib
import sys
import time

RAW = pathlib.Path('/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1201/out-2.373/work')
HERE = pathlib.Path(__file__).resolve().parent / 'work'
OPENING = {'litolff': 1, 'brahms': 0}


def cut(plate, page):
    from tools.omr.staged.judged import iter_array
    from tools.omr.staged.lane_report import page_of
    d = HERE / ('%s.p%d' % (plate, page))
    d.mkdir(parents=True, exist_ok=True)
    keep = {page, OPENING[plate]}
    rp = RAW / ('%s.on.gathered.record.json' % plate)
    for kind in ('observations', 'abstentions'):
        n = 0
        with open(d / ('%s.jsonl' % kind), 'w') as fh:
            for it in iter_array(rp, kind):
                pg = page_of(it.get('subject'))
                if pg is None or pg in keep:
                    fh.write(json.dumps(it, default=str) + '\n')
                    n += 1
        print(kind, n)


def arm(plate, page, name, envs):
    for e in envs:
        k, v = e.split('=', 1)
        os.environ[k] = v
    os.environ.setdefault('OMR_SURYA_KEEP_ALIVE', '0')
    from tools.omr.staged import export as E
    from tools.omr.staged.judged import _QUANTITIES as JQ
    from tools.omr.staged.lane_report import glyph_boxes, parse_symbols, traced_export
    from tools.omr.staged.review import rerun as RR
    d = HERE / ('%s.p%d' % (plate, page))
    rec = {}
    for kind in ('observations', 'abstentions'):
        with open(d / ('%s.jsonl' % kind)) as fh:
            rec[kind] = [json.loads(line) for line in fh]
    rec['verdicts'] = []
    t0 = time.time()
    boxes = glyph_boxes(rec['observations'])
    glyph_obs = [o for o in rec['observations'] if o.get('quantity') == 'glyph_box']
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    result = {'record': log.to_json(), 'summary': log.summary()}
    with traced_export():
        xml, report = E.to_musicxml(result)
    sym = parse_symbols(xml, boxes)
    sym['hosts'] = [h for h in sym['hosts'] if h['page'] is None or h['page'] == page]
    vs = result['record']['verdicts']
    (d / (name + '.musicxml')).write_text(xml)
    (d / (name + '.symbols.json')).write_text(json.dumps({'hosts': sym['hosts'], 'loose': sym['loose'], 'env': envs,
                                                          'red': report.get('bars_written_red')}, default=str))
    (d / (name + '.mini.json')).write_text(json.dumps({'observations': glyph_obs,
                                                       'verdicts': [v for v in vs if v['quantity'] in JQ or v['quantity'] in (
                                                           'notehead_is_not_a_notehead', 'rest_is_not_a_rest')]}, default=str))
    print('done', name, round(time.time() - t0, 1), 's', len(sym['hosts']), 'hosts on page')


if __name__ == '__main__':
    if sys.argv[1] == 'cut':
        cut(sys.argv[2], int(sys.argv[3]))
    else:
        arm(sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5:])
