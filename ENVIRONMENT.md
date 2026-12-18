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
