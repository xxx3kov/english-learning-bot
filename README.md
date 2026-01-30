# English Learning Telegram Bot

Telegram-бот для изучения английских слов с использованием Python, PostgreSQL и современных архитектурных подходов.

## 📋 Оглавление
- [Описание](#-описание)
- [Функциональность](#-функциональность)
- [Установка и запуск](#-установка-и-запуск)
- [Структура проекта](#-структура-проекта)
- [База данных](#-база-данных)
- [Использование](#-использование)
- [Автор](#-автор)
- [Ссылки](#-ссылки)
## 🎯 Описание

Бот позволяет пользователям изучать английские слова через интерактивные тесты с 4 вариантами ответов, создавать персональный словарь и управлять им.

**Основные технологии:**
- Python 3.9+
- PostgreSQL + SQLAlchemy
- Telegram Bot API
- ООП архитектура

## ✨ Функциональность

### 🎮 Основные возможности
- **Тестирование знаний**: 4 варианта ответа, смесь общих и персональных слов
- **Добавление слов**: Многошаговый диалог (FSM) для добавления в персональный словарь
- **Удаление слов**: Управление своим словарем
- **Изоляция данных**: Каждый пользователь видит только свои слова
- **Адаптивный интерфейс**: Интуитивные кнопки для навигации

### 🏗️ Архитектурные особенности
- **Repository Pattern** для работы с БД
- **Dependency Injection** сервисов
- **Finite State Machine** для сложных диалогов
- **Логирование** всех операций (почти)
- **Обработка ошибок** и валидация ввода


## 🚀 Установка и запуск

### Предварительные требования
- Python 3.9 или выше
- PostgreSQL 15 или выше
- Аккаунт Telegram и бот (через @BotFather)

### 1. Клонирование и настройка
```bash
# Клонируйте репозиторий
git clone https://github.com/xxx3kov/english-learning-bot.git
cd english-learning-bot

# Создайте виртуальное окружение
python -m venv venv

# Активируйте (Windows)
venv\Scripts\activate
# Или (Linux/Mac)
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt
```
### 2. Настройка базы данных
```bash
# Создайте БД PostgreSQL
createdb english_learning_bot

# Или через PgAdmin создайте базу 'english_bot'
```
### 3. Конфигурация
Создайте файл .env в корне проекта:
```env
BOT_TOKEN=ваш_токен_бота
DATABASE_URL=postgresql://username:password@localhost:5432/english_bot
```
### 4. Инициализация БД
```bash
# Создание таблиц
python scripts/create_tables.py

# Заполнение общими словами
python scripts/fill_common_words.py
```
### 5. Запуск бота
```bash
python main.py
```
## 📁 Структура проекта
```text
english-learning-bot/
├── main.py              # Главный файл запуска
├── requirements.txt     # Список зависимостей
├── .env                 # Конфигурация (не в репозитории!)
├── bot/                 # Логика Telegram бота
├── database/            # Работа с PostgreSQL
├── services/            # Бизнес-логика
├── scripts/             # Вспомогательные скрипты
└── logger/              # Система логирования
```
## 🗄️ База данных
Схема БД (3 таблицы)
```sql
-- Пользователи бота
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    telegram_id BIGINT UNIQUE NOT NULL
);

-- Общие слова для всех пользователей
CREATE TABLE common_words (
    id SERIAL PRIMARY KEY,
    target_word VARCHAR(50) UNIQUE NOT NULL,
    translate_word VARCHAR(50) NOT NULL
);

-- Персональные слова пользователей
CREATE TABLE user_words (
    id SERIAL PRIMARY KEY,
    target_word VARCHAR(50) NOT NULL,
    translate_word VARCHAR(50) NOT NULL,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE(target_word, user_id)
);
```

## Начальные данные
В проекте предустановлено 30+ общих слов (цвета, местоимения, вопросительные слова).

## 📱 Использование
### Интерфейс бота
Бот использует **интерактивные кнопки** для навигации. После команды `/start` появляется клавиатура:
```text
[Начать тест🧑‍💻] [Добавить слово➕] [Удалить слово🔙]
```
## Рабочий процесс
```text
Начало: /start → показываются кнопки управления
Тестирование: Нажмите "Начать тест" → 4 варианта ответа
Добавление слов: Нажмите "Добавить слово" → введите русское и английское
Удаление слов: Нажмите "Удалить слово" → выберите номер из списка
```
## 🛠️ PEP8
```bash
# Автоформатирование
black .
```

## 👨‍💻 Автор
Третьяков А.
- 📚 Курсовая работа по предмету "Базы данных"
- ✈️[Telegram](https://t.me/alexxx3kov)
  
## 🔗 Ссылки
- [Репозиторий на GitHub](https://github.com/xxx3kov/english-learning-bot.git)
- [Документация pyTelegramBotAPI](https://pypi.org/project/pyTelegramBotAPI/)
- [Документация SQLAlchemy](https://docs.sqlalchemy.org/en/20/)