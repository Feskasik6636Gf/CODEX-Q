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
