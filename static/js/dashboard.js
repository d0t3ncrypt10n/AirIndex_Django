/**
 * AIRINDEX INDIA — Dashboard JavaScript
 * Chart.js rendering, filter handlers, and fetch wrappers.
 * Course: INT253 — Web Development in Python Using Django
 *
 * Uses Vanilla JavaScript only. No jQuery, React, Vue, or Angular.
 */

'use strict';

// ---------------------------------------------------------------------------
// Base fetch wrapper — adds CSRF token and handles errors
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
                'Content-Type': 'application/json',
                ...options.headers,
            },
            ...options,
        });

        if (!response.ok) {
            const errText = await response.text();
            throw new Error(`HTTP ${response.status}: ${response.statusText} — ${errText}`);
        }

        return await response.json();
    } catch (error) {
        console.error(`fetchJSON error for ${url}:`, error);
        throw error;
    }
}

// ---------------------------------------------------------------------------
// Dashboard initialization
// ---------------------------------------------------------------------------

/**
 * Initialize the dashboard: load KPIs and chart data on page load.
 */
async function initDashboard() {
    const csrfToken = getCSRFToken();

    // KPI fetch
    try {
        const kpi = await fetchJSON('/dashboard/');
        updateKPIs(kpi.kpis);
    } catch (e) {
        console.error('Failed to load KPIs:', e);
    }

    // Index trend chart
    try {
        const trend = await fetchJSON('/dashboard/analytics/');
        renderIndexTrend(trend);
    } catch (e) {
        console.error('Failed to load index trend:', e);
    }

    // Route analysis
    try {
        const routeAnalysis = await fetchJSON('/dashboard/route-analysis/');
        renderRouteAnalysis(routeAnalysis);
    } catch (e) {
        console.error('Failed to load route analysis:', e);
    }

    // Airline comparison
    try {
        const airlineComparison = await fetchJSON('/dashboard/airline-comparison/');
        renderAirlineComparison(airlineComparison);
    } catch (e) {
        console.error('Failed to load airline comparison:', e);
    }
}

// ---------------------------------------------------------------------------
// KPI updates
// ---------------------------------------------------------------------------

/**
 * Update the KPI cards with new data.
 * @param {object} kpis - KPIs object from the dashboard view.
 */
function updateKPIs(kpis) {
    const cards = {
        currentIndex: document.querySelector('.kpi-value'),
        monitoredRoutes: document.querySelectorAll('.kpi-value')[1],
        totalObservations: document.querySelectorAll('.kpi-value')[2],
        lastCollection: document.querySelectorAll('.kpi-value')[3],
    };

    if (cards.currentIndex && kpis.current_index !== undefined) {
        cards.currentIndex.textContent = kpis.current_index;
    }
    if (cards.monitoredRoutes && kpis.monitored_routes !== undefined) {
        cards.monitoredRoutes.textContent = kpis.monitored_routes;
    }
    if (cards.totalObservations && kpis.total_observations !== undefined) {
        cards.totalObservations.textContent = kpis.total_observations;
    }
    if (cards.lastCollection && kpis.last_collection !== undefined) {
        cards.lastCollection.textContent =
            typeof kpis.last_collection === 'object'
                ? kpis.last_collection.format('YYYY-MM-D')
                : kpis.last_collection;
    }
}

// ---------------------------------------------------------------------------
// Chart.js helpers
// ---------------------------------------------------------------------------

/**
 * Render the aggregate index trend chart (Chart.js).
 * @param {object} data - Trend data from /dashboard/analytics/
 */
function renderIndexTrend(data) {
    const ctx = document.getElementById('indexTrendChart');
    if (!ctx) return;

    // Destroy existing chart if present
    if (window.indexTrendChart) {
        window.indexTrendChart.destroy();
    }

    const labels = data.labels || [];
    const values = data.values || [];

    window.indexTrendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'AIRINDEX',
                data: values,
                borderColor: '#2563eb',
                backgroundColor: 'rgba(37, 99, 235, 0.1)',
                tension: 0.2,
                fill: true,
            }],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                },
            },
            scales: {
                y: {
                    beginAtZero: false,
                    ticks: {
                        callback: function(value) {
                            return '₹' + value;
                        },
                    },
                },
            },
        },
    });
}

/**
 * Render the route analysis bar chart.
 * @param {object} data - Route analysis data from /dashboard/route-analysis/
 */
function renderRouteAnalysis(data) {
    const ctx = document.getElementById('routeAnalysisChart');
    if (!ctx) return;

    if (window.routeAnalysisChart) {
        window.routeAnalysisChart.destroy();
    }

    const labels = data.labels || [];
    const values = data.values || [];

    window.routeAnalysisChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Avg Fare (₹)',
                data: values,
                backgroundColor: 'rgba(37, 99, 235, 0.5)',
                borderColor: '#2563eb',
            }],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
            },
            scales: {
                y: {
                    beginAtZero: true,
                },
            },
        },
    });
}

/**
 * Render the airline comparison pie/donut chart.
 * @param {object} data - Airline comparison data from /dashboard/airline-comparison/
 */
function renderAirlineComparison(data) {
    const ctx = document.getElementById('airlineComparisonChart');
    if (!ctx) return;

    if (window.airlineComparisonChart) {
        window.airlineComparisonChart.destroy();
    }

    const labels = data.labels || [];
    const values = data.values || [];

    window.airlineComparisonChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                label: 'Average Fare',
                data: values,
                backgroundColor: [
                    '#2563eb', '#1d4ed8', '#64748b', '#a0a4a8', '#cbd5e1',
                ],
            }],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom' },
                tooltip: { enabled: false },
            },
        },
    });
}

// ---------------------------------------------------------------------------
// Filter handlers (client-side, no CSRF needed — read-only)
// ---------------------------------------------------------------------------

/**
 * Apply client-side filters to the route table.
 * @param {string} filter - The filter to apply (origin, destination, cabin).
 */
function applyRouteFilter(filter) {
    const inputs = document.querySelectorAll('#route-filter');
    inputs.forEach(input => {
        input.dispatchEvent(new Event('change'));
    });
}

// ---------------------------------------------------------------------------
// Helper: show loading state
// ---------------------------------------------------------------------------

/**
 * Show a loading spinner in the given element.
 * @param {HTMLElement} el - The element to show loading in.
 * @param {string} message - Optional message to display.
 */
function showLoading(el, message = 'Loading...') {
    el.innerHTML = `<div class="spinner" style="width: 2rem; height: 2rem; margin: 0 auto;"><div class="spinner-inner"></div></div>${message}`;
    el.style.opacity = '0.7';
}

// ---------------------------------------------------------------------------
// Helper: handle fetch errors UI
// ---------------------------------------------------------------------------

/**
 * Display a user-friendly error message.
 * @param {string} elementId - The DOM element ID to show the error in.
 * @param {string} message - The error message.
 */
function showError(elementId, message) {
    const el = document.getElementById(elementId);
    if (!el) return;
    el.innerHTML = `<div class="alert alert-error" style="color: #dc2626;">${message}</div>`;
}

// Expose initDashboard globally so it can be called on DOMContentLoaded
window.AIRINDEX = { fetchJSON, initDashboard, updateKPIs, renderIndexTrend, renderRouteAnalysis, renderAirlineComparison, showLoading, showError };