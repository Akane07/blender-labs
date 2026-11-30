"""Узлы Blender 5.2: общие функции, композитор и собственные оптические маски."""
import bpy,math,json
def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def rgb(v):return tuple(linear(x/255) for x in v)+(1,)
def node(nt,typ,name=None):
    n=nt.nodes.new(typ)
    if name:n.name=n.label=name
    return n
def wire(nt,val,socket):
    if hasattr(val,'node'):nt.links.new(val,socket)
    else:socket.default_value=val
def mathn(nt,op,a,b=None,name=None):
    n=node(nt,'ShaderNodeMath',name);n.operation=op;wire(nt,a,n.inputs[0])
    if b is not None:wire(nt,b,n.inputs[1])
    return n.outputs[0]
def mix(nt,a,b,fac=1,mode='MIX',name=None):
    n=node(nt,'ShaderNodeMix',name);n.data_type='RGBA';n.blend_type=mode;n.clamp_factor=mode=='MIX';wire(nt,fac,n.inputs[0]);wire(nt,a,n.inputs[6]);wire(nt,b,n.inputs[7]);return n.outputs[2]
def ramp(nt,value,stops,name=None):
    n=node(nt,'ShaderNodeValToRGB',name);cr=n.color_ramp;cr.interpolation='LINEAR'
    for e,(pos,col) in zip(cr.elements,stops[:2]):e.position=pos;e.color=col
    for pos,col in stops[2:]:cr.elements.new(pos).color=col
    wire(nt,value,n.inputs[0]);return n.outputs['Color']
def mapr(nt,value,lo,hi,outlo=0,outhi=1,name=None):
    n=node(nt,'ShaderNodeMapRange',name);n.clamp=True
    for key,val in [('Value',value),('From Min',lo),('From Max',hi),('To Min',outlo),('To Max',outhi)]:wire(nt,val,n.inputs[key])
    return n.outputs['Result']
def drive(owner,path,obj,key,expr='v',index=None):
    fc=owner.driver_add(path) if index is None else owner.driver_add(path,index);d=fc.driver;d.type='SCRIPTED';d.expression=expr;v=d.variables.new();v.name='v';v.type='SINGLE_PROP';v.targets[0].id=obj;v.targets[0].data_path='['+json.dumps(key,ensure_ascii=False)+']';return fc
def control(s):
    c=bpy.data.collections.new(s['Код']+' Управление');s.collection.children.link(c);o=bpy.data.objects.new(s['Код']+' Настройки эффектов',None);c.objects.link(o);o.hide_set(True);o['Эффекты включены']=1.;return o
def val(nt,ctrl,key,value):
    ctrl[key]=float(value);ctrl.id_properties_ui(key).update(min=0,max=1000)
    n=node(nt,'ShaderNodeMath',key);n.operation='ADD';n.inputs[0].default_value=value;n.inputs[1].default_value=0;drive(n.inputs[0],'default_value',ctrl,key);return n.outputs[0]
def begin(s):
    s.view_layers[0].update_render_passes();nt=bpy.data.node_groups.new('Композитинг '+s['Код'],'CompositorNodeTree');nt.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');s.compositing_node_group=nt;s.render.use_compositing=True
    rl=node(nt,'CompositorNodeRLayers','Исходный рендер');rl.scene=s;out=node(nt,'NodeGroupOutput','Итог');ctrl=control(s);return nt,rl,out,ctrl
def finish(nt,rl,out,ctrl,result):
    sw=node(nt,'CompositorNodeSwitch','Показать эффект или оригинал');wire(nt,rl.outputs['Image'],sw.inputs['Off']);wire(nt,result,sw.inputs['On']);drive(sw.inputs['Switch'],'default_value',ctrl,'Эффекты включены','v>0.5');wire(nt,sw.outputs[0],out.inputs[0]);layout(nt)
def layout(nt):
    for i,n in enumerate(nt.nodes):n.location=((i%8)*210,-(i//8)*155);n.width=185
def coords(nt,image):
    n=node(nt,'CompositorNodeImageCoordinates','Координаты изображения');wire(nt,image,n.inputs['Image']);xyz=node(nt,'ShaderNodeSeparateXYZ');wire(nt,n.outputs['Normalized'],xyz.inputs[0]);return xyz.outputs['X'],xyz.outputs['Y'],n.outputs['Normalized']
def blur(nt,image,percent,name='Размытие',flat=False):
    rel=node(nt,'CompositorNodeRelativeToPixel','Проценты кадра в пиксели');rel.data_type='VECTOR';rel.reference_dimension='PER_DIMENSION';rel.inputs[0].default_value=(percent,percent);wire(nt,image,rel.inputs['Image'])
    n=node(nt,'CompositorNodeBlur',name);n.inputs['Type'].default_value='Flat' if flat else 'Gaussian';wire(nt,image,n.inputs['Image']);wire(nt,rel.outputs[0],n.inputs['Size']);return n.outputs[0]
def radius(nt,x,y,cx,cy,aspect=4/3):
    xx=mathn(nt,'MULTIPLY',mathn(nt,'SUBTRACT',x,cx),aspect);yy=mathn(nt,'SUBTRACT',y,cy);return mathn(nt,'SQRT',mathn(nt,'ADD',mathn(nt,'MULTIPLY',xx,xx),mathn(nt,'MULTIPLY',yy,yy)))
def fog(s,near=0,far=100,color=(255,255,255),hetero=False):
    s.view_layers[0].use_pass_mist=True;s.view_layers[0].use_pass_z=True;s.world.mist_settings.start=3.5;s.world.mist_settings.depth=4.5;s.world.mist_settings.falloff='LINEAR'
    nt,rl,out,c=begin(s);a=val(nt,c,'Near плотность %',near);b=val(nt,c,'Far плотность %',far)
    amount=mapr(nt,rl.outputs['Mist'],0,1,mathn(nt,'DIVIDE',a,100),mathn(nt,'DIVIDE',b,100),'Плотность на границах дистанции')
    bg=val(nt,c,'Туман на фоне',1);sky=mathn(nt,'GREATER_THAN',rl.outputs['Depth'],1000);amount=mathn(nt,'MULTIPLY',amount,mathn(nt,'SUBTRACT',1,mathn(nt,'MULTIPLY',sky,mathn(nt,'SUBTRACT',1,bg))))
    col=rgb(color)
    if hetero:
        x,y,v=coords(nt,rl.outputs['Image']);noise=node(nt,'ShaderNodeTexNoise','Карта неоднородности');noise.inputs['Scale'].default_value=7;noise.inputs['Detail'].default_value=3;wire(nt,v,noise.inputs['Vector']);amount=mathn(nt,'MULTIPLY',amount,mapr(nt,noise.outputs['Factor'],.25,.75,.3,1));col=ramp(nt,noise.outputs['Factor'],[(.25,rgb((80,124,178))),(.75,rgb(color))],'Разноцветный туман')
    result=mix(nt,rl.outputs['Image'],col,amount,name='Туман по глубине');c['Начало дистанции м']=3.5;c['Конец дистанции м']=8.;s['Fog RGB sRGB']=json.dumps(color);s['Тип тумана']='Неоднородный экранный' if hetero else 'Стандартный по глубине';finish(nt,rl,out,c,result);return c
def pseudo(s,luminance=False):
    v=s.view_layers[0];v.use_pass_diffuse_direct=True;v.use_pass_diffuse_indirect=True
    nt,rl,out,c=begin(s);c['Справка Physical Scale Max cd']=100.;source=rl.outputs['Image'] if luminance else mix(nt,rl.outputs['Diffuse Direct'],rl.outputs['Diffuse Indirect'],mode='ADD',name='Диффузное освещение без цвета')
    if not luminance:
        denoise=node(nt,'CompositorNodeDenoise','Шумоподавление диффузного канала');wire(nt,source,denoise.inputs['Image']);source=denoise.outputs['Image']
    bw=node(nt,'CompositorNodeRGBToBW','Относительная яркость' if luminance else 'Относительное диффузное освещение');wire(nt,source,bw.inputs[0]);ref=val(nt,c,'Верх относительной шкалы',1.5 if not luminance else .5);f=mapr(nt,bw.outputs[0],0,ref)
    if luminance:
        f=mathn(nt,'DIVIDE',mathn(nt,'LOGARITHM',mathn(nt,'ADD',1,mathn(nt,'MULTIPLY',f,99)),10),2,'Логарифмическая шкала')
        f=ramp(nt,f,[(0,rgb((14,17,85))),(.25,rgb((0,110,255))),(.5,rgb((20,205,140))),(.75,rgb((255,225,15))),(1,rgb((245,20,10)))],'Холодное к тёплому')
    else:f=ramp(nt,f,[(0,(0,0,0,1)),(1,(1,1,1,1))],'Линейная серая шкала')
    s['Псевдоцвет']='Luminance Colored Logarithmic — относительная яркость RGB' if luminance else 'Illuminance Gray Scale Linear — относительный диффузный свет, без калибровки люкс';s.view_settings.view_transform='Standard';finish(nt,rl,out,c,f)
def blur_effect(s,kind):
    nt,rl,out,c=begin(s);original=rl.outputs['Image'];blend=val(nt,c,'Blend %',70);blend=mathn(nt,'DIVIDE',blend,100)
    if kind=='uniform':
        modified=blur(nt,original,.01,'Uniform 1% — равномерный фильтр',True);bright=val(nt,c,'Brighten %',30);modified=mix(nt,modified,mathn(nt,'ADD',1,mathn(nt,'DIVIDE',bright,100)),mode='MULTIPLY');result=mix(nt,original,modified,blend)
    else:
        d=node(nt,'CompositorNodeDBlur','Радиальный след 10%');d.inputs['Samples'].default_value=5;d.inputs['Center'].default_value=(.5,.5);d.inputs['Scale'].default_value=1.1;d.inputs['Amount'].default_value=0;wire(nt,original,d.inputs['Image']);modified=d.outputs[0];c['Trail %']=100.;c['Pixel Radius %']=10.
        fac=blend
        if kind in {'luminance','checker'}:
            bw=node(nt,'CompositorNodeRGBToBW','Выбор по яркости');wire(nt,original,bw.inputs[0]);mask=mapr(nt,bw.outputs[0],.08,.7);mask=blur(nt,mask,.05,'Feather 5%');fac=mathn(nt,'MULTIPLY',mask,blend);bright=val(nt,c,'Luminance Brighten %',100);c['Справка Luminance Feather %']=5.;modified=mix(nt,modified,mathn(nt,'ADD',1,mathn(nt,'DIVIDE',bright,100)),mode='MULTIPLY',name='Осветление выбранного')
        if kind=='checker':
            x,y,v=coords(nt,original);checker=node(nt,'ShaderNodeTexChecker','Map Mask — Checker');checker.inputs['Scale'].default_value=8;wire(nt,v,checker.inputs['Vector']);mask=mapr(nt,checker.outputs['Factor'],0,1,.1,1,'Min 10% Max 100%');mask=blur(nt,mask,.05,'Feather Checker 5%');fac=mathn(nt,'MAXIMUM',fac,mask);c['Map Mask Brighten %']=100.;c['Map Mask Blend %']=100.;c['Map Mask Min %']=10.;c['Map Mask Max %']=100.;c['Map Mask Feather %']=5.
        result=mix(nt,original,modified,fac)
    s['Blur']='Uniform1% Blend70 Brighten30' if kind=='uniform' else kind;s['Blur отличие']='Радиальный Scale 1.1 — выбранный аналог Trail; осветление и порог маски подобраны, не численная модель Max';finish(nt,rl,out,c,result)
