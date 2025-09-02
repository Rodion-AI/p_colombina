# импорт модулей
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes                 
from dotenv import load_dotenv
import os
import aiohttp
import json
import ssl
import tracemalloc
tracemalloc.start()

# настройка SSL-сертификата
# Создание клиентского SSL-контекста
ssl_context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)

# Указываем пути к сертификату и ключу (если это требуется для твоего клиента)
ssl_context.load_cert_chain(certfile="/etc/ssl/server.pem", keyfile="/etc/ssl/private/server.key")

# Отключи валидацию сертификата сервера
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

# настройка БД для функционирования бота
# Путь к файлу для сохранения истории в папке webservice
USER_DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'user_data.json')

# функция для загрузки данных из файла
async def load_data_from_file():
    if os.path.exists(USER_DATA_FILE):
        with open(USER_DATA_FILE, 'r') as f:
            return json.load(f)
    return {}

# функция для сохранения данных в файл
async def save_data_to_file(data):
    with open(USER_DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

# загружаем переменные окружения
load_dotenv()

# токен бота
TOKEN = os.getenv('tg_token')

# функция-обработчик команды /start
async def start(update, context):
    user_id = str(update.message.from_user.id)  # Храним user_id как строку для совместимости с JSON

    # Загрузка данных из файла
    bot_data = await load_data_from_file()

    # Инициализация данных пользователя, если их нет
    if user_id not in bot_data:
        bot_data[user_id] = {'history': [], 'limit': 10}

    # Приветственное сообщение
    zero = '''
А вот и ты снова! Соскучился по мне, да? 😉 

Готов к новому раунду? Или хочешь реванш за прошлый раз?
    '''

    # Добавляем первое сообщение в историю
    bot_data[user_id]['history'].append(zero)

    # Сохраняем обновленные данные в файл
    await save_data_to_file(bot_data)

    # Отправляем сообщение пользователю
    await update.message.reply_text(zero)

# функция-обработчик текстовых сообщений
async def text(update, context):
    user_id = str(update.message.from_user.id)  # Храним user_id как строку
    # Загрузка данных из файла
    bot_data = await load_data_from_file()
    # Инициализация данных пользователя, если его нет
    if user_id not in bot_data:
        bot_data[user_id] = {'history': [], 'limit': 10}
    # Добавляем сообщение пользователя в историю
    user_message = update.message.text
    bot_data[user_id]['history'].append(user_message)
    # Проверка лимита запросов
    if bot_data[user_id]['limit'] <= 0:
        await update.message.reply_text(''' 
♦️ ♦️ ♦️ Игра окончена ♥️ ♥️ ♥️
Ну что, не расстраивайся! Даже лучшие детективы мира порой ошибаются. 😉                                      
Ты уже отлично справляешься, и я верю, что в следующий раз ты точно меня перехитришь! 
Заходи завтра, я всегда здесь, готова к игре! 😊
''')
        return
    # Работа с API
    try:
        async with aiohttp.ClientSession() as session:
            # Запрос к API для получения ответа от основной модели
            param_answer = {'text': user_message, 'user_id': user_id}
            async with session.post('https://5.189.254.34:443/api/get_answer_async', json=param_answer, ssl=ssl_context) as response:
                if response.status == 200:
                    api_answer = await response.json()
                    answer_message = api_answer['message']
                    
                    # Добавляем ответ бота в историю до корректировки
                    bot_data[user_id]['history'].append(answer_message)

                    # Запрос к API для корректировки ответа
                    param_corrector = {'text': answer_message, 'user_id': user_id}
                    async with session.post('https://5.189.254.34:443/api/get_corrector_async', json=param_corrector, ssl=ssl_context) as corrector_response:
                        if corrector_response.status == 200:
                            corrector_result = await corrector_response.json()
                            corrected_message = corrector_result['message']

                            # Заменяем неисправленный ответ на исправленный в истории
                            bot_data[user_id]['history'][-1] = corrected_message

                            # Запрос к API для саммаризации
                            full_history = " ".join(bot_data[user_id]['history'])
                            param_summary = {'text': full_history, 'user_id': user_id}
                            async with session.post('https://5.189.254.34:443/api/get_summary_async', json=param_summary, ssl=ssl_context) as summary_response:
                                if summary_response.status == 200:
                                    summary_result = await summary_response.json()
                                    bot_data[user_id]['history'] = [summary_result['message']]  # Сохраняем только саммаризованный текст
                                    bot_data[user_id]['limit'] -= 1
                                    # Сохраняем обновленные данные
                                    await save_data_to_file(bot_data)
                                    # Отправляем исправленный ответ пользователю
                                    await update.message.reply_text(corrected_message)
                                else:
                                    await update.message.reply_text("Ошибка при саммаризации данных.")
                        else:
                            await update.message.reply_text("Ошибка при корректировке ответа.")
                else:
                    await update.message.reply_text("Ошибка при получении ответа от API.")
    except Exception as e:
        await update.message.reply_text("Произошла ошибка при обработке запроса.")
        print(f"Ошибка: {e}")

# функция-обработчик команды /story
async def story(update, context):
    user_id = str(update.message.from_user.id)  # Храним user_id как строку

    # Загрузка данных из файла
    bot_data = await load_data_from_file()

    # Проверка наличия истории
    if user_id not in bot_data or not bot_data[user_id]['history']:
        await update.message.reply_text("У тебя еще нет истории.")
        return

    # Формирование текста истории
    history = "\n".join(bot_data[user_id]['history'])
    await update.message.reply_text(f"История:\n{history}")


# функция срабатывает через заданный интервал времени
async def task(context: ContextTypes.DEFAULT_TYPE):
    # Загрузка данных из файла
    bot_data = await load_data_from_file()

    # Если в данных есть пользователи, сбрасываем их счетчики
    if bot_data:
        # Проходим по всем пользователям в базе и обновляем их доступные запросы
        for user_id in bot_data:
            bot_data[user_id]['limit'] = 10  # Сбрасываем лимит запросов

        # Сохраняем обновленные данные в файл
        await save_data_to_file(bot_data)

# функция "Запуск бота"
def main():

    # создаем приложение и передаем в него токен
    application = Application.builder().token(TOKEN).build()

    # запуск планировщика
    shedule = application.job_queue
    interval = 60 * 60 * 12 # интервал 60 секунд = 1 минута
    shedule.run_repeating(task, interval = interval) 

    # добавляем обработчик команды /start
    application.add_handler(CommandHandler('start', start))

    # добавляем обработчик команды /story
    application.add_handler(CommandHandler('story', story))

    # добавляем обработчик текстовых сообщений
    application.add_handler(MessageHandler(filters.TEXT, text))

    # запускаем бота (нажать Ctrl-C для остановки бота)
    print('Бот запущен...')    
    application.run_polling()
    print('Бот остановлен')

# проверяем режим запуска модуля
if __name__ == "__main__":      # если модуль запущен как основная программа

    # запуск бота
    main()


