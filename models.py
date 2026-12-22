import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join("instance", "database.db")


def get_db():
    os.makedirs("instance", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    # 1. Yulduzchalar jadvali
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            icon TEXT DEFAULT '✨',
            order_num INTEGER DEFAULT 0,
            pos_x INTEGER DEFAULT 50,
            pos_y INTEGER DEFAULT 50
        )
    """)

    # 2. Sayt sozlamalari jadvali
    cur.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)

    # 3. Tashriflar va statistika jadvali
    cur.execute("""
        CREATE TABLE IF NOT EXISTS visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visited_at TEXT NOT NULL,
            user_agent TEXT,
            opened_stars TEXT DEFAULT '[]',
            final_reaction TEXT
        )
    """)

    # Standart sozlamalar
    default_settings = {
        "site_title": "Sevinch — Yulduzli Koinot",
        "intro_heading": "Sening kichik koinoting",
        "intro_subtitle": "Bu yerdagi har bir yulduzchada senga atalgan samimiy so‘zlar yashiringan...",
        "final_title": "Barcha yulduzchalarni ochding! ✨",
        "final_message": (
            "Sevinch, hayotimda paydo bo‘lganing uchun rahmat. "
            "Sening tabassuming xuddi shu tungi osmondagi eng yorug‘ yulduzga o‘xshaydi. "
            "Umid qilamanki, bu kichik sayohat senga yoqdi!"
        ),
        "reaction_question": "Bu safar ham yoqdimi?",
        "music_url": "/static/audio/bg-music.mp3",
    }

    for k, v in default_settings.items():
        cur.execute(
            "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v)
        )

    # Agar yulduzchalar bo'sh bo'lsa, boshlang'ich 5 tasini qo'shish
    cur.execute("SELECT COUNT(*) FROM stars")
    if cur.fetchone()[0] == 0:
        default_stars = [
            (
                "Tabassuming",
                "Qanday kun bo‘lishidan qat’i nazar, sening tabassuming hamma narsani yorug‘ qilib yuboradi.",
                "🌟",
                1,
                22,
                28,
            ),
            (
                "Samimiyliging",
                "Senda hammaga ham nasib qilmaydigan sokin, lekin juda kuchli samimiylik bor.",
                "💫",
                2,
                75,
                24,
            ),
            (
                "Xotiralar",
                "Sening bilan o‘tgan har bir oddiy suhbat ham menga alohida xotira bo‘lib qolgan.",
                "🌙",
                3,
                50,
                50,
            ),
            (
                "Ilhom",
                "Yaxshiroq bo‘lishga, oldinga intilishga sabab bo‘ladigan insonlar kam — sen shulardan birisan.",
                "✨",
                4,
                26,
                72,
            ),
            (
                "Tilagim",
                "Doim baxtli, sog‘lom va o‘zing orzu qilgan eng go‘zal manzillarda bo‘lishingni tilayman.",
                "🤍",
                5,
                78,
                70,
            ),
        ]
        cur.executemany(
            """
            INSERT INTO stars (title, message, icon, order_num, pos_x, pos_y)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            default_stars,
        )

    conn.commit()
    conn.close()


def get_settings():
    conn = get_db()
    rows = conn.execute("SELECT key, value FROM settings").fetchall()
    conn.close()
    return {row["key"]: row["value"] for row in rows}
