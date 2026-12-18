# Окружение

Использовать существующий /workspace/CODEX-Q, ветка main. Облачные задачи изолированы, дополнительный worktree только по просьбе пользователя. Git 2.56.1, Python 3.12.14, Blender 4.3.2 с Cycles, FFmpeg и ffprobe 7.1.5. Доступны 4 ядра, 32 ГиБ памяти. Среда сообщает о действующей политике unrestricted. Счётчики лимитов и кредитов недоступны. Секреты в Git не сохранять.

## Исходное видео

Проверено скачиванием и ffprobe. Размер 203 753 781 байт превышает лимит одного файла GitHub. Оригинал хранится на [Google Drive](https://drive.google.com/file/d/1wudElbpav4QXbQgKXQSIYbdUpWvEm6ct/view?usp=drivesdk). Для новой машины при отсутствии файла выполнить

```sh
mkdir -p /workspace/scratch
curl -fLsS --retry 2 --max-time 300 --output /workspace/scratch/reference.mp4 --write-out 'HTTP %{http_code} type=%{content_type} bytes=%{size_download}\n' 'https://drive.usercontent.google.com/download?id=1wudElbpav4QXbQgKXQSIYbdUpWvEm6ct&export=download&confirm=t'
echo '003bd1b469dd0bc5a489aa06e10ccdecdc6c54ab2aaebefdb2c286e240a30f7f  /workspace/scratch/reference.mp4' | sha256sum -c -
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames:format=duration,size -of json /workspace/scratch/reference.mp4
```

Ожидаются H.264, 1920×1080, 30 fps, 16132 кадра.

Запуск из /workspace/CODEX-Q через `blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py`. Используются встроенные bpy и mathutils. Рендер Cycles на CPU, Standard, графика через эмиссию и нормали.

Системный кеш расширений перенаправляется для процесса Blender через BLENDER_USER_RESOURCES=/workspace/scratch/blender.

В Blender открыть Iskra.blend, Layout настроен на камеру и быстрый предпросмотр в цветах материалов. Пробел запускает воспроизведение, F12 рендерит текущий кадр с тенями и обводкой. Для редактирования с видимыми костями включить наложения Shift+Alt+Z (кнопка Show Overlays) или перейти в Modeling.

## Воспроизведение итоговой версии

В /workspace/CODEX-Q команды ниже заново создают сцену, галерею, последовательность кадров и MP4. Если сцена отредактирована вручную, предварительно сохраните свою версию под отдельным именем.

```sh
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b --factory-startup -t 4 --python-exit-code 1 -P iskra.py -- --gallery
ffmpeg -v error -y -i renders/front.png -i renders/three-quarter.png -i renders/profile.png -i renders/back.png -filter_complex "[0:v][1:v][2:v][3:v]hstack=inputs=4,scale=1920:600:flags=lanczos" -frames:v 1 renders/views.png
ffmpeg -v error -y -i renders/face-Base.png -i renders/face-Happy.png -i renders/face-Angry.png -i renders/face-Surprise.png -i renders/face-Sad.png -i renders/face-Wink.png -filter_complex "[0:v][1:v][2:v]hstack=inputs=3[a];[3:v][4:v][5:v]hstack=inputs=3[b];[a][b]vstack,scale=1440:960:flags=lanczos" -frames:v 1 renders/expressions.png
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b Iskra.blend -t 4 -o //walk/#### -F PNG -s 1 -e 150 -a
ffmpeg -hide_banner -loglevel error -y -framerate 30 -start_number 1 -i walk/%04d.png -frames:v 150 -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -movflags +faststart renders/Iskra.mp4
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration:format=size -of json renders/Iskra.mp4
```

Для пятисекундной сцены нужны пять модулей Python. Сетки строит iskra.py, материалы и камеру — studio.py, веса и контроллеры — rig.py, ключевые кадры и тесты — motion.py. Вечерняя площадка находится в evening.py. Мимика управляется свойствами арматуры Iskra • controls (Happy, Angry, Surprise, Sad, Wink, Blink, Talk). Кисти и стопы используют Wrist IK и Ankle IK. Цели сгиба — Elbow pole и Knee pole. Готовая сцена содержит ключи на кадрах 1–150.

SHA-256 переданных файлов

```text
da06ab491ba5acdeb533e88022527e4f5d1b25e8838ed74aaaf8c91ae669bed0  Iskra.blend
fca23e6d263dd5e8be498063713c66c45b967c010a3d5e989198cff42a60b69d  renders/Iskra.mp4
```

## Проверка кадров

Для check_render.py нужны Python 3, Pillow и NumPy (проверено с Pillow 13.0.0 и NumPy 2.3.5). Команда `python3 check_render.py 1 12` читает диапазон включительно, без аргументов проверяются 150 изображений. Темнота контура определяется для палитры вечерней площадки. При замене фона нужно проверить порог в скрипте.

## Минутный эпизод

Выполнять команды из корня проекта. Готовая сборка использует четыре видеофайла и один FLAC. Данные камеры и поз задаются в Python для каждого плана. Все исходные сетки строятся процедурно в Blender. Вывод минутного фрагмента выполняет OpenGL через EGL. Iskra.blend содержит отдельную пятисекундную хореографию, у минутной версии свой монтаж в film/.

Для сборки MP4 из опубликованных частей нужны FFmpeg, ffprobe и Python 3 с NumPy.

```sh
sh film/assemble.sh
python3 film/verify.py
```

Для повторного рендера из сеток Blender дополнительно нужны Mesa с EGL, ModernGL и glcontext. Порядок создания сцены Iskra.blend приведён выше. Скрипт bake.py берёт персонажа в исходной позе и экспортирует геометрию, включая мимику и объёмные надписи. Рендер не использует исходную картинку в качестве текстуры.

```sh
python3 -m pip install --target /workspace/scratch/graphics moderngl==5.12.0 glcontext==3.0.0
BLENDER_USER_RESOURCES=/workspace/scratch/blender blender -b Iskra.blend -t 3 --python-exit-code 1 -P film/bake.py
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/red-1.mp4 0 475
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/red-2.mp4 475 1055
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/red-3.mp4 1055 1414
MESA_SHADER_CACHE_DIR=/workspace/scratch/mesa LP_NUM_THREADS=3 PYTHONPATH=/workspace/scratch/graphics python3 film/render.py film/red-4.mp4 1414 1800
sh film/assemble.sh
python3 film/verify.py
```

Границы задаются в кадрах с нуля. Правая граница не включается. В `film/red-parts.txt` записан порядок 475 + 580 + 359 + 386 кадров. Видео переносится в MP4 без повторного кодирования. Звук из FLAC ограничивается 2 646 000 отсчётов на канал и кодируется один раз. Исторические arena.mp4, street.mp4, pickups.mp4, retakes.mp4 и conform.py оставлены для прошлой редакции. Не использовать их для новой сборки.

Воспроизводимый исходный тестовый звук хранится в renders/minute.flac. Получение из файла на Google Drive

```sh
ffmpeg -v error -y -i /workspace/scratch/reference.mp4 -map 0:a:0 -t 60 -c:a flac renders/minute.flac
ffmpeg -v error -i /workspace/scratch/reference.mp4 -t 60 -map 0:a:0 -c:a pcm_s24le -f hash -hash sha256 -
ffmpeg -v error -i renders/minute.flac -c:a pcm_s24le -f hash -hash sha256 -
```

Для воспроизведения сверки 360 пар из корня проекта выполните `sh film/review.sh`. Скрипт читает первую минуту оригинала из /workspace/scratch/reference.mp4, предыдущий рендер из коммита 5654a93 и новую версию из рабочей папки. Для проверки прошлой версии нужна полная история Git. Промежуточные буферы RGB можно получить заново этой же командой.

Протокол проверки и контрольная сумма новой версии хранятся в [film/verification.txt](film/verification.txt).

## Точка передачи

Пользователь сообщил об остатке 2% пятичасового лимита. Прямых показателей недели и кредитов нет. Рендер и сборка завершены, доступны film/red-1.mp4…red-4.mp4 и renders/Iskra-60s.mp4.
