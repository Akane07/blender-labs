"""Собственные процедурные растровый фон и 50 кадров облаков; bundled Python."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,json
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'output/lab14/Ресурсы';WORK=ROOT/'work/lab14';OUT.mkdir(parents=True,exist_ok=True);FRAMES=WORK/'cloud-frames';FRAMES.mkdir(parents=True,exist_ok=True)
def sky(w,h,phase=0,clouds=False):
    y,x=np.mgrid[0:h,0:w].astype(float);x/=w;y/=h
    top=np.array([27,36,78]);bottom=np.array([241,158,94]);f=y[...,None]**1.7;a=top+(bottom-top)*f
    if clouds:
        wave=np.sin(2*np.pi*x+phase+2*np.sin(y*7))+np.sin(4*np.pi*x-2*phase+y*13)*.45+np.cos(8*np.pi*x+3*phase-y*17)*.22
        c=np.clip((wave-.15)*.65,0,.6)*(.5+.5*np.sin(y*8)**2);a=a*(1-c[...,None])+np.array([136,151,195])*c[...,None]
    a=np.clip(a,0,255).astype('uint8');im=Image.fromarray(a);return im
im=sky(1600,900);d=ImageDraw.Draw(im)
d.ellipse((1110,215,1234,339),fill=(255,224,147))
for j,(base,amp,col) in enumerate([(610,78,(89,89,126)),(680,58,(58,69,103)),(765,40,(33,48,75))]):
    pts=[(x,round(base+amp*np.sin(x*.0035+j)+amp*.34*np.sin(x*.011+j*2))) for x in range(1601)];d.polygon(pts+[(1600,900),(0,900)],fill=col)
im.save(OUT/'Фон_сумерки.png')
for frame in range(50):sky(800,600,2*np.pi*frame/50,True).save(FRAMES/f'cloud_{frame+1:03d}.png')
(WORK/'asset-provenance.json').write_text(json.dumps({'creator':'Python numpy/Pillow, own procedural gradients, sine clouds and hill silhouettes','static':'Фон_сумерки.png','source_movie_frames':50,'fps':25,'source_movie_seconds':2,'loop':'trigonometric phases complete one period in 50 frames'},ensure_ascii=False,indent=2),encoding='utf-8');print('ASSETS14_OK')
