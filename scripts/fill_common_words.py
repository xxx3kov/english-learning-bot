from database import SessionLocal, CommonWord
from sqlalchemy.exc import IntegrityError
from logger import logger

COMMON_WORDS = [
    ("красный", "red"),
    ("синий", "blue"),
    ("желтый", "yellow"),
    ("зеленый", "green"),
    ("оранжевый", "orange"),
    ("фиолетовый", "purple"),
    ("белый", "white"),
    ("черный", "black"),
    ("голубой", "cyan"),
    ("розовый", "pink"),
    ("серый", "gray"),
    ("бирюзовый", "turquoise"),
    ("коричневый", "brown"),
    ("серебристый", "silver"),
    ("золотой", "gold"),
    ("пурпурный", "violet"),
    ("бежевый", "beige"),
    ("мятный", "mint"),
    ("лимонный", "lemon"),
    ("пепельный", "ebony"),
    ("Я", "I"),
    ("ты", "you"),
    ("он", "he"),
    ("она", "she"),
    ("они", "they"),
    ("мы", "we"),
    ("вы", "you"),
    ("оно", "it"),
    ("что", "what"),
    ("где", "where"),
    ("когда", "when"),
    ("как", "how"),
    ("кто", "who"),
    ("какой", "which"),
    ("почему", "why"),
    ("зачем", "why"),
    ("откуда", "from where"),
    ("куда", "to where"),
]


def fill_common_words():
    session = SessionLocal()
    added_count = 0  # счетчик добавленных слов

    for russian, english in COMMON_WORDS:
        try:
            word = CommonWord(target_word=russian, translate_word=english)
            session.add(word)
            session.commit()
            added_count += 1
        except IntegrityError as e:
            session.rollback()
            logger.error(f"Ошибка добавления общих слов {e}")
            continue

    session.close()
    logger.info(f"Добавлено {added_count} новых слов")
