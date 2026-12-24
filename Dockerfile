FROM python:3.14-slim

WORKDIR /app

RUN pip install --no-cache-dir uv==0.13.1

# создадим непривилегированного пользака (чтобы не запускать app от root-а)
RUN useradd --create-home app

# сначала только описание зависимостей: слой с ними пересобирается лишь при изменении lock-файла
COPY pyproject.toml uv.lock README.md .python-version ./

# зависимости продолжаем ставить от root
RUN uv sync --locked --no-dev --no-install-project

# код приложения, миграции и настройки Alembic
COPY src/ src/
COPY migrations/ migrations/
COPY alembic.ini ./

# только нужные для прогноза модели и CSV
COPY models/sales_count.pickle models/price_median.pickle models/
COPY dataset/data/borough-month-eda.csv dataset/data/

# ставим сам пакет lpdf поверх уже установленных зависимостей
RUN uv sync --locked --no-dev

# для запуска uvicorn из созданного окружения
ENV PATH="/app/.venv/bin:$PATH"

# запуск приклада от непривилегированного пользака
USER app

EXPOSE 8000

# запускаем uvicorn
CMD ["uvicorn", "lpdf.main:app", "--host", "0.0.0.0", "--port", "8000"]
