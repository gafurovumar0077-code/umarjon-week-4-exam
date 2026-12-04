(() => {
    const root = document.documentElement;
    const systemTheme = matchMedia('(prefers-color-scheme: dark)');
    let savedTheme;

    try { savedTheme = localStorage.getItem('velora-theme'); } catch { /* Storage can be disabled. */ }

    function setTheme(theme) {
        root.dataset.theme = theme;
        const label = theme === 'dark' ? 'Включить светлую тему' : 'Включить тёмную тему';
        document.querySelectorAll('[data-theme-toggle]').forEach(button => {
            button.setAttribute('aria-label', label);
            button.title = label;
        });
        const chromeColor = document.querySelector('meta[name="theme-color"]');
        if (chromeColor) chromeColor.content = theme === 'dark' ? '#191614' : '#f5f2ec';
    }

    const preferredTheme = () => systemTheme.matches ? 'dark' : 'light';
    setTheme(savedTheme === 'light' || savedTheme === 'dark' ? savedTheme : preferredTheme());

    document.addEventListener('DOMContentLoaded', () => {
        setTheme(root.dataset.theme);
        let transitionTimer;
        document.querySelectorAll('[data-theme-toggle]').forEach(button => {
            button.hidden = false;
            button.addEventListener('click', () => {
                root.dataset.themeTransition = '';
                clearTimeout(transitionTimer);
                savedTheme = root.dataset.theme === 'dark' ? 'light' : 'dark';
                setTheme(savedTheme);
                try { localStorage.setItem('velora-theme', savedTheme); } catch { /* Theme still applies for this page. */ }
                transitionTimer = setTimeout(() => delete root.dataset.themeTransition, 260);
            });
        });
        systemTheme.addEventListener('change', () => {
            if (savedTheme !== 'light' && savedTheme !== 'dark') setTheme(preferredTheme());
        });
    });
})();
