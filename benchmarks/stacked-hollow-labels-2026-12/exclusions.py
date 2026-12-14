"""2.503 -- pages that must NOT be offered for labelling (brief item 1).  All page numbers are 0-based pdf page indices (the staged pipeline's own).

Litolff Beethoven 5 `984073`:  2, 3  Sean's truth pages (bar truth);  1, 3 held out (DECISIONS 2026-10-08, data/hand-truth/held-out.json);
                               2, 4, 6, 8, 9, 10, 11, 16 the frozen sample (benchmarks/lane-report/sample.json), 1 its context page.
Brahms 1 Breitkopf `317803`:   1 Sean's truth page; 0, 1 held out; 0, 4, 5, 8, 12, 14, 19, 25 the frozen sample, 0 its context page.
Held-out third publishers (benchmarks/held-out-2-2026-12, lane-2.471): Dvorak 9 Simrock `405834` p4-10, Tchaikovsky 4 Breitkopf `504311` p2-5,
                               Dvorak 8 Novello `405841` p4-7 -- those WORKS are not used at all (Sean's Simrock labelled cells are training data).
Dvorak 9 `405834` pdf 4 is also a hand-truth test page.  The two plates' pages Sean has hand-labelled whole (Brahms 0) are in the lists above.
"""
import json, os

EXCLUDE = {
    '984073': {1, 2, 3, 4, 6, 8, 9, 10, 11, 16},
    '317803': {0, 1, 4, 5, 8, 12, 14, 19, 25},
}
EXCLUDE_WORKS = {'405834', '504311', '405841'}

def check_against_sample_file(repo_root):
    """The lists above restate benchmarks/lane-report/sample.json and data/hand-truth/held-out.json; refuse to run if they drift."""
    s = json.load(open(os.path.join(repo_root, 'benchmarks/lane-report/sample.json')))
    lit = set(s['plates']['litolff']['pages']) | set(s['plates']['litolff'].get('context_pages', []))
    bra = set(s['plates']['brahms']['pages']) | set(s['plates']['brahms'].get('context_pages', []))
    assert lit <= EXCLUDE['984073'], lit - EXCLUDE['984073']
    assert bra <= EXCLUDE['317803'], bra - EXCLUDE['317803']
    h = json.load(open(os.path.join(repo_root, 'data/hand-truth/held-out.json')))
    for p in h['pages']:
        eid = p['edition'].replace('imslp', '')
        if eid in EXCLUDE:
            assert p['pdf_page_index'] in EXCLUDE[eid], p
        else:
            assert eid in EXCLUDE_WORKS, p
    bt = {'984073': {2, 3}, '317803': {1}}
    for k, v in bt.items():
        assert v <= EXCLUDE[k]
    return True
