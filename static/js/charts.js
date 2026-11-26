/**
 * AIRINDEX INDIA — Chart.js Configurations
 * Pre-configured chart types using design system color tokens.
 * High-Density Modern Corporate Design System
 */

// This file is now superseded by dashboard.js
// Keeping for backward compatibility - exports the same API

// Re-export from dashboard.js for compatibility
if (typeof window !== 'undefined' && window.CHART) {
    // Already loaded via dashboard.js
} else {
    console.warn('charts.js: Load dashboard.js instead. This file is deprecated.');
}

// Export empty object to prevent errors
if (typeof window !== 'undefined') {
    window.CHART = window.CHART || {
        initIndexTrendChart: () => console.warn('Load dashboard.js'),
        initRouteAnalysisChart: () => console.warn('Load dashboard.js'),
        initAirlineComparisonChart: () => console.warn('Load dashboard.js'),
    };
}