import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# URL базы данных берется из переменной окружения или используется SQLite по умолчанию
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./sprint_planner.db")

# Для PostgreSQL используем новый драйвер psycopg (v3) вместо psycopg2
# psycopg2 не собирается в Docker для Python 3.13 без системных библиотек
if DATABASE_URL.startswith("postgresql"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

# Для SQLite нужен специальный параметр
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Генератор сессии БД для FastAPI Depends."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()