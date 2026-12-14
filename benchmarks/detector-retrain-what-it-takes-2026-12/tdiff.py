import sys, torch
W='/Users/seanjohnson/Desktop/ReEngrave/omr-weights/'
def sd(p):
    ck=torch.load(W+p, map_location='cpu', weights_only=False)
    m=ck.get('ema') or ck['model']
    return {k:v.float() for k,v in m.state_dict().items()}
P=sd('deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt')
others={'ft0903':'deepscoresv2-yolov8l-hollow-ft-2026-09-03.pt','d25e0':'round5-sweep/distill25/epoch0.pt','pre2048':'deepscoresv2-yolov8l-imgsz2048-ft-30ep.pt'}
for name,p in others.items():
    O=sd(p)
    groups={'backbone/neck(0-21)':0,'cv2 box':0,'dfl':0,'cv3 hidden(.0/.1)':0,'cv3 class rows(.2)':0}
    tot={k:0 for k in groups}
    for k,v in P.items():
        if k not in O: continue
        if k.startswith('model.22.cv2'): g='cv2 box'
        elif k.startswith('model.22.dfl'): g='dfl'
        elif k.startswith('model.22.cv3') and '.2.' in k[len('model.22.cv3.0'):]: g='cv3 class rows(.2)'
        elif k.startswith('model.22.cv3'): g='cv3 hidden(.0/.1)'
        else: g='backbone/neck(0-21)'
        tot[g]+=1
        if v.shape!=O[k].shape or not torch.equal(v,O[k]): groups[g]+=1
    print('prod vs',name,{g:f'{groups[g]}/{tot[g]} differ' for g in groups})
