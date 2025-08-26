from django.db import models
from django.utils import timezone
import json

class LogFile(models.Model):
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to='logs/')
    uploaded_at = models.DateTimeField(default=timezone.now)
    file_size = models.IntegerField()
    total_lines = models.IntegerField(default=0)
    processed = models.BooleanField(default=False)
    
    def __str__(self):
        return self.name

class LogAnalysis(models.Model):
    LOG_LEVELS = [
        ('ERROR', 'Error'),
        ('WARN', 'Warning'),
        ('INFO', 'Info'),
        ('DEBUG', 'Debug'),
        ('CRITICAL', 'Critical'),
        ('FATAL', 'Fatal'),
    ]
    
    log_file = models.OneToOneField(LogFile, on_delete=models.CASCADE)
    created_at = models.DateTimeField(default=timezone.now)
    
    # Summary statistics
    total_entries = models.IntegerField(default=0)
    error_count = models.IntegerField(default=0)
    warning_count = models.IntegerField(default=0)
    info_count = models.IntegerField(default=0)
    debug_count = models.IntegerField(default=0)
    critical_count = models.IntegerField(default=0)
    
    # Anomaly detection results
    anomalies_detected = models.IntegerField(default=0)
    suspicious_ips = models.TextField(blank=True)  # JSON list
    unusual_timestamps = models.TextField(blank=True)  # JSON list
    error_patterns = models.TextField(blank=True)  # JSON list
    
    # Analysis metadata
    log_format_detected = models.CharField(max_length=50, blank=True)
    processing_time = models.FloatField(default=0.0)
    
    def get_suspicious_ips(self):
        return json.loads(self.suspicious_ips) if self.suspicious_ips else []
    
    def set_suspicious_ips(self, ips):
        self.suspicious_ips = json.dumps(ips)
    
    def get_unusual_timestamps(self):
        return json.loads(self.unusual_timestamps) if self.unusual_timestamps else []
    
    def set_unusual_timestamps(self, timestamps):
        self.unusual_timestamps = json.dumps(timestamps)
    
    def get_error_patterns(self):
        return json.loads(self.error_patterns) if self.error_patterns else []
    
    def set_error_patterns(self, patterns):
        self.error_patterns = json.dumps(patterns)

class Anomaly(models.Model):
    ANOMALY_TYPES = [
        ('ERROR_SPIKE', 'Error Spike'),
        ('SUSPICIOUS_IP', 'Suspicious IP'),
        ('UNUSUAL_TIMESTAMP', 'Unusual Timestamp'),
        ('MALFORMED_ENTRY', 'Malformed Entry'),
        ('HIGH_ERROR_RATE', 'High Error Rate'),
        ('UNUSUAL_PATTERN', 'Unusual Pattern'),
    ]
    
    SEVERITY_LEVELS = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    ]
    
    analysis = models.ForeignKey(LogAnalysis, on_delete=models.CASCADE, related_name='anomalies')
    anomaly_type = models.CharField(max_length=20, choices=ANOMALY_TYPES)
    severity = models.CharField(max_length=10, choices=SEVERITY_LEVELS)
    description = models.TextField()
    line_number = models.IntegerField(null=True, blank=True)
    log_entry = models.TextField(blank=True)
    detected_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        verbose_name_plural = "Anomalies"
    
    def __str__(self):
        return f"{self.anomaly_type} - {self.severity}"
