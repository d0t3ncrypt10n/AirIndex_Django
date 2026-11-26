/**
 * AIRINDEX INDIA — Client-side filter handlers
 * Dashboard filter interactions using Vanilla JavaScript.
 * Course: INT253 — Web Development in Python Using Django
 */

// ---------------------------------------------------------------------------
// Route filter (origin/destination/cabin) — DOM DOM DOM
// ---------------------------------------------------------------------------

/**
 * Attach filter change handlers to the dashboard route filter form.
 * When any filter changes, the table rows are shown/hidden via CSS classes.
 */
function initRouteFilters() {
    const filterForm = document.getElementById('dashboard-filter-form');
    if (!filterForm) return;

    const routeTable = document.getElementById('route-analysis-table');
    if (!routeTable) return;

    const filterInputs = filterForm.querySelectorAll('input, select');
    filterInputs.forEach(input => {
        input.addEventListener('change', () => {
            const filterValues = {};
            filterForm.querySelectorAll('input, select').forEach(i => {
                if (i.type === 'checkbox') {
                    filterValues[i.name] = i.checked;
                } else {
                    filterValues[i.name] = i.value;
                }
            });
            applyRouteFilterDOM(filterValues, routeTable);
        });
    });
}

/**
 * Show/hide route table rows based on filter values.
 * @param {object} filters - {origin, destination, cabin_class}
 * @param {HTMLElement} table - The route table TBODY element.
 */
function applyRouteFilterDOM(filters, table) {
    const rows = table.querySelectorAll('tbody tr');
    let visibleCount = 0;

    rows.forEach(row => {
        const originCode = row.dataset.origin || '';
        const destCode = row.dataset.destination || '';
        const cabin = row.dataset.cabin || '';

        const originMatch = (!filters.origin || originCode.includes(filters.origin));
        const destMatch = (!filters.destination || destCode.includes(filters.destination));
        const cabinMatch = (!filters.cabin_class || cabin === filters.cabin_class || cabin === '—');

        if (originMatch && destMatch && cabinMatch) {
            row.style.display = '';
            visibleCount++;
        } else {
            row.style.display = 'none';
        }
    });

    // Update empty state message
    const tbody = table.querySelector('tbody');
    const emptyMsg = tbody.querySelector('.empty-state');
    if (emptyMsg) {
        emptyMsg.style.display = visibleCount === 0 ? 'block' : 'none';
    }
}

// ---------------------------------------------------------------------------
// Airline comparison filter
// ---------------------------------------------------------------------------

/**
 * Attach airline comparison filter handlers.
 */
function initAirlineFilters() {
    const form = document.getElementById('airline-comparison-filter');
    if (!form) return;

    const table = document.getElementById('airline-comparison-table');
    if (!table) return;

    form.addEventListener('change', () => {
        const selectedAirline = form.querySelector('select').value;
        const rows = table.querySelectorAll('tbody tr');

        rows.forEach(row => {
            const airline = row.dataset.airline || '';
            if (!selectedAirline || airline === selectedAirline) {
                row.style.display = '';
            } else {
                row.style.display = 'none';
            }
        });
    });
}

// ---------------------------------------------------------------------------
// Dashboard section toggles
// ---------------------------------------------------------------------------

/**
 * Toggle a dashboard section (show/hide content).
 * @param {string} sectionId - The section's ID.
 */
function toggleSection(sectionId) {
    const section = document.getElementById(sectionId);
    if (!section) return;
    const isHidden = section.classList.contains('hidden');
    if (isHidden) {
        section.classList.remove('hidden');
        section.classList.add('visible');
    } else {
        section.classList.add('hidden');
        section.classList.remove('visible');
    }
}

// Expose globally
window.AIRINDEX = window.AIRINDEX || {};
window.AIRINDEX.initRouteFilters = initRouteFilters;
window.AIRINDEX.applyRouteFilterDOM = applyRouteFilterDOM;
window.AIRINDEX.initAirlineFilters = initAirlineFilters;
window.AIRINDEX.toggleSection = toggleSection;