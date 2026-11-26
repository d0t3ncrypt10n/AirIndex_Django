/**
 * AIRINDEX INDIA — Chart.js configurations
 * Pre-configured chart types for the dashboard.
 * Course: INT253 — Web Development in Python Using Django
 */

// ---------------------------------------------------------------------------
// Common chart options shared across all dashboard charts
// ---------------------------------------------------------------------------

const CHART_OPTIONS = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            position: 'bottom',
            labels: {
                font: {
                    size: 10,
                },
            },
        },
        tooltip: {
            mode: 'index',
            intersect: false,
            backgroundColor: '#fff',
            titleColor: '#000',
            bodyColor: '#000',
        },
    },
    animation: {
        duration: 400,
    },
};

// ---------------------------------------------------------------------------
// Chart.js instance registry — avoid multiple instantiation
// ---------------------------------------------------------------------------

const CHART_INSTANCES = {};

// ---------------------------------------------------------------------------
// Line chart for index trends
// ---------------------------------------------------------------------------

function initIndexTrendChart(ctx, labels, data, options = {}) {
    if (CHART_INSTANCES.indexTrend) {
        CHART_INSTANCES.indexTrend.destroy();
    }
    CHART_INSTANCES.indexTrend = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'AIRINDEX',
                data: data,
                borderColor: '#2563eb',
                backgroundColor: 'rgba(37, 99, 235, 0.1)',
                tension: 0.2,
                fill: true,
            }],
        },
        options: {
            ...CHART_OPTIONS,
            scales: {
                y: {
                    beginAtZero: false,
                    ticks: {
                        callback: (value) => '₹' + value,
                    },
                },
            },
            ...options,
        },
    });
    return CHART_INSTANCES.indexTrend;
}

// ---------------------------------------------------------------------------
// Bar chart for route analysis
// ---------------------------------------------------------------------------

function initRouteAnalysisChart(ctx, labels, data, options = {}) {
    if (CHART_INSTANCES.routeAnalysis) {
        CHART_INSTANCES.routeAnalysis.destroy();
    }
    CHART_INSTANCES.routeAnalysis = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Avg Fare (₹)',
                data: data,
                backgroundColor: 'rgba(37, 99, 235, 0.5)',
                borderColor: '#2563eb',
            }],
        },
        options: {
            ...CHART_OPTIONS,
            scales: {
                y: {
                    beginAtZero: true,
                },
            },
            ...options,
        },
    });
    return CHART_INSTANCES.routeAnalysis;
}

// ---------------------------------------------------------------------------
// Doughnut chart for airline comparison
// ---------------------------------------------------------------------------

function initAirlineComparisonChart(ctx, labels, data, options = {}) {
    if (CHART_INSTANCES.airlineComparison) {
        CHART_INSTANCES.airlineComparison.destroy();
    }
    CHART_INSTANCES.airlineComparison = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                label: 'Average Fare',
                data: data,
                backgroundColor: [
                    '#2563eb', '#1d4ed8', '#64748b', '#a0a4a8', '#cbd5e1',
                ],
            }],
        },
        options: {
            ...CHART_OPTIONS,
            plugins: {
                ...CHART_OPTIONS.plugins,
                legend: { position: 'bottom' },
            },
            ...options,
        },
    });
    return CHART_INSTANCES.airlineComparison;
}

// ---------------------------------------------------------------------------
// Export for use in dashboard.js
// ---------------------------------------------------------------------------

if (typeof window !== 'undefined') {
    window.CHART = {
        initIndexTrendChart,
        initRouteAnalysisChart,
        initAirlineComparisonChart,
    };
}