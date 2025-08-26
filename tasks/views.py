from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.models import User
from django.db.models import Q, Count, Sum
from django.shortcuts import render
from django.views.generic import TemplateView
from .models import Project, Task, TaskComment, TimeEntry
from .serializers import (
    ProjectSerializer, TaskSerializer, UserSerializer, 
    TaskCommentSerializer, TimeEntrySerializer
)


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = []
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'priority', 'created_by']
    search_fields = ['name', 'description']
    ordering_fields = ['created_at', 'updated_at', 'start_date', 'end_date', 'priority']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return Project.objects.prefetch_related('tasks', 'team_members').all()
    
    def perform_create(self, serializer):
        # Use admin user if no user is authenticated
        if hasattr(self.request, 'user') and self.request.user.is_authenticated:
            serializer.save(created_by=self.request.user)
        else:
            from django.contrib.auth.models import User
            admin_user = User.objects.filter(is_superuser=True).first()
            serializer.save(created_by=admin_user)
    
    @action(detail=True, methods=['post'])
    def add_team_member(self, request, pk=None):
        project = self.get_object()
        user_id = request.data.get('user_id')
        try:
            user = User.objects.get(id=user_id)
            project.team_members.add(user)
            return Response({'status': 'Team member added'})
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['post'])
    def remove_team_member(self, request, pk=None):
        project = self.get_object()
        user_id = request.data.get('user_id')
        try:
            user = User.objects.get(id=user_id)
            project.team_members.remove(user)
            return Response({'status': 'Team member removed'})
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['get'])
    def dashboard_stats(self, request):
        projects = self.get_queryset()
        stats = {
            'total_projects': projects.count(),
            'active_projects': projects.filter(status='active').count(),
            'completed_projects': projects.filter(status='completed').count(),
            'overdue_projects': len([p for p in projects if p.is_overdue]),
            'by_priority': {
                'urgent': projects.filter(priority='urgent').count(),
                'high': projects.filter(priority='high').count(),
                'medium': projects.filter(priority='medium').count(),
                'low': projects.filter(priority='low').count(),
            },
            'by_status': {
                'planning': projects.filter(status='planning').count(),
                'active': projects.filter(status='active').count(),
                'on_hold': projects.filter(status='on_hold').count(),
                'completed': projects.filter(status='completed').count(),
                'cancelled': projects.filter(status='cancelled').count(),
            }
        }
        return Response(stats)


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = []
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'priority', 'project', 'assigned_to', 'created_by']
    search_fields = ['title', 'description', 'tags']
    ordering_fields = ['created_at', 'updated_at', 'due_date', 'priority']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return Task.objects.select_related(
            'project', 'assigned_to', 'created_by'
        ).prefetch_related('comments', 'time_entries').all()
    
    def perform_create(self, serializer):
        # Use admin user if no user is authenticated
        if hasattr(self.request, 'user') and self.request.user.is_authenticated:
            serializer.save(created_by=self.request.user)
        else:
            from django.contrib.auth.models import User
            admin_user = User.objects.filter(is_superuser=True).first()
            serializer.save(created_by=admin_user)
    
    @action(detail=True, methods=['post'])
    def add_comment(self, request, pk=None):
        task = self.get_object()
        content = request.data.get('content')
        if content:
            comment = TaskComment.objects.create(
                task=task,
                author=request.user,
                content=content
            )
            serializer = TaskCommentSerializer(comment)
            return Response(serializer.data)
        return Response({'error': 'Content is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def log_time(self, request, pk=None):
        task = self.get_object()
        hours = request.data.get('hours')
        description = request.data.get('description', '')
        date = request.data.get('date')
        
        if hours:
            time_entry = TimeEntry.objects.create(
                task=task,
                user=request.user,
                hours=hours,
                description=description,
                date=date
            )
            serializer = TimeEntrySerializer(time_entry)
            return Response(serializer.data)
        return Response({'error': 'Hours is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def my_tasks(self, request):
        tasks = self.get_queryset().filter(assigned_to=request.user)
        serializer = self.get_serializer(tasks, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def dashboard_stats(self, request):
        tasks = self.get_queryset()
        stats = {
            'total_tasks': tasks.count(),
            'todo_tasks': tasks.filter(status='todo').count(),
            'in_progress_tasks': tasks.filter(status='in_progress').count(),
            'completed_tasks': tasks.filter(status='completed').count(),
            'overdue_tasks': len([t for t in tasks if t.is_overdue]),
            'by_priority': {
                'urgent': tasks.filter(priority='urgent').count(),
                'high': tasks.filter(priority='high').count(),
                'medium': tasks.filter(priority='medium').count(),
                'low': tasks.filter(priority='low').count(),
            },
            'by_status': {
                'todo': tasks.filter(status='todo').count(),
                'in_progress': tasks.filter(status='in_progress').count(),
                'review': tasks.filter(status='review').count(),
                'completed': tasks.filter(status='completed').count(),
                'cancelled': tasks.filter(status='cancelled').count(),
            }
        }
        return Response(stats)


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = []
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['username', 'first_name', 'last_name', 'email']
    ordering_fields = ['username', 'date_joined']
    ordering = ['username']


class DashboardView(TemplateView):
    template_name = 'tasks/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get basic stats
        projects = Project.objects.all()
        tasks = Task.objects.all()
        
        context.update({
            'total_projects': projects.count(),
            'active_projects': projects.filter(status='active').count(),
            'completed_projects': projects.filter(status='completed').count(),
            'total_tasks': tasks.count(),
            'completed_tasks': tasks.filter(status='completed').count(),
            'pending_tasks': tasks.exclude(status__in=['completed', 'cancelled']).count(),
            'overdue_tasks': len([t for t in tasks if t.is_overdue]),
        })
        
        return context


def api_overview(request):
    """Simple API overview page"""
    return render(request, 'tasks/api_overview.html')