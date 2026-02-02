from database.models import Base
from database.session import engine
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))


def create_tables():
    """Создать все таблицы в БД"""
    # Base.metadata.drop_all(engine)  # удалить все таблицы, удаляется при
    # каждом запуске, если не закомментировать
    print("Таблицы удалены")
    Base.metadata.create_all(engine)
    print(f"Созданы таблицы: {list(Base.metadata.tables.keys())}")


if __name__ == "__main__":
    create_tables()
