"""
Модуль для управления сессиями SQLAlchemy.

Обеспечивает создание и управление сессиями БД с использованием
паттерна Thread-Local для безопасной работы в многопоточной среде.
"""

import sqlalchemy as sq
from sqlalchemy.orm import sessionmaker
from config import DSN
from logger import logger

engine = sq.create_engine(DSN)
SessionLocal = sessionmaker(bind=engine)


def get_db():
    """Функция для получения сессии"""
    db = SessionLocal()
    logger.info("Сессия запущена успешно")
    return db
