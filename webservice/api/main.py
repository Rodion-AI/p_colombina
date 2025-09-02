# импорт библиотек
from fastapi import FastAPI  # библиотека FastAPI
from pydantic import BaseModel  # модуль для объявления структуры данных
from ai import Chunk  # модуль для работы с OpenAI
from ai_summary import Summarizer  # модуль для работы с саммаризатором
from ai_corrector import Corrector # модуль для работы с корректором

# создаем объект приложения FastAPI
app = FastAPI()

# создадим объект для работы с OpenAI
chunk = Chunk()

# создадим объект для работы с Summary
summary = Summarizer()

# создадим объект для работы с Corrector
corrector = Corrector()

# класс с типами данных для метода api/get_answer
class ModelAnswer(BaseModel):
    text: str
    user_id: str  # добавляем поле user_id

# функция, которая будет обрабатывать запрос по пути "/"
@app.get('/')
def root():
    return {'message': 'Hello FastAPI'}

# функция, которая обрабатывает запрос по пути "/about"
@app.get('/about')
def about():
    return {'message': 'Телеграмм бот для project ten'}

# функция обработки post запроса для получения ответа от AI
@app.post('/api/get_answer_async')
async def get_answer_async(question: ModelAnswer):
    # Передача user_id в метод Chunk
    answer = await chunk.get_answer_async(query=question.text, user_id=question.user_id)
    return {'message': answer}

# функция обработки post запроса для саммаризации
@app.post('/api/get_summary_async')
async def get_summary_async(question: ModelAnswer):
    # Передача user_id в метод Summarizer
    answer = await summary.get_summary_async(query=question.text, user_id=question.user_id)
    return {'message': answer}

# функция обработки post запроса для саммаризации
@app.post('/api/get_corrector_async')
async def get_corrector_async(question: ModelAnswer):
    # Передача user_id в метод Summarizer
    answer = await corrector.get_corrector_async(query=question.text, user_id=question.user_id)
    return {'message': answer}

