"""Run on a fresh Compose deployment after pulling the release image."""
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

BASE = "http://localhost:8080"


def get(path):
    with urlopen(BASE + path, timeout=5) as response:
        return response.read().decode("utf-8")


def wait_for_app():
    for _ in range(90):
        try:
            return get("/words")
        except (URLError, OSError):
            time.sleep(1)
    raise RuntimeError("Application did not become ready")


def post_word(english, translation):
    data = urlencode({"english": english, "translation": translation}).encode()
    with urlopen(BASE + "/words/new", data=data, timeout=5) as response:
        return response.read().decode("utf-8")


def main():
    assert "Словарь пока пуст" in wait_for_app()
    assert "0.0.5" in get("/")
    assert "Уведомлений пока нет" in get("/notifications")
    assert "bootstrap.min.css" in get("/")
    assert "Bootstrap" in get("/static/vendor/bootstrap/bootstrap.min.css")
    assert "Сохранить слово" in get("/words/new")
    assert "Словарь пока пуст" in get("/words")
    try:
        post_word("", "яблоко")
    except HTTPError as exc:
        assert exc.code == 400, exc.code
        assert "заполните оба поля" in exc.read().decode()
    else:
        raise AssertionError("Empty word was accepted")
    assert "Словарь пока пуст" in get("/words")
    assert "Уведомлений пока нет" in get("/notifications")
    page = post_word("apple", "яблоко")
    assert "apple" in page and "яблоко" in page
    notice = get("/notifications")
    assert "apple" in notice and "яблоко" in notice and "Новое" in notice
    assert "Отметить прочитанным" in notice
    subprocess.run(["docker", "compose", "down"], check=True)
    subprocess.run(["docker", "compose", "up", "-d"], check=True)
    page = wait_for_app()
    assert "apple" in page and "яблоко" in page
    notice = get("/notifications")
    assert "apple" in notice and "Новое" in notice
    import re
    match = re.search(r'action="(/notifications/\d+/read)"', notice)
    assert match
    with urlopen(BASE + match.group(1), data=b"", timeout=5) as response:
        assert "Прочитано" in response.read().decode("utf-8")
    assert "Прочитано" in get("/notifications")
    print("Passed: initial empty dictionary, input rejection, insertion and persistence.")


if __name__ == "__main__":
    main()
