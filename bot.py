import telebot
import sqlite3

# আপনার নতুন বোটের টোকেন এখানে বসানো হলো
BOT_TOKEN = '8512416090:AAFarIi9hRO3OH4cqZ4pAQTVroa28ckyeMQ' 
bot = telebot.TeleBot(BOT_TOKEN)

# --- ডাটাবেস ফাংশনালিটি (আগের মতোই) ---
# এই সেকশনটি ফাইল-ভিত্তিক ডাটাবেস (users.db) পরিচালনা করে।

def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            balance REAL DEFAULT 0.0,
            tasks_completed INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

def add_user_if_not_exists(user_id, username):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)', (user_id, username))
    conn.commit()
    conn.close()

def get_user_data(user_id):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('SELECT balance, tasks_completed FROM users WHERE user_id = ?', (user_id,))
    data = cursor.fetchone()
    conn.close()
    return data 

def update_task_count(user_id, amount_to_add):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET tasks_completed = tasks_completed + 1, balance = balance + ? WHERE user_id = ?', 
                   (amount_to_add, user_id))
    conn.commit()
    conn.close()


# --- টেলিগ্রাম হ্যান্ডেলার ---

# মেনু বাটন সেটআপ (সব বাটন যোগ করা হলো)
menu_keyboard = telebot.types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
menu_keyboard.add(
    telebot.types.KeyboardButton('MENU 🏠'),
    telebot.types.KeyboardButton('PROFILE 👤'),
    telebot.types.KeyboardButton('TASK 🏅'),
    telebot.types.KeyboardButton('PREMIUM ✨'),
    telebot.types.KeyboardButton('VERIFY 💎'), # যোগ করা হলো
    telebot.types.KeyboardButton('REFER 📢'),
    telebot.types.KeyboardButton('SUPPORT ☎️'), # যোগ করা হলো
    telebot.types.KeyboardButton('HISTORY 📃'), # যোগ করা হলো
    telebot.types.KeyboardButton('WITHDRAW 🏦')
)

# /start কমান্ড হ্যান্ডেলার
@bot.message_handler(commands=['start'])
def start_message(message):
    user_id = message.chat.id
    username = message.chat.username if message.chat.username else 'N/A'
    add_user_if_not_exists(user_id, username)
    
    bot.send_message(user_id, 
                     'স্বাগতম! আপনার প্রিমিয়াম আর্নিং বোট চালু হয়েছে। নিচের বাটনগুলি ব্যবহার করুন:', 
                     reply_markup=menu_keyboard)

# PROFILE 👤 হ্যান্ডেলার
@bot.message_handler(func=lambda message: message.text == 'PROFILE 👤')
def profile(message):
    user_id = message.chat.id
    balance, tasks_completed = get_user_data(user_id)
    
    profile_text = (
        f"👤 **আপনার প্রোফাইল**\n"
        f"--------------------------\n"
        f"💰 বর্তমান ব্যালেন্স: ${balance:.2f}\n"
        f"🏅 মোট সম্পন্ন টাস্ক: {tasks_completed} টি\n"
        f"✨ ইউজার আইডি: `{user_id}`"
    )
    bot.send_message(user_id, profile_text, parse_mode='Markdown')

# TASK 🏅 হ্যান্ডেলার 
@bot.message_handler(func=lambda message: message.text == 'TASK 🏅')
def task(message):
    task_keyboard = telebot.types.InlineKeyboardMarkup()
    task_button = telebot.types.InlineKeyboardButton("💰 $10.00 টাস্ক কমপ্লিট করুন", callback_data='task_10') 
    task_keyboard.add(task_button)
    
    bot.send_message(message.chat.id, 
                     '🏅 টাস্ক সেকশন। নিচের বাটনে ক্লিক করে $10.00 উপার্জন করুন:',
                     reply_markup=task_keyboard)

# ইনলাইন বাটন ক্যোয়ারী হ্যান্ডেলার
@bot.callback_query_handler(func=lambda call: call.data.startswith('task_'))
def handle_task_completion(call):
    user_id = call.message.chat.id
    try:
        amount = float(call.data.split('_')[1])
        update_task_count(user_id, amount)
        balance, _ = get_user_data(user_id)
        
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"✅ সফল! আপনি ${amount:.2f} উপার্জন করেছেন।\n\n💰 বর্তমান ব্যালেন্স: ${balance:.2f}",
            parse_mode='Markdown'
        )
        
    except Exception as e:
        bot.answer_callback_query(call.id, "❌ একটি সমস্যা হয়েছে। আবার চেষ্টা করুন।")
        print(f"Error in task completion: {e}")


# --- বাদ পড়া বাটনগুলির হ্যান্ডেলার ---

@bot.message_handler(func=lambda message: message.text == 'MENU 🏠')
def menu(message):
    bot.send_message(message.chat.id, '🏠 আপনি এখন প্রধান মেনুতে আছেন।')

@bot.message_handler(func=lambda message: message.text == 'PREMIUM ✨')
def premium(message):
    bot.send_message(message.chat.id, '✨ প্রিমিয়াম সুবিধা সম্পর্কে বিস্তারিত এখানে দেখুন।')

@bot.message_handler(func=lambda message: message.text == 'VERIFY 💎') # নতুন ফাংশন
def verify(message):
    bot.send_message(message.chat.id, '💎 অ্যাকাউন্ট ভেরিফিকেশনের জন্য নির্দেশনা দেওয়া হলো...')

@bot.message_handler(func=lambda message: message.text == 'REFER 📢')
def refer(message):
    bot.send_message(message.chat.id, '📢 আপনার রেফারেল লিঙ্ক তৈরি হচ্ছে...')

@bot.message_handler(func=lambda message: message.text == 'SUPPORT ☎️') # নতুন ফাংশন
def support(message):
    bot.send_message(message.chat.id, '☎️ সহায়তার জন্য এখানে যোগাযোগ করুন।')

@bot.message_handler(func=lambda message: message.text == 'HISTORY 📃') # নতুন ফাংশন
def history(message):
    bot.send_message(message.chat.id, '📃 আপনার লেনদেনের ইতিহাস লোড হচ্ছে...')

@bot.message_handler(func=lambda message: message.text == 'WITHDRAW 🏦')
def withdraw(message):
    balance, _ = get_user_data(message.chat.id)
    bot.send_message(message.chat.id, f'🏦 আপনার বর্তমান ব্যালেন্স ${balance:.2f}। উত্তোলনের জন্য এই অপশনটি পরে যোগ করা হবে।')

# মূল প্রোগ্রাম শুরু
if __name__ == '__main__':
    init_db()  # ডেটাবেস সেটআপ
    print("প্রিমিয়াম বোট (ডেটাবেস সহ) চালু হচ্ছে...")
    bot.infinity_polling()
