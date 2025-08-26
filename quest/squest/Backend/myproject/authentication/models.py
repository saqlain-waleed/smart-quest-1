from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('faculty', 'Faculty'),
        ('admin', 'Admin'),
    )
    
    FACULTY_ROLES = (
        ('batch_advisor', 'Batch Advisor'),
        ('chairman', 'Chairman'),
        ('hostel_wardan', 'Hostel Warden'),
        ('hostel_incharge', 'Hostel Incharge'),
        ('librarian', 'Librarian'),
        ('dean', 'Dean'),
        ('vc', 'Vice Chancellor'),
        ('admin', 'Admin'),  # 🔥 Admin as a faculty role
    )
    
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    faculty_role = models.CharField(max_length=20, choices=FACULTY_ROLES, blank=True, null=True)

    EMAIL_FIELD = 'email'
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']  # Since email is used as login, you can still ask for username optionally

    def save(self, *args, **kwargs):
        if self.role != 'faculty':
            self.faculty_role = None
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()}{' - ' + self.get_faculty_role_display() if self.faculty_role else ''})"



# from django.contrib.auth.models import AbstractUser
# from django.db import models

# class CustomUser(AbstractUser):
#     ROLE_CHOICES = (
#         ('student', 'Student'),
#         ('faculty', 'Faculty'),
#         ('admin', 'Admin'),

#     )
    
#     FACULTY_ROLES = (
#         ('batch_advisor', 'Batch Advisor'),
#         ('chairman', 'Chairman'),
#         ('hostel_wardan', 'Hostel Warden'),
#         ('hostel_incharge', 'Hostel Incharge'),
#         ('librarian', 'Librarian'),
#         ('dean', 'Dean'),
#         ('vc', 'Vice Chancellor'),
#         ('admin', 'Admin'),  # 🔥 Added Admin as a faculty role

#     )
    
#     email = models.EmailField(unique=True)  # 🔥 Make email unique
#     role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
#     faculty_role = models.CharField(max_length=20, choices=FACULTY_ROLES, blank=True, null=True)

#     def save(self, *args, **kwargs):
#         if self.role != 'faculty':
#             self.faculty_role = None
#         super().save(*args, **kwargs)

#     def __str__(self):
#         return f"{self.username} ({self.get_role_display()}{' - ' + self.get_faculty_role_display() if self.faculty_role else ''})" 
    
    

