"""2.515: what staff space the REAL training loader shows (as 2.110 verify_shown did).  Builds ultralytics' own training dataset from the
catalog with this run's hyperparameters (imgsz 640, scale 0, mosaic default, no flips) and compares, for the notehead family, the box
heights in the packed canvases (16 px a staff space by construction) with the box heights in the loaded, augmented images.  If the loader
rescaled anything the ratio moves off 1.  Also prints the loader's resize of each canvas (load_image ratio).
    PYTHONPATH=. python3 verify_loader.py CATALOG_YAML"""
import sys, json, numpy as np, yaml
from ultralytics.cfg import get_cfg
from ultralytics.data import build_yolo_dataset
from ultralytics.data.utils import check_det_dataset
cat = sys.argv[1]
cfg = get_cfg(overrides=dict(data=cat, imgsz=640, fliplr=0.0, flipud=0.0, hsv_h=0.0, hsv_s=0.0, scale=0.0))
data = check_det_dataset(cat)
names = data['names']
head = [i for i, n in names.items() if n.startswith('noteheadBlack')]
ds = build_yolo_dataset(cfg, data['train'], batch=4, data=data, mode='train', rect=False, stride=32)
raw, loaded, ratios = [], [], []
for i in range(0, len(ds.labels)):
    lb = ds.labels[i]
    for c, b in zip(lb['cls'].ravel(), lb['bboxes']):
        if int(c) in head: raw.append(b[3] * 640)
for i in range(60):
    im, (h0, w0), (h, w) = ds.load_image(i % len(ds))
    ratios.append(h / h0)
    s = ds[i % len(ds)]
    cls = s['cls'].ravel().numpy(); bb = s['bboxes'].numpy(); H = s['img'].shape[1]
    for c, b in zip(cls, bb):
        if int(c) in head: loaded.append(b[3] * H)
r = dict(canvases=len(ds), loader_resize_ratio=dict(min=float(min(ratios)), max=float(max(ratios))),
         blackhead_box_h_packed=dict(n=len(raw), p10=float(np.percentile(raw, 10)), median=float(np.median(raw)), p90=float(np.percentile(raw, 90))),
         blackhead_box_h_loaded_augmented=dict(n=len(loaded), p10=float(np.percentile(loaded, 10)), median=float(np.median(loaded)), p90=float(np.percentile(loaded, 90))))
r['ratio_loaded_to_packed_median'] = round(r['blackhead_box_h_loaded_augmented']['median'] / r['blackhead_box_h_packed']['median'], 3)
print(json.dumps(r, indent=1))
