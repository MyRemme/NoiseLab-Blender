"""Read-only scan of catalog paths, native asset flags and drag targets in NoiseLab."""
from pathlib import Path
import bpy, json, sys, hashlib, collections
from uuid import UUID
assert bpy.app.background
here=Path(__file__).resolve().parent
src=Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else here.parent
catalogs={}
for l in (src/'blender_assets.cats.txt').read_text(encoding='utf-8-sig').splitlines():
    if not l.strip() or l.startswith('#') or l.startswith('VERSION'):continue
    id,path,leaf=l.split(':')
    assert id==str(UUID(id)) and id not in catalogs and path not in catalogs.values() and leaf==path.split('/')[-1]
    catalogs[id]=path
for path in catalogs.values():
    if '/' in path:assert path.rsplit('/',1)[0] in catalogs.values(),path
data=json.loads((src/'source/catalog.json').read_text(encoding='utf8'))
expected={}
for n,row in enumerate(data['modules'],1):
    for kind,part in [('SN','着色器'),('GN','几何节点')]:
        name=kind+f' {n:02}  '+row[1]+'  ·  '+row[2]
        expected['01_Noise','node_groups',name]=('01 噪波/'+part,kind)
for row in data['rows']:
    label=row[0]+'  '+row[3]+' · '+row[4]
    for key,field,prefix,directory in [
         ('MAT','materials','','02 材质'),('FX','node_groups','FX ','03 几何特效'),('PANEL','objects','','04 成套面板')]:
        expected[row[1][0],field,prefix+label]=(directory+'/'+row[1]+'/'+row[2],key)
assert len(expected)==836 and len(catalogs)==126
items=[]
issues=[]
found=set()
sizes=collections.Counter()
parts=collections.Counter()
output={'blender':bpy.app.version_string,'files':{},'issues':issues,'assets':items}
for stem in ('01_Noise','A','B','C','D','E','F','G','H','Shot_001','Shot_005','Shot_009'):
    file=src/(stem+'.blend')
    before=len(items)
    with bpy.data.libraries.load(str(file),assets_only=True,link=False) as (native,none):
        marked={(field,name) for field in ('objects','materials','node_groups') for name in getattr(native,field)}
        assert marked=={(f,n) for t,f,n in expected if t==stem},(stem,marked)
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    local=collections.Counter()
    for attr in bpy.data.bl_rna.properties:
        if attr.type!='COLLECTION' or attr.identifier=='all_ids':continue # aggregate view aliases typed collections
        field=attr.identifier
        for block in getattr(bpy.data,field):
            if not getattr(block,'asset_data',None): continue
            expected_path,key=expected.get((stem,field,block.name),(None,'unexpected'))
            path=catalogs.get(block.asset_data.catalog_id)
            item={'file':file.name,'kind':key,'data':field,'name':block.name,'path':path,'uuid':block.asset_data.catalog_id}
            size=tuple(block.preview.image_size) if block.preview else (0,0)
            sizes[size]+=1
            item['preview_px']=size
            if min(size)>0 and len(set(block.preview.image_pixels))<2:issues.append(['blank preview',block.name])
            if min(size)<16:issues.append(['preview',stem,block.name])
            if not expected_path or path!=expected_path:issues.append(['catalog',stem,expected_path,path,block.name])
            if key in ('SN','GN','FX'):
                item['tree_type']=block.bl_idname
                item['modifier']=getattr(block,'is_modifier',False)
                if block.bl_idname!=('ShaderNodeTree' if key=='SN' else 'GeometryNodeTree'):issues.append(['tree_type',block.name])
                if key=='FX':
                    if not block.is_modifier: issues.append(['modifier flag',block.name])
                    pins=list(block.interface.items_tree)
                    geoms=[p.in_out for p in pins if getattr(p,'socket_type',None)=='NodeSocketGeometry']
                    if set(geoms)!={'INPUT','OUTPUT'}:issues.append(['modifier interface',block.name])
                    item['subdivision_default']=block.interface.items_tree['细分'].default_value
                if key=='GN' and block.is_modifier:issues.append(['unexpected modifier',block.name])
                if any(not l.is_valid for l in block.links):issues.append(['invalid sockets',block.name])
            if key=='PANEL':
                mat=block.data.materials[0]
                mod=block.modifiers[0]
                if block.type!='MESH' or mat.name!=block.name or not mat.asset_data or mod.type!='NODES' or mod.node_group.name!='FX '+block.name or not mod.node_group.asset_data:issues.append(['panel relationships',block.name])
            if key=='MAT' and (not block.node_tree or not any(n.type=='OUTPUT_MATERIAL' for n in block.node_tree.nodes)):issues.append(['material',block.name])
            found.add((stem,field,block.name))
            items.append(item)
            parts[key]+=1
            local[key]+=1
    assert sum(1 for block in bpy.data.all_ids if block.asset_data)==len(items)-before
    output['files'][file.name]={'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'assets':len(items)-before,'per_kind':local,'assets_only_count':len(marked)}
    print(file.name,'native assets',len(items)-before,dict(local),flush=True)
missing=sorted(set(expected)-found)
if missing:issues.append(['missing',missing])
leaves={x for x in catalogs.values() if not any(n.startswith(x+'/') for n in catalogs.values())}
population=collections.Counter(i['path'] for i in items)
if set(population)!=leaves:issues.append(['unmatched catalog leaves',sorted(leaves-set(population))])
output['summary']={'asset_count':len(items),'categories':len(catalogs),'leaves':len(leaves),'distribution':parts,'size_count':{str(k):v for k,v in sizes.items()},'by_catalog':population}
result=src/'QA'/('catalog_audit_'+bpy.app.version_string.split(' ')[0]+'.json')
result.write_text(json.dumps(output,ensure_ascii=False,indent=1),encoding='utf8')
print('total',len(items),'previews',sizes,'issues',len(issues),issues[:2],flush=True)
assert not issues and len(items)==836
