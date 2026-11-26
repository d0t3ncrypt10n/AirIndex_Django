/**
 * AIRINDEX INDIA — Main JavaScript
 * Common utilities and fetch wrapper.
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

// Log that JS loaded (useful for debugging)
console.log('AIRINDEX INDIA — main.js loaded');
