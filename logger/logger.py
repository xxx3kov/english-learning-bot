import logging

# Логирование в файл logger.log
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.FileHandler("logger/logger.log", encoding="utf-8", mode="a"),
    ],
)
