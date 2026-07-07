from tests.conftest import translation_repo
from schemas.translation import TranslationCreate


def test_translation_create(translation_repo):
    """
    Тест успешного создания нового перевода.

    Предусловия:
        - Подготовлены данные для создания перевода (текст).

    Действие:
        - Вызывается метод create() репозитория с валидными данными.

    Ожидаемый результат:
        - Созданный объект имеет непустой translation_id.
        - Поле text соответствует переданному значению.
    """
    text = "New translation"
    data = TranslationCreate(text=text)
    translation = translation_repo.create(data)

    assert translation.translation_id is not None
    assert translation.text == text


def test_get_by_text(translation_repo):
    """
    Тест поиска перевода по его тексту.

    Предусловия:
        - В базе данных создан перевод с известным текстом.

    Действие:
        - Вызывается метод get_by_text() репозитория с этим текстом.

    Ожидаемый результат:
        - Найденный объект не равен None.
        - Его идентификатор и текст совпадают с созданным ранее переводом.
    """
    text = "New translation"
    data = TranslationCreate(text=text)
    created_translation = translation_repo.create(data)

    found_translation = translation_repo.get_by_text(text)
    assert found_translation is not None
    assert found_translation.translation_id == created_translation.translation_id
    assert found_translation.text == created_translation.text
