/**
 * AIRINDEX INDIA — Main JavaScript
 * Common utilities, fetch wrapper, and responsive navbar controller.
 * Course: INT253 — Web Development in Python Using Django
 *
 * Uses Vanilla JavaScript only. No jQuery, React, Vue, or Angular.
 */

'use strict';

/**
 * Fetch JSON from a Django view endpoint.
 * @param {string} url - The API endpoint URL.
 * @param {object} options - Optional fetch options.
 * @returns {Promise<object>} Parsed JSON response.
 */
async function fetchJSON(url, options = {}) {
    try {
        const response = await fetch(url, {
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                ...options.headers,
            },
            ...options,
        });

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        return await response.json();
    } catch (error) {
        console.error(`fetchJSON error for ${url}:`, error);
        throw error;
    }
}

/**
 * Get the CSRF token from the cookie (required for POST requests).
 * @returns {string} The CSRF token value.
 */
function getCSRFToken() {
    const cookies = document.cookie.split(';');
    for (const cookie of cookies) {
        const [name, value] = cookie.trim().split('=');
        if (name === 'csrftoken') {
            return value;
        }
    }
    return '';
}

/**
 * Responsive site navigation controller.
 * Collapses into a native popover menu only when the inline row no longer fits.
 */
function initNavbar() {
    const header = document.getElementById('site-header');
    const menu = document.getElementById('site-menu');
    if (!header || !menu) return;

    // Load popover polyfill only when native Popover API is unsupported
    if (!Object.hasOwn(HTMLElement.prototype, 'popover')) {
        import('https://unpkg.com/@oddbird/popover-polyfill@latest/dist/popover.min.js').catch(() => {});
    }

    const inner = header.querySelector('.header-inner');
    if (!inner) return;

    let lastWidth = header.clientWidth;

    function updateNavLayout() {
        const wasOpen = menu.matches(':popover-open') || menu.classList.contains(':popover-open');
        header.classList.add('is-measuring', 'is-wide');
        menu.removeAttribute('popover');

        const fits = inner.scrollWidth <= inner.clientWidth;

        if (fits) {
            header.classList.add('is-wide');
            menu.removeAttribute('popover');
        } else {
            header.classList.remove('is-wide');
            menu.setAttribute('popover', 'auto');
            if (wasOpen && typeof menu.showPopover === 'function') {
                try { menu.showPopover(); } catch (_) {}
            }
        }

        requestAnimationFrame(() => {
            header.classList.remove('is-measuring');
        });
    }

    updateNavLayout();

    if (typeof ResizeObserver === 'function') {
        const observer = new ResizeObserver(() => {
            const currentWidth = header.clientWidth;
            const isWide = header.classList.contains('is-wide');
            if (isWide || currentWidth > lastWidth) {
                updateNavLayout();
            }
            lastWidth = currentWidth;
        });
        observer.observe(header);
        observer.observe(menu);
    } else {
        window.addEventListener('resize', updateNavLayout);
    }
}

document.addEventListener('DOMContentLoaded', initNavbar);
