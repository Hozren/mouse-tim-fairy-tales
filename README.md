# Мышонок Тим — корпус и новые сказки

Репозиторий для исследования детских книг о мышонке Тиме и создания новых неофициальных иллюстрированных сказок на основе выявленных литературных принципов.

[![Build changed stories](https://github.com/Hozren/mouse-tim-fairy-tales/actions/workflows/build-stories.yml/badge.svg)](https://github.com/Hozren/mouse-tim-fairy-tales/actions/workflows/build-stories.yml)
[![Publish story catalog](https://github.com/Hozren/mouse-tim-fairy-tales/actions/workflows/pages.yml/badge.svg)](https://github.com/Hozren/mouse-tim-fairy-tales/actions/workflows/pages.yml)

Витрина книг: [hozren.github.io/mouse-tim-fairy-tales](https://hozren.github.io/mouse-tim-fairy-tales/).

## Что находится в проекте

- `origin/` — 24 распакованные книги (оригинальные EPUB удалены как дубли): 23 книги Анны Казалис и отдельная сказка Дианы Булушевой «Запасливый мышонок Тим»;
- `generated/` — новые неофициальные сказки, каждая в собственной директории;
- `docs/` — литературный анализ, описание сборочного pipeline и реестр производных артефактов;
- `.skills/tim-story-production/` — воспроизводимый процесс подготовки сказки, раскадровки, иллюстраций, EPUB и PDF;
- `.github/workflows/build-stories.yml` — выборочная сборка изменённых сказок в GitHub Actions.
- `site/` и `.github/workflows/pages.yml` — автоматически создаваемый каталог книг на GitHub Pages.

В `generated/` находятся сказки:

- [«Миш Тим и полиција чистих соба»](generated/mis-tim-i-policija-cistih-soba/story.md) — сербский перевод кириллицей: 17 сцен, исходные иллюстрации, отдельные EPUB3/PDF.

- [«Мышонок Тим и полиция чистых комнат»](generated/mishonok-tim-i-politsiya-chistyh-komnat/story.md) — Тим в гостях у бурундучка Джоди; 17 сцен, обложка, проверенные EPUB3/PDF на 18 страниц.

- [«Мышонок Тим говнюшничает»](generated/mishonok-tim-govnyushnichaet/story.md) — история о маленьких обязательных делах и времени для игры: 17 сцен, обложка, проверенные EPUB3 и PDF на 18 страниц.

- «Мышонок Тим. Лили надевает всё сразу!» — завершённая иллюстрированная книга, 17 сцен.
- «Мышонок Тим. Лили и зимнее солнышко» — новая история об одежде не по погоде, 16 сцен, обложка, готовые EPUB3 и PDF.

- «Мышонок Тим опять уронил прод» — взрослая айтишная пародия, 17 сцен, обложка, проверенные EPUB3 и PDF на 18 страниц.

## Сборка EPUB и PDF

Для сборки нужны Python 3.12 и зависимости из `.github/requirements-build.txt`.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r .github/requirements-build.txt

python .skills/tim-story-production/scripts/build_epub.py \
  generated/mishonok-tim-lili-nadevaet-vse-srazu

python .skills/tim-story-production/scripts/build_pdf.py \
  generated/mishonok-tim-lili-nadevaet-vse-srazu
```

По умолчанию сборки сохраняются в игнорируемый `_dist/<story-slug>/`, а не рядом с исходниками. Готовые книги: [GitHub Releases](https://github.com/Hozren/mouse-tim-fairy-tales/releases).

Оба сборщика используют `generated/<story-slug>/book.json` как единый источник данных. Полноразмерные PNG остаются мастер-исходниками, а в публикационные файлы попадают оптимизированные JPEG-производные.

## Автоматическая сборка

GitHub Actions анализирует Git diff и формирует отдельный matrix job только для изменённых директорий `generated/<story-slug>/`. Для каждой выбранной сказки при push в основную ветку публикуется отдельный GitHub Release с двумя прямыми файлами: EPUB и PDF, без ZIP. Новая сказка обнаруживается автоматически; изменение существующей создаёт новую версию. PR только проверяются. Изменения остальных сказок не вызывают их пересборку.

Ручной запуск `workflow_dispatch` или push тега `books-*` пересобирает все сказки. Подробности: [docs/build-pipeline.md](docs/build-pipeline.md).

После успешного завершения сборочного workflow запускается публикация GitHub Pages. Генератор `site/generate.py` сам находит все `generated/*/book.json`, создаёт общую витрину, отдельную страницу каждой книги, оптимизированные WebP-обложки и превью первых трёх сцен. Интерфейс публикуется на русском, английском и сербском языках; переключатель RUS / ENG / SRB сохраняет открытую книгу. Актуальные EPUB/PDF берутся из Releases. Для локальной проверки:

```bash
python site/generate.py --fetch-releases
python site/check_site.py _site
python -m http.server 8000 --directory _site
```

Описание карточки хранится в необязательном объекте `site` внутри `book.json`; без него новая сказка всё равно попадёт в каталог с базовыми значениями. Переводы описаний находятся в `site/translations.json`; отсутствие перевода не блокирует публикацию новой книги, а включает исходное описание.

## Как добавить новую сказку

1. Прочитать [AGENTS.md](AGENTS.md), [литературный анализ](docs/literary-analysis.md) и локальный skill [.skills/tim-story-production/](.skills/tim-story-production/SKILL.md).
2. Создать отдельную директорию `generated/<story-slug>/`.
3. Подготовить текст, раскадровку, визуальный якорь персонажей и иллюстрации.
4. Добавить финальный `book.json` и собрать обе публикационные версии.
5. Проверить EPUB, PDF, соответствие сцен иллюстрациям и обновить [реестр артефактов](docs/artifact-registry.md).

## Документация

- [Литературный анализ корпуса](docs/literary-analysis.md)
- [Сборка сказок в GitHub Actions](docs/build-pipeline.md)
- [Реестр аналитики и артефактов ИИ](docs/artifact-registry.md)
- [Правила работы агентов](AGENTS.md)

## Статус и права

Проект исследовательский и неофициальный. Он не является официальным продолжением серии и не заявляет авторство оригинальных произведений. Права на исходные книги, персонажей и иллюстрации принадлежат их правообладателям.
