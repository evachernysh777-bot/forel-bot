import telebot
from telebot import types

TOKEN = '8519787702:AAE4BpnBxdVNRmjhN5No1q4Ph1oSDGLBMkg'
bot = telebot.TeleBot(TOKEN)

# ID продавців
SELLER_IDS = {
    '👩 Яцишина Інна': 2002654205,
    '👨 Володимир Петрович': 2002654205
}

user_data = {}

print('🤖 Бот @forel_tiktok_bot запущено!')

def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add('🛒 Замовити')
    markup.add('🐟 Наша риба', '💰 Ціни')
    markup.add('📱 Наші соц мережі', '📞 Контакти')
    markup.add('⭐ Відгуки')
    return markup

def set_bot_commands():
    commands = [types.BotCommand('start', '▶️ Почати')]
    bot.set_my_commands(commands)

@bot.message_handler(commands=['start'])
def start(message):
    name = message.from_user.first_name
    text = f"""🐟 Ну шо, {name}! 🔥

Ми продаємо найсмачнішу копчену рибу! 🤤

🌟 Свіжа риба гарячого копчення
✨ Готуємо з любов'ю
🚀 Швидка доставка

Оберіть розділ 👇"""
    bot.send_message(message.chat.id, text, reply_markup=main_menu())
    set_bot_commands()
    print(f'✅ /start від {name}')

@bot.message_handler(commands=['id', 'myid'])
def get_id(message):
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    
    text = f"""🆔 ВАШІ ДАНІ:

👤 Ім'я: {first_name}
🔢 Telegram ID: `{user_id}`
📱 Username: @{username if username else 'немає'}

💡 Скопіюйте ID (натисніть на нього)"""
    
    bot.send_message(message.chat.id, text, parse_mode='Markdown')
    print(f'📋 ID запит від {first_name}: {user_id}')

@bot.message_handler(func=lambda m: True)
def handle(message):
    text = message.text
    chat_id = message.chat.id
    user_id = message.from_user.id
    
    if user_id not in user_data:
        user_data[user_id] = {}
    
    # Назад - скидає все
    if text == '◀️ Назад':
        user_data[user_id] = {}
        bot.send_message(chat_id, 'Головне меню:', reply_markup=main_menu())
        return
    
    # Головне меню
    if text == '🛒 Замовити':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add('👩 Яцишина Інна')
        markup.add('👨 Володимир Петрович')
        markup.add('◀️ Назад')
        bot.send_message(chat_id, '🛒 У кого замовляєте?', reply_markup=markup)
        user_data[user_id]['step'] = 'seller'
        
    elif text in ['👩 Яцишина Інна', '👨 Володимир Петрович']:
        user_data[user_id]['seller'] = text
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add('🚗 Приїду сам')
        markup.add('📦 Нова Пошта')
        markup.add('◀️ Назад')
        bot.send_message(chat_id, '🚚 Як отримаєте?', reply_markup=markup)
        user_data[user_id]['step'] = 'delivery'
        
    elif text == '🚗 Приїду сам':
        user_data[user_id]['delivery'] = 'Самовивіз'
        bot.send_message(chat_id, 
            '📍 Адреса для самовивозу:\n\n'
            '🏠 Дубовецька 38\n\n'
            'Напишіть ваше ПІБ:\n'
            '(Прізвище Ім\'я По-батькові)',
            reply_markup=types.ReplyKeyboardMarkup(resize_keyboard=True).add('◀️ Назад'))
        user_data[user_id]['step'] = 'pickup_name'
        
    elif text == '📦 Нова Пошта':
        user_data[user_id]['delivery'] = 'Нова Пошта'
        bot.send_message(chat_id, '📝 Напишіть ваше ПІБ:\n(Прізвище Ім\'я По-батькові)',
            reply_markup=types.ReplyKeyboardMarkup(resize_keyboard=True).add('◀️ Назад'))
        user_data[user_id]['step'] = 'name'
        
    # Нова Пошта - ПІБ
    elif user_data[user_id].get('step') == 'name':
        words = text.split()
        if len(words) < 3:
            bot.send_message(chat_id, '❌ Введіть ПІБ повністю (3 слова):\nПрізвище Ім\'я По-батькові\n\nНаприклад: Іванов Іван Іванович')
            return
        if not all(word.replace('-', '').replace("'", '').isalpha() for word in words):
            bot.send_message(chat_id, '❌ ПІБ має містити тільки букви.\nСпробуйте ще раз:')
            return
        user_data[user_id]['name'] = text
        bot.send_message(chat_id, '📱 Напишіть номер телефону:\n(наприклад: +380 99 123 45 67)')
        user_data[user_id]['step'] = 'phone'
        
    # Нова Пошта - Телефон
    elif user_data[user_id].get('step') == 'phone':
        digits = ''.join(c for c in text if c.isdigit())
        if len(digits) < 9:
            bot.send_message(chat_id, '❌ Введіть правильний номер телефону.\nМає містити мінімум 9 цифр.\nНаприклад: +380 99 123 45 67')
            return
        user_data[user_id]['phone'] = text
        bot.send_message(chat_id, '🏙️ Напишіть місто:\n(тільки назва міста)')
        user_data[user_id]['step'] = 'city'
        
    # Нова Пошта - Місто
    elif user_data[user_id].get('step') == 'city':
        if not text.replace(' ', '').replace('-', '').isalpha():
            bot.send_message(chat_id, '❌ Назва міста має містити тільки букви.\nСпробуйте ще раз:')
            return
        if len(text) < 2:
            bot.send_message(chat_id, '❌ Введіть назву міста.\nНаприклад: Київ')
            return
        user_data[user_id]['city'] = text
        bot.send_message(chat_id, '📍 Напишіть номер відділення:\nНаприклад: Відділення №5 або просто 5')
        user_data[user_id]['step'] = 'warehouse'
        
    # Нова Пошта - Відділення
    elif user_data[user_id].get('step') == 'warehouse':
        if not any(c.isdigit() for c in text):
            bot.send_message(chat_id, '❌ Вкажіть номер відділення (має містити цифру).\nНаприклад: Відділення №5 або 5')
            return
        user_data[user_id]['warehouse'] = text
        bot.send_message(chat_id, '🐟 Що замовляєте?\nНаприклад: Форель 2 кг, Скумбрія 1 кг')
        user_data[user_id]['step'] = 'order'
        
    # Самовивіз - ПІБ
    elif user_data[user_id].get('step') == 'pickup_name':
        words = text.split()
        if len(words) < 3:
            bot.send_message(chat_id, '❌ Введіть ПІБ повністю (3 слова):\nПрізвище Ім\'я По-батькові\n\nНаприклад: Іванов Іван Іванович')
            return
        if not all(word.replace('-', '').replace("'", '').isalpha() for word in words):
            bot.send_message(chat_id, '❌ ПІБ має містити тільки букви.\nСпробуйте ще раз:')
            return
        user_data[user_id]['name'] = text
        bot.send_message(chat_id, '📱 Напишіть номер телефону:\n(наприклад: +380 99 123 45 67)')
        user_data[user_id]['step'] = 'pickup_phone'
        
    # Самовивіз - Телефон
    elif user_data[user_id].get('step') == 'pickup_phone':
        digits = ''.join(c for c in text if c.isdigit())
        if len(digits) < 9:
            bot.send_message(chat_id, '❌ Введіть правильний номер телефону.\nМає містити мінімум 9 цифр.\nНаприклад: +380 99 123 45 67')
            return
        user_data[user_id]['phone'] = text
        bot.send_message(chat_id, '🐟 Що замовляєте?\nНаприклад: Форель 2 кг, Скумбрія 1 кг')
        user_data[user_id]['step'] = 'order'
        
    # Замовлення
    elif user_data[user_id].get('step') == 'order':
        if len(text.strip()) < 3:
            bot.send_message(chat_id, '❌ Опишіть що ви хочете замовити.\nНаприклад: Форель 2 кг')
            return
        user_data[user_id]['order'] = text
        
        # Показуємо підсумок
        data = user_data[user_id]
        summary = f"📋 ВАШЕ ЗАМОВЛЕННЯ:\n\n"
        summary += f"👤 Продавець: {data.get('seller', '')}\n"
        summary += f"🚚 Доставка: {data.get('delivery', '')}\n\n"
        
        if data.get('delivery') == 'Нова Пошта':
            summary += "📦 ДАНІ ДЛЯ ВІДПРАВКИ:\n"
            summary += f"ПІБ: {data.get('name', '')}\n"
            summary += f"Телефон: {data.get('phone', '')}\n"
            summary += f"Місто: {data.get('city', '')}\n"
            summary += f"Відділення: {data.get('warehouse', '')}\n\n"
        elif data.get('delivery') == 'Самовивіз':
            summary += "👤 ДАНІ ДЛЯ САМОВИВОЗУ:\n"
            summary += f"ПІБ: {data.get('name', '')}\n"
            summary += f"Телефон: {data.get('phone', '')}\n"
            summary += f"Адреса: Дубовецька 38\n\n"
        
        summary += f"🐟 Замовлення: {data.get('order', '')}\n\n"
        summary += "Все правильно?"
        
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add('✅ Так, відправити!')
        markup.add('◀️ Назад')
        bot.send_message(chat_id, summary, reply_markup=markup)
        user_data[user_id]['step'] = 'confirm'
        
    # Підтвердження
    elif text == '✅ Так, відправити!' and user_data[user_id].get('step') == 'confirm':
        data = user_data[user_id]
        seller_name = data.get('seller', '')
        seller_id = SELLER_IDS.get(seller_name)
        
        order_message = "🔔 НОВЕ ЗАМОВЛЕННЯ!\n\n"
        order_message += f"👤 Продавець: {seller_name}\n"
        order_message += f"🚚 Доставка: {data.get('delivery', '')}\n\n"
        
        if data.get('delivery') == 'Нова Пошта':
            order_message += "📦 ДАНІ ДЛЯ ВІДПРАВКИ:\n"
            order_message += f"ПІБ: {data.get('name', '')}\n"
            order_message += f"Телефон: {data.get('phone', '')}\n"
            order_message += f"Місто: {data.get('city', '')}\n"
            order_message += f"Відділення: {data.get('warehouse', '')}\n\n"
        elif data.get('delivery') == 'Самовивіз':
            order_message += "👤 ДАНІ ДЛЯ САМОВИВОЗУ:\n"
            order_message += f"ПІБ: {data.get('name', '')}\n"
            order_message += f"Телефон: {data.get('phone', '')}\n"
            order_message += f"Адреса: Дубовецька 38\n\n"
        
        order_message += f"🐟 Замовлення: {data.get('order', '')}\n\n"
        username = message.from_user.username
        user_link = f"@{username}" if username else f"ID: {user_id}"
        order_message += f"👤 Від користувача: {user_link}"
        
        try:
            bot.send_message(seller_id, order_message)
            print(f'📤 Замовлення відправлено продавцю {seller_name} (ID: {seller_id})')
        except Exception as e:
            print(f'❌ Помилка відправки: {e}')
        
        bot.send_message(chat_id, 
            '✅ Замовлення відправлено!\n\n'
            'Продавець зв\'яжеться з вами.\n'
            'Дякуємо! 🐟',
            reply_markup=main_menu())
        user_data[user_id] = {}
        
    # Інші кнопки меню
    elif text == '🐟 Наша риба':
        bot.send_message(chat_id,
            '🐟 НАША РИБА 🔥\n\n'
            '🌟 Гаряче копчення:\n'
            '• Форель - ніжна, соковита 🤤\n'
            '• Скумбрія - класика 👌\n\n'
            '✅ Свіжа, щодня!\n'
            '✅ Без хімії!',
            reply_markup=main_menu())
            
    elif text == '💰 Ціни':
        bot.send_message(chat_id,
            '💰 ЦІНИ 💵\n\n'
            '🐟 Гаряче копчення:\n\n'
            '🔸 1 Форель (1 кг) - приблизно 900 грн\n'
            '🔸 1 Скумбрія (1 кг) - приблизно 750 грн\n\n'
            '💡 Точна ціна залежить від розміру риби',
            reply_markup=main_menu())
            
    elif text == '📱 Наші соц мережі':
        bot.send_message(chat_id,
            '📱 НАШІ СОЦ МЕРЕЖІ\n\n'
            '🎵 TikTok Володимира Петровича:\n'
            'tiktok.com/@volodymyr124.0\n\n'
            '🎵 TikTok Інни Яцишиної:\n'
            'tiktok.com/@yatsishyna_inna\n\n'
            'Підписуйтесь! Там багато цікавого! 🔥',
            reply_markup=main_menu())
            
    elif text == '📞 Контакти':
        bot.send_message(chat_id,
            '📞 КОНТАКТИ\n\n'
            '👩 Інна Яцишина:\n'
            '📱 +380 96 703 77 66\n\n'
            '📍 Адреса: Дубовецька 38\n\n'
            '⏰ Графік роботи:\n'
            '• Пн-Пт: 9:00-20:00\n'
            '• Сб-Нд: 10:00-18:00\n\n'
            '💬 Якщо потрібна допомога або щось з\'ясувати -\n'
            'пишіть у Viber на цей номер! 📲',
            reply_markup=main_menu())
            
    elif text == '⭐ Відгуки':
        bot.send_message(chat_id,
            '⭐ ВІДГУКИ\n\n'
            '👤 Олександр:\n'
            '"Найсмачніша форель! 🔥"\n\n'
            '👤 Марина:\n'
            '"Швидка доставка! 👍"\n\n'
            '📊 Рейтинг: ⭐⭐⭐⭐⭐ (4.9/5)',
            reply_markup=main_menu())
    else:
        bot.send_message(chat_id, f'Ви написали: "{text}"\n\nОберіть розділ з меню 👇', reply_markup=main_menu())

print('Запуск...')

# Запуск з автоматичним перезапуском при помилках
while True:
    try:
        bot.infinity_polling(timeout=10, long_polling_timeout=5)
    except Exception as e:
        print(f'❌ Помилка: {e}')
        print('🔄 Перезапуск через 3 секунди...')
        import time
        time.sleep(3)

