from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Project, Task, TaskComment, TimeEntry


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    task_count = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'full_name', 'task_count', 'date_joined']
        read_only_fields = ['id', 'date_joined']
    
    def get_full_name(self, obj):
        return obj.get_full_name() or obj.username
    
    def get_task_count(self, obj):
        return obj.assigned_tasks.filter(status__in=['todo', 'in_progress', 'review']).count()


class TimeEntrySerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = TimeEntry
        fields = ['id', 'task', 'user', 'user_name', 'description', 'hours', 'date', 'created_at']
        read_only_fields = ['id', 'created_at']


class TaskCommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    
    class Meta:
        model = TaskComment
        fields = ['id', 'task', 'author', 'author_name', 'content', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class TaskSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    project_name = serializers.CharField(source='project.name', read_only=True)
    is_overdue = serializers.ReadOnlyField()
    tag_list = serializers.ReadOnlyField()
    comments = TaskCommentSerializer(many=True, read_only=True)
    time_entries = TimeEntrySerializer(many=True, read_only=True)
    total_hours = serializers.SerializerMethodField()
    
    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'priority', 'status', 'project', 'project_name',
            'assigned_to', 'assigned_to_name', 'created_by', 'created_by_name',
            'due_date', 'estimated_hours', 'actual_hours', 'tags', 'tag_list',
            'created_at', 'updated_at', 'completed_at', 'is_overdue',
            'comments', 'time_entries', 'total_hours'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'completed_at']
    
    def get_total_hours(self, obj):
        return sum(entry.hours for entry in obj.time_entries.all())


class ProjectSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    team_members_details = UserSerializer(source='team_members', many=True, read_only=True)
    completion_percentage = serializers.ReadOnlyField()
    is_overdue = serializers.ReadOnlyField()
    task_count = serializers.SerializerMethodField()
    completed_tasks = serializers.SerializerMethodField()
    pending_tasks = serializers.SerializerMethodField()
    tasks = TaskSerializer(many=True, read_only=True)
    
    class Meta:
        model = Project
        fields = [
            'id', 'name', 'description', 'priority', 'status', 'start_date', 'end_date',
            'budget', 'created_by', 'created_by_name', 'team_members', 'team_members_details',
            'created_at', 'updated_at', 'completion_percentage', 'is_overdue',
            'task_count', 'completed_tasks', 'pending_tasks', 'tasks'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_task_count(self, obj):
        return obj.tasks.count()
    
    def get_completed_tasks(self, obj):
        return obj.tasks.filter(status='completed').count()
    
    def get_pending_tasks(self, obj):
        return obj.tasks.exclude(status__in=['completed', 'cancelled']).count()