from pathlib import Path
import bpy,json,sys
ROOT=Path(__file__).resolve().parents[2];W=ROOT/'work/lab15';W.mkdir(parents=True,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];preview='--preview' in args
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'output/lab15/Лаба15_Blender.blend'),use_scripts=False)
folder=W/('preview' if preview else 'renders');folder.mkdir(exist_ok=True)
for s in sorted(bpy.data.scenes,key=lambda x:x['Код']):
 bpy.context.window.scene=s;bpy.context.view_layer.update();code=s['Код']
 if args and any(x.isdigit() for x in args) and code not in args:continue
 s.render.resolution_percentage=60 if preview else 100;s.cycles.samples=16 if preview else 40;s.render.filepath=str(folder/(code+'.png'));bpy.ops.render.render(write_still=True,scene=s.name);print('RENDER15',code,flush=True)
