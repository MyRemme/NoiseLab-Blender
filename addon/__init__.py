# SPDX-License-Identifier: GPL-3.0-or-later
"""NoiseLab native asset browser and quick import tools."""
from pathlib import Path
import json
import os
import bpy
from bpy.props import EnumProperty, IntProperty, PointerProperty, StringProperty
import bpy.utils.previews

HOME = Path(__file__).resolve().parent
ROOT = HOME / "NoiseLab"
LIB_NAME = "NoiseLab 4.0"
with (ROOT / 'source' / 'catalog.json').open(encoding='utf8') as file:
    catalog = json.load(file)
ROWS = catalog['rows']
MODULES = catalog['modules']
FAMILIES = sorted(set(row[1] for row in ROWS))
KINDS = sorted(set(row[2] for row in ROWS))
ALL = ('ALL', '全部分类', '显示全部材质与特效', 0)
SUB = {key: [('ALL','全部小类','显示本类所有条目',0)] +
    [(sub[:3],sub,'',i+1) for i,sub in enumerate(KINDS) if key=='ALL' or sub.startswith(key)]
    for key in ['ALL']+[f[0] for f in FAMILIES]}
SUB['NPR'] = [('ALL','全部 NPR 小类','',0)]+[(k[:3],k,'',j+1) for j,k in enumerate(t for t in KINDS if t[0] in 'GH')]
_cache = None
_pending = set()
PER_PAGE = 6

def _norm(path):
    return os.path.normcase(os.path.realpath(path))

def library():
    items = bpy.context.preferences.filepaths.asset_libraries
    return next((lib for lib in items if _norm(getattr(lib,'path','')) == _norm(ROOT)),None)

def connect():
    lib=library()
    if lib is not None and lib.name=='NoiseLab 3.1':
        lib.name=LIB_NAME
    if lib is None:
        if not (ROOT/'blender_assets.cats.txt').is_file():
            raise RuntimeError('缺少 NoiseLab 目录文件，请重新安装完整 ZIP')
        lib=bpy.context.preferences.filepaths.asset_libraries.new(name=LIB_NAME, directory=str(ROOT))
        lib.import_method='APPEND'
    return lib

def refresh(self,context):
    self.index=0

def family_change(self,context):
    self.kind='ALL'
    self.index=0

def change_mode(self,context):
    self.family='ALL'
    self.kind='ALL'
    self.query=''
    self.index=0

def subgroups(self,context):
    if self.mode=='NPR':return SUB['NPR']
    return SUB.get(self.family,SUB['ALL'])

class NL40_PG_State(bpy.types.PropertyGroup):
    mode: EnumProperty(name='类型',items=[('LOOK','全库','268 套材质和特效'),('NPR','NPR 64','非写实风格渲染'),('NOISE','噪波','16 种噪波节点')],update=change_mode)
    family: EnumProperty(name='分类',items=[ALL]+[(f[0],f,'',i+1) for i,f in enumerate(FAMILIES)],update=family_change)
    kind: EnumProperty(name='小类',items=subgroups,update=refresh)
    query: StringProperty(name='搜索',description='按编号、中文名或模块搜索',update=refresh,options={'TEXTEDIT_UPDATE','SKIP_SAVE'})
    index: IntProperty(default=0,min=0,options={'SKIP_SAVE'})

def selected_rows(st):
    noise=st.mode=='NOISE'
    groups=MODULES if noise else ROWS
    words=st.query.lower().split()
    return [r for r in groups if (noise or
        ((st.mode!='NPR' or r[1][0] in 'GH') and (st.family=='ALL' or r[1][0]==st.family) and (st.kind=='ALL' or r[2][:3]==st.kind)))
        and all(w in ' '.join(str(t) for t in (r[:4] if noise else r[:9])).lower() for w in words)]

def title(i):
    row=ROWS[i-1]
    return f'{i:03}  {row[3]} · {row[4]}'

def noise_title(i,geo):
    m=MODULES[i-1]
    return ('GN' if geo else 'SN')+f' {i:02}  {m[1]}  ·  {m[2]}'

def read_asset(filename,collection,name,assets_only=True):
    path=ROOT/filename
    if not path.is_file():
        raise RuntimeError('缺少 '+filename)
    with bpy.data.libraries.load(str(path),link=False,assets_only=assets_only) as (available,incoming):
        if name not in getattr(available,collection):
            raise RuntimeError('资产不存在  '+name)
        setattr(incoming,collection,[name])
    item=getattr(incoming,collection)[0]
    if item is None:raise RuntimeError('无法追加 '+name)
    if item.asset_data:item.asset_clear()
    return item

def add_object(context,obj):
    collection=context.collection
    if not collection or not collection.is_editable:
        collection=context.scene.collection
    collection.objects.link(obj)
    obj.location=context.scene.cursor.location.copy()
    obj.hide_viewport=False
    obj.hide_render=False
    context.view_layer.update()
    if obj.name in context.view_layer.objects:
        for current in context.selected_objects: current.select_set(False)
        obj.select_set(True)
        context.view_layer.objects.active=obj
        if context.space_data and context.space_data.type=='VIEW_3D' and context.space_data.local_view:
            obj.local_view_set(context.space_data,True)

def insert_tree(tree,number):
    is_geo=tree.bl_idname=='GeometryNodeTree'
    if not tree.is_editable or tree.bl_idname not in {'GeometryNodeTree','ShaderNodeTree'}:
        raise RuntimeError('请先打开一个可编辑的着色器或几何节点树')
    name=noise_title(number,is_geo)
    group=read_asset('01_Noise.blend','node_groups',name)
    for n in tree.nodes:n.select=False
    nd=tree.nodes.new('GeometryNodeGroup' if is_geo else 'ShaderNodeGroup')
    nd.node_tree=group
    nd.width=225
    nd.label=name
    return nd

def attach_inputs(tree,nd,x,y):
    is_geo=tree.bl_idname=='GeometryNodeTree'
    nd.location=(x,y)
    loc=tree.nodes.new('GeometryNodeInputPosition' if is_geo else 'ShaderNodeTexCoord')
    loc.location=(x-235,y)
    tree.links.new(loc.outputs['Position' if is_geo else 'Object'],nd.inputs['坐标'])
    if int(nd.node_tree.name[3:5]) in (7,9,12,14):
        fps=bpy.context.scene.render.fps/bpy.context.scene.render.fps_base
        if is_geo:
            tm=tree.nodes.new('GeometryNodeInputSceneTime')
            tm.location=(x-425,y-160)
            zero=tree.nodes.new('ShaderNodeMath')
            zero.operation='SUBTRACT'
            zero.label='起始帧归零'
            zero.location=(x-235,y-160)
            zero.inputs[1].default_value=1.0/fps
            tree.links.new(tm.outputs['Seconds'],zero.inputs[0])
            tree.links.new(zero.outputs[0],nd.inputs['时间'])
        else:
            time_input=nd.inputs['时间']
            d=time_input.driver_add('default_value')
            d.driver.expression='(frame-1)/'+repr(fps)
    nd.select=True
    tree.nodes.active=nd

@bpy.app.handlers.persistent
def safe_import(import_context, *unused):
    # A raw asset drop has no reliable destination yet. Only adjust local
    # copies of directly appended FX from this extension, never linked data
    # or dependencies of a complete panel. The button knows its target.
    for item in import_context.import_items:
        if item.id_type!='NODETREE' or not item.name.startswith('FX '):continue
        if item.append_action not in {'MAKE_LOCAL','COPY_LOCAL'} or 'INDIRECT_USAGE' in item.import_info:continue
        if not item.source_library or not item.id or item.id.library:continue
        path=Path(bpy.path.abspath(item.source_library.filepath))
        if path.name not in {'A.blend','B.blend','C.blend','D.blend','E.blend','F.blend','G.blend','H.blend'} or _norm(path.parent)!=_norm(ROOT):continue
        socket=item.id.interface.items_tree.get('细分')
        if socket is not None:
            socket.default_value=0

def apply_effect(obj,i,group):
    mod=obj.modifiers.new('NoiseLab · '+title(i),'NODES')
    try:
        mod.node_group=group
        item=group.interface.items_tree.get('细分')
        if item:
            # Evaluated topology can be much heavier than the original mesh.
            level=0 if (len(obj.modifiers)>1 or len(obj.data.polygons)>32) else (5 if len(obj.data.polygons)==1 else 2)
            getattr(mod.properties.inputs,item.identifier).value=level
        obj.update_tag()
    except Exception:
        obj.modifiers.remove(mod)
        raise
    return mod

def assign_material(obj,mat):
    slot=obj.active_material_index
    if obj.material_slots:
        s=obj.material_slots[slot]
        if obj.data.users>1 or not obj.data.is_editable:s.link='OBJECT'
        s.material=mat
    else:
        if obj.data.users>1 or not obj.data.is_editable:obj.data=obj.data.copy()
        obj.data.materials.append(mat)
    obj.update_tag()

class NL40_OT_Import(bpy.types.Operator):
    bl_idname='noiselab.import_item'
    bl_label='使用 NoiseLab 资产'
    bl_description='以本地副本追加，可撤销。成套对象放到 3D 游标处，材质替换活动材质槽，特效添加为新的几何节点修改器'
    bl_options={'REGISTER','UNDO'}
    kind: EnumProperty(name='操作',items=[('PANEL','添加成套面板',''),('MAT','应用材质',''),('FX','添加特效',''),('SAMPLE','噪波示例',''),('NODE','插入节点组','')])
    number: IntProperty(name='编号',min=1,max=len(ROWS))
    def execute(self,context):
        i=self.number
        try:
            if self.kind in {'NODE','SAMPLE'} and i>16:raise RuntimeError('噪波编号应为 01–16')
            if self.kind=='NODE':
                space=context.space_data
                if not space or space.type!='NODE_EDITOR' or not space.edit_tree:raise RuntimeError('请先打开节点树')
                tree=space.edit_tree
                nd=insert_tree(tree,i)
                x,y=space.cursor_location
                reg=next((r for r in context.area.regions if r.type=='WINDOW'),None)
                if reg is not None:x,y=reg.view2d.region_to_view(reg.width*.48,reg.height*.63)
                attach_inputs(tree,nd,x,y)
            else:
                if context.mode!='OBJECT':raise RuntimeError('请先切到物体模式')
                if self.kind=='SAMPLE':
                    ob=read_asset('01_Noise.blend','objects',noise_title(i,False),False)
                    add_object(context,ob)
                else:
                    file=ROWS[i-1][1][0]+'.blend'
                    if self.kind=='PANEL':
                        add_object(context,read_asset(file,'objects',title(i)))
                    else:
                        obj=context.active_object
                        if obj is None or obj.type!='MESH' or not obj.is_editable:
                            raise RuntimeError('请选中可编辑的网格物体')
                        if self.kind=='FX':
                            g=read_asset(file,'node_groups','FX '+title(i))
                            apply_effect(obj,i,g)
                        else:
                            assign_material(obj,read_asset(file,'materials',title(i)))
            return {'FINISHED'}
        except Exception as exc:
            self.report({'ERROR'},str(exc))
            return {'CANCELLED'}

# Stable identifiers stored in blender_assets.cats.txt
CATALOGS = {
    'NOISE':'3d409ac7-f0d5-5b35-8997-58bec7a98e96',
    'MAT':'41019e3f-a394-581d-80a2-8837b592acd5',
    'FX':'e183a7c3-6013-52eb-b4ab-e2ad3cb6332b',
    'PANEL':'d318d7f9-89b6-50d5-bf70-1fc1111ee31b',
    'SHADER':'845cad70-1a30-5e28-95c3-bc91285885c2',
    'GEO':'642dd05a-8d2b-55a8-a161-debefd46638d',
}

for record in (ROOT/'blender_assets.cats.txt').read_text(encoding='utf8').splitlines():
    parts=record.split(':')
    if len(parts)==3 and parts[1].startswith('04 成套面板/') and parts[1].count('/')==1 and parts[2][:1] in ('G','H'):
        CATALOGS[parts[2][0]]=parts[0]

class NL40_OT_Browser(bpy.types.Operator):
    bl_idname='noiselab.browser'
    bl_label='打开 NoiseLab 资产浏览器'
    bl_description='在当前工作区显示原生资产浏览器，直接拖入对象、材质或节点'
    folder: EnumProperty(name='资产类型',items=[('ALL','全部',''),('NOISE','噪波',''),('MAT','材质',''),('FX','几何特效',''),('PANEL','成套面板',''),('G','卡通光影',''),('H','笔触与版画','')])
    def execute(self,context):
        lib=connect()
        folder=self.folder
        if folder=='NOISE' and context.area.type=='NODE_EDITOR':
            folder={'ShaderNodeTree':'SHADER','GeometryNodeTree':'GEO'}.get(context.space_data.tree_type,folder)
        category=CATALOGS.get(folder)
        if hasattr(lib,'enabled') and not lib.enabled:lib.enabled=True
        screen=context.screen
        browser=next((a for a in screen.areas if a.type=='FILE_BROWSER' and a.ui_type=='ASSETS'),None)
        if browser is None:
            before={a.as_pointer() for a in screen.areas}
            if 'FINISHED' not in bpy.ops.screen.area_split(direction='VERTICAL',factor=.60):
                self.report({'WARNING'},'无法自动分区。请在编辑器类型中选择资产浏览器')
                return {'CANCELLED'}
            browser=next((a for a in screen.areas if a.as_pointer() not in before),None)
            if not browser:return {'CANCELLED'}
            browser.type='FILE_BROWSER'
            browser.ui_type='ASSETS'
        ptr=browser.as_pointer()
        label=lib.name
        tries=[0]
        def focus():
            try:
                tries[0]+=1
                ar=next((a for a in screen.areas if a.as_pointer()==ptr and a.ui_type=='ASSETS'),None)
                if ar:
                    params=ar.spaces.active.params
                    if params is not None:
                        params.asset_library_reference=label
                        params.filter_search=''
                        params.asset_catalog_visibility='CATALOG' if category else 'ALL'
                        if category:params.catalog_id=category
                        ar.tag_redraw()
                        _pending.discard(focus)
                        return None
                    if tries[0]<40:return .075
            except (ReferenceError,RuntimeError,TypeError) as exc:
                print('NoiseLab asset browser',exc)
            _pending.discard(focus)
            return None
        _pending.add(focus)
        bpy.app.timers.register(focus,first_interval=.1)
        return {'FINISHED'}

class NL40_OT_Select(bpy.types.Operator):
    bl_idname='noiselab.select_item'
    bl_label='切换 NoiseLab 预览'
    offset: IntProperty(min=0)
    def execute(self,context):
        context.window_manager.noiselab_state.index=self.offset
        return {'FINISHED'}

class NL40_OT_Gallery(bpy.types.Operator):
    bl_idname='noiselab.gallery'
    bl_label='打开完整离线预览'
    bl_description='在默认浏览器中查看成片、参数与实渲对照'
    def execute(self,context):
        return bpy.ops.wm.url_open(url=(ROOT/'index.html').as_uri())

class NL40_OT_Library(bpy.types.Operator):
    bl_idname='noiselab.library'
    bl_label='注册或修复 NoiseLab 资产库'
    def execute(self,context):
        lib=connect()
        if hasattr(lib,'enabled'):lib.enabled=True
        self.report({'INFO'},lib.name+'  '+str(ROOT))
        return {'FINISHED'}

def icon_for(row,noise):
    if _cache is None:return 0
    key=('N' if noise else 'P')+row[0]
    if key not in _cache:
        path=HOME/'icons'/('mod'+str(int(row[0]))+'.png') if noise else ROOT/'Previews'/(row[0]+'.png')
        if not path.is_file():return 0
        _cache.load(key,str(path),'IMAGE')
    return _cache[key].icon_id

def action(layout,kind,i,text,icon):
    op=layout.operator('noiselab.import_item',text=text,icon=icon)
    op.kind=kind
    op.number=i

def draw_library(context,layout):
    st=context.window_manager.noiselab_state
    header=layout.row(align=True)
    header.scale_y=1.15
    header.operator('noiselab.browser',text='打开资产浏览器',icon='ASSET_MANAGER')
    header.operator('noiselab.gallery',text='',icon='URL')
    shortcuts=layout.row(align=True)
    for key,label in [('NOISE','噪波'),('MAT','材质'),('FX','特效'),('PANEL','成套')]:
        shortcuts.operator('noiselab.browser',text=label).folder=key
    layout.separator(factor=.6)
    layout.row(align=True).prop(st,'mode',expand=True)
    noise=st.mode=='NOISE'
    if not noise:
        col=layout.column(align=True)
        if st.mode=='NPR':
            quick=col.row(align=True)
            quick.operator('noiselab.browser',text='卡通光影',icon='ASSET_MANAGER').folder='G'
            quick.operator('noiselab.browser',text='笔触版画',icon='ASSET_MANAGER').folder='H'
        else:col.prop(st,'family',text='')
        col.prop(st,'kind',text='')
    layout.prop(st,'query',text='',icon='VIEWZOOM')
    rows=selected_rows(st)
    if not rows:
        layout.label(text='没有匹配项，请清空搜索或更换分类',icon='INFO')
        return
    current=min(st.index,len(rows)-1)
    start=current//PER_PAGE*PER_PAGE
    bar=layout.row(align=True)
    left=bar.row(align=True);left.enabled=start>0
    left.operator('noiselab.select_item',text='',icon='TRIA_LEFT').offset=max(0,start-PER_PAGE)
    bar.label(text=f'  {current+1} / {len(rows)}    ·    {start//PER_PAGE+1} / {(len(rows)+PER_PAGE-1)//PER_PAGE} 页')
    right=bar.row(align=True);right.enabled=start+PER_PAGE<len(rows)
    right.operator('noiselab.select_item',text='',icon='TRIA_RIGHT').offset=start+PER_PAGE
    listing=layout.column(align=True)
    for j,r in enumerate(rows[start:start+PER_PAGE],start=start):
        title_text=r[1]+' · '+r[2] if noise else r[3]+' · '+r[4]
        listing.operator('noiselab.select_item',text=r[0]+'  '+title_text,
                         icon_value=icon_for(r,noise),depress=j==current).offset=j
    r=rows[current]
    i=int(r[0])
    preview=layout.box()
    icon=icon_for(r,noise)
    if icon:
        row=preview.row();row.alignment='CENTER';row.template_icon(icon_value=icon,scale=5.2)
    preview.label(text=r[0]+'  '+(r[1] if noise else r[3]+' · '+r[4]))
    preview.label(text=r[2] if noise else r[2]+'   /   '+r[5])
    if noise:
        space=context.space_data
        ed=space and space.type=='NODE_EDITOR'
        if ed:
            dest=layout.row()
            dest.enabled=bool(space.edit_tree and space.edit_tree.bl_idname in {'ShaderNodeTree','GeometryNodeTree'})
            action(dest,'NODE',i,'插入节点并连接坐标','NODETREE')
        else:layout.label(text='在节点编辑器侧栏可直接插入',icon='INFO')
        add=layout.row();add.enabled=context.mode=='OBJECT'
        action(add,'SAMPLE',i,'在游标处添加噪波示例','MESH_PLANE')
    else:
        add=layout.row();add.scale_y=1.2;add.enabled=context.mode=='OBJECT'
        if i>=205:
            action(add,'PANEL',i,'添加 NPR 曲面示例','MESH_UVSPHERE')
        else:
            action(add,'PANEL',i,'在游标处添加成套面板','MESH_PLANE')
        obj=context.active_object
        apply=layout.column(align=True)
        apply.enabled=bool(context.mode=='OBJECT' and obj and obj.type=='MESH' and obj.is_editable)
        action(apply,'MAT',i,'替换活动材质槽','MATERIAL')
        action(apply,'FX',i,'添加特效与配套材质','GEOMETRY_NODES')
        if apply.enabled and any(m.type=='NODES' and m.show_viewport and m.node_group and
                m.node_group.name.startswith('FX ') and '细分' in m.node_group.interface.items_tree for m in obj.modifiers):
            layout.label(text='当前特效会覆盖材质槽',icon='INFO')
            layout.label(text='换材质前请先停用旧特效')
        if apply.enabled:
            for md in reversed(list(obj.modifiers)):
                if md.type!='NODES' or not md.node_group or not md.show_viewport or not md.node_group.name.startswith('FX '):continue
                sockets=md.node_group.interface.items_tree
                if all(sockets.get(k) for k in ('光向角','光源仰角','描边宽度')):
                    nl=layout.box()
                    nl.label(text='当前物体 · '+md.node_group.name[:6])
                    for k in ('光向角','光源仰角','描边宽度'):
                        control=getattr(md.properties.inputs,sockets[k].identifier,None)
                        if control:nl.prop(control,'value',text=k,slider=True)
                break
        if not apply.enabled:layout.label(text='选中网格即可单独应用',icon='INFO')
    layout.operator('noiselab.gallery',text='离线预览与使用说明',icon='URL')

class NL40_PT_Viewport(bpy.types.Panel):
    bl_idname='NL40_PT_Viewport'
    bl_label='NoiseLab  4.0.1'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='NoiseLab'
    def draw(self,context):draw_library(context,self.layout)

class NL40_PT_Nodes(bpy.types.Panel):
    bl_idname='NL40_PT_Nodes'
    bl_label='NoiseLab  4.0.1'
    bl_space_type='NODE_EDITOR'
    bl_region_type='UI'
    bl_category='NoiseLab'
    @classmethod
    def poll(cls,context):
        return context.space_data.tree_type in {'GeometryNodeTree','ShaderNodeTree'}
    def draw(self,context):draw_library(context,self.layout)

class NL40_Preferences(bpy.types.AddonPreferences):
    bl_idname=__package__
    def draw(self,context):
        lib=library()
        self.layout.label(text=(lib.name+' · 836 个资产' if lib else '尚未注册资产库'))
        self.layout.label(text=str(ROOT))
        self.layout.operator('noiselab.library',icon='ASSET_MANAGER')
        self.layout.operator('noiselab.gallery',icon='URL')

CLASSES=(NL40_PG_State,NL40_OT_Import,NL40_OT_Browser,NL40_OT_Select,
         NL40_OT_Gallery,NL40_OT_Library,NL40_PT_Viewport,NL40_PT_Nodes,NL40_Preferences)

def register():
    global _cache
    for cls in CLASSES:bpy.utils.register_class(cls)
    bpy.types.WindowManager.noiselab_state=PointerProperty(type=NL40_PG_State,options={'SKIP_SAVE'})
    _cache=bpy.utils.previews.new()
    connect()
    bpy.app.handlers.blend_import_post.append(safe_import)

def unregister():
    global _cache
    if safe_import in bpy.app.handlers.blend_import_post:
        bpy.app.handlers.blend_import_post.remove(safe_import)
    for timer in tuple(_pending):
        if bpy.app.timers.is_registered(timer):bpy.app.timers.unregister(timer)
    _pending.clear()
    if _cache is not None:
        bpy.utils.previews.remove(_cache)
        _cache=None
    del bpy.types.WindowManager.noiselab_state
    for cls in reversed(CLASSES):bpy.utils.unregister_class(cls)
