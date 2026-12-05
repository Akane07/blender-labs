from pathlib import Path
import bpy,json,math,hashlib
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2];W=ROOT/'work/lab15';OUT=ROOT/'output/lab15';CHECK=[];DETAIL={}
def ck(ok,msg):CHECK.append({'ok':bool(ok),'check':msg})
def sig(o):
 r={'type':o.type,'matrix':[list(x) for x in o.matrix_world]}
 if o.type=='MESH':r['mesh']=hashlib.sha256(json.dumps({'v':[list(v.co) for v in o.data.vertices],'p':[list(p.vertices) for p in o.data.polygons]},separators=(',',':')).encode()).hexdigest()
 return r
source=json.loads((W/'source-signatures.json').read_text(encoding='utf-8'))
for stem,h in source['files'].items():ck(hashlib.sha256((ROOT/'output/lab14'/stem).read_bytes()).hexdigest()==h,'Источник неизменён '+stem)
def active(s):return list(dict.fromkeys(o for c in s.collection.children if not c.name.startswith('Этапы') for o in c.objects))+list(s.collection.objects)
def sunpos(hour=15,month=6,day=21):
 from datetime import date
 d=date(2010,month,day).timetuple().tm_yday;g=2*math.pi/365*(d-1+(hour-12)/24);e=229.18*(.000075+.001868*math.cos(g)-.032077*math.sin(g)-.014615*math.cos(2*g)-.040849*math.sin(2*g));dec=.006918-.399912*math.cos(g)+.070257*math.sin(g)-.006758*math.cos(2*g)+.000907*math.sin(2*g)-.002697*math.cos(3*g)+.00148*math.sin(3*g);ha=math.radians((hour*60+e+4*27.5667-60*3)/4-180);lat=math.radians(53.9);alt=math.asin(math.sin(lat)*math.sin(dec)+math.cos(lat)*math.cos(dec)*math.cos(ha));az=math.atan2(math.sin(ha),math.cos(ha)*math.sin(lat)-math.tan(dec)*math.cos(lat))+math.pi
 return Vector((math.cos(alt)*math.sin(az),math.cos(alt)*math.cos(az),math.sin(alt))),math.degrees(alt),math.degrees(az)
for stem,count in [('Лаба15_Blender.blend',16),('Вестибюль13_Blender.blend',1),('Вестибюль14_Blender.blend',1)]:
 bpy.ops.wm.open_mainfile(filepath=str(OUT/stem),use_scripts=False);ck(len(bpy.data.scenes)==count,'Число сцен '+stem)
 for s in bpy.data.scenes:
  bpy.context.window.scene=s;bpy.context.view_layer.update();code=s['Код'];prefix=stem+' / '+code+' / ';obs=active(s)
  ck(s.render.engine=='CYCLES' and s.camera is not None,prefix+'Cycles и камера');ck(s.cycles.caustics_reflective and s.cycles.caustics_refractive,prefix+'Каустики разрешены')
  stages=[lc for lc in s.view_layers[0].layer_collection.children if lc.name.startswith('Этапы')];ck(len(stages)==1 and stages[0].exclude and stages[0].collection.hide_render,prefix+'Скрытые этапы')
  geo=[o for o in obs if o.get('Исходное имя')];ck(len(geo)==14,prefix+'14 исходных объектов')
  for ob in geo:
   ck(sig(ob)==source['objects'][s['Исходник']][ob['Исходное имя']],prefix+'Геометрия/матрица '+ob['Исходное имя'])
   if ob.type=='CURVE':
    dg=bpy.context.evaluated_depsgraph_get();instances=[i for i in dg.object_instances if i.is_instance and i.parent and i.parent.original==ob];ck(len(instances)==12,prefix+'12 GN-деревьев вычислены')
   if ob['Исходное имя'].startswith('Дерево'):ck(ob.hide_get(),prefix+'Прототип скрыт')
  for owner in list(obs)+[o.data for o in obs if o.data]+[s.world.node_tree,s.view_settings,s.compositing_node_group]+[o.data.node_tree for o in obs if o.type=='LIGHT' and o.data.use_nodes]:
   if owner and getattr(owner,'animation_data',None):
    for fc in owner.animation_data.drivers:ck(fc.driver.is_simple_expression and fc.is_valid and all(t.id for v in fc.driver.variables for t in v.targets),prefix+'Драйвер '+fc.data_path)
  if code not in ['00','07','08','09','10','11']:
   ls=[o for o in obs if o.type=='LIGHT' and o.get('Имя источника')=='mr Area Omni01'];ck(len(ls)==1,prefix+'Одна новая mr Area Omni')
   ck(not any(o.get('Имя источника')=='Omni01' for o in obs),prefix+'Старый Omni удалён')
   if ls:ck((ls[0].location-Vector((0,-1.3,1.25))).length<1e-6 and ls[0].data.use_shadow,prefix+'Позиция и тени')
  if code in ['02','03','04','05','06','12','13','14','15']:
   dome=next(o for o in geo if o['Исходное имя']=='Купол Sphere01');m=dome.data.materials[0];p=m.node_tree.nodes['Dome Glass'];ck(p.inputs['Thin Wall'].default_value==(code not in ['03','15']),prefix+'Thin Wall');ck(p.inputs['Transmission Weight'].default_value==1,prefix+'Transmission1');ck(m['AO включено']==(code in ['05','06','12']),prefix+'AO glass');ck(any(x.type=='SOLIDIFY' for x in dome.modifiers)==(code in ['03','15']),prefix+'Диагностическая толщина')
   if code in ['04','05','06','12','13']:
    cy=next(o for o in geo if o['Исходное имя']=='Цилиндр Cylinder01');cm=cy.data.materials[0];ck(cm['Имя в методичке']=='Glazed Tiles',prefix+'Керамика');ck(cm['AO включено']==(code in ['05','06','12']),prefix+'AO керамики');ck('Фон для отражений' in s.world.node_tree.nodes,prefix+'Отражаемый градиент')
  if code in ['07','08','09','10','11']:
   c=next(o for o in obs if 'Daylight — управление' in o.name);a=next(o for o in obs if 'Daylight — расчёт' in o.name);ls=[o for o in obs if o.type=='LIGHT'];ck(len(ls)==1 and ls[0].data.type=='SUN',prefix+'Только Sun');ck(s['Удалено старых Light']==8,prefix+'Удалены4источника и4помощника')
   v,alt,az=sunpos(c['Часы']);sun=ls[0];ck((sun.location-v*5).length<1e-5,prefix+'SolarPosition NOAA');ck(((sun.rotation_euler.to_matrix()@Vector((0,0,1)))-v).length<1e-5,prefix+'Направление Sun');ck((Vector(s.world.node_tree.nodes['mrSky — аналитическое ясное небо'].sun_direction)-v).length<1e-5,prefix+'Небо синхронно Sun');ck(abs(s.view_settings.exposure-(15-c['EV учебный']))<1e-6,prefix+'EV драйвер');ck(s.cycles.diffuse_bounces==(3 if code in ['10','11'] else 0),prefix+'DiffuseBounces')
   DETAIL[stem+'/'+code]={'altitude_deg':alt,'azimuth_deg':az,'sun_location':list(sun.location),'EV':c['EV учебный'],'saturation':c['Насыщенность'],'derived':dict(a.items())}
   old=c['Часы'];c['Часы']=9.;c.update_tag();bpy.context.view_layer.update();v9,_,_=sunpos(9);ck((sun.location-v9*5).length<1e-5,prefix+'Часы15→9 без AutoRun');c['Часы']=old;c.update_tag();bpy.context.view_layer.update()
   c['Месяц']=3.;c.update_tag();bpy.context.view_layer.update();v3,_,_=sunpos(old,3);ck((sun.location-v3*5).length<1e-5,prefix+'Месяц6→3 без AutoRun');c['Месяц']=6.;c.update_tag();bpy.context.view_layer.update()
   c['Orbital Scale м']=10.;c.update_tag();bpy.context.view_layer.update();ck(abs(sun.location.length-10)<1e-5,prefix+'OrbitalScale5→10');c['Orbital Scale м']=5.;c.update_tag();bpy.context.view_layer.update()
result={'passed':all(c['ok'] for c in CHECK),'total':len(CHECK),'failed':[c for c in CHECK if not c['ok']],'details':DETAIL,'checks':CHECK};(W/'model-qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print('LAB15_QA',result['passed'],len(CHECK),json.dumps(result['failed'],ensure_ascii=False),flush=True)
assert result['passed']
