# Telegram Lookup Bot (SQLite)

یک نمونه‌ی ساده برای ساخت ربات تلگرام که داخل چند دیتابیس SQLite جستجو می‌کند و نتیجه را بر اساس:

- شماره موبایل (`09xxxxxxxxx`)
- کد ملی (`10 رقم`)
- نام و نام خانوادگی (`LIKE`)

برمی‌گرداند.

## 1) پیش‌نیاز

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2) ساخت دیتابیس نمونه

هر دیتابیس باید جدول `people` داشته باشد:

```sql
CREATE TABLE people (
    full_name TEXT NOT NULL,
    national_id TEXT NOT NULL,
    phone TEXT NOT NULL
);
```

## 3) تنظیم متغیرهای محیطی

```bash
export BOT_TOKEN="YOUR_TELEGRAM_BOT_TOKEN"
export DB_PATHS="/path/db1.sqlite,/path/db2.sqlite,/path/db3.sqlite"
```

## 4) اجرا

```bash
python bot.py
```

## نکات امنیتی/حقوقی

- فقط روی داده‌هایی که مجوز قانونی پردازش آن‌ها را دارید اجرا کنید.
- بهتر است دسترسی به ربات را محدود کنید (مثلاً بررسی `chat_id` مجاز).
- در محیط واقعی، لاگ‌برداری از کوئری‌ها را با دقت و با رعایت حریم خصوصی انجام دهید.
