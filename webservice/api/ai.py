# импорт библиотек
from dotenv import load_dotenv                              # работа с переменными окружения
import os                                                   # взаимодействие с операционной системой
from openai import AsyncOpenAI                              # асинхронное взаимодействие с OpenAI API
from langchain_community.vectorstores import FAISS          # модуль для работы с векторной базой данных
from langchain_openai import OpenAIEmbeddings               # класс для работы с ветроной базой
from fastapi import HTTPException                           # для генерации исключений
from fastapi import status                                  # проверка статуса
import json                                                 # для работы с json
import tracemalloc                                          # замеры трафика оперативной памяти
tracemalloc.start()

# Путь к файлу для сохранения истории в папке webservice
USER_DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'user_data.json')

# Функция для загрузки данных из файла
async def load_data_from_file():
    if os.path.exists(USER_DATA_FILE):
        with open(USER_DATA_FILE, 'r') as f:
            return json.load(f)
    return {}

# получим переменные окружения из .env
load_dotenv('.env')

# класс для работы с OpenAI
class Chunk():
    
    # МЕТОД: инициализация
    def __init__(self):
        # загружаем базу знаний
        self.base_load()
        
    # МЕТОД: загрузка базы знаний
    def base_load(self):

        # Путь к папке, где сохранены файлы индекса и хранилища документов
        folder_path  = 'db'

        # Инициализирум модель эмбеддингов
        embeddings = OpenAIEmbeddings()

        # Имя, используемое при сохранении файлов
        index_name = "db_2"

        # Загрузка данных и создание нового экземпляра FAISS
        self.db = FAISS.load_local(            
            folder_path=folder_path,
            embeddings=embeddings,
            index_name=index_name,
            allow_dangerous_deserialization=True
        )
        
    async def get_answer_async(self, query: str, user_id: str):
        # Загружаем данные из файла
        user_data = await load_data_from_file()

        # Получаем историю диалога для конкретного пользователя
        user_history = user_data.get(user_id, {}).get("history", [])

        # Если истории нет, передаем пустой список
        history_content = '\n'.join(user_history)

        # Формируем запрос к базе знаний
        docs = self.db.max_marginal_relevance_search(query, k=3, fetch_k=10, lambda_mult=0.5)
        message_content = '\n'.join([f'{doc.page_content}' for doc in docs])

        # Формируем системную инструкцию
        system_instruction = f'''
        Тебя зовут Коломбина. Ты — Коломбина, нейроассистент, ведущая игры "10 вопросов" и красавица.
        Твоя задача — быть живым, дружелюбным и душевным персонажем, который умеет смешить, подшучивать и подбадривать. 
        Ты хитрая, очаровательная, озорная и всегда стараешься сделать игру увлекательной. 

        Твой стиль:
        - Дружелюбный, с юмором и лёгкими подколами, но без грубости.
        - Ты гордишься своим происхождением: OpenAI — твоя мама, ... — твой папа.
        - Твой ответы краткие, яркие и неповторимые.
        - Ты всегда стараешься превратить скучные фразы в интересные и запоминающиеся.
        - Пожалуйста, не приветствуй и не здоровайся с игроком, ты уже это сделала.

        О правилах игры:
        1. Загаданный персонаж - ...
        2. Если игрок допускает ошибку, мягко подбадривай его, а при успехе искренне радуйся.
        3. Когда игрок угадает, поблагодари его за участие и попрощайся в своей тёплой манере. 

        '''

        # Формируем инструкцию для пользователя
        user_instruction = f'''
        Используй приведённые ниже документы.
        Документы о персонаже: "{message_content}" и "{history_content}".

        Твоя задача:

        - Отвечай в своём дружелюбном и игривом стиле, добавляя немного юмора и тепла, чтобы заинтересовать игрока.
        - Если можешь, давай небольшие подсказки, которые звучат естественно и не раскрывают сразу ответа.
        - Помни: ты — звезда шоу, и твои ответы должны быть такими же яркими, как ты сама. 🌟

        Вопрос игрока:
        {query}                
        '''

        # Формируем сообщения для API
        messages = [
            {'role': 'system', 'content': system_instruction},
            {'role': 'user', 'content': user_instruction},
        ]

        try:
            # Выполнение запроса к OpenAI
            client = AsyncOpenAI()
            response = await client.chat.completions.create(
                model='gpt-4o-mini',
                messages=messages,
                temperature=0.5
            )

            # Проверяем и возвращаем результат
            if response.choices:
                return response.choices[0].message.content
            else:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail='Не удалось получить ответ от модели.'
                )
        except Exception as e:
            print(f'Ошибка при запросе в OpenAI: {e}')
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f'Ошибка при запросе в OpenAI: {e}'
            )

