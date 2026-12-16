"""2.515 training hook: fine-tune ONLY production's box part (model.22.cv2.*).  Everything else is held fixed:
  - requires_grad False on every parameter outside model.22.cv2 (set in on_train_start, AFTER ultralytics' _setup_train turned them all on;
    a parameter with no grad is skipped by the optimizer, weight decay included);
  - every BatchNorm in eval mode with momentum 0 at train start, each epoch start and each batch start (2.4b train_bnfrozen.py), so no
    running statistic moves and batch statistics are never used -- the cv2 BNs included (they are part of the box part, but their
    statistics are held too: the brief allows only cv2.* to differ, and a frozen-statistics tune of the box part is the stricter test).
  - the DFL is always frozen by ultralytics.
Each saved epoch's EMA is then ASSEMBLED onto production: production's file, with only its model.22.cv2.* tensors replaced
(assemble.py).  The raw epoch file is kept for control 1 (how much of the rest moved by EMA rounding alone).
    python3 train_box_only.py --data CAT --weights PROD --project P --name N --epochs 5 --imgsz 640 --batch 4 --seed 0
"""
import argparse, json, sys
from pathlib import Path
ap = argparse.ArgumentParser()
for k in ("data", "weights", "project", "name", "device"): ap.add_argument("--" + k)
for k in ("epochs", "imgsz", "batch", "seed"): ap.add_argument("--" + k, type=int)
ap.add_argument("--lr0", type=float, default=1e-4)
a = ap.parse_args()
import torch.nn as nn
from ultralytics import YOLO

TRAIN = "model.22.cv2."


def hold(trainer, first=False):
    m = trainer.model
    nb = 0
    for mod in m.modules():
        if isinstance(mod, nn.modules.batchnorm._BatchNorm):
            mod.eval(); mod.momentum = 0.0; nb += 1
    if first:
        n_on = n_off = 0
        for k, v in m.named_parameters():
            on = TRAIN in k and ".dfl" not in k
            v.requires_grad = on
            if on: n_on += v.numel()
            else: n_off += v.numel()
        print(f"[box-only] trainable params {n_on} (model.22.cv2.*), held {n_off}; {nb} BatchNorm layers eval, momentum 0", flush=True)


model = YOLO(a.weights)
model.add_callback("on_train_start", lambda t: hold(t, first=True))
model.add_callback("on_train_epoch_start", hold)
model.add_callback("on_train_batch_start", hold)
kw = dict(data=a.data, epochs=a.epochs, imgsz=a.imgsz, batch=a.batch, nbs=a.batch, device=a.device or "mps", patience=99, project=a.project, name=a.name,
          workers=2, fliplr=0.0, flipud=0.0, hsv_h=0.0, hsv_s=0.0, scale=0.0, optimizer="AdamW", lr0=a.lr0, warmup_epochs=0.0,
          save_period=1, seed=a.seed, val=False, plots=False, amp=False)
print("[box-only] train kwargs", json.dumps(kw), flush=True)
model.train(**kw)
