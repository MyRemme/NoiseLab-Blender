"""Refresh only the affected ID previews and their packed contact sheets."""
from pathlib import Path
import bpy,hashlib,json,sys
assert bpy.app.background
root=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def icons(i):
    ob=next(o for o in bpy.context.scene.objects if o.get('编号')==i)
    return (ob,ob.active_material,ob.modifiers[0].node_group)
results={}
targets={'E':[143,147,151,167,170],'F':[188,203]}
selection=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for k in (selection or targets):
    results={}
    f=root/(k+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=True,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    for i in targets[k]:
        for block in icons(i):
            with bpy.context.temp_override(id=block):
                assert bpy.ops.ed.lib_id_load_custom_preview(filepath=str(root/'Previews'/f'{i}.png'))=={'FINISHED'}
            assert block.preview and min(block.preview.image_size)>0
    name=f'Atlas_{k}.png'
    old,=[im for im in bpy.data.images if name in im.filepath]
    nm=old.name
    new=bpy.data.images.load(str(root/'Previews'/name),check_existing=False)
    new.pack();new.filepath='//Previews/'+name;new.use_fake_user=True
    old.user_remap(new);old.use_fake_user=False;bpy.data.images.remove(old);new.name=nm
    bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True,relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=True,use_scripts=False)
    atlas,=[im for im in bpy.data.images if name in im.filepath]
    assert sha(atlas.packed_file.data)==sha((root/'Previews'/name).read_bytes())
    for i in targets[k]:
        digests=[sha(bytes(memoryview(__import__('array').array('i',x.preview.image_pixels)))) for x in icons(i)]
        assert len(set(digests))==1
        results[str(i)]=dict(atlas=sha(atlas.packed_file.data),icons=digests,blend=sha(f.read_bytes()))
    (root/'QA/EF_402'/('embedded_'+k+'.json')).write_text(json.dumps(results,indent=2),encoding='utf8')
print('REFRESH_OK')