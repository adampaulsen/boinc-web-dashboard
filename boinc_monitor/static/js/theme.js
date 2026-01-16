// Theme toggle functionality
(function() {
    const themeKey = 'boinc_theme';
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const savedTheme = localStorage.getItem(themeKey) || (prefersDark ? 'dark' : 'light');
    
    function applyTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem(themeKey, theme);
    }
    
    function toggleTheme() {
        const current = document.documentElement.getAttribute('data-theme') || 'dark';
        const newTheme = current === 'dark' ? 'light' : 'dark';
        applyTheme(newTheme);
    }
    
    // Apply saved theme on load
    applyTheme(savedTheme);
    
    // Expose toggle function globally
    window.toggleTheme = toggleTheme;
})();
