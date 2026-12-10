import sys
sys.path.insert(0,'/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-project-status-next-steps-cfb8e2/bc10530d-1c25-4811-96cb-f6261534b141/scratchpad')
from crops2416 import crop
RED=(255,0,0); BLU=(0,90,255)
# population 1: the one below-cut mark on the verified page (hand-truth box, red)
crop('brahms',0,(2230-260,3243-110,2275+260,3282+110),[([2230,3243,2275,3282],RED)],'pop1_brahms_p0_b4213_hollow_below_cut_0.225.png')
# population 2: 2.405 cases -- the at-bar sub-cut head/rest candidates (blue), cell window
C=[('litolff',14,'lit13_p14_m419_P4',(1330,2536,1470,2728),[([1404,2615,1427,2631],BLU),([1404,2614,1427,2635],BLU)]),
   ('litolff',16,'lit16_p16_m492_P5',(1016,2586,1134,2775),[]),
   ('litolff',2,'lit25_p02_m35_P9',(628,3193,758,3382),[([732,3303,754,3320],BLU),([631,3298,649,3332],BLU)]),
   ('litolff',14,'lit38_p14_m419_P11',(1330,3500,1470,3720),[([1409,3579,1433,3596],BLU),([1409,3578,1432,3598],BLU)]),
   ('brahms',16,'bra30_p16_m323_P13',(3846,6631,4404,6958),[([3886,6739,3925,6768],BLU)]),
   ('brahms',6,'bra34_p06_m101_P14',(2404,3400,2929,3795),[([2829,3538,2870,3572],BLU),([2655,3521,2687,3575],BLU),([2654,3571,2687,3610],BLU)])]
for plate,pg,nm,win,bx in C:
    x0,y0,x1,y1=win
    crop(plate,pg,(x0-40,y0-20,x1+40,y1+20),bx,'pop2_%s.png'%nm)
print('ok')
