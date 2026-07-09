import pytest

from tests.conftest import test_vocabulary_with_entries, test_vocabulary_without_entries

from schemas.dictation import DictationCreate


def test_create_dictation_is_successful(dictation_repo, test_vocabulary_with_entries):
    """
    Тест успешного создания диктанта для словаря, содержащего записи.

    Предусловия:
        - В базе данных создан словарь с записями (фикстура test_vocabulary_with_entries).

    Действие:
        - Вызывается метод create() репозитория с валидными данными (vocabulary_id и n_correct).

    Ожидаемый результат:
        - Созданный объект имеет непустой dictation_id.
        - Поля vocabulary_id и n_correct соответствуют переданным.
        - Поле passed_at автоматически заполняется текущей датой и временем (не равно None).
    """
    data = DictationCreate(
        vocabulary_id=test_vocabulary_with_entries.vocabulary_id, n_correct=1
    )
    dictation = dictation_repo.create(data)

    assert dictation.dictation_id is not None
    assert dictation.vocabulary_id == test_vocabulary_with_entries.vocabulary_id
    assert dictation.n_correct == 1
    assert dictation.passed_at is not None


def test_create_dictation_raises_value_error_if_there_is_no_vocabulary_entries(
    dictation_repo, test_vocabulary_without_entries
):
    """
    Тест проверяет, что при попытке создать диктант для пустого словаря
    (без записей) выбрасывается ValueError.

    Предусловия:
        - В базе данных создан словарь без записей (фикстура test_vocabulary_without_entries).

    Действие:
        - Вызывается метод create() репозитория с vocabulary_id этого словаря.

    Ожидаемый результат:
        - Выбрасывается исключение ValueError.
        - Текст исключения содержит сообщение о том, что словарь пустой.
    """
    n_correct = 1
    data = DictationCreate(
        vocabulary_id=test_vocabulary_without_entries.vocabulary_id,
        n_correct=n_correct,
    )

    with pytest.raises(ValueError) as ve:
        dictation_repo.create(data)

    assert ve.value.args[0] == (
        f"Словарь с id={test_vocabulary_without_entries.vocabulary_id} пустой"
    )


def test_create_dictation_raises_value_error_if_n_correct_gt_n_entries(
    dictation_repo, test_vocabulary_with_entries
):
    """
    Тест проверяет, что при попытке создать диктант с количеством правильных ответов,
    превышающим общее количество слов в словаре, выбрасывается ValueError.

    Предусловия:
        - В базе данных создан словарь с двумя записями (фикстура test_vocabulary_with_entries).

    Действие:
        - Вызывается метод create() репозитория с n_correct = 33, что превышает количество слов (2).

    Ожидаемый результат:
        - Выбрасывается исключение ValueError.
        - Текст исключения содержит сообщение о том, что количество правильных ответов
          не должно превышать количество слов в словаре, с указанием текущих значений.
    """
    n_entries = 2
    n_correct = 33
    data = DictationCreate(
        vocabulary_id=test_vocabulary_with_entries.vocabulary_id, n_correct=n_correct
    )

    with pytest.raises(ValueError) as ve:
        dictation_repo.create(data)

    assert ve.value.args[0] == (
        f"Количество правильных ответов не должно превышать количество слов в словаре (сейчас: {n_correct} > {n_entries})"
    )


def test_get_by_id(dictation_repo, test_vocabulary_with_entries):
    """
    Тест получения диктанта по его идентификатору.

    Предусловия:
        - В базе данных создан диктант для словаря с записями.

    Действие:
        - Вызывается метод get_by_id() с идентификатором созданного диктанта,
          а затем с несуществующим идентификатором.

    Ожидаемый результат:
        - Для существующего ID возвращается объект диктанта с правильными полями.
        - Для несуществующего ID возвращается None.
    """
    n_correct = 2
    data = DictationCreate(
        vocabulary_id=test_vocabulary_with_entries.vocabulary_id, n_correct=n_correct
    )
    created = dictation_repo.create(data)

    found = dictation_repo.get_by_id(created.dictation_id)
    assert found is not None
    assert found.dictation_id == created.dictation_id
    assert found.n_correct == n_correct

    not_found = dictation_repo.get_by_id(999)
    assert not_found is None


def test_read_dictations(dictation_repo, test_vocabulary_with_entries):
    """
    Тест получения списка всех диктантов, отсортированных по идентификатору.

    Предусловия:
        - В базе данных созданы два диктанта для одного словаря.

    Действие:
        - Вызывается метод read() репозитория.

    Ожидаемый результат:
        - Возвращается список из двух диктантов.
        - Порядок элементов соответствует возрастанию dictation_id.
    """
    n_correct_1 = 1
    n_correct_2 = 2
    data1 = DictationCreate(
        vocabulary_id=test_vocabulary_with_entries.vocabulary_id, n_correct=n_correct_1
    )
    data2 = DictationCreate(
        vocabulary_id=test_vocabulary_with_entries.vocabulary_id, n_correct=n_correct_2
    )
    d1 = dictation_repo.create(data1)
    d2 = dictation_repo.create(data2)

    all_dictations = dictation_repo.read()
    assert len(all_dictations) == 2

    assert all_dictations[0].dictation_id == d1.dictation_id
    assert all_dictations[1].dictation_id == d2.dictation_id


def test_delete_entry_is_successful(dictation_repo, test_vocabulary_with_entries):
    """
    Тест успешного удаления существующего диктанта.

    Предусловия:
        - В базе данных создан диктант.

    Действие:
        - Вызывается метод delete() с идентификатором этого диктанта.

    Ожидаемый результат:
        - Удаление проходит без исключений.
        - При повторном запросе по тому же ID возвращается None.
    """
    data = DictationCreate(
        vocabulary_id=test_vocabulary_with_entries.vocabulary_id, n_correct=2
    )
    dictation = dictation_repo.create(data)
    dictation_id = dictation.dictation_id

    dictation_repo.delete(dictation_id)

    deleted = dictation_repo.get_by_id(dictation_id)
    assert deleted is None


def test_delete_entry_raises_value_error(dictation_repo):
    """
    Тест выбрасывания ValueError при попытке удалить несуществующий диктант.

    Предусловия:
        - В базе данных нет диктанта с переданным идентификатором.

    Действие:
        - Вызывается метод delete() с несуществующим ID.

    Ожидаемый результат:
        - Выбрасывается исключение ValueError.
        - Текст исключения содержит сообщение о том, что диктант не найден.
    """
    dictation_id = 999
    expected_error_msg = "Диктанта с id=999 не существует"
    with pytest.raises(ValueError, match=expected_error_msg):
        dictation_repo.delete(dictation_id)
