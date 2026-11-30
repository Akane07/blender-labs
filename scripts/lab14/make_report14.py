"""Отчёт лабораторной 13 по стилю сохранённого отчёта лабораторной 4."""
from pathlib import Path
from copy import deepcopy
import json, re, hashlib
from PIL import Image
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'output/lab14';OUT.mkdir(parents=True,exist_ok=True)
FIG=ROOT/'work/lab14/figures'
REFERENCE=next((ROOT/'examples/lab4').glob('*.docx'))
assert hashlib.sha256(REFERENCE.read_bytes()).hexdigest()=='e5f3eaeb1f23055a2ab799d891f52dab1193aa4e261eebe991fdaed6f6b2433e'
doc=Document(REFERENCE)
for child in list(doc._element.body):
    if child.tag!=qn('w:sectPr'):doc._element.body.remove(child)
section=doc.sections[0]
section.page_width=Cm(21);section.page_height=Cm(29.7)
section.left_margin=Cm(3);section.right_margin=Cm(1.5);section.top_margin=section.bottom_margin=Cm(2)
for name in ['Normal','Title','Heading 1','Heading 2']:
    try:style=doc.styles[name]
    except KeyError:style=doc.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
    style.font.name='Times New Roman';style.font.size=Pt(14);style.font.color.rgb=RGBColor(0,0,0)
    style.paragraph_format.line_spacing=1.5
doc.core_properties.title='Лабораторная работа 14 Фон и эффекты'
doc.core_properties.subject='Выполнение методички 3ds Max в Blender 5.2.1'

def runs(p,text,size=14,bold=False):
    for part in re.split(r'(\*\*.*?\*\*)',text):
        if not part:continue
        r=p.add_run(part[2:-2] if part.startswith('**') else part)
        r.font.name='Times New Roman';r.font.size=Pt(size);r.font.color.rgb=RGBColor(0,0,0);r.bold=bold or part.startswith('**')
        r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')

def p(text='',indent=True,keep=False,size=14):
    pp=doc.add_paragraph();pp.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    pp.paragraph_format.first_line_indent=Cm(1.25) if indent else Cm(0)
    pp.paragraph_format.line_spacing=1.5;pp.paragraph_format.space_after=Pt(0);pp.paragraph_format.keep_with_next=keep;pp.paragraph_format.keep_together=True
    runs(pp,text,size);return pp

def h(text,level=1,newpage=False):
    pp=doc.add_paragraph(style='Heading '+str(level));pp.alignment=WD_ALIGN_PARAGRAPH.CENTER if level==1 else WD_ALIGN_PARAGRAPH.LEFT
    pp.paragraph_format.first_line_indent=Cm(0);pp.paragraph_format.page_break_before=newpage;pp.paragraph_format.keep_with_next=True
    pp.paragraph_format.space_before=Pt(10);pp.paragraph_format.space_after=Pt(8);runs(pp,text,bold=True);return pp

def steps(items):
    for i,text in enumerate(items,1):
        pp=p(str(i)+'. '+text,indent=False)
        pp.paragraph_format.left_indent=Cm(.7);pp.paragraph_format.first_line_indent=Cm(-.7)

def table(rows,widths=(7.1,9.4)):
    t=doc.add_table(rows=0,cols=len(widths));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    for col,width in zip(t.columns,widths):col.width=Cm(width)
    borders=OxmlElement('w:tblBorders')
    for side in ['top','left','bottom','right','insideH','insideV']:
        e=OxmlElement('w:'+side);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
    t._tbl.tblPr.append(borders)
    for i,values in enumerate(rows):
        row=t.add_row()
        cant_split=OxmlElement('w:cantSplit');row._tr.get_or_add_trPr().append(cant_split)
        if i==0:
            repeat=OxmlElement('w:tblHeader');row._tr.get_or_add_trPr().append(repeat)
        for j,value in enumerate(values):
            c=row.cells[j];c.width=Cm(widths[j]);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tcpr=c._tc.get_or_add_tcPr();marg=OxmlElement('w:tcMar')
            for side in ['top','bottom','left','right']:
                e=OxmlElement('w:'+side);e.set(qn('w:w'),'85');e.set(qn('w:type'),'dxa');marg.append(e)
            tcpr.append(marg)
            if i==0:
                fill=OxmlElement('w:shd');fill.set(qn('w:fill'),'E7E6E6');tcpr.append(fill)
            pp=c.paragraphs[0];pp.paragraph_format.line_spacing=1.15;pp.paragraph_format.space_after=Pt(0)
            runs(pp,str(value),size=12,bold=i==0)
    return t

from lab14_content import CAPTIONS,UI,QUESTIONS
WORK=ROOT/'work/lab14';QA=json.loads((WORK/'model-qa.json').read_text(encoding='utf-8'));assert QA['passed'];REGISTRY=list(CAPTIONS);NUM={k:i+1 for i,k in enumerate(REGISTRY)};used=[]
def figure(key,width=15.4):
    path=FIG/(key+'.jpg');assert path.exists(),path
    pp=doc.add_paragraph();pp.alignment=WD_ALIGN_PARAGRAPH.CENTER;pp.paragraph_format.keep_with_next=True;pp.paragraph_format.line_spacing=1;pp.paragraph_format.space_before=pp.paragraph_format.space_after=Pt(0);pp.paragraph_format.first_line_indent=Cm(0)
    pic=pp.add_run().add_picture(str(path),width=Cm(width));pic._inline.docPr.set('descr',CAPTIONS[key]);cp=p('Рис. '+str(NUM[key])+' — '+CAPTIONS[key],False);cp.alignment=WD_ALIGN_PARAGRAPH.CENTER;cp.paragraph_format.space_after=Pt(8);used.append(key)

pp=p('[Титульный лист — оформить самостоятельно]',False);pp.alignment=WD_ALIGN_PARAGRAPH.CENTER;fill=OxmlElement('w:shd');fill.set(qn('w:fill'),'EEEEEE');pp._p.get_or_add_pPr().append(fill)
for r in pp.runs:r.italic=True;r.font.color.rgb=RGBColor.from_string('666666')
pp=doc.add_paragraph(style='Title');pp.alignment=WD_ALIGN_PARAGRAPH.CENTER;runs(pp,'Лабораторная работа 14\nФон атмосферные и оптические эффекты',bold=True)
p('**Цель работы:** настроить постоянный, градиентный, растровый и анимационный фон; изучить псевдоцвет, туман, рассеяние света, оптические эффекты и размытие изображения.')
p('Работа выполнена в Blender 5.2.1 LTS по файлу «14.docx», внутри которого указан номер 19. Результат имеет номер 14. Исходник — «Вестибюль06» лабораторной 13 на основе пользовательской модели лабораторной 7. Меши и матрицы 14 исходных объектов сохранены; двенадцать деревьев остаются экземплярами геометрических узлов. Камера опущена, чтобы фон был виден за деревьями.')
p('Девять заданий, контрольные сравнения и самостоятельная сцена представлены 25 сценами. Конечные этапы сохранены также восемью отдельными файлами. Сцены и растровые ресурсы созданы через Python API и собственные скрипты. Ручная проверка и её границы приведены в конце. Прямого совпадения старых алгоритмов 3ds Max и Blender не предполагается.')
h('Краткие теоретические сведения')
p('Фон — изображение за объектами. Он может быть одноцветным, градиентным, растровым или меняться по кадрам. Видимый фон и освещение окружением — разные задачи: в этой работе они разделены узлом Is Camera Ray, поэтому смена неба не перекрашивает освещение вестибюля.')
p('Псевдоцвет переводит числовой канал в серую или цветную шкалу. Линейная шкала сохраняет пропорциональность, логарифмическая раскрывает слабые значения. Illuminance описывает падающее освещение, Luminance — отражённую яркость. Здесь получены относительные диагностические изображения. Ватты Blender и введённое в Max Physical Scale 100 cd сами по себе не создают калибровку в люксах или кд/м².')
p('Standard Fog смешивает исходный цвет с туманом в зависимости от глубины. Near и Far в методичке — проценты плотности на границах диапазона камеры. Layered Fog ограничен высотой. Volume Light возникает при рассеянии света в настоящей среде: для этого нужен объём, а не только фон.')
p('Glow, Ring, Ray и вторичные блики изменяют изображение около видимого светила. Они не являются дополнительной геометрией. Размытие обрабатывает соседние пиксели или создаёт след к центру кадра. Маска по яркости либо текстуре ограничивает область эффекта; Feather смягчает переход.')
p('Таблица 1 — Соответствие инструментов 3ds Max и Blender',False,True)
table([
('3ds Max','Blender и принятое соответствие'),
('Environment Background Color','Background в отдельной ветви World для камеры'),
('Gradient / Color 2 Position 0,75','Color Ramp из трёх цветов; средняя точка 0,75'),
('Bitmap / Environment / Instance','Image Texture с Window; существующий datablock изображения переиспользуется'),
('Movie / повтор / кадры 0–100','Movie, Frames 50, Start 0, Cyclic и Auto Refresh; MP4 101 кадр'),
('Lighting Analysis Pseudo Color','Относительные Diffuse Direct + Indirect либо RGB To BW; калибровка не заявляется'),
('Gray / Linear; Colored / Logarithmic','Линейная серая шкала; log10(1+99f)/2 и цветная шкала'),
('Physical Scale 100 cd','Справочное значение исходного задания, без пересчёта в физические единицы'),
('Standard Fog Near 50 Far 90','Mist 3,5–8 м → смешивание от 50 до 90%; отдельные проценты и дистанции'),
('Layered Top 0,07 / Density 100','Volume Scatter; Top 0,07 м, Density 100 → выбранные 12 м⁻¹'),
('Volume Light Spot02 / Density 10','Локальная среда Spot02, Density 10 → выбранные 1,5 м⁻¹'),
('Glow / Ring / Radial Falloff','Собственные маски координат кадра и RGB Curves'),
('Ray Num 200 / Sharp 10 / Size 300','20 Streaks × 10 и тонкая угловая маска; выбранные аналоги масштаба и резкости'),
('Auto Secondary Blue Circle Qty 50','50 окружностей в композиторе; управление количеством и размером'),
('Glow по Material ID','Pass Index 14 → Material Index → ID Mask 14 → Fog Glow'),
('Uniform / Radial Blur','Flat Blur 1% / Directional Blur Scale 1,1; выбранное соответствие Trail'),
('Luminance / Map Mask / Feather','Маска яркости, Checker, Gaussian Blur маски 5%')
],(6.5,10))
h('Как открыть и показать работу')
p('Открыть «Лаба14_Blender.blend» и выбрать код сцены в верхнем списке. Num0 показывает камеру, F12 рассчитывает кадр, F11 открывает последний результат. Основные сцены используют Cycles: узлы унаследованного света и объём проверены именно в нём. Solid показывает геометрию, но не фон и композитор.')
p('Для управления раскрыть «Код Управление» в Outliner, включить глаз у «Код Настройки эффектов» и выбрать Empty. Далее открыть «Объект → Пользовательские свойства». «Эффекты включены» переключает оригинал и обработку; после изменения повторяют F12, Ctrl+Z возвращает значение.')
p('Регуляторы Fog и оптических эффектов связаны простыми драйверами. Поля «Справка» и часть параметров Blur только документируют настройку: реальные узлы указаны в заданиях. Исходные состояния находятся в исключённых коллекциях «Этапы Код (скрыто)». Для просмотра включают нужную коллекцию в слое и временно скрывают итоговую геометрию.')
p('PNG упакован. Movie не упаковывается: папка «Ресурсы» остаётся рядом с blend, путь — //Ресурсы/Фон_облака.mp4. Готовый итоговый MP4 открывается отдельно.')

h('Задание 1 Сплошной фон',newpage=True)
steps(['Из исходного Вестибюль06 создан контроль 00 с чёрным фоном. Сцена 01 содержит ту же геометрию, ракурс и освещение.',
'В узлах World выбрана ветвь «Фон для камеры». Цвет задан sRGB 35/53/86 и переведён в линейный RGB, Strength 1. Light Path Is Camera Ray направляет её только к лучам камеры.',
'На рис. 1 сравниваются исходный и новый фон. Освещение здания и земли сохраняется, поскольку освещающая ветвь World не заменялась. Для повторения вручную: Shader Editor → World, выбрать «Фон для камеры», изменить Color и выполнить F12.'])
figure('solid')
p('После AgX видимый цвет не обязан совпадать с восьмибитным значением, введённым до преобразования. Это не ошибка назначения Background.')

h('Задание 2 Градиентный фон',newpage=True)
steps(['В сцене 02 Texture Coordinate Window → Separate XYZ, выход Y, подключён к Color Ramp. Цвет зависит от вертикальной координаты изображения.',
'Шкала имеет три точки: 0 — sRGB 255/229/151, 0,75 — 209/73/48, 1 — 65/13/48. Средний цвет соответствует Color 2 Position 0,75. Интерполяция линейная.',
'Выход Color Ramp подключён к «Фон для камеры». Это экранная карта окружения, не физическое небо. В Blender переиспользуется тот же datablock, что соответствует смыслу Instance. Конечная сцена сохранена как «Вестибюль08_Blender.blend».'])
figure('gradient',12.4)
p('Для показа сдвига границы нужно открыть Shader Editor → World, выбрать среднюю точку узла «Градиент — средний цвет 0.75», изменить Position, выполнить F12 и вернуть 0,75.')

h('Задание 3 Растровый фон',newpage=True)
steps(['Для сцены 03 собственным скриптом создан PNG 1600×900: сумеречный градиент, три слоя холмов и светлый диск. Внешняя фотография не использовалась; ручная работа в графическом редакторе не заявляется.',
'Image Texture «Растровый фон» получает координаты Window и передаёт Color в Background камеры. Изображение упаковано через image.pack(), а исходный PNG дополнительно включён в «Ресурсы».',
'Рис. 3 показывает результат. Сцена сохранена как «Вестибюль09_Blender.blend». Для собственной замены открывают другое изображение в том же узле, затем упаковывают ресурсы и сохраняют отдельную копию файла.'])
figure('bitmap',12.4)

h('Задание 4 Анимационный фон',newpage=True)
steps(['Скриптом созданы 50 кадров движущегося процедурного облачного фона. Blender VSE собрал настоящий H264 MP4 800×600, 25 кадров/с, продолжительность 2 с. Это собственный учебный ресурс.',
'В сцене 04 Image Texture использует Movie, Frames=50, Start Frame=0, Cyclic и Auto Refresh включены. Диапазон сцены 0–100 включительно содержит 101 кадр. Кадры 0, 12, 25, 49, 50, 75 и 100 отдельно рассчитаны для проверки.',
'Итоговый «Лаба14_анимационный_фон.mp4» содержит 101 кадр 800×600 при 25 кадрах/с, длительность 4,04 с. Так как геометрия и свет не меняются, один прозрачный передний план рассчитан в Cycles, а движущийся фон и этот EXR скомпонованы VSE в линейном пространстве с AgX. 101 отдельный расчёт трёхмерной сцены не выполнялся.'])
figure('movie')
p('Кадры 0, 50 и 100 повторяют фазу фона, кадры 12 и 25 отличаются. Семь кадров готового MP4 также декодированы обратно. Файл ресурса нужно передавать вместе с blend; отсутствие этой папки приводит к пропавшему фону.')

h('Задание 5 Диагностический псевдоцвет',newpage=True)
steps(['Сцена 05a складывает реальные проходы Diffuse Direct и Diffuse Indirect, без умножения на Diffuse Color. После денойза и RGB To BW значение нормируется верхней границей 1,5 и переводится в линейную серую шкалу.',
'Сцена 05b получает относительную яркость итогового RGB. Верх шкалы принят 0,5. После ограничения f в пределах 0–1 применяется log10(1+99f)/2 и Color Ramp: синий → голубой → зелёный → жёлтый → красный.',
'Диагностика использует View Transform Standard, чтобы AgX не искажал условную шкалу. В обоих контроллерах сохранено «Справка Physical Scale Max cd» = 100; оно документирует задание и не является работающей фотометрической калибровкой.'])
figure('pseudo')
p('Рис. 5 показывает разные величины и разные преобразования. Красный означает верх выбранной относительной шкалы, а не опасную освещённость или конкретное число люкс. Иллюстрация не заменяет профессиональный светотехнический расчёт. Конечный этап сохранён в «Вестибюль10_Blender.blend».')

h('Задание 6 Стандартный и стелющийся туман',newpage=True)
steps(['В сценах 06a–06e Spot03 выключен множителем 0. Остальные источники имеют Radius 0,15 м: Cycles рассчитывает мягкие тени от конечного размера источника. Это аналог принципа Area Shadows.',
'06a — контроль без Fog. В 06b включён Mist: Start 3,5 м, Depth 4,5 м, линейный спад. Смешивание с белым цветом меняется от Near 0% до Far 100%. Это экранный туман по глубине, без рассеяния лучей.',
'06c: цвет sRGB 190/150/255, Near 50%, Far 90%. Проценты назначены плотности на границах дистанции 3,5–8 м; 50 и 90 не являются метрами. «Туман на фоне» = 1 включает обработку неба.'])
figure('fog');h('Неоднородность и настройки Fog',2,newpage=True);figure('colorfog')
p('В 06d Noise Texture по координатам кадра модулирует количество и цвет тумана. Scale 7, Detail 3; плотность карты перенормирована из 0,25–0,75 в 0,3–1. Это неоднородный экранный слой, а не физическое поле дыма в пространстве. Рис. 8 показывает настоящие свойства стандартного варианта.');figure('ui_fog',14)
h('Стелющийся слой',2,newpage=True)
p('06e — Layered с настоящим Volume Scatter в объёме 8×8×0,10 м. Низ −0,01 м, Top 0,07 м, шум верхней границы до ±0,012 м. Density 100 соответствует выбранным 12 м⁻¹. По нормированной высоте h плотность убывает как exp(−4h), выше границы она нулевая.');figure('layer',10.5)
p('Top, Bottom, Density и Horizon Noise управляют материалом через драйверы. Высоты за пределами контейнера требуют увеличения объёма. Слой освещается источниками и отличается от экранного Fog. Конечный файл — «Вестибюль11_Blender.blend».');figure('ui_layer',14)

h('Задание 7 Объёмный свет Spot02',newpage=True)
steps(['В сцене 07 экранный Fog и слой отключены. Добавлена среда для Spot02.',
'Volume Scatter находится в контейнере 8×8×1,82 м. Плотность ограничена прямоугольной пирамидой Spot02: за источником и вне луча она нулевая, между внутренней и внешней границей плавно спадает.',
'Только Spot02 и его помощник участвуют в рассеянии; остальные Light и World исключены из него. Density 10 → выбранные 1,5 м⁻¹. Экспоненциальное ослабление определяется физическим прохождением света в среде, а не старым флажком Autodesk.'])
p('Spot03 выключен; другие источники освещают поверхности. Anisotropy 0,35, Volume Bounces 1. Файл — «Вестибюль12_Blender.blend». Для опыта уменьшить Density Max, выполнить F12 и вернуть 10.')
figure('volume',10.2);figure('ui_volume',14)

h('Задание 8 Оптические эффекты',newpage=True)
p('Созданы новые сцены 08a–08g с Point Omni01 мощностью 80 Вт. Так как сам Point невидим для камеры, на его месте находится сфера радиусом 0,045 м с эмиссией 15. Светило расположено в точке (0,35; 0,5) нормированного кадра из-за смещения камеры. Маски привязаны к его проекции. Это учебный вариант для единственного открытого светила, а не универсальная система оптического перекрытия.')
steps(['08a содержит только светило и процедурный Smoke из Noise Scale 8, Detail 5, Distortion 1,4. 08b добавляет тёплый Glow: Size 120, Intensity 90. Выбранное соответствие размера — Size/1000 высоты кадра, силы — Intensity/100.',
'В 08c Smoke заменён чёрным фоном, Glow Size 250, Intensity 200, цвет sRGB 0/190/255. RGB Curves задаёт радиальный спад: (0;1), (0,12;0,45), (0,5;0,18), (0,9;0,09), (1;0). Дополнительный множитель (1−r)² обнуляет край. Это собственная редактируемая кривая по мотивам рисунка методички.',
'08d добавляет Ring: Size 65, Intensity 60, Thickness 40%. Радиус выбран Size/300 высоты, толщина — 40% радиуса, цвет тот же голубой.'])
figure('glow');figure('ring')
steps(['В 08e Ring удалён. Glow Intensity уменьшен до 50; Circular Color RGBY с Mix 100 реализован круговой Color Ramp. Добавлен Ray Size 300, Num 200, Sharp 10.',
'В 08f Glow удалён. Остаются Ray и Auto Secondary Blue Circle: Min 1, Max 15, Axis 10°, Intensity 100, Qty 50. Окружности имеют радиусы 0,001–0,015 высоты и размещаются вдоль оси от светила через центр кадра с небольшим выбранным наклоном. Все 50 масок реально существуют; часть бликов перекрывается.',
'Один Streaks в фактическом Blender 5.2 ограничен 16 направлениями. Для 200 использованы 20 групп по 10 с шагом угла 2π/200 и тонкая угловая маска cos(200a), возведённая после ограничения в степень Sharp. Группы имеют Strength 0,015, чтобы не перекрывать все детали ярким диском. Размер тонких лучей — Size/1000 высоты. Fade=1−0,007×Sharp и Iterations=round(Size/100) — дополнительные выбранные соответствия.'])
figure('rays');figure('ui_ray',14)
p('Числа Max служат управляющими параметрами учебного аналога; точное повторение Lens Effects Autodesk не заявляется. Для изменения Num выбирают значения, кратные 20, в диапазоне 20–320. Итоговая сцена сохранена как «Оптические_эффекты14_Blender.blend».')
h('Дополнительный пример Свечение по материалу',2,newpage=True)
p('Пример 08g выполняет свечение по идентификатору материала: у материала сферы Pass Index 14, включён Material Index, ID Mask 14 выделяет её изображение. Только выделенный сигнал проходит Fog Glow, Size 0,25, Strength 6, и складывается с оригиналом. Этот пример использует настоящую маску рендера и учитывает видимость материала.');figure('material',11)
p('Для повторения вручную назначить материалу Pass Index, включить проход Material Index на вкладке View Layer, соединить этот выход Render Layers с ID Mask и задать тот же индекс. Маской выделить исходное изображение, подать его в Fog Glow и сложить выход Glare с оригиналом. Менять нужно индекс материала и число в ID Mask согласованно.')

h('Задание 9 Размытие изображения',newpage=True)
steps(['Исходник сцен 09a–09d — объёмный свет Вестибюль12. В 09a Relative To Pixel преобразует вектор (0,01; 0,01) по отдельным размерам кадра: при 1000×750 это вход Size (10; 7,5) пикселя. Flat Blur соответствует равномерному фильтру. Blend 70% смешивает оригинал и эффект с коэффициентом 0,7; Brighten 30% выбран как умножение обработанного RGB на 1,3.',
'09b: Directional Blur с центром (0,5; 0,5), Scale 1,1, Amount 0, Samples 5 (32 отсчёта) создаёт радиальный след. Это выбранный аналог Pixel Radius 10%, Trail 100%; исходные подписи сохранены справочными свойствами, а реальная настройка находится в узле «Радиальный след 10%».',
'09c: Whole Image заменён маской Luminance. RGB To BW и пороги 0,08–0,7 выбирают яркие места, Gaussian Blur маски 5% задаёт Feather. Brighten 100% соответствует выбранному множителю 2; Blend 70% ограничивает вес яркостной маски.'])
figure('blur');figure('mask')
p('В 09d добавлен Checker Scale 8 по координатам изображения. Его значения перенормированы в Min 10% и Max 100%, смягчены Gaussian Blur 5% и объединены с предыдущим весом через Maximum. Map Blend 100% означает полный вес этой маски; осветление 100% использует тот же обработанный RGB ×2. Квадраты на рис. 19 показывают область действия эффекта, а не отдельную текстуру, нарисованную поверх результата.')
p('Фактические Min/Max редактируются в Map Range «Min 10% Max 100%», размер Checker — в Scale, Feather — в соответствующем Relative To Pixel. Справочные копии этих чисел в Custom Properties не подключены к драйверам и не служат регуляторами. Blend и Luminance Brighten подключены. Конечный файл — «Blur14_Blender.blend».');figure('ui_blur',14)

h('Индивидуальное задание Собственная сцена',newpage=True)
steps(['Отдельного варианта ранее не выдавали; общий пункт методички выполнен на собственной тыкве-светильнике лабораторной 11. Её оболочка и сохранённые модификаторы перенесены в сцену 10. Исходный файл не изменялся.',
'Добавлены три новых Point: тёплый внутри 25 Вт, синий контровой 120 Вт и мягкое заполнение 60 Вт. Их радиусы 0,06/0,5/1 м. Земля тёмная, шероховатость 0,7. Видимый фон — собственный трёхцветный градиент.',
'Камера 55 мм с глубиной резкости f/3,2 направлена на модель. Fog Glow композитора со Size 0,2 и Strength 0,25 мягко усиливает светящуюся сердцевину. Итог сохранён в «Собственная_сцена_ИДЗ14.blend». Фамилия и группа в названии не выдумывались.'])
figure('own',12.7)

h('Вопросы для подготовки к защите',newpage=True)
p('В методичке нет отдельного перечня контрольных вопросов. Ниже добавлены четырнадцать вопросов по выполненным заданиям; они не выдаются за официальный список преподавателя.')
for i,(q,m,b) in enumerate(QUESTIONS,1):
    h(str(i)+' '+q,2);p('**3ds Max:** '+m).paragraph_format.keep_with_next=True;p('**Blender:** '+b)
h('Вывод')
p('Выполнены девять заданий с четырьмя видами фона, относительным псевдоцветом, туманом по глубине, физическим слоем, локальным объёмным светом, оптическими масками и размытием. Для индивидуального задания подготовлена собственная сцена с новым светом, фоном и свечением. Сохранены 25 опытов, восемь отдельных конечных сцен и настоящий анимационный MP4.')
p('Результаты показывают принципы эффектов, но не подменяют исторические алгоритмы Autodesk. Особенно существенны относительные шкалы псевдоцвета, выбранные коэффициенты плотности и художественные соответствия оптических параметров. Все такие замены описаны рядом с заданиями.')
h('Проверка результата')
p('После открытия без встроенного Python пройдены '+str(len(QA['checks']))+' проверок Blender: сцены, камеры, исходные меши и матрицы, двенадцать деревьев, свет, драйверы, узлы, ресурсы, скрытые этапы и восемь отдельных файлов. Рассчитаны и просмотрены все 25 конечных изображений. Для видео проверены размеры, контейнер, 101 кадр и семь декодированных кадров; отдельно рассчитаны семь кадров анимационного фона в сохранённой сцене.')
p('В настоящем интерфейсе переключены сцены и панели, просмотрен Cycles Rendered для объёмного света, получены пять подлинных снимков параметров Fog, слоя, объёмной среды, Ray и Blur. Полное ручное повторение всех действий методички не выполнялось. Редактирование строилось через Python API. Отчёт проверен постраничным рендером; жёлтых полей для снимков нет. Пользователю остаётся оформить титульный лист.')
h('Использованные материалы')
for text in [
'1. Предоставленный файл «14.docx», внутренний номер 19. Исходные модели: Вестибюль06 лабораторной 13 и собственная тыква лабораторной 11.',
'2. Autodesk Help, Pseudo Color Exposure Control. https://help.autodesk.com/cloudhelp/2024/ENU/3DSMax-Rendering/files/GUID-7FDACE20-5B5D-4DEF-ABDC-84B2732B0DF6.htm — смысл Illuminance, Luminance и шкал.',
'3. Autodesk Help, Fog. https://help.autodesk.com/cloudhelp/2022/ENU/3DSMax-Simulation-Effects/files/GUID-3E2DD837-66B9-4BA5-BEDB-CF72CBF185EB.htm — Near/Far как плотность, высоты слоя и Horizon Noise.',
'4. Blender Manual, Render Passes и Image Settings. https://docs.blender.org/manual/en/latest/render/layers/passes.html ; https://docs.blender.org/manual/en/latest/editors/image/image_settings.html — проходы, Movie, Cyclic и Auto Refresh. Поведение сверено в Blender 5.2.1.',
'5. Blender Manual, Blur и Directional Blur. https://docs.blender.org/manual/en/latest/compositing/types/filter/blur/blur.html ; https://docs.blender.org/manual/it/5.2/compositing/types/filter/blur/directional_blur.html — фильтры и масштабное размытие.',
'6. Blender 5.2 release, node_composite_glare.cc. https://github.com/blender/blender/blob/blender-v5.2-release/source/blender/nodes/composite/nodes/node_composite_glare.cc — ограничение числа Streaks. Дата обращения к электронным источникам: 30.11.2026.'
]:p(text,False,size=12).alignment=WD_ALIGN_PARAGRAPH.LEFT
assert used==REGISTRY,(used,REGISTRY)
used_rids={e.get(qn('r:embed')) for e in doc._element.iter(qn('a:blip'))}
for rid,rel in list(doc.part.rels.items()):
    if rel.reltype.endswith('/image') and rid not in used_rids:doc.part.drop_rel(rid)
doc.core_properties.author='';doc.core_properties.last_modified_by='';doc.save(OUT/'Отчет_Лаба14.docx')
manifest={'figures':[{'number':NUM[k],'key':k,'caption':CAPTIONS[k],'placeholder':False,'native_ui':k in UI} for k in REGISTRY],'tasks':9,'scenes':25,'placeholders':0,'native_ui':5,'questions':len(QUESTIONS)}
(WORK/'report-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');print('REPORT14_OK',len(REGISTRY))

