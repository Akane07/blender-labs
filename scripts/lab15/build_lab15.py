"""Три задания: материалы Arch&Design и Daylight, аналоги Cycles5.2."""
from pathlib import Path
import bpy,sys,math,json,hashlib
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent));import lab15_nodes as N
OUT=ROOT/'output/lab15';WORK=ROOT/'work/lab15';OUT.mkdir(parents=True,exist_ok=True);WORK.mkdir(parents=True,exist_ok=True)
RECORD=[];SOURCES={};SIGNATURES={}
def signature(o):
 r={'type':o.type,'matrix':[list(x) for x in o.matrix_world]}
 if o.type=='MESH':r['mesh']=hashlib.sha256(json.dumps({'v':[list(v.co) for v in o.data.vertices],'p':[list(p.vertices) for p in o.data.polygons]},separators=(',',':')).encode()).hexdigest()
 return r
def load(stem):
 global SRC,BASECOLS
 path=ROOT/'output/lab14'/stem
 with bpy.data.libraries.load(str(path),link=False) as (a,b):b.scenes=[x for x in a.scenes if x!='Scene']
 SRC=b.scenes[0];bpy.context.window.scene=SRC;bpy.context.view_layer.update();BASECOLS=[c for c in SRC.collection.children if not c.name.startswith('Этапы')]
 SOURCES[stem]=hashlib.sha256(path.read_bytes()).hexdigest();SIGNATURES[stem]={o['Исходное имя']:signature(o) for c in BASECOLS for o in c.objects if o.get('Исходное имя')}
def look(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def retarget(owner,mapping):
 if owner.animation_data:
  for fc in owner.animation_data.drivers:
   for v in fc.driver.variables:
    for t in v.targets:
     if t.id in mapping:t.id=mapping[t.id]
def scene(code,title,task):
 s=bpy.data.scenes.new(code+' — '+title);bpy.context.window.scene=s;s['Код']=code;s['Задание']=task;s['Номер лабораторной']=15;s['Исходник']=next(reversed(SOURCES));s['Построение']='Python API; Mental Ray не запускался'
 mp={}
 for oldcol in BASECOLS:
  col=bpy.data.collections.new(code+' '+oldcol.name);s.collection.children.link(col)
  for old in oldcol.objects:
   ob=old.copy();ob.name=code+' '+old.name;ob.data=old.data.copy() if old.data else None;col.objects.link(ob);mp[old]=ob
 for old,ob in mp.items():
  if old.parent in mp:ob.parent=mp[old.parent];ob.matrix_parent_inverse=old.matrix_parent_inverse.copy();ob.matrix_basis=old.matrix_basis.copy()
  for c in ob.constraints:
   if c.target in mp:c.target=mp[c.target]
  for mod in ob.modifiers:
   if mod.type=='NODES' and mod.node_group:
    mod.node_group=mod.node_group.copy()
    for n in mod.node_group.nodes:
     for inp in n.inputs:
      if inp.type=='OBJECT' and inp.default_value in mp:inp.default_value=mp[inp.default_value]
  for owner in [ob,ob.data,getattr(ob.data,'node_tree',None)]:
   if owner:retarget(owner,mp)
  if ob.type=='LIGHT':
   for kind in ['receiver','blocker']:
    oldlink=getattr(old.light_linking,kind+'_collection')
    if oldlink:
     cc=bpy.data.collections.new(code+' '+kind+' '+oldlink.name)
     for oldob,item in zip(oldlink.objects,oldlink.collection_objects):
      cc.objects.link(mp.get(oldob,oldob));cc.collection_objects[-1].light_linking.link_state=item.light_linking.link_state
     setattr(ob.light_linking,kind+'_collection',cc)
  if old.type=='CAMERA' or old.get('Вспомогательная доля без тени') or old.get('Исходное имя','').startswith('Дерево'):ob.hide_set(True)
 s.camera=mp[SRC.camera];s.camera.name='Камера '+code;s.world=SRC.world.copy();s.world.name='Мир '+code
 s.render.engine='CYCLES';s.render.resolution_x=1000;s.render.resolution_y=750;s.render.resolution_percentage=100;s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.filepath='//Рендер_'+code+'.png';s.render.use_sequencer=False;s.render.use_compositing=False;s.compositing_node_group=None
 s.cycles.samples=40;s.cycles.preview_samples=16;s.cycles.use_denoising=True;s.cycles.seed=15;s.cycles.max_bounces=12;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=4;s.cycles.transmission_bounces=8;s.cycles.transparent_max_bounces=16;s.cycles.volume_bounces=0;s.cycles.caustics_reflective=True;s.cycles.caustics_refractive=True;s.view_settings.view_transform='AgX';s.frame_start=s.frame_end=1;s.frame_set(1);s.unit_settings.system='METRIC'
 st=bpy.data.collections.new('Этапы '+code+' (скрыто)')
 for c in BASECOLS:st.children.link(c)
 st.hide_render=True;s.collection.children.link(st);s.view_layers[0].layer_collection.children[st.name].exclude=True
 RECORD.append({'code':code,'scene':s.name,'task':task,'source':s['Исходник']});return s
def active(s):return list(dict.fromkeys(o for c in s.collection.children if not c.name.startswith('Этапы') for o in c.objects))+list(s.collection.objects)
def obj(s,name):return next(o for o in active(s) if o.get('Исходное имя')==name)
def replace_omni(s):
 old=next(o for o in active(s) if o.get('Основной источник') and o.get('Имя источника')=='Omni01');loc=old.matrix_world.translation.copy()
 remove=[o for o in active(s) if o==old or o.parent==old]
 for o in reversed(remove):bpy.data.objects.remove(o,do_unlink=True)
 d=bpy.data.lights.new(s['Код']+' mr Area Omni01 — сферический аналог','POINT');d.energy=80;d.shadow_soft_size=.07;d.use_shadow=True
 o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=loc;o['Имя источника']='mr Area Omni01';o['Замена']='Новый сферический Point, радиус0.07м; не плоская Area';o['Мощность Вт']=80.;s['Omni заменён']=True
def material(s,name,rgb,glass=False,ao=False,thin=True):
 m=bpy.data.materials.new(name+' — '+s['Код']);m.use_nodes=True;m['Имя в методичке']=name;m['RGB sRGB нормированный']=json.dumps(rgb);m['AO включено']=ao;m['Distance м']=.12
 nt=m.node_tree;p=nt.nodes.get('Principled BSDF');p.name=name;p.inputs['Base Color'].default_value=tuple(N.linear(x) for x in rgb)+(1,);p.inputs['Roughness'].default_value=.035 if glass else .18;p.inputs['IOR'].default_value=1.5
 if glass:p.inputs['Transmission Weight'].default_value=1.;p.inputs['Thin Wall'].default_value=thin
 else:p.inputs['Coat Weight'].default_value=.35;p.inputs['Coat Roughness'].default_value=.08
 ao_node=N.node(nt,'ShaderNodeAmbientOcclusion','Ambient Occlusion — контакт 0.12м');ao_node.samples=16;ao_node.only_local=False;ao_node.inputs['Distance'].default_value=.12;ao_node.inputs['Color'].default_value=p.inputs['Base Color'].default_value
 if ao:nt.links.new(ao_node.outputs['Color'],p.inputs['Base Color'])
 N.layout(nt);return m
def apply(s,ceramic=False,ao=False,thin=True,reflect=False):
 dome=obj(s,'Купол Sphere01');dome.data.materials.clear();dome.data.materials.append(material(s,'Dome Glass',(.7,.95,.95),True,ao,thin));dome['Режим стекла']='Thin Wall' if thin else 'Оболочка Solidify0.015м, объёмное преломление'
 if not thin:mod=dome.modifiers.new('Толщина — диагностический Solid0.015м','SOLIDIFY');mod.thickness=.015;mod.offset=-1
 if ceramic:
  cylinder=obj(s,'Цилиндр Cylinder01');cylinder.data.materials.clear();cylinder.data.materials.append(material(s,'Glazed Tiles',(.95,.95,.75),False,ao))
 if reflect:
  nt=s.world.node_tree;out=next(n for n in nt.nodes if n.type=='OUTPUT_WORLD');original=out.inputs['Surface'].links[0].from_socket
  tex=N.node(nt,'ShaderNodeTexCoord','Направление отражённого луча');sep=N.node(nt,'ShaderNodeSeparateXYZ');nt.links.new(tex.outputs['Normal'],sep.inputs[0]);f=N.mapr(nt,sep.outputs['Z'],-1,1)
  col=N.ramp(nt,f,[(0,N.rgb((255,229,151))),(.75,N.rgb((209,73,48))),(1,N.rgb((65,13,48)))],'Градиент отражений по направлению');bg=N.node(nt,'ShaderNodeBackground','Фон для отражений');nt.links.new(col,bg.inputs['Color']);bg.inputs['Strength'].default_value=.6
  lp=N.node(nt,'ShaderNodeLightPath','Только глянцевые лучи');mix=N.node(nt,'ShaderNodeMixShader','Добавить градиент в отражения');nt.links.new(lp.outputs['Is Glossy Ray'],mix.inputs[0]);nt.links.new(original,mix.inputs[1]);nt.links.new(bg.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs['Surface']);N.layout(nt)
 s['AO включено']=ao;s['Керамика']=ceramic;s['Градиент отражается']=reflect
def closeup(s):s.camera.location=(1.05,-2.35,1.05);look(s.camera,(0,0,.27));s.camera.data.lens=65;s.camera.data.shift_x=0
def drive(owner,path,ctrl,expr,variables,index=None):
 fc=owner.driver_add(path) if index is None else owner.driver_add(path,index);d=fc.driver;d.type='SCRIPTED';d.expression=expr
 for name,key in variables.items():v=d.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id=ctrl;v.targets[0].data_path='['+json.dumps(key,ensure_ascii=False)+']'
 return fc
def daylight(s,ev=14,saturation=2,bounces=3,hour=15):
 # Source09 is opened independently: it does not inherit glass/ceramic from task2.
 lights=[o for o in active(s) if o.type=='LIGHT'];s['Удалено старых Light']=len(lights)
 for o in lights:bpy.data.objects.remove(o,do_unlink=True)
 c=bpy.data.objects.new(s['Код']+' Daylight — управление',None);s.collection.objects.link(c);c.empty_display_type='CIRCLE';c.empty_display_size=.3
 for key,val,lo,hi in [('Часы',hour,0.,23.99),('Месяц',6,1,12),('День',21,1,28),('Широта',53.9,-89.,89.),('Долгота',27.5667,-180.,180.),('UTC стандарт',2.,-12.,14.),('Летнее время',1.,0.,1.),('Orbital Scale м',5.,.1,100.),('EV учебный',ev,5.,20.),('Насыщенность',saturation,0.,3.)]:c[key]=float(val);c.id_properties_ui(key).update(min=lo,max=hi)
 c['Место']='Minsk Belarus; +Y север, +X восток';c['Год справочно']=2010;c['Дата пояснение']='21.06.2010; день и год выбраны, UTC2+DST1';c['Экспозиция пояснение']='Blender Exposure = 15 − EV; относительная шкала ступеней';c['Алгоритм']='Приближённые уравнения NOAA, без атмосферной рефракции'
 # Derived fields are on a hidden Empty; all expressions work with Auto Run disabled.
 a=bpy.data.objects.new(s['Код']+' Daylight — расчёт (не менять)',None);s.collection.objects.link(a);a.hide_set(True)
 def calc(key,expr,vs):a[key]=0.;drive(a,'['+json.dumps(key,ensure_ascii=False)+']',c if all(v in c for v in vs.values()) else a,expr,vs)
 calc('doy','d+(0 if m<2 else 31 if m<3 else 59 if m<4 else 90 if m<5 else 120 if m<6 else 151 if m<7 else 181 if m<8 else 212 if m<9 else 243 if m<10 else 273 if m<11 else 304 if m<12 else 334)',{'d':'День','m':'Месяц'})
 # gamma depends on both controls and derived day, use explicit targets below.
 a['gamma']=0.;fc=drive(a,'["gamma"]',a,'2*pi/365*(d-1+(h-12)/24)',{'d':'doy'});v=fc.driver.variables.new();v.name='h';v.type='SINGLE_PROP';v.targets[0].id=c;v.targets[0].data_path='["Часы"]'
 calc('eq','229.18*(.000075+.001868*cos(g)-.032077*sin(g)-.014615*cos(2*g)-.040849*sin(2*g))',{'g':'gamma'})
 calc('dec','.006918-.399912*cos(g)+.070257*sin(g)-.006758*cos(2*g)+.000907*sin(2*g)-.002697*cos(3*g)+.00148*sin(3*g)',{'g':'gamma'})
 a['ha']=0.;fc=drive(a,'["ha"]',c,'(h*60+e+4*l-60*(t+dst))/4*pi/180-pi',{'h':'Часы','l':'Долгота','t':'UTC стандарт','dst':'Летнее время'});v=fc.driver.variables.new();v.name='e';v.type='SINGLE_PROP';v.targets[0].id=a;v.targets[0].data_path='["eq"]'
 for key,expr in [('alt','asin(sin(lat*pi/180)*sin(d)+cos(lat*pi/180)*cos(d)*cos(h))'),('az','atan2(sin(h),cos(h)*sin(lat*pi/180)-tan(d)*cos(lat*pi/180))+pi')]:
  a[key]=0.;fc=drive(a,'['+json.dumps(key)+']',a,expr,{'d':'dec','h':'ha'});v=fc.driver.variables.new();v.name='lat';v.type='SINGLE_PROP';v.targets[0].id=c;v.targets[0].data_path='["Широта"]'
 for key,expr in [('x','cos(a)*sin(z)'),('y','cos(a)*cos(z)'),('z','sin(a)')]:calc(key,expr,{'a':'alt','z':'az'})
 d=bpy.data.lights.new(s['Код']+' mrSun — Sun','SUN');d.energy=3.;d.angle=math.radians(.53);o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o)
 for i,key in enumerate(['x','y','z']):
  fc=drive(o,'location',a,'v*r',{'v':key},i);v=fc.driver.variables.new();v.name='r';v.type='SINGLE_PROP';v.targets[0].id=c;v.targets[0].data_path='["Orbital Scale м"]'
 drive(o,'rotation_euler',a,'pi/2-v',{'v':'alt'},0);drive(o,'rotation_euler',a,'pi-v',{'v':'az'},2)
 w=bpy.data.worlds.new('Мир '+s['Код']+' mrSky — Hosek Wilkie');w.use_nodes=True;s.world=w;nt=w.node_tree;bg=nt.nodes['Background'];sky=N.node(nt,'ShaderNodeTexSky','mrSky — аналитическое ясное небо');sky.sky_type='HOSEK_WILKIE';sky.turbidity=2.2;sky.ground_albedo=.3
 for i,key in enumerate(['x','y','z']):drive(sky,'sun_direction',a,'v',{'v':key},i)
 nt.links.new(sky.outputs['Color'],bg.inputs['Color']);bg.inputs['Strength'].default_value=.3;N.layout(nt)
 drive(s.view_settings,'exposure',c,'15-v',{'v':'EV учебный'})
 s.cycles.diffuse_bounces=bounces;nt=bpy.data.node_groups.new('Насыщенность '+s['Код'],'CompositorNodeTree');nt.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');s.compositing_node_group=nt;s.render.use_compositing=True
 rl=N.node(nt,'CompositorNodeRLayers');rl.scene=s;hs=N.node(nt,'CompositorNodeHueSat','Color Saturation');out=N.node(nt,'NodeGroupOutput');nt.links.new(rl.outputs['Image'],hs.inputs['Image']);nt.links.new(hs.outputs[0],out.inputs[0]);drive(hs.inputs['Saturation'],'default_value',c,'v',{'v':'Насыщенность'});N.layout(nt);c.update_tag();a.update_tag();s.frame_set(1);bpy.context.view_layer.update()

bpy.ops.wm.read_factory_settings(use_empty=True)
load('Вестибюль08_Blender.blend')
scene('00','Исходный Omni и материалы','1 контроль')
s=scene('01','mr Area Omni, исходные материалы','1');replace_omni(s)
for code,title,cer,ao,thin,refl,close,bounces in [('02','Dome Glass Thin Wall',False,False,True,False,False,3),('03','Стекло с толщиной — диагностика',False,False,False,False,False,3),('04','Керамика без AO',True,False,True,True,False,3),('05','Вестибюль13 — стекло, керамика, AO',True,True,True,True,False,3),('06','Непрямой диффузный свет выключен',True,True,True,True,False,0),('12','Контакт и отражение — крупный план',True,True,True,True,True,3),('13','Без AO — крупный план',True,False,True,True,True,3)]:
 s=scene(code,title,'1' if code in ['02','03'] else '2');replace_omni(s);apply(s,cer,ao,thin,refl);s.cycles.diffuse_bounces=bounces
 if close:closeup(s)
for code,title,thin in [('14','Thin Wall — крупный план',True),('15','Solid — крупный план',False)]:
 s=scene(code,title,'1 диагностика');replace_omni(s);apply(s,False,False,thin,False);closeup(s)
load('Вестибюль09_Blender.blend')
for code,title,ev,sat,bounce,hour in [('07','Daylight EV15, Saturation1, Bounces0',15,1,0,15),('08','Экспозиция EV14',14,1,0,15),('09','Насыщенность2, Bounces0',14,2,0,15),('10','Вестибюль14 — итог Daylight',14,2,3,15),('11','09 часов — проверка положения Солнца',14,2,3,9)]:s=scene(code,title,'3');daylight(s,ev,sat,bounce,hour)
for old in list(bpy.data.scenes):
 if old.get('Номер лабораторной')!=15:bpy.data.scenes.remove(old)
for s in bpy.data.scenes:
 bpy.context.window.scene=s;bpy.context.view_layer.update()
 for screen in bpy.data.screens:
  for a in screen.areas:
   if a.type=='VIEW_3D':a.spaces.active.shading.type='SOLID';a.spaces.active.region_3d.view_perspective='CAMERA'
   if a.type=='PROPERTIES':a.spaces.active.context='RENDER'
def sc(code):return next(s for s in bpy.data.scenes if s.get('Код')==code)
bpy.context.window.scene=sc('05');bpy.context.view_layer.update();MAIN=OUT/'Лаба15_Blender.blend';bpy.ops.wm.save_as_mainfile(filepath=str(MAIN),compress=True);bpy.ops.file.pack_all();bpy.ops.file.make_paths_relative();bpy.ops.wm.save_as_mainfile(filepath=str(MAIN),compress=True)
(WORK/'scenes.json').write_text(json.dumps(RECORD,ensure_ascii=False,indent=2),encoding='utf-8');(WORK/'source-signatures.json').write_text(json.dumps({'files':SOURCES,'objects':SIGNATURES},ensure_ascii=False,indent=2),encoding='utf-8')
for code,stem in [('05','Вестибюль13_Blender.blend'),('10','Вестибюль14_Blender.blend')]:
 bpy.ops.wm.open_mainfile(filepath=str(MAIN),use_scripts=False);s=sc(code);bpy.context.window.scene=s;path=OUT/stem;bpy.data.libraries.write(str(path),{s},compress=True);bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False);s=sc(code);bpy.context.window.scene=s
 for old in list(bpy.data.scenes):
  if old!=s:bpy.data.scenes.remove(old)
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
print('LAB15_BUILD_OK',len(RECORD),flush=True)
