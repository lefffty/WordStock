from tests.conftest import session

from src.models.translation import Translation


def test_create_translation(session):
    """Тест: создание нового объекта перевода."""
    translation = Translation(
        text="Test translation",
    )
    expected_translation_text = "Test translation"

    session.add(translation)
    session.commit()

    assert translation.translation_id is not None
    assert translation.text == expected_translation_text
