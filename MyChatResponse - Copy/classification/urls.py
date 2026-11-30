from django.urls import path
from classification.views import *

app_name = "classification"

urlpatterns = [
    path('', ProductClassificationView.as_view(), name="classifier"), 
]
