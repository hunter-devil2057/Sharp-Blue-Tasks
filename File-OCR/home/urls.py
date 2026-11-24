# your_app/urls.py
from django.urls import path
from home.views import *

app_name = "home"

urlpatterns = [
    path('upload/', MultiFileUploadView.as_view(), name='file_upload'),
    path('success/', UploadSucessView.as_view(), name='upload_success'),
]
