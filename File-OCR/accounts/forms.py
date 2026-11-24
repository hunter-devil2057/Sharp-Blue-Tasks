from django import forms
from django.contrib.auth.forms import UserCreationForm
from accounts.models import *

class UserRegistrationForm(UserCreationForm):
    password1 = forms.CharField(label = "Password", widget=forms.PasswordInput(attrs={"placeholder": "Enter Password"}))
    password2 = forms.CharField(label = "Confirm Password", widget=forms.PasswordInput(attrs={"placeholder": "Enter Password Again...."}))
    class Meta:
        model = CustomUser
        fields = ["first_name", "last_name", "username", "email", "phone_number", "dob", "role"]
        labels = {"dob": "Date of birth",}
        widgets = {
            "first_name": forms.TextInput(attrs={"placeholder": "Enter your First Name"}), 
            "last_name": forms.TextInput(attrs={"placeholder": "Enter your Last Name"}), 
            "username": forms.TextInput(attrs={"placeholder": "Enter your UserName"}), 
            "email": forms.EmailInput(attrs={"placeholder": "Enter your E-mail Address"}), 
            "phone_number": forms.TextInput(attrs={"placeholder": "Enter your Phone Number"}), 
            "dob": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d",), 
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make every field required
        for field in self.fields.values():
            field.required = True

class UserLogInForm(forms.ModelForm):
    identifier = forms.CharField(
        label = "Phone Number", 
        max_length=150, 
        widget=forms.TextInput(attrs={"placeholder": "Enter your Phone Number"})
        )
    password = forms.CharField(
        label = "Password", 
        widget=forms.PasswordInput(attrs={"placeholder": "Enter your Password"})
    )
    class Meta:
        model = CustomUser
        fields = ["identifier", "password"]
