import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton
from config import TOKEN
import db

bot = telebot.TeleBot(TOKEN)
user_state = {}

def menu():
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(KeyboardButton('Новый день'))
    kb.add(KeyboardButton('Итоги'))
    kb.add(KeyboardButton('Все дни'))
    kb.add(KeyboardButton('Сброс'))
    return kb

@bot.message_handler(commands=['start'])
def start(m):
    bot.send_message(m.chat.id, 'Жми "Новый день"', reply_markup=menu())

@bot.message_handler(func=lambda m: m.text == 'Новый день')
def new_day(m):
    uid = m.chat.id
    user_state[uid] = {'step': 'mood'}
    bot.send_message(uid, 'Настроение (1-5):', reply_markup=None)

@bot.message_handler(func=lambda m: m.chat.id in user_state and user_state[m.chat.id]['step'] == 'mood')
def get_mood(m):
    uid = m.chat.id
    if m.text.isdigit() and 1 <= int(m.text) <= 5:
        user_state[uid]['mood'] = int(m.text)
        user_state[uid]['step'] = 'work'
        bot.send_message(uid, 'Часы работы (введи число):')
    else:
        bot.send_message(uid, 'Введи число от 1 до 5')

@bot.message_handler(func=lambda m: m.chat.id in user_state and user_state[m.chat.id]['step'] == 'work')
def get_work(m):
    uid = m.chat.id
    try:
        user_state[uid]['work'] = float(m.text)
        user_state[uid]['step'] = 'sleep'
        bot.send_message(uid, 'Часы сна (введи число):')
    except:
        bot.send_message(uid, 'Введи число!')

@bot.message_handler(func=lambda m: m.chat.id in user_state and user_state[m.chat.id]['step'] == 'sleep')
def get_sleep(m):
    uid = m.chat.id
    try:
        user_state[uid]['sleep'] = float(m.text)
        db.save(uid, user_state[uid]['mood'], user_state[uid]['work'], user_state[uid]['sleep'], '')
        del user_state[uid]
        bot.send_message(uid, '✅ Сохранено!', reply_markup=menu())
    except:
        bot.send_message(uid, 'Введи число!')

@bot.message_handler(func=lambda m: m.text == 'Итоги')
def stats(m):
    uid = m.chat.id
    rows = db.get_last7(uid)
    if not rows:
        bot.send_message(uid, 'Нет данных')
        return
    avg_mood = sum(r[0] for r in rows) / len(rows)
    avg_work = sum(r[1] for r in rows) / len(rows)
    avg_sleep = sum(r[2] for r in rows) / len(rows)
    bot.send_message(uid, f'За 7 дней:\nНастроение: {avg_mood:.1f}\nРабота: {avg_work:.1f}ч\nСон: {avg_sleep:.1f}ч', reply_markup=menu())

@bot.message_handler(func=lambda m: m.text == 'Все дни')
def history(m):
    uid = m.chat.id
    rows = db.get_history(uid)
    if not rows:
        bot.send_message(uid, 'Нет записей')
        return
    text = 'История:\n'
    for r in rows:
        text += f'{r[0]} | {r[1]} | {r[2]}ч | {r[3]}ч\n'
    bot.send_message(uid, text, reply_markup=menu())

@bot.message_handler(func=lambda m: m.text == 'Сброс')
def clear(m):
    db.clear(m.chat.id)
    bot.send_message(m.chat.id, 'Удалено', reply_markup=menu())

print('Запущен')
bot.infinity_polling()