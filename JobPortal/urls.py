from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    # This routes all calls starting with 'api/' to your jobs app
    path('', include('jobs.urls')),
path('prediction/', include('prediction.urls')), # Add this
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)