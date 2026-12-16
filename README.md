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

В `generated/` находятся одиннадцать сказок. Языковые издания одной истории не дублируют её в списке:

- [«Мышонок Тим и концерт на бис»](generated/mishonok-tim-i-kontsert-na-bis/story.md) — история о разнице между случайным телесным звуком и намеренной шуткой за чужой счёт; сильная реакция бабушки, зеркальная сцена в домике из одеял, 17 сцен и русское издание.

- [«Мышонок Тим. Папа спит!»](generated/mishonok-tim-papa-spit/story.md) — история о том, почему короткий шум надолго прерывает чужой сон, как играть тихо дома и в подъезде и когда взрослого, наоборот, нужно разбудить немедленно; 17 сцен, русское издание.

- [«Мышонок Тим и очередь из слов»](generated/mishonok-tim-i-ochered-iz-slov/story.md) — история о разговоре по очереди, понятном знаке «я тоже хочу сказать» и различии между интересной новостью и срочным сообщением; 17 сцен, русское издание.

- [«Мышонок Тим и большая зимняя горка»](generated/mishonok-tim-i-bolshaya-zimnyaya-gorka/story.md) — зимнее путешествие от короткой платной горки в Белграде к сибирским склонам без счётчика спусков, снежкам и чаю из термоса; 17 сцен, русское издание.

- [«Мышонок Тим и день ремонта»](generated/mishonok-tim-i-den-remonta/story.md) — история о бережном обращении с вещами, времени и семейных расходах; 17 сцен и издания RUS/ENG/SRB.

- [«Мышонок Тим и пирог по-своему»](generated/mishonok-tim-i-pirog-po-svoemu/story.md) — история о том, что настоящая помощь начинается с умения слушать и согласовывать свои идеи; 17 сцен и издания RUS/ENG/SRB.

- [«Мышонок Тим и полиция чистых комнат»](generated/mishonok-tim-i-politsiya-chistyh-komnat/story.md) — одна сказка с русским, английским и [сербским](generated/mishonok-tim-i-politsiya-chistyh-komnat/editions/sr/story.md) изданиями; каждое имеет собственные EPUB3/PDF в Releases.

- [«Мышонок Тим говнюшничает»](generated/mishonok-tim-govnyushnichaet/story.md) — история о маленьких обязательных делах и времени для игры: 17 сцен и издания RUS/ENG/SRB.

- «Мышонок Тим. Лили надевает всё сразу!» — завершённая иллюстрированная книга, 17 сцен и издания RUS/ENG/SRB.
- «Мышонок Тим. Лили и зимнее солнышко» — история об одежде не по погоде, 16 сцен и издания RUS/ENG/SRB.

- «Мышонок Тим опять уронил прод» — взрослая айтишная пародия, 17 сцен и издания RUS/ENG/SRB.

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

Оба сборщика получают каталог конкретного издания и читают находящийся в нём `book.json`. Первое проверенное издание может находиться в корне `generated/<story-id>/`, а последующие переводы — в `generated/<story-id>/editions/<locale>/`. Поле `source_root: "../.."` позволяет переводам использовать общие мастер-иллюстрации канонической сказки без копирования PNG. В публикационные файлы попадают оптимизированные JPEG-производные. Во всех `book.json` автором указан Андрей Тумаков; имя записывается в метаданные и на титульную страницу EPUB/PDF.

## Автоматическая сборка

GitHub Actions анализирует Git diff, находит изменённые канонические каталоги `generated/<story-id>/` и формирует отдельный matrix job для каждого зарегистрированного в `site.json` языкового издания. Для каждого издания при push в основную ветку публикуется отдельный GitHub Release с двумя прямыми файлами: EPUB и PDF, без ZIP. Новая сказка и новый перевод обнаруживаются автоматически. PR только проверяются.

Ручной запуск `workflow_dispatch` или push тега `books-*` пересобирает все сказки. Подробности: [docs/build-pipeline.md](docs/build-pipeline.md).

После успешного завершения сборочного workflow запускается публикация GitHub Pages. Генератор `site/generate.py` сам находит все `generated/*/site.json`, создаёт ровно одну карточку и одну страницу на сказку, оптимизированные WebP-обложки и полную HTML-читалку со всеми сценами, абзацами и иллюстрациями. Для сюжетных изображений создаются адаптивные версии 760 и 1200 px с ленивой загрузкой. Интерфейс публикуется на русском, английском и сербском языках; переключатель RUS / ENG / SRB сохраняет открытую сказку и показывает соответствующее готовое издание, а при отсутствии перевода явно обозначает язык доступного текста. На странице также перечислены все реально существующие издания, и для каждого подставляются собственные EPUB/PDF из Releases.

```bash
python site/generate.py --fetch-releases
python site/check_site.py _site
python -m http.server 8000 --directory _site
```

Материалы витрины хранятся рядом с исходниками каждой сказки в обязательном `site.json`: стабильный id, общая обложка, автор, аудитория, порядок, локализованные названия и описания для RUS/ENG/SRB и перечень готовых изданий. Полная схема: [.skills/tim-story-production/references/site-json-schema.md](.skills/tim-story-production/references/site-json-schema.md). Локализация карточки не означает, что книга уже переведена: в `editions` добавляются только фактически подготовленные и проверенные версии.

## Как добавить новую сказку

1. Прочитать [AGENTS.md](AGENTS.md), [литературный анализ](docs/literary-analysis.md) и локальный skill [.skills/tim-story-production/](.skills/tim-story-production/SKILL.md).
2. Создать отдельную каноническую директорию `generated/<story-id>/`. Не создавать отдельный верхнеуровневый каталог для перевода той же сказки.
3. Подготовить текст, раскадровку, визуальный якорь персонажей и иллюстрации.
4. Добавить финальный `book.json` с автором `Андрей Тумаков`, а также `site.json` с общей обложкой и локализованными материалами карточки на всех поддерживаемых языках сайта.
5. Собрать и проверить EPUB/PDF первого издания. Когда перевод будет готов, поместить его в `editions/<locale>/` и зарегистрировать в том же `site.json`.
6. Проверить соответствие сцен иллюстрациям и обновить [реестр артефактов](docs/artifact-registry.md).

## Документация

- [Литературный анализ корпуса](docs/literary-analysis.md)
- [Сборка сказок в GitHub Actions](docs/build-pipeline.md)
- [Реестр аналитики и артефактов ИИ](docs/artifact-registry.md)
- [Правила работы агентов](AGENTS.md)

## Статус и права

Проект исследовательский и неофициальный. Он не является официальным продолжением серии и не заявляет авторство оригинальных произведений. Права на исходные книги, персонажей и иллюстрации принадлежат их правообладателям.
