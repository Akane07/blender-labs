"""Композиции настоящих рендеров; UI только кадрируется, без дорисовки."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from lab14_content import PANELS,UI
R=Path(__file__).resolve().parents[2];FIG=R/'work/lab14/figures';OUT=R/'output/lab14';RAW=R/'work/lab14/ui';UIOUT=OUT/'Снимки_интерфейса';UIOUT.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/times.ttf',26)
for key,box in {'fog':(1390,790,1910,1007),'layer':(1390,815,1910,1007),'volume':(1390,915,1910,1007),'ray':(1390,690,1910,1007),'blur':(1390,617,1910,789)}.items():
    if (RAW/(key+'.png')).exists():Image.open(RAW/(key+'.png')).crop(box).save(UIOUT/('ui_'+key+'.png'))
    else:assert (UIOUT/('ui_'+key+'.png')).exists(),'Нужен настоящий UI-снимок '+key
for key,panels in PANELS.items():
    cols=2 if len(panels)>1 else 1;rows=(len(panels)+cols-1)//cols;w=680 if cols==2 else 1000;hh=round(w*.75);canvas=Image.new('RGB',(w*cols,(hh+50)*rows),'#edf0f2');d=ImageDraw.Draw(canvas)
    for i,(code,label) in enumerate(panels):
        im=Image.open(FIG/(code+'.png')).convert('RGB');scale=min(w/im.width,hh/im.height);im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS);x=i%cols*w;y=i//cols*(hh+50);canvas.paste(im,(x+(w-im.width)//2,y+50+(hh-im.height)//2));ff=font
        for size in range(26,16,-1):
            ff=ImageFont.truetype('C:/Windows/Fonts/times.ttf',size)
            if d.textbbox((0,0),label,font=ff)[2]<w-20:break
        d.text((x+w/2,y+25),label,font=ff,fill='black',anchor='mm')
    canvas.save(FIG/(key+'.jpg'),quality=96,subsampling=0)
for key in UI:Image.open(UIOUT/(key+'.png')).convert('RGB').save(FIG/(key+'.jpg'),quality=97,subsampling=0)
canvas=Image.new('RGB',(1600,710),'#edf0f2');d=ImageDraw.Draw(canvas);ff=ImageFont.truetype('C:/Windows/Fonts/timesbd.ttf',39);d.text((800,33),'Лабораторная 14 — фон, туман и эффекты',font=ff,fill='black',anchor='mm');d.text((800,77),'9 заданий и собственная сцена',font=font,fill='black',anchor='mm')
for i,code in enumerate(['02','10']):canvas.paste(Image.open(FIG/(code+'.png')).convert('RGB').resize((800,600),Image.Resampling.LANCZOS),(i*800,110))
canvas.save(OUT/'Превью_Лаба14.png');print('FIGURES14_OK',len(PANELS),len(UI))
