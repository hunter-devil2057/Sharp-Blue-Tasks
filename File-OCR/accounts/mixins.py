from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import render, redirect

class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = 'login'
    allowed_roles = set()
    # Overriding method inside UserPassesTextMixin
    def test_func(self):
        # Checking the User Role inside the database
        return self.request.user.role in self.allowed_roles

    # Check whether the authentication is or not 
    # from parent class of [UserPassesTestMixin]
    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return redirect('login')
        return render(self.request, 'permission_denied.html', status=403)

class UserLoginRequiredMixins(RoleRequiredMixin):
    allowed_roles = {'USER'}

class AdminLoginRequiredMixins(RoleRequiredMixin):
    allowed_roles = {'ADMIN'}
