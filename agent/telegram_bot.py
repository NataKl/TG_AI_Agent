"""
Telegram бот интерфейс для AI-агента
Обеспечивает взаимодействие через Telegram
"""

import os
import sys
import logging
from datetime import datetime
from typing import Dict
import telebot
from telebot import types
from dotenv import load_dotenv

# Добавляем родительскую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.agent import create_agent

# Загрузка переменных окружения
load_dotenv()

# Настройка логирования
logger = logging.getLogger("AIAgent.Telegram")

# Хранилище агентов для каждого пользователя (чтобы у каждого была своя память)
user_agents: Dict[int, any] = {}


def get_or_create_agent(user_id: int, model: str = "gpt-3.5-turbo"):
    """
    Получить или создать агента для пользователя
    
    Args:
        user_id: ID пользователя Telegram
        model: модель для использования
        
    Returns:
        AIAgent: агент для пользователя
    """
    if user_id not in user_agents:
        logger.info(f"Создание нового агента для пользователя {user_id}")
        user_agents[user_id] = create_agent(model=model, temperature=0.7)
    return user_agents[user_id]


def create_telegram_bot():
    """
    Создать и настроить Telegram бота
    
    Returns:
        telebot.TeleBot: настроенный бот
    """
    # Получаем токен
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise ValueError(
            "❌ TELEGRAM_BOT_TOKEN не найден!\n"
            "Добавьте в .env файл: TELEGRAM_BOT_TOKEN=your_bot_token"
        )
    
    bot = telebot.TeleBot(token)
    logger.info("Telegram бот инициализирован")
    
    # Команда /start
    @bot.message_handler(commands=['start'])
    def handle_start(message):
        user_id = message.from_user.id
        username = message.from_user.username or message.from_user.first_name
        
        logger.info(f"Пользователь {username} ({user_id}) запустил бота")
        
        welcome_text = """
🤖 *Привет! Я AI-Агент с расширенными возможностями!*

Я могу помочь вам с:
• 🧮 Математическими вычислениями (любая сложность!)
• 🔍 Поиском информации в интернете
• 🌤️ Узнать погоду в любом городе
• 💱 Проверить курсы обмена валют (доллар, евро, рубль и др.)
• 💰 Проверить курсы криптовалют
• 🌐 Выполнить HTTP запросы
• 📁 Работать с файлами
• 💻 Выполнять команды
• 🧠 Запоминать контекст разговора

*Команды:*
/help - справка
/memory - показать историю
/clear - очистить память
/model - выбрать модель (GPT-4 / GPT-3.5)

*Просто напишите мне вопрос, и я помогу!*

Примеры:
• Какая погода в Лондоне?
• Сколько стоит Bitcoin?
• Найди информацию о Python
"""
        
        bot.reply_to(message, welcome_text, parse_mode='Markdown')
    
    # Команда /help
    @bot.message_handler(commands=['help'])
    def handle_help(message):
        user_id = message.from_user.id
        logger.info(f"Пользователь {user_id} запросил помощь")
        
        help_text = """
📚 *Справка по AI-Агенту*

*Доступные инструменты:*

🧮 *Calculator* - Математические вычисления
Пример: _Сколько будет 5+6*10-2?_
Пример: _Посчитай sqrt(144) + 2^3_

🔍 *WebSearch* - Поиск в интернете
Пример: _Найди последние новости о SpaceX_

🌤️ *GetWeather* - Погода в городе
Пример: _Какая погода в Москве?_

💱 *GetFiatRate* - Курсы обмена валют
Пример: _Какой курс доллара к евро?_
Пример: _Сколько рублей за доллар?_

💰 *GetCryptoPrice* - Курсы криптовалют
Пример: _Сколько стоит Ethereum?_

🌐 *HTTPRequest* - HTTP запросы к API
Пример: _Сделай GET запрос к api.github.com_

📁 *ReadFile/WriteFile* - Работа с файлами
Пример: _Создай файл notes.txt_

💻 *ExecuteCommand* - Безопасные команды
Пример: _Покажи текущую дату_

*Команды бота:*
/start - начать работу
/help - эта справка
/memory - история разговоров
/clear - очистить память
/model - выбрать модель

*Просто напишите вопрос естественным языком!*
"""
        
        bot.reply_to(message, help_text, parse_mode='Markdown')
    
    # Команда /memory
    @bot.message_handler(commands=['memory'])
    def handle_memory(message):
        user_id = message.from_user.id
        logger.info(f"Пользователь {user_id} запросил память")
        
        try:
            agent = get_or_create_agent(user_id)
            memory_summary = agent.get_memory_summary()
            
            bot.reply_to(message, memory_summary)
        except Exception as e:
            logger.error(f"Ошибка при получении памяти: {e}", exc_info=True)
            bot.reply_to(message, f"❌ Ошибка: {str(e)}")
    
    # Команда /clear
    @bot.message_handler(commands=['clear'])
    def handle_clear(message):
        user_id = message.from_user.id
        logger.info(f"Пользователь {user_id} очищает память")
        
        try:
            agent = get_or_create_agent(user_id)
            result = agent.clear_memory()
            
            bot.reply_to(message, result)
        except Exception as e:
            logger.error(f"Ошибка при очистке памяти: {e}", exc_info=True)
            bot.reply_to(message, f"❌ Ошибка: {str(e)}")
    
    # Команда /model
    @bot.message_handler(commands=['model'])
    def handle_model(message):
        user_id = message.from_user.id
        logger.info(f"Пользователь {user_id} выбирает модель")
        
        markup = types.InlineKeyboardMarkup(row_width=2)
        btn_gpt4 = types.InlineKeyboardButton("🚀 GPT-4", callback_data="model_gpt4")
        btn_gpt35 = types.InlineKeyboardButton("⚡ GPT-3.5-Turbo", callback_data="model_gpt35")
        markup.add(btn_gpt4, btn_gpt35)
        
        bot.reply_to(
            message,
            "🎯 *Выберите модель:*\n\n"
            "🚀 *GPT-4* - более умная, но дороже\n"
            "⚡ *GPT-3.5-Turbo* - быстрее и дешевле",
            reply_markup=markup,
            parse_mode='Markdown'
        )
    
    # Обработка выбора модели
    @bot.callback_query_handler(func=lambda call: call.data.startswith('model_'))
    def handle_model_callback(call):
        user_id = call.from_user.id
        model_choice = call.data.split('_')[1]
        
        if model_choice == 'gpt4':
            model = "gpt-4"
            model_name = "GPT-4"
        else:
            model = "gpt-3.5-turbo"
            model_name = "GPT-3.5-Turbo"
        
        logger.info(f"Пользователь {user_id} выбрал модель {model}")
        
        # Пересоздаём агента с новой моделью
        user_agents[user_id] = create_agent(model=model, temperature=0.7)
        
        bot.answer_callback_query(call.id, f"✅ Выбрана модель {model_name}")
        bot.edit_message_text(
            f"✅ Модель изменена на *{model_name}*",
            call.message.chat.id,
            call.message.message_id,
            parse_mode='Markdown'
        )
    
    # Обработка обычных сообщений
    @bot.message_handler(func=lambda message: True)
    def handle_message(message):
        user_id = message.from_user.id
        username = message.from_user.username or message.from_user.first_name
        user_text = message.text
        
        logger.info(f"Получено сообщение от {username} ({user_id}): {user_text[:100]}")
        
        # Отправляем индикатор "печатает..."
        bot.send_chat_action(message.chat.id, 'typing')
        
        try:
            # Получаем или создаём агента для пользователя
            agent = get_or_create_agent(user_id)
            
            # Обрабатываем запрос
            logger.info(f"Передача запроса агенту для пользователя {user_id}")
            response = agent.run(user_text)
            
            logger.info(f"Получен ответ для пользователя {user_id}: {response[:100]}...")
            
            # Отправляем ответ (разбиваем на части если слишком длинный)
            max_length = 4096  # Лимит Telegram
            
            if len(response) <= max_length:
                bot.reply_to(message, response)
            else:
                # Разбиваем на части
                parts = [response[i:i+max_length] for i in range(0, len(response), max_length)]
                for idx, part in enumerate(parts):
                    if idx == 0:
                        bot.reply_to(message, part)
                    else:
                        bot.send_message(message.chat.id, part)
        
        except Exception as e:
            logger.error(f"Ошибка при обработке сообщения: {e}", exc_info=True)
            bot.reply_to(
                message,
                f"❌ Произошла ошибка при обработке запроса:\n\n{str(e)}\n\n"
                "💡 Попробуйте переформулировать запрос или используйте /help"
            )
    
    return bot


def main():
    """Главная функция запуска бота"""
    
    print("=" * 60)
    print("🤖 Запуск Telegram бота для AI-агента")
    print("=" * 60)
    
    logger.info("=" * 80)
    logger.info("🚀 Запуск Telegram бота")
    logger.info("=" * 80)
    
    try:
        # Создаём бота
        bot = create_telegram_bot()
        
        print("✅ Бот успешно инициализирован")
        print("📱 Telegram бот запущен и готов к работе!")
        print("💡 Найдите вашего бота в Telegram и напишите /start")
        print()
        print("Для остановки нажмите Ctrl+C")
        print("=" * 60)
        
        logger.info("✅ Бот запущен и ожидает сообщений")
        
        # Запускаем polling
        bot.infinity_polling(timeout=10, long_polling_timeout=5)
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Остановка бота...")
        logger.info("Бот остановлен пользователем")
        print("👋 До встречи!")
    
    except Exception as e:
        print(f"\n❌ Ошибка запуска бота: {e}")
        logger.error(f"Критическая ошибка: {e}", exc_info=True)
        print("\n💡 Проверьте:")
        print("   1. Наличие TELEGRAM_BOT_TOKEN в .env файле")
        print("   2. Корректность токена бота")
        print("   3. Наличие OPENAI_API_KEY в .env файле")
        print("   4. Установлены ли все зависимости")


if __name__ == "__main__":
    main()
