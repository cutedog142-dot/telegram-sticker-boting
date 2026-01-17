import telebot
import time
from telebot import types

import os
TOKEN = os.getenv("BOT_TOKEN")

bot = telebot.TeleBot(TOKEN)

last_sticker_id = None
spam_count = 10
is_spamming = False


def main_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add("📌 Инструкция", "🚀 Спам")
    keyboard.add("⛔ Стоп")
    return keyboard


@bot.message_handler(commands=['start'])
def start(message):
    text = (
        "Привет! Я бот для спама стикеров.\n\n"
        "Что нужно сделать:\n"
        "1️⃣ Пришли мне любой стикер\n"
        "2️⃣ Я его запомню\n"
        "3️⃣ Укажи количество: /set 20\n"
        "4️⃣ Нажми «🚀 Спам» или напиши /spam\n\n"
        "Остановить — кнопка «⛔ Стоп» или команда /stop"
    )
    bot.send_message(message.chat.id, text, reply_markup=main_keyboard())


@bot.message_handler(commands=['help'])
def help_command(message):
    text = (
        "📖 Инструкция:\n\n"
        "• Пришли стикер — я его сохраню\n"
        "• /set 10 — сколько раз отправлять\n"
        "• /spam — начать спам\n"
        "• /stop — остановить\n\n"
        "Можно использовать кнопки."
    )
    bot.send_message(message.chat.id, text, reply_markup=main_keyboard())


@bot.message_handler(commands=['set'])
def set_count(message):
    global spam_count
    parts = message.text.split()

    if len(parts) != 2 or not parts[1].isdigit():
        bot.send_message(message.chat.id, "Используй так: /set 20")
        return

    spam_count = int(parts[1])
    bot.send_message(message.chat.id, f"Количество установлено: {spam_count}")


@bot.message_handler(content_types=['sticker'])
def save_sticker(message):
    global last_sticker_id
    last_sticker_id = message.sticker.file_id
    bot.send_message(
        message.chat.id,
        "✅ Стикер сохранён.\nТеперь нажми «🚀 Спам»",
        reply_markup=main_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "🚀 Спам" or message.text == "/spam")
def spam_sticker(message):
    global is_spamming

    if last_sticker_id is None:
        bot.send_message(message.chat.id, "❌ Сначала пришли стикер")
        return

    if is_spamming:
        bot.send_message(message.chat.id, "⚠️ Спам уже идёт")
        return

    is_spamming = True
    bot.send_message(message.chat.id, "🚀 Начинаю отправку...")

    for i in range(spam_count):
        if not is_spamming:
            break
        bot.send_sticker(message.chat.id, last_sticker_id)
        time.sleep(1)

    is_spamming = False
    bot.send_message(message.chat.id, "✅ Готово", reply_markup=main_keyboard())


@bot.message_handler(func=lambda message: message.text == "⛔ Стоп" or message.text == "/stop")
def stop_spam(message):
    global is_spamming
    is_spamming = False
    bot.send_message(message.chat.id, "⛔ Спам остановлен", reply_markup=main_keyboard())


bot.polling()
