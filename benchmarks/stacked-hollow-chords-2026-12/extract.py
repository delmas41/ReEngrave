"""2.497 step 1: pull the detector's head boxes and their refusals out of a saved night record (or a keyed slice of it).
READ ONLY on the record. Output: a pickle {subject: {page, cls, box, conf, pos, verdicts}} for every glyph whose class starts 'notehead'.
usage: extract.py record  <record.json> <out.pkl>        (ijson stream, three passes)
       extract.py slice   <slice dir>   <out.pkl>        (observations/verdicts jsonl)"""
import sys, json, pickle, collections

OBS_Q = {'glyph_box', 'glyph_conf', 'notehead_staff_position'}
VER_Q = {'notehead_is_not_a_notehead', 'notehead_is_an_eighth_rest', 'head_ink_is_a_rest'}


def page_of(s):
    p = s.split('/')
    return int(p[1]) if len(p) > 1 and p[0] == 'glyph' else None


class Acc:
    def __init__(self):
        self.h = collections.defaultdict(lambda: {'verdicts': []})

    def obs(self, r):
        q = r.get('quantity')
        if q not in OBS_Q or not str(r.get('subject', '')).startswith('glyph/'):
            return
        s = r['subject']
        d = self.h[s]
        if q == 'glyph_box':
            v = r.get('value') or []
            cls = v[0] if v else None
            d['cls'] = cls
            d['box'] = (r.get('detail') or {}).get('bbox_page_px')
            d['reader'] = r.get('reader')
            d['page'] = page_of(s)
        elif q == 'glyph_conf':
            d['conf'] = r.get('value')
        elif q == 'notehead_staff_position':
            d['pos'] = r.get('value')

    def ver(self, r):
        q = r.get('quantity')
        if q not in VER_Q or not str(r.get('subject', '')).startswith('glyph/'):
            return
        self.h[r['subject']]['verdicts'].append((q, r.get('outcome'), r.get('value'), r.get('reason')))

    def result(self):
        out = {}
        for s, d in self.h.items():
            if d.get('cls') and str(d['cls']).startswith('notehead') and d.get('box'):
                d['page'] = page_of(s)
                out[s] = dict(d)
        return out


def main():
    mode, src, outp = sys.argv[1:4]
    a = Acc()
    if mode == 'slice':
        for l in open(src.rstrip('/') + '/observations.jsonl'):
            a.obs(json.loads(l))
        for l in open(src.rstrip('/') + '/verdicts.jsonl'):
            a.ver(json.loads(l))
    else:
        import ijson
        for pref, fn in (('record.observations.item', a.obs), ('record.verdicts.item', a.ver)):
            with open(src, 'rb') as f:
                for r in ijson.items(f, pref, use_float=True):
                    fn(r)
            print('pass done', pref, len(a.h), flush=True)
    res = a.result()
    pickle.dump(res, open(outp, 'wb'))
    print('heads', len(res))


main()
