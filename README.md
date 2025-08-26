# Log Validator - Anomaly Detection System

A Django-based web application for automated log file analysis and anomaly detection. Upload log files and get comprehensive analysis with visualizations and reports.

## Features

- **Multi-format log support**: Apache, Nginx, Syslog, Application logs
- **Anomaly detection**: SQL injection, XSS attempts, suspicious IPs, error spikes
- **Interactive dashboard** with Chart.js visualizations
- **Report generation**: PDF and CSV export
- **NLP analysis** for error pattern recognition
- **Admin interface** for data management

## Quick Start

1. **Install dependencies**:
   ```bash
   pip install -r project_requirements.txt
   ```

2. **Set up the database**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Create admin user** (optional):
   ```bash
   python manage.py createsuperuser
   ```

4. **Run the server**:
   ```bash
   python run_server.py
   ```

5. **Access the application**:
   - Main app: http://localhost:5000
   - Admin panel: http://localhost:5000/admin

## Deployment

### Environment Variables
- `DJANGO_SECRET_KEY`: Set a secure secret key for production
- `DEBUG`: Set to `False` for production

### Production Setup
1. Update `ALLOWED_HOSTS` in settings.py
2. Configure a production database (PostgreSQL recommended)
3. Set up static file serving
4. Use a production WSGI server (Gunicorn, uWSGI)

## Log Format Support

- Apache Common Log Format
- Apache Combined Log Format  
- Nginx Access Logs
- Syslog Format
- Application Logs
- Python Logs

## Analysis Features

- Log level categorization (ERROR, WARNING, INFO, DEBUG, CRITICAL)
- Security threat detection (SQL injection, XSS, path traversal)
- IP address frequency analysis
- Timestamp anomaly detection
- Error pattern recognition using NLP

## Technology Stack

- **Backend**: Django 5.2+
- **Frontend**: Bootstrap 5, Chart.js
- **Analysis**: NLTK for NLP processing
- **Reports**: ReportLab for PDF generation
- **Database**: SQLite (default), PostgreSQL recommended for production