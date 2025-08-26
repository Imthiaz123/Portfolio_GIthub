from django.contrib import admin
from .models import LogFile, LogAnalysis, Anomaly

@admin.register(LogFile)
class LogFileAdmin(admin.ModelAdmin):
    list_display = ['name', 'uploaded_at', 'file_size', 'total_lines', 'processed']
    list_filter = ['processed', 'uploaded_at']
    search_fields = ['name']
    readonly_fields = ['uploaded_at', 'file_size', 'total_lines']

@admin.register(LogAnalysis)
class LogAnalysisAdmin(admin.ModelAdmin):
    list_display = ['log_file', 'created_at', 'total_entries', 'anomalies_detected', 'log_format_detected']
    list_filter = ['created_at', 'log_format_detected']
    readonly_fields = ['created_at', 'processing_time']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('log_file', 'created_at', 'total_entries', 'log_format_detected', 'processing_time')
        }),
        ('Log Level Counts', {
            'fields': ('error_count', 'warning_count', 'info_count', 'debug_count', 'critical_count')
        }),
        ('Anomaly Detection', {
            'fields': ('anomalies_detected', 'suspicious_ips', 'unusual_timestamps', 'error_patterns')
        }),
    )

@admin.register(Anomaly)
class AnomalyAdmin(admin.ModelAdmin):
    list_display = ['analysis', 'anomaly_type', 'severity', 'detected_at', 'line_number']
    list_filter = ['anomaly_type', 'severity', 'detected_at']
    search_fields = ['description']
    readonly_fields = ['detected_at']
