from django.urls import path
from . import views

urlpatterns = [
    path('', views.upload_log, name='upload_log'),
    path('dashboard/', views.dashboard, name='dashboard_latest'),
    path('dashboard/<int:analysis_id>/', views.dashboard, name='dashboard'),
    path('report/<int:analysis_id>/', views.report_view, name='report'),
    path('download/csv/<int:analysis_id>/', views.download_csv_report, name='download_csv'),
    path('download/pdf/<int:analysis_id>/', views.download_pdf_report, name='download_pdf'),
    path('api/analysis/<int:analysis_id>/', views.get_analysis_data, name='analysis_data'),
    path('analyses/', views.list_analyses, name='list_analyses'),
]
