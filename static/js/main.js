/**
 * AIRINDEX INDIA — Main JavaScript
 * Common utilities, fetch wrapper, and design system interactions.
 * High-Density Modern Corporate Design System
 */

'use strict';

// ---------------------------------------------------------------------------
// Design System Utilities
// ---------------------------------------------------------------------------

/**
 * Get CSS custom property value
 * @param {string} property - CSS custom property name (e.g., '--secondary')
 * @param {HTMLElement} [element=document.documentElement] - Element to get property from
 * @returns {string} Computed value
 */
function getDesignToken(property, element = document.documentElement) {
    return getComputedStyle(element).getPropertyValue(property).trim();
}

/**
 * Debounce function
 * @param {Function} fn - Function to debounce
 * @param {number} delay - Delay in ms
 * @returns {Function} Debounced function
 */
function debounce(fn, delay) {
    let timeoutId;
    return (...args) => {
        clearTimeout(timeoutId);
        timeoutId = setTimeout(() => fn.apply(this, args), delay);
    };
}

/**
 * Throttle function
 * @param {Function} fn - Function to throttle
 * @param {number} limit - Limit in ms
 * @returns {Function} Throttled function
 */
function throttle(fn, limit) {
    let inThrottle;
    return (...args) => {
        if (!inThrottle) {
            fn.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

// ---------------------------------------------------------------------------
// Fetch Wrapper
// ---------------------------------------------------------------------------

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

// ---------------------------------------------------------------------------
// Toast Notifications
// ---------------------------------------------------------------------------

/**
 * Show a toast notification
 * @param {string} message - Message to display
 * @param {string} [type='info'] - Type: 'info', 'success', 'warning', 'error'
 * @param {number} [duration=4000] - Duration in ms
 */
function showToast(message, type = 'info', duration = 4000) {
    const container = getOrCreateToastContainer();
    
    const toast = document.createElement('div');
    toast.className = `toast toast--${type}`;
    toast.setAttribute('role', 'alert');
    toast.setAttribute('aria-live', 'polite');
    
    const icons = {
        info: 'info',
        success: 'check_circle',
        warning: 'warning',
        error: 'error'
    };
    
    toast.innerHTML = `
        <span class="material-symbols-outlined toast__icon" aria-hidden="true">${icons[type]}</span>
        <span class="toast__message">${message}</span>
        <button class="toast__close" aria-label="Dismiss">
            <span class="material-symbols-outlined" aria-hidden="true">close</span>
        </button>
    `;
    
    toast.querySelector('.toast__close').addEventListener('click', () => {
        toast.remove();
    });
    
    container.appendChild(toast);
    
    // Trigger animation
    requestAnimationFrame(() => {
        toast.classList.add('toast--visible');
    });
    
    // Auto-dismiss
    setTimeout(() => {
        toast.classList.remove('toast--visible');
        setTimeout(() => toast.remove(), 300);
    }, duration);
    
    return toast;
}

function getOrCreateToastContainer() {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.style.cssText = `
            position: fixed;
            top: 5rem;
            right: 1.5rem;
            z-index: 600;
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
            pointer-events: none;
        `;
        document.body.appendChild(container);
    }
    return container;
}

// ---------------------------------------------------------------------------
// Modal Helpers
// ---------------------------------------------------------------------------

/**
 * Open a modal dialog
 * @param {string} modalId - ID of the modal element
 */
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (!modal) return;
    
    modal.classList.add('modal-overlay--open');
    document.body.style.overflow = 'hidden';
    modal.querySelector('.modal__close')?.focus();
    
    // Close on backdrop click
    modal.addEventListener('click', function backdropClick(e) {
        if (e.target === modal) {
            closeModal(modalId);
        }
    });
    
    // Close on Escape
    const escapeHandler = (e) => {
        if (e.key === 'Escape') {
            closeModal(modalId);
            document.removeEventListener('keydown', escapeHandler);
        }
    };
    document.addEventListener('keydown', escapeHandler);
}

/**
 * Close a modal dialog
 * @param {string} modalId - ID of the modal element
 */
function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (!modal) return;
    
    modal.classList.remove('modal-overlay--open');
    document.body.style.overflow = '';
}

// ---------------------------------------------------------------------------
// Table Utilities
// ---------------------------------------------------------------------------

/**
 * Initialize sortable table headers
 * @param {HTMLTableElement} table - Table element
 */
function initSortableTable(table) {
    const headers = table.querySelectorAll('th[data-sort]');
    headers.forEach(th => {
        th.style.cursor = 'pointer';
        th.addEventListener('click', () => {
            const column = th.dataset.sort;
            const currentDir = th.dataset.sortDir || 'asc';
            const newDir = currentDir === 'asc' ? 'desc' : 'asc';
            
            // Update all headers
            headers.forEach(h => {
                h.dataset.sortDir = '';
                h.classList.remove('sorted-asc', 'sorted-desc');
            });
            
            th.dataset.sortDir = newDir;
            th.classList.add(`sorted-${newDir}`);
            
            // Sort rows
            const tbody = table.querySelector('tbody');
            const rows = Array.from(tbody.querySelectorAll('tr'));
            const colIndex = Array.from(th.parentNode.children).indexOf(th);
            
            rows.sort((a, b) => {
                const aVal = a.children[colIndex]?.textContent.trim() || '';
                const bVal = b.children[colIndex]?.textContent.trim() || '';
                
                // Try numeric comparison
                const aNum = parseFloat(aVal.replace(/[₹,]/g, ''));
                const bNum = parseFloat(bVal.replace(/[₹,]/g, ''));
                
                if (!isNaN(aNum) && !isNaN(bNum)) {
                    return newDir === 'asc' ? aNum - bNum : bNum - aNum;
                }
                
                return newDir === 'asc' 
                    ? aVal.localeCompare(bVal) 
                    : bVal.localeCompare(aVal);
            });
            
            rows.forEach(row => tbody.appendChild(row));
        });
    });
}

/**
 * Initialize filterable table
 * @param {HTMLTableElement} table - Table element
 * @param {HTMLFormElement} filterForm - Filter form element
 */
function initFilterableTable(table, filterForm) {
    const inputs = filterForm.querySelectorAll('input, select');
    
    const applyFilters = debounce(() => {
        const filters = {};
        inputs.forEach(input => {
            if (input.type === 'checkbox') {
                filters[input.name] = input.checked;
            } else {
                filters[input.name] = input.value.toLowerCase();
            }
        });
        
        const rows = table.querySelectorAll('tbody tr');
        let visibleCount = 0;
        
        rows.forEach(row => {
            let match = true;
            
            Object.entries(filters).forEach(([name, value]) => {
                if (!value) return;
                
                const cell = row.querySelector(`[data-${name}]`);
                if (cell) {
                    const cellValue = cell.textContent.toLowerCase();
                    if (typeof value === 'boolean') {
                        match = match && cellValue === 'true';
                    } else {
                        match = match && cellValue.includes(value);
                    }
                }
            });
            
            row.style.display = match ? '' : 'none';
            if (match) visibleCount++;
        });
        
        // Update count
        const countEl = document.getElementById('filter-result-count');
        if (countEl) {
            countEl.textContent = visibleCount;
        }
    }, 150);
    
    inputs.forEach(input => {
        input.addEventListener('input', applyFilters);
        input.addEventListener('change', applyFilters);
    });
}

// ---------------------------------------------------------------------------
// Copy to Clipboard
// ---------------------------------------------------------------------------

/**
 * Copy text to clipboard
 * @param {string} text - Text to copy
 * @returns {Promise<boolean>} Success status
 */
async function copyToClipboard(text) {
    try {
        await navigator.clipboard.writeText(text);
        showToast('Copied to clipboard', 'success');
        return true;
    } catch (error) {
        console.error('Copy failed:', error);
        showToast('Failed to copy', 'error');
        return false;
    }
}

// ---------------------------------------------------------------------------
// Initialization
// ---------------------------------------------------------------------------

document.addEventListener('DOMContentLoaded', () => {
    // Initialize sortable tables
    document.querySelectorAll('table[data-sortable]').forEach(initSortableTable);
    
    // Initialize filterable tables
    document.querySelectorAll('form[data-filter-table]').forEach(form => {
        const tableId = form.dataset.filterTable;
        const table = document.getElementById(tableId);
        if (table) initFilterableTable(table, form);
    });
    
    // Initialize copy buttons
    document.querySelectorAll('[data-copy]').forEach(btn => {
        btn.addEventListener('click', () => {
            const text = btn.dataset.copy;
            copyToClipboard(text);
        });
    });
    
    // Initialize modal triggers
    document.querySelectorAll('[data-modal]').forEach(trigger => {
        trigger.addEventListener('click', () => {
            openModal(trigger.dataset.modal);
        });
    });
    
    console.log('AIRINDEX INDIA — main.js loaded');
});

// Export for global access
window.AIRINDEX = {
    fetchJSON,
    getCSRFToken,
    getDesignToken,
    debounce,
    throttle,
    showToast,
    openModal,
    closeModal,
    initSortableTable,
    initFilterableTable,
    copyToClipboard,
};