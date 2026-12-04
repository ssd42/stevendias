// Google Analytics
(function() {
    const script1 = document.createElement('script');
    script1.async = true;
    script1.src = 'https://www.googletagmanager.com/gtag/js?id=G-L1BH3YC0F3';
    document.head.appendChild(script1);

    const script2 = document.createElement('script');
    script2.textContent = `
        window.dataLayer = window.dataLayer || [];
        function gtag(){dataLayer.push(arguments);}
        gtag('js', new Date());
        gtag('config', 'G-L1BH3YC0F3');
    `;
    document.head.appendChild(script2);
})();

// Blog posts: send one "article_read" event per visit, the first time the
// reader reaches the end of the article or has had it open for 30 seconds.
// trigger tells you which one happened ("end" or "time").
window.addEventListener('DOMContentLoaded', function() {
    const match = location.pathname.match(/^\/blog\/([^/]+)\/?(index\.html)?$/);
    const article = document.querySelector('article');
    if (!match || !article || typeof gtag !== 'function') return;

    const slug = match[1];
    let sent = false;
    function send(trigger) {
        if (sent) return;
        sent = true;
        gtag('event', 'article_read', { article: slug, trigger: trigger });
    }

    // End of article: watch a marker placed after its last paragraph.
    // Start watching after 5 seconds so a page that loads already scrolled
    // to the bottom, or a bot, doesn't count as a read.
    const marker = document.createElement('div');
    article.appendChild(marker);
    if ('IntersectionObserver' in window) {
        setTimeout(function() {
            new IntersectionObserver(function(entries, observer) {
                if (entries[0].isIntersecting) {
                    send('end');
                    observer.disconnect();
                }
            }).observe(marker);
        }, 5000);
    }

    // 30 seconds of the tab actually being visible.
    let visibleMs = 0;
    const timer = setInterval(function() {
        if (sent) return clearInterval(timer);
        if (document.visibilityState === 'visible') visibleMs += 1000;
        if (visibleMs >= 30000) {
            send('time');
            clearInterval(timer);
        }
    }, 1000);
});

// Blog index: put a "New" badge on the latest post if it's under 14 days old.
window.addEventListener('DOMContentLoaded', function() {
    const entries = document.querySelectorAll('.article-enumerator');
    if (!entries.length) return;

    // Find the newest post by its <time datetime="YYYY-MM-DD">.
    let latest = null, latestDate = null;
    entries.forEach(function(entry) {
        const time = entry.querySelector('time[datetime]');
        if (!time) return;
        const [y, m, d] = time.getAttribute('datetime').split('-').map(Number);
        const date = new Date(y, m - 1, d);
        if (!latestDate || date > latestDate) {
            latest = entry;
            latestDate = date;
        }
    });
    if (!latest) return;

    const ageDays = (Date.now() - latestDate.getTime()) / 86400000;
    if (ageDays < 14) {
        const badge = document.createElement('span');
        badge.className = 'new-badge';
        badge.textContent = 'New';
        // Keep the badge on the same line as the title's last word, so it
        // never wraps onto a line by itself.
        const title = latest.querySelector('.article-title');
        const text = title.textContent.trimEnd();
        const cut = text.lastIndexOf(' ') + 1;
        const tail = document.createElement('span');
        tail.style.whiteSpace = 'nowrap';
        tail.textContent = text.slice(cut);
        tail.appendChild(badge);
        title.textContent = text.slice(0, cut);
        title.appendChild(tail);
    }
});

// Auto-update copyright year
window.addEventListener('DOMContentLoaded', function() {
    const yearElement = document.getElementById('year');
    if (yearElement) {
        yearElement.textContent = new Date().getFullYear();
    }
});
