<h1 align="center">🏙️ Предсказание общего спроса на недвижимость в районах Лондона</h1>
<p align="center">Годовой проект магистратуры «Искусственный интеллект» · НИУ ВШЭ, ФКН</p>

<p align="center">
  <img src="https://img.shields.io/badge/HSE-AI_Masters-002d6a" alt="HSE AI">
  <img src="https://img.shields.io/badge/team-106-1f6feb" alt="Команда 106">
  <img src="https://img.shields.io/badge/task-regression-8957e5" alt="Регрессия">
  <img src="https://img.shields.io/badge/checkpoint-1%2F7-yellow" alt="Чекпоинт 1">
</p>

---

## 📌 О проекте

Спрос на недвижимость — ключевой индикатор состояния экономики и основной фактор, определяющий
динамику цен и инвестиционную привлекательность рынка. Точный прогноз спроса позволяет
регуляторам, инвесторам и девелоперам принимать обоснованные решения по планированию
строительства, инвестициям и управлению рисками.

Мы решаем **задачу регрессии**: предсказать число продаж жилья в **районах Лондона**
за месяц. Дополнительная задача — прогноз медианной цены продажи.

| | |
| --- | --- |
| **Регион исследования** | Районы Лондона, Великобритания |
| **Тип задачи** | Регрессия (ML → DL) |
| **Целевые переменные** | Число продаж жилья за месяц; медианная цена продажи |
| **Признаки** | Район и календарь, PTAL, преступность, характеристики жилья, ставка Банка Англии, средняя зарплата, население, лаги продаж и цены, флаги изменений налога на покупку жилья (SDLT) |

## 👥 Команда 106

| Роль | ФИО | Telegram |
| --- | --- | --- |
| 🎓 Куратор | Махров Иван | [@MakhrovIvan](https://t.me/MakhrovIvan) |
| 💻 Участник | Сушков Максим Эдуардович | [@scarletblizzard](https://t.me/scarletblizzard) |
| 💻 Участник | Лебедев Владимир Андреевич | [@vladimir_lebedevfb](https://t.me/vladimir_lebedevfb) |
| 💻 Участник | Макаров Кирилл Викторович | [@overcoded](https://t.me/overcoded) |
| 💻 Участник | Овчинников Петр Антонович | [@kamiloty](https://t.me/kamiloty) |

## 🗺️ План работы

- [x] **Сбор первичных данных** из [источников](primary-data/README.md) в [БД первичных данных](primary-data/DB.md)
- [x] **Формирование итогового датасета** — компактный набор признаков для первых моделей
- [x] **Выбор целевых переменных** — число продаж жилья и медианная цена продажи
- [x] **Практическая ценность проекта** — описание практической ценности проекта в формате pdf
- [x] **Разведочный анализ данных** (EDA)
- [x] **ML: линейные модели** — линейная регрессия
- [ ] **Сервис** — FastAPI + Streamlit

> План уточняется по мере прохождения чекпоинтов.

## 📅 Чекпоинты

| № | Срок | Содержание | Статус |
| :-: | --- | --- | :-: |
| 1 | 6 октября 23:59 | Установочный (создание репозитория, чата команды, знакомство с куратором и согласование плана работы) | ✅ |
| 2 | 10 ноября 23:59 | Разведочный анализ и практическая ценность проекта | ✅ |
| 3 | 10 декабря 23:59 | Линейные ML-модели | ✅ |
| 4 | 20 декабря 23:59 | Сервис | ⬜ |
| 🛡️ | **Середина января** | **Промежуточная защита** | ⬜ |

> Чекпоинты уточняются по мере их анонса в общем чате годового проекта от академического руководителя.

## 🛠️ Стек

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikit-learn&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?logo=pytorch&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)

> Стек уточняется по мере прохождения чекпоинтов.

## ⚙️ Окружение

Зависимостями и виртуальным окружением управляет [uv](https://docs.astral.sh/uv/). Версия
Python зафиксирована в `.python-version`, точные версии пакетов — в `uv.lock`.

Установка uv (macOS и Linux):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh   # официальный установщик
wget -qO- https://astral.sh/uv/install.sh | sh    # если нет curl
brew install uv                                   # вариант для macOS
uv self update                                    # обновить uv (кроме установки через brew)
```

Сам Python ставить не нужно: `uv sync` скачает версию из `.python-version`.

Работа с окружением:

```bash
uv sync                      # создать .venv и поставить всё из uv.lock
uv sync --group notebooks    # + JupyterLab и ядро для исполнения ноутбуков
uv run jupyter lab           # открыть ноутбуки в браузере (после uv sync --group notebooks)
uv run <команда>             # запуск в окружении без активации .venv
uv add <пакет>               # добавить зависимость (сам обновит pyproject.toml и uv.lock)
uv remove <пакет>            # удалить зависимость (из pyproject.toml, uv.lock и .venv)
uv remove --group notebooks <пакет>   # удалить из группы, а не из основных зависимостей
```

Код проекта лежит в пакете `lpdf` и ставится в окружение editable-режимом, так что
`from lpdf... import ...` работает одинаково в ноутбуках, скриптах обучения и сервисе.

Ноутбуки можно открывать как в JupyterLab (`uv run jupyter lab`), так и плагином VS Code:
*Select Kernel* → *Python Environments* → `.venv`.
Ставить что-либо по подсказке VS Code не нужно — всё ставится через `uv add`, иначе
окружение разъедется с `uv.lock`.

## ✅ Проверки перед коммитом

Код проверяется [pre-commit](https://pre-commit.com): на `git commit` по изменённым файлам
прогоняются `ruff` (линтер и форматтер Python), `shellcheck` (загрузчики на bash) и набор
базовых проверок — лишние пробелы, перенос в конце файла, следы конфликтов, случайный
коммит большого файла. Список хуков — в `.pre-commit-config.yaml`.

> [!IMPORTANT]
> Хук живёт в `.git/`, с клоном он не приезжает. После `uv sync` его нужно поставить
> **один раз на каждой тачке**, иначе проверки будут молча не работать:

```bash
uv run pre-commit install                      # поставить git-хук (один раз на тачке)
uv run pre-commit autoupdate                   # обновить версии хуков
```

Прогнать проверки вручную, не делая коммит:

```bash
uv run pre-commit run --all-files              # по всему репозиторию
uv run pre-commit run                          # только по файлам из git add
uv run pre-commit run --files README.md        # по конкретным файлам
uv run pre-commit run ruff-format --all-files  # один хук по имени из конфига
uv run pre-commit run --all-files --show-diff-on-failure   # показать, что именно хук переписал
```

Если хук изменил файлы (например, убрал пробелы), коммит не создаётся: нужно проверить
правки, сделать `git add` и повторить `git commit`.

Линтер и форматтер можно вызвать напрямую — `uv run ruff check .`, `uv run ruff format .`.
Версия ruff при этом берётся из dev-группы `pyproject.toml`, а не из `rev` в
`.pre-commit-config.yaml`; сейчас они совпадают, но после `pre-commit autoupdate` могут разъехаться.

## 📂 Структура репозитория

```
london-property-demand-forecast/
├── src/lpdf/                                # код проекта
│   └── forecaster.py                        # сервис выполняющий прогноз по району
├── primary-data/                            # первичные данные
│   ├── loaders/                             # загрузчики из источников
│   │   └── <источник>/                      # имя источника в качестве имени загрузчика
│   │       └── README.md                    # инструкция как пользоваться загрузчиком
│   ├── README.md                            # источники данных
│   └── DB.md                                # БД первичных данных
├── dataset/                                 # итоговый датасет для EDA и моделей
│   ├── dataset.sql                          # запрос для формирования датасета из БД первичных данных
│   ├── export.sh                            # выгрузка датасета в CSV на основе запроса
│   ├── README.md                            # о формировании датасета из первичных данных
│   └── data/                                # выгрузки датасета
│       ├── borough-month.csv                # готовый датасет для EDA
│       ├── borough-month-eda.csv            # датасет после EDA: отобранные признаки, заполненные пропуски
│       └── borough-month-eda-scaled.csv     # то же, признаки стандартизованы — на нём обучаются модели
├── tests/                                   # unit-тесты
│   └── test_forecaster.py                   # тесты на данных и моделях проекта
├── models/                                  # выбранные регрессии из ML.ipynb
│   ├── sales_count.pickle                   # модель количества сделок
│   └── price_median.pickle                  # модель медианной цены
├── notebooks/                               # ноутбуки ipynb
│   ├── EDA.ipynb                            # разведочный анализ
│   └── ML.ipynb                             # первые ML-модели: линейная регрессия для числа продаж и цены
├── docs/                                    # документы проекта
│   ├── practical-value.md                   # практическая ценность проекта (md)
│   └── practical-value.pdf                  # то же в pdf
├── pyproject.toml                           # метаданные проекта и зависимости
├── .pre-commit-config.yaml                  # проверки перед коммитом
├── uv.lock                                  # зафиксированные версии пакетов
├── .python-version                          # версия Python для uv
├── .gitignore
└── README.md
```

> [!IMPORTANT]
> У каждого загрузчика свой `README.md` с инструкцией по запуску. В
> [списке источников](primary-data/README.md) — только описание данных и ссылка
> на эту инструкцию, чтобы он не разрастался по мере добавления источников.

## 🗃️ Данные

Первичные данные собираются в схему `primary` БД проекта — по одной таблице на источник,
максимально близко к исходному виду. Из них одним SELECT собирается CSV:
одна строка на район и месяц, на нём делается EDA и обучаются модели.

- 📖 [Список источников и права на их использование](primary-data/README.md)
- 🔌 [Подключение к БД первичных данных](primary-data/DB.md)
- 📊 [Итоговый датасет](dataset/README.md)

## Прогноз

После выполнения ML.ipynb можно загрузить выбранные модели из Python:

```python
from lpdf.services.forecaster import Forecaster

forecast = Forecaster()
print(forecast.predict("Barnet", months=6))
```

Метод возвращает таблицу с числом продаж и медианной ценой за каждый будущий месяц. Прогноз начинается после последнего месяца CSV. Можно передать 1, 3, 6 или 12 месяцев. Ставка и остальные внешние признаки остаются на последнем уровне, после шестого месяца в лаги попадают предыдущие прогнозы модели. Это тот же расчёт, что в конце ML.ipynb.

## Unit-тесты

```bash
uv run pytest
```

## Создание .env из example

```bash
cp .env.example .env
```

## Docker compose

Сборка, запуск и поднятие всего в фоне:

```bash
docker compose up -d --build
```

Сборка, запуск и поднятие только api-сервиса в фоне:

```bash
docker compose up -d --build api
```

Ревизия модели и БД в compose через "одноразовый контейнер":

```bash
docker compose run --build --rm \
  -v "$PWD/migrations:/app/migrations" \
  api alembic revision --autogenerate -m "MIGRATION MESSAGE"
```

Применить миграции:

```bash
docker compose run --build --rm api alembic upgrade head
```

Применить миграции к **чистой БД** после старта compose:

```bash
docker compose exec api alembic upgrade head
```

Проверить состояние:

```bash
docker compose ps
```

Выполнить psql к БД в compose:

```bash
docker compose exec db psql -U lpdf -d lpdf -c '\d forecasts'
```

Остановка:

```bash
docker compose down
```

Старт без пересборки:

```bash
docker compose up -d
```

## Swagger UI и OpenAPI-схема

После запуска контейнера:
- [Swagger UI](http://localhost:8000/docs)
- [OpenAPI схема](http://localhost:8000/openapi.json)

## Миграции с Alembic

Ревизия модели и БД для запуска генерации миграции:

```bash
uv run --env-file .env alembic revision --autogenerate -m "MIGRATION MESSAGE"
```

Применение миграции к БД:

```bash
uv run --env-file .env alembic upgrade head
```

Инициализация окружения миграций (не надо запускать - для инфо):

```bash
uv run alembic init -t async migrations
```

- migrations/env.py - отвечает за подключение к БД и доступ к описаниям таблиц

## JWT

Сгенерировать секрет:

```bash
openssl rand -hex 32
```

## Локальный запуск uvicorn

```bash
uv run uvicorn lpdf.main:app --reload --env-file .env
```

# Локальная БД вне compose

```bash
docker run -d \
  --name lpdf-db \
  -e POSTGRES_USER=lpdf \
  -e POSTGRES_PASSWORD=EXAMPLE_PWD \
  -e POSTGRES_DB=lpdf \
  -p 127.0.0.1:5432:5432 \
  -v lpdf-pgdata:/var/lib/postgresql/data \
  postgres:16
```

Старт:

```bash
docker start lpdf-db
```

Статус:

```bash
docker exec -it lpdf-db psql -U lpdf -d lpdf -c '\dt'
```

Стоп:

```bash
docker stop lpdf-db
```

## Docker

Сборка:

```bash
docker build -t lpdf-api .
```

Запуск:

```bash
docker run --rm --name lpdf-api -p 8000:8000 lpdf-api
```

## 🤝 Процесс разработки

- Основная ветка для разработки — `dev`, в `main` мержим к чекпоинтам.
- Изменения вливаются через Pull Request с ревью команды (хотя бы 1 апрув и отсутствие замечаний).
- Ответственность за мерж своего Pull Request на его авторе.
- Перед коммитом обязательно пройти [проверки pre-commit](#-проверки-перед-коммитом)
