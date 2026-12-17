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
