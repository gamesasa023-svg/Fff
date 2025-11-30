import json
import random
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = "8247644508:AAGc8p8UrO3mo740IN2gcfZO1WGQNFQRSmE"
ADMIN_ID = 7316706820  # ضع ايدي الادمن
users = set()
banned_users = set()
waiting_for_ban = set()
waiting_for_unban = set()
broadcast_mode = set()
tasbeeh_counter = {}

# ===================== تحميل الملفات =====================
def load_json(file_name):
    try:
        with open(file_name, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        print(f"⚠️ الملف {file_name} غير موجود: {file_name}")
        return {}

ahadith = load_json("ahadith.json")
ad3ya = load_json("ad3ya.json")
azkar = load_json("azkar.json")
stories = load_json("stories.json")
quran_data = load_json("quran.json")

names_of_allah = "✨ أسماء الله الحسنى كاملة: الله – الرحمن – الرحيم – الملك – القدوس – ... إلخ"

# ===================== الكيبورد =====================
def main_keyboard(is_admin=False):
    keyboard = [
        [KeyboardButton("📖 أحاديث"), KeyboardButton("🤲 أدعية")],
        [KeyboardButton("🔁 التسبيح"), KeyboardButton("✨ أسماء الله الحسنى")],
        [KeyboardButton("📚 قصص الأنبياء"), KeyboardButton("📖 القرآن الكريم")],
        [KeyboardButton("🌅 أذكار")]
    ]
    if is_admin:
        keyboard.append([KeyboardButton("⚙️ إدارة البوت")])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def admin_keyboard():
    keyboard = [
        [KeyboardButton("📊 عدد المستخدمين"), KeyboardButton("📢 إذاعة")],
        [KeyboardButton("⛔ حظر"), KeyboardButton("✅ رفع الحظر")],
        [KeyboardButton("↩️ رجوع")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

# ===================== /start =====================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.chat_id
    users.add(uid)
    is_admin = (uid == ADMIN_ID)
    if uid not in tasbeeh_counter:
        tasbeeh_counter[uid] = 0
    await update.message.reply_text(
        "✨ مرحبًا بك في البوت الإسلامي 🌙✨",
        reply_markup=main_keyboard(is_admin)
    )

# ===================== التعامل مع الرسائل =====================
async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    uid = update.message.chat_id

    if uid in banned_users:
        return

    # ======= انتظار الحظر =======
    if uid in waiting_for_ban:
        try:
            target_id = int(text)
            banned_users.add(target_id)
            waiting_for_ban.remove(uid)
            await update.message.reply_text(f"⛔ تم حظر المستخدم: {target_id}")
        except:
            await update.message.reply_text("❌ الرجاء ارسال رقم صحيح")
        return

    # ======= انتظار رفع الحظر =======
    if uid in waiting_for_unban:
        try:
            target_id = int(text)
            banned_users.discard(target_id)
            waiting_for_unban.remove(uid)
            await update.message.reply_text(f"✅ تم رفع الحظر عن المستخدم: {target_id}")
        except:
            await update.message.reply_text("❌ الرجاء ارسال رقم صحيح")
        return

    # ======= إذاعة =======
    if uid in broadcast_mode:
        for u in users:
            if u not in banned_users:
                try:
                    await context.bot.send_message(chat_id=u, text=text)
                except:
                    pass
        broadcast_mode.remove(uid)
        await update.message.reply_text("📢 تم الإذاعة لجميع المستخدمين")
        return

    # ======= الأقسام العامة =======
    if text == "📖 أحاديث":
        if ahadith:
            await update.message.reply_text(random.choice(list(ahadith.values())))
        else:
            await update.message.reply_text("⚠️ ملف الأحاديث فارغ أو غير موجود")
    elif text == "🤲 أدعية":
        if ad3ya:
            await update.message.reply_text(random.choice(list(ad3ya.values())))
        else:
            await update.message.reply_text("⚠️ ملف الأدعية فارغ أو غير موجود")
    elif text == "🔁 التسبيح":
        tasbeeh_counter[uid] += 1
        await update.message.reply_text(f"🔁 عدد التسبيحات: {tasbeeh_counter[uid]}")
    elif text == "✨ أسماء الله الحسنى":
        await update.message.reply_text(names_of_allah)
    elif text == "🌅 أذكار":
        if azkar:
            # لو azkar قاموس
            if isinstance(azkar, dict):
                await update.message.reply_text("\n".join(azkar.values()))
            else:
                await update.message.reply_text("\n".join(azkar))
        else:
            await update.message.reply_text("⚠️ ملف الأذكار فارغ أو غير موجود")
    elif text == "📖 القرآن الكريم":
        if not quran_data:
            await update.message.reply_text("⚠️ ملف القرآن غير موجود")
            return
        keys = list(quran_data.keys())
        keyboard = []
        row = []
        for i, sura in enumerate(keys, 1):
            row.append(KeyboardButton(sura))
            if i % 2 == 0:
                keyboard.append(row)
                row = []
        if row: keyboard.append(row)
        keyboard.append([KeyboardButton("↩️ رجوع")])
        await update.message.reply_text("📖 اختر السورة:", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
    elif text in quran_data:
        ayat_text = "\n".join(quran_data[text])
        await update.message.reply_text(f"📖 سورة {text}:\n\n{ayat_text}")
    elif text == "📚 قصص الأنبياء":
        sections = list(stories.keys())
        keyboard = [[KeyboardButton(section)] for section in sections]
        keyboard.append([KeyboardButton("↩️ رجوع")])
        await update.message.reply_text("📚 اختر القسم:", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
    elif text in stories:
        story_text = "\n".join(stories[text])
        await update.message.reply_text(story_text)
    elif text == "↩️ رجوع":
        is_admin = (uid == ADMIN_ID)
        await update.message.reply_text("✨ رجوع للقائمة الرئيسية", reply_markup=main_keyboard(is_admin))

    # ======= قسم الأدمن =======
    elif uid == ADMIN_ID and text == "⚙️ إدارة البوت":
        await update.message.reply_text("⚙️ قسم إدارة البوت:", reply_markup=admin_keyboard())
    elif uid == ADMIN_ID and text == "📊 عدد المستخدمين":
        await update.message.reply_text(f"📊 عدد المستخدمين: {len(users)}")
    elif uid == ADMIN_ID and text == "⛔ حظر":
        waiting_for_ban.add(uid)
        await update.message.reply_text("⛔ من فضلك ابعت رقم المستخدم للحظر")
    elif uid == ADMIN_ID and text == "✅ رفع الحظر":
        waiting_for_unban.add(uid)
        await update.message.reply_text("✅ من فضلك ابعت رقم المستخدم لرفع الحظر")
    elif uid == ADMIN_ID and text == "📢 إذاعة":
        broadcast_mode.add(uid)
        await update.message.reply_text("📢 أرسل الرسالة للبث لجميع المستخدمين")

# ===================== تشغيل البوت =====================
def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))
    app.run_polling()

if __name__ == "__main__":
    main()