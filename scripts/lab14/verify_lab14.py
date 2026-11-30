"""Проверка сохранённых файлов без встроенного Python; параметры и реальные зависимости."""
from pathlib import Path
import bpy,math,json,hashlib
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'output/lab14';WORK=ROOT/'work/lab14';checks=[];measurements={}
def check(name,ok,details=None):
    checks.append({'check':name,'ok':bool(ok),'details':details})
    if not ok:print('FAIL',name,details,flush=True)
def signature(o):
    if o.type!='MESH':return None
    return hashlib.sha256(json.dumps({'vertices':[list(v.co) for v in o.data.vertices],'polygons':[list(p.vertices) for p in o.data.polygons]},separators=(',',':')).encode()).hexdigest()
def sc(code):return next(s for s in bpy.data.scenes if s.get('Код')==code)
def light(s,name):return next(o for o in s.objects if o.get('Основной источник') and o.get('Имя источника')==name)
def control(s):return next(o for o in s.objects if o.name==s['Код']+' Настройки эффектов')
def amount(nt,name):return nt.nodes[name].inputs[0].default_value
source=json.loads((WORK/'source-provenance.json').read_text(encoding='utf-8'));check('Исходник не изменён',hashlib.sha256((ROOT/source['source']).read_bytes()).hexdigest()==source['sha256'])
bpy.ops.wm.open_mainfile(filepath=str(OUT/'Лаба14_Blender.blend'),use_scripts=False);base=json.loads((WORK/'source-geometry.json').read_text(encoding='utf-8'));record=json.loads((WORK/'scenes.json').read_text(encoding='utf-8'))
check('25 сцен',len(bpy.data.scenes)==25);check('9 заданий и ИДЗ',set(x['task'] for x in record)==set(range(10))|{'ИДЗ'})
for rec in record:
    s=bpy.data.scenes[rec['scene']];code=rec['code'];bpy.context.window.scene=s;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    check(code+' камера и рендер',s.camera and s.render.engine=='CYCLES' and (s.render.resolution_x,s.render.resolution_y)==(1000,750))
    check(code+' скрытые этапы',any(c.name.startswith('Этапы') and c.hide_render and s.view_layers[0].layer_collection.children[c.name].exclude for c in s.collection.children))
    if rec['vestibule']:
        geo={o.get('Исходное имя'):o for o in s.objects if o.name.startswith(code+' ') and o.get('Исходное имя')}
        check(code+' 14 исходных объектов',len(geo)==14)
        for old in base:
            o=geo[old['name']];err=max(abs(a-b) for ra,rb in zip(o.matrix_world,old['matrix']) for a,b in zip(ra,rb));check(code+' матрица '+old['name'],err<1e-6)
            if old['type']=='MESH':check(code+' меш '+old['name'],signature(o)==old['mesh_sha256'])
        instances=[i for i in dg.object_instances if i.is_instance and i.parent and i.parent.original==geo['П-образный путь (Line)']];check(code+' 12 деревьев',len(instances)==12)
        for ob in s.objects:
            if ob.name.startswith(code+' ') and ob.get('Основной источник'):
                expected=80*ob['Множитель']*ob['Плотность тени'];check(ob.name+' мощность',abs(ob.data.energy-expected)<1e-4)
                if ob.constraints:
                    got=ob.evaluated_get(dg).matrix_world.to_quaternion()@Vector((0,0,-1));want=(ob.constraints[0].target.matrix_world.translation-ob.matrix_world.translation).normalized();check(ob.name+' Track To',got.dot(want)>.9999)
    nt=s.compositing_node_group
    if nt:
        c=control(s);check(code+' переключатель эффекта',nt.nodes.get('Показать эффект или оригинал') is not None and c['Эффекты включены']==1)
        for n in nt.nodes:
            if n.type=='R_LAYERS':check(code+' Render Layers собственная сцена',n.scene==s)
            if n.type=='MATH' and n.name in c and isinstance(c[n.name],(float,int)):check(code+' контроллер '+n.name,abs(n.inputs[0].default_value-c[n.name])<1e-4)
    measurements[code]={'objects':len(s.objects),'compositor_nodes':len(nt.nodes) if nt else 0,'task':s['Задание']}
for block in [*bpy.data.objects,*bpy.data.lights,*bpy.data.cameras,*bpy.data.materials,*bpy.data.worlds,*bpy.data.node_groups]:
    owners=[block,getattr(block,'node_tree',None)]
    for owner in owners:
        ad=getattr(owner,'animation_data',None)
        if ad:
            for fc in ad.drivers:check('Простой действующий драйвер '+owner.name,fc.driver.is_simple_expression and fc.driver.is_valid)
s=sc('02');r=s.world.node_tree.nodes['Градиент — средний цвет 0.75'];check('Gradient позиция0.75',any(abs(e.position-.75)<1e-6 for e in r.color_ramp.elements))
s=sc('03');im=s.world.node_tree.nodes['Растровый фон'].image;check('Bitmap упакован',bool(im.packed_file) and tuple(im.size)==(1600,900))
s=sc('04');movie=s.world.node_tree.nodes['Анимационный фон — 50 кадров'];check('Movie реально доступен',movie.image.source=='MOVIE' and Path(bpy.path.abspath(movie.image.filepath)).is_file(),movie.image.filepath);check('Movie циклический 50кадров с0',movie.image_user.use_cyclic and movie.image_user.use_auto_refresh and movie.image_user.frame_start==0 and movie.image_user.frame_duration==50 and s.frame_start==0 and s.frame_end==100 and s.render.fps==25)
check('Растровые изображения упакованы',all(i.packed_file or i.source in {'MOVIE','VIEWER','GENERATED'} for i in bpy.data.images))
s=sc('05a');check('Освещение отдельно от цвета',s.view_layers[0].use_pass_diffuse_direct and s.compositing_node_group.nodes.get('Диффузное освещение без цвета') is not None)
s=sc('05b');check('Логарифмическая цветная шкала',s.compositing_node_group.nodes.get('Логарифмическая шкала') is not None and s.compositing_node_group.nodes.get('Холодное к тёплому') is not None)
s=sc('06c');c=control(s);check('Fog50/90 и RGB',c['Near плотность %']==50 and c['Far плотность %']==90 and json.loads(s['Fog RGB sRGB'])==[190,150,255]);check('Mist дистанции3.5–8м',s.world.mist_settings.start==3.5 and s.world.mist_settings.depth==4.5)
s=sc('06e');v=next(o for o in s.objects if o.name=='06e Стелющийся туман');check('Слой Top0.07 Density100',v['Top м']==.07 and v['Density Max']==100 and v.active_material.node_tree.nodes.get('Horizon Noise') is not None)
s=sc('07');v=next(o for o in s.objects if o.name.startswith('07 Среда для объёмного'));check('Туман Fog заменён объёмом',s.compositing_node_group is None and v['Density Max']==10 and v.active_material.node_tree.nodes.get('Среда только внутри пирамиды') is not None)
for ob in s.objects:
    if ob.type=='LIGHT' and ob.name.startswith('07 '):check(ob.name+' вклад в рассеяние только Spot02',ob.visible_volume_scatter==('Spot02' in ob.name))
for code in ['08e','08f']:
    s=sc(code);check(code+' 200 штатных лучей',sum(n.inputs['Streaks'].default_value for n in s.compositing_node_group.nodes if n.name.startswith('Ray группа '))==200)
s=sc('08f');check('50 BlueCircle',len([n for n in s.compositing_node_group.nodes if n.name.startswith('Blue Circle ')])==50 and control(s)['Auto Secondary Qty']==50);check('Финал без Glow и Ring',s.compositing_node_group.nodes.get('Glow') is None and s.compositing_node_group.nodes.get('Ring') is None)
s=sc('08g');check('Настоящая маска MaterialID14',s.compositing_node_group.nodes['Material ID14'].inputs['Index'].default_value==14 and s.view_layers[0].use_pass_material_index)
s=sc('09a');check('UniformFlat1%',s.compositing_node_group.nodes['Uniform 1% — равномерный фильтр'].inputs['Type'].default_value=='Flat' and tuple(s.compositing_node_group.nodes['Проценты кадра в пиксели'].inputs[0].default_value)==(.009999999776482582,)*2)
s=sc('09d');check('Checker и две feather-маски',s.compositing_node_group.nodes.get('Map Mask — Checker') is not None and s.compositing_node_group.nodes.get('Feather Checker 5%') is not None and s.compositing_node_group.nodes.get('Feather 5%') is not None)
s=sc('10');check('Собственная тыква и новые источники',any(o.name=='10 Тыква — оболочка с созданным зубом' for o in s.objects) and len([o for o in s.objects if o.type=='LIGHT' and o.name.startswith('10 ')])==3 and s.camera.data.dof.use_dof)
# A controller change really updates the compositor without auto-run.
bpy.context.window.scene=sc('06c');c=control(bpy.context.scene);c['Near плотность %']=25;c.update_tag();bpy.context.view_layer.update();check('Управление Fog работает',abs(amount(bpy.context.scene.compositing_node_group,'Near плотность %')-25)<1e-5);c['Near плотность %']=50;c.update_tag();bpy.context.view_layer.update()
for code,name in [('02','Вестибюль08_Blender.blend'),('03','Вестибюль09_Blender.blend'),('05b','Вестибюль10_Blender.blend'),('06e','Вестибюль11_Blender.blend'),('07','Вестибюль12_Blender.blend'),('08f','Оптические_эффекты14_Blender.blend'),('09d','Blur14_Blender.blend'),('10','Собственная_сцена_ИДЗ14.blend')]:
    bpy.ops.wm.open_mainfile(filepath=str(OUT/name),use_scripts=False);check(name+' открывается нужная единственная сцена',len(bpy.data.scenes)==1 and bpy.context.scene.get('Код')==code)
r={'passed':all(x['ok'] for x in checks),'version':bpy.app.version_string,'checks':checks,'measurements':measurements};(WORK/'model-qa.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print('LAB14_MODEL_QA',r['passed'],len(checks),flush=True);assert r['passed']
