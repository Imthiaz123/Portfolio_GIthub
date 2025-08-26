# Overview

The Log Validator is a Django-based web application designed for automated log file analysis and anomaly detection. It provides a comprehensive platform for uploading, processing, and analyzing various types of log files including Apache, Nginx, Syslog, and application logs. The system automatically detects log formats, extracts key metrics, identifies anomalies, and generates detailed reports with visualizations.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Web Framework Architecture
The application is built on Django 4.x following the Model-View-Template (MVT) pattern. The core application structure includes:
- **Main Project**: `logvalidator` - Contains settings, URL routing, and WSGI configuration
- **Logs App**: Primary application module handling all log-related functionality
- **Templates**: Bootstrap-based responsive UI with Chart.js visualizations
- **Static Assets**: CSS and JavaScript files for frontend functionality

## Data Model Design
The system uses Django's ORM with three core models:
- **LogFile**: Stores uploaded file metadata including name, file size, upload timestamp, and processing status
- **LogAnalysis**: Contains analysis results with log level counts, anomaly metrics, and processing metadata
- **Anomaly**: Detailed anomaly records with severity levels and descriptions

The models use OneToOne and ForeignKey relationships to maintain data integrity and enable efficient querying.

## Log Processing Engine
The `LogAnalyzer` utility class handles multi-format log parsing using regex patterns for:
- Apache Common/Combined logs
- Nginx access logs
- Syslog format
- Application and Python logs

The analyzer performs statistical analysis, anomaly detection using pattern recognition, and generates comprehensive metrics including IP analysis, timestamp validation, and error pattern identification.

## File Handling Strategy
Files are uploaded to a configurable media directory with validation for:
- File size limits (10MB maximum)
- Allowed file extensions (.txt, .log, .csv)
- Content sanitization and security checks

## Reporting System
Multi-format report generation supporting:
- Interactive web dashboard with Chart.js visualizations
- CSV export for data analysis
- PDF reports using ReportLab for formal documentation

## Authentication and Security
Basic Django authentication with admin interface access. File uploads include security validation and filename sanitization to prevent directory traversal attacks.

# External Dependencies

## Core Framework Dependencies
- **Django**: Web framework providing ORM, templating, and admin interface
- **Python Standard Library**: File handling, regex processing, and data manipulation

## Frontend Libraries (CDN)
- **Bootstrap 5**: Responsive UI framework
- **Font Awesome**: Icon library
- **Chart.js**: Interactive data visualization

## Natural Language Processing
- **NLTK**: Text analysis and pattern recognition for log content analysis
- **punkt tokenizer**: Text tokenization for anomaly detection
- **stopwords corpus**: Text filtering for improved analysis accuracy

## Report Generation
- **ReportLab**: PDF generation library for formatted reports
- **CSV module**: Built-in Python module for structured data export

## Production Considerations
The application includes production server setup with:
- Database migration automation
- Static file collection
- Superuser account creation
- Environment variable configuration for secrets management

No external database is explicitly configured, defaulting to SQLite for development with easy migration to PostgreSQL or other databases for production use.