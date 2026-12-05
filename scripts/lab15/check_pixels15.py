from pathlib import Path
from PIL import Image
import json,numpy as np
R=Path(__file__).resolve().parents[2];W=R/'work/lab15';C=[];A={}
def ck(msg,ok,detail=None):C.append({'check':msg,'passed':bool(ok),'detail':detail})
for i in range(16):
 k=f'{i:02}';im=Image.open(W/'renders'/(k+'.png'));a=np.asarray(im.convert('RGB'),dtype=float);A[k]=a;ck(k+' размер1000x750',im.size==(1000,750));ck(k+' непустое',a.std()>5)
for a,b in [('00','01'),('01','02'),('14','15'),('02','04'),('13','12'),('06','05'),('07','08'),('08','09'),('09','10'),('11','10')]:
 diff=float(np.abs(A[a]-A[b]).mean());ck(a+'/'+b+' видимый эффект',diff>.03,round(diff,6))
ck('EV14 ярче EV15',A['08'].mean()>A['07'].mean(),[A['07'].mean(),A['08'].mean()]);ck('AO затемняет контакт',A['12'][350:650,250:800].mean()<A['13'][350:650,250:800].mean());ck('Непрямой свет повышает среднюю яркость',A['10'].mean()>A['09'].mean())
for p in (R/'output/lab15/Снимки_интерфейса').glob('*.png'):
 im=Image.open(p);ck(p.name+' native UI непустой',min(im.size)>250 and np.asarray(im).std()>5)
q={'passed':all(x['passed'] for x in C),'total':len(C),'checks':C};(W/'pixel-qa.json').write_text(json.dumps(q,ensure_ascii=False,indent=2),encoding='utf-8');print('PIXELS15',q['passed'],len(C),[x for x in C if not x['passed']]);assert q['passed']
