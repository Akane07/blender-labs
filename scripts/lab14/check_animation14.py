"""Реальный повтор MP4 в сохранённой сцене; несколько кадров и метаданные видео."""
from pathlib import Path
import bpy,json
R=Path(__file__).resolve().parents[2];W=R/'work/lab14/movie-checks';W.mkdir(parents=True,exist_ok=True);OUT=R/'output/lab14'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'Лаба14_Blender.blend'),use_scripts=False);s=next(s for s in bpy.data.scenes if s.get('Код')=='04');bpy.context.window.scene=s;s.render.resolution_percentage=40;s.cycles.samples=16
for frame in [0,12,25,49,50,75,100]:
    s.frame_set(frame);s.render.filepath=str(W/f'frame_{frame:03d}.png');bpy.ops.render.render(write_still=True)
movies={}
for path in [OUT/'Ресурсы/Фон_облака.mp4',OUT/'Лаба14_анимационный_фон.mp4']:
    if path.exists():
        im=bpy.data.images.load(str(path),check_existing=False);movies[path.name]={'source':im.source,'frames':im.frame_duration,'size':list(im.size),'bytes':path.stat().st_size}
(W.parent/'animation-metadata.json').write_text(json.dumps(movies,ensure_ascii=False,indent=2),encoding='utf-8');print('ANIMATION14_CHECKED',movies,flush=True)
