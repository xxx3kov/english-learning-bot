from sqlalchemy.orm import Session
from .models import User, UserWord, CommonWord
from logger import logger


class UserRepository:
    """Репозиторий для работы с пользователями"""

    def __init__(self, session: Session):
        self.session = session

    def get_by_telegram_id(self, telegram_id: int):
        """Поиск пользователя по telegram_id"""
        return self.session.query(User).filter(
            User.telegram_id == telegram_id).first()

    def create(self, telegram_id: int):
        """Создание нового пользователя"""
        try:
            user = User(telegram_id=telegram_id)
            self.session.add(user)
            self.session.commit()
            return user
        except Exception as e:
            self.session.rollback()
            logger.error(f"Ошибка репозитория при создании пользователя {e}")
            return None

    def get_or_create(self, telegram_id: int):
        """Найти или создать пользователя"""
        user = self.get_by_telegram_id(telegram_id)
        if user is None:
            user = self.create(telegram_id)
        return user


class WordRepository:
    """Репозиторий для работы со словами"""

    def __init__(self, session: Session):
        self.session = session

    def add_personal_word(self, user_id: int, russian: str, english: str):
        """Добавление персонального слова пользователю"""
        try:
            new_word = UserWord(
                target_word=russian, translate_word=english, user_id=user_id
            )
            self.session.add(new_word)
            self.session.commit()
            return new_word
        except Exception as e:
            self.session.rollback()
            logger.error(
                f"Ошибка репозитория при добавлении персонального слова {e}")
            return None

    def get_all_common_words(self):
        """Получение всех общих слов"""
        return self.session.query(CommonWord).all()

    def get_user_personal_words(self, user_id: int):
        """Получение персонального слова конкретного пользователя"""
        return self.session.query(UserWord).filter(
            UserWord.user_id == user_id).all()

    def get_words_for_user(self, user_id: int):
        """Получение всех слов для пользователя"""
        common_words = self.get_all_common_words()
        user_words = self.get_user_personal_words(user_id)
        return {"common_words": common_words, "user_words": user_words}

    def delete_personal_word(self, word_id: int, user_id: int):
        """Удаление персонального слова"""
        try:
            word = (
                self.session.query(UserWord)
                .filter(UserWord.id == word_id, UserWord.user_id == user_id)
                .first()
            )
            if word:
                self.session.delete(word)
                self.session.commit()
                return True
            return False
        except Exception as e:
            self.session.rollback()
            logger.error(f"Ошибка репозитория при удалении слова {e}")
            return False
