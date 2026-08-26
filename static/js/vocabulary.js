let allWords = [];
let allTranslations = [];

function getErrorMessage(errData) {
  if (!errData.detail) return 'Неизвестная ошибка';
  if (typeof errData.detail === 'string') return errData.detail;
  if (Array.isArray(errData.detail)) {
    return errData.detail.map(e => e.msg || e).join('; ');
  }
  if (typeof errData.detail === 'object') {
    return errData.detail.message || JSON.stringify(errData.detail);
  }
  return 'Ошибка';
}

function showNotification(icon, title, text = '', timer = null) {
  return Swal.fire({
    icon,
    title,
    text,
    timer,
    showConfirmButton: !timer,
  });
}

async function loadWordsList() {
  if (allWords.length) return allWords;
  try {
    const response = await fetch('/words/list');
    if (!response.ok) throw new Error('Ошибка загрузки слов');
    allWords = await response.json();
    return allWords;
  } catch (error) {
    console.error('Не удалось загрузить список слов:', error);
    return [];
  }
}

async function loadTranslationsList() {
  if (allTranslations.length) return allTranslations;
  try {
    const response = await fetch('/translations/list');
    if (!response.ok) throw new Error('Ошибка загрузки переводов');
    allTranslations = await response.json();
    return allTranslations;
  } catch (error) {
    console.error('Не удалось загрузить список переводов:', error);
    return [];
  }
}

async function loadVocabularies() {
  const container = document.getElementById('page-dictionaries');
  if (!container) return;

  container.innerHTML = `<p><i class="fas fa-spinner fa-spin"></i> Загрузка словарей...</p>`;
  container.style.display = 'block';

  try {
    const response = await fetch('/vocabulary/list');
    if (!response.ok) throw new Error(`Ошибка HTTP: ${response.status}`);
    const vocabularies = await response.json();

    let html = `
      <div class="header-with-button">
        <h1 id="vocabularies-header"><i class="fas fa-book"></i> Мои словари</h1>
        <div class="header-actions">
          <input type="text" id="vocabulary-search" placeholder="Поиск словарей..." class="search-input">
          <button id="add-btn" class="add-button" onclick="showAddVocabularyForm()" title="Создать новый словарь">
            <i class="fas fa-plus"></i>
          </button>
          <button id="load-btn" class="load-button" onclick="document.getElementById('load-vocabulary-input').click()" title="Загрузить словарь из JSON">
            <i class="fas fa-file-import"></i>
          </button>
          <input type="file" id="load-vocabulary-input" accept=".json" style="display: none;" onchange="handleLoadVocabularyFile(this)" />
        </div>
      </div>
    `;

    if (vocabularies.length === 0) {
      html += `<p id="empty-list-message">У вас пока нет словарей. Создайте первый!</p>`;
    } else {
      html += `<div class="vocabulary-grid" id="vocabulary-grid">`;
      vocabularies.forEach(v => {
        const date = new Date(v.created_at);
        const formattedDate = date.toLocaleString('ru-RU', {
          year: 'numeric', month: '2-digit', day: '2-digit',
          hour: '2-digit', minute: '2-digit'
        });
        html += `
          <div class="vocabulary-card" data-id="${v.vocabulary_id}">
            <h3>${v.name}</h3>
            <p><i class="fas fa-words"></i> Слов: ${v.words_count}</p>
            <p><i class="fas fa-calendar-alt"></i> Создан: ${formattedDate}</p>
          </div>
        `;
      });
      html += `</div>`;
    }

    container.innerHTML = html;

    // Добавляем обработчик фильтрации
    const searchInput = document.getElementById('vocabulary-search');
    if (searchInput) {
      searchInput.addEventListener('input', function() {
        const query = this.value.toLowerCase().trim();
        const cards = container.querySelectorAll('.vocabulary-card');
        cards.forEach(card => {
          const name = card.querySelector('h3').textContent.toLowerCase();
          if (name.includes(query)) {
            card.style.display = '';
          } else {
            card.style.display = 'none';
          }
        });
      });
    }

    container.scrollIntoView({ block: 'start' });
    window.scrollBy(0, -100);
  } catch (error) {
    container.innerHTML = `<p style="color: red;">Не удалось загрузить словари: ${error.message}</p>`;
  }
}

function showAddVocabularyForm() {
  const container = document.getElementById('page-dictionaries');
  container.innerHTML = `
    <div class="add-form-wrapper">
      <h2><i class="fas fa-plus-circle"></i> Новый словарь</h2>
      <form id="add-vocabulary-form">
        <div class="form-group">
          <label for="vocabulary-name">Название словаря</label>
          <input type="text" id="vocabulary-name" name="name" required placeholder="Введите название..." />
        </div>
        <div class="form-actions">
          <button type="submit" class="btn btn-submit">Создать</button>
          <button type="button" class="btn btn-cancel" onclick="loadVocabularies()">Отмена</button>
        </div>
      </form>
    </div>
  `;

  document.getElementById('add-vocabulary-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    const nameInput = document.getElementById('vocabulary-name');
    const name = nameInput.value.trim();
    if (!name) {
      await showNotification('warning', 'Внимание', 'Введите название словаря');
      return;
    }

    try {
      const response = await fetch('/vocabulary', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name })
      });
      if (!response.ok) {
        const errData = await response.json();
        throw new Error(getErrorMessage(errData));
      }
      await loadVocabularies();
    } catch (error) {
      await showNotification('error', 'Ошибка', error.message);
    }
  });
}

async function loadVocabularyDetail(vocabularyId) {
  const container = document.getElementById('page-dictionaries');
  container.innerHTML = `<p><i class="fas fa-spinner fa-spin"></i> Загрузка деталей...</p>`;
  container.style.display = 'block';

  try {
    const response = await fetch(`/vocabulary/${vocabularyId}`);
    if (!response.ok) {
      if (response.status === 404) throw new Error('Словарь не найден');
      throw new Error(`Ошибка HTTP: ${response.status}`);
    }
    const data = await response.json();
    await showVocabularyDetail(data);

    container.scrollIntoView({ block: 'start' });
    window.scrollBy(0, -100);
  } catch (error) {
    container.innerHTML = `<p style="color: red;">Не удалось загрузить словарь: ${error.message}</p>`;
  }
}

async function deleteVocabulary(vocabularyId) {
  const result = await Swal.fire({
    title: 'Вы уверены?',
    text: 'Вы удалите этот словарь и все его данные. Это действие необратимо!',
    icon: 'warning',
    showCancelButton: true,
    confirmButtonColor: '#d33',
    cancelButtonColor: '#3085d6',
    confirmButtonText: 'Да, удалить!',
    cancelButtonText: 'Отмена'
  });

  if (!result.isConfirmed) return;

  try {
    const response = await fetch(`/vocabulary/${vocabularyId}`, {
      method: 'DELETE'
    });
    if (!response.ok) {
      const errData = await response.json();
      throw new Error(getErrorMessage(errData));
    }
    await showNotification('success', 'Удалено!', 'Словарь успешно удалён.', 1500);
    await loadVocabularies();
  } catch (error) {
    await showNotification('error', 'Ошибка', error.message);
  }
}

async function showExportOptions(vocabularyId) {
  const { value: format } = await Swal.fire({
    title: 'Экспорт словаря',
    text: 'Выберите формат для экспорта:',
    input: 'select',
    inputOptions: {
      'json': 'JSON',
      'csv': 'CSV'
    },
    inputPlaceholder: 'Выберите формат',
    showCancelButton: true,
    confirmButtonText: 'Экспортировать',
    cancelButtonText: 'Отмена'
  });

  if (format) {
    await exportVocabulary(vocabularyId, format);
  }
}

async function exportVocabulary(vocabularyId, format) {
  try {
    const response = await fetch(`/vocabulary/${vocabularyId}/export`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ file_format: format })
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'Ошибка экспорта');
    }

    const result = await response.json();

    await Swal.fire({
      icon: 'success',
      title: 'Экспорт выполнен',
      text: result.message,
      footer: `Файл сохранён: ${result.file_path}`
    });

  } catch (error) {
    await Swal.fire({
      icon: 'error',
      title: 'Ошибка',
      text: error.message
    });
  }
}

async function showVocabularyDetail(data) {
  window.currentVocabularyId = data.vocabulary_id;
  window.currentVocabularyData = data;
  await loadWordsList();
  await loadTranslationsList();

  const container = document.getElementById('page-dictionaries');
  let html = `<div class="detail-wrapper">`;

  html += `
  <h1 id="vocab-title"><span id="vocab-name" onclick="editTitle(event)">${data.name}</span></h1>
  `;

  html += `
    <p id="vocab-created-at"><strong>Создан:</strong> ${new Date(data.created_at).toLocaleString('ru-RU')}</p>
    <p id="vocab-words-count"><strong>Количество слов:</strong> ${data.entries ? data.entries.length : 0}</p>
  `;

  let dictationButtonHtml = '';
  if (data.entries && data.entries.length > 0) {
    dictationButtonHtml = `<button id="dictation-btn" class="action-button dictation-button" onclick="startDictation()"><i class="fas fa-pen"></i> Диктант</button>`;
  }

  html += `<div class="entries-section" id="entries-section-container">`;
  html += `
    <div class="entries-header">
      <div>
        <button id="add-entry-btn" class="action-button add-entry-button" onclick="showAddEntryForm()"><i class="fas fa-plus"></i> Добавить слово</button>
        ${dictationButtonHtml}
        <button id="import-btn" class="action-button import-button" onclick="document.getElementById('import-file-input').click()"><i class="fas fa-file-import"></i> Импорт</button>
        <button id="export-btn" class="action-button export-button" onclick="showExportOptions(${data.vocabulary_id})"><i class="fas fa-file-export"></i> Экспорт</button>
        <input type="file" id="import-file-input" accept=".json" style="display: none;" onchange="handleImportFile(this)" />
      </div>
    </div>
  `;

  if (data.entries && data.entries.length > 0) {
    html += `<div class="table-wrapper">`;
    html += `<table class="words-table" id="vocab-entries-table">
      <thead>
        <tr id="vocab-entries-table-header-row">
          <th>Слово</th>
          <th>Перевод</th>
          <th>Действия</th>
        </tr>
      </thead>
      <tbody>`;
    data.entries.forEach(entry => {
      html += `
        <tr class="vocab-entry-row">
          <td data-entry-id="${entry.entry_id}" data-word-id="${entry.word_id}" data-type="word">${entry.word}</td>
          <td data-entry-id="${entry.entry_id}" data-translation-id="${entry.translation_id}" data-type="translation">${entry.translation}</td>
          <td><span class="delete-entry-btn" onclick="deleteEntry(${entry.entry_id})"><i class="fas fa-trash"></i></span></td>
        </tr>`;
    });
    html += `</tbody></table>`;
    html += `</div>`;
  } else {
    html += `<p id="vocab-no-entries-message">В этом словаре нет слов.</p>`;
  }

  html += `</div>`;

  const totalWords = data.entries ? data.entries.length : 0;
  html += `<h3>Диктанты</h3>`;
  if (data.dictations && data.dictations.length > 0) {
    html += `<table id="vocab-dictations-table" class="words-table dictations-table">
      <thead>
        <tr id="vocab-dictations-table-header-row">
          <th>ID</th>
          <th>Правильных ответов</th>
          <th>Дата прохождения</th>
          <th>% правильных</th>
          <th style="width: 200%;">Направление</th>
        </tr>
      </thead>
      <tbody>`;
    data.dictations.forEach(d => {
      const passedDate = new Date(d.passed_at).toLocaleString('ru-RU');
      const percent = totalWords > 0 ? Math.round((d.n_correct / totalWords) * 100) : 0;
      html += `<tr class="vocab-dictation-row">
        <td>${d.dictation_id}</td>
        <td>${d.n_correct}</td>
        <td>${passedDate}</td>
        <td>${percent}%</td>
        <td>${d.direction}</td>
      </tr>`;
    });
    html += `</tbody></table>`;
  } else {
    html += `<p id="vocab-no-dictations-message">Диктантов по этому словарю пока нет.</p>`;
  }

  html += `<div id="back-btn" class="back-button" onclick="loadVocabularies()"><i class="fas fa-arrow-left"></i></div>`;
  html += `<div id="delete-btn" class="delete-button" onclick="deleteVocabulary(${data.vocabulary_id})"><i class="fas fa-trash"></i></div>`;
  html += `</div>`;
  container.innerHTML = html;

  const table = document.getElementById('entries-table');
  if (table) {
    table.removeEventListener('click', handleCellClick);
    table.addEventListener('click', handleCellClick);
  }
}

function editTitle(event) {
  const nameSpan = document.getElementById('vocab-name');
  if (nameSpan.querySelector('input')) return;

  const currentName = nameSpan.textContent;
  nameSpan.textContent = '';
  const input = document.createElement('input');
  input.type = 'text';
  input.id = 'title-input';
  input.value = currentName;
  input.className = 'title-input';
  input.dataset.oldName = currentName;
  nameSpan.appendChild(input);
  input.focus();
  input.select();

  input.addEventListener('blur', function() {
    saveTitle(input.value);
  });

  input.addEventListener('keydown', function(e) {
    if (e.key === 'Enter') {
      input.blur();
    } else if (e.key === 'Escape') {
      nameSpan.textContent = currentName;
    }
  });

  input.addEventListener('input', function() {
    const errorMsg = nameSpan.querySelector('.error-message');
    if (errorMsg) errorMsg.remove();
    this.classList.remove('error-input');
  });
}

async function saveTitle(newName) {
  const nameSpan = document.getElementById('vocab-name');
  const oldError = nameSpan.querySelector('.error-message');
  if (oldError) oldError.remove();

  const input = nameSpan.querySelector('input');
  const trimmedName = newName.trim();
  const oldName = input?.dataset.oldName || nameSpan.textContent;

  if (!trimmedName || trimmedName === oldName) {
    if (input) nameSpan.textContent = oldName;
    return;
  }

  try {
    const response = await fetch(`/vocabulary/${window.currentVocabularyId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: trimmedName })
    });

    if (!response.ok) {
      const errData = await response.json();
      throw new Error(getErrorMessage(errData));
    }

    nameSpan.textContent = trimmedName;
  } catch (error) {
    const errorMsg = document.createElement('div');
    errorMsg.className = 'error-message';
    errorMsg.textContent = error.message;
    const target = input || nameSpan;
    target.parentNode.insertBefore(errorMsg, target.nextSibling);
    if (input) input.classList.add('error-input');
  }
}

document.getElementById('page-dictionaries').addEventListener('click', function(e) {
  const card = e.target.closest('.vocabulary-card');
  if (!card) return;
  const vocabularyId = card.dataset.id;
  if (vocabularyId) loadVocabularyDetail(vocabularyId);
});

async function handleLoadVocabularyFile(input) {
  const file = input.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await fetch('/vocabulary/load', {
      method: 'POST',
      body: formData
    });
    if (!response.ok) {
      const err = await response.json();
      throw new Error(getErrorMessage(err));
    }
    const result = await response.json();

    await Swal.fire({
      icon: 'success',
      title: `Словарь "${result.vocabulary.name}" успешно создан!`,
      html: `
        <p>Добавлено слов: ${result.report.imported}</p>
        <p>Пропущено (дубли): ${result.report.skipped}</p>
        <p>Ошибок: ${result.report.errors.length}</p>
        ${result.report.errors.length > 0 ? `<p style="color:red;">Ошибки: ${result.report.errors.join('; ')}</p>` : ''}
      `,
      confirmButtonText: 'OK'
    });

    if (result.report.errors.length > 0) {
      console.warn('Ошибки импорта:', result.report.errors);
    }
    loadVocabularies();
  } catch (error) {
    await showNotification('error', 'Ошибка', error.message);
  }
  input.value = '';
}

async function startDictation() {
  const data = window.currentVocabularyData;
  if (!data.entries || data.entries.length === 0) {
    showNotification('info', 'Нет слов', 'В этом словаре нет слов для диктанта.');
    return;
  }
  await showDirectionSelection();
}

async function finishDictation() {
  if (!window.currentDirection){
    window.currentDirection = "word_to_translation";
  }

  const inputs = document.querySelectorAll('.dictation-input');
  let correct = 0;
  const total = inputs.length;
  const results = [];

  inputs.forEach(input => {
    const userAnswer = input.value.trim().toLowerCase();
    const correctAnswer = input.dataset.correct.trim().toLowerCase();
    const isCorrect = userAnswer === correctAnswer;
    if (isCorrect) correct++;
    const row = input.closest('tr');
    const displayText = row.querySelector('td:first-child').innerText;
    results.push({ displayText, userAnswer, correctAnswer, isCorrect });
  });

  try {
    const response = await fetch('/dictation', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        vocabulary_id: window.currentVocabularyData.vocabulary_id,
        n_correct: correct,
        direction: window.currentDirection
      })
    });
    if (!response.ok) {
      const err = await response.json();
      throw new Error(getErrorMessage(err));
    }

    let resultHtml = `<p>Правильных ответов: <strong>${correct}</strong> из <strong>${total}</strong></p>`;
    resultHtml += `<table style="width:100%;text-align:left;margin-top:10px;border-collapse:collapse;">`;
    resultHtml += `<tr><th>${window.currentDirection === 'word_to_translation' ? 'Слово' : 'Перевод'}</th><th>Ваш ответ</th><th>Правильный</th><th>Результат</th></tr>`;
    results.forEach(r => {
      const icon = r.isCorrect ? '✅' : '❌';
      resultHtml += `<tr><td>${r.displayText}</td><td>${r.userAnswer || '(пусто)'}</td><td>${r.correctAnswer}</td><td>${icon}</td></tr>`;
    });
    resultHtml += `</table>`;

    await Swal.fire({
      icon: correct === total ? 'success' : 'info',
      title: 'Результаты диктанта',
      html: resultHtml,
      confirmButtonText: 'OK'
    });

    await loadVocabularyDetail(window.currentVocabularyData.vocabulary_id);
  } catch (error) {
    await showNotification('error', 'Ошибка', error.message);
    await loadVocabularyDetail(window.currentVocabularyData.vocabulary_id);
  }
}

async function showDirectionSelection() {
  const { value: direction } = await Swal.fire({
    title: 'Выберите направление диктанта',
    input: 'select',
    inputOptions: {
      'word_to_translation': 'Слово → Перевод',
      'translation_to_word': 'Перевод → Слово'
    },
    inputPlaceholder: 'Выберите направление',
    showCancelButton: true,
    confirmButtonText: 'Начать диктант',
    cancelButtonText: 'Отмена'
  });
  if (direction) {
    startDictationWithDirection(direction);
  }
}

function startDictationWithDirection(direction) {
  window.currentDirection = direction;
  const data = window.currentVocabularyData;
  const container = document.getElementById('page-dictionaries');

  let html = `<div class="detail-wrapper">`;
  html += `<div class="dictation-form">`;
  html += `<h3>Диктант (${direction === 'word_to_translation' ? 'Слово → Перевод' : 'Перевод → Слово'})</h3>`;
  html += `<p>Введите ${direction === 'word_to_translation' ? 'перевод' : 'слово'} для каждого ${direction === 'word_to_translation' ? 'слова' : 'перевода'}:</p>`;
  html += `<div class="table-wrapper"><table class="words-table">`;
  html += `<thead><tr id="dictation-entries-header-row"><th>${direction === 'word_to_translation' ? 'Слово' : 'Перевод'}</th><th>Ваш ответ</th></tr></thead><tbody>`;
  data.entries.forEach((entry, index) => {
    const displayText = direction === 'word_to_translation' ? entry.word : entry.translation;
    const correctText = direction === 'word_to_translation' ? entry.translation : entry.word;
    html += `<tr class="dictation-row">
      <td>${displayText}</td>
      <td><input type="text" class="dictation-input" data-index="${index}" data-correct="${correctText}" placeholder="Введите ${direction === 'word_to_translation' ? 'перевод' : 'слово'}..." /></td>
    </tr>`;
  });
  html += `</tbody></table></div>`;
  html += `<button id="btn-submit" class="btn btn-submit" onclick="finishDictation()">Завершить диктант</button>`;
  html += `<div id="back-btn" class="back-button" onclick="loadVocabularyDetail(${window.currentVocabularyId})"><i class="fas fa-arrow-left"></i></div>`;
  html += `</div>`;
  html += `</div>`;

  container.innerHTML = html;
}