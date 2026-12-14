"""2.503 -- how much of the 2.497 site list (`sites_2497_litolff_brahms.tsv`, copied from origin/lane-2.497, Litolff pages 2 and 3 only here) does this
cell-level finder reach?  A site is reached if the cell that holds its (x, y0..y1) page position has at least one stacked pair by this finder.
These two pages are NOT in the batch (Sean's truth pages); they only calibrate the selection aid.  The 2.497 list is itself a finder's list (about 56% right
on other Litolff pages by that lane's eye), so this is agreement between two finders, not a recall against truth."""
import sys, os, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finder_cell as FC
from tools.omr.staged.pipeline import prepare_pages
PDF = '/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf'
rows = [r for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sites_2497_litolff_brahms.tsv')), delimiter='\t') if r['who'] == 'lit']
for page in (2, 3):
    cells = prepare_pages(PDF, [page], dpi=600)[0][1]
    res = {}
    n = hit = 0
    stack_cells = 0
    for c in cells:
        r = FC.find_cell(c); res[id(c)] = r
        stack_cells += bool(any(p[0] == 'stack' for p in r['pairs']))
    for s in [r for r in rows if int(r['page']) == page]:
        x = float(s['x']); y = (float(s['y0']) + float(s['y1'])) / 2
        for c in cells:
            x0, y0, x1, y1 = c.bbox_page_px
            if x0 <= x <= x1 and y0 <= y <= y1:
                n += 1; hit += bool(any(p[0] == 'stack' for p in res[id(c)]['pairs'])); break
    print(f'page {page}: cells {len(cells)}, cells with a stacked pair by this finder {stack_cells}; 2.497 sites {len([r for r in rows if int(r["page"]) == page])}, '
          f'placed in a cell {n}, in a cell where this finder finds a stack {hit}')
