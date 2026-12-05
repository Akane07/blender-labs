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
def layout(nt):
    for i,n in enumerate(nt.nodes):n.location=((i%8)*210,-(i//8)*155);n.width=185
