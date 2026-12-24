<h1 align="center">🏙️ Предсказание общего спроса на недвижимость в районах Лондона</h1>
<p align="center">Годовой проект магистратуры «Искусственный интеллект» · НИУ ВШЭ, ФКН</p>

<p align="center">
  <img src="https://img.shields.io/badge/HSE-AI_Masters-002d6a" alt="HSE AI">
  <img src="https://img.shields.io/badge/team-106-1f6feb" alt="Команда 106">
  <img src="https://img.shields.io/badge/task-regression-8957e5" alt="Регрессия">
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
- [x] **Сервис FastAPI** — FastAPI + Pydantic + SQLAlchemy + Alembic + JWT

> План уточняется по мере прохождения чекпоинтов.

## 📅 Чекпоинты

| № | Срок | Содержание | Статус |
| :-: | --- | --- | :-: |
| 1 | 6 октября 23:59 | Установочный (создание репозитория, чата команды, знакомство с куратором и согласование плана работы) | ✅ |
| 2 | 10 ноября 23:59 | Разведочный анализ и практическая ценность проекта | ✅ |
| 3 | 10 декабря 23:59 | Линейные ML-модели | ✅ |
| 4 | 20 декабря 23:59 | Сервис FastAPI | ✅ |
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
│   ├── main.py                              # создание FastAPI приклада с роутами
│   ├── middleware.py                        # замер времени ответа и запись вызовов для /stats
│   ├── routes/                              # роуты
│   │   ├── predictions.py                   # расчет и сохранение прогноза
│   │   ├── history.py                       # история прогнозов пользователей, удаление истории
│   │   ├── users.py                         # авторизация, логин
│   │   └── system.py                        # /info, /models, /health, /stats
│   ├── schemas/                             # Pydantic-схемы запросов и ответов
│   │   ├── predictions.py                   # прогноза и результаты
│   │   ├── history.py                       # история прогнозов
│   │   ├── users.py                         # пользователи
│   │   ├── system.py                        # информация о моделях и статус сервиса
│   │   └── stats.py                         # статистика вызовов и квантили времени ответа
│   ├── services/                            # бизнес-логика
│   │   ├── forecaster.py                    # загрузка моделей, хеши файлов моделей и прогноз по району
│   │   └── stats.py                         # запись вызовов и расчёт статистики для /stats
│   ├── database/                            # работа с PostgreSQL через ORM (SQLAlchemy)
│   │   ├── session.py                       # фабрика сессий и get_session
│   │   └── models/                          # ORM-модели
│   │       ├── __init__.py                  # экспорт моделей и регистрация в Base.metadata
│   │       ├── base.py                      # это база
│   │       ├── history.py                   # параметры, результаты и владелец прогноза
│   │       ├── request_log.py               # вызовы API: маршрут, статус, время ответа
│   │       └── user.py                      # пользователь и хеш пароля
│   └── security/                            # безопасность
│       ├── passwords.py                     # хеширование и проверка паролей
│       └── jwt.py                           # JWT и определение текущего пользователя
├── migrations/                              # миграции схемы БД с Alembic
│   ├── env.py                               # подключение к БД и метаданным ORM
│   ├── script.py.mako                       # шаблон новой миграции
│   └── versions/                            # миграции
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
├── tests/                                   # тесты (pytest)
│   ├── conftest.py                          # тестовая SQLite-БД, HTTP-клиент, поддельный Forecaster
│   ├── test_forecaster.py                   # прогноз на данных и моделях проекта
│   ├── test_security.py                     # JWT-токены и current_user
│   ├── test_users.py                        # /users, /login, /me
│   ├── test_predictions.py                  # /forward
│   ├── test_history.py                      # /history: выборка, удаление, доступ к чужим записям
│   ├── test_stats.py                        # подсчёт статистики вызовов
│   └── test_system.py                       # /health, /info, /models, /stats
├── models/                                  # выбранные регрессии из ML.ipynb
│   ├── sales_count.pickle                   # модель количества сделок
│   └── price_median.pickle                  # модель медианной цены
├── notebooks/                               # ноутбуки ipynb
│   ├── EDA.ipynb                            # разведочный анализ
│   └── ML.ipynb                             # первые ML-модели: линейная регрессия для числа продаж и цены
├── docs/                                    # документы проекта
│   ├── practical-value.md                   # практическая ценность проекта (md)
│   └── practical-value.pdf                  # то же в pdf
├── Dockerfile                               # образ API-приклада и запуск Uvicorn
├── compose.yaml                             # API, PostgreSQL
├── .dockerignore                            # исключения при сборке Docker-образа
├── .env.example                             # шаблон переменных окружения
├── alembic.ini                              # настройки Alembic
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


## Тесты и проверка типов

```bash
uv run pytest     # все тесты
uv run mypy       # проверка типов src/ и tests/ (настройки — [tool.mypy] в pyproject.toml)
uv run ruff check .
```

Для тестов не нужны ни Docker, ни PostgreSQL, ни `.env`:

- каждый тест получает новую SQLite-БД во временном файле (драйвер `aiosqlite`),
  таблицы создаются по моделям SQLAlchemy, миграции Alembic не запускаются;
- `DATABASE_URL` и `JWT_SECRET` задаются в `tests/conftest.py` и перекрывают значения
  из окружения, так что тесты не подключатся к настоящей БД;
- в тестах API настоящий `Forecaster` заменён на `FakeForecaster` с фиксированными
  значениями. Прогноз на реальных моделях и CSV проверяет только `test_forecaster.py`.

Ограничение SQLite: часовой пояс у дат не хранится, поэтому фильтр `/stats?since=`
проверяется только с датами в UTC.

## Запуск сервиса через Docker Compose

Нужны Docker с Compose v2 (например, Docker Desktop) и свободный порт 8000.
Все команды ниже выполняются из корня репозитория `london-property-demand-forecast`,
где лежит `compose.yaml`. Модели и CSV уже находятся в репозитории: для запуска API
не нужно повторно обучать модели или подключаться к БД первичных данных.

### 1. Настроить окружение

При первом запуске создай `.env` из шаблона:

```bash
cp .env.example .env
```

Если `.env` уже заполнен, используй его, не копируй шаблон поверх.
Сгенерируй два значения:

```bash
openssl rand -hex 24  # значение для POSTGRES_PASSWORD
openssl rand -hex 32  # значение для JWT_SECRET
```

В `.env` замени `EXAMPLE_PASSWORD` в `POSTGRES_PASSWORD` и `EXAMPLE_JWT` в
`JWT_SECRET` полученными значениями. Настоящие секреты хранятся только в `.env`,
который исключён из Git и Docker-образа.

`DATABASE_URL` для API Compose задаёт сам: PostgreSQL доступна по имени `db`
внутри сети контейнеров. Значение `DATABASE_URL` из `.env` используется только
при запуске Python или Alembic на хосте.

### 2. Запустить БД, применить миграции и запустить API

```bash
# Запустить PostgreSQL и дождаться готовности.
docker compose up -d --wait db

# Собрать образ API и применить готовые миграции к БД.
docker compose run --rm api alembic upgrade head

# Запустить API в фоне.
docker compose up -d api

# Проверить состояние контейнеров.
docker compose ps
```

В списке контейнеров ожидаем `db` со статусом `healthy` и запущенный `api`.
В системе два сервиса: FastAPI и PostgreSQL. Команда `run --rm` запускает
одноразовый контейнер API для миграций и удаляет его после выполнения команды.
Генерировать новые миграции для первого запуска не требуется.

Проверка готовности сервиса:

```bash
curl --fail --retry 10 --retry-connrefused --retry-delay 1 \
  http://localhost:8000/health
```

Ожидаемый ответ — HTTP `200` и `{"status":"ok"}`. При недоступной БД `/health`
возвращает `503`. Если API не запустился, посмотри `docker compose logs --tail=50 api`.

### 3. Открыть Swagger UI

- [Swagger UI — /docs](http://localhost:8000/docs)
- [OpenAPI-схема — /openapi.json](http://localhost:8000/openapi.json)
- [Информация о моделях и их хешах — /info](http://localhost:8000/info)
- [Версии и файлы моделей — /models](http://localhost:8000/models)
- [Проверка готовности — /health](http://localhost:8000/health)
- [Статистика вызовов и квантили времени ответа — /stats](http://localhost:8000/stats)

Для работы через Swagger сначала создай пользователя в `POST /users`. Затем
нажми **Authorize**, введи email в поле `username`, пароль в `password` и нажми
**Authorize → Close**. Swagger получит JWT через `/login` и будет передавать его
в защищённые запросы. Поля `client_id`, `client_secret` и `scope` заполнять не нужно.

## Пример запросов curl

Для примера нужны `curl` и Python 3: Python используется только для извлечения
токена из JSON-ответа. Сервис при этом работает в контейнерах.

### 1. Зарегистрировать пользователя

```bash
curl --fail-with-body -i -X POST http://localhost:8000/users \
  -H 'Content-Type: application/json' \
  -d '{"email":"demo@example.com","name":"Demo","password":"study-password"}'
```

Ожидаем `201` и JSON с `id`, `email`, `name`. Если такой пользователь уже создан,
сервер вернёт `409`: повторять регистрацию не нужно, переходи к входу с его паролем.
Учётные данные выше демонстрационные — для своего пользователя задай другие.

### 2. Получить JWT

```bash
TOKEN=$(curl --fail-with-body -sS -X POST http://localhost:8000/login \
  --data-urlencode 'username=demo@example.com' \
  --data-urlencode 'password=study-password' \
  | python3 -c 'import json, sys; print(json.load(sys.stdin)["access_token"])')
```

`/login` принимает форму, а не JSON. В переменную `TOKEN` записывается
`access_token` из успешного ответа `200`. Токен действует 30 минут; после истечения
срока повтори команду входа. При неверном email или пароле сервер возвращает `401`.

### 3. Получить прогноз

```bash
curl --fail-with-body -i -X POST http://localhost:8000/forward \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"borough":"Barnet","months":3}'
```

Ожидаем `201` и JSON с полями `id`, `borough`, `months`, `points`.
В `points` будет три элемента с полями `month`, `sales_count` (ожидаемое число продаж)
и `price_median` (медианная цена в GBP). Результат сохраняется в личную историю.
Горизонт `months` — целое число от 1 до 24, по умолчанию 6.

Прогноз начинается после последнего месяца CSV, а не текущей даты.
Внешние признаки остаются на последнем доступном уровне; после шестого месяца
в лаги попадают предыдущие прогнозы модели.

### 4. Посмотреть личную историю

```bash
curl --fail-with-body \
  'http://localhost:8000/history?borough=Barnet&limit=2&offset=0' \
  -H "Authorization: Bearer $TOKEN"
```

Ожидаем `200` и список своих записей от новых к старым. `borough` — необязательный
фильтр по району, `limit` — размер страницы (1–100, по умолчанию 20), `offset` —
число пропускаемых записей (от 0).

### 5. Очистить историю

```bash
curl --fail-with-body -X DELETE \
  'http://localhost:8000/history?borough=Barnet' \
  -H "Authorization: Bearer $TOKEN"
```

Ожидаем `200` и `{"deleted": N}` — число удалённых записей. Без `borough` удаляется
вся личная история. Одну запись удаляет `DELETE /history/{id}` (ответ `204`).

### 6. Статистика вызовов

```bash
curl --fail-with-body 'http://localhost:8000/stats'
```

Ожидаем `200`: в `total` — общее число вызовов, ошибок (статус ≥ 400), среднее
и квантили p50/p95/p99 времени ответа в мс; в `routes` — то же по каждому маршруту.
Необязательный параметр `since` (например, `?since=2026-12-01T00:00:00Z`)
ограничивает период. Служебные `/docs`, `/openapi.json`, `/health` и `/stats`
не учитываются. Маршрут публичный — персональных данных в статистике нет.

Без действующего JWT защищённые маршруты возвращают `401`. Чтение или удаление
чужой записи по ID возвращает `403`, несуществующей — `404`. Неверные параметры запроса дают `422`.

## Управление контейнерами

```bash
docker compose ps                         # состояние контейнеров
docker compose logs --tail=50 api         # последние логи API
docker compose up -d --build api          # пересборка и запуск API после изменения кода
docker compose down                       # остановка с сохранением данных БД
docker compose up -d                      # повторный запуск без пересборки
```

PostgreSQL хранит данные в именованном томе `pgdata`. Пользователи, история
и применённые миграции сохраняются после `docker compose down`.
Команда `docker compose down -v` удаляет том вместе со всеми данными.
`POSTGRES_PASSWORD` задаётся при создании БД: изменение `.env` само по себе
не меняет пароль уже существующей БД.

Посмотреть структуру таблицы истории:

```bash
docker compose exec db psql -U lpdf -d lpdf -c '\d history'
```

## Разработка

### Миграции Alembic через Compose

После изменения ORM-моделей создай новую миграцию. Каталог подключается с хоста,
чтобы сгенерированный файл сохранился в репозитории:

```bash
docker compose run --build --rm \
  -v "$PWD/migrations:/app/migrations" \
  api alembic revision --autogenerate -m "MIGRATION MESSAGE"
```

Прочитай сгенерированные `upgrade()` и `downgrade()` перед применением.
Например, переименование таблицы нужно оформить через `op.rename_table()`,
а не удаление и повторное создание таблицы.

```bash
docker compose run --build --rm api alembic upgrade head
docker compose up -d api
docker compose exec api alembic check
```

Последняя команда проверяет соответствие БД ORM-моделям. Ожидаемый результат:
`No new upgrade operations detected.` Окружение Alembic уже настроено в репозитории,
повторно выполнять `alembic init` не требуется.

### Локальные PostgreSQL и Uvicorn

Для локального запуска Python используется отдельная PostgreSQL в контейнере
`lpdf-db`. БД Compose остаётся отдельной; её порт на хост не опубликован.
Освободи порт 8000, остановив API Compose:

```bash
docker compose stop api
```

При первом создании локальной БД замени `EXAMPLE_PASSWORD` в команде ниже своим
паролем и укажи тот же пароль в локальном `DATABASE_URL` файла `.env`:

```dotenv
DATABASE_URL=postgresql+asyncpg://lpdf:EXAMPLE_PASSWORD@localhost:5432/lpdf
```

Для пароля из `openssl rand -hex 24` URL-кодирование не требуется.

```bash
docker run -d \
  --name lpdf-db \
  -e POSTGRES_USER=lpdf \
  -e POSTGRES_PASSWORD=EXAMPLE_PASSWORD \
  -e POSTGRES_DB=lpdf \
  -p 127.0.0.1:5432:5432 \
  -v lpdf-pgdata:/var/lib/postgresql/data \
  postgres:16
```

Если контейнер уже создан, используй `docker start lpdf-db` вместо `docker run`.
После готовности PostgreSQL установи зависимости, примени миграции и запусти API:

```bash
uv sync
uv run --env-file .env alembic upgrade head
uv run uvicorn lpdf.main:app --reload --env-file .env
```

Для этого запуска `.env` должен содержать и `JWT_SECRET`.
Проверить таблицы и остановить локальную БД:

```bash
docker exec -it lpdf-db psql -U lpdf -d lpdf -c '\dt'
docker stop lpdf-db
```

Чтобы вернуться к API в Compose, останови локальный Uvicorn через Ctrl+C и выполни
`docker compose up -d api`.

## 🤝 Процесс разработки

- Основная ветка для разработки — `dev`, в `main` мержим к чекпоинтам.
- Изменения вливаются через Pull Request с ревью команды (хотя бы 1 апрув и отсутствие замечаний).
- Ответственность за мерж своего Pull Request на его авторе.
- Перед коммитом обязательно пройти [проверки pre-commit](#-проверки-перед-коммитом)
