from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
import asyncio, json, os, random

TOKEN = os.environ['TOKEN']  # ضع التوكن في متغير البيئة
ADMINS = [123456789]  # ضع معرف تيليجرام الخاص بك

POINTS_FILE = "points.json"
WAITING_FILE = "waiting.json"

if os.path.exists(POINTS_FILE):
    with open(POINTS_FILE, "r") as f:
        POINTS = json.load(f)
else:
    POINTS = {}

if os.path.exists(WAITING_FILE):
    with open(WAITING_FILE, "r") as f:
        waiting_players = json.load(f)
else:
    waiting_players = []

join_open = False

GAMES = {
    "game1": "🌍 لعبة اسم/بلد/حيوان/نبات/جماد",
    "game2": "🏁 لعبة الروليت",
    "game3": "🗣 لعبة برا السالفة",
    "game4": "🎯 لعبة مين الامبوستر",
    "game5": "🧩 لعبة ترتيب الجمل",
    "game6": "🎭 لعبة المافيا",
    "game7": "🚩 لعبة الأعلام",
    "game8": "🙋 لعبة مين أنا؟"
}

def save_points():
    with open(POINTS_FILE, "w") as f:
        json.dump(POINTS, f)

def save_waiting():
    with open(WAITING_FILE, "w") as f:
        json.dump(waiting_players, f)

def is_admin(user_id):
    return user_id in ADMINS

async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    buttons = [[InlineKeyboardButton(name, callback_data=key)] for key, name in GAMES.items()]
    reply = InlineKeyboardMarkup(buttons)
    await update.message.reply_text("اختر اللعبة 👇", reply_markup=reply)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ أنت غير مسموح لك باستخدام هذا البوت!")
        return
    await show_main_menu(update, context)

async def open_join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global join_open, waiting_players
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ أنت غير مسموح لك باستخدام هذا البوت!")
        return
    join_open = True
    waiting_players = []
    save_waiting()
    await update.message.reply_text("✅ الانضمام للعبة مفتوح الآن! اكتب /join للانضمام.")

async def close_join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global join_open
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ أنت غير مسموح لك باستخدام هذا البوت!")
        return
    join_open = False
    await update.message.reply_text("⛔ الانضمام للعبة مغلق الآن!")

async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global waiting_players
    user = update.effective_user
    if not join_open:
        await update.message.reply_text("⛔ الانضمام مغلق الآن!")
        return
    if user.id in waiting_players:
        await update.message.reply_text("⚠️ أنت بالفعل في اللعبة!")
        return
    waiting_players.append(user.id)
    save_waiting()
    await update.message.reply_text(f"✅ تم إضافتك للعبة. اللاعبين الحاليين: {len(waiting_players)}")

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not is_admin(query.from_user.id):
        await query.edit_message_text("⛔ أنت غير مسموح لك باستخدام هذا البوت!")
        return

    game_text = GAMES.get(query.data, "❌ هذه اللعبة غير موجودة!")
    await query.edit_message_text(text=f"{game_text}\n⏳ اللعبة بدأت...")
    await asyncio.sleep(2)

    if waiting_players:
        winner_id = random.choice(waiting_players)
        POINTS[str(winner_id)] = POINTS.get(str(winner_id), 0) + 17
        save_points()
        await query.message.reply_text(f"🏆 الفائز هو: {winner_id}\n💰 نقاطه: {POINTS[str(winner_id)]}")
    else:
        await query.message.reply_text("⚠️ لم ينضم أي لاعب للعبة.")

    await show_main_menu(update, context)

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("openjoin", open_join))
app.add_handler(CommandHandler("closejoin", close_join))
app.add_handler(CommandHandler("join", join))
app.add_handler(CallbackQueryHandler(button))

app.run_polling()
