import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
import database as db

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

WELCOME = (
    "👋 Welcome to Flashcard Bot!\n\n"
    "Commands:\n"
    "  /add word - translation  — add a word pair\n"
    "  /quiz                    — start a quiz\n"
    "  /list                    — show all your words\n"
    "  /delete word             — remove a word\n"
    "  /stats                   — today's score\n"
)


async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(WELCOME)


async def cmd_add(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    args = " ".join(ctx.args)
    if " - " not in args:
        await update.message.reply_text("Usage: /add word - translation")
        return
    word, translation = args.split(" - ", 1)
    db.add_word(update.effective_user.id, word, translation)
    await update.message.reply_text(f"✅ Added: {word.strip()} — {translation.strip()}")


async def cmd_list(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    words = db.get_all_words(update.effective_user.id)
    if not words:
        await update.message.reply_text("No words yet. Use /add to add some.")
        return
    lines = [f"{i+1}. {w} — {t}" for i, (w, t) in enumerate(words)]
    await update.message.reply_text("\n".join(lines))


async def cmd_delete(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not ctx.args:
        await update.message.reply_text("Usage: /delete word")
        return
    word = " ".join(ctx.args)
    removed = db.delete_word(update.effective_user.id, word)
    if removed:
        await update.message.reply_text(f"🗑 Deleted: {word}")
    else:
        await update.message.reply_text(f"Word '{word}' not found.")


async def cmd_stats(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    correct, total = db.get_today_stats(update.effective_user.id)
    await update.message.reply_text(f"📊 Today: {correct}/{total} correct")


async def send_quiz_question(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    pair = db.get_random_word(update.effective_user.id)
    if not pair:
        ctx.user_data.pop("quiz_current", None)
        await update.message.reply_text("No words to quiz. Add some with /add.")
        return
    word, translation = pair
    ctx.user_data["quiz_current"] = translation
    await update.message.reply_text(f"❓ Translate: *{word}*", parse_mode="Markdown")


async def cmd_quiz(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await send_quiz_question(update, ctx)


async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if "quiz_current" not in ctx.user_data:
        return
    answer = update.message.text.strip().lower()
    correct_answer = ctx.user_data["quiz_current"].strip().lower()
    uid = update.effective_user.id
    if answer == correct_answer:
        db.record_attempt(uid, True)
        await update.message.reply_text("✅ Correct!")
    else:
        db.record_attempt(uid, False)
        await update.message.reply_text(f"❌ Wrong! Answer: {ctx.user_data['quiz_current']}")
    await send_quiz_question(update, ctx)


def main():
    db.init_db()
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("add", cmd_add))
    app.add_handler(CommandHandler("list", cmd_list))
    app.add_handler(CommandHandler("delete", cmd_delete))
    app.add_handler(CommandHandler("stats", cmd_stats))
    app.add_handler(CommandHandler("quiz", cmd_quiz))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot started.")
    app.run_polling()


if __name__ == "__main__":
    main()
