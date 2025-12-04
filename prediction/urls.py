from django.urls import path
from .views import screen_resume, predict_candidate,predict_upload_api # Make sure to import both views!

urlpatterns = [
    # Page for manual screening
    path('screen/', screen_resume, name='screen_resume'),

    # API Endpoint called by the HR Dashboard
    path('api/predict/<int:application_id>/', predict_candidate, name='api_predict_candidate'),
    path('api/predict_upload/', predict_upload_api, name='predict_upload_api'),
]