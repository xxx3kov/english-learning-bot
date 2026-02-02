import sqlalchemy as sq
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class User(Base):
    """
    Таблица пользователей бота
    """

    __tablename__ = "users"
    id = sq.Column(sq.Integer, primary_key=True)
    telegram_id = sq.Column(sq.BigInteger, unique=True, nullable=False)
    personal_words = relationship("UserWord", backref="user")


class CommonWord(Base):
    """
    Таблица общих слов
    """

    __tablename__ = "common_words"
    id = sq.Column(sq.Integer, primary_key=True)
    target_word = sq.Column(sq.String(50), unique=True, nullable=False)
    translate_word = sq.Column(sq.String(50), nullable=False)


class UserWord(Base):
    """
    Таблица слов пользователя
    """

    __tablename__ = "user_words"
    id = sq.Column(sq.Integer, primary_key=True)
    target_word = sq.Column(sq.String(50), nullable=False, unique=True)
    translate_word = sq.Column(sq.String(50), nullable=False, unique=True)
    user_id = sq.Column(
        sq.Integer,
        sq.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
