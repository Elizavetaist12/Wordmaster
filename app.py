import json
import os
from pathlib import Path

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

DATA_DIR = Path(os.environ.get("WORDMASTER_DATA_DIR", "data"))
DATA_FILE = DATA_DIR / "words.json"


def load_words():
    """Загружает словарь из JSON. Если файла ещё нет, возвращает пустой список."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        DATA_FILE.write_text("[]", encoding="utf-8")
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []


def save_words(words):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(
        json.dumps(words, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


@app.get("/")
def index():
    return render_template("index.html", version="0.0.2")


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

        current_words = load_words()
        current_words.append({
            "id": max((word.get("id", 0) for word in current_words), default=0) + 1,
            "english": english,
            "translation": translation
        })
        save_words(current_words)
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
    app.run(host="0.0.0.0", port=8080)
