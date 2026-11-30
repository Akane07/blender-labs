"""Статичная 3D-модель рассчитывается один раз, фон и итоговые 101 кадр сводятся в Blender."""
from pathlib import Path
import bpy,json
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'output/lab14';WORK=ROOT/'work/lab14';FG=WORK/'video-foreground.exr'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'Лаба14_Blender.blend'),use_scripts=False);s=next(s for s in bpy.data.scenes if s.get('Код')=='04');bpy.context.window.scene=s;s.frame_set(0);s.render.resolution_x=800;s.render.resolution_y=600;s.render.resolution_percentage=100;s.cycles.samples=16;s.render.film_transparent=True;s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='16';s.render.filepath=str(FG);bpy.ops.render.render(write_still=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.resolution_x=800;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.fps=25;s.frame_start=1;s.frame_end=101;s.render.use_sequencer=True;s.render.use_compositing=False;s.sequencer_colorspace_settings.name='Linear Rec.709';s.view_settings.view_transform='AgX'
ed=s.sequence_editor_create()
for start in [1,51,101]:
    clip=ed.strips.new_movie('Облака — цикл '+str(start),str(OUT/'Ресурсы/Фон_облака.mp4'),channel=1,frame_start=start);clip.frame_final_end=min(start+50,102)
    if hasattr(clip,'colorspace_settings'):clip.colorspace_settings.name='sRGB'
strip=ed.strips.new_image('Статичный вестибюль — линейный RGBA',str(FG),channel=2,frame_start=1);strip.frame_final_duration=101;strip.blend_type='ALPHA_OVER'
s.render.image_settings.media_type='VIDEO';s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.constant_rate_factor='HIGH';s.render.ffmpeg.audio_codec='NONE';s.render.filepath=str(OUT/'Лаба14_анимационный_фон.mp4');bpy.ops.render.render(animation=True)
(WORK/'video-provenance.json').write_text(json.dumps({'method':'Static geometry rendered once by Cycles16 to scene-linear EXR RGBA; three actual source MP4 strips loop 50+50+1 frames, AlphaOver in Blender VSE, AgX','frames':101,'fps':25,'seconds':4.04,'size':[800,600],'mapping':'VSE1–101 corresponds scene04 frames0–100; source0,50,100 repeat'},ensure_ascii=False,indent=2),encoding='utf-8');print('LAB14_ANIMATION_OK',flush=True)
