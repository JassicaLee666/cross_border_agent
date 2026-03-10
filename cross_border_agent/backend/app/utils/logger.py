# app/utils/logger.py
import sys
from loguru import logger
from app.config import settings


def setup_logger():
    logger.remove()
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )
    logger.add(sys.stdout, format=log_format, level="DEBUG" if settings.DEBUG else "INFO", colorize=True)
    logger.add("logs/app.log", rotation="10 MB", retention="7 days", level="INFO", format=log_format)
    return logger
