from django.urls import path
from . import views

urlpatterns = [
    path('', views.api_overview, name='api_overview'),
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
]