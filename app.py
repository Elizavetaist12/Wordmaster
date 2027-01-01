import os

import psycopg
from psycopg.rows import dict_row
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)
app.config["VERSION"] = "0.0.5"


def connect_db():
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)


def init_db():
    """Создаёт пустую схему при первом запуске, не удаляя существующие записи."""
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS words (
                id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                english VARCHAR(100) NOT NULL CHECK (btrim(english) <> ''),
                translation VARCHAR(200) NOT NULL CHECK (btrim(translation) <> '')
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS notifications (
                id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                word_id BIGINT NOT NULL UNIQUE REFERENCES words(id),
                event_type VARCHAR(32) NOT NULL CHECK (event_type = 'word_added'),
                created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
                is_read BOOLEAN NOT NULL DEFAULT FALSE
            )
        """)


def load_words():
    with connect_db() as conn:
        return conn.execute(
            "SELECT id, english, translation FROM words ORDER BY id"
        ).fetchall()


def save_word(english, translation):
    with connect_db() as conn:
        # Слово и уведомление сохраняются одной транзакцией.
        word = conn.execute(
            "INSERT INTO words (english, translation) VALUES (%s, %s) RETURNING id",
            (english, translation)
        ).fetchone()
        conn.execute(
            "INSERT INTO notifications (word_id, event_type) VALUES (%s, %s)",
            (word["id"], "word_added")
        )


@app.get("/")
def index():
    with connect_db() as conn:
        total = conn.execute("SELECT COUNT(*) AS total FROM words").fetchone()["total"]
    return render_template("index.html", total=total)


@app.get("/words")
def words():
    return render_template("words.html", words=load_words())


@app.route("/words/new", methods=["GET", "POST"])
def add_word():
    if request.method == "POST":
        english = request.form.get("english", "").strip()
        translation = request.form.get("translation", "").strip()

        if not english or not translation:
            return redirect(url_for(
                "access_denied",
                reason="Нельзя добавить запись: заполните оба поля — английское слово и перевод."
            ))
        if len(english) > 100 or len(translation) > 200:
            return redirect(url_for(
                "access_denied",
                reason="Слишком длинная запись: не более 100 символов для слова и 200 для перевода."
            ))

        save_word(english, translation)
        return redirect(url_for("words", added="1"))

    return render_template("add_word.html")


@app.get("/notifications")
def notifications():
    with connect_db() as conn:
        items = conn.execute("""
            SELECT n.id, n.word_id, n.is_read, n.event_type,
                   to_char(n.created_at AT TIME ZONE 'UTC',
                           'DD.MM.YYYY HH24:MI:SS') AS created_at,
                   w.english, w.translation
            FROM notifications n JOIN words w ON w.id = n.word_id
            ORDER BY n.created_at DESC, n.id DESC
        """).fetchall()
    return render_template(
        "notifications.html", items=items,
        unread=sum(not item["is_read"] for item in items)
    )


@app.post("/notifications/<int:notification_id>/read")
def read_notification(notification_id):
    with connect_db() as conn:
        conn.execute(
            "UPDATE notifications SET is_read = TRUE WHERE id = %s",
            (notification_id,)
        )
    return redirect(url_for("notifications"), code=303)


@app.get("/access-denied")
def access_denied():
    reason = request.args.get(
        "reason",
        "Действие не выполнено. Проверьте введённые данные и попробуйте снова."
    )
    return render_template("access_denied.html", reason=reason), 400


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8080)
