import pytest

from fastapi import status

from .conftest import client

from src.models.dictation import DictationDirection


class TestDictationSubmit:
    @pytest.mark.parametrize(
        argnames=["n_correct", "expected_status"],
        argvalues=[(1, status.HTTP_201_CREATED), (10, status.HTTP_400_BAD_REQUEST)],
    )
    def test_dictation_create_with_different_n_correct(
        self, n_correct, expected_status, test_vocabulary_with_entries
    ):
        """
        Параметризованный тест проверяет создание диктанта с разными значениями количества правильных ответов.

        Предусловия:
            - В базе данных создан словарь с двумя записями (фикстура test_vocabulary_with_entries).
            - Для каждого тестового случая передаётся своё значение n_correct.

        Действие:
            - Выполняется POST-запрос к /dictation с переданными vocabulary_id, n_correct и направлением диктанта.

        Ожидаемый результат:
            - При n_correct = 1 (не превышает количество слов): статус 201 Created.
            - При n_correct = 10 (превышает количество слов): статус 400 Bad Request с сообщением об ошибке.
        """
        data = {
            "vocabulary_id": test_vocabulary_with_entries.vocabulary_id,
            "n_correct": n_correct,
            "direction": DictationDirection.WORD_TO_TRANSLATION.value,
        }

        response = client.post("/dictation", json=data)

        assert response.status_code == expected_status

    def test_dictation_submit_returns_error_if_vocabulary_is_empty(
        self,
        test_vocabulary_without_entries,
    ):
        """
        Тест проверяет, что при попытке создать диктант для пустого словаря
        (без записей) возвращается ошибка 400 Bad Request.

        Предусловия:
            - В базе данных создан словарь без записей (фикстура test_vocabulary_without_entries).

        Действие:
            - Выполняется POST-запрос к /dictation с vocabulary_id этого словаря.

        Ожидаемый результат:
            - HTTP-статус 400 Bad Request.
            - Тело ответа содержит detail с сообщением о том, что словарь пустой.
        """
        data = {
            "vocabulary_id": test_vocabulary_without_entries.vocabulary_id,
            "n_correct": 1,
            "direction": DictationDirection.WORD_TO_TRANSLATION.value,
        }
        expected_error_msg = (
            f"Словарь с id={test_vocabulary_without_entries.vocabulary_id} пустой"
        )

        response = client.post("/dictation", json=data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json() == {"detail": expected_error_msg}

    def test_dictation_submit_is_successful_for_vocabulary_with_entries(
        self,
        test_vocabulary_with_entries,
    ):
        """
        Тест успешного создания диктанта для словаря, содержащего записи.

        Предусловия:
            - В базе данных создан словарь с записями (фикстура test_vocabulary_with_entries).
            - Количество правильных ответов (n_correct) не превышает количество слов в словаре.

        Действие:
            - Выполняется POST-запрос к /dictation с данными {vocabulary_id, n_correct}.

        Ожидаемый результат:
            - HTTP-статус 201 Created.
            - Тело ответа содержит созданный диктант с полями dictation_id, vocabulary_id, n_correct.
            - Значения полей соответствуют переданным.
        """
        data = {
            "vocabulary_id": test_vocabulary_with_entries.vocabulary_id,
            "n_correct": 1,
            "direction": DictationDirection.WORD_TO_TRANSLATION.value,
        }
        expected_data = {
            "dictation_id": 3,
            "vocabulary_id": test_vocabulary_with_entries.vocabulary_id,
            "n_correct": 1,
        }

        response = client.post("/dictation", json=data)
        dictation = response.json()

        assert response.status_code == status.HTTP_201_CREATED
        for key, value in expected_data.items():
            assert dictation[key] == value

    def test_dictation_submit_returns_error_if_there_is_no_such_vocabulary(self):
        """
        Тест проверяет, что при попытке создать диктант для несуществующего словаря
        возвращается ошибка 404 Not Found.

        Предусловия:
            - В базе данных нет словаря с переданным vocabulary_id.

        Действие:
            - Выполняется POST-запрос к /dictation с несуществующим vocabulary_id.

        Ожидаемый результат:
            - HTTP-статус 404 Not Found.
            - Тело ответа содержит detail с сообщением об отсутствии словаря.
        """
        vocabulary_id = 999
        data = {
            "vocabulary_id": vocabulary_id,
            "n_correct": 1,
            "direction": DictationDirection.WORD_TO_TRANSLATION.value,
        }
        expected_error_msg = f"Словаря с id={vocabulary_id} не существует"

        response = client.post("/dictation", json=data)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {"detail": expected_error_msg}


class TestDictationDelete:
    def test_dictation_delete_is_successful_for_existing_dictation(
        self,
        test_vocabulary_with_entries,
    ):
        """
        Тест успешного удаления существующего диктанта.

        Предусловия:
            - В базе данных создан диктант с dictation_id = 1.

        Действие:
            - Выполняется DELETE-запрос к /dictation/1.

        Ожидаемый результат:
            - HTTP-статус 204 No Content.
            - Диктант успешно удалён.
        """
        dictation_id = 1

        response = client.delete(f"/dictation/{dictation_id}")

        assert response.status_code == status.HTTP_204_NO_CONTENT

    def test_dictation_delete_returns_error_if_there_is_no_such_dictation(self):
        """
        Тест проверяет, что при попытке удалить несуществующий диктант
        возвращается ошибка 404 Not Found.

        Предусловия:
            - В базе данных нет диктанта с dictation_id = 999.

        Действие:
            - Выполняется DELETE-запрос к /dictation/999.

        Ожидаемый результат:
            - HTTP-статус 404 Not Found.
            - Тело ответа содержит detail с сообщением об отсутствии диктанта.
        """
        dictation_id = 999

        response = client.delete(f"/dictation/{dictation_id}")

        assert response.status_code == status.HTTP_404_NOT_FOUND
