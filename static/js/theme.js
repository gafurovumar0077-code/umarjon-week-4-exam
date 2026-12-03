// Только переключение темы. Вся бизнес-логика остаётся в Django.
let theme = 'dark';
try { theme = localStorage.getItem('velora-theme') || 'dark'; } catch (error) {}
if (theme !== 'light') theme = 'dark';
document.documentElement.dataset.theme = theme;




document.addEventListener('DOMContentLoaded', function () {
    const button = document.querySelector('.theme-toggle');
    if (!button) return;
    function updateTheme() {
        document.documentElement.dataset.theme = theme;
        const label = theme === 'dark' ? 'Светлая тема' : 'Тёмная тема';
        button.querySelector('.theme-label').textContent = label;
        button.setAttribute('aria-label', label);
        button.title = label;
    }
    updateTheme();
    button.addEventListener('click', function () {
        theme = theme === 'dark' ? 'light' : 'dark';
        try { localStorage.setItem('velora-theme', theme); } catch (error) {}
        updateTheme();
    });
});
