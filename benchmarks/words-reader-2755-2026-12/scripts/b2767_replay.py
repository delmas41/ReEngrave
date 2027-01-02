"""usage: replay_r2.py NAME ARM     ARM: unset | words | store.  ROADMAP 2.756 r2, through all five stages and export, on the SAVED 12-31 landing records (no gather).
unset: the unset record, no switch. words: the ON record, the words switch and the five rules, knowing only its own pages. store: the same and the whole-score word
store, loaded by `word_store.load` exactly as a read loads it. Nothing else is handed in. Patched by hand, because a saved record holds GATHER's rows: the words a
page knows by shape (`page_words.words_there`), the phrases the reader was holding open, the dynamic reads and note marks of the answered pages, the word fills."""
import sys, os, json, pickle, pathlib, time
import numpy as np
for k in [k for k in os.environ if k.startswith('OMR_')]:
    if k != 'OMRNED_PYTHON':
        del os.environ[k]
os.environ['OMR_SURYA_KEEP_ALIVE'] = '0'
n, arm, sharp = sys.argv[1:4]
os.environ['SHARP'] = sharp
if sharp == '1':
    os.environ['OMR_SHARP_WITH_A_BROKEN_UPRIGHT_IS_NO_FLAT'] = '1'
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2767')
WORDS = ['OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE', 'OMR_COPIED_WORD_NEVER_ON_A_BARLINE', 'OMR_WORDS_KNOWN_FROM_EARLIER_PAGES', 'OMR_WORD_LEAVES_THE_MARK_UNDER_ITS_FEET',
         'OMR_KNOWN_WORD_LETTER_IS_NO_DYNAMIC', 'OMR_DYNAMIC_GIVES_A_WORD_ITS_LETTERS_BACK']
if arm != 'unset':
    for k in WORDS:
        os.environ[k] = '1'
if arm == 'store':
    os.environ['OMR_WORDS_LEARNED_FROM_THE_WHOLE_SCORE'] = '1'
from tools.omr.staged import gather as G, letter_molds as LM, page_words as PW, dynamic_mark as DM, note_mark_ink as NM, record as R, lane_report as LR, export as E, dynamic_page_read as DPR, pipeline
from tools.omr.staged.record import Q, READERS, ABSTAIN
from tools.omr.staged.review import rerun as RR

LIB = '/Users/seanjohnson/Desktop/ReEngrave/library/'
A = LIB + '_manager-reads-1231/landing/'
P = LIB + '_manager-reads-1231/probeEL/'
OUT = LIB + '_manager-reads-0101/l2767/'
LOOKS = LIB + '_manager-reads-0101/l2756r2/'
os.makedirs(OUT + 'replay', exist_ok=True)
t0 = time.time()
ED = LIB + 'editions'
PDF = ED + ('/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf' if n.startswith('bra') else '/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf')
SLICE = {'bra01': [0, 1], 'bra35': [3, 4, 5], 'bra78': [7, 8], 'bra1314': [13, 14], 'bra1819': [18, 19], 'bra2425': [24, 25], 'lit03': [0, 1, 2, 3], 'lit45': [4, 5], 'lit69': [6, 7, 8, 9]}[n]
JUDGED = {'bra01': [1], 'bra35': [4, 5], 'bra78': [8], 'bra1314': [14], 'bra1819': [19], 'bra2425': [25], 'lit03': [1, 2, 3], 'lit45': [5], 'lit69': [7, 8, 9]}[n]
JP = {str(p) for p in JUDGED}


def finish(log):
    RR.run_stages(log)
    res = {'record': log.to_json(), 'summary': log.summary()}
    with LR.traced_export():
        xml, rep = E.to_musicxml(res)
    tag = '%s.%s.sharp%s' % (n, arm, sharp)
    pathlib.Path(OUT + 'replay/' + tag + '.musicxml').write_text(xml)
    pathlib.Path(OUT + 'replay/' + tag + '.musicxml.coverage.json').write_text(json.dumps(rep, default=str))
    json.dump({k: [r for r in res['record'][k] if r['quantity'] in ('letter_mold_fill', 'dynamic_page_read', 'note_mark', 'dynamic', 'direction', 'direction_word', 'accidental', 'word_store')] for k in ('observations', 'abstentions', 'verdicts')},
              open(OUT + 'replay/' + tag + '.words.json', 'w'), default=str)
    print('done', tag, round(time.time() - t0), 's', flush=True)


if arm == 'unset':
    rec0 = json.load(open(A + n + '.unset.rec.json'))['record'] | {'verdicts': []}
    if sharp == '1':
        import patch
        print('patched', patch.patch(rec0, PDF, JUDGED), flush=True)
    log, _ = RR.rebuild_gather(rec0)
    finish(log)
    sys.exit(0)

# the pages as a read of this slice prepares them, and what the words reader sees of each
prepared = {p: pipeline.prepare_pages(PDF, [p])[0] for p in SLICE}
cache = LOOKS + n + '.looks.pkl'
if os.path.exists(cache):
    looks = pickle.load(open(cache, 'rb'))
else:
    looks = [PW.read_page(DPR.gray_of(pws), pws.page.binary, PW.staves_of(pws), p) for p, (pws, _c) in prepared.items() if PW.staves_of(pws)]
    pickle.dump(looks, open(cache, 'wb'))
rec = json.load(open(A + n + '.on.rec.json'))['record']
rec['verdicts'] = []
if sharp == '1':
    import patch
    print('patched', patch.patch(rec, PDF, JUDGED), flush=True)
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


for k in ('observations', 'abstentions'):
    rec[k] = [r for r in rec[k] if not out(r)]
store = None
if arm == 'store':
    from tools.omr.staged import word_store as WS
    store, note = WS.load(PDF)
    assert store is not None, note
    print('store', note, flush=True)

known = {}
for p in JUDGED:
    lk = [l for l in looks if l.page == p][0]
    before = store.before(p) if store else [l for l in looks if l.page < p]
    words = PW.words_there(lk, before)
    old = [r['detail']['bbox_page_px'] for r in rec['abstentions'] if pg(r) == str(p) and r['quantity'] == 'direction_word' and (r.get('detail') or {}).get('word_there')]
    known[p] = [w for w in words if not any(PW.overlap(b, w.box) > .4 for b in old)]
    print('page', p, 'known by shape', len(words), 'new to the record', [(w.text, [round(v) for v in w.box]) for w in known[p]], flush=True)
    # a box a known word explains is that word, never an unread text as well (`page_words.for_gather`)
    for r in rec['abstentions']:
        # an unread LINE of several boxes keeps the boxes no known word explains (`page_words.for_gather` joins lines only from those): re-form it from the page's own boxes
        d = r.get('detail') or {}
        if pg(r) == str(p) and r['quantity'] == 'direction_word' and len(d.get('page_readings') or []) > 1 and not d.get('word_there') and any(PW.overlap(d['bbox_page_px'], w.box) > .4 for w in known[p]):
            a = d['bbox_page_px']
            left = sorted((q for q in lk.boxes if q['t'] in d['page_readings'] and PW.overlap(q['b'], a) > .6 and not any(PW.overlap(q['b'], w.box) > .4 for w in known[p])), key=lambda q: q['b'][0])
            if left:
                box = [float(min(q['b'][0] for q in left)), float(min(q['b'][1] for q in left)), float(max(q['b'][2] for q in left)), float(max(q['b'][3] for q in left))]
                print('unread line re-formed', d['page_readings'], '->', [q['t'] for q in left], flush=True)
                r['detail'] = dict(d, page_readings=[q['t'] for q in left], bbox_page_px=box, x_center_page=(box[0] + box[2]) / 2, y_center_page=(box[1] + box[3]) / 2, x_page=int(box[0]))
    rec['abstentions'] = [r for r in rec['abstentions'] if not (pg(r) == str(p) and r['quantity'] == 'direction_word' and (r.get('detail') or {}).get('page_readings') is not None
                          and not r['detail'].get('word_there') and any(PW.overlap(r['detail']['bbox_page_px'], w.box) > .4 for w in known[p]))]


def stale(r):
    d = r.get('detail') or {}
    v = r.get('value')
    return r['quantity'] == 'claimed_area' and d.get('source') == 'dynamic_letters' and pg(r) in JP and isinstance(v, list) and len(v) == 4 and any(PW.overlap(v, w.box) > .3 for w in known.get(int(pg(r)), []))


gone = [r for r in rec['observations'] if stale(r)]
print('stale dynamic claims', len(gone), [r['detail'].get('text') for r in gone])
ids = {r['id'] for r in gone}
rec['observations'] = [r for r in rec['observations'] if r['id'] not in ids and not ids & set(r.get('basis') or ())]
# the words the reader was holding open (a misspelling beside them): filed as a word of the page if no phrase was made with them, as the read does
seen_obs = {r['subject'] for r in rec['observations'] if r['quantity'] == 'direction_word'}
held = [r for r in rec['abstentions'] if r['quantity'] == 'direction_word' and r['subject'] not in seen_obs and (r.get('detail') or {}).get('word_there')
        and r['detail'].get('page_readings') == [r['detail']['word_there']]]

log, _ = RR.rebuild_gather(rec)
del rec
staves = {}
for r in [r for lk in looks for r in log.rows(Q.CELL_BOX, R.page(lk.page), scope=R.Scope.SELF_AND_DESCENDANTS)]:
    s = r.subject
    staves.setdefault((s.page, s.system, s.staff), []).append((s.cell, int(r.value[0]), int(r.value[2])))
for lk in looks:
    ks = sorted(k for k in staves if k[0] == lk.page)
    assert len(ks) == len(lk.staves), (lk.page, len(ks), len(lk.staves))
    lk.keys, lk.spans, lk.held = {}, {}, []
    for s, k in zip(sorted(lk.staves, key=lambda s: s.index), ks):
        lk.keys[s.index] = (k[1], k[2])
        lk.spans[s.index] = sorted(staves[k])
from tools.omr import direction_lexicon as DL
for r in held:
    p = int(pg(r))
    lk = next((l for l in looks if l.page == p), None)
    if lk is None:
        continue
    d = r['detail']
    text = d['word_there']
    w = PW.Word(tuple(PW.fold(t) for t in text.split()), text, [float(v) for v in d['bbox_page_px']], 'exact', 'apple', read_as=text)

    def file_it(sub=R.Subject.from_key(r['subject']), d=d, text=text):
        hit = DL.lookup(text)
        log.observe(sub, Q.DIRECTION_WORD, text, reader=READERS.APPLE_TEXT, frame='page', category=hit.category if hit else 'part', terms=list(hit.terms) if hit else [text],
                    winning_reader='apple', dynamics=[], includes_dynamic_glyphs=[], **{k: v for k, v in d.items() if k not in ('page_readings', 'word_there')})
    lk.held.append((w, file_it))

for p in JUDGED:
    lk = [l for l in looks if l.page == p][0]
    pws, cells = prepared[p]
    for i, w in enumerate(known[p]):
        own = PW.owner_of(w, lk.staves)
        b = None if own is None else PW.bar_of(w, lk, own[0])
        if b is None:
            continue
        sy, st = lk.keys[own[0]]
        box = [float(v) for v in w.box]
        log.abstain(R.glyph(p, sy, st, b, 90500 + i), Q.DIRECTION_WORD, reader=READERS.PAGE_WORDS, frame='page', reason=ABSTAIN.NO_READING, page_readings=[w.read_as], word_there=w.text,
                    readings=[], scope_languages=["German", "Italian", "Latin"], bbox_page_px=box, x_center_page=(box[0] + box[2]) / 2, y_center_page=(box[1] + box[3]) / 2,
                    x_page=int(box[0]), placement=own[1], n_components=1, page_staff_index=own[0], letter_pieces=PW.letter_pieces(lk, box))
    DM.file_page(log, p, DPR.gray_of(pws))
    NM.gather_note_marks(log, p, getattr(pws.page, 'rgb', None), progress=False)

state = pickle.load(open(P + n + '.molds.pkl', 'rb'))
for look in state.pages:
    ink = look.unpack('ink')
    binary = np.where(ink, 0, 255).astype(np.uint8)
    held_on = G._lm_held(log, look.page, ink, binary, look.staves, look.cells)
    os.environ[WORDS[1]] = '0'
    held_off = G._lm_held(log, look.page, ink, binary, look.staves, look.cells)
    os.environ[WORDS[1]] = '1'
    look.held_bits = LM.pack(look.unpack('held') | (held_on & ~held_off))
st = PW.State(pages=looks)
if store is not None:
    G.gather_word_store(log, PDF)
print('page word fills', G.gather_page_word_fills(log, st, state, store=store), 'letter mold fills', G.gather_letter_mold_fills(log, state), flush=True)
finish(log)
