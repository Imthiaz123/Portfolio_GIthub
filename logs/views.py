from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse, Http404
from django.contrib import messages
from django.core.files.storage import default_storage
from django.conf import settings
from .models import LogFile, LogAnalysis, Anomaly
from .forms import LogUploadForm
from .utils import LogAnalyzer
import os
import csv
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import json
from io import BytesIO

def upload_log(request):
    """Handle log file upload"""
    if request.method == 'POST':
        form = LogUploadForm(request.POST, request.FILES)
        if form.is_valid():
            log_file = form.save(commit=False)
            log_file.file_size = log_file.file.size
            log_file.save()
            
            # Process the log file asynchronously in a real application
            # For this demo, we'll process it immediately
            try:
                analyzer = LogAnalyzer(log_file)
                analysis = analyzer.analyze()
                log_file.processed = True
                log_file.save()
                messages.success(request, f'Log file "{log_file.name}" uploaded and analyzed successfully!')
                return redirect('dashboard', analysis_id=analysis.id)
            except Exception as e:
                messages.error(request, f'Error processing log file: {str(e)}')
                return redirect('upload_log')
    else:
        form = LogUploadForm()
    
    return render(request, 'logs/upload.html', {'form': form})

def dashboard(request, analysis_id=None):
    """Display dashboard with analysis results"""
    if analysis_id:
        analysis = get_object_or_404(LogAnalysis, id=analysis_id)
    else:
        # Get the most recent analysis
        analysis = LogAnalysis.objects.order_by('-created_at').first()
        if not analysis:
            messages.info(request, 'No log analyses found. Please upload a log file first.')
            return redirect('upload_log')
    
    # Prepare data for charts
    log_levels_data = {
        'ERROR': analysis.error_count,
        'WARNING': analysis.warning_count,
        'INFO': analysis.info_count,
        'DEBUG': analysis.debug_count,
        'CRITICAL': analysis.critical_count,
    }
    
    anomalies = analysis.anomalies.all()
    severity_distribution = {}
    for anomaly in anomalies:
        severity_distribution[anomaly.severity] = severity_distribution.get(anomaly.severity, 0) + 1
    
    context = {
        'analysis': analysis,
        'anomalies': anomalies,
        'log_levels_data': json.dumps(log_levels_data),
        'severity_distribution': json.dumps(severity_distribution),
        'suspicious_ips': analysis.get_suspicious_ips(),
        'unusual_timestamps': analysis.get_unusual_timestamps(),
        'error_patterns': analysis.get_error_patterns(),
    }
    
    return render(request, 'logs/dashboard.html', context)

def report_view(request, analysis_id):
    """Display detailed report"""
    analysis = get_object_or_404(LogAnalysis, id=analysis_id)
    anomalies = analysis.anomalies.all().order_by('-severity', 'anomaly_type')
    
    context = {
        'analysis': analysis,
        'anomalies': anomalies,
        'suspicious_ips': analysis.get_suspicious_ips(),
        'unusual_timestamps': analysis.get_unusual_timestamps(),
        'error_patterns': analysis.get_error_patterns(),
    }
    
    return render(request, 'logs/report.html', context)

def download_csv_report(request, analysis_id):
    """Download analysis report as CSV"""
    analysis = get_object_or_404(LogAnalysis, id=analysis_id)
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="log_analysis_{analysis.id}.csv"'
    
    writer = csv.writer(response)
    
    # Write header information
    writer.writerow(['Log Analysis Report'])
    writer.writerow(['File Name', analysis.log_file.name])
    writer.writerow(['Analysis Date', analysis.created_at.strftime('%Y-%m-%d %H:%M:%S')])
    writer.writerow(['Total Entries', analysis.total_entries])
    writer.writerow(['Log Format', analysis.log_format_detected])
    writer.writerow([])
    
    # Write summary statistics
    writer.writerow(['Summary Statistics'])
    writer.writerow(['Level', 'Count'])
    writer.writerow(['ERROR', analysis.error_count])
    writer.writerow(['WARNING', analysis.warning_count])
    writer.writerow(['INFO', analysis.info_count])
    writer.writerow(['DEBUG', analysis.debug_count])
    writer.writerow(['CRITICAL', analysis.critical_count])
    writer.writerow([])
    
    # Write anomalies
    writer.writerow(['Detected Anomalies'])
    writer.writerow(['Type', 'Severity', 'Description', 'Line Number'])
    
    for anomaly in analysis.anomalies.all():
        writer.writerow([
            anomaly.anomaly_type,
            anomaly.severity,
            anomaly.description,
            anomaly.line_number or 'N/A'
        ])
    
    return response

def download_pdf_report(request, analysis_id):
    """Download analysis report as PDF"""
    analysis = get_object_or_404(LogAnalysis, id=analysis_id)
    
    # Create PDF buffer
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    
    # Get styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        alignment=1,  # Center alignment
        spaceAfter=30,
    )
    
    story = []
    
    # Title
    story.append(Paragraph("Log Analysis Report", title_style))
    story.append(Spacer(1, 12))
    
    # File information
    story.append(Paragraph("File Information", styles['Heading2']))
    file_info = [
        ['File Name:', analysis.log_file.name],
        ['Analysis Date:', analysis.created_at.strftime('%Y-%m-%d %H:%M:%S')],
        ['Total Entries:', str(analysis.total_entries)],
        ['Log Format:', analysis.log_format_detected or 'Unknown'],
        ['Processing Time:', f"{analysis.processing_time:.2f} seconds"],
    ]
    
    file_table = Table(file_info, colWidths=[2*inch, 4*inch])
    file_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(file_table)
    story.append(Spacer(1, 20))
    
    # Summary statistics
    story.append(Paragraph("Summary Statistics", styles['Heading2']))
    stats_data = [
        ['Level', 'Count'],
        ['ERROR', str(analysis.error_count)],
        ['WARNING', str(analysis.warning_count)],
        ['INFO', str(analysis.info_count)],
        ['DEBUG', str(analysis.debug_count)],
        ['CRITICAL', str(analysis.critical_count)],
    ]
    
    stats_table = Table(stats_data, colWidths=[2*inch, 1*inch])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(stats_table)
    story.append(Spacer(1, 20))
    
    # Anomalies
    anomalies = analysis.anomalies.all()
    if anomalies:
        story.append(Paragraph("Detected Anomalies", styles['Heading2']))
        anomaly_data = [['Type', 'Severity', 'Description']]
        
        for anomaly in anomalies:
            anomaly_data.append([
                anomaly.anomaly_type.replace('_', ' ').title(),
                anomaly.severity,
                Paragraph(anomaly.description[:100] + '...' if len(anomaly.description) > 100 else anomaly.description, styles['Normal'])
            ])
        
        anomaly_table = Table(anomaly_data, colWidths=[1.5*inch, 1*inch, 3.5*inch])
        anomaly_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        story.append(anomaly_table)
    
    # Build PDF
    doc.build(story)
    
    # Return response
    buffer.seek(0)
    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="log_analysis_{analysis.id}.pdf"'
    
    return response

def get_analysis_data(request, analysis_id):
    """API endpoint for getting analysis data for charts"""
    analysis = get_object_or_404(LogAnalysis, id=analysis_id)
    
    data = {
        'log_levels': {
            'ERROR': analysis.error_count,
            'WARNING': analysis.warning_count,
            'INFO': analysis.info_count,
            'DEBUG': analysis.debug_count,
            'CRITICAL': analysis.critical_count,
        },
        'anomalies_count': analysis.anomalies_detected,
        'total_entries': analysis.total_entries,
    }
    
    return JsonResponse(data)

def list_analyses(request):
    """List all log analyses"""
    analyses = LogAnalysis.objects.select_related('log_file').order_by('-created_at')
    return render(request, 'logs/list.html', {'analyses': analyses})
