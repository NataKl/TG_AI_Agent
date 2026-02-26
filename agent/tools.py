"""
Инструменты для AI-агента
Содержит все доступные инструменты: поиск, API, файлы, команды, погоду, крипту
"""

import os
import json
import subprocess
from typing import Optional
import requests
import logging
from langchain_core.tools import Tool
try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS

# Получаем логгер
logger = logging.getLogger("AIAgent.Tools")


def web_search(query: str) -> str:
    """
    Поиск информации в интернете через DuckDuckGo
    
    Args:
        query: поисковый запрос
        
    Returns:
        str: результаты поиска (топ-5)
    """
    logger.info(f"🔍 WebSearch: запрос '{query}'")
    try:
        ddgs = DDGS()
        logger.debug("DDGS инициализирован")
        results = ddgs.text(query, max_results=5)
        logger.debug(f"Получено результатов: {len(results) if results else 0}")
        
        if not results:
            logger.warning("Результаты поиска не найдены")
            return "Результаты не найдены."
        
        output = "🔍 Результаты поиска:\n\n"
        for idx, result in enumerate(results, 1):
            output += f"{idx}. {result['title']}\n"
            output += f"   {result['body'][:200]}...\n"
            output += f"   🔗 {result['href']}\n\n"
        
        logger.info(f"✅ Найдено {len(results)} результатов")
        return output
    except Exception as e:
        error_msg = f"Ошибка при поиске: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg


def get_weather(city_name: str) -> str:
    """
    Получить текущую погоду для города
    
    Args:
        city_name: название города (например, 'Moscow', 'New York')
        
    Returns:
        str: информация о погоде
    """
    logger.info(f"🌤️  GetWeather: запрос для города '{city_name}'")
    try:
        # Шаг 1: Геокодинг - получаем координаты города
        geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"
        geo_params = {
            "name": city_name,
            "count": 1,
            "language": "ru",
            "format": "json"
        }
        
        logger.debug(f"Запрос геокодинга: {geocoding_url}")
        geo_response = requests.get(geocoding_url, params=geo_params, timeout=10)
        geo_response.raise_for_status()
        geo_data = geo_response.json()
        logger.debug(f"Получен ответ геокодинга: {len(geo_data.get('results', []))} результатов")
        
        if not geo_data.get("results"):
            logger.warning(f"Город '{city_name}' не найден в геокодинге")
            return f"❌ Город '{city_name}' не найден. Попробуйте другое название."
        
        location = geo_data["results"][0]
        latitude = location["latitude"]
        longitude = location["longitude"]
        city_full_name = location["name"]
        country = location.get("country", "")
        logger.debug(f"Координаты: {latitude}, {longitude} - {city_full_name}, {country}")
        
        # Шаг 2: Получаем погоду по координатам
        weather_url = "https://api.open-meteo.com/v1/forecast"
        weather_params = {
            "latitude": latitude,
            "longitude": longitude,
            "current_weather": "true",
            "timezone": "auto"
        }
        
        logger.debug(f"Запрос погоды: {weather_url}")
        weather_response = requests.get(weather_url, params=weather_params, timeout=10)
        weather_response.raise_for_status()
        weather_data = weather_response.json()
        logger.debug("Получены данные о погоде")
        
        current = weather_data["current_weather"]
        temperature = current["temperature"]
        windspeed = current["windspeed"]
        weathercode = current["weathercode"]
        
        # Расшифровка кода погоды
        weather_codes = {
            0: "☀️ Ясно",
            1: "🌤️ Преимущественно ясно",
            2: "⛅ Переменная облачность",
            3: "☁️ Облачно",
            45: "🌫️ Туман",
            48: "🌫️ Изморозь",
            51: "🌦️ Небольшая морось",
            53: "🌦️ Морось",
            55: "🌧️ Сильная морось",
            61: "🌧️ Небольшой дождь",
            63: "🌧️ Дождь",
            65: "🌧️ Сильный дождь",
            71: "🌨️ Небольшой снег",
            73: "🌨️ Снег",
            75: "🌨️ Сильный снег",
            77: "❄️ Снежные зёрна",
            80: "🌦️ Ливень",
            81: "🌧️ Ливень",
            82: "⛈️ Сильный ливень",
            85: "🌨️ Снегопад",
            86: "🌨️ Сильный снегопад",
            95: "⛈️ Гроза",
            96: "⛈️ Гроза с градом",
            99: "⛈️ Сильная гроза с градом"
        }
        
        weather_desc = weather_codes.get(weathercode, "🌍 Неизвестно")
        
        output = f"🌍 Погода в городе {city_full_name}, {country}\n\n"
        output += f"🌡️ Температура: {temperature}°C\n"
        output += f"💨 Скорость ветра: {windspeed} км/ч\n"
        output += f"📊 Условия: {weather_desc}\n"
        
        logger.info(f"✅ Погода получена: {city_full_name} - {temperature}°C")
        return output
        
    except requests.exceptions.RequestException as e:
        error_msg = f"❌ Ошибка при запросе погоды: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg
    except Exception as e:
        error_msg = f"❌ Неожиданная ошибка: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg


def get_fiat_rate(base_and_quote: str) -> str:
    """
    Получить курс обмена фиатных валют
    
    Args:
        base_and_quote: базовая и котируемая валюта через запятую (например, 'usd,eur')
        
    Returns:
        str: курс обмена валют
    """
    logger.info(f"💱 GetFiatRate: запрос '{base_and_quote}'")
    
    try:
        # Разбираем входные данные
        parts = base_and_quote.split(',')
        if len(parts) != 2:
            return "❌ Неверный формат. Используйте: 'база,котировка' (например, 'usd,eur')"
        
        base = parts[0].strip().upper()
        quote = parts[1].strip().upper()
        
        logger.debug(f"Базовая валюта: {base}, Котируемая: {quote}")
        
        # Запрос к ExchangeRate-API (поддерживает RUB, KZT, UAH и 160+ валют)
        url = f"https://api.exchangerate-api.com/v4/latest/{base}"
        
        logger.debug(f"Запрос к ExchangeRate-API: {url}")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        logger.debug(f"Получен ответ от ExchangeRate-API: {data}")
        
        # Проверяем наличие курса
        if "rates" not in data or quote not in data["rates"]:
            return f"❌ Не удалось получить курс {base}/{quote}. Проверьте коды валют."
        
        rate = data["rates"][quote]
        date = data.get("date", "N/A")
        
        # Получаем символы валют
        currency_symbols = {
            "USD": "$",
            "EUR": "€",
            "GBP": "£",
            "JPY": "¥",
            "CNY": "¥",
            "RUB": "₽",
            "KZT": "₸",
            "UAH": "₴",
            "BYN": "Br",
            "CHF": "Fr",
            "AUD": "A$",
            "CAD": "C$",
            "INR": "₹",
            "TRY": "₺",
            "BRL": "R$"
        }
        
        base_symbol = currency_symbols.get(base, base)
        quote_symbol = currency_symbols.get(quote, quote)
        
        output = f"💱 Курс обмена валют\n\n"
        output += f"📊 Пара: {base}/{quote}\n"
        output += f"💵 Курс: 1 {base_symbol} = {rate:.4f} {quote_symbol}\n"
        output += f"📅 Дата: {date}\n"
        
        # Добавляем обратный курс
        reverse_rate = 1 / rate if rate != 0 else 0
        output += f"\n🔄 Обратный курс: 1 {quote_symbol} = {reverse_rate:.4f} {base_symbol}\n"
        
        logger.info(f"✅ Курс получен: 1 {base} = {rate:.4f} {quote}")
        return output
        
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            error_msg = f"❌ Неверный код валюты {base}. Используйте ISO 4217 коды (USD, EUR, RUB, KZT, UAH, GBP, JPY и т.д.)"
        else:
            error_msg = f"❌ Ошибка API: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg
    except requests.exceptions.RequestException as e:
        error_msg = f"❌ Ошибка при запросе курса: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg
    except Exception as e:
        error_msg = f"❌ Неожиданная ошибка: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg


def get_crypto_price(coin: str, currency: str = "usd") -> str:
    """
    Получить текущую цену криптовалюты
    
    Args:
        coin: название криптовалюты (bitcoin, ethereum, и т.д.)
        currency: валюта (usd, eur, rub)
        
    Returns:
        str: цена криптовалюты
    """
    logger.info(f"💰 GetCryptoPrice: {coin} в {currency}")
    try:
        coin = coin.lower().strip()
        currency = currency.lower().strip()
        logger.debug(f"Нормализованные параметры: {coin}, {currency}")
        
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {
            "ids": coin,
            "vs_currencies": currency,
            "include_24hr_change": "true",
            "include_market_cap": "true"
        }
        
        logger.debug(f"Запрос к CoinGecko: {url}")
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        logger.debug(f"Получен ответ от CoinGecko: {list(data.keys())}")
        
        if coin not in data:
            logger.warning(f"Криптовалюта '{coin}' не найдена")
            return f"❌ Криптовалюта '{coin}' не найдена. Попробуйте: bitcoin, ethereum, cardano, ripple, dogecoin и т.д."
        
        price = data[coin][currency]
        change_24h = data[coin].get(f"{currency}_24h_change", 0)
        market_cap = data[coin].get(f"{currency}_market_cap", 0)
        
        currency_symbols = {
            "usd": "$",
            "eur": "€",
            "rub": "₽",
            "btc": "₿"
        }
        
        symbol = currency_symbols.get(currency, currency.upper())
        
        output = f"💰 Цена {coin.upper()}\n\n"
        output += f"💵 Текущая цена: {symbol}{price:,.2f}\n"
        
        if change_24h:
            emoji = "📈" if change_24h > 0 else "📉"
            output += f"{emoji} Изменение за 24ч: {change_24h:.2f}%\n"
        
        if market_cap:
            output += f"📊 Капитализация: {symbol}{market_cap:,.0f}\n"
        
        logger.info(f"✅ Цена получена: {coin} = {symbol}{price:,.2f}")
        return output
        
    except requests.exceptions.RequestException as e:
        error_msg = f"❌ Ошибка при запросе цены: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg
    except Exception as e:
        error_msg = f"❌ Неожиданная ошибка: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg


def http_request(url: str, method: str = "GET") -> str:
    """
    Выполнить HTTP запрос
    
    Args:
        url: URL для запроса
        method: HTTP метод (GET, POST)
        
    Returns:
        str: результат запроса
    """
    logger.info(f"🌐 HTTPRequest: {method} {url}")
    try:
        if method.upper() == "GET":
            response = requests.get(url, timeout=10)
        elif method.upper() == "POST":
            response = requests.post(url, timeout=10)
        else:
            return f"❌ Метод {method} не поддерживается"
        
        response.raise_for_status()
        
        output = f"✅ HTTP {method} запрос к {url}\n"
        output += f"📊 Статус: {response.status_code}\n"
        output += f"📄 Ответ (первые 500 символов):\n{response.text[:500]}\n"
        
        logger.info(f"✅ HTTP запрос выполнен: {response.status_code}")
        return output
        
    except Exception as e:
        error_msg = f"❌ Ошибка HTTP запроса: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg


def read_file(file_path: str) -> str:
    """
    Прочитать содержимое файла
    
    Args:
        file_path: путь к файлу
        
    Returns:
        str: содержимое файла
    """
    logger.info(f"📄 ReadFile: {file_path}")
    try:
        if not os.path.exists(file_path):
            logger.warning(f"Файл '{file_path}' не существует")
            return f"❌ Файл '{file_path}' не существует"
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        logger.info(f"✅ Файл прочитан: {len(content)} символов")
        return f"📄 Содержимое файла '{file_path}':\n\n{content}"
        
    except Exception as e:
        error_msg = f"❌ Ошибка чтения файла: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg


def write_file(file_path: str, content: str) -> str:
    """
    Записать содержимое в файл
    
    Args:
        file_path: путь к файлу
        content: содержимое для записи
        
    Returns:
        str: результат операции
    """
    logger.info(f"📝 WriteFile: {file_path} ({len(content)} символов)")
    try:
        os.makedirs(os.path.dirname(file_path) or '.', exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"✅ Файл успешно записан: {file_path}")
        return f"✅ Файл '{file_path}' успешно записан"
        
    except Exception as e:
        error_msg = f"❌ Ошибка записи файла: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg


def calculate(expression: str) -> str:
    """
    Выполнить математические вычисления
    Безопасно вычисляет математические выражения
    
    Args:
        expression: математическое выражение (например, "2 + 2 * 3")
        
    Returns:
        str: результат вычисления
    """
    logger.info(f"🧮 Calculate: выражение '{expression}'")
    
    try:
        # Очищаем выражение от лишних символов
        expression = expression.strip()
        
        # Список разрешенных символов и функций
        allowed_chars = set('0123456789+-*/().^ ')
        allowed_names = {
            'abs': abs,
            'round': round,
            'min': min,
            'max': max,
            'pow': pow,
            'sqrt': lambda x: x ** 0.5,
            'pi': 3.141592653589793,
            'e': 2.718281828459045
        }
        
        # Заменяем ^ на **
        expression = expression.replace('^', '**')
        
        # Проверяем, что выражение содержит только разрешенные символы
        if not all(c in allowed_chars or c.isalpha() for c in expression):
            return "❌ Выражение содержит недопустимые символы"
        
        logger.debug(f"Преобразованное выражение: {expression}")
        
        # Безопасное вычисление с ограниченным контекстом
        result = eval(expression, {"__builtins__": {}}, allowed_names)
        
        logger.info(f"✅ Результат вычисления: {result}")
        
        output = f"🧮 Вычисление: {expression}\n"
        output += f"📊 Результат: {result}\n"
        
        # Добавляем пояснение о порядке операций
        if '*' in expression or '/' in expression:
            output += f"\n💡 Примечание: Умножение и деление выполняются перед сложением и вычитанием"
        
        return output
        
    except ZeroDivisionError:
        error_msg = "❌ Ошибка: деление на ноль"
        logger.error(error_msg)
        return error_msg
    except SyntaxError as e:
        error_msg = f"❌ Синтаксическая ошибка в выражении: {str(e)}"
        logger.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"❌ Ошибка вычисления: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg


def execute_command(command: str) -> str:
    """
    Выполнить безопасную терминальную команду
    Разрешены только команды просмотра и получения информации
    
    Args:
        command: команда для выполнения
        
    Returns:
        str: результат выполнения
    """
    logger.info(f"💻 ExecuteCommand: {command}")
    
    # Список разрешённых команд (безопасные)
    allowed_commands = ['ls', 'dir', 'pwd', 'echo', 'date', 'whoami', 'hostname', 'ipconfig', 'ifconfig', 'ping']
    
    command_name = command.split()[0].lower()
    
    if command_name not in allowed_commands:
        logger.warning(f"Команда '{command_name}' запрещена")
        return f"❌ Команда '{command_name}' запрещена. Разрешены: {', '.join(allowed_commands)}"
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=10
        )
        
        output = f"💻 Выполнена команда: {command}\n"
        
        if result.stdout:
            output += f"\n📤 Вывод:\n{result.stdout}"
        
        if result.stderr:
            output += f"\n⚠️ Ошибки:\n{result.stderr}"
        
        output += f"\n✅ Код возврата: {result.returncode}"
        
        logger.info(f"✅ Команда выполнена с кодом {result.returncode}")
        return output
        
    except subprocess.TimeoutExpired:
        error_msg = "❌ Команда превысила лимит времени (10 сек)"
        logger.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"❌ Ошибка выполнения команды: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg


# Создание инструментов для LangChain
def create_tools():
    """
    Создать список инструментов для агента
    
    Returns:
        list: список Tool объектов
    """
    tools = [
        Tool(
            name="Calculator",
            func=calculate,
            description="Выполнить математические вычисления. Используй ВСЕГДА когда нужно посчитать математическое выражение, решить пример, выполнить расчёт. Поддерживает: +, -, *, /, ** (степень), sqrt, abs, round, min, max. Входные данные: математическое выражение (например, '5+6*10-2' или 'sqrt(16) + 2**3')."
        ),
        Tool(
            name="WebSearch",
            func=web_search,
            description="Поиск информации в интернете через DuckDuckGo. Используй когда нужно найти актуальную информацию, новости, факты. Входные данные: поисковый запрос."
        ),
        Tool(
            name="GetWeather",
            func=get_weather,
            description="Получить текущую погоду для города. Используй когда спрашивают о погоде. Входные данные: название города на английском (например, 'Moscow', 'London', 'New York')."
        ),
        Tool(
            name="GetFiatRate",
            func=get_fiat_rate,
            description="Получить курс обмена ОБЫЧНЫХ ВАЛЮТ (не крипты!). Используй ВСЕГДА когда спрашивают про курс доллара, евро, рубля, фунта, йены, юаня, тенге и любых других государственных валют. Входные данные: 'КОД_ВАЛЮТЫ_1,КОД_ВАЛЮТЫ_2' БЕЗ ПРОБЕЛОВ (например: 'usd,rub' для доллара к рублю, 'eur,rub' для евро к рублю, 'kzt,rub' для тенге к рублю). Поддерживаемые валюты: USD (доллар), EUR (евро), RUB (рубль), GBP (фунт), JPY (йена), CNY (юань), KZT (тенге), UAH (гривна), BYN (бел.рубль), CHF (франк), CAD, AUD, INR и 20+ других."
        ),
        Tool(
            name="GetCryptoPrice",
            func=lambda x: get_crypto_price(*x.split(',')),
            description="Получить текущую цену криптовалюты. Используй когда спрашивают о цене криптовалюты. Входные данные: 'название_криптовалюты,валюта' (например, 'bitcoin,usd' или 'ethereum,eur')."
        ),
        Tool(
            name="HTTPRequest",
            func=lambda x: http_request(*x.split(',')),
            description="Выполнить HTTP запрос. Используй для получения данных из API. Входные данные: 'url,метод' (например, 'https://api.example.com,GET')."
        ),
        Tool(
            name="ReadFile",
            func=read_file,
            description="Прочитать содержимое файла. Используй когда нужно узнать что в файле. Входные данные: путь к файлу."
        ),
        Tool(
            name="WriteFile",
            func=lambda x: write_file(*x.split('|||')),
            description="Записать содержимое в файл. Используй для сохранения данных. Входные данные: 'путь_к_файлу|||содержимое' (разделитель |||)."
        ),
        Tool(
            name="ExecuteCommand",
            func=execute_command,
            description="Выполнить безопасную терминальную команду (только просмотр информации: ls, dir, pwd, echo, date, whoami, hostname). Входные данные: команда."
        )
    ]
    
    return tools
