# Передача работы · этап 4

Агент 1 из 5. Рабочая ветка main. Прочти AGENTS.md, REQUIREMENTS.md, PROGRESS.md и TASKS.md. Перед продолжением проверь локальные изменения и сверь `git rev-parse HEAD` с `git ls-remote origin refs/heads/main`. Коммит этой точки доступен через `git log -1 --format=%H -- HANDOFF.md`.

Приоритет — минута 00:00–01:00 со звуком. По ffprobe, film/pickups.mp4 занимает 23,000 с при 30 fps. Все три исходных блока и стереодорожка сохранены для финальной сборки. Явная команда сборки и проверки в ENVIRONMENT.md.

**Следующее действие** — выполнить sh film/assemble.sh, затем python3 film/verify.py и визуально сопоставить исходник с итоговым MP4.

Исходники и правила сохранения описаны в ENVIRONMENT.md, analysis.md и AGENTS.md. До явного «одобряю» этап 5 закрыт.
