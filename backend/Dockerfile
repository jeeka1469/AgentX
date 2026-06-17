FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml ./
RUN pip install "setuptools<70.0.0" poetry && poetry config virtualenvs.create false && poetry install --only main --no-root
COPY ./backend /app/backend
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
