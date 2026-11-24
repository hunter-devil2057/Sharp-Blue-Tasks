from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class UserRole(models.TextChoices):
    ADMIN = "ADMIN", "Admin"
    USER = "USER", "User"

class CustomUser(AbstractUser):
    phone_number = models.CharField(max_length=13, unique=True)
    dob = models.DateField()
    # role = models.CharField(max_length=10, choices=UserRole.choices, default=UserRole.USER)
    role = models.CharField(max_length=10, choices=UserRole.choices,)
    
    class Meta:
        ordering = ["first_name", "last_name", "username", "email", "phone_number", "dob", "role"]

    USERNAME_FIELD = "phone_number"
    
    def __str__(self):
        return f"{self.username}=> {self.phone_number}"