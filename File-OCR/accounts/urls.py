from django.urls import path

from accounts.views import *

app_name = "accounts"

urlpatterns = [
    path('register/', RegistrationView.as_view(), name = "register"), 
    path('login/', LogInView.as_view(), name = "login"), 
    path('logout/', LogOutView.as_view(), name='logout'), 
    path('user_dashboard/', UserDashboardView.as_view(), name='user_dashboard'),
    path('admin_dashboard/', AdminDashboardView.as_view(), name='admin_dashboard'),
]
