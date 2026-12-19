import json
from pathlib import Path

from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    ContextTypes, filters
)

from config import BOT_TOKEN

DB = Path("catalog.json")


def load_catalog():
    if not DB.exists():
        return {}
    return json.loads(DB.read_text(encoding="utf-8"))


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎬 Cinema 4K\n\n"
        "Напиши название фильма для поиска.\n"
        "/catalog — каталог\n"
        "/id — твой Telegram ID"
    )


async def get_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Твой ID: {update.effective_user.id}"
    )


async def catalog(update: Update, context: ContextTypes.DEFAULT_TYPE):
    movies = load_catalog()

    if not movies:
        await update.message.reply_text("Каталог пока пуст.")
        return

    await update.message.reply_text(
        "🎞 Каталог:\n\n" + "\n".join(movies.keys())
    )


async def upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    import os

    admin_id = os.getenv("ADMIN_ID", "")
    if str(update.effective_user.id) != admin_id:
        return

    message = update.message
    title = (message.caption or "").strip()

    if not title:
        await message.reply_text("Отправь видео с названием в подписи.")
        return

    movies = load_catalog()
    movies[title] = message.video.file_id
    DB.write_text(
        json.dumps(movies, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    await message.reply_text(f"✅ Добавлено: {title}")


async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text.strip().casefold()
    movies = load_catalog()

    for title, file_id in movies.items():
        if query in title.casefold():
            await update.message.reply_video(
                video=file_id,
                caption=f"🎬 {title}"
            )
            return

    await update.message.reply_text("❌ Фильм не найден.")


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("id", get_id))
    app.add_handler(CommandHandler("catalog", catalog))
    app.add_handler(MessageHandler(filters.VIDEO, upload))
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND, search
    ))

    print("Cinema 4K запущен!")
    app.run_polling()


if __name__ == "__main__":
    main()