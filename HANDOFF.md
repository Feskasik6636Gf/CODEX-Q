# Передача работы · этап 4

Агент 1 из 5. Рабочая ветка main. Прочти AGENTS.md, REQUIREMENTS.md, PROGRESS.md и TASKS.md. Перед продолжением проверь локальные изменения и сверь `git rev-parse HEAD` с `git ls-remote origin refs/heads/main`. Коммит этой точки доступен через `git log -1 --format=%H -- HANDOFF.md`.

Приоритет — минута 00:00–01:00 со звуком. Первый блок — 1056 кадров, второй — 744. На аудио 0–60 с декодированные потоки PCM s24le исходника и FLAC дают один SHA-256 9b674b3a2dea29d6c3141d0427e3d95a36fb1f98c750d87dd239c8f19c4bc6fa. Для проверки финала подготовлены film/assemble.sh и film/verify.py. Идёт повторный расчёт 330–1019.

**Следующее действие** — дождаться завершения film/pickups.mp4, проверить 690 кадров, выполнить sh film/assemble.sh и python3 film/verify.py. Визуально сверить финал с исходником.

Исходники и правила сохранения описаны в ENVIRONMENT.md, analysis.md и AGENTS.md. До явного «одобряю» этап 5 закрыт.
