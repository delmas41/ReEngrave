"""usage: replay2757.py NAME RULES [book] [ink]     ROADMAP 2.757 (`ink` = OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK on; replay2756.py otherwise): the five BUILT rules, through all five stages and the exporter, on last night's saved ON record
(no page read). RULES: `none`, `all`, or numbers (`1`, `2,3`). The switches are the pipeline's own; nothing is patched. What the replay does by hand, because a
saved record holds GATHER's rows: (a) the dynamic reads and note marks of the answered pages are read again by the pipeline's functions; (b) the word rows GATHER
would file for a shape-known word are filed with `page_words.words_there`; (c) rule 3's claim is re-cut with `page_words.strokes_under_the_feet`, rule 1's held ink
with `gather._lm_held`. Earlier pages and fill copies: the pages of the SLICE, as a read of that slice would have them; `book` = every page the probe gathered."""
import sys, os, re, json, pickle, glob, gzip, pathlib, time
import numpy as np
for k in [k for k in os.environ if k.startswith('OMR_')]:
    del os.environ[k]
os.environ['OMR_SURYA_KEEP_ALIVE'] = '0'
L = '/Users/seanjohnson/Desktop/ReEngrave/library/'
A = L + '_manager-reads-1230/allon/'
P = L + '_manager-reads-1231/probeEL/'
OUT = L + '_manager-reads-1231/l2757/'
for kv in re.search(r'ON=\((.*)\)', open(A + 'env.sh').read()).group(1).split():
    k, v = kv.split('=', 1)
    os.environ[k] = v
os.environ['OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE'] = '1'
from tools.omr.staged import gather as G, letter_molds as LM, page_words as PW, dynamic_mark as DM, note_mark_ink as NM, cell_map as CM, record as R, lane_report as LR, export as E, dynamic_page_read as DPR
from tools.omr.staged.record import Q, READERS, ABSTAIN
from tools.omr.staged.review import rerun as RR

n, arm = sys.argv[1:3]
BOOK = 'book' in sys.argv[3:]
INK = 'ink' in sys.argv[3:]
ENVS = ['OMR_COPIED_WORD_NEVER_ON_A_BARLINE', 'OMR_WORDS_KNOWN_FROM_EARLIER_PAGES', 'OMR_WORD_LEAVES_THE_MARK_UNDER_ITS_FEET', 'OMR_KNOWN_WORD_LETTER_IS_NO_DYNAMIC',
        'OMR_DYNAMIC_GIVES_A_WORD_ITS_LETTERS_BACK']
on = lambda name: getattr(PW, name, lambda: False)()          # so the same script runs on origin/main (the unset proof)
rules = [] if arm == 'none' else [1, 2, 3, 4, 5] if arm == 'all' else [int(x) for x in arm.split(',')]
for r in rules:
    os.environ[ENVS[r - 1]] = '1'
if INK:
    os.environ[DM.LETTER_INK_SWITCH] = '1'
tag = '%s.%s%s%s' % (n, arm.replace(',', ''), '.book' if BOOK else '', '.ink' if INK else '')
t0 = time.time()
ED = L + 'editions'
PDF = ED + ('/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf' if n.startswith('bra') else '/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf')
JUDGED = {'bra01': [1], 'bra35': [4, 5], 'bra78': [8], 'bra1314': [14], 'bra1819': [19], 'bra2425': [25], 'lit03': [1, 2, 3], 'lit45': [5], 'lit69': [7, 8, 9]}[n]
JP = {str(p) for p in JUDGED}
looks_all = []
for f in sorted(glob.glob(P + n[:3] + '*.looks.pkl')):
    looks_all += pickle.load(open(f, 'rb'))
looks_all.sort(key=lambda l: l.page)
slice_pages = {q.page for q in pickle.load(open(P + n + '.looks.pkl', 'rb'))}
mine = [l for l in looks_all if l.page in slice_pages]

rec = json.load(open(A + n + '.on.rec.json'))['record']
rec['verdicts'] = []
pg = lambda r: (r['subject'].split('/') + [''])[1]


def out(r):
    d = r.get('detail') or {}
    q = r['quantity']
    if q == 'letter_mold_fill' and d.get('kind') != 'players':
        return True
    if q == 'dynamic_page_read' and r['reader'] == 'letter_molds':
        return True
    if pg(r) in JP and (q == 'dynamic_page_read' or (q == 'dynamic_in_a_gap' and r['reader'] == 'dynamic_mark')):
        return True
    return pg(r) in JP and (q == 'note_mark' or (q == 'claimed_area' and d.get('owner') == NM.OWNER))


cnt = {}
for k in ('observations', 'abstentions'):
    for r in rec[k]:
        if out(r):
            cnt[r['quantity']] = cnt.get(r['quantity'], 0) + 1
    rec[k] = [r for r in rec[k] if not out(r)]

# (b) what each answered page knows by shape while it is read
known = {}
for p in JUDGED:
    lk = [l for l in looks_all if l.page == p][0]
    before = [l for l in (looks_all if BOOK else mine) if l.page < p] if on('earlier_pages_enabled') else []
    words = PW.words_there(lk, before)
    old = [r['detail']['bbox_page_px'] for r in rec['abstentions'] if pg(r) == str(p) and r['quantity'] == 'direction_word' and (r.get('detail') or {}).get('word_there')]
    # the record already holds last night's page-only words; only the words the rules ADD are filed
    known[p] = [w for w in words if not any(PW.overlap(b, w.box) > .4 for b in old)]
    print('page', p, 'known by shape', len(words), 'new to the record', [(w.text, [round(v) for v in w.box]) for w in known[p]], flush=True)
    if on('feet_enabled'):
        for r in rec['abstentions']:
            d = r.get('detail') or {}
            if pg(r) == str(p) and r['quantity'] == 'direction_word' and d.get('word_there'):
                d['letter_pieces'] = PW.letter_pieces(lk, d['bbox_page_px'])

# (c) rule 3 on the word claims the read filed
if on('feet_enabled'):
    ps = {(pg(r), r['detail']['ordinal']): r['detail']['bbox_page_px'] for r in rec['observations'] if r['quantity'] == 'page_stroke' and (r['detail'] or {}).get('bbox_page_px')}
    for r in rec['observations']:
        d = r.get('detail') or {}
        o = d.get('own_ink')
        if r['quantity'] == 'claimed_area' and d.get('source') == 'direction_word' and isinstance(o, dict) and o.get('page_strokes'):
            lk = next((l for l in looks_all if str(l.page) == pg(r)), None)
            if lk is None:
                continue
            under = set(PW.strokes_under_the_feet(lk, {i: ps[(pg(r), i)] for i in o['page_strokes'] if (pg(r), i) in ps}))
            if under:
                print('rule 3 given back', pg(r), d.get('text'), [[round(v) for v in ps[(pg(r), i)]] for i in under], flush=True)
                o['page_strokes'] = [i for i in o['page_strokes'] if i not in under]

# a claim last night's read made for a dynamic that read a newly known word's letters is not made any more (replay only: in a read the claim follows the reads)
if on('no_dynamic_enabled') or on('earlier_pages_enabled'):
    def stale(r):
        d = r.get('detail') or {}
        v = r.get('value')
        return r['quantity'] == 'claimed_area' and d.get('source') == 'dynamic_letters' and pg(r) in JP and isinstance(v, list) and len(v) == 4 and any(PW.overlap(v, w.box) > .3 for w in known.get(int(pg(r)), []))
    gone = [r for r in rec['observations'] if stale(r)]
    print('stale dynamic claims', len(gone), [r['detail'].get('text') for r in gone])
    ids = {r['id'] for r in gone}
    rec['observations'] = [r for r in rec['observations'] if r['id'] not in ids and not ids & set(r.get('basis') or ())]

log, _ = RR.rebuild_gather(rec)
del rec
staves = {}
for r in [r for lk in mine for r in log.rows(Q.CELL_BOX, R.page(lk.page), scope=R.Scope.SELF_AND_DESCENDANTS)]:
    s = r.subject
    staves.setdefault((s.page, s.system, s.staff), []).append((s.cell, int(r.value[0]), int(r.value[2])))
for lk in looks_all:
    lk.held = []
    lk.keys = {}
    lk.spans = {}
for lk in mine:
    ks = sorted(k for k in staves if k[0] == lk.page)
    assert len(ks) == len(lk.staves), (lk.page, len(ks), len(lk.staves))
    for s, k in zip(sorted(lk.staves, key=lambda s: s.index), ks):
        lk.keys[s.index] = (k[1], k[2])
        lk.spans[s.index] = sorted(staves[k])

state = pickle.load(open(P + n + '.molds.pkl', 'rb'))
for p in JUDGED:
    lk = [l for l in looks_all if l.page == p][0]
    (pws, cells), = CM.load_prepared(PDF, [p], **({} if n.startswith('bra') else dict(root=pathlib.Path(P + 'cellmaps/' + ('probeEF/cellmaps' if p in (1, 2, 3, 5, 9) else 'probeEH/cm')))))
    for i, w in enumerate(known[p]):
        own = PW.owner_of(w, lk.staves)
        b = None if own is None else PW.bar_of(w, lk, own[0])
        if b is None:
            continue
        sy, st = lk.keys[own[0]]
        box = [float(v) for v in w.box]
        log.abstain(R.glyph(p, sy, st, b, 90500 + i), Q.DIRECTION_WORD, reader=READERS.PAGE_WORDS, frame='page', reason=ABSTAIN.NO_READING, page_readings=[w.read_as], word_there=w.text,
                    readings=[], scope_languages=["German", "Italian", "Latin"], bbox_page_px=box, x_center_page=(box[0] + box[2]) / 2, y_center_page=(box[1] + box[3]) / 2,
                    x_page=int(box[0]), placement=own[1], n_components=1, page_staff_index=own[0], **({"letter_pieces": PW.letter_pieces(lk, box)} if on('feet_enabled') else {}))
    DM.file_page(log, p, DPR.gray_of(pws))
    NM.gather_note_marks(log, p, getattr(pws.page, 'rgb', None), progress=True)

# (c) rule 1: what the switch adds to the ink the copier holds, by the pipeline's own function
if on('barline_ink_enabled'):
    for look in state.pages:
        ink = look.unpack('ink')
        binary = np.where(ink, 0, 255).astype(np.uint8)
        held_on = G._lm_held(log, look.page, ink, binary, look.staves, look.cells)
        os.environ[ENVS[0]] = '0'
        held_off = G._lm_held(log, look.page, ink, binary, look.staves, look.cells)
        os.environ[ENVS[0]] = '1'
        add = held_on & ~held_off
        print('rule 1 page', look.page, 'barline ink now held', int(add.sum()), flush=True)
        look.held_bits = LM.pack(look.unpack('held') | add)
src = looks_all if BOOK else mine
for lk in mine:
    PW.words_there(lk, [l for l in src if l.page < lk.page] if on('earlier_pages_enabled') else [])
pool = PW.copies(src)
PW.copies = lambda _l: pool
st = PW.State(pages=mine)
print('page word fills', G.gather_page_word_fills(log, st, state), 'letter mold fills', G.gather_letter_mold_fills(log, state), 'taken out', cnt, flush=True)
if INK:       # ROADMAP 2.757: after the page loop, as GATHER does; `book` = the models from every slice's clean copies, as a whole read pools them
    models_state = LM.LetterMoldState(pages=state.pages, copies={})
    for f in ([f for f in sorted(glob.glob(P + n[:3] + '*.molds.pkl')) if '.off.' not in f] if BOOK else [P + n + '.molds.pkl']):
        models_state.add(pickle.load(open(f, 'rb')).copies, None)
    print('letter ink told', G.gather_letter_ink(log, models_state), flush=True)
RR.run_stages(log)
res = {'record': log.to_json(), 'summary': log.summary()}
del log
with LR.traced_export():
    xml, rep = E.to_musicxml(res)
pathlib.Path(os.environ.get('REPLAY_OUT', OUT) + tag + '.musicxml').write_text(xml)
json.dump({k: [r for r in res['record'][k] if r['quantity'] in ('letter_mold_fill', 'dynamic_page_read', 'note_mark', 'dynamic', 'direction', 'direction_word', 'dynamic_letter_ink', 'dynamic_anchor')] for k in ('observations', 'abstentions', 'verdicts')},
          gzip.open(os.environ.get('REPLAY_OUT', OUT) + tag + '.json.gz', 'wt'), default=str)
print('done', tag, round(time.time() - t0), 's')
