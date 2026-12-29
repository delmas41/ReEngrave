"""proof-run-1227: ONE arm of ONE page slice, re-decided on the tree in PYTHONPATH (rebuild_gather + run_stages + traced export,
the calls lane_report.run_arm makes). Every OMR_* variable is cleared, then the arm's switches set.
For an arm that turns on OMR_FAR_CHORD_STEM_WALK (ROADMAP 2.685, a GATHER reader filed once after the page-wide pass, read by
nothing else in GATHER) the walk's rows are filed on the rebuilt log from the page's own 600 dpi render, as gather.py calls it.
usage: arm.py PLATE PDF PAGE SLICE OUTDIR ARMNAME [OMR_X=1 ...]"""
import sys, os, json, gzip, pathlib, time, resource
for k in [k for k in os.environ if k.startswith('OMR_')]:
    del os.environ[k]
os.environ['OMR_SURYA_KEEP_ALIVE'] = '0'
plate, pdf, page, slicep, outd, arm = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], pathlib.Path(sys.argv[5]), sys.argv[6]
for kv in sys.argv[7:]:
    k, v = kv.split('=', 1)
    os.environ[k] = v
outd.mkdir(parents=True, exist_ok=True)
from tools.omr.staged import lane_report as L, export as E
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.judged import _QUANTITIES as JQ
from tools.omr.staged.record import Q
t0 = time.time()
rec = json.loads(gzip.decompress(pathlib.Path(slicep).read_bytes()))
rec['verdicts'] = []
NMON = False
if os.environ.get('OMR_NOTE_MARKS_BY_INK'):
    from tools.omr.staged import note_mark_ink as NM
    NMON = NM.enabled()
    if NMON:      # with the switch ON gather_glyph_families files no such row
        rec['observations'] = [o for o in rec['observations'] if not (o.get('quantity') in ('articulation_mark', 'ornament_mark') and NM.reads_class(str(o.get('value'))))]
boxes = L.glyph_boxes(rec['observations'])
glyph_obs = [o for o in rec['observations'] if o.get('quantity') == 'glyph_box']
log, _ = RR.rebuild_gather(rec)
walk = None
if os.environ.get('OMR_FAR_CHORD_STEM_WALK'):
    from tools.omr.staged import far_chord_stem_walk as FW
    from tools.omr import preprocessing as PP
    if FW.enabled():
        staves = {}
        for o in log.all_rows():
            if getattr(o, 'quantity', None) == Q.STAFF_LINES and o.subject.to_key().startswith('staff/%d/' % page) and isinstance(o.value, (list, tuple)):
                _k, p, s, i = o.subject.to_key().split('/')
                staves[(int(s), int(i))] = [float(v) for v in o.value]
        rgb = PP.render_page(pdf, page, dpi=600).rgb
        walk = FW.gather_far_chord_stem_walk(log, page, rgb, staves)
        del rgb
if NMON:
    import numpy as np
    walk = NM.gather_note_marks(log, page, np.array(np.load('/private/tmp/claude-501/s/939606582134/scratchpad/l2719/pg/pg.%s.p%d.npy' % (plate, page), mmap_mode='r')))
del rec
RR.run_stages(log)
result = {'record': log.to_json(), 'summary': log.summary()}
del log
vs = result['record']['verdicts']
with L.traced_export():
    xml, report = E.to_musicxml(result)
cp = {page}
sym = L.parse_symbols(xml, boxes)
sym['hosts'] = [h for h in sym['hosts'] if h['page'] is None or h['page'] in cp]
sym['loose'] = [d for d in sym['loose'] if d.get('page') is None or d['page'] in cp]
stem = '%s.p%d.%s' % (plate, page, arm)
(outd / (stem + '.musicxml')).write_text(xml)
mini = {'observations': glyph_obs, 'abstentions': [], 'verdicts': [v for v in vs if v['quantity'] in JQ]}
mini['lean_reads'] = L.lean_reads(result['record'], cp)
(outd / (stem + '.mini-record.json')).write_text(json.dumps(mini, default=str))
(outd / (stem + '.extra.json')).write_text(json.dumps([v for v in vs if v['quantity'] in L.EXTRA_QUANTITIES], default=str))
(outd / (stem + '.nm.json')).write_text(json.dumps({'bal': {k: report.get(k) for k in ('note_mark_balance', 'dot_role_balance', 'articulation_balance', 'ornament_balance')}, 'seen': report.get('seen_not_written') or report.get('seen_and_not_written'),
    'bind': [v for v in vs if v['quantity'] == 'note_mark_binding'], 'rows': [o for o in result['record']['observations'] if o['quantity'] == 'note_mark']}, default=str))
red = report.get('bars_written_red') or {}
out = dict(plate=plate, arm=arm, hosts=sym['hosts'], loose=sym['loose'], red_bars=L._count(red.get('bars') if isinstance(red, dict) else red),
           notes_not_written=report.get('notes_not_written_total'), blue_marks=xml.count('color="%s"' % E.GUESS_COLOR), walk=walk,
           env={k: v for k, v in os.environ.items() if k.startswith('OMR_')})
(outd / (stem + '.symbols.json')).write_text(json.dumps(out, default=str))
print('done', stem, 'red', out['red_bars'], 'nnw', out['notes_not_written'], 'blue', out['blue_marks'], 'walk', walk,
      'sec', round(time.time() - t0), 'peakMB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1048576, flush=True)
