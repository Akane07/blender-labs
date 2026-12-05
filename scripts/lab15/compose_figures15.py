"""Композиции настоящих рендеров и обрезка подлинных UI без дорисовки."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from lab15_content import PANELS,UI
R=Path(__file__).resolve().parents[2];W=R/'work/lab15';FIG=W/'figures';FIG.mkdir(exist_ok=True);OUT=R/'output/lab15';RAW=R/'work/lab15/ui';UIOUT=OUT/'Снимки_интерфейса';UIOUT.mkdir(exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/times.ttf',25)
# Crop rectangles come from inspected1920x1032native captures.
BOXES={'renderer':('renderer',(1605,280,1910,692)),'ui_glass':('glass',(132,280,541,766)),'ui_ao':('ao',(780,497,1515,935)),'ui_day':('day',(1308,543,1910,989))}
for key,(raw,box) in BOXES.items():
 if (RAW/(raw+'.png')).exists():Image.open(RAW/(raw+'.png')).crop(box).save(UIOUT/(key+'.png'))
 else:assert (UIOUT/(key+'.png')).exists(),'Нужен подлинный снимок '+key
for key,panels in PANELS.items():
 cols=len(panels);w=680 if cols>1 else 1000;hh=round(w*.75);canvas=Image.new('RGB',(w*cols,hh+52),'#edf0f2');d=ImageDraw.Draw(canvas)
 for i,(code,label) in enumerate(panels):
  im=Image.open(W/'renders'/(code+'.png')).convert('RGB');im=im.resize((w,hh),Image.Resampling.LANCZOS);canvas.paste(im,(i*w,52));ff=font
  for size in range(25,15,-1):
   ff=ImageFont.truetype('C:/Windows/Fonts/times.ttf',size)
   if d.textbbox((0,0),label,font=ff)[2]<w-20:break
  d.text((i*w+w/2,26),label,font=ff,fill='black',anchor='mm')
 canvas.save(FIG/(key+'.jpg'),quality=96,subsampling=0)
for key in UI:Image.open(UIOUT/(key+'.png')).convert('RGB').save(FIG/(key+'.jpg'),quality=97,subsampling=0)
canvas=Image.new('RGB',(1600,695),'#edf0f2');d=ImageDraw.Draw(canvas);f=ImageFont.truetype('C:/Windows/Fonts/timesbd.ttf',36);d.text((800,32),'Лабораторная15 — материалы и дневной свет',font=f,fill='black',anchor='mm');d.text((800,72),'Три задания: стекло, керамика/AO, Daylight Минска',font=font,fill='black',anchor='mm')
for i,code in enumerate(['12','10']):canvas.paste(Image.open(W/'renders'/(code+'.png')).convert('RGB').resize((800,600),Image.Resampling.LANCZOS),(i*800,95))
canvas.save(OUT/'Превью_Лаба15.png');print('FIGURES15_OK',len(PANELS),len(UI))
