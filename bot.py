"""
OSINT Telegram Bot
Использует только публичные и легальные источники данных.
"""

import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)
from modules.phone import analyze_phone
from modules.ip_domain import analyze_ip, analyze_domain
from modules.email_check import analyze_email
from modules.username import analyze_username
from report import generate_html_report
import config

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# ─── /start ────────────────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "👁 *OBSERVER — OSINT Бот*\n\n"
        "Анализирую публичные данные. Выберите тип запроса:\n\n"
        "📞 `/phone +79991234567` — оператор, регион, мессенджеры\n"
        "🌐 `/domain example.com` — WHOIS, DNS, геолокация\n"
        "🔍 `/ip 8.8.8.8` — геолокация IP\n"
        "📧 `/email user@mail.com` — проверка утечек\n"
        "👤 `/username nickname` — поиск на платформах\n\n"
        "_Бот работает только с публично доступными данными._"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


# ─── /phone ────────────────────────────────────────────────────────────────

async def phone_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Использование: `/phone +79991234567`", parse_mode="Markdown")
        return

    number = context.args[0]
    msg = await update.message.reply_text("🔍 Анализирую номер...")

    result = await asyncio.to_thread(analyze_phone, number)
    html = generate_html_report(query=number, query_type="phone", sections=result)

    await msg.delete()
    await send_report(update, context, number, html, result)


# ─── /domain ───────────────────────────────────────────────────────────────

async def domain_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Использование: `/domain example.com`", parse_mode="Markdown")
        return

    domain = context.args[0].strip().lower()
    msg = await update.message.reply_text("🔍 Анализирую домен...")

    result = await asyncio.to_thread(analyze_domain, domain)
    html = generate_html_report(query=domain, query_type="domain", sections=result)

    await msg.delete()
    await send_report(update, context, domain, html, result)


# ─── /ip ───────────────────────────────────────────────────────────────────

async def ip_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Использование: `/ip 8.8.8.8`", parse_mode="Markdown")
        return

    ip = context.args[0].strip()
    msg = await update.message.reply_text("🔍 Анализирую IP...")

    result = await asyncio.to_thread(analyze_ip, ip)
    html = generate_html_report(query=ip, query_type="ip", sections=result)

    await msg.delete()
    await send_report(update, context, ip, html, result)


# ─── /email ────────────────────────────────────────────────────────────────

async def email_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Использование: `/email user@mail.com`", parse_mode="Markdown")
        return

    email = context.args[0].strip()
    msg = await update.message.reply_text("🔍 Проверяю email...")

    result = await asyncio.to_thread(analyze_email, email)
    html = generate_html_report(query=email, query_type="email", sections=result)

    await msg.delete()
    await send_report(update, context, email, html, result)


# ─── /username ─────────────────────────────────────────────────────────────

async def username_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Использование: `/username nickname`", parse_mode="Markdown")
        return

    username = context.args[0].strip().lstrip("@")
    msg = await update.message.reply_text(f"🔍 Ищу @{username} на платформах...")

    result = await asyncio.to_thread(analyze_username, username)
    html = generate_html_report(query=username, query_type="username", sections=result)

    await msg.delete()
    await send_report(update, context, username, html, result)


# ─── helpers ───────────────────────────────────────────────────────────────

async def send_report(update, context, query, html: str, result: dict):
    """Отправляет краткую сводку в чат и HTML-файл."""
    summary = result.get("summary", "")
    caption = f"👁 *OBSERVER* — `{query}`\n\n{summary}"

    # Отправляем HTML как файл
    import io
    filename = f"observer_{query.replace('+', '').replace('@', '').replace('.', '_')}.html"
    html_bytes = html.encode("utf-8")
    file_obj = io.BytesIO(html_bytes)
    file_obj.name = filename

    await update.message.reply_text(caption, parse_mode="Markdown")
    await update.message.reply_document(
        document=file_obj,
        filename=filename,
        caption="📄 Полный отчёт"
    )


# ─── main ──────────────────────────────────────────────────────────────────

def main():
    app = Application.builder().token(config.BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("phone", phone_cmd))
    app.add_handler(CommandHandler("domain", domain_cmd))
    app.add_handler(CommandHandler("ip", ip_cmd))
    app.add_handler(CommandHandler("email", email_cmd))
    app.add_handler(CommandHandler("username", username_cmd))

    logger.info("Bot started")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
