FROM python:3.14-slim

WORKDIR /app

RUN pip install --no-cache-dir uv==0.13.1

COPY . .

RUN uv sync --locked --no-dev

# для запуска uvicorn из созданного окружения
ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000

# запускаем uvicorn
CMD ["uvicorn", "lpdf.main:app", "--host", "0.0.0.0", "--port", "8000"]
