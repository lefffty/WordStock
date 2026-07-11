function showAddEntryForm() {
  const entriesSection = document.querySelector('.entries-section');
  if (entriesSection.querySelector('.add-entry-form')) return;

  const form = document.createElement('div');
  form.className = 'add-entry-form';
  form.innerHTML = `
    <div class="form-row">
      <div class="field-wrapper">
        <label>Слово</label>
        <input type="text" id="new-word-input" class="edit-input" placeholder="Введите слово..." autocomplete="off">
        <div id="word-suggestions" class="suggestions"></div>
      </div>
      <div class="field-wrapper">
        <label>Перевод</label>
        <input type="text" id="new-translation-input" class="edit-input" placeholder="Введите перевод..." autocomplete="off">
        <div id="translation-suggestions" class="suggestions"></div>
      </div>
      <div class="form-actions">
        <button class="btn-submit small" id="save-entry-btn">Сохранить</button>
        <button class="btn-cancel small" onclick="cancelAddEntry()">Отмена</button>
      </div>
    </div>
  `;

  const header = entriesSection.querySelector('.entries-header');
  header.after(form);

  // Настройка автодополнения для поля "Слово"
  const wordInput = document.getElementById('new-word-input');
  const wordSuggestions = document.getElementById('word-suggestions');
  setupAutocomplete(wordInput, wordSuggestions, 'word');

  // Настройка автодополнения для поля "Перевод"
  const translationInput = document.getElementById('new-translation-input');
  const translationSuggestions = document.getElementById('translation-suggestions');
  setupAutocomplete(translationInput, translationSuggestions, 'translation');

  // Обработчик кнопки "Сохранить"
  document.getElementById('save-entry-btn').addEventListener('click', async function() {
    await createEntryFromForm();
  });

  // Обработчик Enter в полях (для удобства)
  [wordInput, translationInput].forEach(input => {
    input.addEventListener('keydown', function(e) {
      if (e.key === 'Enter') {
        e.preventDefault();
        document.getElementById('save-entry-btn').click();
      }
    });
  });
}

function setupAutocomplete(input, suggestionsContainer, type) {
  const list = type === 'word' ? allWords : allTranslations;
  const idKey = type === 'word' ? 'word_id' : 'translation_id';
  const textKey = 'text';

  // Переменная для хранения выбранного ID
  let selectedId = null;

  input.addEventListener('input', function() {
    const val = this.value.trim();
    suggestionsContainer.innerHTML = '';
    if (val.length === 0) {
      suggestionsContainer.style.display = 'none';
      selectedId = null;
      return;
    }

    const filtered = list.filter(item => item[textKey].toLowerCase().includes(val.toLowerCase()));
    if (filtered.length === 0) {
      // Предложение создать новое слово/перевод
      const addOption = document.createElement('div');
      addOption.className = 'suggestion-item add-new';
      addOption.textContent = `Создать "${val}"`;
      addOption.addEventListener('mousedown', function(e) {
        e.preventDefault();
        // Создаём новое слово/перевод и устанавливаем его как выбранное
        createNewItem(val, type, input, suggestionsContainer);
      });
      suggestionsContainer.appendChild(addOption);
      suggestionsContainer.style.display = 'block';
    } else {
      filtered.forEach(item => {
        const div = document.createElement('div');
        div.className = 'suggestion-item';
        div.textContent = item[textKey];
        div.addEventListener('mousedown', function(e) {
          e.preventDefault();
          // Выбираем существующее
          input.value = item[textKey];
          selectedId = item[idKey];
          input.dataset.selectedId = selectedId;
          suggestionsContainer.innerHTML = '';
          suggestionsContainer.style.display = 'none';
          // Сохраняем ID в атрибуте data
        });
        suggestionsContainer.appendChild(div);
      });
      suggestionsContainer.style.display = 'block';
    }
  });

  // При потере фокуса скрываем подсказки
  input.addEventListener('blur', function() {
    setTimeout(() => {
      suggestionsContainer.style.display = 'none';
    }, 200);
  });

  // При нажатии Enter, если есть выбранный ID, используем его
  // Если нет, но есть введённый текст, предлагаем создать
  input.addEventListener('keydown', function(e) {
    if (e.key === 'Enter') {
      const val = this.value.trim();
      if (val === '') return;
      // Проверяем, есть ли точное совпадение
      const exact = list.find(item => item[textKey].toLowerCase() === val.toLowerCase());
      if (exact) {
        input.value = exact[textKey];
        selectedId = exact[idKey];
        input.dataset.selectedId = selectedId;
        suggestionsContainer.innerHTML = '';
        suggestionsContainer.style.display = 'none';
      } else {
        // Создаём новое
        createNewItem(val, type, input, suggestionsContainer);
      }
    }
  });
}

function cancelAddEntry() {
  const form = document.querySelector('.add-entry-form');
  if (form) form.remove();
}

async function createEntryFromForm() {
  const wordInput = document.getElementById('new-word-input');
  const translationInput = document.getElementById('new-translation-input');

  let wordId = parseInt(wordInput.dataset.selectedId);
  let translationId = parseInt(translationInput.dataset.selectedId);

  const wordText = wordInput.value.trim();
  const translationText = translationInput.value.trim();

  // Если слово не выбрано, но поле не пустое – создаём новое слово
  if (!wordId && wordText) {
    try {
      const newWord = await createNewItemAndReturn(wordText, 'word');
      wordId = newWord.word_id;
      wordInput.dataset.selectedId = wordId;
      wordInput.value = newWord.text;
    } catch (error) {
      alert('Ошибка создания слова: ' + error.message);
      return;
    }
  }

  // Если перевод не выбран, но поле не пустое – создаём новый перевод
  if (!translationId && translationText) {
    try {
      const newTranslation = await createNewItemAndReturn(translationText, 'translation');
      translationId = newTranslation.translation_id;
      translationInput.dataset.selectedId = translationId;
      translationInput.value = newTranslation.text;
    } catch (error) {
      alert('Ошибка создания перевода: ' + error.message);
      return;
    }
  }

  // Если после всех попыток что-то не выбрано – сообщаем
  if (!wordId || !translationId) {
    alert('Пожалуйста, введите слово и перевод');
    return;
  }

  const data = {
    word_id: wordId,
    translation_id: translationId,
    vocabulary_id: window.currentVocabularyId
  };

  try {
    const response = await fetch('/entries', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'Ошибка создания записи');
    }
    // Успешно – перезагружаем детали словаря
    loadVocabularyDetail(window.currentVocabularyId);
  } catch (error) {
    alert('Ошибка: ' + error.message);
  }
}

async function createNewItemAndReturn(text, type) {
  const endpoint = type === 'word' ? '/words' : '/translations';
  const response = await fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text: text })
  });
  if (!response.ok) {
    const err = await response.json();
    throw new Error(err.detail || 'Ошибка создания');
  }
  const newItem = await response.json();
  // Добавляем в глобальный список
  if (type === 'word') {
    allWords.push(newItem);
  } else {
    allTranslations.push(newItem);
  }
  return newItem;
}

async function createNewItem(text, type, input, suggestionsContainer) {
  try {
    const newItem = await createNewItemAndReturn(text, type);
    const idKey = type === 'word' ? 'word_id' : 'translation_id';
    input.value = newItem.text;
    input.dataset.selectedId = newItem[idKey];
    suggestionsContainer.innerHTML = '';
    suggestionsContainer.style.display = 'none';
  } catch (error) {
    alert('Ошибка: ' + error.message);
  }
}

function handleCellClick(e) {
  console.log('handleCellClick сработал'); // отладка
  const cell = e.target.closest('td[data-entry-id]');
  if (!cell) {
    console.log('Ячейка не найдена');
    return;
  }
  if (e.target.closest('.delete-entry-btn')) {
    console.log('Клик по кнопке удаления, игнорируем');
    return;
  }

  const entryId = parseInt(cell.dataset.entryId);
  const type = cell.dataset.type;
  const currentId = parseInt(type === 'word' ? cell.dataset.wordId : cell.dataset.translationId);
  const currentText = cell.innerText.trim();

  console.log('Редактируем:', { entryId, type, currentId, currentText });
  makeEditableText(cell, entryId, currentId, type, currentText);
}

function makeEditableText(cell, entryId, currentId, type, currentText) {
  // Если уже есть input, не создаём новый
  if (cell.querySelector('input')) return;

  const list = type === 'word' ? allWords : allTranslations;
  const idKey = type === 'word' ? 'word_id' : 'translation_id';
  const textKey = 'text';
  const input = document.createElement('input');
  input.type = 'text';
  input.value = currentText;
  input.className = 'edit-input';
  cell.innerHTML = '';
  cell.style.position = 'relative';
  cell.appendChild(input);

  const suggestionsDiv = document.createElement('div');
  suggestionsDiv.className = 'suggestions';
  cell.appendChild(suggestionsDiv);

  input.focus();
  input.select();

  // Фильтрация и отображение подсказок
  input.addEventListener('input', function() {
    const val = this.value.toLowerCase().trim();
    suggestionsDiv.innerHTML = '';
    if (val.length === 0) {
      suggestionsDiv.style.display = 'none';
      return;
    }
    const filtered = list.filter(item => item[textKey].toLowerCase().includes(val));
    if (filtered.length === 0) {
      // Показываем опцию "Создать"
      const addOption = document.createElement('div');
      addOption.className = 'suggestion-item add-new';
      addOption.textContent = `Создать "${this.value}"`;
      addOption.addEventListener('mousedown', function(e) {
        e.preventDefault();
        createNewAndUpdate(this.textContent.replace('Создать "', '').replace('"', ''), entryId, type, cell);
      });
      suggestionsDiv.appendChild(addOption);
      suggestionsDiv.style.display = 'block';
    } else {
      filtered.forEach(item => {
        const div = document.createElement('div');
        div.className = 'suggestion-item';
        div.textContent = item[textKey];
        div.addEventListener('mousedown', function(e) {
          e.preventDefault();
          updateEntryAndCell(entryId, type, item[idKey], item[textKey], cell);
        });
        suggestionsDiv.appendChild(div);
      });
      suggestionsDiv.style.display = 'block';
    }
  });

  // Обработка клавиш
  input.addEventListener('keydown', function(e) {
    if (e.key === 'Enter') {
      const val = this.value.trim();
      if (val === '') return;
      // Ищем точное совпадение
      const existing = list.find(item => item[textKey].toLowerCase() === val.toLowerCase());
      if (existing) {
        updateEntryAndCell(entryId, type, existing[idKey], existing[textKey], cell);
      } else {
        createNewAndUpdate(val, entryId, type, cell);
      }
    } else if (e.key === 'Escape') {
      cancelEdit(cell, currentText, currentId, entryId, type);
    }
  });

  // Отмена при потере фокуса (если не было выбора)
  input.addEventListener('blur', function(e) {
    // Даём время на клик по подсказке
    setTimeout(() => {
      if (cell.querySelector('input')) {
        cancelEdit(cell, currentText, currentId, entryId, type);
      }
    }, 200);
  });
}

function updateEntryAndCell(entryId, type, newId, newText, cell) {
  const row = cell.closest('tr');
  const otherCell = row.querySelector(type === 'word' ? 'td[data-type="translation"]' : 'td[data-type="word"]');

  let wordId, translationId;
  if (type === 'word') {
    wordId = newId;
    translationId = parseInt(otherCell.dataset.translationId);
  } else {
    wordId = parseInt(otherCell.dataset.wordId);
    translationId = newId;
  }

  // Проверяем, что все ID корректны
  if (!Number.isInteger(wordId) || wordId < 1) {
    alert('Ошибка: неверный идентификатор слова');
    return;
  }
  if (!Number.isInteger(translationId) || translationId < 1) {
    alert('Ошибка: неверный идентификатор перевода');
    return;
  }
  if (!Number.isInteger(window.currentVocabularyId) || window.currentVocabularyId < 1) {
    alert('Ошибка: неверный идентификатор словаря');
    return;
  }

  const data = {
    word_id: wordId,
    translation_id: translationId,
    vocabulary_id: window.currentVocabularyId
  };

  console.log('Отправляем данные на сервер (проверены):', data);

  fetch(`/entries/${entryId}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  })
  .then(response => {
    if (!response.ok) {
      return response.json().then(err => {
        console.error('Ответ сервера с ошибкой:', err);
        throw new Error(err.detail || 'Ошибка обновления');
      });
    }
    return response.json();
  })
  .then(() => {
    // Успешно – обновляем ячейку
    cell.innerHTML = newText;
    cell.style.position = '';
    if (type === 'word') {
      cell.dataset.wordId = newId;
    } else {
      cell.dataset.translationId = newId;
    }
    loadVocabularyDetail(window.currentVocabularyId);
  })
  .catch(error => {
    alert('Ошибка: ' + error.message);
    const currentId = type === 'word' ? parseInt(cell.dataset.wordId) : parseInt(cell.dataset.translationId);
    cancelEdit(cell, cell.innerText, currentId, entryId, type);
  });
}

async function createNewAndUpdate(newText, entryId, type, cell) {
  const endpoint = type === 'word' ? '/words' : '/translations';
  try {
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: newText })
    });
    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'Ошибка создания');
    }
    const newItem = await response.json();
    // Добавляем в глобальный список
    if (type === 'word') {
      allWords.push(newItem);
    } else {
      allTranslations.push(newItem);
    }
    // Обновляем запись в словаре
    updateEntryAndCell(entryId, type, type === 'word' ? newItem.word_id : newItem.translation_id, newItem.text, cell);
  } catch (error) {
    alert('Ошибка: ' + error.message);
    cancelEdit(cell, cell.innerText, type === 'word' ? parseInt(cell.dataset.wordId) : parseInt(cell.dataset.translationId), entryId, type);
  }
}

function cancelEdit(cell, originalText, originalId, entryId, type) {
  // Удаляем input и подсказки
  cell.innerHTML = originalText;
  cell.dataset.entryId = entryId;
  if (type === 'word') {
    cell.dataset.wordId = originalId;
  } else {
    cell.dataset.translationId = originalId;
  }
  cell.dataset.type = type;
  // Восстанавливаем обработчик клика (он уже есть на parent, но на всякий случай)
  cell.style.position = '';
}

async function deleteEntry(entryId) {
  if (!confirm('Удалить эту запись из словаря?')) return;

  try {
    const response = await fetch(`/entries/${entryId}`, {
      method: 'DELETE'
    });
    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'Ошибка удаления');
    }
    // Успешно – перезагружаем детали словаря
    loadVocabularyDetail(window.currentVocabularyId);
  } catch (error) {
    alert('Ошибка: ' + error.message);
  }
}

async function handleImportFile(input) {
  const file = input.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await fetch(`/vocabulary/${window.currentVocabularyId}/import`, {
      method: 'POST',
      body: formData
    });
    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'Ошибка импорта');
    }
    const result = await response.json();
    alert(`Импорт завершён:\nДобавлено: ${result.imported}\nПропущено (дубли): ${result.skipped}\nОшибок: ${result.errors.length}`);
    if (result.errors.length > 0) {
      console.warn('Ошибки импорта:', result.errors);
    }
    // Перезагружаем детали словаря
    loadVocabularyDetail(window.currentVocabularyId);
  } catch (error) {
    alert('Ошибка: ' + error.message);
  }
  // Очищаем input, чтобы можно было загрузить тот же файл повторно
  input.value = '';
}