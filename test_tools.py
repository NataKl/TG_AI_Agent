"""
Тестовый скрипт для проверки работоспособности инструментов
Запускайте для диагностики перед использованием агента
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent.tools import (
    web_search,
    get_weather,
    get_crypto_price,
    http_request,
    read_file,
    write_file,
    execute_command
)


def test_web_search():
    """Тест поиска в интернете"""
    print("=" * 60)
    print("🔍 ТЕСТ: Web Search")
    print("=" * 60)
    result = web_search("Python programming")
    print(result)
    print()


def test_weather():
    """Тест получения погоды"""
    print("=" * 60)
    print("🌤️ ТЕСТ: Погода")
    print("=" * 60)
    result = get_weather("London")
    print(result)
    print()


def test_crypto():
    """Тест получения курса криптовалюты"""
    print("=" * 60)
    print("💰 ТЕСТ: Криптовалюта")
    print("=" * 60)
    result = get_crypto_price("bitcoin", "usd")
    print(result)
    print()


def test_http():
    """Тест HTTP запроса"""
    print("=" * 60)
    print("🌐 ТЕСТ: HTTP Request")
    print("=" * 60)
    result = http_request("https://api.github.com", "GET")
    print(result)
    print()


def test_files():
    """Тест работы с файлами"""
    print("=" * 60)
    print("📁 ТЕСТ: Файлы")
    print("=" * 60)
    
    # Запись
    test_file = "test_file_temp.txt"
    write_result = write_file(test_file, "Hello from AI Agent!")
    print(write_result)
    
    # Чтение
    read_result = read_file(test_file)
    print(read_result)
    
    # Удаление
    if os.path.exists(test_file):
        os.remove(test_file)
        print(f"✅ Тестовый файл '{test_file}' удалён")
    print()


def test_command():
    """Тест выполнения команды"""
    print("=" * 60)
    print("💻 ТЕСТ: Команда")
    print("=" * 60)
    
    # Используем команду, которая работает на Windows и Linux
    if os.name == 'nt':  # Windows
        result = execute_command("echo Hello")
    else:  # Linux/Mac
        result = execute_command("echo Hello")
    
    print(result)
    print()


def main():
    """Запуск всех тестов"""
    print("\n")
    print("╔══════════════════════════════════════════════════════════╗")
    print("║        🧪 ТЕСТИРОВАНИЕ ИНСТРУМЕНТОВ AI-АГЕНТА           ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print()
    
    tests = [
        ("Web Search", test_web_search),
        ("Погода", test_weather),
        ("Криптовалюта", test_crypto),
        ("HTTP Request", test_http),
        ("Файлы", test_files),
        ("Команда", test_command)
    ]
    
    print("Выберите тест для запуска:")
    print("  0. Все тесты")
    for idx, (name, _) in enumerate(tests, 1):
        print(f"  {idx}. {name}")
    print()
    
    choice = input("Ваш выбор (0-6, по умолчанию 0): ").strip()
    
    if not choice or choice == "0":
        # Запуск всех тестов
        for name, test_func in tests:
            try:
                test_func()
            except Exception as e:
                print(f"❌ Ошибка в тесте '{name}': {e}\n")
    else:
        # Запуск конкретного теста
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(tests):
                name, test_func = tests[idx]
                test_func()
            else:
                print("❌ Неверный выбор")
        except ValueError:
            print("❌ Неверный ввод")
        except Exception as e:
            print(f"❌ Ошибка: {e}")
    
    print("=" * 60)
    print("✅ Тестирование завершено!")
    print("=" * 60)


if __name__ == "__main__":
    main()
