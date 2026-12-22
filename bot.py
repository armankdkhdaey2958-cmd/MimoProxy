
import logging
import os
import asyncio
import requests

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

TOKEN = os.getenv("BOT_TOKEN", "")

logging.basicConfig(level=logging.INFO)

# منابع عمومی کانفیگ
SOURCES = [
    "https://raw.githubusercontent.com/ALIILAPRO/MTProtoProxy/main/mtproto.txt",
    "https://raw.githubusercontent.com/ALIILAPRO/Proxy/main/socks5.txt",
]

configs = []
last_update = "هنوز بروزرسانی نشده"


def update_configs():
    global configs, last_update

    new_configs = []

    for url in SOURCES:
        try:
            response = requests.get(url, timeout=20)
            response.raise_for_status()

            for line in response.text.splitlines():
                line = line.strip()

                if line.startswith((
                    "vless://",
                    "vmess://",
                    "trojan://",
                    "ss://",
                    "socks5://",
                    "http://",
                    "https://",
                    "tg://proxy"
                )):
                    new_configs.append(line)

        except Exception as e:
            logging.warning("Source error: %s", e)

    configs = list(dict.fromkeys(new_configs))

    from datetime import datetime
    last_update = datetime.now().strftime("%Y-%m-%d %H:%M")


def menu():
    keyboard = [
        [InlineKeyboardButton("📡 پروکسی تلگرام", callback_data="proxy")],
        [InlineKeyboardButton("🌐 کانفیگ VPN", callback_data="vpn")],
        [InlineKeyboardButton("📊 وضعیت مخزن", callback_data="status")],
        [InlineKeyboardButton("🔄 بروزرسانی منابع", callback_data="refresh")],
        [InlineKeyboardButton("📥 دریافت کانفیگ", callback_data="get")]
    ]

    return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    update_configs()

    await update.message.reply_text(
        "سلام 👋 به MimoProxy خوش آمدی\n\n"
        "ربات رایگان پروکسی و کانفیگ VPN\n"
        "منابع به صورت خودکار بروزرسانی می‌شوند.",
        reply_markup=menu()
    )


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "status":
        await query.message.reply_text(
            f"📊 وضعیت مخزن MimoProxy\n\n"
            f"📦 تعداد منابع: {len(configs)}\n"
            f"🕒 آخرین بروزرسانی: {last_update}\n"
            f"🔄 بروزرسانی: هر ۱۵ دقیقه"
        )

    elif query.data == "refresh":
        await query.message.reply_text("🔄 در حال بروزرسانی منابع...")
        await asyncio.to_thread(update_configs)

        await query.message.reply_text(
            f"✅ بروزرسانی انجام شد\n"
            f"📦 تعداد منابع: {len(configs)}"
        )

    elif query.data == "proxy":
        await query.message.reply_text(
            "📡 منابع پروکسی تلگرام\n\n"
            "برای دریافت منابع از بخش دریافت کانفیگ استفاده کن."
        )

    elif query.data == "vpn":
        await query.message.reply_text(
            "🌐 کانفیگ‌های VPN\n\n"
            "VLESS | VMess | Trojan | Shadowsocks"
        )

    elif query.data == "get":
        if not configs:
            await query.message.reply_text(
                "فعلاً کانفیگی موجود نیست."
            )
            return

        text = "\n\n".join(configs[:10])

        await query.message.reply_text(
            "📥 کانفیگ‌های موجود:\n\n" + text
        )


async def auto_update(context: ContextTypes.DEFAULT_TYPE):
    await asyncio.to_thread(update_configs)


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN تنظیم نشده است")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))

    app.job_queue.run_repeating(
        auto_update,
        interval=900,
        first=10
    )

    app.run_polling()


if __name__ == "__main__":
    main()
