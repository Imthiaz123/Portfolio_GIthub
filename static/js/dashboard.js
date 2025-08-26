// Dashboard JavaScript functionality

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Auto-refresh functionality (optional)
    const AUTO_REFRESH_INTERVAL = 30000; // 30 seconds
    let autoRefreshEnabled = false;

    function toggleAutoRefresh() {
        autoRefreshEnabled = !autoRefreshEnabled;
        const button = document.getElementById('autoRefreshBtn');
        
        if (autoRefreshEnabled) {
            button.classList.remove('btn-outline-secondary');
            button.classList.add('btn-success');
            button.innerHTML = '<i class="fas fa-pause me-1"></i>Auto Refresh On';
            startAutoRefresh();
        } else {
            button.classList.remove('btn-success');
            button.classList.add('btn-outline-secondary');
            button.innerHTML = '<i class="fas fa-play me-1"></i>Auto Refresh Off';
            stopAutoRefresh();
        }
    }

    let refreshInterval;

    function startAutoRefresh() {
        refreshInterval = setInterval(() => {
            if (document.visibilityState === 'visible') {
                location.reload();
            }
        }, AUTO_REFRESH_INTERVAL);
    }

    function stopAutoRefresh() {
        if (refreshInterval) {
            clearInterval(refreshInterval);
        }
    }

    // Chart utility functions
    window.createLogLevelChart = function(canvasId, data) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        const colors = {
            'ERROR': '#dc3545',
            'WARNING': '#fd7e14',
            'INFO': '#17a2b8',
            'DEBUG': '#6c757d',
            'CRITICAL': '#6f42c1'
        };

        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: Object.keys(data),
                datasets: [{
                    data: Object.values(data),
                    backgroundColor: Object.keys(data).map(key => colors[key] || '#6c757d'),
                    borderWidth: 2,
                    borderColor: '#fff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            padding: 20,
                            usePointStyle: true
                        }
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percentage = ((context.parsed / total) * 100).toFixed(1);
                                return `${context.label}: ${context.parsed} (${percentage}%)`;
                            }
                        }
                    }
                },
                animation: {
                    animateRotate: true,
                    duration: 1000
                }
            }
        });
    };

    window.createSeverityChart = function(canvasId, data) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        const colors = {
            'CRITICAL': '#dc3545',
            'HIGH': '#ffc107',
            'MEDIUM': '#17a2b8',
            'LOW': '#28a745'
        };

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: Object.keys(data),
                datasets: [{
                    label: 'Anomalies',
                    data: Object.values(data),
                    backgroundColor: Object.keys(data).map(key => colors[key] || '#6c757d'),
                    borderColor: Object.keys(data).map(key => colors[key] || '#6c757d'),
                    borderWidth: 1,
                    borderRadius: 5
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            stepSize: 1
                        },
                        grid: {
                            color: 'rgba(0,0,0,0.1)'
                        }
                    },
                    x: {
                        grid: {
                            display: false
                        }
                    }
                },
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        backgroundColor: 'rgba(0,0,0,0.8)',
                        titleColor: '#fff',
                        bodyColor: '#fff',
                        borderColor: '#fff',
                        borderWidth: 1
                    }
                },
                animation: {
                    duration: 1000,
                    easing: 'easeOutQuart'
                }
            }
        });
    };

    // Table sorting functionality
    function initTableSorting() {
        const tables = document.querySelectorAll('.sortable-table');
        tables.forEach(table => {
            const headers = table.querySelectorAll('th[data-sort]');
            headers.forEach(header => {
                header.style.cursor = 'pointer';
                header.addEventListener('click', () => sortTable(table, header.dataset.sort));
            });
        });
    }

    function sortTable(table, column) {
        const tbody = table.querySelector('tbody');
        const rows = Array.from(tbody.querySelectorAll('tr'));
        const isAscending = table.dataset.sortOrder !== 'asc';
        
        rows.sort((a, b) => {
            const aValue = a.querySelector(`[data-value="${column}"]`)?.textContent || '';
            const bValue = b.querySelector(`[data-value="${column}"]`)?.textContent || '';
            
            if (isNumeric(aValue) && isNumeric(bValue)) {
                return isAscending ? 
                    parseFloat(aValue) - parseFloat(bValue) : 
                    parseFloat(bValue) - parseFloat(aValue);
            }
            
            return isAscending ? 
                aValue.localeCompare(bValue) : 
                bValue.localeCompare(aValue);
        });

        table.dataset.sortOrder = isAscending ? 'asc' : 'desc';
        
        rows.forEach(row => tbody.appendChild(row));
    }

    function isNumeric(str) {
        return !isNaN(str) && !isNaN(parseFloat(str));
    }

    // Initialize table sorting
    initTableSorting();

    // Search functionality for anomalies
    const searchInput = document.getElementById('anomalySearch');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase();
            const anomalyCards = document.querySelectorAll('.anomaly-card');
            
            anomalyCards.forEach(card => {
                const text = card.textContent.toLowerCase();
                if (text.includes(searchTerm)) {
                    card.style.display = 'block';
                    card.classList.add('fade-in');
                } else {
                    card.style.display = 'none';
                }
            });
        });
    }

    // Filter functionality for anomalies
    const severityFilter = document.getElementById('severityFilter');
    if (severityFilter) {
        severityFilter.addEventListener('change', function() {
            const selectedSeverity = this.value;
            const anomalyCards = document.querySelectorAll('.anomaly-card');
            
            anomalyCards.forEach(card => {
                const severity = card.dataset.severity;
                if (selectedSeverity === '' || severity === selectedSeverity) {
                    card.style.display = 'block';
                    card.classList.add('fade-in');
                } else {
                    card.style.display = 'none';
                }
            });
        });
    }

    // Expand/Collapse all anomalies
    window.toggleAllAnomalies = function(expand) {
        const details = document.querySelectorAll('.anomaly-details');
        details.forEach(detail => {
            detail.open = expand;
        });
        
        const button = document.getElementById('toggleAnomaliesBtn');
        if (button) {
            button.textContent = expand ? 'Collapse All' : 'Expand All';
            button.onclick = () => toggleAllAnomalies(!expand);
        }
    };

    // Copy to clipboard functionality
    window.copyToClipboard = function(text) {
        navigator.clipboard.writeText(text).then(() => {
            showNotification('Copied to clipboard!', 'success');
        }).catch(() => {
            showNotification('Failed to copy to clipboard', 'error');
        });
    };

    // Notification system
    function showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 250px;';
        
        notification.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }

    // Export functionality
    window.exportData = function(format, analysisId) {
        const button = event.target;
        const originalText = button.innerHTML;
        
        button.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Exporting...';
        button.disabled = true;
        
        const url = format === 'csv' ? 
            `/download/csv/${analysisId}/` : 
            `/download/pdf/${analysisId}/`;
        
        // Create a temporary link and trigger download
        const link = document.createElement('a');
        link.href = url;
        link.download = '';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        
        // Reset button after a delay
        setTimeout(() => {
            button.innerHTML = originalText;
            button.disabled = false;
        }, 2000);
    };

    // Real-time updates (if WebSocket support is added later)
    window.initWebSocket = function(analysisId) {
        // Placeholder for WebSocket implementation
        console.log('WebSocket support can be added for real-time updates');
    };

    // Performance monitoring
    if (performance.navigation.type === performance.navigation.TYPE_RELOAD) {
        console.log('Page was refreshed');
    }

    // Add fade-in animation to cards
    const cards = document.querySelectorAll('.card');
    cards.forEach((card, index) => {
        setTimeout(() => {
            card.classList.add('fade-in');
        }, index * 100);
    });

    console.log('Dashboard JavaScript initialized successfully');
});

// Utility functions that can be called from templates
window.DashboardUtils = {
    formatBytes: function(bytes, decimals = 2) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
    },
    
    formatNumber: function(num) {
        return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
    },
    
    getHealthStatus: function(errorRate) {
        if (errorRate === 0) return { status: 'excellent', color: 'success', icon: 'check-circle' };
        if (errorRate < 5) return { status: 'good', color: 'info', icon: 'thumbs-up' };
        if (errorRate < 15) return { status: 'fair', color: 'warning', icon: 'exclamation-triangle' };
        return { status: 'poor', color: 'danger', icon: 'times-circle' };
    }
};
