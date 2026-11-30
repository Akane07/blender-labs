"""Проверка настоящих изображений и контейнеров MP4 без внешнего ffprobe."""
from pathlib import Path
import json,struct,hashlib
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[2];W=R/'work/lab14';F=W/'figures';O=R/'output/lab14';checks=[]
def ck(name,value,detail=None):
    checks.append({'check':name,'passed':bool(value),'detail':detail});assert value,(name,detail)
def arr(p):return np.array(Image.open(p).convert('RGB'),dtype=float)
jobs=json.loads((W/'render_jobs.json').read_text(encoding='utf-8'));images={}
for j in jobs:
    k=j['key'];im=Image.open(F/(k+'.png'));ck(k+' размер',im.size==(1000,750));a=arr(F/(k+'.png'));ck(k+' непустое изображение',float(a.std())>2);images[k]=a
for a,b in [('00','01'),('01','02'),('02','03'),('03','04'),('00','05a'),('05a','05b'),('06a','06b'),('06b','06c'),('06c','06d'),('06a','06e'),('06a','07'),('08a','08b'),('08b','08c'),('08c','08d'),('08d','08e'),('08e','08f'),('08a','08g'),('07','09a'),('07','09b'),('09b','09c'),('09c','09d')]:
    delta=float(np.abs(images[a]-images[b]).mean());ck(a+' / '+b+' различаются',delta>.03,round(delta,6))
for f in [50,100]:ck('Movie фаза 0 = '+str(f),np.abs(arr(W/'movie-checks/frame_000.png')-arr(W/f'movie-checks/frame_{f:03d}.png')).max()==0)
ck('Movie движется',float(np.abs(arr(W/'movie-checks/frame_000.png')-arr(W/'movie-checks/frame_025.png')).mean())>1)
def children(data,start,end):
    off=start
    while off+8<=end:
        size,typ=struct.unpack_from('>I4s',data,off);head=8
        if size==1:size=struct.unpack_from('>Q',data,off+8)[0];head=16
        if size==0:size=end-off
        yield typ.decode('latin1'),off+head,off+size
        off+=size
def find(data,path):
    start,end=0,len(data)
    for name in path:
        _,start,end=next(x for x in children(data,start,end) if x[0]==name)
    return start,end
videos={}
for name,nframes in [('Ресурсы/Фон_облака.mp4',50),('Лаба14_анимационный_фон.mp4',101)]:
    data=(O/name).read_bytes();start,_=find(data,['moov','mvhd']);version=data[start];ck(name+' mvhd v0',version==0);scale,duration=struct.unpack_from('>II',data,start+12);start,_=find(data,['moov','trak','mdia','minf','stbl','stsz']);count=struct.unpack_from('>I',data,start+8)[0];seconds=duration/scale;ck(name+' H264 avc1',b'avc1' in data);ck(name+' кадры',count==nframes,count);ck(name+' длительность',abs(seconds-nframes/25)<.001,seconds);videos[name]={'frames':count,'seconds':seconds,'fps':count/seconds,'bytes':len(data)}
decoded={f:arr(W/f'decoded-video/frame_{f:03d}.png') for f in [1,13,26,50,51,76,101]}
for f,a in decoded.items():ck('Декодирован кадр '+str(f),a.shape==(600,800,3) and a.std()>2)
ck('Итоговое видео движется',float(np.abs(decoded[1]-decoded[26]).mean())>1)
for f in [51,101]:ck('Повтор в MP4 1 / '+str(f),float(np.abs(decoded[1]-decoded[f]).mean())<2,round(float(np.abs(decoded[1]-decoded[f]).mean()),6))
from lab14_content import UI
for k in UI:
    path=O/'Снимки_интерфейса'/(k+'.png');im=Image.open(path);ck(k+' настоящий обрезанный PNG',im.width==520 and im.height>80)
result={'passed':all(x['passed'] for x in checks),'checks':checks,'videos':videos};(W/'pixel-qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print('PIXELS14_OK',len(checks),videos)
