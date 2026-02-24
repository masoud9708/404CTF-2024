import os
import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters


PHONE_RE = re.compile(r"^09\d{9}$")
NATIONAL_ID_RE = re.compile(r"^\d{10}$")


@dataclass
class PersonRecord:
    source_db: str
    full_name: str
    national_id: str
    phone: str


class MultiDBSearcher:
    def __init__(self, db_paths: Iterable[str]) -> None:
        self.db_paths = [Path(p).expanduser().resolve() for p in db_paths]

    def search(self, query: str) -> list[PersonRecord]:
        query = query.strip()
        if not query:
            return []

        if PHONE_RE.match(query):
            where_clause = "phone = ?"
            params = (query,)
        elif NATIONAL_ID_RE.match(query):
            where_clause = "national_id = ?"
            params = (query,)
        else:
            where_clause = "full_name LIKE ?"
            params = (f"%{query}%",)

        results: list[PersonRecord] = []
        sql = f"""
            SELECT full_name, national_id, phone
            FROM people
            WHERE {where_clause}
            LIMIT 30
        """

        for db_path in self.db_paths:
            if not db_path.exists():
                continue

            try:
                with sqlite3.connect(db_path) as conn:
                    rows = conn.execute(sql, params).fetchall()
                    for row in rows:
                        results.append(
                            PersonRecord(
                                source_db=db_path.name,
                                full_name=row[0],
                                national_id=row[1],
                                phone=row[2],
                            )
                        )
            except sqlite3.Error:
                continue

        return results


def format_results(records: list[PersonRecord]) -> str:
    if not records:
        return "نتیجه‌ای پیدا نشد."

    lines = [f"{idx+1}) {r.full_name} | {r.national_id} | {r.phone} | DB: {r.source_db}" for idx, r in enumerate(records)]
    return "\n".join(lines)


def get_searcher() -> MultiDBSearcher:
    db_paths_raw = os.getenv("DB_PATHS", "")
    if not db_paths_raw:
        raise RuntimeError("DB_PATHS env var is required")

    db_paths = [p.strip() for p in db_paths_raw.split(",") if p.strip()]
    if not db_paths:
        raise RuntimeError("At least one DB path is required in DB_PATHS")

    return MultiDBSearcher(db_paths=db_paths)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "سلام 👋\n"
        "شماره موبایل، کد ملی یا نام‌و‌نام‌خانوادگی را ارسال کنید تا جستجو انجام شود."
    )


async def handle_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    searcher = context.application.bot_data["searcher"]
    query = (update.message.text or "").strip()
    records = searcher.search(query)
    await update.message.reply_text(format_results(records))



def main() -> None:
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN env var is required")

    searcher = get_searcher()
    app = ApplicationBuilder().token(token).build()
    app.bot_data["searcher"] = searcher

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_query))

    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
