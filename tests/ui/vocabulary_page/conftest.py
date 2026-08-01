import pytest


@pytest.fixture(
    params=[
        (
            "Импорт завершён",
            [
                {"word": "word", "translation": "translation"},
                {"word": "word", "translation": "translation"},
            ],
            "Добавлено: 1 Пропущено (дубли): 1 Ошибок: 0",
        ),
        (
            "Импорт завершён",
            [
                {"word": "word", "translation": "translation"},
            ],
            "Добавлено: 1 Пропущено (дубли): 0 Ошибок: 0",
        ),
        (
            "Импорт завершён",
            [
                {"word": "some word", "translation": "some translation"},
            ],
            "Добавлено: 1 Пропущено (дубли): 0 Ошибок: 0",
        ),
        (
            "Ошибка",
            [
                {"word": "word", "text": "translation"},
            ],
            "Каждый объект должен содержать поля 'word' и 'translation'",
        ),
        ("Импорт завершён", [], "Добавлено: 0 Пропущено (дубли): 0 Ошибок: 0"),
        (
            "Импорт завершён",
            [
                {"word": "word", "translation": "слово"},
            ],
            "Добавлено: 0 Пропущено (дубли): 1 Ошибок: 0",
        ),
    ]
)
def report_data(request):
    return request.param
