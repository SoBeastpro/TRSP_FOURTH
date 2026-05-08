import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
if not DATABASE_URL.startswith("postgresql"):
    raise RuntimeError("DATABASE_URL не найден в .env")

engine = create_engine(DATABASE_URL)

print("Запуск сидинга...")
with engine.connect() as conn:
    count = conn.execute(text("SELECT COUNT(*) FROM products")).scalar()
    if count >= 2:
        print(f"В таблице уже {count} записей. Пропускаем.")
    else:
        conn.execute(text("""
            INSERT INTO products (id, title, price, count) 
            VALUES 
                (1, 'Ноутбук Gaming X', 1200.00, 5),
                (2, 'Механическая клавиатура', 85.50, 20)
            ON CONFLICT (id) DO NOTHING
        """))
        conn.commit()
        print("Добавлено 2 записи в таблицу products.")