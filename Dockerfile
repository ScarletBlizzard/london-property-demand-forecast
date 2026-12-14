FROM python:3.14-slim

WORKDIR /app

RUN pip install --no-cache-dir uv==0.13.1

COPY . .

# депсы продолжаем ставить от root. Потому что не хочется проблем
RUN uv sync --locked --no-dev

# создадим непривилегированного пользака (чтобы не запускать app от root-а)
RUN useradd --create-home app

# для запуска uvicorn из созданного окружения
ENV PATH="/app/.venv/bin:$PATH"

# запуск приклада от непривилегированного пользака
USER app

EXPOSE 8000

# запускаем uvicorn
CMD ["uvicorn", "lpdf.main:app", "--host", "0.0.0.0", "--port", "8000"]
