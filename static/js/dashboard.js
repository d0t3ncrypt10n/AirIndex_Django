/**
 * AIRINDEX INDIA — Dashboard JavaScript
 * Chart rendering, filter handlers, and fetch wrappers for the dashboard.
 * High-Density Modern Corporate Design System
 */

'use strict';

// ---------------------------------------------------------------------------
// Chart Registry (avoid multiple instantiation)
// ---------------------------------------------------------------------------
const CHART_INSTANCES = {};

// ---------------------------------------------------------------------------
// Chart Color Tokens (from Design System)
// ---------------------------------------------------------------------------
const CHART_COLORS = {
    primary: '#0051d5',
    primaryLight: 'rgba(0, 81, 213, 0.1)',
    primaryContainer: '#142b4a',
    secondary: '#316bf3',
    secondaryFixed: '#dbe1ff',
    tertiary: '#1fa84e',
    tertiaryFixed: '#7ffc97',
    error: '#ba1a1a',
    errorContainer: '#ffdad6',
    warning: '#d97706',
    onSurface: '#0b1c30',
    onSurfaceVariant: '#44474e',
    outline: '#74777e',
    outlineVariant: '#c4c6ce',
    surfaceContainer: '#e5eeff',
    surfaceContainerLow: '#eff4ff',
    surfaceContainerHigh: '#dce9ff',
    surfaceContainerHighest: '#d3e4fe',
};

// ---------------------------------------------------------------------------
// Common Chart Options
// ---------------------------------------------------------------------------
const COMMON_CHART_OPTIONS = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
        mode: 'index',
        intersect: false,
    },
    plugins: {
        legend: {
            position: 'bottom',
            labels: {
                font: {
                    family: 'Inter',
                    size: 10,
                },
                color: CHART_COLORS.onSurfaceVariant,
                usePointStyle: true,
                pointStyle: 'circle',
                padding: 16,
            },
        },
        tooltip: {
            backgroundColor: CHART_COLORS.surfaceContainerLowest,
            titleColor: CHART_COLORS.onSurface,
            bodyColor: CHART_COLORS.onSurfaceVariant,
            borderColor: CHART_COLORS.outlineVariant,
            borderWidth: 1,
            padding: 12,
            cornerRadius: 8,
            displayColors: true,
            titleFont: {
                family: 'Inter',
                size: 12,
                weight: '600',
            },
            bodyFont: {
                family: 'JetBrains Mono',
                size: 11,
            },
        },
    },
    animation: {
        duration: 400,
        easing: 'easeOutQuart',
    },
    scales: {
        x: {
            grid: {
                display: false,
            },
            ticks: {
                font: {
                    family: 'JetBrains Mono',
                    size: 10,
                },
                color: CHART_COLORS.onSurfaceVariant,
                maxRotation: 0,
                autoSkip: true,
                maxTicksLimit: 12,
            },
        },
        y: {
            grid: {
                color: CHART_COLORS.surfaceContainerHigh,
                drawBorder: false,
            },
            ticks: {
                font: {
                    family: 'JetBrains Mono',
                    size: 10,
                },
                color: CHART_COLORS.onSurfaceVariant,
                callback: function(value) {
                    return '₹' + value.toLocaleString();
                },
            },
        },
    },
};

// ---------------------------------------------------------------------------
// Chart Initialization Functions
// ---------------------------------------------------------------------------

/**
 * Initialize index trend line chart
 * @param {CanvasRenderingContext2D|string} ctx - Canvas context or element ID
 * @param {string[]} labels - X-axis labels
 * @param {number[]} data - Y-axis data
 * @param {object} [options={}] - Additional options
 * @returns {Chart} Chart instance
 */
function initIndexTrendChart(ctx, labels, data, options = {}) {
    const canvas = typeof ctx === 'string' ? document.getElementById(ctx) : ctx;
    if (!canvas) return null;
    
    if (CHART_INSTANCES.indexTrend) {
        CHART_INSTANCES.indexTrend.destroy();
    }
    
    CHART_INSTANCES.indexTrend = new Chart(canvas, {
        type: 'line',
        data: {
            labels: labels || [],
            datasets: [{
                label: 'AIRINDEX',
                data: data || [],
                borderColor: CHART_COLORS.primary,
                backgroundColor: CHART_COLORS.primaryLight,
                borderWidth: 3,
                tension: 0.2,
                fill: true,
                pointRadius: 0,
                pointHoverRadius: 6,
                pointHoverBackgroundColor: CHART_COLORS.primary,
                pointHoverBorderColor: '#ffffff',
                pointHoverBorderWidth: 2,
            }],
        },
        options: {
            ...COMMON_CHART_OPTIONS,
            plugins: {
                ...COMMON_CHART_OPTIONS.plugins,
                legend: { display: false },
            },
            scales: {
                ...COMMON_CHART_OPTIONS.scales,
                y: {
                    ...COMMON_CHART_OPTIONS.scales.y,
                    beginAtZero: false,
                    ticks: {
                        ...COMMON_CHART_OPTIONS.scales.y.ticks,
                        callback: function(value) {
                            return value.toFixed(2);
                        },
                    },
                },
            },
            ...options,
        },
    });
    
    return CHART_INSTANCES.indexTrend;
}

/**
 * Initialize route analysis bar chart
 * @param {CanvasRenderingContext2D|string} ctx - Canvas context or element ID
 * @param {string[]} labels - X-axis labels
 * @param {number[]} data - Y-axis data
 * @param {object} [options={}] - Additional options
 * @returns {Chart} Chart instance
 */
function initRouteAnalysisChart(ctx, labels, data, options = {}) {
    const canvas = typeof ctx === 'string' ? document.getElementById(ctx) : ctx;
    if (!canvas) return null;
    
    if (CHART_INSTANCES.routeAnalysis) {
        CHART_INSTANCES.routeAnalysis.destroy();
    }
    
    CHART_INSTANCES.routeAnalysis = new Chart(canvas, {
        type: 'bar',
        data: {
            labels: labels || [],
            datasets: [{
                label: 'Avg Fare (₹)',
                data: data || [],
                backgroundColor: CHART_COLORS.primaryLight,
                borderColor: CHART_COLORS.primary,
                borderWidth: 1.5,
                borderRadius: 4,
                borderSkipped: false,
            }],
        },
        options: {
            ...COMMON_CHART_OPTIONS,
            plugins: {
                ...COMMON_CHART_OPTIONS.plugins,
                legend: { display: false },
            },
            scales: {
                ...COMMON_CHART_OPTIONS.scales,
                y: {
                    ...COMMON_CHART_OPTIONS.scales.y,
                    beginAtZero: true,
                },
            },
            ...options,
        },
    });
    
    return CHART_INSTANCES.routeAnalysis;
}

/**
 * Initialize airline comparison doughnut chart
 * @param {CanvasRenderingContext2D|string} ctx - Canvas context or element ID
 * @param {string[]} labels - Labels
 * @param {number[]} data - Data values
 * @param {object} [options={}] - Additional options
 * @returns {Chart} Chart instance
 */
function initAirlineComparisonChart(ctx, labels, data, options = {}) {
    const canvas = typeof ctx === 'string' ? document.getElementById(ctx) : ctx;
    if (!canvas) return null;
    
    if (CHART_INSTANCES.airlineComparison) {
        CHART_INSTANCES.airlineComparison.destroy();
    }
    
    CHART_INSTANCES.airlineComparison = new Chart(canvas, {
        type: 'doughnut',
        data: {
            labels: labels || [],
            datasets: [{
                label: 'Average Fare',
                data: data || [],
                backgroundColor: [
                    CHART_COLORS.primary,
                    CHART_COLORS.secondary,
                    CHART_COLORS.onSurfaceVariant,
                    CHART_COLORS.outline,
                    CHART_COLORS.outlineVariant,
                    CHART_COLORS.tertiary,
                    CHART_COLORS.warning,
                    CHART_COLORS.error,
                ],
                borderWidth: 0,
                borderRadius: 4,
                spacing: 2,
            }],
        },
        options: {
            ...COMMON_CHART_OPTIONS,
            cutout: '60%',
            plugins: {
                ...COMMON_CHART_OPTIONS.plugins,
                legend: {
                    position: 'bottom',
                    labels: {
                        ...COMMON_CHART_OPTIONS.plugins.legend.labels,
                        font: {
                            family: 'Inter',
                            size: 11,
                        },
                    },
                },
                tooltip: {
                    ...COMMON_CHART_OPTIONS.plugins.tooltip,
                    callbacks: {
                        label: function(context) {
                            const value = context.raw;
                            return `${context.label}: ₹${value.toLocaleString()}`;
                        },
                    },
                },
            },
            ...options,
        },
    });
    
    return CHART_INSTANCES.airlineComparison;
}

/**
 * Initialize dual-axis chart (index + ATF + CPI)
 * @param {CanvasRenderingContext2D|string} ctx - Canvas context or element ID
 * @param {object} data - Chart data with multiple series
 * @param {object} [options={}] - Additional options
 * @returns {Chart} Chart instance
 */
function initDualAxisChart(ctx, data, options = {}) {
    const canvas = typeof ctx === 'string' ? document.getElementById(ctx) : ctx;
    if (!canvas) return null;
    
    if (CHART_INSTANCES.dualAxis) {
        CHART_INSTANCES.dualAxis.destroy();
    }
    
    CHART_INSTANCES.dualAxis = new Chart(canvas, {
        type: 'line',
        data: data,
        options: {
            ...COMMON_CHART_OPTIONS,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            plugins: {
                ...COMMON_CHART_OPTIONS.plugins,
                tooltip: {
                    ...COMMON_CHART_OPTIONS.plugins.tooltip,
                    callbacks: {
                        label: function(context) {
                            const datasetLabel = context.dataset.label || '';
                            const value = context.raw;
                            if (datasetLabel.includes('ATF')) {
                                return `${datasetLabel}: ₹${value.toLocaleString()}/kL`;
                            }
                            if (datasetLabel.includes('CPI')) {
                                return `${datasetLabel}: ${value.toFixed(2)}`;
                            }
                            return `${datasetLabel}: ${value.toFixed(2)}`;
                        },
                    },
                },
            },
            scales: {
                x: {
                    ...COMMON_CHART_OPTIONS.scales.x,
                },
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    ...COMMON_CHART_OPTIONS.scales.y,
                    title: {
                        display: true,
                        text: 'Index Value',
                        font: { family: 'Inter', size: 11, weight: '600' },
                        color: CHART_COLORS.onSurfaceVariant,
                    },
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    grid: { drawOnChartArea: false },
                    ...COMMON_CHART_OPTIONS.scales.y,
                    title: {
                        display: true,
                        text: 'ATF ₹/kL',
                        font: { family: 'Inter', size: 11, weight: '600' },
                        color: CHART_COLORS.onSurfaceVariant,
                    },
                },
            },
            ...options,
        },
    });
    
    return CHART_INSTANCES.dualAxis;
}

// ---------------------------------------------------------------------------
// Dashboard Initialization
// ---------------------------------------------------------------------------

/**
 * Initialize the dashboard: load KPIs and chart data on page load.
 */
async function initDashboard() {
    try {
        // Load KPIs
        const kpiResponse = await fetchJSON('/dashboard/');
        if (kpiResponse.kpis) {
            updateKPIs(kpiResponse.kpis);
        }
    } catch (e) {
        console.error('Failed to load KPIs:', e);
    }

    // Initialize charts if elements exist
    initChartsFromDataAttributes();
}

/**
 * Initialize charts from data attributes on canvas elements
 */
function initChartsFromDataAttributes() {
    // Index trend chart
    const trendCanvas = document.getElementById('indexTrendChart');
    if (trendCanvas && trendCanvas.dataset.labels) {
        const labels = JSON.parse(trendCanvas.dataset.labels);
        const data = JSON.parse(trendCanvas.dataset.values || '[]');
        initIndexTrendChart(trendCanvas, labels, data);
    }

    // Route analysis chart
    const routeCanvas = document.getElementById('routeAnalysisChart');
    if (routeCanvas && routeCanvas.dataset.labels) {
        const labels = JSON.parse(routeCanvas.dataset.labels);
        const data = JSON.parse(routeCanvas.dataset.values || '[]');
        initRouteAnalysisChart(routeCanvas, labels, data);
    }

    // Airline comparison chart
    const airlineCanvas = document.getElementById('airlineComparisonChart');
    if (airlineCanvas && airlineCanvas.dataset.labels) {
        const labels = JSON.parse(airlineCanvas.dataset.labels);
        const data = JSON.parse(airlineCanvas.dataset.values || '[]');
        initAirlineComparisonChart(airlineCanvas, labels, data);
    }

    // Dual axis chart
    const dualCanvas = document.getElementById('dualAxisChart');
    if (dualCanvas && dualCanvas.dataset.chartData) {
        const chartData = JSON.parse(dualCanvas.dataset.chartData);
        initDualAxisChart(dualCanvas, chartData);
    }
}

// ---------------------------------------------------------------------------
// KPI Updates
// ---------------------------------------------------------------------------

/**
 * Update the KPI cards with new data.
 * @param {object} kpis - KPIs object from the dashboard view.
 */
function updateKPIs(kpis) {
    // Current Index
    const currentIndexEl = document.querySelector('[data-kpi="current-index"] .metric-card__value');
    if (currentIndexEl && kpis.current_index !== undefined) {
        currentIndexEl.textContent = kpis.current_index;
    }

    // MoM Inflation Delta
    const momDeltaEl = document.querySelector('[data-kpi="mom-inflation"] .metric-card__value');
    if (momDeltaEl && kpis.mom_inflation !== undefined) {
        momDeltaEl.textContent = kpis.mom_inflation + '%';
    }

    // Sample Observations
    const observationsEl = document.querySelector('[data-kpi="observations"] .metric-card__value');
    if (observationsEl && kpis.total_observations !== undefined) {
        observationsEl.textContent = kpis.total_observations.toLocaleString();
    }

    // Traffic Coverage
    const coverageEl = document.querySelector('[data-kpi="traffic-coverage"] .metric-card__value');
    if (coverageEl && kpis.traffic_coverage !== undefined) {
        coverageEl.textContent = kpis.traffic_coverage + '%';
    }

    // Last Collection
    const lastCollectionEl = document.querySelector('[data-kpi="last-collection"] .metric-card__value');
    if (lastCollectionEl && kpis.last_collection !== undefined) {
        lastCollectionEl.textContent = kpis.last_collection;
    }
}

// ---------------------------------------------------------------------------
// Filter Handlers (Client-side, read-only)
// ---------------------------------------------------------------------------

/**
 * Apply client-side filters to tables with data attributes
 * @param {string} tableId - Table ID
 * @param {string} formId - Filter form ID
 */
function initTableFilters(tableId, formId) {
    const table = document.getElementById(tableId);
    const form = document.getElementById(formId);
    if (!table || !form) return;

    const inputs = form.querySelectorAll('input, select');
    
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
        
        // Update count display
        const countEl = document.getElementById(`${tableId}-count`);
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
// Segmented Control Handler
// ---------------------------------------------------------------------------

/**
 * Initialize segmented controls
 * @param {string} containerSelector - Selector for segmented control container
 */
function initSegmentedControls(containerSelector = '.segmented-control') {
    document.querySelectorAll(containerSelector).forEach(container => {
        const items = container.querySelectorAll('.segmented-control__item');
        
        items.forEach(item => {
            item.addEventListener('click', () => {
                // Update active state
                items.forEach(i => i.classList.remove('segmented-control__item--active'));
                item.classList.add('segmented-control__item--active');
                
                // Trigger custom event
                container.dispatchEvent(new CustomEvent('segment-change', {
                    detail: { value: item.textContent.trim(), element: item }
                }));
            });
        });
    });
}

// ---------------------------------------------------------------------------
// Export for global access
// ---------------------------------------------------------------------------
window.CHART = {
    initIndexTrendChart,
    initRouteAnalysisChart,
    initAirlineComparisonChart,
    initDualAxisChart,
    CHART_INSTANCES,
    CHART_COLORS,
};

window.AIRINDEX = window.AIRINDEX || {};
window.AIRINDEX.initDashboard = initDashboard;
window.AIRINDEX.updateKPIs = updateKPIs;
window.AIRINDEX.initTableFilters = initTableFilters;
window.AIRINDEX.initSegmentedControls = initSegmentedControls;