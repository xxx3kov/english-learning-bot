"""
Главный файл для запуска бота.
"""

from bot.bot import LearningBot
from logger import logger


def main():
    """Запуск бота."""
    logger.info("🤖 Запуск English Learning Bot...")

    try:
        bot = LearningBot()
        logger.info("✅ Бот запущен!")
        bot.run()
    except KeyboardInterrupt:
        logger.info("⛔️ Бот остановлен (Ctrl+C)")
    except Exception as e:
        logger.error(f"💥 Критическая ошибка: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
