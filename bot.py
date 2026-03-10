import os
import logging
from telegram import *
from telegram.ext import *

TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

filters_db = {}
welcome_text = {}
welcome_image = {}
warnings = {}
invite_leaderboard = {}

# START
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_chat.type == "private":

        keyboard = [
            [InlineKeyboardButton("➕ Add To Group", url="https://t.me/Novazonexi_bot?startgroup=true")],
            [InlineKeyboardButton("Help", callback_data="help")]
        ]

        text = (
        "Welcome to NovaZoneXi Protection Bot\n\n"
        "The first community-driven anime universe — evolving like a living comic.\n\n"
        "Protect your community with powerful tools."
        )

        await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

# HELP
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = """
Admin Commands

/configure
/ban @user
/unban @user
/mute @user
/unmute @user
/warn @user

/setwelcome text
/setwelcomeimg (reply image)

/filter word reply
/removefilter word
/delfilters

/tagall message
/resetlb
"""

    await update.message.reply_text(text)

# CONFIGURE PANEL
async def configure(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        [InlineKeyboardButton("🛡 Group Protection", callback_data="protection")],
        [InlineKeyboardButton("👋 Greetings", callback_data="greetings")],
        [InlineKeyboardButton("💡 Filters", callback_data="filters")],
        [InlineKeyboardButton("Open in Private", url="https://t.me/Novazonexi_bot")]
    ]

    await update.message.reply_text(
        "🛠 NovaZoneXi Console",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# BUTTON SYSTEM
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    await query.answer()

    data = query.data

# GROUP PROTECTION
    if data == "protection":

        keyboard = [
            [
                InlineKeyboardButton("🛡 Anti Raid", callback_data="antiraid"),
                InlineKeyboardButton("🌊 Flood Control", callback_data="flood")
            ],
            [
                InlineKeyboardButton("❌ Scam Blocker", callback_data="scam")
            ],
            [
                InlineKeyboardButton("⬅ Back", callback_data="back_main")
            ]
        ]

        await query.edit_message_text(
            "🛡 Group Protection Settings",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# GREETINGS
    elif data == "greetings":

        keyboard = [
            [InlineKeyboardButton("Set Welcome Message", callback_data="setwelcome")],
            [InlineKeyboardButton("Welcome Messages ✅", callback_data="togglewelcome")],
            [InlineKeyboardButton("Join Captcha ❌", callback_data="captcha")],
            [InlineKeyboardButton("⬅ Back", callback_data="back_main")]
        ]

        await query.edit_message_text(
            "👋 Greeting Options\n\n"
            "Welcome Status: Enabled\n"
            "Join Captcha Status: Disabled",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# FILTER PANEL
    elif data == "filters":

        keyboard = [
            [InlineKeyboardButton("➕ Add Filter", callback_data="addfilter")],
            [InlineKeyboardButton("➖ Remove Filter", callback_data="removefilter")],
            [InlineKeyboardButton("🗑 Delete All Filters", callback_data="deletefilters")],
            [InlineKeyboardButton("⬅ Back", callback_data="back_main")]
        ]

        await query.edit_message_text(
            "💡 Filters Panel",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# BACK BUTTON
    elif data == "back_main":

        keyboard = [
            [InlineKeyboardButton("🛡 Group Protection", callback_data="protection")],
            [InlineKeyboardButton("👋 Greetings", callback_data="greetings")],
            [InlineKeyboardButton("💡 Filters", callback_data="filters")]
        ]

        await query.edit_message_text(
            "🛠 NovaZoneXi Console",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# WELCOME TEXT
async def setwelcome(update: Update, context: ContextTypes.DEFAULT_TYPE):

    chat = update.effective_chat.id
    text = " ".join(context.args)

    welcome_text[chat] = text

    await update.message.reply_text("✅ Welcome message saved")

# WELCOME IMAGE
async def setwelcomeimg(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.message.reply_to_message.photo:

        chat = update.effective_chat.id
        photo = update.message.reply_to_message.photo[-1].file_id

        welcome_image[chat] = photo

        await update.message.reply_text("✅ Welcome image saved")

# MEMBER JOIN
async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):

    for member in update.message.new_chat_members:

        chat = update.effective_chat.id

        text = welcome_text.get(chat, f"Welcome {member.mention_html()} to NovaZoneXi")

        img = welcome_image.get(chat)

        if img:

            await update.message.reply_photo(
                photo=img,
                caption=text,
                parse_mode="HTML"
            )

        else:

            await update.message.reply_text(text, parse_mode="HTML")

# FILTER COMMAND
async def filter_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    chat = update.effective_chat.id
    word = context.args[0]
    reply = " ".join(context.args[1:])

    if chat not in filters_db:
        filters_db[chat] = {}

    filters_db[chat][word] = reply

    await update.message.reply_text("✅ Filter added")

# REMOVE FILTER
async def removefilter(update: Update, context: ContextTypes.DEFAULT_TYPE):

    chat = update.effective_chat.id
    word = context.args[0]

    if word in filters_db.get(chat, {}):

        del filters_db[chat][word]

        await update.message.reply_text("Filter removed")

# DELETE ALL FILTERS
async def delfilters(update: Update, context: ContextTypes.DEFAULT_TYPE):

    chat = update.effective_chat.id
    filters_db[chat] = {}

    await update.message.reply_text("All filters deleted")

# FILTER LISTENER
async def check_filters(update: Update, context: ContextTypes.DEFAULT_TYPE):

    chat = update.effective_chat.id
    text = update.message.text

    if chat in filters_db:

        for word in filters_db[chat]:

            if word.lower() in text.lower():

                await update.message.reply_text(filters_db[chat][word])

# TAG ALL
async def tagall(update: Update, context: ContextTypes.DEFAULT_TYPE):

    admins = await context.bot.get_chat_administrators(update.effective_chat.id)

    text = " ".join([f"@{a.user.username}" for a in admins if a.user.username])

    await update.message.reply_text(text)

# MAIN
def main():

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("configure", configure))

    app.add_handler(CommandHandler("setwelcome", setwelcome))
    app.add_handler(CommandHandler("setwelcomeimg", setwelcomeimg))

    app.add_handler(CommandHandler("filter", filter_command))
    app.add_handler(CommandHandler("removefilter", removefilter))
    app.add_handler(CommandHandler("delfilters", delfilters))

    app.add_handler(CommandHandler("tagall", tagall))

    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_filters))

    app.add_handler(CallbackQueryHandler(buttons))

    print("NovaZoneXi Bot Running...")

    app.run_polling()

if __name__ == "__main__":
    main()