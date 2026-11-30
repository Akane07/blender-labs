"""Девять заданий и собственная работа: фон, туман и эффекты в Blender 5.2."""
from pathlib import Path
import bpy,sys,math,json,hashlib
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent));import lab14_nodes as N
OUT=ROOT/'output/lab14';WORK=ROOT/'work/lab14';OUT.mkdir(parents=True,exist_ok=True);WORK.mkdir(parents=True,exist_ok=True)
SOURCE=ROOT/'output/lab13/Вестибюль06_Blender.blend';bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False);SRC=bpy.context.scene
BASECOLS=[c for c in SRC.collection.children if not c.name.startswith('Этапы')];BASE=list(dict.fromkeys(o for c in BASECOLS for o in c.objects));GEO=[o for o in BASE if o.get('Исходное имя')];assert len(GEO)==14
RECORD=[];JOBS=[]
def signature(o):
    r={'name':o.get('Исходное имя',o.name),'type':o.type,'matrix':[list(x) for x in o.matrix_world]}
    if o.type=='MESH':r['mesh_sha256']=hashlib.sha256(json.dumps({'vertices':[list(v.co) for v in o.data.vertices],'polygons':[list(p.vertices) for p in o.data.polygons]},separators=(',',':')).encode()).hexdigest()
    return r
(WORK/'source-geometry.json').write_text(json.dumps([signature(o) for o in GEO],ensure_ascii=False,indent=2),encoding='utf-8');(WORK/'source-provenance.json').write_text(json.dumps({'source':SOURCE.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest()},ensure_ascii=False,indent=2),encoding='utf-8')
def look(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def settings(s):
    s.render.engine='CYCLES';s.render.resolution_x=1000;s.render.resolution_y=750;s.render.resolution_percentage=100;s.render.fps=25;s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.filepath='//Рендер_'+s['Код']+'.png';s.render.use_sequencer=False
    s.cycles.samples=40;s.cycles.preview_samples=16;s.cycles.use_denoising=True;s.cycles.seed=14;s.cycles.max_bounces=0;s.cycles.diffuse_bounces=0;s.cycles.volume_bounces=0;s.cycles.transparent_max_bounces=8;s.view_settings.view_transform='AgX';s.frame_start=s.frame_end=1;s.frame_set(1);s.unit_settings.system='METRIC'
def retarget(owner,mapping):
    ad=owner.animation_data
    if ad:
        for fc in ad.drivers:
            for v in fc.driver.variables:
                for t in v.targets:
                    if t.id in mapping:t.id=mapping[t.id]
def scene(code,title,task,vest=True):
    s=bpy.data.scenes.new(code+' — '+title);bpy.context.window.scene=s;s['Код']=code;s['Задание']=task;s['Номер лабораторной']=14;settings(s)
    mapping={};cols={}
    if vest:
        for oldcol in BASECOLS:
            col=bpy.data.collections.new(code+' '+oldcol.name.removeprefix('08c '));s.collection.children.link(col);cols[oldcol]=col
            for old in oldcol.objects:
                ob=old.copy();ob.name=code+' '+old.name.removeprefix('08c ');ob.data=old.data.copy() if old.data else None;col.objects.link(ob);mapping[old]=ob
        for old,ob in mapping.items():
            if old.parent in mapping:ob.parent=mapping[old.parent];ob.matrix_parent_inverse=old.matrix_parent_inverse.copy();ob.matrix_basis=old.matrix_basis.copy()
            for c in ob.constraints:
                if c.target in mapping:c.target=mapping[c.target]
            for mod in ob.modifiers:
                if mod.type=='NODES' and mod.node_group:
                    mod.node_group=mod.node_group.copy()
                    for n in mod.node_group.nodes:
                        for inp in n.inputs:
                            if inp.type=='OBJECT' and inp.default_value in mapping:inp.default_value=mapping[inp.default_value]
            for owner in [ob,ob.data,getattr(ob.data,'node_tree',None)]:
                if owner:retarget(owner,mapping)
            if ob.type=='LIGHT':
                for kind in ['receiver','blocker']:
                    oldlink=getattr(old.light_linking,kind+'_collection')
                    if oldlink:
                        cc=bpy.data.collections.new(code+' '+kind+' '+oldlink.name)
                        for oldob,item in zip(oldlink.objects,oldlink.collection_objects):
                            cc.objects.link(mapping.get(oldob,oldob));cc.collection_objects[-1].light_linking.link_state=item.light_linking.link_state
                        setattr(ob.light_linking,kind+'_collection',cc)
            if old.type=='CAMERA' or old.get('Вспомогательная доля без тени') or old.get('Исходное имя','').startswith('Дерево'):ob.hide_set(True)
        s.camera=mapping[SRC.camera];s.camera.name='Камера '+code
        # The original overview is retained in hidden stages; a lower camera exposes the background.
        s.camera.location=(2.6,-5.8,1.8);look(s.camera,(0,0,.35));s.camera.data.type='PERSP';s.camera.data.lens=44;s.camera.data.clip_start=.01;s.camera.data.clip_end=1000
        s.world=SRC.world.copy();s.world.name='Мир '+code
    else:
        s.world=bpy.data.worlds.new('Мир '+code);s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(0,0,0,1);s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0
        d=bpy.data.cameras.new('Камера '+code);cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);s.camera=cam;cam.location=(0,-5,0);look(cam,(0,0,0));d.lens=45;d.shift_x=.15
    st=bpy.data.collections.new('Этапы '+code+' (скрыто)')
    for c in SRC.collection.children:st.children.link(c)
    st.hide_render=True;s.collection.children.link(st);s.view_layers[0].layer_collection.children[st.name].exclude=True
    s['Исходник']='Вестибюль06 ЛР13; исходная геометрия пользовательской ЛР7' if vest else 'Новая учебная сцена Lens Effects';s['Построение']='Python API; полный ручной проход не заявляется'
    RECORD.append({'code':code,'scene':s.name,'task':task,'vestibule':vest});JOBS.append({'key':code,'scene':s.name});return s,mapping
def sc(code):return next(s for s in bpy.data.scenes if s.get('Код')==code)
def obj(s,name):return next(o for o in s.objects if o.get('Исходное имя')==name)
def light(s,name):return next(o for o in s.objects if o.get('Основной источник') and o.get('Имя источника')==name)
def bg(s,kind='solid',color=(35,53,86)):
    w=s.world;nt=w.node_tree;cam=nt.nodes.get('Фон для камеры')
    if cam is None:
        nt.nodes.clear();cam=N.node(nt,'ShaderNodeBackground','Фон для камеры');out=N.node(nt,'ShaderNodeOutputWorld');nt.links.new(cam.outputs[0],out.inputs['Surface'])
    cam.inputs['Strength'].default_value=1;cam.inputs['Color'].default_value=N.rgb(color)
    tc=N.node(nt,'ShaderNodeTexCoord','Координаты экрана')
    if kind=='gradient':
        xyz=N.node(nt,'ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Window'],xyz.inputs[0]);r=N.ramp(nt,xyz.outputs['Y'],[(0,N.rgb((255,229,151))),(.75,N.rgb((209,73,48))),(1,N.rgb((65,13,48)))],'Градиент — средний цвет 0.75');nt.links.new(r,cam.inputs['Color']);s['Color 2 Position']=.75
    elif kind in {'bitmap','movie'}:
        n=N.node(nt,'ShaderNodeTexImage','Растровый фон' if kind=='bitmap' else 'Анимационный фон — 50 кадров')
        path=OUT/'Ресурсы'/('Фон_сумерки.png' if kind=='bitmap' else 'Фон_облака.mp4');n.image=bpy.data.images.load(str(path),check_existing=True);n.interpolation='Linear';n.extension='EXTEND';nt.links.new(tc.outputs['Window'],n.inputs['Vector']);nt.links.new(n.outputs['Color'],cam.inputs['Color'])
        if kind=='bitmap':n.image.pack()
        else:n.image.source='MOVIE';n.image_user.frame_start=0;n.image_user.frame_duration=50;n.image_user.use_cyclic=True;n.image_user.use_auto_refresh=True;s.frame_start=0;s.frame_end=100;s.frame_set(0)
        n.image.filepath=str(path) # made relative only after saving in output/lab14
    elif kind=='smoke':
        n=N.node(nt,'ShaderNodeTexNoise','Smoke — процедурная замена');n.inputs['Scale'].default_value=8;n.inputs['Detail'].default_value=5;n.inputs['Distortion'].default_value=1.4;nt.links.new(tc.outputs['Window'],n.inputs['Vector']);r=N.ramp(nt,n.outputs['Factor'],[(.25,N.rgb((7,12,27))),(.8,N.rgb((65,78,102)))],'Дымчатый фон');nt.links.new(r,cam.inputs['Color'])
    s['Фон']=kind;s['Фоновый RGB sRGB']=json.dumps(color);N.layout(nt)
def no_last_spot(s):
    light(s,'Spot03')['Множитель']=0
    for o in s.objects:
        if o.type=='LIGHT' and o.name.startswith(s['Код']):o.data.shadow_soft_size=.15
def volume_box(s,layer=False):
    bpy.context.window.scene=s;bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,.04 if layer else .9));o=bpy.context.object;o.name=s['Код']+(' Стелющийся туман' if layer else ' Среда для объёмного Spot02');o.dimensions=(8,8,.10 if layer else 1.82);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    m=bpy.data.materials.new(o.name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();vol=N.node(nt,'ShaderNodeVolumeScatter','Рассеяние');vol.inputs['Color'].default_value=N.rgb((190,150,255) if layer else (255,255,255));vol.inputs['Anisotropy'].default_value=.15 if layer else .35;out=N.node(nt,'ShaderNodeOutputMaterial');nt.links.new(vol.outputs[0],out.inputs['Volume']);o.data.materials.append(m)
    if layer:
        o['Top м']=.07;o['Bottom м']=-.01;o['Density Max']=100.;o['Плотность масштаба 1/м']=12.;pos=N.node(nt,'ShaderNodeNewGeometry');xyz=N.node(nt,'ShaderNodeSeparateXYZ');nt.links.new(pos.outputs['Position'],xyz.inputs[0]);noise=N.node(nt,'ShaderNodeTexNoise','Horizon Noise');noise.inputs['Scale'].default_value=10;noise.inputs['Detail'].default_value=2;nt.links.new(pos.outputs['Position'],noise.inputs['Vector']);topval=N.mathn(nt,'ADD',.07,0,'Верх слоя');N.drive(topval.node.inputs[0],'default_value',o,'Top м');botval=N.mathn(nt,'ADD',-.01,0,'Низ слоя');N.drive(botval.node.inputs[0],'default_value',o,'Bottom м');o['Horizon Noise']=1.;noiseval=N.mathn(nt,'MULTIPLY',1,.024,'Сила шума горизонта');N.drive(noiseval.node.inputs[0],'default_value',o,'Horizon Noise');top=N.mathn(nt,'ADD',topval,N.mathn(nt,'MULTIPLY',N.mathn(nt,'SUBTRACT',noise.outputs['Factor'],.5),noiseval));height=N.mapr(nt,xyz.outputs['Z'],botval,top);density=N.mathn(nt,'MULTIPLY',N.mathn(nt,'EXPONENT',N.mathn(nt,'MULTIPLY',height,-4)),N.mathn(nt,'LESS_THAN',xyz.outputs['Z'],top));scale=N.mathn(nt,'MULTIPLY',100,.12,'Density100 → 12 1/м');N.drive(scale.node.inputs[0],'default_value',o,'Density Max');density=N.mathn(nt,'MULTIPLY',density,scale);nt.links.new(density,vol.inputs['Density']);s['Fog']='Layered — физический слой, Top0.07, экспоненциальный верх, шум границы'
    else:
        o['Density Max']=10.;density=N.node(nt,'ShaderNodeMath','Density10 → 1.5 1/м');density.operation='MULTIPLY';density.inputs[0].default_value=10;density.inputs[1].default_value=.15;N.drive(density.inputs[0],'default_value',o,'Density Max')
        # Localize the medium to Spot02's pyramid. Outside the beam the medium is empty.
        tc=N.node(nt,'ShaderNodeTexCoord','Локальные координаты Spot02');tc.object=light(s,'Spot02');xyz=N.node(nt,'ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Object'],xyz.inputs[0]);z=N.mathn(nt,'MAXIMUM',N.mathn(nt,'MULTIPLY',xyz.outputs['Z'],-1),.0001);xx=N.mathn(nt,'DIVIDE',N.mathn(nt,'ABSOLUTE',xyz.outputs['X']),N.mathn(nt,'MULTIPLY',z,.5));yy=N.mathn(nt,'DIVIDE',N.mathn(nt,'ABSOLUTE',xyz.outputs['Y']),z);q=N.mathn(nt,'MAXIMUM',xx,yy);mask=N.mapr(nt,q,.41421356,1,1,0,'Среда только внутри пирамиды');mask=N.mathn(nt,'MULTIPLY',mask,N.mathn(nt,'LESS_THAN',xyz.outputs['Z'],0));nt.links.new(N.mathn(nt,'MULTIPLY',density.outputs[0],mask),vol.inputs['Density'])
        for ob in s.objects:
            if ob.type=='LIGHT' and ob.name.startswith(s['Код']):ob.visible_volume_scatter='Spot02' in ob.name
        if hasattr(s.world,'cycles_visibility'):s.world.cycles_visibility.scatter=False
        s['Volume Light']='Только Spot02 и помощник видны лучам объёмного рассеяния; Density10→1.5 1/м; экспоненциальное физическое ослабление'
    s.cycles.max_bounces=2;s.cycles.volume_bounces=1;s.cycles.diffuse_bounces=0;s.cycles.volume_step_rate=.5;o.display_type='WIRE';N.layout(nt);return o
def source_sphere(s):
    bpy.context.window.scene=s;d=bpy.data.lights.new(s['Код']+' Omni01','POINT');d.energy=80;d.shadow_soft_size=.03;o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.045);sphere=bpy.context.object;sphere.name=s['Код']+' Видимое светило';m=bpy.data.materials.new(s['Код']+' Материал светила ID14');m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=N.rgb((255,230,170));p.inputs['Emission Color'].default_value=N.rgb((255,230,170));p.inputs['Emission Strength'].default_value=15;m.pass_index=14;sphere.data.materials.append(m);sphere['Причина']='Point не виден камере; сфера показывает место выбранного источника';return sphere
def lens(s,phase):
    sphere=source_sphere(s);nt,rl,out,c=N.begin(s);original=rl.outputs['Image'];x,y,vec=N.coords(nt,original)
    # The fixed camera is at (0,-5,0); both projected coordinates follow the visible source.
    centers=[]
    for axis,expression in [('X','.35+1.25*x/(5+y)'),('Y','.5+1.666666667*z/(5+y)')]:
        n=N.node(nt,'ShaderNodeMath','Проекция светила '+axis);n.operation='ADD';d=n.inputs[0].driver_add('default_value').driver;d.type='SCRIPTED';d.expression=expression
        for var,key in [('x','location[0]'),('y','location[1]'),('z','location[2]')]:v=d.variables.new();v.name=var;v.type='SINGLE_PROP';v.targets[0].id=sphere;v.targets[0].data_path=key
        n.inputs[1].default_value=0;centers.append(n.outputs[0])
    cx,cy=centers;r=N.radius(nt,x,y,cx,cy);angle=N.mathn(nt,'ARCTAN2',N.mathn(nt,'SUBTRACT',y,cy),N.mathn(nt,'MULTIPLY',N.mathn(nt,'SUBTRACT',x,cx),4/3));result=original
    if phase in {'glow_smoke','cyan','ring','colored'}:
        size=N.val(nt,c,'Glow Size Max',120 if phase=='glow_smoke' else 250);intensity=N.val(nt,c,'Glow Intensity Max',90 if phase=='glow_smoke' else (50 if phase=='colored' else 200));dist=N.mathn(nt,'DIVIDE',r,N.mathn(nt,'DIVIDE',size,1000));curve=N.node(nt,'CompositorNodeCurveRGB','Radial Falloff — собственная кривая');curve.mapping.initialize();cv=curve.mapping.curves[3];cv.points[0].location=(0,1);cv.points[-1].location=(1,0)
        for xx,yy in [(.12,.45),(.5,.18),(.9,.09)]:cv.points.new(xx,yy)
        curve.mapping.update();N.wire(nt,dist,curve.inputs['Image']);tail=N.mathn(nt,'POWER',N.mapr(nt,dist,0,1,1,0),2);glow=N.mathn(nt,'MULTIPLY',N.mathn(nt,'MULTIPLY',curve.outputs[0],tail),N.mathn(nt,'DIVIDE',intensity,100));col=N.rgb((255,185,70)) if phase=='glow_smoke' else N.rgb((0,190,255))
        if phase=='colored':
            af=N.mathn(nt,'ADD',N.mathn(nt,'DIVIDE',angle,2*math.pi),.5);col=N.ramp(nt,af,[(0,N.rgb((255,0,0))),(.25,N.rgb((0,255,0))),(.5,N.rgb((0,0,255))),(.75,N.rgb((255,255,0))),(1,N.rgb((255,0,0)))],'Circular Color RGBY Mix100');c['Circular Mix Max']=100.
        result=N.mix(nt,result,col,glow,mode='ADD',name='Glow')
    if phase=='ring':
        size=N.val(nt,c,'Ring Size Max',65);thick=N.val(nt,c,'Ring Thickness %',40);inten=N.val(nt,c,'Ring Intensity Max',60);rad=N.mathn(nt,'DIVIDE',size,300);half=N.mathn(nt,'MULTIPLY',N.mathn(nt,'DIVIDE',thick,200),rad);delta=N.mathn(nt,'ABSOLUTE',N.mathn(nt,'SUBTRACT',r,rad));ring=N.mapr(nt,delta,N.mathn(nt,'MULTIPLY',half,.7),half,1,0,'Граница кольца');result=N.mix(nt,result,N.rgb((0,190,255)),N.mathn(nt,'MULTIPLY',ring,N.mathn(nt,'DIVIDE',inten,100)),mode='ADD',name='Ring')
    if phase in {'colored','secondary'}:
        raynum=N.val(nt,c,'Ray Num',200);raysharp=N.val(nt,c,'Ray Sharp',10);raysize=N.val(nt,c,'Ray Size Max',300)
        c.id_properties_ui('Ray Num').update(min=20,max=320,step=20,description='Число лучей кратно 20: двадцать групп с разными углами')
        for group in range(20):
            ray=N.node(nt,'CompositorNodeGlare','Ray группа '+str(group+1).zfill(2));ray.inputs['Type'].default_value='Streaks';ray.inputs['Streaks'].default_value=10;ray.inputs['Streaks Angle'].default_value=group*2*math.pi/200;ray.inputs['Fade'].default_value=.93;ray.inputs['Iterations'].default_value=3;ray.inputs['Threshold'].default_value=1;ray.inputs['Tint'].default_value=N.rgb((100,185,255));ray.inputs['Strength'].default_value=.015
            N.drive(ray.inputs['Streaks'],'default_value',c,'Ray Num','max(1,min(16,round(v/20)))');N.drive(ray.inputs['Streaks Angle'],'default_value',c,'Ray Num',str(group*2*math.pi)+'/v');N.drive(ray.inputs['Fade'],'default_value',c,'Ray Sharp','max(0.1,min(0.999,1-v*0.007))');N.drive(ray.inputs['Iterations'],'default_value',c,'Ray Size Max','max(1,min(5,round(v/100)))');N.wire(nt,original,ray.inputs['Image']);result=N.mix(nt,result,ray.outputs['Glare'],mode='ADD')
        # Fine angular ridges keep the selected 200 directions readable at this resolution.
        ridge=N.mathn(nt,'POWER',N.mathn(nt,'MAXIMUM',N.mathn(nt,'COSINE',N.mathn(nt,'MULTIPLY',angle,raynum)),0),raysharp,name='200 тонких радиальных направлений');fall=N.mapr(nt,r,.012,N.mathn(nt,'DIVIDE',raysize,1000),1,0);fall=N.mathn(nt,'POWER',fall,1.5);ridge=N.mathn(nt,'MULTIPLY',ridge,N.mathn(nt,'MULTIPLY',fall,.45));result=N.mix(nt,result,N.rgb((100,185,255)),ridge,mode='ADD',name='Художественные тонкие лучи')
    if phase=='secondary':
        qty=N.val(nt,c,'Auto Secondary Qty',50);c.id_properties_ui('Auto Secondary Qty').update(max=50);minimum=N.val(nt,c,'Auto Secondary Min',1);maximum=N.val(nt,c,'Auto Secondary Max',15);axis=N.val(nt,c,'Auto Secondary Axis °',10);intensity=N.val(nt,c,'Auto Secondary Intensity',100);c['Шаблон']='Blue Circle — собственный аналог';ghost=0
        for i in range(50):
            u=i/49;off=-.8+u*4.6;gcx=N.mathn(nt,'ADD',cx,N.mathn(nt,'MULTIPLY',N.mathn(nt,'SUBTRACT',.5,cx),off));gcy=N.mathn(nt,'ADD',cy,N.mathn(nt,'MULTIPLY',N.mathn(nt,'SUBTRACT',.5,cy),off));gcy=N.mathn(nt,'ADD',gcy,N.mathn(nt,'MULTIPLY',N.mathn(nt,'TANGENT',N.mathn(nt,'MULTIPLY',axis,math.pi/180)),(u-.5)*.1));rr=N.radius(nt,x,y,gcx,gcy);rad=N.mathn(nt,'DIVIDE',N.mathn(nt,'ADD',minimum,N.mathn(nt,'MULTIPLY',N.mathn(nt,'SUBTRACT',maximum,minimum),((i*17)%50)/49)),1000);edge=N.mapr(nt,N.mathn(nt,'ABSOLUTE',N.mathn(nt,'SUBTRACT',rr,rad)),.0007,.002,1,0);edge=N.mathn(nt,'MULTIPLY',edge,N.mathn(nt,'LESS_THAN',i,qty));ghost=N.mathn(nt,'ADD',ghost,edge,name='Blue Circle '+str(i+1))
        ghost=N.mathn(nt,'MULTIPLY',ghost,N.mathn(nt,'DIVIDE',intensity,1600));result=N.mix(nt,result,N.rgb((30,110,255)),ghost,mode='ADD',name='Auto Secondary — 50 окружностей')
    if phase=='material':
        s.view_layers[0].use_pass_material_index=True;s.view_layers[0].update_render_passes();mid=N.node(nt,'CompositorNodeIDMask','Material ID14');mid.inputs['Index'].default_value=14;mid.inputs['Anti-Alias'].default_value=True;N.wire(nt,rl.outputs['Material Index'],mid.inputs[0]);masked=N.mix(nt,(0,0,0,1),original,mid.outputs[0]);g=N.node(nt,'CompositorNodeGlare','Свечение только ID14');g.inputs['Type'].default_value='Fog Glow';g.inputs['Size'].default_value=.25;g.inputs['Strength'].default_value=6;N.wire(nt,masked,g.inputs['Image']);result=N.mix(nt,original,g.outputs['Glare'],mode='ADD')
    s['Lens этап']=phase;s['Lens отличие']='Собственные редактируемые маски Glow/Ring/Blue Circle, 20 штатных Streaks по 10 лучей и тонкая угловая маска с теми же 200 направлениями; Fade и Iterations — выбранные аналоги Sharp и Size; числа Max — управляющие параметры выбранного аналога, не алгоритм Autodesk';N.finish(nt,rl,out,c,result)

scene('00','Исходный вестибюль без эффектов',0)
s,_=scene('01','Сплошной фон',1);bg(s)
s,_=scene('02','Градиентный фон',2);bg(s,'gradient')
s,_=scene('03','Растровый фон',3);bg(s,'bitmap')
s,_=scene('04','Анимационный фон 0–100',4);bg(s,'movie')
s,_=scene('05a','Диффузный свет — серая линейная шкала',5);N.pseudo(s)
s,_=scene('05b','Яркость — цветная логарифмическая шкала',5);N.pseudo(s,True)
s,_=scene('06a','Контроль без тумана',6);no_last_spot(s)
s,_=scene('06b','Стандартный белый туман',6);no_last_spot(s);N.fog(s)
s,_=scene('06c','Цветной туман Near50 Far90',6);no_last_spot(s);N.fog(s,50,90,(190,150,255))
s,_=scene('06d','Неоднородный туман',6);no_last_spot(s);N.fog(s,50,90,(190,150,255),True)
s,_=scene('06e','Стелющийся слой Top 0.07 м',6);no_last_spot(s);volume_box(s,True)
s,_=scene('07','Объёмный свет Spot02',7);no_last_spot(s);volume_box(s)
for code,title,phase in [('08a','Исходное светило на Smoke','original'),('08b','Glow сквозь дым','glow_smoke'),('08c','Голубой Glow и кривая','cyan'),('08d','Добавлен Ring','ring'),('08e','Цветной Glow и Ray без Ring','colored'),('08f','Ray и Auto Secondary без Glow','secondary'),('08g','Дополнение — свечение Material ID14','material')]:
    s,_=scene(code,title,8,False);bg(s,'smoke' if phase in {'original','glow_smoke'} else 'solid',color=(0,0,0));lens(s,phase)
for code,title,kind in [('09a','Uniform 1% всего кадра','uniform'),('09b','Радиальное размытие всего кадра','radial'),('09c','Радиальное размытие по яркости','luminance'),('09d','Яркость и Checker Mask','checker')]:
    s,_=scene(code,title,9);no_last_spot(s);volume_box(s);N.blur_effect(s,kind)

# Reuse the user's own pumpkin from lab11 for the unconstrained individual exercise.
with bpy.data.libraries.load(str(ROOT/'output/lab11/Лаба11_Blender.blend'),link=False) as (a,b):b.scenes=[n for n in a.scenes if n.startswith('04 —')]
pump=b.scenes[0];s,_=scene('10','Собственная сцена — тыква в сумерках','ИДЗ',False);s['Исходник']='Собственная тыква-светильник из лабораторной11; отдельного варианта преподаватель ранее не выдавал';bg(s,'gradient')
for ob in pump.collection.objects:
    if ob.type in {'MESH','CURVE'}:cp=ob.copy();cp.data=ob.data.copy();cp.name='10 '+ob.name;s.collection.objects.link(cp)
s.camera.data.shift_x=0;s.camera.location=(1.4,-4.3,1.2);look(s.camera,(0,0,.12));s.camera.data.lens=55;s.camera.data.dof.use_dof=True;s.camera.data.dof.focus_distance=(s.camera.location-Vector((0,0,.05))).length;s.camera.data.dof.aperture_fstop=3.2
for name,loc,col,power,size in [('Тёплый внутри',(0,-.18,-.1),(255,100,20),25,.06),('Синий контровой',(1,1,1.4),(60,135,255),120,.5),('Мягкое заполнение',(-1.5,-2,2),(255,200,130),60,1.)]:
    d=bpy.data.lights.new('10 '+name,'POINT');o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=loc;d.energy=power;d.color=N.rgb(col)[:3];d.shadow_soft_size=size
bpy.context.window.scene=s;bpy.ops.mesh.primitive_plane_add(size=8,location=(0,0,-.56));floor=bpy.context.object;floor.name='10 Земля';mat=bpy.data.materials.new('10 Тёмная земля');mat.diffuse_color=N.rgb((24,30,43));mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=N.rgb((24,30,43));mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7;floor.data.materials.append(mat)
s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;nt,rl,out,c=N.begin(s);g=N.node(nt,'CompositorNodeGlare','Слабое свечение сердцевины');g.inputs['Type'].default_value='Fog Glow';g.inputs['Size'].default_value=.2;g.inputs['Strength'].default_value=.25;N.wire(nt,rl.outputs['Image'],g.inputs['Image']);N.finish(nt,rl,out,c,g.outputs['Image'])

# Keep only the new scenes; source geometry remains in excluded stage collections.
for old in list(bpy.data.scenes):
    if old.get('Номер лабораторной')!=14:bpy.data.scenes.remove(old)
for s in bpy.data.scenes:
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':a.spaces.active.shading.type='SOLID';a.spaces.active.shading.use_compositor='CAMERA';a.spaces.active.region_3d.view_perspective='CAMERA'
            if a.type=='PROPERTIES':a.spaces.active.context='WORLD'
bpy.context.window.scene=sc('07');bpy.context.view_layer.update()
(WORK/'scenes.json').write_text(json.dumps(RECORD,ensure_ascii=False,indent=2),encoding='utf-8');(WORK/'render_jobs.json').write_text(json.dumps(JOBS,ensure_ascii=False,indent=2),encoding='utf-8')
MAIN=OUT/'Лаба14_Blender.blend';bpy.ops.wm.save_as_mainfile(filepath=str(MAIN),compress=True);bpy.ops.file.make_paths_relative();bpy.ops.wm.save_as_mainfile(filepath=str(MAIN),compress=True)
for code,name in [('02','Вестибюль08_Blender.blend'),('03','Вестибюль09_Blender.blend'),('05b','Вестибюль10_Blender.blend'),('06e','Вестибюль11_Blender.blend'),('07','Вестибюль12_Blender.blend'),('08f','Оптические_эффекты14_Blender.blend'),('09d','Blur14_Blender.blend'),('10','Собственная_сцена_ИДЗ14.blend')]:
    bpy.ops.wm.open_mainfile(filepath=str(MAIN),use_scripts=False);s=sc(code);bpy.context.window.scene=s;path=OUT/name;bpy.data.libraries.write(str(path),{s},compress=True);bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False);s=sc(code);bpy.context.window.scene=s
    for old in list(bpy.data.scenes):
        if old!=s:bpy.data.scenes.remove(old)
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
print('LAB14_BUILD_OK',len(RECORD),'scenes',flush=True)
