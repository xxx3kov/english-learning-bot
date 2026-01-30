from database.repository import WordRepository
import random


class QuizService:
    """
    Сервис для генерации вопросов викторины.

    Использует WordRepository для доступа к словам
    и создает вопросы с 4 вариантами ответов.
    """

    def __init__(self, word_repository: WordRepository):
        self.word_repository = word_repository

    def generate_question(self, user_id) -> dict:
        """
        Сгенерировать вопрос с 4 вариантами ответа.
        """
        words = self.word_repository.get_words_for_user(user_id)
        all_words = words.get("common_words", []) + words.get("user_words", [])
        if all_words:
            selected_word = random.choice(all_words)
            russian_word = selected_word.target_word
            correct_answer = selected_word.translate_word
            all_english_word = [
                word.translate_word
                for word in all_words
                if word.translate_word != correct_answer
            ]
            random_english = random.sample(all_english_word, 3)
            variants = random_english + [correct_answer]
            random.shuffle(variants)
            question_text = f"Перевод слова '{russian_word}'?"
            return {
                "question": question_text,
                "correct_answer": correct_answer,
                "options": variants,
            }
