"""Smoke-тесты инфо-бота: проверяем, что модули импортируются и тексты на месте."""
import sys
from pathlib import Path

# Чтобы import texts работал из tests/
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def test_imports():
    """Все модули импортируются без ошибок."""
    from texts import (
        WELCOME_CAPTION, MENU_CAPTION, CONTACT_PROMPT, QUESTION_SENT,
        PHOTO_CAPTION, OLD_MESSAGE_HINT, RESPONSES,
        PHOTO_MAIN, PHOTO_HOUSE,
        get_main_menu, get_back_menu, get_back_to_menu_kb,
    )
    assert callable(get_main_menu)
    assert callable(get_back_menu)
    assert callable(get_back_to_menu_kb)


def test_responses_have_all_keys():
    """RESPONSES содержит все ключи меню."""
    from texts import RESPONSES
    expected = {
        "info", "prices", "location", "amenities",
        "photo", "rules", "faq",
    }
    assert expected.issubset(RESPONSES.keys())


def test_assets_exist():
    """Файлы картинок существуют."""
    from texts import PHOTO_MAIN, PHOTO_HOUSE
    assert PHOTO_MAIN.exists(), f"Нет файла: {PHOTO_MAIN}"
    assert PHOTO_HOUSE.exists(), f"Нет файла: {PHOTO_HOUSE}"


def test_main_menu_has_buttons():
    """get_main_menu возвращает непустую клавиатуру."""
    from texts import get_main_menu
    kb = get_main_menu()
    assert len(kb.inline_keyboard) > 0
    assert len(kb.inline_keyboard[0]) > 0


def test_texts_not_empty():
    """Все тексты — непустые строки."""
    from texts import WELCOME_CAPTION, MENU_CAPTION, RESPONSES
    assert len(WELCOME_CAPTION) > 10
    assert len(MENU_CAPTION) > 0
    for key, text in RESPONSES.items():
        assert len(text) > 10, f"Текст '{key}' слишком короткий"
