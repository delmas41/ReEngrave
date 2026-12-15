import re,sys,collections
pats={'head refused stem_end_ink_disagrees':rb'"reason":"stem_end_ink_disagrees"','head refused stem_end_ink_only':rb'"reason":"stem_end_ink_only"',
'head refused wide_box_unread':rb'"reason":"wide_box_unread"','head refused stacked_head_duplicate':rb'"reason":"stacked_head_duplicate"',
'word candidate no_reading':rb'"quantity":"direction_word","reader":"[a-z_]+","frame":"[a-z:0-9]+","reason":"no_reading"',
'hairpin seen, refused (wedge_box abstain with box)':rb'"quantity":"wedge_box","reader":"cv_hairpins","frame":"page","reason":"below_threshold"',
'unboxed rest shape observed':rb'"quantity":"unboxed_rest_shape"',
'stem-slash stroke under its cut (one_sided/not_at_an_angle)':rb'"reason":"(?:one_sided|not_at_an_angle)","left_reach"',
'page_span arc refused':rb'"quantity":"page_span","reader":"[a-z_]+","frame":"page","reason"'}
C=collections.Counter(); f=open(sys.argv[1],'rb'); tail=b''
while True:
    b=f.read(1<<26)
    if not b: break
    s=tail+b
    for k,p in pats.items(): C[k]+=len(re.findall(p,s[:len(s)-400] if b else s))
    tail=s[len(s)-400:]
for k,v in C.items(): print(sys.argv[1].split('/')[-1][:20],k,v)
