"""Декодирование итогового H264 средствами Blender VSE для независимой проверки кадров."""
from pathlib import Path
import bpy,json
R=Path(__file__).resolve().parents[2];W=R/'work/lab14/decoded-video';W.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.resolution_x=800;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.fps=25;s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG';s.view_settings.view_transform='Standard'
strip=s.sequence_editor_create().strips.new_movie('Итоговое видео',str(R/'output/lab14/Лаба14_анимационный_фон.mp4'),channel=1,frame_start=1)
meta={'duration_frames':strip.frame_duration,'fps':s.render.fps,'dimensions':[800,600],'checks':[]}
for f in [1,13,26,50,51,76,101]:
    s.frame_set(f);s.render.filepath=str(W/f'frame_{f:03d}.png');bpy.ops.render.render(write_still=True);meta['checks'].append(f)
(W.parent/'video-decode.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
print('VIDEO14_DECODED',meta,flush=True)
