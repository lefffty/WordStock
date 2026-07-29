import pytest

from contextlib import nullcontext as does_not_raise

from src.schemas.word import WordCreate

from src.core.exceptions import UniqueConstraintError
from src.core.errors import (
    WORD_TEXT_UNIQUE_ERROR_MSG,
)


@pytest.mark.parametrize(
    argnames=["text", "expectation"],
    argvalues=[
        ("text", does_not_raise()),
        (
            "bla",
            pytest.raises(
                UniqueConstraintError, match=WORD_TEXT_UNIQUE_ERROR_MSG.format("bla")
            ),
        ),
    ],
)
def test_create_word(text, expectation, test_words, word_repo):
    """
    Проверяет создание нового слова через репозиторий WordRepository.

    Параметризованный тест:
        - text = "text" – новое слово, отсутствующее в базе.
          Ожидается успешное создание без исключений.
        - text = "bla" – слово, которое уже существует в базе (создаётся в фикстуре test_words).
          Ожидается выбрасывание исключения UniqueConstraintError.

    Предусловия:
        - В базе данных уже есть слово с текстом "bla" (фикстура test_words).
        - Репозиторий word_repo инициализирован с тестовой сессией.

    Действие:
        - Создаётся объект WordCreate с переданным текстом.
        - Вызывается word_repo.create(data).

    Ожидаемый результат:
        - Для нового слова (text = "text") создание проходит успешно (исключение не выбрасывается).
        - Для дубликата (text = "bla") выбрасывается UniqueConstraintError.
    """
    with expectation:
        data = WordCreate(text=text)
        word_repo.create(data)


@pytest.mark.parametrize(
    argnames=["text", "should_exist"],
    argvalues=[
        ("blabla", True),
        ("New word", False),
    ],
)
def test_get_by_text(text, should_exist, word_repo, test_words):
    """
    Проверяет, что метод get_by_text репозитория WordRepository корректно находит слово
    по его тексту или возвращает None, если слово не найдено.

    Параметризованный тест:
        - text = "blabla" – существующее слово (создаётся в фикстуре test_words).
          Ожидается, что метод вернёт объект Word (не None).
        - text = "New word" – несуществующий текст.
          Ожидается, что метод вернёт None.

    Предусловия:
        - В базе данных созданы тестовые слова (фикстура test_words), одно из которых имеет текст "blabla".
        - Репозиторий word_repo инициализирован с тестовой сессией.

    Действие:
        - Вызывается word_repo.get_by_text(text) с переданным текстом.

    Ожидаемый результат:
        - Для текста "blabla" возвращается объект Word (не None).
        - Для текста "New word" возвращается None.
        - Проверка выполняется через оператор `is`, что гарантирует сравнение ссылок на объект.
    """
    found_word = word_repo.get_by_text(text)

    if should_exist:
        assert found_word is not None
    else:
        assert found_word is None


def test_get_list_of_words(word_repo, test_words):
    """
    Тест проверяет получение списка всех слов через репозиторий.

    Предусловия:
        - В базе данных созданы два слова с текстами "New word1" и "New word2".

    Действие:
        - Вызывается метод list() репозитория слов.

    Ожидаемый результат:
        - Возвращается список из двух словарей (или объектов) с текстами слов.
        - Длина списка равна 2.
        - Первый элемент содержит текст "New word1", второй — "New word2".
    """
    words_list = word_repo.list()

    assert len(words_list) == 2
    assert words_list[0]["text"] == "blabla"
    assert words_list[1]["text"] == "bla"


@pytest.mark.parametrize(
    argnames=["word_id", "should_exist"],
    argvalues=[
        (1, True),
        (999, False),
    ],
)
def test_get_by_id_returns_word(word_id, should_exist, word_repo, test_words):
    """
    Проверяет, что метод get_by_id репозитория WordRepository корректно возвращает слово
    по его идентификатору или None, если слово не найдено.

    Параметризованный тест:
        - word_id = 1 – существующее слово (создаётся в фикстуре test_words).
          Ожидается, что метод вернёт объект Word (не None).
        - word_id = 999 – несуществующий идентификатор.
          Ожидается, что метод вернёт None.

    Предусловия:
        - В базе данных созданы тестовые слова (фикстура test_words), одно из которых имеет word_id = 1.
        - Репозиторий word_repo инициализирован с тестовой сессией.

    Действие:
        - Вызывается word_repo.get_by_id(word_id) с переданным идентификатором.

    Ожидаемый результат:
        - Для word_id = 1 возвращается объект Word (не None).
        - Для word_id = 999 возвращается None.
        - Проверка выполняется через оператор `is`, что гарантирует сравнение ссылок на объект.
    """
    actual_word = word_repo.get_by_id(word_id)

    if should_exist:
        assert actual_word is not None
    else:
        assert actual_word is None
