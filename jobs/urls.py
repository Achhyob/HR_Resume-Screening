from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    JobViewSet, ApplicationViewSet, AuthViewSet,
    register_view, login_view, dashboard_view, logout_view
)

router = DefaultRouter()
router.register(r'jobs', JobViewSet, basename='job')
router.register(r'applications', ApplicationViewSet, basename='application')
router.register(r'auth', AuthViewSet, basename='auth')

urlpatterns = [
    # API Routes
    path('api/', include(router.urls)),

    # Frontend Page Routes
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard_view, name='dashboard'),

    # Redirect root to login (optional)
    path('', login_view, name='home'),
]