from tests.conftest import session

from models.vocabulary import Vocabulary


def test_create_vocabulary(session):
    """Тест: создание нового словаря."""
    vocabulary = Vocabulary(
        name="test_vocabulary",
    )
    session.add(vocabulary)
    session.commit()

    assert vocabulary.vocabulary_id is not None
    assert vocabulary.name == "test_vocabulary"


def test_create_several_vocabularies(session):
    """Тест: создание нескольких словарей."""
    vocabs = [
        Vocabulary(
            name="test_vocabulary_1",
        ),
        Vocabulary(
            name="test_vocabulary_2",
        ),
        Vocabulary(
            name="test_vocabulary_3",
        ),
    ]
    expected_vocabularies_names = [
        "test_vocabulary_1",
        "test_vocabulary_2",
        "test_vocabulary_3",
    ]
    session.add_all(vocabs)
    session.commit()

    for vocab, expected_name in zip(vocabs, expected_vocabularies_names):
        assert vocab.vocabulary_id is not None
        assert vocab.name == expected_name


def test_vocabulary_string_representation(session):
    """Тест: проверка строкового представления объекта словаря"""
    vocabulary = Vocabulary(
        name="test_vocabulary",
    )
    expected_representation = "<Vocabulary test_vocabulary>"

    session.add(vocabulary)
    session.commit()

    assert vocabulary.vocabulary_id is not None
    assert repr(vocabulary) == expected_representation
