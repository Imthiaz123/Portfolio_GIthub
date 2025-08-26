from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token

# Import views after Django setup
router = DefaultRouter()

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/auth/token/', obtain_auth_token, name='api_token_auth'),
    path('api-auth/', include('rest_framework.urls')),
    path('', include('tasks.urls')),
]

# Register viewsets after imports are ready
def register_viewsets():
    try:
        from tasks.views import TaskViewSet, ProjectViewSet, UserViewSet
        router.register(r'tasks', TaskViewSet, basename='task')
        router.register(r'projects', ProjectViewSet, basename='project') 
        router.register(r'users', UserViewSet, basename='user')
    except ImportError:
        pass

register_viewsets()

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)