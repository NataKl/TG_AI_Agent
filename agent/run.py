"""
CLI-интерфейс для запуска AI-агента
Обеспечивает интерактивное общение в терминале
"""

import sys
import os
import io

# Установка UTF-8 кодировки для консоли Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Добавляем родительскую директорию в путь для импортов
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.agent import create_agent
import logging

# Используем стандартный логгер
cli_logger = logging.getLogger("AIAgent.CLI")


def print_banner():
    """Вывести приветственный баннер"""
    banner = """
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║          🤖 AI-АГЕНТ С РАСШИРЕННЫМИ ВОЗМОЖНОСТЯМИ        ║
║                                                          ║
║  Возможности:                                            ║
║  • 🔍 Поиск в интернете (DuckDuckGo)                    ║
║  • 🌤️  Погода в любом городе                            ║
║  • 💰 Курсы криптовалют                                  ║
║  • 🌐 HTTP API запросы                                   ║
║  • 📁 Чтение/запись файлов                               ║
║  • 💻 Выполнение терминальных команд                     ║
║  • 🧠 Контекстная память разговора                       ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝

💡 Команды:
   - 'exit' / 'quit' — выход
   - 'memory' — показать историю
   - 'clear' — очистить память
   - любой вопрос — задать агенту

Примеры запросов:
   • "Какая погода в Москве?"
   • "Сколько стоит Bitcoin?"
   • "Найди информацию о Python 3.12"
   • "Создай файл test.txt с текстом 'Hello World'"

"""
    print(banner)


def main():
    """Главная функция запуска агента"""
    
    cli_logger.info("=" * 80)
    cli_logger.info("🚀 Запуск CLI интерфейса AI-агента")
    cli_logger.info("=" * 80)
    
    print_banner()
    
    # Проверка наличия .env файла
    if not os.path.exists(".env"):
        print("⚠️  ВНИМАНИЕ: Файл .env не найден!")
        print("📝 Создайте файл .env в корне проекта и добавьте:")
        print("   OPENAI_API_KEY=your_openai_api_key_here")
        print()
        
        response = input("Продолжить? (y/n): ")
        if response.lower() != 'y':
            print("👋 До встречи!")
            return
    
    # Выбор модели
    print("🎯 Выберите модель:")
    print("   1. GPT-4 (рекомендуется, но дороже)")
    print("   2. GPT-3.5-Turbo (быстрее и дешевле)")
    
    model_choice = input("\nВыбор (1/2, по умолчанию 2): ").strip()
    
    if model_choice == "1":
        model = "gpt-4"
        print("✅ Выбрана модель: GPT-4")
        cli_logger.info("Пользователь выбрал модель: GPT-4")
    else:
        model = "gpt-3.5-turbo"
        print("✅ Выбрана модель: GPT-3.5-Turbo")
        cli_logger.info("Пользователь выбрал модель: GPT-3.5-Turbo")
    
    print("\n🔧 Инициализация агента...")
    
    try:
        cli_logger.info("Инициализация агента...")
        agent = create_agent(model=model, temperature=0.7)
        print("✅ Агент готов к работе!\n")
        cli_logger.info("✅ Агент успешно инициализирован")
    except Exception as e:
        print(f"❌ Ошибка инициализации: {e}")
        cli_logger.error(f"❌ Ошибка инициализации агента: {e}", exc_info=True)
        print("\n💡 Проверьте:")
        print("   1. Наличие файла .env с OPENAI_API_KEY")
        print("   2. Корректность API ключа")
        print("   3. Установлены ли все зависимости (pip install -r requirements.txt)")
        return
    
    # Основной цикл взаимодействия
    print("─" * 60)
    
    while True:
        try:
            # Получение ввода пользователя
            user_input = input("\n👤 Вы: ").strip()
            cli_logger.info(f"👤 Пользовательский ввод: {user_input}")
            
            # Проверка на команды выхода
            if user_input.lower() in ['exit', 'quit', 'выход']:
                print("\n👋 До встречи! Всего доброго!")
                cli_logger.info("Пользователь завершил сессию")
                break
            
            # Команда показа памяти
            if user_input.lower() == 'memory':
                cli_logger.info("Запрошена память агента")
                print("\n" + agent.get_memory_summary())
                continue
            
            # Команда очистки памяти
            if user_input.lower() == 'clear':
                cli_logger.info("Запрошена очистка памяти")
                result = agent.clear_memory()
                print(f"\n{result}")
                cli_logger.info("Память очищена")
                continue
            
            # Пустой ввод
            if not user_input:
                print("⚠️  Пожалуйста, введите вопрос или команду")
                continue
            
            # Обработка запроса агентом
            print("\n🤖 Агент думает...")
            print("─" * 60)
            
            cli_logger.info("Передача запроса агенту...")
            response = agent.run(user_input)
            cli_logger.info("Получен ответ от агента")
            
            print("─" * 60)
            print(f"\n🤖 Агент: {response}\n")
            print("─" * 60)
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Прервано пользователем")
            cli_logger.warning("Получен KeyboardInterrupt")
            confirm = input("Выйти? (y/n): ")
            if confirm.lower() == 'y':
                print("👋 До встречи!")
                cli_logger.info("Пользователь подтвердил выход")
                break
        
        except Exception as e:
            print(f"\n❌ Ошибка: {e}")
            cli_logger.error(f"Ошибка в основном цикле: {e}", exc_info=True)
            print("💡 Попробуйте переформулировать запрос или введите 'exit' для выхода\n")


if __name__ == "__main__":
    main()
