import telebot
from config import TOKEN
from services import UserService, QuizService
from database import UserRepository, WordRepository
from database.session import SessionLocal
from telebot import types
from telebot.handler_backends import State, StatesGroup
from telebot import custom_filters
from logger import logger


class AddWordStates(StatesGroup):
    waiting_russian = State()
    waiting_english = State()


class DeleteStates(StatesGroup):
    waiting_choice = State()


class Command:
    ADD_WORD = "Добавить слово ➕"
    DELETE_WORD = "Удалить слово🔙"
    MAIN_MENU = "Главное меню"
    QUIZ = "Начать тест🧑‍💻"


class LearningBot:
    """Telegram бот для изучения английских слов."""

    def __init__(self):
        """Инициализация бота."""
        self.bot = telebot.TeleBot(TOKEN)  # type: ignore
        self.setup_handlers()
        self.user_questions = {}
        session = SessionLocal()
        user_repo = UserRepository(session)
        word_repo = WordRepository(session)
        self.user_service = UserService(user_repo)
        self.quiz_service = QuizService(word_repo)
        self.word_repo = word_repo

    def setup_handlers(self):
        """Регистрируем методы как обработчики"""
        self.bot.message_handler(commands=["start"])(self.welcome)
        self.bot.message_handler(commands=["help"])(self.hundle_help)
        self.bot.message_handler(func=lambda msg: msg.text == Command.QUIZ)(
            self.handle_quiz_start
        )
        self.bot.message_handler(
            func=lambda msg: msg.text == Command.MAIN_MENU)(
            self.handle_main_menu
        )
        self.bot.message_handler(
            func=lambda msg: msg.text == Command.ADD_WORD)(
            self.handle_add_start
        )
        self.bot.message_handler(
            func=lambda msg: msg.text == Command.DELETE_WORD)(
            self.handle_delete_start
        )
        self.bot.message_handler(state=AddWordStates.waiting_russian)(
            lambda msg: self.handle_russian_word(msg)
        )

        self.bot.message_handler(state=AddWordStates.waiting_english)(
            lambda msg: self.handle_english_word(msg)
        )
        self.bot.message_handler(state=DeleteStates.waiting_choice)(
            lambda msg: self.handle_delete_choice(msg)
        )
        self.bot.message_handler(
            func=lambda msg: msg.from_user.id in self.user_questions
        )(self.handle_answer)

        self.bot.add_custom_filter(custom_filters.StateFilter(self.bot))

    def _create_main_keyboard(self):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        btn_quiz = types.KeyboardButton(Command.QUIZ)
        btn_add = types.KeyboardButton(Command.ADD_WORD)
        btn_delete = types.KeyboardButton(Command.DELETE_WORD)

        markup.add(btn_quiz, btn_add, btn_delete)
        return markup

    def welcome(self, message):
        """Обработка команды /start"""

        welcome_text = """Привет! Я бот для изучения английских слов!

        Удачи в изучении!

        Помощь -> /help"""
        markup = self._create_main_keyboard()
        self.bot.send_message(
            message.chat.id,
            welcome_text,
            reply_markup=markup)

    def _create_quiz_keyboard(self, options):
        """Создать клавиатуру"""
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)

        answer_buttons = [types.KeyboardButton(option) for option in options]
        btn_main_menu = types.KeyboardButton(Command.MAIN_MENU)
        markup.add(*answer_buttons, btn_main_menu)

        return markup

    def handle_answer(self, message):
        """Обработка ответов"""
        telegram_id = message.from_user.id
        user_answer = message.text  # текст кнопки которую нажал пользователь
        logger.info(
            f"Получен ответ от пользователя {telegram_id}: '{user_answer}'")
        question_data = self.user_questions[telegram_id]["question"]
        correct_answer = question_data["correct_answer"]
        logger.debug(
            f"Правильный ответ: '{correct_answer}',"
            f"ответ пользователя: '{user_answer}'"
        )
        # Проверка ответа
        if user_answer == correct_answer:
            response = "✅ Правильно!"
            logger.info(f"Пользователь {telegram_id} ответил правильно")
        else:
            response = f"❌ Неправильно. Правильный ответ: {correct_answer}"
            logger.info(f"Пользователь {telegram_id} ответил неправильно")

        self.bot.send_message(message.chat.id, response)

        # Удаление вопроса (чтобы не отвечать дважды на один вопрос)
        del self.user_questions[telegram_id]

        markup = self._create_main_keyboard()
        self.bot.send_message(
            message.chat.id,
            "Что дальше?",
            reply_markup=markup,
        )

    def handle_quiz_start(self, message):
        """Обработка команды /qiez Начать тест"""
        telegram_id = message.from_user.id

        user = self.user_service.get_or_create_user(telegram_id)
        question = self.quiz_service.generate_question(user.id)

        self.user_questions[telegram_id] = {
            "question": question, "user_id": user.id}

        keyboard = self._create_quiz_keyboard(question["options"])
        self.bot.send_message(
            message.chat.id, question["question"], reply_markup=keyboard
        )

    def handle_add_start(self, message):
        """Начать процесс добавления слова"""
        self.bot.set_state(
            message.from_user.id,
            AddWordStates.waiting_russian, message.chat.id
        )
        self.bot.send_message(message.chat.id, "Введите русское слово:")

    def handle_russian_word(self, message):
        """Получить русское слово от пользователя"""
        with self.bot.retrieve_data(message.from_user.id,
                                    message.chat.id) as data:
            data["russian"] = message.text

        self.bot.set_state(
            message.from_user.id,
            AddWordStates.waiting_english, message.chat.id
        )

        self.bot.send_message(
            message.chat.id,
            f"Русское слово: {
                message.text}\nТеперь введите английский перевод:",
        )

    def handle_english_word(self, message):
        """Английский перевод"""
        # Получить русское слово
        with self.bot.retrieve_data(message.from_user.id,
                                    message.chat.id) as data:
            russian = data["russian"]
            english = message.text

            # Сохранить пользователя в БД
            telegram_id = message.from_user.id
            user = self.user_service.get_or_create_user(telegram_id)

            # Добавлние слова в персольные
            self.word_repo.add_personal_word(
                user_id=user.id, russian=russian, english=english
            )

            # Завершить состояние
            self.bot.delete_state(message.from_user.id, message.chat.id)
            logger.debug(
                f"Состояние FSM очищено для пользователя {telegram_id}")

            # Ответ пользователю, что слово добавлено
            markup = self._create_main_keyboard()
            self.bot.send_message(
                message.chat.id,
                f"✅ Слово добавлено: {russian} - {english}",
                reply_markup=markup,
            )

    def handle_delete_start(self, message):
        # 1. Получить слова пользователя
        user = self.user_service.get_or_create_user(message.from_user.id)
        user_words = self.word_repo.get_user_personal_words(user.id)

        # 2. Показать список
        if not user_words:
            self.bot.send_message(message.chat.id, "У вас пока нет своих слов")
            return

        word_list = "\n".join(
            [
                f"{i + 1}. {word.target_word} - {word.translate_word}"
                for i, word in enumerate(user_words)
            ]
        )
        self.bot.set_state(
            message.from_user.id, DeleteStates.waiting_choice, message.chat.id
        )
        # 3. Сохранить список в состоянии для удаления
        with self.bot.retrieve_data(message.from_user.id,
                                    message.chat.id) as data:
            data["user_words"] = user_words  # список объектов UserWord

        self.bot.send_message(
            message.chat.id,
            f"Ваши слова:\n{word_list}\n\nВведите номер слова для удаления:",
        )

    def handle_delete_choice(self, message):
        """Обработка выбора слова для удаления"""
        response = "❌ Неизвестная ошибка"
        markup = self._create_main_keyboard()
        try:
            logger.info(f"Удаление слов. Пользователь ввел: '{message.text}'")

            choice = int(message.text) - 1  # номер от пользователя

            with self.bot.retrieve_data(message.from_user.id,
                                        message.chat.id) as data:
                user_words = data["user_words"]
                if 0 <= choice < len(user_words):
                    word_to_delete = user_words[choice]

                    # Удалить слово
                    success = self.word_repo.delete_personal_word(
                        word_id=word_to_delete.id,
                        user_id=word_to_delete.user_id
                    )
                    logger.info(f"Результат удаления: {success}")

                    if success:
                        response = f"✅ Удалено: {
                            word_to_delete.target_word} - {
                            word_to_delete.translate_word}"
                    else:
                        response = "❌ Ошибка удаления (слово уже удалено)"
                else:
                    response = (
                        f"❌ Неверный номер. Введите число от 1 до {
                            len(user_words)}"
                    )

        except ValueError as e:
            response = "❌ Пожалуйста, введите номер слова (число)."
            logger.error(f"Удаление слов. Ошибка ввода {e}")
        except Exception as e:
            response = "❌ Ой, что-то пошло не так("
            logger.error(f"Удаление слов. Ошибка {e}")

        self.bot.delete_state(message.from_user.id, message.chat.id)

        self.bot.send_message(message.chat.id, response, reply_markup=markup)

    def hundle_help(self, message):
        text_help = """Должно всё работать. Не жмай сюда)
        На самом деле, если что пиши @alexxx3kov"""
        self.bot.send_message(message.chat.id, text_help)

    def handle_main_menu(self, message):
        """Обработка кнопки 'Главное меню'"""
        markup = self._create_main_keyboard()
        self.bot.send_message(
            message.chat.id,
            "Главное меню. Выберите действие:",
            reply_markup=markup
        )

    def run(self):
        """Запуск бота"""
        self.bot.polling(none_stop=True)
