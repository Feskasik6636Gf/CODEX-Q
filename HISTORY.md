# История и команды

## Инициализация

При первой настройке удалённый репозиторий был пуст. Пользователь сообщил о создании README.md. В /workspace/CODEX-Q выполнены проверки и синхронизация.

```sh
git status --short --branch --untracked-files=all
git branch -a -vv
ls -la
rg --files --hidden -g AGENTS.md -g '!**/.git/**' /workspace
git ls-remote --symref origin HEAD refs/heads/main
git fetch --no-tags origin main
git switch --track origin/main
git config --get-all remote.origin.fetch
git show-ref
git ls-tree -r --name-only origin/main
git show origin/main:README.md
git symbolic-ref HEAD
git config --get remote.origin.mirror
git rev-parse FETCH_HEAD
git config --local --add remote.origin.fetch '+refs/heads/main:refs/remotes/origin/main'
git switch --track origin/main
git status --branch --short
git rev-parse HEAD
git push --dry-run --porcelain origin HEAD:refs/heads/main
git --version
blender --version
ffmpeg -version
ffprobe -version
python3 --version
```

Первый переход потребовал уточнения refspec, см. ERRORS.md. Повторный переход успешен. Локальный HEAD совпал с удалённым main (`af15086`). Пробная отправка завершилась с кодом 0. Десять документов созданы вместе для первой проверки записи.

## Порядок публикации контрольной точки

Добавить только файлы этапа через `git add`, выполнить `git diff --cached --check` и `git commit`. Выполнить `git push origin HEAD:refs/heads/main`. Сверить `git rev-parse HEAD` с `git ls-remote origin refs/heads/main`, прочитать дерево опубликованной ветки через Git и проверить файлы. Проверить `git status --short --branch`.

## Проверка публикации и доступа к ролику

Первая точка отправлена в main. Локальный и удалённый SHA совпали (`cc1afb9ecabea70e3f05f412b1a499da4464f326`). После fetch дерево содержало README.md и все десять документов, сравнение дало код 0. Рабочее дерево чистое.

```sh
git add -- AGENTS.md CONTEXT.md REQUIREMENTS.md HANDOFF.md TASKS.md DECISIONS.md HISTORY.md ERRORS.md ENVIRONMENT.md PROGRESS.md
git diff --cached --check
git diff --cached --stat
git commit -m 'Сохранить протокол CODEX Q, полную задачу и начальное состояние проекта'
git push origin HEAD:refs/heads/main
git rev-parse HEAD
git ls-remote origin refs/heads/main
git status --short --branch
git fetch --no-tags origin main
git ls-tree -r --name-only FETCH_HEAD
git diff --exit-code FETCH_HEAD -- AGENTS.md CONTEXT.md REQUIREMENTS.md HANDOFF.md TASKS.md DECISIONS.md HISTORY.md ERRORS.md ENVIRONMENT.md PROGRESS.md
curl --silent --show-error --location --max-time 35 --range 0-4095 --max-filesize 1048576 --output /dev/null --write-out 'HTTP %{http_code} type=%{content_type} bytes=%{size_download}\n' 'https://drive.google.com/file/d/1wudElbpav4QXbQgKXQSIYbdUpWvEm6ct/view?usp=drivesdk'
curl --silent --show-error --location --max-time 35 --range 0-4095 --max-filesize 1048576 --output /dev/null --write-out 'HTTP %{http_code} type=%{content_type} bytes=%{size_download}\n' 'https://drive.usercontent.google.com/download?id=1wudElbpav4QXbQgKXQSIYbdUpWvEm6ct&export=download'
```

Проверка страницы повторена вне локальной песочницы. Все три запроса остановлены прокси до передачи данных. Через read_environment_config_draft, update_environment_config_draft и повторное чтение подтверждено сохранение двух доменов в черновике. Проверка environment_status показала прежнюю действующую политику. Доступ к видео ожидает действия пользователя. Для публикации точки остановки повторяется тот же порядок Git с восемью обновлёнными файлами состояния.

## Подтвердить загрузку исходного видео и сохранить способ проверки

Ролик «Красный .mp4» загружен с Google Drive. H.264, 1920×1080, 30 кадров/с, 16 132 кадра, 537,797 с, аудио AAC. Контрольная сумма и повторная загрузка в ENVIRONMENT.md.

```sh
curl -fLsS --retry 2 --max-time 300 --output /workspace/scratch/reference.mp4 --write-out 'HTTP %{http_code} type=%{content_type} bytes=%{size_download}\n' 'https://drive.usercontent.google.com/download?id=1wudElbpav4QXbQgKXQSIYbdUpWvEm6ct&export=download&confirm=t'
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames:format=duration,size -of json /workspace/scratch/reference.mp4
sha256sum /workspace/scratch/reference.mp4
blender -b --factory-startup --python-expr 'import bpy;print(bpy.app.version_string,bpy.app.build_options.cycles)'
```

Для публикации выполнена последовательность Git из раздела «Порядок публикации контрольной точки».

## Сохранить обзор видео, планы и раскадровки движений

Просмотрены четыре обзорных листа (135 кадров через 4 с), 21 отдельный план и шесть серий движений в reference/. Главный герой в красной шапке и худи. Файлы t — секунды, f — номера с нуля при 30 fps. Серии seq идут с шагом 0,2 с, reaction — 2 кадра.

```sh
ffmpeg -hide_banner -loglevel error -i /workspace/scratch/reference.mp4 -vf "select='not(mod(n,120))',scale=304:171,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='%{pts\\:hms}':fontsize=13:fontcolor=white:box=1:boxcolor=black@0.65:x=3:y=3,tile=5x7" -fps_mode vfr -q:v 3 reference/overview-%02d.jpg
python3 - <<'PY'
from pathlib import Path
import subprocess

source = '/workspace/scratch/reference.mp4'
out = Path('reference')
def extract(seconds, name, filters):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads','3', '-ss',str(seconds), '-i',source,
                    '-vf', filters, '-frames:v','1','-q:v','2', str(out / (name+'.jpg'))], check=True)

for t in [8,48,64,68,72,80,140,156,200,212,216,312,388,408,448,527]:
    extract(t, f't{t:03}', 'scale=960:540')
for t in [45, 78, 234, 447, 525]:
    extract(t, f'seq{t:03}', "select='not(mod(n,6))',scale=320:180,tile=4x4")
for t in [45.0,45.6,46.2,235.8,449.8]:
    extract(t, f'f{round(t*30):05}', 'scale=960:540')
extract(47.25, 'reaction', "select='not(mod(n,2))',crop=800:528:650:402,scale=340:-2,tile=4x3")
PY
```

Для публикации выполнена последовательность Git из раздела «Порядок публикации контрольной точки».

## Разобрать пропорции, движение, свет и мимику по видео

Завершён анализ главного героя. В analysis.md проверены 32 локальные ссылки, измерены пропорции в четырёх позах и цвета, отмечены предположения. Авторский замысел — Искра, медные волосы, наушники, бирюзовая куртка со стойкой.

```sh
python3 - <<'PY'
from PIL import Image
import numpy as np
for name, points in {'t064':[(425,465),(470,132),(472,183),(470,261),(446,211),(452,371),(400,521),(550,142)],'t312':[(316,347),(365,298),(286,292),(445,325),(315,204),(251,425),(162,290),(290,248)],'t156':[(377,270),(386,391),(417,426)],'t212':[(488,383),(551,318),(452,339)]}.items():
    data=np.array(Image.open("reference/"+name+".jpg"))
    for x,y in points:
        print(name,x,y,"#%02X%02X%02X"%tuple(np.median(data[y-2:y+3,x-2:x+3],axis=(0,1)).astype(int)))
PY
python3 - <<'PY'
from pathlib import Path
import re
links=re.findall(r'\]\(([^)]+)\)',Path('analysis.md').read_text())
assert all(Path(x).is_file() for x in links)
print(len(links),"links verified")
PY
```

Для публикации выполнена последовательность Git из раздела «Порядок публикации контрольной точки».

## Построить сетки Искры, материалы и первый рендер

В iskra.py и studio.py созданы процедурные сетки, шейдеры с Color Ramp и контровым светом, оболочки, формы лица и сцена Cycles. Проверен renders/study.png. Голова с чёлкой завышает долю головы, контур тонок. Скелет и анимация впереди.

```sh
blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py
```

Для публикации выполнена последовательность Git из раздела «Порядок публикации контрольной точки».

## Исправить масштаб головы и проверить силуэт в трёх проекциях

Голова с причёской уменьшена до 84,2% относительно подбородка. Усилена линия, проверены обратные нормали оболочки. Фронт, профиль и спина в renders/. Исправлены отстоящие от поверхности блик и язычок молнии.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py --python-expr "import bpy; o=bpy.data.objects['Face • concentric jaw loops'].evaluated_get(bpy.context.evaluated_depsgraph_get());print([(m,sum(p.center.dot(p.normal)>0 for p in o.data.polygons if p.material_index==m and abs(p.center.z-3.79)<.04),[(round(p.center.y,4),round(p.normal.y,4)) for p in o.data.polygons if p.material_index==m and p.center.y<-.556 and abs(p.center.x)<.02][:3]) for m in (0,1)])"
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py
```

Для публикации выполнена последовательность Git из раздела «Порядок публикации контрольной точки».

## Оснастить Искру скелетом, четырьмя цепями IK и мимикой

Iskra.blend содержит 52 кости, независимые контроллеры запястий и лодыжек, полюса сгиба, 28 костей пальцев и семь каналов мимики. Проверен рендер позы с поднятой рукой и согнутой кистью renders/rig-test.png. Отклонение концов четырёх цепей IK от целей в позе до 0,00012 единицы.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py
```

Для публикации выполнена последовательность Git из раздела «Порядок публикации контрольной точки».

## Анимировать шаг и приветствие, проверить опору на 150 кадрах

В Iskra.blend записана анимация на 150 кадров при 30 fps, проходка с противоходом рук, улыбкой, морганием и взмахом. В motion.py проверены все кадры. Максимальная погрешность IK 0,000136, смещение лодыжки за кадр опоры менее 0,000004, минимум высоты контрольной точки подошвы 0,00599. Просмотрены 16 поз в renders/poses.jpg.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py -- --test
ffmpeg -v error -y -pattern_type glob -i '/workspace/scratch/pose*.png' -vf 'scale=316:-2,tile=4x4' -frames:v 1 -q:v 2 renders/poses.jpg
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py
```

Для публикации выполнена последовательность Git из раздела «Порядок публикации контрольной точки».

## Сохранить первую секунду проходки и проверку сцены после открытия

Опубликованная ранее сцена повторно открыта в Blender. У 83 сеток модели проверены данные и сумма весов, доступны 52 кости, 4 IK, моргание на 21 и 128 и улыбка на 66. Сохранены исходные PNG 0001–0030 в walk/. Идёт рендер продолжения и галереи.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b Iskra.blend -t 4 -o //walk/#### -F PNG -s 1 -e 150 -a
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py -- --gallery
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b Iskra.blend -t 2 --python-exit-code 1 --python-expr '
import bpy
scene=bpy.context.scene
rig=next(obj for obj in scene.objects if obj.type=="ARMATURE")
meshes=[obj for obj in scene.objects if obj.type=="MESH" and obj.parent==rig]
print("Parts",len(meshes),"bones",len(rig.data.bones),"IK",sum(c.type=="IK" for b in rig.pose.bones for c in b.constraints))
assert len(rig.data.bones)==52
assert all(abs(sum(g.weight for g in v.groups)-1)<0.0001 for obj in meshes for v in obj.data.vertices)
print("Invalid mesh data", [obj.name for obj in meshes if obj.data.validate(verbose=False)])
print("Face keys",[(o.name,len(o.data.shape_keys.key_blocks)) for o in meshes if o.data.shape_keys])
for f,key in [(21,"Blink"),(66,"Happy"),(128,"Blink")]:
    scene.frame_set(f)
    value=bpy.data.objects["Eye.L"].data.shape_keys.key_blocks[key].value
    print(f,key,value)
    assert value>.99
assert scene.frame_end-scene.frame_start+1==150 and scene.render.fps==30
'
```

Для публикации выполнена последовательность Git из раздела «Порядок публикации контрольной точки».

## Сохранить галерею ракурсов, кистей, мимики и начало взмаха

В renders/ сохранены четыре ракурса, нейтральное лицо, пять эмоций, раскрытая и сжатая кисть. В walk/ сохранены кадры 1–60. На увеличении манжеты видна неровная золотая полоса. В общем плане поза и силуэт читаются.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py -- --gallery
```

Для публикации выполнена последовательность Git из раздела «Порядок публикации контрольной точки».

## Исправить отделку манжет, сохранить пробы кисти и кадры взмаха

Кант вынесен над тканью, добавлено опорное кольцо у основания пальцев. Крупные планы проверены после исправления. В walk/ есть кадры 1–120 первого прогона. Галерея и сцена обновляются, для финальной проходки выбрано 10 сэмплов на пиксель.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py -- --gallery
```

Для публикации выполнена последовательность Git из раздела «Порядок публикации контрольной точки».

## Обновить сцену и галерею, завершить контрольную последовательность

Обновлены Iskra.blend и финальные изображения галереи после коррекции манжет. Вновь проверены 83 сетки, нормировка весов, четыре IK и работа драйверов лица после открытия. Первый прогон walk/ содержит все 150 PNG до правки кистей.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b Iskra.blend -t 2 --python-exit-code 1 --python-expr '
import bpy
scene=bpy.context.scene
rig=next(obj for obj in scene.objects if obj.type=="ARMATURE")
meshes=[obj for obj in scene.objects if obj.type=="MESH" and obj.parent==rig]
print("Parts",len(meshes),"bones",len(rig.data.bones),"IK",sum(c.type=="IK" for b in rig.pose.bones for c in b.constraints))
assert len(rig.data.bones)==52
assert all(abs(sum(g.weight for g in v.groups)-1)<0.0001 for obj in meshes for v in obj.data.vertices)
print("Invalid mesh data", [obj.name for obj in meshes if obj.data.validate(verbose=False)])
print("Face keys",[(o.name,len(o.data.shape_keys.key_blocks)) for o in meshes if o.data.shape_keys])
for f,key in [(21,"Blink"),(66,"Happy"),(128,"Blink")]:
    scene.frame_set(f)
    value=bpy.data.objects["Eye.L"].data.shape_keys.key_blocks[key].value
    print(f,key,value)
    assert value>.99
assert scene.frame_end-scene.frame_start+1==150 and scene.render.fps==30
'
```

Для публикации выполнена последовательность Git из раздела «Порядок публикации контрольной точки».

## Собрать листы для просмотра и настроить открытие сцены на приветствии

Готовы renders/views.png и renders/expressions.png. В Layout активна камера, для быстрого просмотра включены плоские цвета. При повторном открытии проверены настройки, веса, драйверы и данные сеток. В walk/ кадры 1–40 обновлены для итогового видео, остальные пока от первого прогона.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b Iskra.blend -t 4 -o //walk/#### -F PNG -s 1 -e 150 -a
ffmpeg -v error -y -i renders/front.png -i renders/three-quarter.png -i renders/profile.png -i renders/back.png -filter_complex "[0:v][1:v][2:v][3:v]hstack=inputs=4,scale=1920:600:flags=lanczos" -frames:v 1 renders/views.png
ffmpeg -v error -y -i renders/face-Base.png -i renders/face-Happy.png -i renders/face-Angry.png -i renders/face-Surprise.png -i renders/face-Sad.png -i renders/face-Wink.png -filter_complex "[0:v][1:v][2:v]hstack=inputs=3[a];[3:v][4:v][5:v]hstack=inputs=3[b];[a][b]vstack,scale=1440:960:flags=lanczos" -frames:v 1 renders/expressions.png
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b Iskra.blend -t 2 --python-exit-code 1 --python-expr '
import bpy
scene=bpy.context.scene
rig=next(obj for obj in scene.objects if obj.type=="ARMATURE")
meshes=[obj for obj in scene.objects if obj.type=="MESH" and obj.parent==rig]
print("Parts",len(meshes),"bones",len(rig.data.bones),"IK",sum(c.type=="IK" for b in rig.pose.bones for c in b.constraints))
assert len(rig.data.bones)==52
assert all(abs(sum(g.weight for g in v.groups)-1)<0.0001 for obj in meshes for v in obj.data.vertices)
print("Invalid mesh data", [obj.name for obj in meshes if obj.data.validate(verbose=False)])
print("Face keys",[(o.name,len(o.data.shape_keys.key_blocks)) for o in meshes if o.data.shape_keys])
for f,key in [(21,"Blink"),(66,"Happy"),(128,"Blink")]:
    scene.frame_set(f)
    value=bpy.data.objects["Eye.L"].data.shape_keys.key_blocks[key].value
    print(f,key,value)
    assert value>.99
layout=next(a.spaces.active for a in bpy.data.screens["Layout"].areas if a.type=="VIEW_3D")
assert layout.region_3d.view_perspective=="CAMERA" and layout.shading.show_backface_culling
assert all(not o.hide_render for o in scene.objects)
print("Layout verified",layout.shading.light,layout.shading.color_type)
assert scene.frame_end-scene.frame_start+1==150 and scene.render.fps==30
'
```

Для публикации выполнена последовательность Git из раздела «Порядок публикации контрольной точки».

## Сопоставить модель с кадрами и проверить повторный рендер

В analysis.md добавлена сверка с референсом и крупные планы. Проверены 50 ссылок. После повторного открытия сцены первый отрендеренный кадр совпал попиксельно. В walk/ кадры 1–90 финальные, оставшиеся требуют окончания второго прогона.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b Iskra.blend -t 2 -o /workspace/scratch/reopen-#### -F PNG -f 1
python3 - <<'PY'
from PIL import Image, ImageChops
a=Image.open('walk/0001.png')
b=Image.open('/workspace/scratch/reopen-0001.png')
diff=ImageChops.difference(a,b)
print(diff.getbbox(),diff.getextrema())
PY
python3 - <<'PY'
from pathlib import Path
import re
links=re.findall(r'\]\(([^)]+)\)',Path('analysis.md').read_text())
assert all(Path(x).is_file() for x in links)
print(len(links),"links verified")
PY
```

Для публикации выполнена последовательность Git из раздела «Порядок публикации контрольной точки».

## Опубликовать видео Искры и завершить проверку перед показом

Этапы 1–4 завершены. Для показа пользователю готовы analysis.md, Iskra.blend, четыре вида в renders/views.png, базовое лицо и пять эмоций в renders/expressions.png, renders/hand-open.png и renders/hand-grip.png, видео renders/Iskra.mp4 и все 150 PNG в walk/. Видео H.264 800×960, 30 кадров/с, 5,000 с. Проверены декодирование, кадры ролика, SSIM 0,996545 относительно PNG после преобразования в YUV420p и 51 ссылка в разборе. Исходники — iskra.py, studio.py, rig.py, motion.py. Согласование персонажа ожидается.

```sh
python3 - <<'PY'
from pathlib import Path
from PIL import Image
from hashlib import sha256
expected=[Path(f'walk/{n:04d}.png') for n in range(1,151)]
assert sorted(Path('walk').glob('*.png'))==expected
seen=set()
for path in expected:
    with Image.open(path) as im:
        assert im.size==(800,960)
        seen.add(sha256(im.tobytes()).hexdigest())
assert len(seen)==150
print("150 unique frames, 800x960")
for path in Path('renders').glob("*.png"):
    with Image.open(path) as im:
        im.verify()
print("PNG gallery verified")
PY
ffmpeg -hide_banner -loglevel error -y -framerate 30 -start_number 1 -i walk/%04d.png -frames:v 150 -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -movflags +faststart renders/Iskra.mp4
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration:format=size -of json renders/Iskra.mp4
ffmpeg -hide_banner -loglevel info -i renders/Iskra.mp4 -framerate 30 -start_number 1 -i walk/%04d.png -filter_complex "[1:v]format=yuv420p[raw];[0:v][raw]ssim" -f null -
ffmpeg -v error -y -i renders/Iskra.mp4 -vf "select='not(mod(n,10))+eq(n,149)',scale=300:360,tile=4x4" -frames:v 1 -q:v 2 /workspace/scratch/film.jpg
python3 - <<'PY'
from pathlib import Path
import re
links=re.findall(r'\]\(([^)]+)\)',Path('analysis.md').read_text())
assert all(Path(x).is_file() for x in links)
print(len(links),"links verified")
PY
sha256sum Iskra.blend renders/Iskra.mp4
```

Для публикации выполнена последовательность Git из раздела «Порядок публикации контрольной точки».

## Зафиксировать замечание к пластике и план новой постановки

В первой версии один и тот же шаг длится 15 кадров, корпус наклоняется вбок всего на 1,7°, пальцы сгибаются одновременно. Согласование возобновлено.

```sh
git status -sb
git log -1 --oneline
git ls-remote origin refs/heads/main
git push --dry-run origin HEAD:refs/heads/main
cat motion.py rig.py
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Поставить шаги, прыжок и акценты рук на 150 кадрах

В motion.py заданы отдельные траектории таза, плеч, головы, стоп и ладоней. В rig.py добавлены две ключицы и независимое сгибание пальцев. Первая проверка выявила превышение длины левой ноги на кадрах 59 и 69. После уточнения дуги подъёма повторная проверка IK и опоры пропустила сцену в тестовый рендер.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py -- --test
git diff --check
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Проверить опору на 150 кадрах и сопоставить 30 пробных поз

Пробный рендер новой постановки завершён. Погрешность IK голени до 0,000164, предплечья до 0,000141. Смещение от точки контакта до 0,000119 единицы Blender. На листе поз читаются касание наушника, прыжок, смена опоры и V пальцами. На кадре 117 кулак частично перекрывает улыбку, на 74 совпадает с коленом. В итоговой сцене и видео пока первая постановка.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py -- --test
ffmpeg -v error -y -pattern_type glob -i '/workspace/scratch/iskra-poses/pose*.png' -vf 'scale=274:-2,tile=6x5' -frames:v 1 -q:v 2 renders/poses.jpg
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Развести жест с коленом и лицом и замерить углы в запястьях

Собрана новая сцена на 54 костях. Кисть в акценте шагом вынесена в сторону, в приземлении поднята к груди. IK и опоры прошли повторную проверку. Измерения по кадрам показали два резких перегиба запястий до 91,8° и поворот предплечья до 44° за кадр. Видео и папка walk ещё от первого показа.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b Iskra.blend -t 4 --python-exit-code 1 --python-expr "import bpy, math
scene = bpy.context.scene
rig = next(o for o in scene.objects if o.type=='ARMATURE')
bones = rig.pose.bones
metrics, last = {}, {}
def add(key,value):
    metrics.setdefault(key,[]).append((round(value,2),f))
def angle(a,b):
    return math.degrees(math.acos(min(1,max(-1,a.dot(b)))))
for f in range(1,151):
    scene.frame_set(f)
    for s in ['.R','.L']:
        for name in ('Upper arm','Forearm','Hand','Shin','Thigh'):
            key=name+s
            bone = bones[key]
            vec = bone.vector.normalized()
            quat = bone.matrix.to_quaternion()
            if key in last:
                u,q=last[key]
                add(key+' turn',angle(u,vec))
                add(key+' rot',2*math.degrees(math.acos(min(1.,abs(quat.dot(q))))))
            last[key] = vec, quat
        add('wrist'+s,angle(bones['Forearm'+s].vector.normalized(),bones['Hand'+s].vector.normalized()))
for key in sorted(metrics):
    print(key, sorted(metrics[key],reverse=True)[:5])
"
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Записать замечание о сходстве и сохранить исправленную постановку

Отзыв о сходстве меняет приоритет. Повторно сопоставлены 00:45, 01:04, 03:55,8, 05:12 и 07:28 с галереей. Острая чёлка, брови, массивные наушники и куртка дробят силуэт. Новая постановка и проверка углов сохранены, сборка ещё с прежней внешностью. MP4 и walk от первого показа.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b Iskra.blend -t 4 --python-exit-code 1 --python-expr "import bpy,math
from mathutils import Vector
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
for f in [1,30,40,50,51,52,55,103,115,117]:
    bpy.context.scene.frame_set(f)
    for s in ['.L','.R']:
        b=rig.pose.bones
        d=rig.data.bones['Hand'+s]
        p=b['Upper arm'+s].head
        elbow=b['Forearm'+s].head
        wrist=b['Hand'+s].head
        pole=b['Elbow pole'+s].head
        axis=(wrist-p).normalized()
        def radius(v):
            return (v-p-axis*axis.dot(v-p)).normalized()
        print(f,s,'bend',round(math.degrees(b['Hand'+s].vector.angle(b['Forearm'+s].vector))), 'rest vec',d.vector, 'actual',d.tail_local-d.head_local, 'plane',round(math.degrees(radius(elbow).angle(radius(pole))),3))"
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 --python-expr "import os,sys,bpy
sys.path.insert(0,os.getcwd())
bpy.ops.wm.read_factory_settings(use_empty=True)
from rig import bind
from motion import animate,validate
rig=bind({})
animate(rig)
validate(rig)"
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Перестроить голову Искры по повторной сверке с крупными планами

Изменены пропорции головы, добавлены вязаная шапка с загнутым верхом, бирка, боковые пряди, вкладыши и полоса тени. Переработаны глаза, рот и мимика. Проба renders/study-cap.png показывает слишком острый наклон глаз в покое. Старая одежда в этом тесте временная. Сохранены новая хореография и старые рендеры до пересборки.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 --python-expr "import os
from pathlib import Path
p=Path('iskra.py').resolve()
exec(compile(p.read_text().split('rig = bind(parts)')[0],str(p),'exec'),{'__file__':str(p)})
from studio import scene,still
scene.cycles.samples=8
still('study-cap',10,aim=(0,0,3.72),size=1.64,pixels=(640,640))"
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Собрать худи, смягчить взгляд и проверить четыре ракурса

Вместо куртки создано худи с объёмным капюшоном, отворотом, шнурами и скошенным карманом. Обновлены глаза, шапка, рукава, кеды и цель касания вкладыша. Низ худи следует за тазом. В пробе fit0 высота около 497 px, шапка и лицо около 130 px, отношение 3,82 против 3,74–3,97 в ролике. Просмотрены ракурсы 0°, 38°, 90° и 167°. В сохранённой сцене пока старая внешность.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 --python-expr "import os
from pathlib import Path
p=Path('iskra.py').resolve()
exec(compile(p.read_text().split('rig = bind(parts)')[0],str(p),'exec'),{'__file__':str(p)})
from studio import scene,still
scene.cycles.samples=8
for angle in (0,38,90,167):
    still('fit'+str(angle),angle,aim=(0,0,2.2),size=4.96,pixels=(448,560))"
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Сверить новую форму и хореографию на 30 позах

Новый комплект одежды проверен в движении на листе renders/poses.jpg. На 40-м кадре рука касается вкладыша, на 74-м кисть проходит выше колена, на 117-м улыбка видна полностью. Сцена прошла все 150 проверок IK, максимальный сгиб кисти 57,7°, поворот сегмента руки до 35,1° за кадр. На подъёме колена стоит смягчить переход ткани к ноге. Рендеры основной галереи и видео ещё прежние.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py -- --test
ffmpeg -v error -y -pattern_type glob -i '/workspace/scratch/iskra-poses/pose*.png' -vf 'scale=215:-2,tile=6x5' -frames:v 1 -q:v 2 renders/poses.jpg
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Добавить движение подола, пересобрать виды Искры и проверить закатный свет

Обновлены виды и крупные планы кистей. На 117-м кадре подол приподнимается над бедром через Lift hem. Проверена процедурная площадка на крыше в четырёх пробах. На 64-м нужен дополнительный подъём подола и запас по ширине кадра. Продолжается сборка галереи и промежуточной сцены без площадки. Видео пока прежнее.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py -- --gallery
ffmpeg -v error -y -i renders/front.png -i renders/three-quarter.png -i renders/profile.png -i renders/back.png -filter_complex "[0:v][1:v][2:v][3:v]hstack=inputs=4,scale=1920:600:flags=lanczos" -frames:v 1 renders/views.png
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 --python-expr "import os
from pathlib import Path
p=Path('iskra.py').resolve()
__file__=str(p)
exec(compile(p.read_text().split('check(rig)')[0],str(p),'exec'))
from motion import stage,track
from rig import control
from evening import rooftop
track()
rooftop()
for f in (40,64,117,142):
    scene.frame_set(f)
    for side,(wrist,rot) in stage(rig,f).items():
        control(rig,'Wrist IK'+side,wrist,rot.to_matrix(),f)
    scene.frame_set(f)
    scene.cycles.samples=5
    scene.render.resolution_percentage=55
    scene.render.filepath='/workspace/scratch/evening%d.png'%f
    import bpy
    bpy.ops.render.render(write_still=True)"
ffmpeg -v error -y -i /workspace/scratch/evening40.png -i /workspace/scratch/evening64.png -i /workspace/scratch/evening117.png -i /workspace/scratch/evening142.png -filter_complex "hstack=inputs=4" -frames:v 1 -q:v 2 renders/rooftop-test.jpg
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Собрать сцену на крыше, пять эмоций и повторную сверку с роликом

Опубликованы обновлённая Iskra.blend, галерея и повторный анализ. В прыжке подол поднимается, камера отведена для запаса у ладоней. На 150 кадрах максимальное отклонение IK ног 0,000164, рук 0,000143. Сгиб запястья до 57,7°, поворот сегмента за кадр до 35,1°. Папка walk и видео ещё от первого показа.

```sh
ffmpeg -v error -y -i renders/face-Base.png -i renders/face-Happy.png -i renders/face-Angry.png -i renders/face-Surprise.png -i renders/face-Sad.png -i renders/face-Wink.png -filter_complex "[0:v][1:v][2:v]hstack=inputs=3[a];[3:v][4:v][5:v]hstack=inputs=3[b];[a][b]vstack,scale=1440:960:flags=lanczos" -frames:v 1 renders/expressions.png
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Опубликовать кадры 1–12 новой постановки Искры

На GitHub сохранены обновлённые сцена, виды и кадры 1–12. Разобран первый шаг. Добавлена программная проверка размеров и уникальности изображений, а также запаса у границ кадра. Проверены 12 разных RGB-кадров 800×960 без обрезки тёмного контура. Полный рендер продолжается. В MP4 пока первая версия.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b Iskra.blend -t 4 -o //walk/#### -F PNG -s 1 -e 150 -a
python3 check_render.py 1 8
python3 check_render.py 1 12
# 12 distinct RGB frames, 800 x 960
# Smallest outline margins in px, with frame number: {'left': (209, 1), 'right': (201, 1), 'top': (106, 1), 'bottom': (65, 1)}
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Сохранить исходный звук 00:00–01:00, монтажные ориентиры и уточнение

Приоритет изменился с пятисекундного показа на цельную первую минуту со звуком. FLAC из исходника содержит 2 646 000 стереоотсчётов при 44 100 Гц. Просмотрены сцены арены, улицы и магазина. Сохранены обновлённые кадры Искры 1–48 и сравнение лиц. Короткая постановка продолжает считаться в фоне, она не является требуемой минутой.

```sh
ffmpeg -v error -y -i reference/t312.jpg -i renders/face-Base.png -filter_complex "[0:v]crop=500:500:84:0,scale=600:600:flags=lanczos,setsar=1[a];[1:v]crop=760:760:100:90,scale=600:600:flags=lanczos,setsar=1[b];[a][b]hstack=inputs=2" -frames:v 1 -q:v 2 renders/compare-face.jpg
ffmpeg -loglevel error -y -threads 3 -i /workspace/scratch/reference.mp4 -t 60 -vf "select='not(mod(n,30))',scale=240:136,tile=5x6" -frames:v 2 -q:v 2 /workspace/scratch/minute%02d.jpg
ffmpeg -v error -y -threads 3 -ss 30 -t 30 -i /workspace/scratch/reference.mp4 -vf "fps=2,scale=240:136,tile=5x6" -frames:v 2 -fps_mode passthrough -q:v 2 /workspace/scratch/end%02d.jpg
ffmpeg -v error -y -i /workspace/scratch/reference.mp4 -map 0:a:0 -t 60 -c:a flac renders/minute.flac
ffprobe -v error -show_entries stream=codec_name,sample_rate,channels,start_time,duration,duration_ts renders/minute.flac
python3 check_render.py 13 48
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Разметить смены планов по 1800 кадрам и проверить программный OpenGL

Просмотрена первая минута с шагом 0,4 с, получены кандидаты монтажных склеек и два листа ориентиров. Внешний вывод через EGL и Mesa llvmpipe доступен. Сохранены кадры 49–72 отдельной короткой сцены и исходный звук первой минуты. Полнометражный фрагмент ещё строится.

```sh
ffmpeg -v error -y -threads 2 -t 60 -i /workspace/scratch/reference.mp4 -an -vf scale=192:108:flags=fast_bilinear -pix_fmt rgb24 -f rawvideo /workspace/scratch/minute.rgb
python3 film/cuts.py
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 192x108 -i /workspace/scratch/minute.rgb -vf "select='between(n,0,899)*not(mod(n-0,12))',scale=164:-2,tile=5x15" -frames:v 1 -q:v 2 /workspace/scratch/marks.jpg
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 192x108 -i /workspace/scratch/minute.rgb -vf "select='between(n,900,1799)*not(mod(n-900,12))',scale=154:-2,tile=5x15" -frames:v 1 -q:v 2 /workspace/scratch/marks2.jpg
cp /workspace/scratch/marks.jpg film/timeline1.jpg
cp /workspace/scratch/marks2.jpg film/timeline2.jpg
python3 -m pip install --target /workspace/scratch/graphics moderngl==5.12.0 glcontext==3.0.0
PYTHONPATH=/workspace/scratch/graphics python3 -c "import moderngl as gl; print(gl.create_context(standalone=True,backend='egl').info['GL_RENDERER'])"
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Перенести меши Blender и исправить обводку в проходе OpenGL

Для монтажа сохранены библиотека сеток и скрипт сборки. Получено 14 368 треугольников головы, 4660 у худи и восемь состояний лица. Проверен крупный план через EGL. Звук готов. Декорации и монтаж в работе. Короткая постановка сохранена по кадр 106.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b Iskra.blend -t 3 --python-exit-code 1 -P film/bake.py
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 - <<'PY'
import sys
sys.path.insert(0,'film')
from draw import *
v=Screen(640,360)
s=Frame(0)
s.mesh('cap',T(0,0,1)@S(5),'FFFFFF',-1)
s.mesh('Base',T(0,0,1)@S(5),'FFFFFF',0,0)
s.mesh('hood',T(0,-6.55,1)@S(5),'FFFFFF',-1)
with open('/workspace/scratch/rgb.ppm','wb') as f:f.write(b'P6 640 360 255\n'+v.render(s))
PY
ffmpeg -loglevel error -y -i /workspace/scratch/rgb.ppm /workspace/scratch/rgb.png
python3 check_render.py 73 106
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Проверить композицию участников и позы первого эпизода

Собраны Искра, соперник, ребёнок на самокате и прохожий с продуктами для заданных планов, в том числе жесты и работа ног. Поднят шлем, уточнены силуэты обуви после первого теста. Звук и подготовленные сетки опубликованы. Короткая постановка сохранена по кадр 135.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 - <<'PY'
import sys
sys.path.insert(0,'film')
from cast import *
v=Screen(640,360)
s=Frame(0)
for j,who in enumerate(['i','v','kid','sage']):
    actor(s,who,-5.8+j*3.95,-2.85,1.25,GUARD if j==1 else IDLE,lean=-3,turn=4)
with open('/workspace/scratch/rgb.ppm','wb') as f:f.write(b'P6 640 360 255\n'+v.render(s))
PY
ffmpeg -loglevel error -y -i /workspace/scratch/rgb.ppm film/cast-test.png
python3 check_render.py 107 135
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Собрать три локации и завершить фоновую серию Искры

Собраны стадион, улицы, касса магазина и транспорт. Тестовые проекции показали, что нужно опустить отражение на дороге и добавить глубину трибунам. Короткая постановка полностью опубликована отдельно как renders/Iskra.mp4. Минутный эпизод в работе. Короткая постановка сохранена по кадр 150.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 - <<'PY'
import sys
sys.path.insert(0,'film')
from places import *
v=Screen(640,360)
s=Frame(0)
arena(s)
for j,who in enumerate(['i','v','kid','sage']):
    actor(s,who,-5.8+j*3.95,-2.85,1.25,GUARD if j==1 else IDLE,lean=-3,turn=4)
with open('/workspace/scratch/rgb.ppm','wb') as f:f.write(b'P6 640 360 255\n'+v.render(s))
PY
ffmpeg -hide_banner -loglevel error -y -framerate 30 -start_number 1 -i walk/%04d.png -frames:v 150 -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -movflags +faststart renders/Iskra.mp4
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration:format=size -of json renders/Iskra.mp4
ffmpeg -v error -y -framerate 30 -start_number 1 -i walk/%04d.png -vf "select='eq(n,0)+eq(n,7)+eq(n,13)+eq(n,19)+eq(n,25)+eq(n,30)+eq(n,34)+eq(n,39)+eq(n,44)+eq(n,48)+eq(n,53)+eq(n,57)+eq(n,60)+eq(n,63)+eq(n,66)+eq(n,69)+eq(n,73)+eq(n,78)+eq(n,82)+eq(n,87)+eq(n,92)+eq(n,98)+eq(n,103)+eq(n,110)+eq(n,116)+eq(n,121)+eq(n,127)+eq(n,133)+eq(n,140)+eq(n,149)',scale=250:-2:flags=lanczos,tile=6x5" -frames:v 1 -q:v 2 renders/poses.jpg
python3 check_render.py 136 150
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Поставить 1056 кадров арены и улицы вплоть до перехода в магазин

Собран блок 0–1055. При сравнении листов обнаружены ошибки перспективы арены, выхода героя за рамку и привязки вспышки. Снижен изгиб рядов, исправлены высота прыжка и крупные планы, сближены участники боя. Первый и повторный листы в film. До конца фильма осталось поставить магазин и остановку грузовика.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/arena-study.jpg 3 29 61 82 107 127 167 186 217 241 318 366 407 438 459 483 510 550 610 637 664 682 719 746 785 813 827 845 871 904 920 929 940 961 979 1008 1040 1053
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/arena-review.jpg 10 35 69 101 126 140 155 208 229 250 272 303 391 448 460 498 678 778 838 899 920 936 969 1020
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Поставить магазин, самокат, остановку грузовика и финальный разговор

Кадры 1056–1799 поставлены, ранний блок рендерится. Сопоставлены 45 ракурсов второго блока с теми же номерами исходника. Нужны правки контакта ладони с рукавом, положения транспорта относительно дороги, масштаба кассы и жестов в диалоге. Пробные и исходные планы в film/rescue-study.jpg и film/rescue-source.jpg.

```sh
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 192x108 -i /workspace/scratch/minute.rgb -vf "select='eq(n,1056)+eq(n,1060)+eq(n,1066)+eq(n,1074)+eq(n,1098)+eq(n,1118)+eq(n,1122)+eq(n,1149)+eq(n,1156)+eq(n,1186)+eq(n,1205)+eq(n,1232)+eq(n,1263)+eq(n,1289)+eq(n,1291)+eq(n,1319)+eq(n,1321)+eq(n,1340)+eq(n,1369)+eq(n,1377)+eq(n,1398)+eq(n,1414)+eq(n,1440)+eq(n,1454)+eq(n,1456)+eq(n,1467)+eq(n,1499)+eq(n,1517)+eq(n,1524)+eq(n,1538)+eq(n,1548)+eq(n,1560)+eq(n,1585)+eq(n,1599)+eq(n,1620)+eq(n,1641)+eq(n,1650)+eq(n,1664)+eq(n,1687)+eq(n,1700)+eq(n,1730)+eq(n,1754)+eq(n,1779)+eq(n,1795)+eq(n,1799)',scale=192:-2,tile=6x8" -frames:v 1 -q:v 2 film/rescue-source.jpg
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/rescue-study.jpg 1056 1060 1066 1074 1098 1118 1122 1149 1156 1186 1205 1232 1263 1289 1291 1319 1321 1340 1369 1377 1398 1414 1440 1454 1456 1467 1499 1517 1524 1538 1548 1560 1585 1599 1620 1641 1650 1664 1687 1700 1730 1754 1779 1795 1799
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Уточнить контакты с предметами и ракурсы у магазина

Исправлены масштаб у кассы, положение шлема и руки, опора колёс на улице, глубина решётки грузовика и удержание банки. Просмотрены 24 контрольных плана. Анимация первой части рассчитывается. Для вывода второй части подготовлены кадры 1056–1799.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/street-review.jpg 1058 1078 1115 1128 1157 1189 1220 1269 1328 1347 1392 1424 1464 1482 1530 1559 1591 1611 1630 1672 1697 1742 1783 1796
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Сохранить 35,2 секунды и проверить сорок планов до магазина

Первый блок film/arena.mp4 содержит 1056 кадров H.264, 1280×720, 30 fps. При сравнении готовых кадров заметны отражение на крупном плане, слабый контакт со стойкой прожектора и недостаточный разлёт фрагментов. На второй части рендер продолжается.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/arena.mp4 0 1056
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration -of json film/arena.mp4
ffmpeg -v error -y -threads 2 -i film/arena.mp4 -vf "select='eq(n,0)+eq(n,17)+eq(n,33)+eq(n,58)+eq(n,66)+eq(n,96)+eq(n,112)+eq(n,136)+eq(n,143)+eq(n,162)+eq(n,176)+eq(n,204)+eq(n,237)+eq(n,280)+eq(n,322)+eq(n,350)+eq(n,373)+eq(n,396)+eq(n,420)+eq(n,452)+eq(n,466)+eq(n,482)+eq(n,506)+eq(n,544)+eq(n,576)+eq(n,584)+eq(n,608)+eq(n,632)+eq(n,658)+eq(n,703)+eq(n,729)+eq(n,758)+eq(n,786)+eq(n,825)+eq(n,865)+eq(n,903)+eq(n,934)+eq(n,954)+eq(n,982)+eq(n,1053)',scale=252:-2:flags=lanczos,tile=4x10" -frames:v 1 -q:v 2 film/first-pass.jpg
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/street.mp4 1056 1800
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Сохранить уличный эпизод и уточнить бой, падение и разрушение табло

Оба блока отрендерены по 30 fps. Проверены 32 кадра уличного эпизода. В первом блоке пересмотрены траектория прожектора от запястья, разлёт стены при ударе, отражение в крупных планах, посадка трибуны и осколки табло. Камера при падении переключается на стопы. Уточнения нужно включить в итоговый ролик.

```sh
ffmpeg -v error -y -threads 2 -i film/street.mp4 -vf "select='eq(n,0)+eq(n,8)+eq(n,14)+eq(n,31)+eq(n,61)+eq(n,78)+eq(n,118)+eq(n,135)+eq(n,167)+eq(n,183)+eq(n,221)+eq(n,259)+eq(n,268)+eq(n,294)+eq(n,320)+eq(n,352)+eq(n,374)+eq(n,403)+eq(n,418)+eq(n,436)+eq(n,454)+eq(n,470)+eq(n,500)+eq(n,525)+eq(n,537)+eq(n,552)+eq(n,574)+eq(n,621)+eq(n,659)+eq(n,692)+eq(n,718)+eq(n,741)',scale=246:-2:flags=lanczos,tile=4x8" -frames:v 1 -q:v 2 film/second-pass.jpg
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/pickups-review.jpg 333 387 405 425 447 492 504 524 555 597 612 635 653 782 973 1008
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Проверить исходный звук и подготовить покадровую сборку

Первый блок — 1056 кадров, второй — 744. На аудио 0–60 с декодированные потоки PCM s24le исходника и FLAC дают один SHA-256 9b674b3a2dea29d6c3141d0427e3d95a36fb1f98c750d87dd239c8f19c4bc6fa. Для проверки финала подготовлены film/assemble.sh и film/verify.py. Идёт повторный расчёт 330–1019.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/pickups.mp4 330 1020
ffmpeg -v error -i /workspace/scratch/reference.mp4 -t 60 -map 0:a:0 -c:a pcm_s24le -f hash -hash sha256 -
ffmpeg -v error -i renders/minute.flac -c:a pcm_s24le -f hash -hash sha256 -
sh -n film/assemble.sh
sha256sum Iskra.blend renders/Iskra.mp4 renders/minute.flac
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Сохранить пересчитанные 690 кадров без изменения хронометража

По ffprobe, film/pickups.mp4 занимает 23,000 с при 30 fps. Все три исходных блока и стереодорожка сохранены для финальной сборки. Явная команда сборки и проверки в ENVIRONMENT.md.

```sh
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration -of json film/pickups.mp4
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Опубликовать минутную анимацию Искры с исходным стереозвуком

Собран renders/Iskra-60s.mp4, 73 081 880 байт. По ffprobe, 1800 кадров 1280×720, H.264 при 30 fps, AAC stereo 44 100 Гц. Обе дорожки начинаются с 0 и длятся 60,000 с. Идёт полная проверка декодирования и сопоставление звуковых волн.

```sh
sh film/assemble.sh
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration,channels,sample_rate,start_time:format=size -of json renders/Iskra-60s.mp4
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Измерить синхронизацию и сопоставить 16 пар кадров первой сборки

Контрольная сборка c0dc1af прошла декодирование всех 1800 кадров, повторов при проверке на 160×90 не найдено. На шести отрезках сдвиг AAC относительно исходника нулевой, корреляция от 0,999886. На сопоставлении film/comparison-v1.jpg видны различия крупности, контакта пальца с решёткой, захвата трибуны и наклона стойки.

```sh
python3 film/verify.py
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 192x108 -framerate 30 -i /workspace/scratch/minute.rgb -threads 3 -i renders/Iskra-60s.mp4 -filter_complex "[0:v]select='eq(n,4)+eq(n,36)+eq(n,92)+eq(n,225)+eq(n,411)+eq(n,514)+eq(n,666)+eq(n,786)+eq(n,924)+eq(n,969)+eq(n,1092)+eq(n,1137)+eq(n,1311)+eq(n,1433)+eq(n,1555)+eq(n,1669)',scale=288:162,setsar=1[a];[1:v]select='eq(n,4)+eq(n,36)+eq(n,92)+eq(n,225)+eq(n,411)+eq(n,514)+eq(n,666)+eq(n,786)+eq(n,924)+eq(n,969)+eq(n,1092)+eq(n,1137)+eq(n,1311)+eq(n,1433)+eq(n,1555)+eq(n,1669)',scale=288:162,setsar=1[b];[a][b]hstack=inputs=2,tile=2x8:padding=6:color=black" -frames:v 1 -q:v 2 renders/compare-60s.jpg
cp renders/compare-60s.jpg film/comparison-v1.jpg
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Исправить ракурсы и движения по парному сравнению с исходником

Повторно поставлены 10 отрезков. В том числе приближение к ладони у автобуса, согнутая стойка, подхват платформы, свет на кисти, выкладка у кассы, встреча с ребёнком и касание эмблемы грузовика. Проверены 12 проб. Версия c0dc1af остаётся доступной до замены. Номера замен сохранены в film/conform.py.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/retakes.jpg 36 92 225 411 786 924 1092 1137 1311 1433 1555 1569
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Зафиксировать повторную сборку по номерам кадров

Список RANGES охватывает 476 кадров. Обновлены инструкция, сборка, ссылки на минутный файл и отдельную модель. Пока повторный рендер идёт, в main доступна полностью проверенная первая сборка c0dc1af.

```sh
python3 -c "from film.conform import FIX; print(len(FIX))"
stat -c '%d %n' /workspace/scratch renders
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Опубликовать 476 повторно отрисованных кадров по результатам сравнения

Готов film/retakes.mp4, H.264 при 30 fps. Проверено наличие всех 476 кадров. Для сборки доступны три исходных видеофайла, повторные планы и стереодорожка FLAC. До замены в main хранится первая версия ролика.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/retakes.mp4 retakes
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration -of json film/retakes.mp4
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Опубликовать итоговый 60-секундный ролик после повторной отрисовки

В renders/Iskra-60s.mp4 смонтировано 1800 кадров, 1280×720 при 30 fps. После 476 замен хронометраж двух дорожек 60,000 с. Размер 72 489 595 байт. Первая сборка сохранена в c0dc1af. Запущены контрольные декодирование и сравнение.

```sh
sh film/assemble.sh
sha256sum renders/Iskra-60s.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration,channels,sample_rate,start_time:format=size -of json renders/Iskra-60s.mp4
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Подтвердить синхронизацию, проверить итоговые пары кадров и передать проект

Готова оригинальная 3D-постановка первой минуты с Искрой. Итоговый MP4 — renders/Iskra-60s.mp4 в коммите 3c3dfba, 60,000 с, 1800 кадров, стерео. Измеренный сдвиг на шести участках равен 0 отсчётов, все кадры декодированы. Просмотрены 16 итоговых пар в renders/compare-60s.jpg. Остались различия в дизайне персонажей, позах, камере и детализации локаций. Сцена Iskra.blend относится к отдельному этюду, монтаж минуты в film/. Движок не начат.

```sh
python3 film/verify.py
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 192x108 -framerate 30 -i /workspace/scratch/minute.rgb -threads 3 -i renders/Iskra-60s.mp4 -filter_complex "[0:v]select='eq(n,4)+eq(n,36)+eq(n,92)+eq(n,225)+eq(n,411)+eq(n,514)+eq(n,666)+eq(n,786)+eq(n,924)+eq(n,969)+eq(n,1092)+eq(n,1137)+eq(n,1311)+eq(n,1433)+eq(n,1555)+eq(n,1669)',scale=288:162,setsar=1[a];[1:v]select='eq(n,4)+eq(n,36)+eq(n,92)+eq(n,225)+eq(n,411)+eq(n,514)+eq(n,666)+eq(n,786)+eq(n,924)+eq(n,969)+eq(n,1092)+eq(n,1137)+eq(n,1311)+eq(n,1433)+eq(n,1555)+eq(n,1669)',scale=288:162,setsar=1[b];[a][b]hstack=inputs=2,tile=2x8:padding=6:color=black" -frames:v 1 -q:v 2 renders/compare-60s.jpg
python3 - <<'PY'
import hashlib, subprocess
from pathlib import Path
def git(*args):
    return subprocess.check_output(['git',*args])
head=git('rev-parse','HEAD').decode().strip()
assert git('ls-remote','origin','refs/heads/main').decode().split()[0]==head
assert git('rev-parse','FETCH_HEAD').decode().strip()==head
files=set(git('ls-tree','-r','--name-only','FETCH_HEAD').decode().splitlines())
required='AGENTS.md CONTEXT.md REQUIREMENTS.md HANDOFF.md TASKS.md DECISIONS.md HISTORY.md ERRORS.md ENVIRONMENT.md PROGRESS.md README.md analysis.md Iskra.blend iskra.py rig.py studio.py motion.py evening.py renders/Iskra.mp4 renders/Iskra-60s.mp4 renders/minute.flac renders/compare-60s.jpg film/render.py film/bake.py film/places.py film/cast.py film/meshes.npz film/conform.py film/verify.py film/assemble.sh film/action.py film/rescue.py film/draw.py film/arena.mp4 film/street.mp4 film/pickups.mp4 film/retakes.mp4'.split()
assert all(p in files for p in required)
assert all('walk/%04d.png'%i in files for i in range(1,151))
assert not git('status','--porcelain')
for path in ['renders/Iskra-60s.mp4','renders/minute.flac','renders/compare-60s.jpg','Iskra.blend']:
    raw=git('show','FETCH_HEAD:'+path)
    h=hashlib.sha256(raw).hexdigest()
    assert h==hashlib.sha256(Path(path).read_bytes()).hexdigest()
    print(path,len(raw),h)
print('Head verified', head, 'total',len(files),'files')
PY
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Сверить все 360 пар кадров первой минуты по шесть в секунду

Просмотрены все пары на 12 листах film/review/old-01…12.jpg, исходник слева, прежний рендер справа. Обнаружены смещения склеек 99, 134, 160, 192, 558, 599, 749, 925, 1055, 1456, 1569. Пропущены бросок вверх, сбор платформы и отделение крышки. Палитра героя, рисунок арены, стекло и отражения требуют правок. Первая версия до новой правки доступна по 5654a93.

```sh
ffmpeg -v error -y -threads 4 -i renders/Iskra-60s.mp4 -vf "select='not(mod(n,5))',scale=192:108:flags=area" -fps_mode passthrough -pix_fmt rgb24 -f rawvideo /workspace/scratch/old360.rgb
mkdir -p film/review
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 192x108 -framerate 30 -i /workspace/scratch/minute.rgb -f rawvideo -pix_fmt rgb24 -s 192x108 -framerate 6 -i /workspace/scratch/old360.rgb -filter_complex "[0:v]select='not(mod(n,5))',setpts=N/(6*TB)[a];[a][1:v]hstack=inputs=2:shortest=1,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='%{eif\:n*5\:d}':fontcolor=white:fontsize=10:box=1:boxcolor=black@0.65:x=1:y=1,tile=3x10:padding=4:color=black" -fps_mode passthrough -frames:v 12 -q:v 2 film/review/old-%02d.jpg
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Настроить красную палитру, проекцию трибун и опорные точки анимации

Шапка и худи перекрашены по замерам из ролика, сохранены бирка и асимметричный силуэт Искры. Введена привязка позы по центру головы с обратным расчётом положения таза. Стадион получает перспективные ряды, подсветку, места зрителей и отражения через процедурный шейдер. Первый тест виден в film/review/lighting.png. После него уточнены пальцы и кеды.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 - <<'PY'
import sys
sys.path.insert(0,'film')
from blocking import *
v=Screen(800,450)
s=Frame(5)
stadium(s,72,0,4)
play(s,'i',(64,29,23),GUARD,-5,22)
play(s,'v',(128,24,23),STRIKE,15,-27)
with open('/workspace/scratch/check.ppm','wb') as f:f.write(b'P6 800 450 255\n'+v.render(s))
PY
ffmpeg -v error -y -i /workspace/scratch/check.ppm film/review/lighting.png
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Перепоставить первую часть боя по опорным позам

Перепоставлены кадры 0–474. Вручную задана траектория автобуса, пролёт над ареной, ответные уклонения, захват и деформация прожектора. Посмотрены 32 контрольные позы. Для промежуточных файлов выбран CRF 17.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/review/arena-test.jpg 0 18 23 34 45 55 60 70 85 105 132 147 158 166 178 186 200 224 246 256 274 285 316 342 358 379 388 407 418 432 454 464
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Сохранить 475 кадров первой части и городские декорации

Первый фрагмент red-1.mp4 содержит 475 кадров 1280×720, длительность 15,833 с без звука. Добавлены фасады с витринами, мокрая дорога, задние планы машин и остановка в street.py. Модуль прошёл py_compile.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/red-1.mp4 0 475
python3 -m py_compile film/street.py
ffprobe -v error -show_entries stream=nb_frames,duration,width,height -of json film/red-1.mp4
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Уточнить сквозной пролёт, жесты и перехват трибуны

Кадры 475–839 переведены на новую постановку. Проверены 30 поз включая вылет из остановки, падение на кеды, отряхивание плеча, рывок, бросок и ловлю трибуны. После пробы поправлены высота правого края платформы и ракурс вывески.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/review/street-test.jpg 480 490 495 502 515 521 545 556 566 579 585 603 616 625 647 661 682 696 708 718 727 742 750 764 780 790 801 806 821 835
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Привязать контрудар, разрушение табло и наезд к исходному таймингу

Кадры 840–1054. Источник света проходит от груди к кулаку. Вставлен план опорной ноги, после вспышки распадается экран на несущих стойках, поднимаются телефоны, камера приближается к глазам. По 24 пробным планам поправлена высота вытянутого запястья.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/review/strike-test.jpg 840 855 866 889 901 909 915 922 925 931 936 940 944 953 968 975 982 991 999 1018 1025 1037 1045 1053
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Сохранить вторую часть и уточнить наезд грузовика

Проверены 580 кадров red-2.mp4, 19,333 с. Для кадров 1055–1413 переработаны переход через взгляд, касса и жесты у прилавка, движение грузовика, пустая кабина и руль, самокат и обгон. По 32 контрольным позам поправлены высота стоп, положение самоката и горизонт в плане со спины.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/red-2.mp4 475 1055
ffprobe -v error -show_entries stream=nb_frames,duration,width,height -of json film/red-2.mp4
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/review/traffic-test.jpg 1055 1060 1065 1070 1075 1080 1095 1115 1125 1148 1160 1170 1184 1196 1206 1223 1235 1255 1266 1284 1290 1300 1310 1320 1325 1338 1356 1374 1383 1395 1403 1412
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Сохранить магазин, проезд и постановку остановки грузовика

Файл red-3.mp4 содержит 359 кадров, 11,967 с. Проверены 24 положения на кадрах 1414–1598. Добавлены отдельные планы ладони, пальца и обуви, эффект вмятины, отъезд камеры с открытием лица прохожего. Привязка банки скорректирована по запястью.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/red-3.mp4 1055 1414
ffprobe -v error -show_entries stream=nb_frames,duration,width,height -of json film/red-3.mp4
python3 -m py_compile film/ending.py
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/review/impact-test.jpg 1415 1425 1436 1445 1450 1455 1460 1465 1470 1479 1485 1496 1501 1512 1521 1525 1530 1536 1540 1555 1565 1575 1585 1596
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Анимировать прикосновения, поворот крышки и последние шаги

Вся минута поставлена. В кадрах 1599–1799 уточнены прикосновения к шлему и шапке, речь, захват банки, отдельная траектория крышки и шаг через передний план. По 24 пробам убраны дублирующие руки при крупных планах.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/review/finale-test.jpg 1600 1606 1613 1618 1620 1625 1632 1640 1645 1655 1665 1680 1690 1698 1701 1710 1720 1725 1734 1746 1756 1769 1783 1795
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Сохранить финальные 386 кадров и точный порядок сборки

Четвёртая часть проверена ffprobe, 386 кадров. Размер четырёх видео 91 059 904 байта. В скрипте сборки заданы длительности с точностью до микросекунд, в verify.py проверяются все PTS. Подготовлен расчёт ошибок на выборке 6 кадров/с.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/red-4.mp4 1414 1800
ffprobe -v error -show_entries stream=nb_frames,duration,width,height -of json film/red-4.mp4
du -bc film/red-*.mp4
sh -n film/assemble.sh
python3 -m py_compile film/verify.py
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Опубликовать новую минуту с исходной звуковой дорожкой

Собран новый ролик renders/Iskra-60s.mp4, 93 018 953 байта. Проверены декодирование всех 1800 кадров, точность временных меток n/30, длительность обеих дорожек ровно 60 с и отсутствие сдвига в шести окнах звука. SHA-256 и результаты находятся в film/verification.txt.

```sh
sh film/assemble.sh && python3 film/verify.py && sha256sum renders/Iskra-60s.mp4
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Сопоставить 360 пар после повторной постановки минуты

Просмотрены 12 листов new-01…12, 360 пар из версии 6b8d277. На сетке 32×18 средняя ошибка цвета по каналам снизилась с 40,81 до 36,37, в 264 парах из 360 стала ниже. Самое большое единичное различие на кадре 940. В интервале 40–45 с цвет и яркость фона разошлись сильнее. Ещё видны слишком плоский пол арены, отличие в ракурсе решётки и отсутствие видимого хвата банки.

```sh
ffmpeg -v error -y -threads 4 -i renders/Iskra-60s.mp4 -vf "select='not(mod(n,5))',scale=192:108:flags=area" -fps_mode passthrough -pix_fmt rgb24 -f rawvideo /workspace/scratch/new360.rgb
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 192x108 -framerate 30 -i /workspace/scratch/minute.rgb -f rawvideo -pix_fmt rgb24 -s 192x108 -framerate 6 -i /workspace/scratch/new360.rgb -filter_complex "[0:v]select='not(mod(n,5))',setpts=N/(6*TB)[a];[a][1:v]hstack=inputs=2:shortest=1,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='%{eif\:n*5\:d}':fontcolor=white:fontsize=10:box=1:boxcolor=black@0.65:x=1:y=1,tile=3x10:padding=4:color=black" -fps_mode passthrough -frames:v 12 -q:v 2 film/review/new-%02d.jpg
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 192x108 -framerate 30 -i /workspace/scratch/minute.rgb -threads 3 -i renders/Iskra-60s.mp4 -filter_complex "[0:v]select='eq(n,4)+eq(n,36)+eq(n,92)+eq(n,225)+eq(n,411)+eq(n,514)+eq(n,666)+eq(n,786)+eq(n,924)+eq(n,969)+eq(n,1092)+eq(n,1137)+eq(n,1311)+eq(n,1433)+eq(n,1555)+eq(n,1669)',scale=288:162,setsar=1[a];[1:v]select='eq(n,4)+eq(n,36)+eq(n,92)+eq(n,225)+eq(n,411)+eq(n,514)+eq(n,666)+eq(n,786)+eq(n,924)+eq(n,969)+eq(n,1092)+eq(n,1137)+eq(n,1311)+eq(n,1433)+eq(n,1555)+eq(n,1669)',scale=288:162,setsar=1[b];[a][b]hstack=inputs=2,tile=2x8:padding=6:color=black" -frames:v 1 -q:v 2 renders/compare-60s.jpg
python3 film/compare_grid.py >film/review/metrics.txt && cat film/review/metrics.txt
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Перестроить графику удара и свет по 360 парам

Для кадра 940 введён двухцветный силуэтный эффект. По разности средних RGB для каждого типа плана настроены свет и контраст. Уточнены направление автобуса у ладони, траектория удара, толщина прожектора и пряди соперника. Проверены 16 контрольных кадров, затем дополнительно затемнён контур бойцов в момент удара.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/review/contrast.jpg 27 47 67 87 160 220 256 285 316 403 452 463 620 940 1283 1490
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Пересчитать арену и доработать разрушение стены и реакцию зрителей

Проверены 475 обновлённых кадров первого блока. Добавлены разлетающиеся секции стены, верхние ряды, раздельные движения ног и улыбки зрителей, глубже присед при опускании трибуны. Силуэты проверены по кадру 940. До повторной сборки готовый MP4 сохраняет версию 6b8d277.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/red-1.mp4 0 475
ffprobe -v error -show_entries stream=nb_frames,duration,width,height -of json film/red-1.mp4
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/review/recheck.jpg 488 494 510 605 700 729 747 753 783 799 810 940
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Построить витрины на углу и уточнить положение самоката

По повторному просмотру 40–45-й секунды добавлены второй слой остекления, тёплые полки с упаковками, уличные ящики и ценники. Введены швы шлема, уточнена сторона руки с банкой в виде со спины. Проверено 16 проб. CRF 19 для двух последних блоков оставляет запас для публикации единого файла.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/review/shop-test.jpg 1059 1125 1155 1197 1212 1232 1245 1259 1270 1295 1310 1325 1345 1365 1385 1405
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Сохранить новую версию боя и удара в табло

Пересчитаны все 580 кадров второго блока с правками освещения, обломков, зрителей, ловли и вспышки. Длительность 19,333 с, диапазон 475–1054.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/red-2.mp4 475 1055
ffprobe -v error -show_entries stream=nb_frames,duration,width,height -of json film/red-2.mp4
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Сохранить проезд у магазина и уточнить крупные планы развязки

Проверен третий блок из 359 кадров. Ракурс грузовика при отъезде привязан к центру эмблемы. По 20 пробным кадрам скорректированы рукав, положение пальца и глубина лица прохожего перед кабиной.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/red-3.mp4 1055 1414
ffprobe -v error -show_entries stream=nb_frames,duration,width,height -of json film/red-3.mp4
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/review/hand-test.jpg 1425 1456 1528 1536 1545 1565 1570 1575 1580 1585 1590 1596 1606 1630 1665 1705 1725 1746 1758 1799
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Обновить команды сборки и воспроизведения сравнений

README и ENVIRONMENT указывают действующие сцены. Добавлен film/review.sh для получения обеих выборок с нуля. Синтаксис проверен. Повторно сверены SHA-256 распакованной исходной минуты и FLAC при pcm_s24le, обе дают 9b674b3a2dea29d6c3141d0427e3d95a36fb1f98c750d87dd239c8f19c4bc6fa.

```sh
sh -n film/review.sh
git diff --check
ffmpeg -v error -i /workspace/scratch/reference.mp4 -t 60 -map 0:a:0 -c:a pcm_s24le -f hash -hash sha256 -
ffmpeg -v error -i renders/minute.flac -c:a pcm_s24le -f hash -hash sha256 -
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Закрыть повторный рендер четырёх блоков

Последний блок содержит все 386 кадров. Проверены четыре файла общим размером 94 959 754 байта.

```sh
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/red-4.mp4 1414 1800
ffprobe -v error -show_entries stream=nb_frames,duration,width,height -of json film/red-4.mp4
du -bc film/red-*.mp4
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## Опубликовать 60 секунд с повторными правками света и движений

Финальный MP4 содержит 1800 кадров на единой сетке n/30. Файл занимает 96 918 661 байт. Длительность видео и стереозвука ровно 60,000 с. Все шесть окон дали нулевой сдвиг. При полном декодировании на уменьшенной копии не найдено соседних дублей. Контрольная сумма в film/verification.txt.

```sh
sh film/assemble.sh && python3 film/verify.py >film/verification.txt && sha256sum renders/Iskra-60s.mp4 >>film/verification.txt && cat film/verification.txt
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».

## CODEX Q — HANDOFF при остатке 2 процентов

HANDOFF по сообщению пользователя об остатке 2% пятичасового лимита. Видео опубликовано в dc3c3afffb1c5767df891fc45bde87baf3aba449. Полные 60,000 с, 1280×720, 30 fps, 1800 кадров и стереозвук. Проверки пройдены. Просмотрены по 360 пар до правок и в первой сборке 6b8d277. После последнего пересчёта проверены все 360 пар численно, полный повторный визуальный просмотр последней версии не завершён. Цветовая ошибка на сетке 32×18 снизилась с 40,81 до 34,94. Улучшение измерено в 296 из 360 пар. Расхождения в позах, ракурсах и деталях остаются. Никаких новых правок до продолжения.

```sh
ffmpeg -v error -y -threads 4 -i renders/Iskra-60s.mp4 -vf "select='not(mod(n,5))',scale=192:108:flags=area" -fps_mode passthrough -pix_fmt rgb24 -f rawvideo /workspace/scratch/new360.rgb && ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 192x108 -framerate 30 -i /workspace/scratch/minute.rgb -f rawvideo -pix_fmt rgb24 -s 192x108 -framerate 6 -i /workspace/scratch/new360.rgb -filter_complex "[0:v]select='not(mod(n,5))',setpts=N/(6*TB)[a];[a][1:v]hstack=inputs=2:shortest=1,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='%{eif\:n*5\:d}':fontcolor=white:fontsize=10:box=1:boxcolor=black@0.65:x=1:y=1,tile=3x10:padding=4:color=black" -fps_mode passthrough -frames:v 12 -q:v 2 film/review/new-%02d.jpg && python3 film/compare_grid.py >film/review/metrics.txt && cat film/review/metrics.txt && ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 192x108 -framerate 30 -i /workspace/scratch/minute.rgb -threads 3 -i renders/Iskra-60s.mp4 -filter_complex "[0:v]select='eq(n,4)+eq(n,36)+eq(n,92)+eq(n,225)+eq(n,411)+eq(n,514)+eq(n,666)+eq(n,786)+eq(n,924)+eq(n,969)+eq(n,1092)+eq(n,1137)+eq(n,1311)+eq(n,1433)+eq(n,1555)+eq(n,1669)',scale=288:162,setsar=1[a];[1:v]select='eq(n,4)+eq(n,36)+eq(n,92)+eq(n,225)+eq(n,411)+eq(n,514)+eq(n,666)+eq(n,786)+eq(n,924)+eq(n,969)+eq(n,1092)+eq(n,1137)+eq(n,1311)+eq(n,1433)+eq(n,1555)+eq(n,1669)',scale=288:162,setsar=1[b];[a][b]hstack=inputs=2,tile=2x8:padding=6:color=black" -frames:v 1 -q:v 2 renders/compare-60s.jpg
python3 - <<'PY'
import hashlib, subprocess
from pathlib import Path
def git(*args):
    return subprocess.check_output(['git',*args])
head=git('rev-parse','HEAD').decode().strip()
assert git('ls-remote','origin','refs/heads/main').decode().split()[0]==head
assert git('rev-parse','FETCH_HEAD').decode().strip()==head
files=set(git('ls-tree','-r','--name-only','FETCH_HEAD').decode().splitlines())
required='AGENTS.md CONTEXT.md REQUIREMENTS.md HANDOFF.md TASKS.md DECISIONS.md HISTORY.md ERRORS.md ENVIRONMENT.md PROGRESS.md README.md analysis.md Iskra.blend iskra.py rig.py studio.py motion.py evening.py renders/Iskra.mp4 renders/Iskra-60s.mp4 renders/minute.flac renders/compare-60s.jpg film/render.py film/bake.py film/places.py film/cast.py film/meshes.npz film/conform.py film/verify.py film/assemble.sh film/action.py film/rescue.py film/draw.py film/arena.mp4 film/street.mp4 film/pickups.mp4 film/retakes.mp4 film/arena_cut.py film/street.py film/city_cut.py film/traffic.py film/ending.py film/red-parts.txt film/compare_grid.py film/review.sh film/review/README.md film/review/metrics.txt film/verification.txt film/red-1.mp4 film/red-2.mp4 film/red-3.mp4 film/red-4.mp4'.split()
assert all(p in files for p in required)
assert all('walk/%04d.png'%i in files for i in range(1,151))
assert all(f'film/review/{n}-{i:02d}.jpg' in files for n in ('old','new') for i in range(1,13))
assert not git('status','--porcelain')
for path in ['renders/Iskra-60s.mp4','renders/minute.flac','renders/compare-60s.jpg','Iskra.blend']:
    raw=git('show','FETCH_HEAD:'+path)
    h=hashlib.sha256(raw).hexdigest()
    assert h==hashlib.sha256(Path(path).read_bytes()).hexdigest()
    print(path,len(raw),h)
print('Head verified', head, 'total',len(files),'files')
PY
```

Сохранение и сверка по разделу «Порядок публикации контрольной точки».
