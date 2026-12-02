# Используем официальный образ Python 3.13 в минимальной версии (slim)
FROM python:3.13-slim

# Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# Копируем файл зависимостей
COPY requirements.txt .

# Устанавливаем зависимости
# --no-cache-dir уменьшает размер образа, не сохраняя кэш pip
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple/ --default-timeout=100 -r requirements.txt

# Копируем весь код backend в контейнер
COPY . .

# Открываем порт 8000 (на этом порту работает FastAPI)
EXPOSE 8000

# Команда запуска приложения
# uvicorn — это сервер для FastAPI
# --host 0.0.0.0 означает, что сервер слушает все сетевые интерфейсы (важно для Docker)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]