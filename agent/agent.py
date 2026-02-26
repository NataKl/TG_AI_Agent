"""
Основная логика AI-агента
Использует LangChain для создания агента с инструментами
"""

import os
import json
from datetime import datetime
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from dotenv import load_dotenv
from agent.tools import create_tools
from agent.logger import setup_logger, log_tool_execution, log_llm_call, log_agent_response


class AIAgent:
    """
    AI-агент с поддержкой инструментов и памяти
    """
    
    def __init__(self, model_name: str = "gpt-4", temperature: float = 0.7):
        """
        Инициализация агента
        
        Args:
            model_name: название модели OpenAI (gpt-4, gpt-3.5-turbo)
            temperature: температура генерации (0.0 - 1.0)
        """
        # Настройка логгера
        self.logger = setup_logger("AIAgent", "agent_logs/agent.log")
        self.logger.info("=" * 60)
        self.logger.info("🚀 Инициализация AI-агента")
        self.logger.info(f"   Модель: {model_name}")
        self.logger.info(f"   Температура: {temperature}")
        
        # Загрузка переменных окружения
        load_dotenv()
        self.logger.debug("Загружены переменные окружения")
        
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            self.logger.error("❌ OPENAI_API_KEY не найден в переменных окружения")
            raise ValueError(
                "❌ OPENAI_API_KEY не найден!\n"
                "Создайте файл .env и добавьте: OPENAI_API_KEY=your_key_here"
            )
        
        self.logger.debug("✅ API ключ OpenAI найден")
        
        # Инициализация LLM
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=temperature,
            api_key=api_key
        )
        self.logger.info("✅ LLM инициализирован")
        
        # Создание инструментов
        self.tools = create_tools()
        self.tools_dict = {tool.name: tool for tool in self.tools}
        self.logger.info(f"✅ Загружено {len(self.tools)} инструментов: {', '.join([t.name for t in self.tools])}")
        
        # Память разговора
        self.chat_history: List[Any] = []
        
        # Путь к файлу долговременной памяти
        self.memory_file = os.path.join(
            os.path.dirname(__file__),
            "memory.json"
        )
        
        # Загрузка долговременной памяти
        self._load_long_term_memory()
        
        # Привязка инструментов к LLM
        self.llm_with_tools = self.llm.bind_tools(self.tools)
        self.logger.info("✅ Инструменты привязаны к LLM")
        self.logger.info("=" * 60)
    
    def _get_system_prompt(self) -> str:
        """Получить системный промпт"""
        tools_desc = "\n".join([
            f"- {tool.name}: {tool.description}" 
            for tool in self.tools
        ])
        
        return f"""Ты — умный AI-ассистент с доступом к различным инструментам.
Твоя задача — помогать пользователю, используя доступные инструменты.

Доступные инструменты:
{tools_desc}

ВАЖНЫЕ ПРАВИЛА:
1. ⚠️ ВСЕГДА используй Calculator для ЛЮБЫХ математических вычислений! Не считай в уме!
2. Если нужна информация из интернете — используй WebSearch
3. Для погоды используй GetWeather с названием города на АНГЛИЙСКОМ языке
4. ⚠️ ОБЯЗАТЕЛЬНО используй GetFiatRate когда спрашивают про курс ЛЮБЫХ обычных валют (доллар, евро, рубль, тенге, гривна, юань и т.д.)! Формат: 'usd,rub' БЕЗ пробелов
5. Для криптовалют (биткоин, эфириум) используй GetCryptoPrice
6. Для HTTP запросов используй HTTPRequest
7. Для файлов: ReadFile или WriteFile
8. Для команд используй ExecuteCommand
9. НЕ пытайся объяснить формат - СРАЗУ вызывай нужный инструмент!
10. Всегда давай структурированные ответы с эмодзи"""
    
    def _load_long_term_memory(self):
        """Загрузить долговременную память из файла"""
        try:
            if os.path.exists(self.memory_file):
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    self.long_term_memory = json.load(f)
            else:
                self.long_term_memory = {
                    "conversations": [],
                    "last_updated": None
                }
        except Exception as e:
            print(f"⚠️ Ошибка загрузки памяти: {e}")
            self.long_term_memory = {
                "conversations": [],
                "last_updated": None
            }
    
    def _save_long_term_memory(self):
        """Сохранить долговременную память в файл"""
        try:
            self.long_term_memory["last_updated"] = datetime.now().isoformat()
            
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.long_term_memory, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"⚠️ Ошибка сохранения памяти: {e}")
    
    def _add_to_long_term_memory(self, user_input: str, response: str):
        """
        Добавить взаимодействие в долговременную память
        
        Args:
            user_input: запрос пользователя
            response: ответ агента
        """
        conversation = {
            "timestamp": datetime.now().isoformat(),
            "user": user_input,
            "assistant": response[:500]  # Сохраняем первые 500 символов
        }
        
        self.long_term_memory["conversations"].append(conversation)
        
        # Ограничиваем размер памяти (последние 50 разговоров)
        if len(self.long_term_memory["conversations"]) > 50:
            self.long_term_memory["conversations"] = \
                self.long_term_memory["conversations"][-50:]
        
        self._save_long_term_memory()
    
    def _call_tool(self, tool_name: str, tool_input: str) -> str:
        """
        Вызвать инструмент
        
        Args:
            tool_name: название инструмента
            tool_input: входные данные
            
        Returns:
            str: результат выполнения инструмента
        """
        self.logger.info(f"🔧 Вызов инструмента: {tool_name}")
        self.logger.debug(f"   Входные данные: {tool_input[:200]}")
        
        try:
            if tool_name in self.tools_dict:
                tool = self.tools_dict[tool_name]
                result = tool.func(tool_input)
                self.logger.info(f"✅ Инструмент {tool_name} выполнен успешно")
                self.logger.debug(f"   Результат: {result[:200]}...")
                log_tool_execution(self.logger, tool_name, tool_input, result)
                return result
            else:
                error_msg = f"❌ Инструмент '{tool_name}' не найден"
                self.logger.error(error_msg)
                return error_msg
        except Exception as e:
            error_msg = f"❌ Ошибка при выполнении инструмента '{tool_name}': {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            return error_msg
    
    def run(self, user_input: str) -> str:
        """
        Выполнить запрос пользователя
        
        Args:
            user_input: запрос пользователя
            
        Returns:
            str: ответ агента
        """
        self.logger.info("=" * 60)
        self.logger.info(f"👤 Новый запрос пользователя: {user_input}")
        self.logger.info("=" * 60)
        
        try:
            # Создаём сообщения для LLM
            messages = [
                SystemMessage(content=self._get_system_prompt())
            ]
            self.logger.debug("Создан системный промпт")
            
            # Добавляем историю чата
            history_count = len(self.chat_history[-10:])
            messages.extend(self.chat_history[-10:])  # Последние 10 сообщений
            self.logger.debug(f"Добавлено {history_count} сообщений из истории")
            
            # Добавляем текущий запрос
            messages.append(HumanMessage(content=user_input))
            self.logger.debug(f"Всего сообщений для LLM: {len(messages)}")
            
            # Максимум 5 итераций для избежания бесконечных циклов
            max_iterations = 5
            self.logger.info(f"🔄 Начало цикла обработки (максимум {max_iterations} итераций)")
            
            for iteration in range(max_iterations):
                self.logger.info(f"📍 Итерация {iteration + 1}/{max_iterations}")
                
                # Логируем вызов LLM
                log_llm_call(self.logger, messages, iteration + 1)
                
                # Вызываем LLM
                self.logger.debug("Отправка запроса к OpenAI API...")
                response = self.llm_with_tools.invoke(messages)
                self.logger.debug(f"Получен ответ от OpenAI API: {type(response).__name__}")
                
                # Проверяем, есть ли вызовы инструментов
                if hasattr(response, 'tool_calls') and response.tool_calls:
                    # Есть вызовы инструментов
                    self.logger.info(f"🛠️  LLM запросил {len(response.tool_calls)} инструмент(ов)")
                    
                    # Добавляем сообщение ассистента с tool_calls
                    messages.append(response)
                    
                    # Обрабатываем каждый вызов инструмента
                    for idx, tool_call in enumerate(response.tool_calls):
                        self.logger.debug(f"   Обработка вызова инструмента {idx + 1}/{len(response.tool_calls)}")
                        tool_name = tool_call.get('name', '')
                        tool_call_id = tool_call.get('id', '')
                        tool_input = tool_call.get('args', {})
                        
                        self.logger.debug(f"   Tool: {tool_name}, ID: {tool_call_id}, Args: {tool_input}")
                        
                        # Преобразуем args в строку для старого формата инструментов
                        if isinstance(tool_input, dict):
                            # Берём первое значение из словаря
                            tool_input_str = str(list(tool_input.values())[0]) if tool_input else ""
                        else:
                            tool_input_str = str(tool_input)
                        
                        self.logger.debug(f"   Преобразованный input: {tool_input_str[:100]}")
                        
                        # Вызываем инструмент
                        result = self._call_tool(tool_name, tool_input_str)
                        
                        # Создаём ToolMessage с правильным форматом
                        tool_message = ToolMessage(
                            content=result,
                            tool_call_id=tool_call_id
                        )
                        messages.append(tool_message)
                else:
                    # Нет вызовов инструментов, значит это финальный ответ
                    final_answer = response.content
                    self.logger.info("✅ Получен финальный ответ от агента")
                    self.logger.debug(f"   Ответ: {final_answer[:200]}...")
                    log_agent_response(self.logger, "final", final_answer)
                    
                    # Сохраняем в историю чата
                    self.chat_history.append(HumanMessage(content=user_input))
                    self.chat_history.append(AIMessage(content=final_answer))
                    self.logger.debug("Диалог сохранён в краткосрочную память")
                    
                    # Сохраняем в долговременную память
                    self._add_to_long_term_memory(user_input, final_answer)
                    self.logger.debug("Диалог сохранён в долговременную память")
                    
                    self.logger.info("=" * 60)
                    return final_answer
            
            # Если достигли максимума итераций
            self.logger.warning(f"⚠️ Достигнут максимум итераций ({max_iterations})")
            fallback_msg = "Извините, не удалось завершить задачу за отведённое количество шагов."
            self._add_to_long_term_memory(user_input, fallback_msg)
            self.logger.info("=" * 60)
            return fallback_msg
            
        except Exception as e:
            error_msg = f"❌ Произошла ошибка: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            self.logger.info("=" * 60)
            print(error_msg)
            return error_msg
    
    def get_memory_summary(self) -> str:
        """
        Получить краткую сводку памяти
        
        Returns:
            str: сводка последних разговоров
        """
        if not self.long_term_memory["conversations"]:
            return "📝 Память пуста"
        
        recent = self.long_term_memory["conversations"][-5:]
        
        output = f"📝 Последние {len(recent)} разговоров:\n\n"
        
        for idx, conv in enumerate(recent, 1):
            timestamp = conv["timestamp"][:19]
            output += f"{idx}. [{timestamp}]\n"
            output += f"   👤 Вы: {conv['user'][:100]}...\n"
            output += f"   🤖 Агент: {conv['assistant'][:100]}...\n\n"
        
        return output
    
    def clear_memory(self):
        """Очистить всю память"""
        self.chat_history = []
        self.long_term_memory = {
            "conversations": [],
            "last_updated": None
        }
        self._save_long_term_memory()
        return "✅ Память очищена"


def create_agent(model: str = "gpt-4", temperature: float = 0.7) -> AIAgent:
    """
    Фабричная функция для создания агента
    
    Args:
        model: название модели OpenAI
        temperature: температура генерации
        
    Returns:
        AIAgent: инициализированный агент
    """
    return AIAgent(model_name=model, temperature=temperature)
