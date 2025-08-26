#!/usr/bin/env python
"""
Production server runner for the Log Validator application.
This script sets up the Django application and runs it on port 5000.
"""

import os
import sys
import django
from django.core.management import execute_from_command_line
from django.core.wsgi import get_wsgi_application

def setup_django():
    """Set up Django environment"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'logvalidator.settings')
    os.environ.setdefault('DJANGO_SECRET_KEY', 'production-secret-key-change-this')
    
    django.setup()

def run_migrations():
    """Run database migrations"""
    print("Running database migrations...")
    execute_from_command_line(['manage.py', 'migrate', '--run-syncdb'])
    print("Migrations completed successfully.")

def create_superuser():
    """Create a superuser if it doesn't exist"""
    from django.contrib.auth.models import User
    
    if not User.objects.filter(username='admin').exists():
        print("Creating superuser account...")
        User.objects.create_superuser(
            username='admin',
            email='admin@logvalidator.com',
            password='admin123'
        )
        print("Superuser created: admin/admin123")
    else:
        print("Superuser already exists.")

def collect_static():
    """Collect static files"""
    print("Collecting static files...")
    execute_from_command_line(['manage.py', 'collectstatic', '--noinput'])
    print("Static files collected successfully.")

def run_server():
    """Run the development server"""
    print("Starting Log Validator server on http://0.0.0.0:5000")
    print("=" * 50)
    print("Log Validator - Anomaly Detection System")
    print("Access the application at: http://localhost:5000")
    print("Admin interface at: http://localhost:5000/admin")
    print("Default admin credentials: admin/admin123")
    print("=" * 50)
    
    execute_from_command_line([
        'manage.py', 
        'runserver', 
        '0.0.0.0:5000'
    ])

def main():
    """Main function to set up and run the application"""
    try:
        # Set up Django
        setup_django()
        
        # Run migrations
        run_migrations()
        
        # Create superuser
        create_superuser()
        
        # Run the server
        run_server()
        
    except KeyboardInterrupt:
        print("\nServer stopped by user.")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
