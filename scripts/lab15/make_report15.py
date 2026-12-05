"""Отчёт лабораторной 15 по стилю сохранённого отчёта лабораторной 4."""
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
OUT=ROOT/'output/lab15';OUT.mkdir(parents=True,exist_ok=True)
FIG=ROOT/'work/lab15/figures'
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
doc.core_properties.title='Лабораторная работа 15 Материалы и дневной свет'
doc.core_properties.subject='Выполнение методички 3ds Max в Blender 5.2.1'

def runs(p,text,size=14,bold=False):
    if not any(x in text for x in ['docs.blender.org/','gml.noaa.gov/','github.com/','autodesk.com/']):
        saved=[]
        def protect(m):
            saved.append(m.group());return chr(1)+str(len(saved)-1)+chr(2)
        text=re.sub(r'(?:Вестибюль|Лаба|Sphere|Cylinder|Omni|Spot|Box|F|Num|Line|Plane)\d+',protect,text)
        text=re.sub(r'([A-Za-zА-Яа-яЁё])(?=\d)',r'\1 ',text)
        text=re.sub(r'(?<=\d)(?=м\b|Вт\b|сэмплов|samples|ступень|ступени|года|году|час)', ' ',text)
        text=re.sub(chr(1)+r'(\d+)'+chr(2),lambda m:saved[int(m[1])],text)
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

from lab15_content import CAPTIONS,UI,QUESTIONS
WORK=ROOT/'work/lab15';QA=json.loads((WORK/'model-qa.json').read_text(encoding='utf-8'));assert QA['passed'];REGISTRY=list(CAPTIONS);NUM={k:i+1 for i,k in enumerate(REGISTRY)};used=[]
def figure(key,width=15.4):
 path=FIG/(key+'.jpg');assert path.exists(),path
 pp=doc.add_paragraph();pp.alignment=WD_ALIGN_PARAGRAPH.CENTER;pp.paragraph_format.keep_with_next=True;pp.paragraph_format.line_spacing=1;pp.paragraph_format.space_before=pp.paragraph_format.space_after=Pt(0);pp.paragraph_format.first_line_indent=Cm(0)
 pic=pp.add_run().add_picture(str(path),width=Cm(width));pic._inline.docPr.set('descr',CAPTIONS[key]);cp=p('Рис. '+str(NUM[key])+' — '+CAPTIONS[key],False);cp.alignment=WD_ALIGN_PARAGRAPH.CENTER;used.append(key)

pp=p('[Титульный лист — оформить самостоятельно]',False);pp.alignment=WD_ALIGN_PARAGRAPH.CENTER;shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E7E6E6');pp._p.get_or_add_pPr().append(shade)
h('Лабораторная работа №15')
h('Материалы и дневной свет. Аналоги Mental Ray в Blender',2)
p('Цель работы — изучить прозрачное и глазурованное покрытие, отражение и преломление, контактное затемнение и непрямое освещение; настроить Солнце, небо, экспозицию и насыщенность дневной сцены.')
p('Источник — файл15.docx с внутренним номером20 и названием «Визуализатор Mental Ray». Результат пронумерован15 по имени присланной методички. Выполнены три задания в Blender5.2.1 LTS. Исходные Вестибюль08 и Вестибюль09 получены из лабораторной14 на основе пользовательской модели ЛР7. Исходные файлы не изменены.')
p('Исторический Mental Ray и пресеты Autodesk здесь не запускались. Использованы проверенные аналоги Cycles, указанные в таблице1. Полный ручной проход не заявляется: сцены собраны Python API, сохранены, повторно открыты без встроенного кода и проверены рендерами. Подлинные снимки показывают фактические узлы и настройки Blender.')
h('Краткие теоретические сведения')
p('Движок визуализации рассчитывает изображение по геометрии, материалам и свету. Mental Ray в старой версии Max выбирали через Render Setup → Common → Assign Renderer. При этом становились доступны Arch&Design, Final Gather и каустики. VUE File Renderer экспортировал описание сцены, а не заменял расчёт света. Переключение Custom UI Defaults и перезапуск Max из методички в Blender не требуются.')
p('Материал определяет, какая часть света отражается, проходит через поверхность или рассеивается. Стекло с IOR1,5 имеет отражения Френеля: на скользящих углах они сильнее. Thin Wall соответствует тонкому листу нулевой оптической толщины. Оболочка с реальной толщиной и выключенным Thin Wall даёт объёмное преломление.')
p('Ambient Occlusion измеряет локальную закрытость поверхности окружением и подчёркивает контакт. Это не замена непрямому свету. Cycles рассчитывает переотражения методом трассировки путей; Diffuse Bounces ограничивает диффузные участки пути. Исторический Final Gather использует другой алгоритм, поэтому совпадение числа отражений не означает совпадение движков.')
p('Daylight сочетает направленное Солнце и рассеянное небо. Направление зависит от широты, долготы, даты, времени и часового пояса. Экспозиция изменяет яркость в ступенях: уменьшение EV на1 удваивает экспозицию. Насыщенность усиливает цветовые различия, но не добавляет света.')
p('Таблица1 — Соответствие инструментов 3ds Max и Blender',False,True)
table([('3ds Max','Blender и принятое соответствие'),('mental ray Renderer / Max.mentalray','Cycles CPU; настройки интерфейса и безопасность не менялись'),('mr Area Omni01 / Ray Traced Shadows','Новый сферический Point80Вт, радиус0,07м, тени On, прежняя позиция'),('Arch&Design Glass (Solid Geometry)','Principled: Transmission1, IOR1,5, Roughness0,035; выбранный аналог пресета'),('Thinwalled / Refract and Caustics','Настоящий Thin Wall; отражающие/преломляющие каустики Cycles разрешены'),('Diffuse0,7/0,95/0,95','Dome Glass, нормированный sRGB с переводом в линейный RGB'),('Glazed Ceramic Tiles0,95/0,95/0,75','Glazed Tiles: Roughness0,18, Coat0,35, Coat Roughness0,08'),('Ambient Occlusion ON','AO node, Distance0,12м,16samples, Color→Base Color'),('Final Gather / Diffuse Bounces0→3','Трассировка путей Cycles; cycles.diffuse_bounces0→3, max_bounces12'),('Отражение градиента окружения','Отдельный направленный градиент World для глянцевых лучей'),('Daylight mrSun+mrSky / ClearSky','Sun3Вт/м², угловой размер0,53° + Sky Hosek–Wilkie, Turbidity2,2, Strength0,3'),('Minsk / June /15h / DST','53,9°N,27,5667°E;21.06.2010 15:00, стандартUTC+2 и DST+1'),('Compass / Orbital Scale5м','Контроллер в начале координат; +Y север, +X восток; Sun на расстоянии5м'),('Photographic Exposure EV15→подбор','Относительный регулятор: Blender Exposure=15−EV; выбран EV14'),('Color Saturation1→2','Hue/Saturation композитора, Saturation1→2; шкала Max точно не воспроизводится')],(6.5,10))
h('Как открыть файл')
p('В «Лаба15_Blender.blend» сохранено16 сцен с кодами00–15. Выбор сцены находится в верхней строке; Num0 показывает камеру, F12 рассчитывает кадр. Отдельные конечные файлы «Вестибюль13_Blender.blend» и «Вестибюль14_Blender.blend» содержат по одной сцене. Коллекции «Этапы Код (скрыто)» исключены из слоя и рендера; там находятся исходные состояния. Для их просмотра нужно временно выключить итоговые коллекции и включить нужные этапы.')
figure('renderer',8.5)
p('На рис.1 показан выбранный Cycles CPU. В готовом файле40сэмплов и шумоподавление, предпросмотр16сэмплов. Solid показывает геометрию, а стекло, небо и обработка видны в рендере. Для кадров дневной сцены композитор должен оставаться включённым.')

h('Задание1 Стеклянный купол и новый источник',newpage=True)
steps(['Открыт Вестибюль08 из ЛР14. Контроль00 сохраняет прежний Omni и материалы. В сцене01 создан новый Point «mr Area Omni01 — сферический аналог» в позиции(0;−1,3;1,25)м. Старый Omni и его дочерний помощник удалены из итоговых коллекций. Исходное состояние осталось в скрытых этапах.',
'Новому источнику заданы80Вт, радиус0,07м и тени On. Это всенаправленный источник с конечным размером; плоская Area имела бы иную направленность. Трассировка теней выполняется Cycles. Остальные три логических источника со своими помощниками сохранены. Сравнение на рис.2 выполнено без смены материалов.',
'Материал купола заменён на Dome Glass — выбранный аналог Arch&Design Glass. Нормированный sRGB0,7/0,95/0,95 преобразован в линейные значения примерно0,448/0,890/0,890. В Principled заданы IOR1,5, Transmission Weight1, Roughness0,035 и Alpha1.'])
figure('omni');figure('glass')
steps(['В сцене02 включён настоящий вход Thin Wall. Прозрачность создаётся пропусканием света, а не уменьшением Alpha. Подлинный узел конечной сцены05 показан на рис.4; в ней уже добавлен AO из задания2.',
'В Render Properties → Light Paths разрешены Reflective и Refractive Caustics. Это разрешение расчёта, а не гарантия светового узора. У режима Thin Wall нет объёма для выраженной фокусировки. Поддержка точных старых режимов Refract light и caustic effects не заявляется.'])
figure('ui_glass',9.5)
p('Для проверки различий созданы сцены03 и15: Thin Wall выключен, добавлен редактируемый Solidify толщиной0,015м внутрь купола. Исходная сетка и матрица не менялись. Сцены14/15 дают одинаковый крупный ракурс двух режимов. Преломление меняет видимый рисунок под оболочкой; итог задания сохраняет требуемый Thin Wall, без добавленной толщины.')
figure('thickness')
p('Повторение вручную: выбрать Sphere01 → Shader Editor → Dome Glass → раскрыть Transmission и установить Weight1; включить Thin Wall. Чтобы показать толщину, переключить сцену15 и открыть модификатор Solidify. После изменений вернуть исходные значения либо закрыть файл без сохранения.')

h('Задание2 Керамика, AO и непрямое освещение',newpage=True)
steps(['В Dome Glass включено локальное AO. Узел Ambient Occlusion имеет Distance0,12м,16samples, Inside OFF, Only Local OFF. Его Color подключён в Base Color Principled. AO действует на цвет покрытия; он может усилить уже рассчитанное физическое контактное затемнение.',
'Для Cylinder01 создан материал Glazed Tiles — выбранный аналог Glazed Ceramic Tiles. Цвет sRGB0,95/0,95/0,75, линейный примерно0,890/0,890/0,523. Roughness0,18, IOR1,5, Coat Weight0,35, Coat Roughness0,08. Процедурные швы плитки не добавлены: методичка требует назначения пресета глазурованной керамики, а не раскладки плиток.',
'В исходной ЛР14 градиент находился только в ветви Is Camera Ray и не отражался на поверхностях. В этой работе для Is Glossy Ray добавлен отдельный градиент по направлению луча: Texture Coordinate Normal → Separate XYZ Z → Map Range−1…1 → Color Ramp. Цвета255/229/151,209/73/48,65/13/48; средняя точка0,75, Strength0,6. Камерная и освещающая ветви сохранены.'])
figure('ceramic')
p('Рис.7 сравнивает AO OFF/ON в одном крупном ракурсе. Меняется локальная тёмная область под куполом и около примыканий; отражения окружения остаются. На рис.8 показан настоящий материал Glazed Tiles с подключённым AO.')
figure('ao');figure('ui_ao',15)
steps(['Непрямое освещение включено средствами Cycles: Max Bounces12, Diffuse Bounces3, Glossy4, Transmission8. Отдельного переключателя Enable Final Gather здесь нет: используется другой метод расчёта. В сцене06 Diffuse Bounces0, в конечной05 —3, прочие настройки совпадают.',
'В конечной05 совмещены стеклянный купол, керамика, AO и отражаемый градиент. Результат сохранён отдельно как Вестибюль13_Blender.blend. На рис.9 видно влияние диффузных переотражений; рис.10 показывает общий итог.'])
p('Для защиты: выбрать сцену12, Cylinder01 → Shader Editor → Glazed Tiles. Отключить связь AO Color→Base Color и задать исходный цвет; F12 покажет ослабление контакта. Вернуть связь через Ctrl+Z. Для GI сравнить06/05 либо Render Properties → Light Paths → Diffuse0/3. Возврат — Diffuse3.')
figure('indirect');figure('final13',14.5)

h('Задание3 Система дневного света',newpage=True)
steps(['Независимо от задания2 открыт Вестибюль09 из ЛР14. Его исходные материалы сохранены. Из итоговых коллекций удалены все восемь Light: четыре основных логических источника и четыре дочерних помощника. Их прежние состояния остаются только в исключённых этапах. Растровый фон заменён аналитическим небом.',
'В начале координат создан Empty «Daylight — управление» как компас. Север соответствует+Y, восток+X. Координаты Минска53,9°N,27,5667°E. По условию Month6, Hours15, DST ON. День и год методичка не определяет: выбран21июня2010года, когда Минск использовал UTC+2 с летней прибавкой1час. Это исторический учебный пример, не утверждение о современном сезонном переводе часов.',
'Приближённые уравнения NOAA задают положение Солнца без атмосферной рефракции. Получены высота53,341° и азимут224,669° по часовой стрелке от севера. Простые драйверы связывают часы, месяц, день, координаты и часовой пояс с Sun и Sky. Они работают без включения Auto Run Python.',
'Sun имеет энергию3Вт/м² и угловой размер0,53°. Sky Texture использует аналитическую модель Hosek–Wilkie, Turbidity2,2, Ground Albedo0,3; Background Strength0,3. В этой модели диск неба не дублирует прямой источник Sun. Это выбранный аналог mrSun/mrSky ClearSky, без точного переноса пресета Autodesk.',
'Orbital Scale5м задаёт расстояние Sun от контроллера. Позиция в15:00 примерно(−2,099;−2,123;4,011)м. Изменение радиуса орбиты не меняет параллельность лучей и мощность Sun.'])
p('Сначала сохранена сцена07: EV15, Saturation1, Diffuse Bounces0. Для экспозиции введена относительная шкала Blender Exposure=15−EV. В сцене08 выбран EV14, то есть Exposure+1ступень. Кадр стал светлее без изменения мощности источников. Это не калибровка фотографического EV по абсолютной яркости.')
figure('exposure')
p('Параметры находятся на Empty → Object Properties → Custom Properties. Поля «Место», «Год справочно», «Дата пояснение», «Экспозиция пояснение» и «Алгоритм» только документируют пример; числовые регуляторы подключены к драйверам. Расчёт предназначен для невисокосного учебного2010года. В панели День выбран безопасный диапазон1–28; значение21 удовлетворяет условию.')
figure('ui_day',12)
steps(['В композиторе Saturation изменена с1 до2. Сравнение08/09 рассчитано при одинаковом EV14 и Diffuse Bounces0. Цвета стали заметно интенсивнее. Это числовой аналог управления насыщенностью, а не точная реализация Color Correction Mental Ray.',
'После этого Diffuse Bounces изменены с0 до3. Сравнение09/10 сохраняет один ракурс, насыщенность2 и экспозициюEV14. Под куполом и в тенях появляется отражённый диффузный свет. Цепочка07→08→09→10 разделяет влияние трёх параметров.',
'Сцена11 создана для проверки времени:09:00 вместо15:00 при остальных одинаковых параметрах. Меняются направление освещения и тени. Конечный файл Вестибюль14_Blender.blend содержит только сцену10,15:00.'])
p('Повторение вживую: открыть сцену10, выбрать Daylight → Custom Properties. Изменить «Часы»15→9, выполнить F12 и сравнить тени; вернуть15. Для экспозиции изменить EV14→15 и вернуть14. Для цвета поставить «Насыщенность»1→2. Эти изменения пересчитаны программно после повторного открытия; полный ручной проход всех комбинаций не выполнялся.')
figure('saturation');figure('bounces');figure('hours');figure('final14',14.5)

h('Вопросы для подготовки',newpage=True)
p('В методичке нет отдельного ИДЗ и списка контрольных вопросов. Ниже приведены собственные вопросы для подготовки по выполненным трём заданиям.')
for i,(q,maxans,blans) in enumerate(QUESTIONS,1):
 h(str(i)+'. '+q,2);p('3ds Max: '+maxans);p('Blender: '+blans)
h('Вывод')
p('Получены Вестибюль13 с тонким бирюзовым стеклом, глазурованной керамикой и AO и Вестибюль14 с дневным светом Минска. Отдельные сравнения показывают влияние толщины, AO, непрямого света, экспозиции, насыщенности и времени суток. Исходная геометрия сохранена; материалы, свет, модификатор толщины и драйверы редактируются. Отличия Cycles от Mental Ray и выбранные числовые аналоги приведены явно.')
h('Проверка результата')
p('После повторного открытия основного и двух отдельных файлов без встроенного кода пройдены '+str(QA['total'])+' проверки: геометрия и матрицы14 исходных объектов,12 GN-деревьев, камеры, скрытые этапы, удаление прежнего света, материалы и простые драйверы. Проверены изменения часов15→9, месяца6→3 и орбиты5→10м с возвратом. Итоговые изображения просмотрены, объём ручной проверки ограничен фактически открытыми панелями Blender. Постраничная проверка отчёта выполняется перед выпуском комплекта.')
h('Использованные источники')
for x in ['Методичка15.docx, внутренний номер20, четыре страницы; три задания.','Blender Manual5.2, Principled BSDF: docs.blender.org/manual/en/5.2/render/shader_nodes/shader/principled.html','Blender Manual5.2, Sky Texture и Light Paths: docs.blender.org/manual/en/5.2/render/shader_nodes/textures/sky.html; render/cycles/render_settings/light_paths.html','NOAA General Solar Position Calculations: gml.noaa.gov/grad/solcalc/solareqns.PDF','IANA tz database, Europe/Minsk: github.com/eggert/tz/blob/main/europe','Autodesk3dsMax2015 Help, Arch&Design: help.autodesk.com/cloudhelp/2015/ENU/3DSMax/files/GUID-6F13FC90-80A4-4092-BB5F-662546685C2B.htm']:p(x,False,size=12)
assert used==REGISTRY,(used,REGISTRY)
used_rids={e.get(qn('r:embed')) for e in doc._element.iter(qn('a:blip'))}
for rid,rel in list(doc.part.rels.items()):
 if rel.reltype.endswith('/image') and rid not in used_rids:doc.part.drop_rel(rid)
doc.core_properties.title='Лабораторная работа15 Материалы и дневной свет';doc.core_properties.author='';doc.core_properties.last_modified_by='';doc.save(OUT/'Отчет_Лаба15.docx')
(WORK/'report-manifest.json').write_text(json.dumps({'figures':[{'number':NUM[k],'key':k,'caption':CAPTIONS[k],'native_ui':k in UI} for k in REGISTRY],'tasks':3,'scenes':16,'native_ui':4,'placeholders':0,'questions':len(QUESTIONS)},ensure_ascii=False,indent=2),encoding='utf-8');print('REPORT15_OK',len(REGISTRY))

