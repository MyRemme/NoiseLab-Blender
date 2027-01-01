"""Run with blender -b -t 3 --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 --python build_all.py"""
import bpy,json,time,re,shutil,sys,hashlib,zipfile
import numpy as np
from pathlib import Path
assert bpy.app.background
HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'NoiseLab'
OUT=HERE/'NoiseLab_268.blend'
CAT=HERE/'blender_assets.cats.txt'
B=bpy.data
start=time.monotonic()
def say(*x):print(round(time.monotonic()-start,1),*x,flush=True)
guide="""NoiseLab 4.0.1 · 全预设合集
用 Blender 5.2.2 或更新版本打开 NoiseLab_268.blend。在右上角场景下拉框切换八大类 A–H 及独立噪波示例。每个大类只加载一页到当前视图，可在大纲视图按小类隐藏不需要的集合。
初始为平面光照的顶点色快速预览。Z → 材质预览查看完整材质与描边，F12 渲染当前场景。按空格播放，选中对象，在扳手页调节修改器。NPR 使用内置方向光，调节光向角、光源仰角和描边宽度。
共 268 套物体、268 个材质、268 个几何特效，16 组噪波各含 SN 和 GN 版本。若本机已装 NoiseLab 插件，无需再次注册。单独作为资产库时，将工程和 blender_assets.cats.txt 放在同一目录，偏好设置 → 文件路径 → 资产库，添加这个目录。在高面数网格上单独使用旧版 A–D 特效时要注意原生细分默认值，建议通过 NoiseLab 插件添加。
"""
def build():
    shutil.copy2(SRC/CAT.name,CAT)
    rows=json.loads((SRC/'source/catalog.json').read_text(encoding='utf8'))['rows']
    assert len(rows)==268
    (HERE/'使用说明.txt').write_text(guide,encoding='utf-8-sig')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    win=bpy.context.window;empty=win.scene
    names={r[1][0]:r[1] for r in rows}
    names['01_Noise']='N 噪波节点 · 16 组'
    contexts={};kernels={}
    for key in ['01_Noise',*'ABCDEFGH']:
        with B.libraries.load(str(SRC/(key+'.blend')),link=False) as (lib,dst):
            dst.scenes=lib.scenes
            if key=='01_Noise':dst.node_groups=lib.node_groups
        sc=dst.scenes[0];sc.use_fake_user=True;sc.name=names[key]
        contexts[key]=sc
        sc.render.use_persistent_data=False
        sc.render.filepath='//renders/'+key+'_'
        sc.cycles.samples=5;sc.cycles.device='CPU'
        sc.cycles.max_bounces=1;sc.cycles.use_denoising=False
        sc.display.shading.color_type='VERTEX';sc.display.shading.light='FLAT'
        sc.camera.data.passepartout_alpha=1
        sc['快速使用']='右上角切换场景，空格播放，扳手页调节。Z → 材质预览查看完整材质。'
        for col in sc.collection.children:
            if re.match(r'^[A-H]\d\d ',col.name):col.color_tag=f'COLOR_{ord(col.name[0])-64:02d}'
        for obj in sc.objects:
            if obj.type in {'CAMERA','LIGHT','FONT'}:obj.hide_select=True
        if key=='01_Noise':
            kernels={g.name:g for g in B.node_groups if g.name.startswith(('SN ','GN '))}
            assert len(kernels)==32,len(kernels)
            for g in kernels.values():g.use_fake_user=True
        else:
            for g in list(B.node_groups):
                if g.name.startswith(('SN ','GN ')) and g.name not in kernels:
                    root=re.sub(r'\.\d+$','',g.name)
                    assert root in kernels,(g.name,root)
                    g.user_remap(kernels[root]);B.node_groups.remove(g)
        say(key,len(sc.objects),sum(1 for ob in sc.objects if ob.asset_data),len(B.node_groups))
    win.scene=contexts['G'];B.scenes.remove(empty)
    for lib in list(B.libraries):
        assert not lib.users_id,(lib.name,[x.name for x in lib.users_id][:5])
        B.libraries.remove(lib)
    assert not [x for x in B.user_map() if x.library]
    n=sum(1 for target in [B.node_groups,B.objects,B.materials] for x in target if x.asset_data)
    say('assets',n)
    assert n==836,n
    t=B.texts.new('START · NoiseLab 4.0.1');t.write(guide+'\n')
    for r in rows:t.write(r[0]+'    '+r[2]+'    '+r[3]+' · '+r[4]+'\n')
    for a in win.screen.areas:
        if a.type=='PROPERTIES':a.spaces.active.context='MODIFIER'
        if a.type=='VIEW_3D':
            v=a.spaces.active
            v.camera=win.scene.camera
            v.shading.type='SOLID';v.shading.color_type='VERTEX';v.shading.light='FLAT'
            v.shading.show_specular_highlight=False
            v.overlay.show_overlays=False;v.show_gizmo=False
            v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=9
    say('saving')
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT),relative_remap=False,compress=True)
    say('saved',OUT.stat().st_size)
if __name__=='__main__':build()
