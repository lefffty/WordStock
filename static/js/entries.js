function showAddEntryForm() {
  const entriesSection = document.querySelector('.entries-section');
  if (entriesSection.querySelector('.add-entry-form')) return;

  const form = document.createElement('div');
  form.id = 'add-entry-form';
  form.className = 'add-entry-form';
  form.innerHTML = `
    <div class="form-row">
      <div class="field-wrapper">
        <label>Слово</label>
        <input type="text" id="new-word-input" class="edit-input" placeholder="Введите слово..." autocomplete="off">
        <div id="word-suggestions" class="suggestions"></div>
        <div id="word-error" class="error-message"></div>
      </div>
      <div class="field-wrapper">
        <label>Перевод</label>
        <input type="text" id="new-translation-input" class="edit-input" placeholder="Введите перевод..." autocomplete="off">
        <div id="translation-suggestions" class="suggestions"></div>
        <div id="translation-error" class="error-message"></div>
      </div>
      <div class="form-actions">
        <button class="btn btn-submit small" id="save-entry-btn">Сохранить</button>
        <button class="btn btn-cancel small" id="cancel-entry-btn" onclick="cancelAddEntry()">Отмена</button>
      </div>
    </div>
  `;

  const header = entriesSection.querySelector('.entries-header');
  header.after(form);

  const wordInput = document.getElementById('new-word-input');
  const wordSuggestions = document.getElementById('word-suggestions');
  setupAutocomplete(wordInput, wordSuggestions, 'word');

  const translationInput = document.getElementById('new-translation-input');
  const translationSuggestions = document.getElementById('translation-suggestions');
  setupAutocomplete(translationInput, translationSuggestions, 'translation');

  document.getElementById('save-entry-btn').addEventListener('click', async function() {
    await createEntryFromForm();
  });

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
      const addOption = document.createElement('div');
      addOption.className = 'suggestion-item add-new';
      addOption.textContent = `Создать "${val}"`;
      addOption.addEventListener('mousedown', function(e) {
        e.preventDefault();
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
          input.value = item[textKey];
          selectedId = item[idKey];
          input.dataset.selectedId = selectedId;
          suggestionsContainer.innerHTML = '';
          suggestionsContainer.style.display = 'none';
        });
        suggestionsContainer.appendChild(div);
      });
      suggestionsContainer.style.display = 'block';
    }
  });

  input.addEventListener('blur', function() {
    setTimeout(() => {
      suggestionsContainer.style.display = 'none';
    }, 200);
  });

  input.addEventListener('keydown', function(e) {
    if (e.key === 'Enter') {
      const val = this.value.trim();
      if (val === '') return;
      const exact = list.find(item => item[textKey].toLowerCase() === val.toLowerCase());
      if (exact) {
        input.value = exact[textKey];
        selectedId = exact[idKey];
        input.dataset.selectedId = selectedId;
        suggestionsContainer.innerHTML = '';
        suggestionsContainer.style.display = 'none';
      } else {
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
  const wordError = document.getElementById('word-error');
  const translationError = document.getElementById('translation-error');

  wordInput.closest('.field-wrapper').classList.remove('error');
  translationInput.closest('.field-wrapper').classList.remove('error');
  wordError.textContent = '';
  translationError.textContent = '';

  const wordText = wordInput.value.trim();
  const translationText = translationInput.value.trim();

  if (!wordText || !translationText) {
    if (!wordText) {
      wordError.textContent = 'Введите слово';
      wordInput.closest('.field-wrapper').classList.add('error');
    }
    if (!translationText) {
      translationError.textContent = 'Введите перевод';
      translationInput.closest('.field-wrapper').classList.add('error');
    }
    return;
  }

  const maxLength = 100;
  const wordMinLength = 1;
  const translationMinLength = 2;
  let hasError = false;

  if (wordText.length < wordMinLength) {
    wordError.textContent = `Длина слова должна быть минимум ${wordMinLength} символ`;
    wordInput.closest('.field-wrapper').classList.add('error');
    hasError = true;
  } else if (wordText.length > maxLength) {
    wordError.textContent = `Слово не должно превышать ${maxLength} символов`;
    wordInput.closest('.field-wrapper').classList.add('error');
    hasError = true;
  } else {
    wordError.textContent = '';
    wordInput.closest('.field-wrapper').classList.remove('error');
  }

  if (translationText.length < translationMinLength) {
    translationError.textContent = `Длина перевода должна быть минимум ${translationMinLength} символа`;
    translationInput.closest('.field-wrapper').classList.add('error');
    hasError = true;
  } else if (translationText.length > maxLength) {
    translationError.textContent = `Перевод не должен превышать ${maxLength} символов`;
    translationInput.closest('.field-wrapper').classList.add('error');
    hasError = true;
  } else {
    translationError.textContent = '';
    translationInput.closest('.field-wrapper').classList.remove('error');
  }

  if (hasError) return;

  let wordId = parseInt(wordInput.dataset.selectedId);
  let translationId = parseInt(translationInput.dataset.selectedId);

  if (!wordId) {
    try {
      const newWord = await createNewItemAndReturn(wordText, 'word');
      wordId = newWord.word_id;
      wordInput.dataset.selectedId = wordId;
      wordInput.value = newWord.text;
    } catch (error) {
      wordError.textContent = error.message || 'Ошибка создания слова';
      wordInput.closest('.field-wrapper').classList.add('error');
      return;
    }
  }

  if (!translationId) {
    try {
      const newTranslation = await createNewItemAndReturn(translationText, 'translation');
      translationId = newTranslation.translation_id;
      translationInput.dataset.selectedId = translationId;
      translationInput.value = newTranslation.text;
    } catch (error) {
      translationError.textContent = error.message || 'Ошибка создания перевода';
      translationInput.closest('.field-wrapper').classList.add('error');
      return;
    }
  }

  try {
    const response = await fetch('/entries', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        word_id: wordId,
        translation_id: translationId,
        vocabulary_id: window.currentVocabularyId
      })
    });
    if (!response.ok) {
      const err = await response.json();
      throw new Error(getErrorMessage(err));
    }
    await loadVocabularyDetail(window.currentVocabularyId);
  } catch (error) {
    await showNotification('error', 'Ошибка', error.message);
  }
}

async function createNewItemAndReturn(text, type) {
  const endpoint = type === 'word' ? '/words' : '/translations';
  const response = await fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text })
  });
  if (!response.ok) {
    const err = await response.json();
    throw new Error(getErrorMessage(err));
  }
  const newItem = await response.json();
  if (type === 'word') allWords.push(newItem);
  else allTranslations.push(newItem);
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
    await showNotification('error', 'Ошибка', error.message);
  }
}

function handleCellClick(e) {
  console.log('handleCellClick сработал');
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

  input.addEventListener('input', function() {
    const val = this.value.toLowerCase().trim();
    suggestionsDiv.innerHTML = '';
    if (val.length === 0) {
      suggestionsDiv.style.display = 'none';
      return;
    }
    const filtered = list.filter(item => item[textKey].toLowerCase().includes(val));
    if (filtered.length === 0) {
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

  input.addEventListener('keydown', function(e) {
    if (e.key === 'Enter') {
      const val = this.value.trim();
      if (val === '') return;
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

  input.addEventListener('blur', function(e) {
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

  if (!Number.isInteger(wordId) || wordId < 1) {
    showNotification('error', 'Ошибка', 'Неверный идентификатор слова');
    return;
  }
  if (!Number.isInteger(translationId) || translationId < 1) {
    showNotification('error', 'Ошибка', 'Неверный идентификатор перевода');
    return;
  }
  if (!Number.isInteger(window.currentVocabularyId) || window.currentVocabularyId < 1) {
    showNotification('error', 'Ошибка', 'Неверный идентификатор словаря');
    return;
  }

  const data = {
    word_id: wordId,
    translation_id: translationId,
    vocabulary_id: window.currentVocabularyId
  };

  fetch(`/entries/${entryId}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  })
  .then(response => {
    if (!response.ok) {
      return response.json().then(err => {
        throw new Error(getErrorMessage(err));
      });
    }
    return response.json();
  })
  .then(() => {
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
    showNotification('error', 'Ошибка', error.message);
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
      throw new Error(getErrorMessage(err));
    }
    const newItem = await response.json();
    if (type === 'word') {
      allWords.push(newItem);
    } else {
      allTranslations.push(newItem);
    }
    updateEntryAndCell(entryId, type, type === 'word' ? newItem.word_id : newItem.translation_id, newItem.text, cell);
  } catch (error) {
    await showNotification('error', 'Ошибка', error.message);
    cancelEdit(cell, cell.innerText, type === 'word' ? parseInt(cell.dataset.wordId) : parseInt(cell.dataset.translationId), entryId, type);
  }
}

function cancelEdit(cell, originalText, originalId, entryId, type) {
  cell.innerHTML = originalText;
  cell.dataset.entryId = entryId;
  if (type === 'word') {
    cell.dataset.wordId = originalId;
  } else {
    cell.dataset.translationId = originalId;
  }
  cell.dataset.type = type;
  cell.style.position = '';
}

async function deleteEntry(entryId) {
  const result = await Swal.fire({
    title: 'Удалить запись?',
    text: 'Вы уверены, что хотите удалить эту запись из словаря?',
    icon: 'warning',
    showCancelButton: true,
    confirmButtonColor: '#d33',
    cancelButtonColor: '#3085d6',
    confirmButtonText: 'Да, удалить',
    cancelButtonText: 'Отмена'
  });

  if (!result.isConfirmed) return;

  try {
    const response = await fetch(`/entries/${entryId}`, {
      method: 'DELETE'
    });
    if (!response.ok) {
      const err = await response.json();
      throw new Error(getErrorMessage(err));
    }
    await showNotification('success', 'Удалено!', 'Запись успешно удалена.', 1500);
    await loadVocabularyDetail(window.currentVocabularyId);
  } catch (error) {
    await showNotification('error', 'Ошибка', error.message);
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
      throw new Error(getErrorMessage(err));
    }
    const result = await response.json();
    await showNotification('success', 'Импорт завершён',
      `Добавлено: ${result.imported} Пропущено (дубли): ${result.skipped} Ошибок: ${result.errors.length}`
    );
    if (result.errors.length > 0) {
      console.warn('Ошибки импорта:', result.errors);
    }
    await loadVocabularyDetail(window.currentVocabularyId);
  } catch (error) {
    await showNotification('error', 'Ошибка', error.message);
  }
  input.value = '';
}