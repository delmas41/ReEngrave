import json,pickle,random,pathlib,sys
from PIL import Image
ROOT=pathlib.Path('/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aa01d195eebb42c4f'); sys.path.insert(0,str(ROOT))
from tools.omr.preprocessing import render_page
LIB=pathlib.Path('/Users/seanjohnson/Desktop/ReEngrave/library')
d=pickle.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/2560/litolff_night.pkl','rb'));K=d['kept']
C=json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/2560/litolff_census.json'));B={b['cell']:b for b in C['bars']}
pdf=LIB/K['document_identity'][0]['detail']['edition_path']
lines={r['subject']:[float(x) for x in r['value']] for r in K['staff_lines']}
spc={r['subject']:float(r['value']) for r in K['staff_spacing']}
ext={r['subject']:[float(x) for x in r['value']] for r in K['staff_extent']}
def crop(cells,out,im_cache={}):
    out=pathlib.Path(out); out.mkdir(parents=True,exist_ok=True)
    for page,cell in sorted((B[c]['page'],c) for c in cells):
        if page not in im_cache:
            im_cache.clear(); im_cache[page]=Image.fromarray(render_page(str(pdf),page,dpi=600).rgb).convert('RGB')
        im=im_cache[page]; p=cell.split('/'); staff='staff/%s/%s/%s'%tuple(p[1:4])
        ln=lines[staff]; sp=spc[staff]; y0=int(ln[0]-8*sp); y1=int(ln[-1]+8*sp)
        ex=ext[staff]; cb=B[cell]['cell_box']
        left=im.crop((int(ex[0]-sp),y0,int(ex[0]+8*sp),y1)); bar=im.crop((int(cb[0]-1.5*sp),y0,int(cb[2]+1.5*sp),y1))
        gap=int(sp); sh=Image.new('RGB',(left.width+gap+bar.width,left.height),(255,255,255)); sh.paste(left,(0,0)); sh.paste(bar,(left.width+gap,0))
        sh.save(out/('%s.png'%cell.replace('cell/','').replace('/','-')))
if __name__=='__main__':
    cells=json.load(open(sys.argv[1])); crop(cells,sys.argv[2])
