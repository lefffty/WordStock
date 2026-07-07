from tests.conftest import word_repo
from schemas.word import WordCreate


def test_create_vocabulary(word_repo):
    """
    Тест успешного создания нового слова.

    Предусловия:
        - Подготовлены данные для создания слова (текст).

    Действие:
        - Вызывается метод create() репозитория с валидными данными.

    Ожидаемый результат:
        - Созданный объект имеет непустой word_id.
        - Поле text соответствует переданному значению.
    """
    text = "New word"
    data = WordCreate(text=text)
    word = word_repo.create(data)

    assert word.word_id is not None
    assert word.text == text


def test_get_by_text(word_repo):
    """
    Тест поиска слова по его тексту.

    Предусловия:
        - В базе данных создано слово с известным текстом.

    Действие:
        - Вызывается метод get_by_text() репозитория с этим текстом.

    Ожидаемый результат:
        - Найденный объект не равен None.
        - Его идентификатор и текст совпадают с созданным ранее словом.
    """
    text = "New word"
    data = WordCreate(text=text)
    created_word = word_repo.create(data)
    found_word = word_repo.get_by_text(text)

    assert found_word is not None
    assert found_word.word_id == created_word.word_id
    assert found_word.text == created_word.text
