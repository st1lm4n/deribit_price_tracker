# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Копируем requirements.txt
COPY requirements.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем исходный код
COPY . .

# Создаем пользователя для безопасности
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Создаем директорию для логов
RUN mkdir -p /app/logs && chmod 755 /app/logs

# Команда для запуска приложения по умолчанию
CMD ["sh", "-c", "sleep 5 && python init_db.py && uvicorn app.main:app --host 0.0.0.0 --port 8000"]