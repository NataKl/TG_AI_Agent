"""
Модуль логирования для AI-агента
Обеспечивает детальное логирование всех операций
"""

import logging
import sys
from datetime import datetime
import os


class ColoredFormatter(logging.Formatter):
    """Форматтер с цветным выводом для консоли"""
    
    # ANSI escape коды для цветов
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
    }
    RESET = '\033[0m'
    
    def format(self, record):
        # Добавляем цвет к уровню логирования
        if record.levelname in self.COLORS:
            record.levelname = f"{self.COLORS[record.levelname]}{record.levelname}{self.RESET}"
        return super().format(record)


def setup_logger(name: str = "AIAgent", log_file: str = "agent.log", level: int = logging.DEBUG) -> logging.Logger:
    """
    Настроить логгер для агента
    
    Args:
        name: имя логгера
        log_file: путь к файлу логов
        level: уровень логирования
        
    Returns:
        logging.Logger: настроенный логгер
    """
    logger = logging.getLogger(name)
    
    # Если логгер уже настроен, возвращаем его
    if logger.handlers:
        return logger
    
    logger.setLevel(level)
    logger.propagate = False  # Отключаем распространение к родительским логгерам
    
    # Формат логов
    log_format = '%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Обработчик для файла (без цветов)
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(level)
    file_formatter = logging.Formatter(log_format, date_format)
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    # Обработчик для консоли (с цветами) - только для основного логгера
    if name == "AIAgent":
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.WARNING)  # В консоль только WARNING и выше
        console_formatter = ColoredFormatter(log_format, date_format)
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
    
    return logger


def log_tool_execution(logger, tool_name: str, tool_input: str, result: str):
    """
    Логировать выполнение инструмента
    
    Args:
        logger: логгер
        tool_name: название инструмента
        tool_input: входные данные
        result: результат выполнения
    """
    logger.info(f"🔧 Выполняется инструмент: {tool_name}")
    logger.debug(f"   Входные данные: {tool_input[:200]}")
    logger.debug(f"   Результат: {result[:200]}...")


def log_llm_call(logger, messages: list, iteration: int):
    """
    Логировать вызов LLM
    
    Args:
        logger: логгер
        messages: список сообщений
        iteration: номер итерации
    """
    logger.info(f"🤖 Вызов LLM (итерация {iteration})")
    logger.debug(f"   Количество сообщений: {len(messages)}")
    for idx, msg in enumerate(messages[-3:]):  # Последние 3 сообщения
        msg_type = type(msg).__name__
        content = str(msg.content)[:100] if hasattr(msg, 'content') else str(msg)[:100]
        logger.debug(f"   Сообщение {idx}: {msg_type} - {content}...")


def log_agent_response(logger, response_type: str, content: str):
    """
    Логировать ответ агента
    
    Args:
        logger: логгер
        response_type: тип ответа (final/tool_call)
        content: содержимое ответа
    """
    logger.info(f"📤 Ответ агента: {response_type}")
    logger.debug(f"   Содержимое: {content[:200]}...")


# Создаём глобальный логгер по умолчанию
default_logger = setup_logger(
    name="AIAgent",
    log_file="agent_logs/agent.log",
    level=logging.DEBUG
)
