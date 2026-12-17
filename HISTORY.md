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
