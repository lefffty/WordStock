const menuToggle = document.getElementById('menuToggle');
const sidebar = document.getElementById('sidebar');
const overlay = document.getElementById('overlay');
const closeSidebar = document.getElementById('closeSidebar');

function toggleSidebar() {
  sidebar.classList.toggle('open');
  overlay.classList.toggle('active');
}

menuToggle.addEventListener('click', toggleSidebar);
closeSidebar.addEventListener('click', toggleSidebar);
overlay.addEventListener('click', toggleSidebar);
document.addEventListener('keydown', function(e) {
  if (e.key === 'Escape' && sidebar.classList.contains('open')) {
    toggleSidebar();
  }
});

const menuItems = document.querySelectorAll('.sidebar nav ul li');
const pages = document.querySelectorAll('.page');

function showPage(pageId) {
  pages.forEach(p => p.style.display = 'none');
  const target = document.getElementById('page-' + pageId);
  if (target) {
    if (pageId === 'home') {
      target.style.display = 'flex';
    } else {
      target.style.display = 'block';
    }
  }
}

menuItems.forEach(item => {
  item.addEventListener('click', function(e) {
    const page = this.dataset.page;

    if (page === 'logout') {
      alert('Выход из приложения (вы можете вызвать здесь Python-код)');
      return;
    }

    menuItems.forEach(i => i.classList.remove('active'));
    this.classList.add('active');

    if (page === 'dictionaries') {
      pages.forEach(p => p.style.display = 'none');
      loadVocabularies();
    } else {
      showPage(page);
    }

    if (sidebar.classList.contains('open')) {
      toggleSidebar();
    }
  });
});