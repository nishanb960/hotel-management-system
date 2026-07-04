// Hotel Management System - Dark Mode

// Dark Mode Configuration
const DarkMode = {
    enabled: false,
    
    // Dark mode colors
    colors: {
        background: '#1a1a1a',
        surface: '#2d2d2d',
        text: '#ffffff',
        textSecondary: '#a0a0a0',
        border: '#404040',
        card: '#2d2d2d',
        input: '#3d3d3d'
    },
    
    // Light mode colors
    lightColors: {
        background: '#f4f6f9',
        surface: '#ffffff',
        text: '#212529',
        textSecondary: '#6c757d',
        border: '#dee2e6',
        card: '#ffffff',
        input: '#ffffff'
    },
    
    init() {
        // Check for saved preference
        const savedMode = localStorage.getItem('darkMode');
        if (savedMode === 'enabled') {
            this.enable();
        } else if (savedMode === 'disabled') {
            this.disable();
        } else {
            // Check system preference
            if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
                this.enable();
            }
        }
        
        // Listen for system preference changes
        window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
            if (!localStorage.getItem('darkMode')) {
                if (e.matches) {
                    this.enable();
                } else {
                    this.disable();
                }
            }
        });
        
        // Add toggle button listener
        const toggleBtn = document.getElementById('darkModeToggle');
        if (toggleBtn) {
            toggleBtn.addEventListener('click', () => this.toggle());
        }
    },
    
    enable() {
        document.body.classList.add('dark-mode');
        localStorage.setItem('darkMode', 'enabled');
        this.enabled = true;
        this.updateUI();
        this.updateCharts();
        
        // Update toggle button icon
        const toggleBtn = document.getElementById('darkModeToggle');
        if (toggleBtn) {
            toggleBtn.innerHTML = '<i class="fas fa-sun"></i>';
        }
        
        // Dispatch event
        document.dispatchEvent(new CustomEvent('darkModeEnabled'));
    },
    
    disable() {
        document.body.classList.remove('dark-mode');
        localStorage.setItem('darkMode', 'disabled');
        this.enabled = false;
        this.updateUI();
        this.updateCharts();
        
        // Update toggle button icon
        const toggleBtn = document.getElementById('darkModeToggle');
        if (toggleBtn) {
            toggleBtn.innerHTML = '<i class="fas fa-moon"></i>';
        }
        
        // Dispatch event
        document.dispatchEvent(new CustomEvent('darkModeDisabled'));
    },
    
    toggle() {
        if (this.enabled) {
            this.disable();
        } else {
            this.enable();
        }
    },
    
    updateUI() {
        // Update charts if they exist
        this.updateCharts();
        
        // Update any dynamic elements
        const elements = document.querySelectorAll('[data-theme]');
        elements.forEach(el => {
            const themeProp = el.getAttribute('data-theme');
            if (this.enabled && this.colors[themeProp]) {
                el.style.cssText = `color: ${this.colors[themeProp]}`;
            } else if (!this.enabled && this.lightColors[themeProp]) {
                el.style.cssText = `color: ${this.lightColors[themeProp]}`;
            }
        });
    },
    
    updateCharts() {
        // Update all Chart.js charts
        Object.keys(window).forEach(key => {
            if (key.includes('Chart') && window[key] instanceof Chart) {
                const chart = window[key];
                const isDarkMode = this.enabled;
                
                // Update grid colors
                if (chart.config.options.scales) {
                    const scales = chart.config.options.scales;
                    
                    if (scales.x && scales.x.grid) {
                        scales.x.grid.color = isDarkMode ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)';
                    }
                    if (scales.y && scales.y.grid) {
                        scales.y.grid.color = isDarkMode ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)';
                    }
                    
                    // Update ticks color
                    if (scales.x && scales.x.ticks) {
                        scales.x.ticks.color = isDarkMode ? '#ffffff' : '#212529';
                    }
                    if (scales.y && scales.y.ticks) {
                        scales.y.ticks.color = isDarkMode ? '#ffffff' : '#212529';
                    }
                }
                
                // Update legend labels color
                if (chart.config.options.plugins && chart.config.options.plugins.legend) {
                    chart.config.options.plugins.legend.labels = {
                        ...chart.config.options.plugins.legend.labels,
                        color: isDarkMode ? '#ffffff' : '#212529'
                    };
                }
                
                chart.update();
            }
        });
    }
};

// Dark Mode CSS (injected dynamically)
const darkModeStyles = `
    /* Dark Mode Global Styles */
    .dark-mode {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
    }
    
    .dark-mode .card,
    .dark-mode .modal-content,
    .dark-mode .dropdown-menu,
    .dark-mode .list-group-item {
        background-color: #2d2d2d !important;
        border-color: #404040 !important;
        color: #ffffff !important;
    }
    
    .dark-mode .card-header,
    .dark-mode .modal-header,
    .dark-mode .table thead th {
        background-color: #2d2d2d !important;
        border-color: #404040 !important;
    }
    
    .dark-mode .table {
        color: #ffffff !important;
    }
    
    .dark-mode .table-striped tbody tr:nth-of-type(odd) {
        background-color: rgba(255, 255, 255, 0.05) !important;
    }
    
    .dark-mode .form-control,
    .dark-mode .form-select,
    .dark-mode .input-group-text {
        background-color: #3d3d3d !important;
        border-color: #555555 !important;
        color: #ffffff !important;
    }
    
    .dark-mode .form-control:focus,
    .dark-mode .form-select:focus {
        background-color: #4d4d4d !important;
        color: #ffffff !important;
    }
    
    .dark-mode .dropdown-item {
        color: #ffffff !important;
    }
    
    .dark-mode .dropdown-item:hover {
        background-color: #404040 !important;
    }
    
    .dark-mode .text-muted {
        color: #a0a0a0 !important;
    }
    
    .dark-mode .border,
    .dark-mode .border-bottom,
    .dark-mode .border-top,
    .dark-mode .border-start,
    .dark-mode .border-end {
        border-color: #404040 !important;
    }
    
    .dark-mode .bg-light {
        background-color: #2d2d2d !important;
    }
    
    .dark-mode .bg-white {
        background-color: #2d2d2d !important;
    }
    
    .dark-mode .alert-info {
        background-color: #0c5460 !important;
        border-color: #0c5460 !important;
        color: #d1ecf1 !important;
    }
    
    .dark-mode .alert-success {
        background-color: #0f5132 !important;
        border-color: #0f5132 !important;
        color: #d1e7dd !important;
    }
    
    .dark-mode .alert-warning {
        background-color: #664d03 !important;
        border-color: #664d03 !important;
        color: #fff3cd !important;
    }
    
    .dark-mode .alert-danger {
        background-color: #842029 !important;
        border-color: #842029 !important;
        color: #f8d7da !important;
    }
    
    .dark-mode .sidebar {
        background-color: #1a1a1a !important;
    }
    
    .dark-mode .navbar {
        background-color: #1a1a1a !important;
    }
    
    .dark-mode .progress {
        background-color: #404040 !important;
    }
    
    .dark-mode .btn-close {
        filter: invert(1);
    }
    
    .dark-mode .stat-card {
        background-color: #2d2d2d !important;
    }
    
    /* Scrollbar for dark mode */
    .dark-mode ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    .dark-mode ::-webkit-scrollbar-track {
        background: #2d2d2d;
    }
    
    .dark-mode ::-webkit-scrollbar-thumb {
        background: #555;
        border-radius: 5px;
    }
    
    .dark-mode ::-webkit-scrollbar-thumb:hover {
        background: #666;
    }
`;

// Inject dark mode styles
const styleElement = document.createElement('style');
styleElement.textContent = darkModeStyles;
document.head.appendChild(styleElement);

// Initialize dark mode on load
document.addEventListener('DOMContentLoaded', () => {
    DarkMode.init();
});

// Export for use in other scripts
window.DarkMode = DarkMode;