// Hotel Management System - Dashboard JavaScript
// Version: 2.0

// Wait for DOM and dependencies to load
document.addEventListener('DOMContentLoaded', function() {
    // Wait for Chart.js to be available
    if (typeof Chart === 'undefined') {
        console.error('Chart.js not loaded. Please check your CDN links.');
        return;
    }
    
    initializeDashboardCharts();
    loadRecentActivities();
    setupAutoRefresh();
    
    // Optional: Add resize handler for responsive charts
    window.addEventListener('resize', function() {
        resizeAllCharts();
    });
});

// Store chart instances for later updates
window.chartInstances = {};

// Initialize Dashboard Charts
function initializeDashboardCharts() {
    // Revenue Chart (Monthly trend)
    const revenueCtx = document.getElementById('revenueChart');
    if (revenueCtx) {
        let revenueData = [];
        try {
            revenueData = JSON.parse(revenueCtx.dataset.revenue || '[]');
        } catch (e) {
            console.error('Error parsing revenue data:', e);
            revenueData = [];
        }
        
        window.chartInstances.revenueChart = new Chart(revenueCtx, {
            type: 'line',
            data: {
                labels: revenueData.map(d => d.month || d.label || ''),
                datasets: [{
                    label: 'Revenue ($)',
                    data: revenueData.map(d => d.revenue || d.value || 0),
                    borderColor: getComputedStyle(document.documentElement).getPropertyValue('--gold').trim() || '#c9a84c',
                    backgroundColor: 'rgba(201, 168, 76, 0.1)',
                    borderWidth: 2,
                    tension: 0.4,
                    fill: true,
                    pointBackgroundColor: '#c9a84c',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    pointRadius: 4,
                    pointHoverRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { 
                        position: 'top',
                        labels: { color: getComputedStyle(document.documentElement).getPropertyValue('--text-secondary').trim() || '#a09070' }
                    },
                    tooltip: { 
                        callbacks: { 
                            label: (ctx) => `Revenue: $${ctx.raw.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` 
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: { color: 'rgba(255,255,255,0.05)' },
                        ticks: { 
                            callback: (value) => '$' + value.toLocaleString(),
                            color: getComputedStyle(document.documentElement).getPropertyValue('--text-muted').trim() || '#5a5040'
                        }
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: getComputedStyle(document.documentElement).getPropertyValue('--text-muted').trim() || '#5a5040' }
                    }
                }
            }
        });
    }
    
    // Booking Chart (Bar chart)
    const bookingCtx = document.getElementById('bookingChart');
    if (bookingCtx) {
        let bookingData = [];
        try {
            bookingData = JSON.parse(bookingCtx.dataset.bookings || '[]');
        } catch (e) {
            console.error('Error parsing booking data:', e);
            bookingData = [];
        }
        
        window.chartInstances.bookingChart = new Chart(bookingCtx, {
            type: 'bar',
            data: {
                labels: bookingData.map(d => d.month || d.label || ''),
                datasets: [{
                    label: 'Number of Bookings',
                    data: bookingData.map(d => d.bookings || d.value || 0),
                    backgroundColor: getComputedStyle(document.documentElement).getPropertyValue('--gold').trim() || '#c9a84c',
                    borderRadius: 6,
                    barPercentage: 0.7,
                    categoryPercentage: 0.8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { 
                        position: 'top',
                        labels: { color: getComputedStyle(document.documentElement).getPropertyValue('--text-secondary').trim() || '#a09070' }
                    },
                    tooltip: { 
                        callbacks: { 
                            label: (ctx) => `Bookings: ${ctx.raw} bookings` 
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: { color: 'rgba(255,255,255,0.05)' },
                        ticks: { 
                            stepSize: 1,
                            color: getComputedStyle(document.documentElement).getPropertyValue('--text-muted').trim() || '#5a5040'
                        }
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: getComputedStyle(document.documentElement).getPropertyValue('--text-muted').trim() || '#5a5040' }
                    }
                }
            }
        });
    }
}

// Initialize Revenue Chart (Detailed - with 12 months data)
function initializeRevenueChart(revenueData = null) {
    const revenueCtx = document.getElementById('revenueDetailedChart');
    if (!revenueCtx) return;
    
    // Use provided data or default sample data
    const defaultData = [12500, 15000, 18000, 22000, 25000, 28000, 32000, 35000, 38000, 42000, 45000, 50000];
    const data = revenueData || defaultData;
    
    const ctx = revenueCtx.getContext('2d');
    const gradient = ctx.createLinearGradient(0, 0, 0, 400);
    gradient.addColorStop(0, 'rgba(201, 168, 76, 0.4)');
    gradient.addColorStop(1, 'rgba(201, 168, 76, 0.02)');
    
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    
    window.chartInstances.revenueDetailedChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: months,
            datasets: [{
                label: 'Monthly Revenue',
                data: data,
                borderColor: '#c9a84c',
                backgroundColor: gradient,
                borderWidth: 2,
                tension: 0.4,
                fill: true,
                pointBackgroundColor: '#c9a84c',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 5,
                pointHoverRadius: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            plugins: {
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Revenue: $${context.raw.toLocaleString()}`;
                        }
                    }
                },
                legend: { 
                    position: 'top',
                    labels: { color: '#a09070' }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: { 
                        callback: (value) => '$' + value.toLocaleString(),
                        color: '#5a5040'
                    }
                },
                x: {
                    grid: { display: false },
                    ticks: { color: '#5a5040' }
                }
            }
        }
    });
}

// Initialize Booking Chart (Detailed - with confirmed vs cancelled)
function initializeBookingChart(bookingData = null) {
    const bookingCtx = document.getElementById('bookingDetailedChart');
    if (!bookingCtx) return;
    
    const defaultConfirmed = [45, 52, 58, 65, 72, 85, 95, 102, 110, 118, 125, 130];
    const defaultCancelled = [5, 7, 6, 8, 9, 11, 12, 10, 13, 14, 15, 16];
    
    const confirmed = bookingData?.confirmed || defaultConfirmed;
    const cancelled = bookingData?.cancelled || defaultCancelled;
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    
    window.chartInstances.bookingDetailedChart = new Chart(bookingCtx, {
        type: 'bar',
        data: {
            labels: months,
            datasets: [
                {
                    label: 'Confirmed',
                    data: confirmed,
                    backgroundColor: '#4caf7d',
                    borderRadius: 6,
                    barPercentage: 0.6,
                    categoryPercentage: 0.7
                },
                {
                    label: 'Cancelled',
                    data: cancelled,
                    backgroundColor: '#e05252',
                    borderRadius: 6,
                    barPercentage: 0.6,
                    categoryPercentage: 0.7
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            plugins: {
                tooltip: { 
                    mode: 'index', 
                    intersect: false,
                    callbacks: {
                        label: (ctx) => `${ctx.dataset.label}: ${ctx.raw} bookings`
                    }
                },
                legend: { 
                    position: 'top',
                    labels: { color: '#a09070' }
                }
            },
            scales: {
                y: { 
                    beginAtZero: true, 
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: { 
                        stepSize: 20,
                        color: '#5a5040'
                    }
                },
                x: {
                    grid: { display: false },
                    ticks: { color: '#5a5040' }
                }
            }
        }
    });
}

// Initialize Occupancy Chart (Doughnut)
function initializeOccupancyChart(occupancyData = null) {
    const occupancyCtx = document.getElementById('occupancyChart');
    if (!occupancyCtx) return;
    
    const defaultData = [35, 42, 8, 15];
    const data = occupancyData || defaultData;
    const total = data.reduce((a, b) => a + b, 0);
    
    window.chartInstances.occupancyChart = new Chart(occupancyCtx, {
        type: 'doughnut',
        data: {
            labels: ['Available', 'Occupied', 'Maintenance', 'Booked'],
            datasets: [{
                data: data,
                backgroundColor: ['#4caf7d', '#e05252', '#e8a23a', '#c9a84c'],
                borderWidth: 0,
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '65%',
            plugins: {
                legend: { 
                    position: 'bottom',
                    labels: { 
                        color: '#a09070',
                        usePointStyle: true,
                        pointStyle: 'circle'
                    }
                },
                tooltip: { 
                    callbacks: { 
                        label: (ctx) => {
                            const percentage = ((ctx.raw / total) * 100).toFixed(1);
                            return `${ctx.label}: ${ctx.raw} rooms (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

// Load Recent Activities (fetch from API or use sample)
async function loadRecentActivities() {
    const activityList = document.getElementById('recent-activities');
    if (!activityList) return;
    
    // Clear loading state
    activityList.innerHTML = '<div class="text-center py-3"><div class="spinner-border text-gold" style="width: 1.5rem; height: 1.5rem;"></div></div>';
    
    try {
        // Try to fetch from API first
        const response = await fetch('/dashboard/api/recent-activities/');
        let activities = [];
        
        if (response.ok) {
            activities = await response.json();
        } else {
            // Fallback to sample data
            activities = getSampleActivities();
        }
        
        renderActivities(activityList, activities);
    } catch (error) {
        console.error('Error loading activities:', error);
        // Use sample data on error
        renderActivities(activityList, getSampleActivities());
    }
}

// Get sample activities for demo
function getSampleActivities() {
    return [
        { action: 'New booking created', reference: '#BK20241234', user: 'John Doe', time: '5 minutes ago', type: 'booking' },
        { action: 'Payment received', reference: '$450.00', user: 'Jane Smith', time: '1 hour ago', type: 'payment' },
        { action: 'Guest checked in', reference: 'Room 204', user: 'Sarah Wilson', time: '2 hours ago', type: 'checkin' },
        { action: 'New customer registered', reference: 'Premium Member', user: 'Mike Johnson', time: '3 hours ago', type: 'customer' },
        { action: 'Maintenance completed', reference: 'Room 105', user: 'Tech Team', time: '5 hours ago', type: 'maintenance' },
        { action: 'Booking cancelled', reference: '#BK20241228', user: 'Robert Brown', time: '6 hours ago', type: 'cancellation' },
        { action: 'Invoice generated', reference: 'INV-2024-001', user: 'System', time: '8 hours ago', type: 'invoice' }
    ];
}

// Render activities to DOM
function renderActivities(container, activities) {
    container.innerHTML = '';
    
    if (!activities || activities.length === 0) {
        container.innerHTML = '<div class="text-center py-4 text-muted">No recent activities</div>';
        return;
    }
    
    activities.forEach(activity => {
        const icon = getActivityIcon(activity.type);
        const item = document.createElement('div');
        item.className = 'activity-item d-flex align-items-start gap-3 p-3 border-bottom border-secondary';
        item.style.transition = 'background 0.2s';
        item.onmouseenter = () => item.style.background = 'rgba(201, 168, 76, 0.05)';
        item.onmouseleave = () => item.style.background = 'transparent';
        
        item.innerHTML = `
            <div class="activity-icon flex-shrink-0">${icon}</div>
            <div class="activity-content flex-grow-1">
                <div class="activity-action fw-medium">${escapeHtml(activity.action)}</div>
                ${activity.reference ? `<div class="activity-reference small text-gold">${escapeHtml(activity.reference)}</div>` : ''}
                <div class="activity-user text-muted small mt-1">by ${escapeHtml(activity.user)}</div>
            </div>
            <div class="activity-time text-muted small flex-shrink-0">${escapeHtml(activity.time)}</div>
        `;
        container.appendChild(item);
    });
}

// Escape HTML to prevent XSS
function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/[&<>]/g, function(m) {
        if (m === '&') return '&amp;';
        if (m === '<') return '&lt;';
        if (m === '>') return '&gt;';
        return m;
    });
}

// Get Activity Icon based on type
function getActivityIcon(type) {
    const icons = {
        booking: '<i class="fas fa-calendar-check text-primary" style="font-size: 1.1rem;"></i>',
        payment: '<i class="fas fa-credit-card text-success" style="font-size: 1.1rem;"></i>',
        checkin: '<i class="fas fa-sign-in-alt text-info" style="font-size: 1.1rem;"></i>',
        customer: '<i class="fas fa-user-plus text-warning" style="font-size: 1.1rem;"></i>',
        maintenance: '<i class="fas fa-tools text-danger" style="font-size: 1.1rem;"></i>',
        cancellation: '<i class="fas fa-times-circle text-danger" style="font-size: 1.1rem;"></i>',
        invoice: '<i class="fas fa-file-invoice text-info" style="font-size: 1.1rem;"></i>'
    };
    return icons[type] || '<i class="fas fa-bell text-secondary" style="font-size: 1.1rem;"></i>';
}

// Setup Auto Refresh (30 seconds interval)
function setupAutoRefresh() {
    const refreshInterval = 30000; // 30 seconds
    
    setInterval(() => {
        // Only refresh if page is visible and not on critical action
        if (!document.hidden && !window.isProcessingAction) {
            refreshDashboardStats();
        }
    }, refreshInterval);
}

// Refresh Dashboard Stats via AJAX
async function refreshDashboardStats() {
    try {
        const response = await fetch('/dashboard/api/stats/');
        if (!response.ok) throw new Error('Network response was not ok');
        
        const data = await response.json();
        updateStatsDisplay(data);
        updateChartsWithData(data);
        
        // Show subtle notification (optional)
        showRefreshNotification();
    } catch (error) {
        console.error('Error refreshing stats:', error);
    }
}

// Show subtle notification on refresh
let refreshNotificationTimeout;
function showRefreshNotification() {
    const notification = document.getElementById('refresh-notification');
    if (notification) {
        notification.style.display = 'block';
        clearTimeout(refreshNotificationTimeout);
        refreshNotificationTimeout = setTimeout(() => {
            notification.style.display = 'none';
        }, 2000);
    }
}

// Update Stats Display with animation
function updateStatsDisplay(data) {
    const statsMapping = {
        'total-rooms': data.total_rooms,
        'available-rooms': data.available_rooms,
        'occupied-rooms': data.occupied_rooms,
        'total-customers': data.total_customers,
        'total-bookings': data.total_bookings,
        'monthly-revenue': formatCurrency(data.monthly_revenue),
        'total-revenue': formatCurrency(data.total_revenue)
    };
    
    for (const [id, newValue] of Object.entries(statsMapping)) {
        const element = document.getElementById(id);
        if (element && element.textContent !== String(newValue)) {
            // Add animation class
            element.classList.add('stat-updated');
            element.textContent = newValue;
            
            // Remove animation class after animation ends
            setTimeout(() => {
                element.classList.remove('stat-updated');
            }, 500);
        }
    }
}

// Update Charts with new data
function updateChartsWithData(data) {
    // Update revenue chart
    if (window.chartInstances.revenueChart && data.revenue_data) {
        window.chartInstances.revenueChart.data.datasets[0].data = data.revenue_data.map(d => d.revenue || d);
        window.chartInstances.revenueChart.update('none');
    }
    
    // Update booking chart
    if (window.chartInstances.bookingChart && data.booking_data) {
        window.chartInstances.bookingChart.data.datasets[0].data = data.booking_data.map(d => d.bookings || d);
        window.chartInstances.bookingChart.update('none');
    }
    
    // Update detailed charts if they exist
    if (window.chartInstances.revenueDetailedChart && data.detailed_revenue) {
        window.chartInstances.revenueDetailedChart.data.datasets[0].data = data.detailed_revenue;
        window.chartInstances.revenueDetailedChart.update('none');
    }
    
    if (window.chartInstances.bookingDetailedChart && data.detailed_bookings) {
        window.chartInstances.bookingDetailedChart.data.datasets[0].data = data.detailed_bookings.confirmed;
        window.chartInstances.bookingDetailedChart.data.datasets[1].data = data.detailed_bookings.cancelled;
        window.chartInstances.bookingDetailedChart.update('none');
    }
    
    if (window.chartInstances.occupancyChart && data.occupancy) {
        window.chartInstances.occupancyChart.data.datasets[0].data = data.occupancy;
        window.chartInstances.occupancyChart.update('none');
    }
}

// Resize all charts (for responsive design)
function resizeAllCharts() {
    Object.values(window.chartInstances).forEach(chart => {
        if (chart && typeof chart.resize === 'function') {
            chart.resize();
        }
    });
}

// Format Currency Helper
function formatCurrency(amount) {
    if (amount === undefined || amount === null) return '$0.00';
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    }).format(amount);
}

// Export Dashboard Data to JSON
function exportDashboardData() {
    const data = {
        exported_at: new Date().toISOString(),
        stats: getDashboardStats(),
        charts: getChartData(),
        activities: getCurrentActivities()
    };
    
    const dataStr = JSON.stringify(data, null, 2);
    const blob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `dashboard_export_${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    // Show success notification
    if (typeof showNotification === 'function') {
        showNotification('Export Complete', 'Dashboard data exported successfully', 'success');
    }
}

// Get Dashboard Stats from DOM
function getDashboardStats() {
    const stats = {};
    const statSelectors = [
        'total-rooms', 'available-rooms', 'occupied-rooms', 
        'total-customers', 'total-bookings', 'monthly-revenue', 'total-revenue'
    ];
    
    statSelectors.forEach(id => {
        const element = document.getElementById(id);
        if (element) {
            stats[id] = element.textContent;
        }
    });
    return stats;
}

// Get Chart Data from chart instances
function getChartData() {
    const charts = {};
    if (window.chartInstances.revenueChart) {
        charts.revenue = window.chartInstances.revenueChart.data;
    }
    if (window.chartInstances.bookingChart) {
        charts.booking = window.chartInstances.bookingChart.data;
    }
    if (window.chartInstances.occupancyChart) {
        charts.occupancy = window.chartInstances.occupancyChart.data;
    }
    return charts;
}

// Get Current Activities from DOM
function getCurrentActivities() {
    const activities = [];
    document.querySelectorAll('.activity-item').forEach(el => {
        activities.push({
            action: el.querySelector('.activity-action')?.textContent || '',
            user: el.querySelector('.activity-user')?.textContent.replace('by ', '') || '',
            time: el.querySelector('.activity-time')?.textContent || ''
        });
    });
    return activities;
}

// Print Dashboard
function printDashboard() {
    const printContent = document.querySelector('.dashboard-content');
    if (!printContent) return;
    
    const originalTitle = document.title;
    document.title = 'Hotel Dashboard Print';
    
    const printWindow = window.open('', '_blank');
    printWindow.document.write(`
        <!DOCTYPE html>
        <html>
        <head>
            <title>Hotel Dashboard Report</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
            <style>
                body { padding: 20px; font-family: Arial, sans-serif; }
                .no-print { display: none; }
                .chart-container { height: 300px; margin-bottom: 20px; }
                @media print {
                    .no-print { display: none; }
                    body { padding: 0; }
                }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Hotel Dashboard Report</h1>
                <p>Generated: ${new Date().toLocaleString()}</p>
                ${printContent.outerHTML}
            </div>
            <script>
                window.onload = () => { window.print(); window.close(); };
            <\/script>
        </body>
        </html>
    `);
    printWindow.document.close();
    
    document.title = originalTitle;
}

// Export all functions to global scope for use in HTML
window.initializeRevenueChart = initializeRevenueChart;
window.initializeBookingChart = initializeBookingChart;
window.initializeOccupancyChart = initializeOccupancyChart;
window.exportDashboardData = exportDashboardData;
window.printDashboard = printDashboard;
window.refreshDashboardStats = refreshDashboardStats;
window.formatCurrency = formatCurrency;