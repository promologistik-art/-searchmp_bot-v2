#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
ФИНАЛ2502 - Бот для анализа товаров на Ozon
Главный файл запуска
"""

from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ConversationHandler, MessageHandler, filters
)

from config import (
    BOT_TOKEN, ADMIN_IDS, ADMIN_USERNAMES,
    CRITERIA_CHOICE, CRITERIA_REVENUE, CRITERIA_PRICE,
    CRITERIA_COMPETITORS, CRITERIA_VOLUME, UPLOAD_CATEGORIES
)
from database import get_user_data, load_viewed_categories
from categories import load_cached_categories, collect_categories
from criteria import (
    criteria_start, criteria_choice_handler, criteria_revenue_input,
    criteria_price_input, criteria_competitors_input, criteria_volume_input,
    criteria_cancel
)
from analysis import analyze_command
from upload_handler import upload_command, process_upload, upload_cancel
from handlers import (
    start, help_command, status_command, list_command,
    button_handler, after_analysis_handler, upload_button_handler,
    source_handler, switch_source_handler, show_categories_page
)
from admin_notify import add_user_access, list_users, user_info


def main():
    print("=" * 60)
    print("БОТ ДЛЯ АНАЛИЗА OZON")
    print("=" * 60)
    print("✅ Первые 3 запроса бесплатно")
    print("✅ Загрузка своих категорий через Excel")
    print("✅ Админы имеют безлимит")
    print("✅ Управление пользователями")
    print("=" * 60)

    app = Application.builder().token(BOT_TOKEN).build()

    # Диалог настройки критериев
    crit_conv = ConversationHandler(
        entry_points=[CommandHandler('criteria', criteria_start)],
        states={
            CRITERIA_CHOICE: [CallbackQueryHandler(criteria_choice_handler)],
            CRITERIA_REVENUE: [MessageHandler(filters.TEXT & ~filters.COMMAND, criteria_revenue_input)],
            CRITERIA_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, criteria_price_input)],
            CRITERIA_COMPETITORS: [MessageHandler(filters.TEXT & ~filters.COMMAND, criteria_competitors_input)],
            CRITERIA_VOLUME: [MessageHandler(filters.TEXT & ~filters.COMMAND, criteria_volume_input)],
        },
        fallbacks=[CommandHandler('cancel', criteria_cancel)],
    )

    # Диалог загрузки категорий
    upload_conv = ConversationHandler(
        entry_points=[CommandHandler('upload', upload_command)],
        states={
            UPLOAD_CATEGORIES: [
                MessageHandler(filters.Document.FileExtension("xlsx"), process_upload),
                MessageHandler(filters.Document.FileExtension("xls"), process_upload),
                MessageHandler(filters.ALL & ~filters.COMMAND,
                               lambda u, c: u.message.reply_text("❌ Пожалуйста, загрузите файл Excel (.xlsx или .xls)"))
            ],
        },
        fallbacks=[CommandHandler('cancel', upload_cancel)],
    )

    # Команды для всех пользователей
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("update", collect_categories))
    app.add_handler(CommandHandler("status", status_command))
    app.add_handler(CommandHandler("list", list_command))
    app.add_handler(CommandHandler("analyze", lambda u, c: analyze_command(u, c, ADMIN_IDS, ADMIN_USERNAMES)))

    # Админ-команды
    app.add_handler(CommandHandler("add_user", add_user_access))
    app.add_handler(CommandHandler("users", list_users))
    app.add_handler(CommandHandler("user", user_info))

    # Диалоги
    app.add_handler(crit_conv)
    app.add_handler(upload_conv)

    # Обработчики кнопок
    app.add_handler(CallbackQueryHandler(button_handler, pattern="^(page_|jump_|sel_|do_)"))
    app.add_handler(CallbackQueryHandler(after_analysis_handler, pattern="^after_"))
    app.add_handler(CallbackQueryHandler(source_handler, pattern="^src_"))
    app.add_handler(CallbackQueryHandler(switch_source_handler, pattern="^switch_"))
    app.add_handler(CallbackQueryHandler(upload_button_handler, pattern="^(use_user_cats|goto_list|upload_again)$"))

    print("🚀 Бот запущен! Отправьте /start")
    print("=" * 60)

    app.run_polling()


if __name__ == "__main__":
    main()