import re
import time
from datetime import datetime, timedelta
from collections import Counter, defaultdict
import csv
from io import StringIO
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk import FreqDist
from .models import LogAnalysis, Anomaly

# Download required NLTK data (in production, this should be done during deployment)
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class LogAnalyzer:
    def __init__(self, log_file):
        self.log_file = log_file
        self.log_content = None
        self.log_lines = []
        self.analysis = None
        
        # Regex patterns for different log formats
        self.patterns = {
            'apache_common': re.compile(
                r'^(\S+) \S+ \S+ \[([\w:/]+\s[+\-]\d{4})\] "(\S+) (\S+) (\S+)" (\d{3}) (\d+|-)'
            ),
            'apache_combined': re.compile(
                r'^(\S+) \S+ \S+ \[([\w:/]+\s[+\-]\d{4})\] "(\S+) (\S+) (\S+)" (\d{3}) (\d+|-) "([^"]*)" "([^"]*)"'
            ),
            'nginx': re.compile(
                r'^(\S+) - \S+ \[([\w:/]+\s[+\-]\d{4})\] "(\S+) (\S+) (\S+)" (\d{3}) (\d+) "([^"]*)" "([^"]*)"'
            ),
            'syslog': re.compile(
                r'^(\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}) (\S+) (\S+)(\[\d+\])?: (.+)'
            ),
            'application_log': re.compile(
                r'^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}[,.]?\d*)\s+\[?(\w+)\]?\s*(.+)'
            ),
            'python_log': re.compile(
                r'^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2},\d{3})\s+(\w+)\s+(.+)'
            )
        }
        
        # Error level patterns
        self.error_levels = {
            'CRITICAL': re.compile(r'\b(CRITICAL|FATAL|CRIT)\b', re.IGNORECASE),
            'ERROR': re.compile(r'\b(ERROR|ERR)\b', re.IGNORECASE),
            'WARN': re.compile(r'\b(WARN|WARNING)\b', re.IGNORECASE),
            'INFO': re.compile(r'\b(INFO|INFORMATION)\b', re.IGNORECASE),
            'DEBUG': re.compile(r'\b(DEBUG|DBG)\b', re.IGNORECASE)
        }
        
        # Suspicious patterns
        self.suspicious_patterns = {
            'sql_injection': re.compile(r'(\bUNION\b.*\bSELECT\b|\bDROP\b.*\bTABLE\b|\'.*OR.*\'=\')', re.IGNORECASE),
            'xss_attempt': re.compile(r'(<script|javascript:|onload=|onerror=)', re.IGNORECASE),
            'path_traversal': re.compile(r'(\.\.\/|\.\.\\|%2e%2e%2f)', re.IGNORECASE),
            'brute_force': re.compile(r'(failed.*login|authentication.*failed|invalid.*password)', re.IGNORECASE),
            'high_response_time': re.compile(r'(\d{4,}ms|\d{2,}\.\d+s)', re.IGNORECASE),
        }
        
        # IP address pattern
        self.ip_pattern = re.compile(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b')
        
        # Common error keywords for NLP analysis
        self.error_keywords = [
            'error', 'exception', 'failed', 'failure', 'timeout', 'denied', 'forbidden',
            'unauthorized', 'invalid', 'malformed', 'corrupt', 'crash', 'abort', 'fatal'
        ]

    def read_log_file(self):
        """Read and parse the log file"""
        try:
            with open(self.log_file.file.path, 'r', encoding='utf-8', errors='ignore') as f:
                self.log_content = f.read()
            
            self.log_lines = self.log_content.splitlines()
            self.log_file.total_lines = len(self.log_lines)
            self.log_file.save()
            
        except Exception as e:
            raise Exception(f"Error reading log file: {str(e)}")

    def detect_log_format(self):
        """Detect the log format based on pattern matching"""
        format_scores = defaultdict(int)
        sample_size = min(100, len(self.log_lines))
        
        for line in self.log_lines[:sample_size]:
            for format_name, pattern in self.patterns.items():
                if pattern.match(line):
                    format_scores[format_name] += 1
        
        if format_scores:
            detected_format = max(format_scores, key=format_scores.get)
            confidence = format_scores[detected_format] / sample_size
            
            if confidence > 0.1:  # At least 10% of lines match
                return detected_format
        
        return 'unknown'

    def analyze_log_levels(self):
        """Analyze log levels in the file"""
        level_counts = {
            'error_count': 0,
            'warning_count': 0,
            'info_count': 0,
            'debug_count': 0,
            'critical_count': 0
        }
        
        for line in self.log_lines:
            for level, pattern in self.error_levels.items():
                if pattern.search(line):
                    if level == 'CRITICAL':
                        level_counts['critical_count'] += 1
                    elif level == 'ERROR':
                        level_counts['error_count'] += 1
                    elif level == 'WARN':
                        level_counts['warning_count'] += 1
                    elif level == 'INFO':
                        level_counts['info_count'] += 1
                    elif level == 'DEBUG':
                        level_counts['debug_count'] += 1
                    break  # Only count the first match per line
        
        return level_counts

    def detect_anomalies(self):
        """Detect various types of anomalies in the log"""
        anomalies = []
        ip_counter = Counter()
        timestamp_patterns = []
        
        for line_num, line in enumerate(self.log_lines, 1):
            # Check for suspicious patterns
            for pattern_name, pattern in self.suspicious_patterns.items():
                if pattern.search(line):
                    anomalies.append({
                        'type': 'SUSPICIOUS_IP' if 'injection' in pattern_name or 'xss' in pattern_name else 'UNUSUAL_PATTERN',
                        'severity': self._get_severity_for_pattern(pattern_name),
                        'description': f"Detected {pattern_name.replace('_', ' ')}: {pattern.search(line).group()}",
                        'line_number': line_num,
                        'log_entry': line[:200]  # Truncate long lines
                    })
            
            # Extract IP addresses
            ips = self.ip_pattern.findall(line)
            for ip in ips:
                ip_counter[ip] += 1
            
            # Check for malformed entries (very short or very long lines)
            if len(line.strip()) < 10:
                anomalies.append({
                    'type': 'MALFORMED_ENTRY',
                    'severity': 'LOW',
                    'description': 'Unusually short log entry',
                    'line_number': line_num,
                    'log_entry': line
                })
            elif len(line) > 1000:
                anomalies.append({
                    'type': 'MALFORMED_ENTRY',
                    'severity': 'MEDIUM',
                    'description': 'Unusually long log entry',
                    'line_number': line_num,
                    'log_entry': line[:200] + '...'
                })
        
        # Detect suspicious IPs (appearing too frequently)
        suspicious_ips = []
        total_entries = len(self.log_lines)
        for ip, count in ip_counter.most_common(10):
            frequency = count / total_entries
            if frequency > 0.1:  # More than 10% of requests
                suspicious_ips.append({
                    'ip': ip,
                    'count': count,
                    'frequency': frequency
                })
                anomalies.append({
                    'type': 'SUSPICIOUS_IP',
                    'severity': 'HIGH' if frequency > 0.3 else 'MEDIUM',
                    'description': f"IP {ip} appears {count} times ({frequency:.1%} of entries)",
                    'line_number': None,
                    'log_entry': ''
                })
        
        # Check for error spikes
        error_rate = (self.analysis.error_count + self.analysis.critical_count) / total_entries if total_entries > 0 else 0
        if error_rate > 0.1:  # More than 10% errors
            anomalies.append({
                'type': 'HIGH_ERROR_RATE',
                'severity': 'CRITICAL' if error_rate > 0.3 else 'HIGH',
                'description': f"High error rate detected: {error_rate:.1%} of entries are errors",
                'line_number': None,
                'log_entry': ''
            })
        
        return anomalies, suspicious_ips

    def _get_severity_for_pattern(self, pattern_name):
        """Get severity level for different suspicious patterns"""
        high_severity = ['sql_injection', 'xss_attempt', 'path_traversal']
        medium_severity = ['brute_force']
        
        if pattern_name in high_severity:
            return 'HIGH'
        elif pattern_name in medium_severity:
            return 'MEDIUM'
        else:
            return 'LOW'

    def nlp_analysis(self):
        """Perform basic NLP analysis on log entries"""
        try:
            # Combine all log lines for text analysis
            text = ' '.join(self.log_lines)
            
            # Tokenize and remove stopwords
            stop_words = set(stopwords.words('english'))
            word_tokens = word_tokenize(text.lower())
            
            # Filter out stopwords and non-alphabetic tokens
            filtered_words = [w for w in word_tokens if w.isalpha() and w not in stop_words]
            
            # Find frequency distribution
            fdist = FreqDist(filtered_words)
            
            # Look for error-related patterns
            error_patterns = []
            for word in self.error_keywords:
                if word in fdist and fdist[word] > 10:  # Appears more than 10 times
                    error_patterns.append({
                        'keyword': word,
                        'frequency': fdist[word],
                        'percentage': fdist[word] / len(filtered_words) * 100
                    })
            
            return error_patterns
            
        except Exception as e:
            # If NLTK analysis fails, return empty patterns
            return []

    def analyze(self):
        """Main analysis method"""
        start_time = time.time()
        
        # Read the log file
        self.read_log_file()
        
        # Create analysis record
        self.analysis = LogAnalysis.objects.create(
            log_file=self.log_file,
            total_entries=len(self.log_lines)
        )
        
        # Detect log format
        detected_format = self.detect_log_format()
        self.analysis.log_format_detected = detected_format
        
        # Analyze log levels
        level_counts = self.analyze_log_levels()
        for field, count in level_counts.items():
            setattr(self.analysis, field, count)
        
        # Detect anomalies
        anomalies, suspicious_ips = self.detect_anomalies()
        self.analysis.anomalies_detected = len(anomalies)
        self.analysis.set_suspicious_ips(suspicious_ips)
        
        # NLP analysis for error patterns
        error_patterns = self.nlp_analysis()
        self.analysis.set_error_patterns(error_patterns)
        
        # Save processing time
        self.analysis.processing_time = time.time() - start_time
        self.analysis.save()
        
        # Create anomaly records
        for anomaly_data in anomalies:
            Anomaly.objects.create(
                analysis=self.analysis,
                anomaly_type=anomaly_data['type'],
                severity=anomaly_data['severity'],
                description=anomaly_data['description'],
                line_number=anomaly_data['line_number'],
                log_entry=anomaly_data['log_entry']
            )
        
        return self.analysis
