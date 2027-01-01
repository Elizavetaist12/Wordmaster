import os

import psycopg
from psycopg.rows import dict_row
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)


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


def load_words():
    with connect_db() as conn:
        return conn.execute(
            "SELECT id, english, translation FROM words ORDER BY id"
        ).fetchall()


def save_word(english, translation):
    with connect_db() as conn:
        conn.execute(
            "INSERT INTO words (english, translation) VALUES (%s, %s)",
            (english, translation)
        )


@app.get("/")
def index():
    with connect_db() as conn:
        total = conn.execute("SELECT COUNT(*) AS total FROM words").fetchone()["total"]
    return render_template("index.html", version="0.0.4", total=total)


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
