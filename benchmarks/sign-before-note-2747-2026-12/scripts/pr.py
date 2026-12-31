import pickle,json,PIL.Image,PIL.ImageDraw,collections
exec(open('crop.py').read())
S=pickle.load(open('sel.pkl','rb'))
OUT='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab23ac636ed502ed2/out/print/sign-before-note-1230/'
o69=pickle.load(open('lit69.pkl','rb'))[0]
L69=json.load(open('led69/ledger.json'))['lost']
def go(name,r,o,pgimg,sp):
    b=[x for x in o[r['evidence']['box']] if x['quantity']=='glyph_box'][0]['detail']['bbox_page_px']
    pre='glyph/%d/%d/%d/'%(r['page'],r['system'],r['staff'])
    hdr=[]
    for s,l in o.items():
        if s.startswith(pre+'0/'):
            for x in l:
                if x['quantity']=='glyph_box':
                    c=x['value'][0] if isinstance(x['value'],list) else x['value']
                    if c.startswith(('clef','key')): hdr.append(x['detail']['bbox_page_px'])
    y=(b[1]+b[3])/2
    main=pgimg.crop((int(b[0]-9*sp),int(y-9*sp),int(b[2]+5*sp),int(y+9*sp)))
    d=PIL.ImageDraw.Draw(main); d.rectangle([9*sp-2.6*sp,9*sp-2.2*sp,9*sp-3,9*sp+2.2*sp],outline=(220,0,0),width=2)
    parts=[main]
    if hdr:
        hx0=min(h[0] for h in hdr)-1.5*sp; hx1=min(max(h[2] for h in hdr)+1*sp,hx0+11*sp)
        parts=[pgimg.crop((int(hx0),int(y-9*sp),int(hx1),int(y+9*sp))),main]
    W=sum(p.width for p in parts)+40*(len(parts)-1)
    c=PIL.Image.new('RGB',(W,parts[0].height),(160,160,160)); x=0
    for p in parts: c.paste(p,(x,0)); x+=p.width+40
    c.save(OUT+name); print(name,c.size,len(hdr))
def fromS(i,name):
    _,r,p,b=S[i]; o,v=data(r)
    go(name,r,o,img(pl(r),r['page']),28 if pl(r)=='bra' else 30.8)
fromS(13,'1_brahms_p19_bassoon_bar362_bass_two_flats_stacked.png')
fromS(8,'2_brahms_p14_viola_bar276_alto_sharp_and_natural_stacked.png')
fromS(33,'3_litolff_p5_clarinet_bar155_treble_sharp_and_natural_stacked.png')
r=[x for x in L69 if x['where']=='Clarinet bar 296' and x['first_loss'] and x['loss']=='note: accidental only'][0]
go('4_litolff_p9_clarinet_bar296_treble_two_sharps_stacked.png',r,o69,PIL.Image.open('lit9.png').convert('RGB'),30.8)
fromS(37,'5_litolff_p9_oboe_bar283_treble_natural_against_barline.png')
fromS(1,'6_brahms_p1_violin_bar9_treble_natural_not_read.png')
