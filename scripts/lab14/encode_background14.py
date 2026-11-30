"""Кодирование собственных кадров в настоящий MP4 средствами Blender VSE."""
from pathlib import Path
import bpy
ROOT=Path(__file__).resolve().parents[2];FRAMES=ROOT/'work/lab14/cloud-frames';OUT=ROOT/'output/lab14/Ресурсы/Фон_облака.mp4'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='BLENDER_EEVEE';s.render.resolution_x=800;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.fps=25;s.frame_start=1;s.frame_end=50;s.render.use_sequencer=True;s.render.use_compositing=False
ed=s.sequence_editor_create();strip=ed.strips.new_image('Собственные облака',str(FRAMES/'cloud_001.png'),channel=1,frame_start=1)
for frame in range(2,51):strip.elements.append(f'cloud_{frame:03d}.png')
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.render.image_settings.media_type='VIDEO';s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.constant_rate_factor='HIGH';s.render.ffmpeg.ffmpeg_preset='GOOD';s.render.ffmpeg.audio_codec='NONE';s.render.filepath=str(OUT)
bpy.ops.render.render(animation=True);assert OUT.stat().st_size>1000;print('BACKGROUND_MOVIE14_OK',OUT.stat().st_size)
