from django.shortcuts import redirect, render
from django.views import View
from django.contrib.auth import authenticate, login, logout

from accounts.models import *
from accounts.forms import *
from accounts.mixins import *


# Using decorators


# Create your views here.
class RegistrationView(View):
    template_name = "accounts/form.html"
    page_title = "User Registration"

    def get(self, request):
        if request.user.is_authenticated:
            if request.user.role == UserRole.ADMIN:
                return redirect('accounts:admin_dashboard')
            if request.user.role == UserRole.USER:
                return redirect('accounts:user_dashboard')
        form = UserRegistrationForm()
        content = {"page_title": self.page_title, "form": form}
        return render(request, self.template_name, content)
    
    def post(self, request):
        if request.user.is_authenticated:
            if request.user.role == UserRole.ADMIN:
                return redirect('accounts:admin_dashboard')
            if request.user.role == UserRole.USER:
                return redirect('accounts:user_dashboard')
        form = UserRegistrationForm(request.POST)
        f_name = request.POST.get("first_name")
        print(f_name)
        if form.is_valid():
            form.save()
            return redirect("accounts:login")
        context = {"page_title": self.page_title, "form": form}
        return render(request, self.template_name, context)



class LogInView(View):
    template_name = "accounts/form.html"
    page_title = "User LogIn"

    def get(self, request):
        if request.user.is_authenticated:
            if request.user.role == UserRole.ADMIN:
                return redirect('accounts:admin_dashboard')
            if request.user.role == UserRole.USER:
                return redirect('accounts:user_dashboard')
        form = UserLogInForm()
        context = {"page_title":self.page_title, "form": form}
        return render(request, self.template_name, context)
    
    def post(self, request):
        if request.user.is_authenticated:
            if request.user.role == UserRole.ADMIN:
                return redirect('accounts:admin_dashboard')
            if request.user.role == UserRole.USER:
                return redirect('accounts:user_dashboard')
        form = UserLogInForm(request.POST)
        if form.is_valid():
            identifier = request.POST.get("identifier")
            password = request.POST.get("password")
            # print(identifier, password)
            user = authenticate(request, phone_number = identifier, password = password)
            if user is not None:    # if both user and password matches
                print(user)
                login(request, user)
                if user.role == UserRole.ADMIN:
                    print(user.role, " is inside...")
                    return redirect('accounts:admin_dashboard')
                if user.role == UserRole.USER:
                    print(user.role, " is inside...")
                    return redirect('accounts:user_dashboard')
                logout(request)
                form.add_error(None, "This account has an invalid role.")
            else:
                form.add_error(None, 'Invalid phone number or password.')
        context = {"page_title": self.page_title, "form": form}
        return render(request, self.template_name, context)


class LogOutView(View):
    def post(self, request):
        logout(request)
        return redirect("accounts:login")

class DashboardView(View):
    def get(self, request):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if request.user.role == UserRole.ADMIN:
            return redirect('accounts:admin_dashboard')
        elif request.user.role == UserRole.USER:
            return redirect('accounts:user_dashboard')
        return redirect('accounts:user_dashboard')

class AdminDashboardView(AdminLoginRequiredMixins, View):
    # login_url = 'login'
    template_name = 'accounts/dashboard/admin_dashboard.html'
    unauthorized_template_name = 'accounts/dashboard/unauthorized.html'
    def get(self, request):
        if not request.user.is_authenticated:
            print(request.user, " is logged in.")
            return redirect('accounts:login')
        if request.user.role != UserRole.ADMIN:
            print(request.user, " is logged in.")
            return render(request, self.unauthorized_template_name, status=403)
        return render(request, self.template_name)

class UserDashboardView(UserLoginRequiredMixins, View):
    template_name = 'accounts/dashboard/user_dashboard.html'
    unauthorized_template_name = 'accounts/dashboard/unauthorized.html'
    def get(self, request):
        if not request.user.is_authenticated:
            print(request.user, " is logged in.")
            return redirect('accounts:login')
        if request.user.role != UserRole.USER:
            print(request.user, " is logged in.")
            return render(request, self.unauthorized_template_name, status=403)
        return render(request, self.template_name)