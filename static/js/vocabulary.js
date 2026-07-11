let allWords = [];
let allTranslations = [];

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

    // Заголовок с кнопками
    let html = `
      <div class="header-with-button">
        <h1><i class="fas fa-book"></i> Мои словари</h1>
        <div class="header-actions">
          <button class="add-button" onclick="showAddVocabularyForm()" title="Создать новый словарь">
            <i class="fas fa-plus"></i>
          </button>
          <button class="load-button" onclick="document.getElementById('load-vocabulary-input').click()" title="Загрузить словарь из JSON">
            <i class="fas fa-file-import"></i>
          </button>
          <input type="file" id="load-vocabulary-input" accept=".json" style="display: none;" onchange="handleLoadVocabularyFile(this)" />
        </div>
      </div>
    `;

    if (vocabularies.length === 0) {
      html += `<p>У вас пока нет словарей. Создайте первый!</p>`;
    } else {
      html += `<div class="vocabulary-grid">`;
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
          <button type="submit" class="btn-submit">Создать</button>
          <button type="button" class="btn-cancel" onclick="loadVocabularies()">Отмена</button>
        </div>
      </form>
    </div>
  `;

  document.getElementById('add-vocabulary-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    const nameInput = document.getElementById('vocabulary-name');
    const name = nameInput.value.trim();
    if (!name) {
      alert('Введите название словаря');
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
        throw new Error(errData.detail || 'Ошибка при создании словаря');
      }
      // Успешно создано – возвращаемся к списку
      loadVocabularies();
    } catch (error) {
      alert('Ошибка: ' + error.message);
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
      throw new Error(errData.detail || 'Ошибка удаления');
    }
    // Успех – показываем уведомление и обновляем список
    await Swal.fire({
      icon: 'success',
      title: 'Удалено!',
      text: 'Словарь успешно удалён.',
      timer: 1500,
      showConfirmButton: false
    });
    loadVocabularies();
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
    <h1 id="vocab-title" onclick="editTitle()">Словарь: ${data.name}</h1>
    <p><strong>Создан:</strong> ${new Date(data.created_at).toLocaleString('ru-RU')}</p>
    <p><strong>Количество слов:</strong> ${data.entries ? data.entries.length : 0}</p>
  `;

  // Формируем кнопку "Диктант" только если есть слова
  let dictationButtonHtml = '';
  if (data.entries && data.entries.length > 0) {
    dictationButtonHtml = `<button class="dictation-button" onclick="startDictation()"><i class="fas fa-pen"></i> Диктант</button>`;
  }

  html += `<div class="entries-section" id="entries-section-container">`;
  html += `
    <div class="entries-header">
      <div>
        <button class="add-entry-button" onclick="showAddEntryForm()"><i class="fas fa-plus"></i> Добавить слово</button>
        ${dictationButtonHtml}
        <button class="import-button" onclick="document.getElementById('import-file-input').click()"><i class="fas fa-file-import"></i> Импорт</button>
        <input type="file" id="import-file-input" accept=".json" style="display: none;" onchange="handleImportFile(this)" />
      </div>
    </div>
  `;

  if (data.entries && data.entries.length > 0) {
    html += `<div class="table-wrapper">`;
    html += `<table class="words-table" id="entries-table">
      <thead>
        <tr>
          <th>Слово</th>
          <th>Перевод</th>
          <th>Действия</th>
        </tr>
      </thead>
      <tbody>`;
    data.entries.forEach(entry => {
      html += `
        <tr>
          <td data-entry-id="${entry.entry_id}" data-word-id="${entry.word_id}" data-type="word">${entry.word}</td>
          <td data-entry-id="${entry.entry_id}" data-translation-id="${entry.translation_id}" data-type="translation">${entry.translation}</td>
          <td><span class="delete-entry-btn" onclick="deleteEntry(${entry.entry_id})"><i class="fas fa-trash"></i></span></td>
        </tr>`;
    });
    html += `</tbody></table>`;
    html += `</div>`;
  } else {
    html += `<p>В этом словаре нет слов.</p>`;
  }

  html += `</div>`; // entries-section

  const totalWords = data.entries ? data.entries.length : 0;
  // Диктанты
  html += `<h3>Диктанты</h3>`;
  if (data.dictations && data.dictations.length > 0) {
    html += `<table class="words-table dictations-table">
      <thead>
        <tr>
          <th>ID</th>
          <th>Правильных ответов</th>
          <th>Дата прохождения</th>
          <th>% правильных</th>
        </tr>
      </thead>
      <tbody>`;
    data.dictations.forEach(d => {
      const passedDate = new Date(d.passed_at).toLocaleString('ru-RU');
      // Вычисляем процент, избегая деления на ноль
      const percent = totalWords > 0 ? Math.round((d.n_correct / totalWords) * 100) : 0;
      html += `<tr>
        <td>${d.dictation_id}</td>
        <td>${d.n_correct}</td>
        <td>${passedDate}</td>
        <td>${percent}%</td>
      </tr>`;
    });
    html += `</tbody></table>`;
  } else {
    html += `<p>Диктантов по этому словарю пока нет.</p>`;
  }

  html += `<div class="back-button" onclick="loadVocabularies()"><i class="fas fa-arrow-left"></i></div>`;
  html += `<div class="delete-button" onclick="deleteVocabulary(${data.vocabulary_id})"><i class="fas fa-trash"></i></div>`;
  html += `</div>`;
  container.innerHTML = html;

  // Обработчики кликов на ячейки (с новым механизмом)
  const table = document.getElementById('entries-table');
  if (table) {
    table.removeEventListener('click', handleCellClick);
    table.addEventListener('click', handleCellClick);
  }
}

function editTitle() {
  const titleEl = document.getElementById('vocab-title');
  if (titleEl.querySelector('input')) return;

  const currentName = titleEl.textContent.replace('Словарь: ', '');
  // Очищаем содержимое, но сохраняем текст «Словарь: »
  titleEl.innerHTML = '';
  const prefix = document.createTextNode('Словарь: ');
  titleEl.appendChild(prefix);

  const input = document.createElement('input');
  input.type = 'text';
  input.value = currentName;
  input.className = 'title-input';
  titleEl.appendChild(input);

  input.focus();
  input.select();

  // Сохранить при потере фокуса
  input.addEventListener('blur', function() {
    saveTitle(input.value);
  });

  // Сохранить по Enter, отмена по Escape
  input.addEventListener('keydown', function(e) {
    if (e.key === 'Enter') {
      input.blur();
    } else if (e.key === 'Escape') {
      // Отмена – восстановить исходное название
      titleEl.innerHTML = `Словарь: ${currentName}`;
      titleEl.onclick = editTitle;
    }
  });
}

async function saveTitle(newName) {
  const titleEl = document.getElementById('vocab-title');
  const oldName = titleEl.textContent.replace('Словарь: ', '');
  const trimmedName = newName.trim();

  if (!trimmedName || trimmedName === oldName) {
    // Если имя не изменилось или пустое, восстанавливаем
    titleEl.innerHTML = `Словарь: ${oldName}`;
    titleEl.onclick = editTitle;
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
      throw new Error(errData.detail || 'Ошибка обновления');
    }

    // Успешно – обновляем заголовок
    titleEl.innerHTML = `Словарь: ${trimmedName}`;
    titleEl.onclick = editTitle;
  } catch (error) {
    alert('Ошибка: ' + error.message);
    // Восстанавливаем старое имя
    titleEl.innerHTML = `Словарь: ${oldName}`;
    titleEl.onclick = editTitle;
  }
}

// Обработчик клика на карточку словаря (делегирование)
document.getElementById('page-dictionaries').addEventListener('click', function(e) {
  // Ищем ближайший родительский элемент с классом vocabulary-card
  const card = e.target.closest('.vocabulary-card');
  if (!card) return;

  const vocabularyId = card.dataset.id;
  if (vocabularyId) {
    // Вызываем функцию для загрузки деталей словаря
    loadVocabularyDetail(vocabularyId);
  }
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
      throw new Error(err.detail || 'Ошибка загрузки словаря');
    }
    const result = await response.json();

    // Модальное окно успеха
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
    // Перезагружаем список словарей
    loadVocabularies();
  } catch (error) {
    // Модальное окно ошибки
    await Swal.fire({
      icon: 'error',
      title: 'Ошибка',
      text: error.message
    });
  }
  // Очищаем input
  input.value = '';
}

function startDictation() {
  const data = window.currentVocabularyData;
  if (!data.entries || data.entries.length === 0) {
    Swal.fire({
      icon: 'info',
      title: 'Нет слов',
      text: 'В этом словаре нет слов для диктанта.'
    });
    return;
  }

  const container = document.getElementById('entries-section-container');
  let html = `<div class="dictation-form">`;
  html += `<h3>Диктант</h3>`;
  html += `<p>Введите перевод для каждого слова:</p>`;
  html += `<div class="table-wrapper"><table class="words-table">`;
  html += `<thead><tr><th>Слово</th><th>Ваш ответ</th></tr></thead><tbody>`;
  data.entries.forEach((entry, index) => {
    html += `<tr>
      <td>${entry.word}</td>
      <td><input type="text" class="dictation-input" data-index="${index}" data-correct="${entry.translation}" placeholder="Введите перевод..." /></td>
    </tr>`;
  });
  html += `</tbody></table></div>`;
  html += `<button class="btn-submit" onclick="finishDictation()">Завершить диктант</button>`;
  html += `</div>`;
  container.innerHTML = html;
}

async function finishDictation() {
  const inputs = document.querySelectorAll('.dictation-input');
  let correct = 0;
  const total = inputs.length;
  const results = [];

  inputs.forEach(input => {
    const userAnswer = input.value.trim().toLowerCase();
    const correctAnswer = input.dataset.correct.trim().toLowerCase();
    const isCorrect = userAnswer === correctAnswer;
    if (isCorrect) correct++;
    const word = input.closest('tr').querySelector('td:first-child').innerText;
    results.push({ word, userAnswer, correctAnswer, isCorrect });
  });

  try {
    const response = await fetch('/dictation', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        vocabulary_id: window.currentVocabularyData.vocabulary_id,
        n_correct: correct
      })
    });
    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'Ошибка сохранения диктанта');
    }

    // Формируем детальный отчёт
    let resultHtml = `<p>Правильных ответов: <strong>${correct}</strong> из <strong>${total}</strong></p>`;
    resultHtml += `<table style="width:100%;text-align:left;margin-top:10px;border-collapse:collapse;">`;
    resultHtml += `<tr><th>Слово</th><th>Ваш ответ</th><th>Правильный</th><th>Результат</th></tr>`;
    results.forEach(r => {
      const icon = r.isCorrect ? '✅' : '❌';
      resultHtml += `<tr><td>${r.word}</td><td>${r.userAnswer || '(пусто)'}</td><td>${r.correctAnswer}</td><td>${icon}</td></tr>`;
    });
    resultHtml += `</table>`;

    await Swal.fire({
      icon: correct === total ? 'success' : 'info',
      title: 'Результаты диктанта',
      html: resultHtml,
      confirmButtonText: 'OK'
    });

    // Возвращаемся к обычному виду
    loadVocabularyDetail(window.currentVocabularyData.vocabulary_id);
  } catch (error) {
    Swal.fire({
      icon: 'error',
      title: 'Ошибка',
      text: error.message
    });
    // Перезагружаем детали словаря для восстановления состояния
    loadVocabularyDetail(window.currentVocabularyData.vocabulary_id);
  }
}