import os
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters

TELEGRAM_TOKEN = os.getenv("8370082744:AAEYcueiX9q5Edku-5j4Gbq6gUm2AAbT_Kk")

chats = {}
waiting_users = []

async def start(update: Update, context):
    keyboard = [[InlineKeyboardButton("🔍 Найти собеседника", callback_data="find")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "👋 Привет!\n\nНажми кнопку, чтобы найти собеседника:",
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    if query.data == "find":
        if waiting_users:
            partner_id = waiting_users.pop(0)
            chats[user_id] = partner_id
            chats[partner_id] = user_id
            await context.bot.send_message(partner_id, "✅ Собеседник найден! Можете писать друг другу.\n\n❌ /stop — завершить чат")
            await query.edit_message_text("✅ Собеседник найден! Пишите.\n\n❌ /stop — завершить чат")
        else:
            if user_id not in waiting_users and user_id not in chats:
                waiting_users.append(user_id)
                await query.edit_message_text("🔍 Ищем собеседника...\n\n❌ /cancel — отменить поиск")
            else:
                await query.edit_message_text("⏳ Вы уже в чате или в поиске. Используйте /stop чтобы выйти.")

async def cancel(update: Update, context):
    user_id = update.effective_user.id
    if user_id in waiting_users:
        waiting_users.remove(user_id)
        await update.message.reply_text("Поиск отменён. /start чтобы начать заново.")
    else:
        await update.message.reply_text("Вы не в поиске.")

async def stop(update: Update, context):
    user_id = update.effective_user.id
    partner_id = chats.pop(user_id, None)
    if partner_id:
        chats.pop(partner_id, None)
        await update.message.reply_text("❌ Чат завершён. /start чтобы найти нового собеседника.")
        await context.bot.send_message(partner_id, "❌ Собеседник покинул чат. /start чтобы найти нового.")
    else:
        await update.message.reply_text("Вы не в чате. /start чтобы начать.")

async def message_handler(update: Update, context):
    user_id = update.effective_user.id
    if user_id in chats:
        partner_id = chats[user_id]
        await context.bot.copy_message(chat_id=partner_id, from_chat_id=user_id, message_id=update.message.message_id)
    else:
        await update.message.reply_text("Вы не в чате. Нажмите /start и найдите собеседника.")

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("cancel", cancel))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))
    print("Чат-бот запущен!")
    app.run_polling()

if __name__ == "__main__":
    main()
