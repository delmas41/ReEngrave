"""2.503 item 2 -- the inference-match proof: a batch cell against the crop the staged pipeline hands the detector for that bar.

For each named cell the staged pipeline itself is run on its page (`pipeline.run_staged(..., through='gather')`) with a DETECTOR DOUBLE that records the array it
is handed (`cell.image`, exactly what `YoloDetector.detect` reads) and then stops the run; no weights, no OCR.  That array is compared with
  (a) the batch PNG on disk (decoded with cv2.imread, channels swapped back), array against array, and the PNG FILE bytes against cv2.imencode of the recorded array;
  (b) where a master cell map exists for the plate (Litolff, Brahms; the maps the nights were cut from), the cell `cell_map.load_prepared` hands back;
  (c) the manifest's cell_canonical_w/h and staff_line_ys_canonical.
CONTROL THAT CAN FAIL: the same cell cut the way the OLDER selector cut it (`select_cells_orchestral`: padding patched to 5.0 staff lines) must DIFFER.

    PYTHONPATH=. python3 .../prove_inference_match.py BATCH_DIR cell_id [cell_id ...]
"""
import sys, os, json, hashlib
import numpy as np, cv2
from tools.omr.staged import pipeline

class Done(Exception):
    pass

class Recorder:
    """A detector double: records the cell image it is handed, detects nothing."""
    def __init__(self, want):
        self.want = set(want); self.got = {}
    def detect(self, cell, conf_threshold=0.25, imgsz=None, **kw):
        k = (cell.system_index, cell.staff_index, cell.measure_index)
        if k in self.want and k not in self.got:
            self.got[k] = (np.array(cell.image, copy=True), cell.width, cell.height, list(cell.staff_line_ys_canonical))
        if self.want <= set(self.got):
            raise Done()
        return []
    def __getattr__(self, name):
        if name.startswith('_'):
            raise AttributeError(name)
        return lambda *a, **k: []

def main():
    batch = sys.argv[1]; ids = sys.argv[2:]
    man = {m['cell_id']: m for m in json.load(open(os.path.join(batch, 'cells.json')))}
    for cid in ids:
        m = man[cid]; pdf = m['pdf']; page = m['page']; key = (m['system_index'], m['staff_index'], m['measure_index'])
        rec = Recorder([key])
        try:
            pipeline.run_staged(pdf, [page], detector=rec, dpi=600, surya_fallback=False, ocr_fallback=False, through='gather', roster=None, dossier=None)
        except Done:
            pass
        arr, w, h, lines = rec.got[key]
        png = os.path.join(batch, 'cells', cid + '.png')
        disk = cv2.cvtColor(cv2.imread(png), cv2.COLOR_BGR2RGB)
        same_arr = disk.shape == arr.shape and bool(np.array_equal(disk, arr))
        ok, buf = cv2.imencode('.png', cv2.cvtColor(arr, cv2.COLOR_RGB2BGR))
        same_bytes = bool(ok) and open(png, 'rb').read() == buf.tobytes()
        print(f'{cid}: handed to the detector {arr.shape} {arr.dtype}; batch PNG {disk.shape}')
        print(f'   array equal: {same_arr}   PNG file bytes equal to the re-encoded array: {same_bytes}  (sha256 {hashlib.sha256(open(png, "rb").read()).hexdigest()[:16]})')
        print(f'   manifest w,h = {m["cell_canonical_w"]},{m["cell_canonical_h"]} vs {w},{h}: {(m["cell_canonical_w"], m["cell_canonical_h"]) == (w, h)};'
              f' staff_line_ys_canonical equal: {m["staff_line_ys_canonical"] == lines}')
        # (b) the master cell map, where one exists
        try:
            from tools.omr.staged import cell_map
            prep = cell_map.load_prepared(pdf, [page], dpi=600, root=cell_map.ROOT_DEFAULT)
            pws2, cells2 = prep[0]
            c2 = [c for c in cells2 if (c.system_index, c.staff_index, c.measure_index) == key][0]
            print(f'   master cell map: cell array equal to the batch cell: {bool(np.array_equal(c2.image, arr))}')
        except Exception as e:
            print(f'   master cell map: none or not loadable here ({type(e).__name__}: {str(e)[:90]})')
        # control: the older selector's padding
        from tools.omr import measure_extractor as me
        from tools.omr.staged.pipeline import prepare_pages
        old = (me.PAD_ABOVE_STAFF_LINES, me.PAD_BELOW_STAFF_LINES)
        me.PAD_ABOVE_STAFF_LINES = me.PAD_BELOW_STAFF_LINES = 5.0
        try:
            cells3 = prepare_pages(pdf, [page], dpi=600)[0][1]
            c3 = [c for c in cells3 if (c.system_index, c.staff_index, c.measure_index) == key][0]
            print(f'   CONTROL (older selector, padding 5.0): shape {c3.image.shape} vs {arr.shape}; array equal: {c3.image.shape == arr.shape and bool(np.array_equal(c3.image, arr))}')
        finally:
            me.PAD_ABOVE_STAFF_LINES, me.PAD_BELOW_STAFF_LINES = old

if __name__ == '__main__':
    main()
