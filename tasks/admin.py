from django.contrib import admin
from .models import Project, Task, TaskComment, TimeEntry


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'status', 'priority', 'created_by', 'start_date', 'end_date', 'completion_percentage']
    list_filter = ['status', 'priority', 'created_by']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at', 'completion_percentage']
    filter_horizontal = ['team_members']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'priority', 'status')
        }),
        ('Dates & Budget', {
            'fields': ('start_date', 'end_date', 'budget')
        }),
        ('Team', {
            'fields': ('created_by', 'team_members')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'project', 'status', 'priority', 'assigned_to', 'due_date', 'is_overdue']
    list_filter = ['status', 'priority', 'project', 'assigned_to']
    search_fields = ['title', 'description', 'tags']
    readonly_fields = ['created_at', 'updated_at', 'completed_at', 'is_overdue']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'project', 'priority', 'status')
        }),
        ('Assignment', {
            'fields': ('assigned_to', 'created_by', 'due_date')
        }),
        ('Time Tracking', {
            'fields': ('estimated_hours', 'actual_hours')
        }),
        ('Metadata', {
            'fields': ('tags', 'created_at', 'updated_at', 'completed_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(TaskComment)
class TaskCommentAdmin(admin.ModelAdmin):
    list_display = ['task', 'author', 'created_at', 'content_preview']
    list_filter = ['created_at', 'author']
    search_fields = ['content', 'task__title']
    readonly_fields = ['created_at', 'updated_at']
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content Preview'


@admin.register(TimeEntry)
class TimeEntryAdmin(admin.ModelAdmin):
    list_display = ['task', 'user', 'hours', 'date', 'description']
    list_filter = ['date', 'user', 'task__project']
    search_fields = ['description', 'task__title']
    readonly_fields = ['created_at']