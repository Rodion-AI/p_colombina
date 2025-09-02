# импорт библиотек
from dotenv import load_dotenv                              # работа с переменными окружения
from openai import AsyncOpenAI                              # асинхронное взаимодействие с OpenAI API
import tracemalloc
tracemalloc.start()

# получим переменные окружения из .env
load_dotenv('.env')

# класс для работы с саммаризатором
class Summarizer():

    # саммиризатор диалога
    async def get_summary_async(self, query: str, user_id: str):
        """
        Асинхронная функция возвращает саммаризированный текст диалога.
        Теперь поддерживает идентификатор пользователя (user_id).
        """
        # подготовка параметров запроса
        client = AsyncOpenAI()

        # Персонализированная система контекста
        system_content = ('''
        Ты - нейро-саммаризатор. Твоя задача - саммаризировать диалог Коломбины и пользователя, который тебе пришел. 
        Если пользователь назвал свое имя, обязательно отрази его в саммаризированном тексте. Ты всегда следуешь инструкции.
        ''')

        user_content = (f'''
        Саммаризируй следующий диалог Коломбины и пользователя: {query}.
        В конце запишем: user_id - {user_id}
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
            return f"Произошла ошибка при генерации саммаризации: {e}"


