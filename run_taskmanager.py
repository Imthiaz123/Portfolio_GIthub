#!/usr/bin/env python
"""
Production server runner for the Task Manager API application.
This script sets up the Django application with PostgreSQL and runs it on port 5000.
"""

import os
import sys
import django
from django.core.management import execute_from_command_line


def setup_django():
    """Set up Django environment"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'taskmanager.settings')
    django.setup()


def run_migrations():
    """Run database migrations"""
    print("Running database migrations...")
    execute_from_command_line(['manage.py', 'makemigrations', 'tasks'])
    execute_from_command_line(['manage.py', 'migrate'])
    print("Migrations completed successfully.")


def create_superuser():
    """Create a superuser if it doesn't exist"""
    from django.contrib.auth.models import User
    
    if not User.objects.filter(username='admin').exists():
        print("Creating superuser account...")
        User.objects.create_superuser(
            username='admin',
            email='admin@taskmanager.com',
            password='admin123'
        )
        print("Superuser created: admin/admin123")
    else:
        print("Superuser already exists.")


def create_sample_data():
    """Create sample data for demonstration"""
    from django.contrib.auth.models import User
    from tasks.models import Project, Task
    from datetime import date, timedelta
    
    print("Creating sample data...")
    
    # Create sample users
    if not User.objects.filter(username='john_doe').exists():
        john = User.objects.create_user(
            username='john_doe',
            email='john@example.com',
            password='password123',
            first_name='John',
            last_name='Doe'
        )
        
        jane = User.objects.create_user(
            username='jane_smith',
            email='jane@example.com',
            password='password123',
            first_name='Jane',
            last_name='Smith'
        )
        
        # Create sample project
        project = Project.objects.create(
            name='Financial Data Pipeline',
            description='Build a system for processing SEC filings and congressional trade data',
            priority='high',
            status='active',
            start_date=date.today(),
            end_date=date.today() + timedelta(days=90),
            budget=50000.00,
            created_by=john
        )
        project.team_members.add(john, jane)
        
        # Create sample tasks
        Task.objects.create(
            title='Design database schema for 13F filings',
            description='Create normalized database schema to store 13F filing data',
            priority='high',
            status='completed',
            project=project,
            assigned_to=john,
            created_by=john,
            estimated_hours=16,
            actual_hours=14,
            tags='database, schema, 13f'
        )
        
        Task.objects.create(
            title='Implement data ingestion API',
            description='Build REST API endpoints for ingesting SEC filing data',
            priority='high',
            status='in_progress',
            project=project,
            assigned_to=jane,
            created_by=john,
            estimated_hours=24,
            tags='api, ingestion, sec'
        )
        
        Task.objects.create(
            title='Set up congressional trade data pipeline',
            description='Create automated pipeline for congressional trade disclosures',
            priority='medium',
            status='todo',
            project=project,
            assigned_to=john,
            created_by=john,
            estimated_hours=20,
            tags='pipeline, congress, trades'
        )
        
        print("Sample data created successfully.")
    else:
        print("Sample data already exists.")


def collect_static():
    """Collect static files"""
    print("Collecting static files...")
    execute_from_command_line(['manage.py', 'collectstatic', '--noinput'])
    print("Static files collected successfully.")


def run_server():
    """Run the development server"""
    print("Starting Task Manager API server on http://0.0.0.0:5000")
    print("=" * 60)
    print("Task Manager API - Django REST + PostgreSQL")
    print("Main API: http://localhost:5000/api/")
    print("API Browser: http://localhost:5000/api/")
    print("Admin interface: http://localhost:5000/admin/")
    print("Default admin credentials: admin/admin123")
    print("Sample users: john_doe/password123, jane_smith/password123")
    print("=" * 60)
    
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
        
        # Create sample data
        create_sample_data()
        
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