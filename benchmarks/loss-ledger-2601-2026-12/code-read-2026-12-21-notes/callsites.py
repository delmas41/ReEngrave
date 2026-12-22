import ast,os,sys,collections
mods={'page_stems':['enabled','ring_width_enabled'],'page_beams':['enabled','retire_a_enabled'],'head_extent':['enabled'],'second_hollow':['enabled'],'positions':['positions_enabled'],'page_arcs':['enabled'],'export_unison':['tie_voice_enabled'],'page_claim_names':['enabled','boxes_enabled','rests_enabled'],'head_ink':['own_rows'],'stroke_map':['stack_two_heads_enabled','stem_stub_cut_enabled'],'stem_group_ink':['overhang_enabled'],'arcs_system':['erase_enabled']}
files=[]
for d,_,fs in os.walk('tools/omr/staged'):
    if '__pycache__' in d: continue
    files+=[os.path.join(d,f) for f in fs if f.endswith('.py')]
for m,fns in mods.items():
    print('==',m,sum(1 for _ in open(f'tools/omr/staged/{m}.py')))
    for f in sorted(files):
        t=ast.parse(open(f).read())
        alias={}
        for n in ast.walk(t):
            if isinstance(n,ast.ImportFrom):
                for a in n.names:
                    if a.name==m: alias[a.asname or a.name]='mod'
                    if n.module and n.module.split('.')[-1]==m and a.name in fns: alias[a.asname or a.name]='fn:'+a.name
            elif isinstance(n,ast.Import):
                for a in n.names:
                    if a.name.split('.')[-1]==m: alias[a.asname or a.name]='mod'
        own=f.endswith('/'+m+'.py')
        for n in ast.walk(t):
            if isinstance(n,ast.Call):
                fn=n.func
                if isinstance(fn,ast.Attribute) and isinstance(fn.value,ast.Name) and alias.get(fn.value.id)=='mod' and fn.attr in fns:
                    print('  ',f.replace('tools/omr/staged/',''),n.lineno,fn.value.id+'.'+fn.attr)
                elif isinstance(fn,ast.Name) and (alias.get(fn.id,'').startswith('fn:') or (own and fn.id in fns)):
                    print('  ',f.replace('tools/omr/staged/',''),n.lineno,fn.id+('(own)' if own else ''))
