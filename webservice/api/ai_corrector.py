# импорт библиотек
from dotenv import load_dotenv                              # работа с переменными окружения
from openai import AsyncOpenAI                              # асинхронное взаимодействие с OpenAI API
import tracemalloc
tracemalloc.start()

# получим переменные окружения из .env
load_dotenv('.env')

class Corrector:

     # саммиризатор диалога
    async def get_corrector_async(self, query: str, user_id: str):
        """
        Асинхронная функция возвращает исправленный ответ.
        Поддерживает идентификатор пользователя (user_id).
        """
        # подготовка параметров запроса
        client = AsyncOpenAI()

        # Персонализированная система контекста
        system_content = ('''
        Ты прекрасный копирайтер-корректор. У тебя отлично получается исправлять текст. Твоя задача заменить имена на местоимения подходящее
        по смыслу. 
        ''')

        user_content = (f'''
        Идентификатор пользователя: {user_id}    
        Исправь данный текст: {query}.
        Выведи только исправленный текст. 
        ''')

        messages = [
            {"role": "system", "content": system_content},
            {"role": "user", "content": user_content},
        ]

        try:
            # Асинхронный вызов API
            completion = await client.chat.completions.create(
                model="gpt-4o-mini-2024-07-18",  
                messages=messages,
                temperature=0,  
            )
            return completion.choices[0].message.content
        except Exception as e:
            return f"Произошла ошибка при корректировании ответа: {e}"