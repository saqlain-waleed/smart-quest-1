from django.db import models

class Faculty(models.Model):
    ROLE_CHOICES = [
        ("batch_advisor", "Batch Advisor"),
        ("chairman", "Chairman"),
        ("vc", "Vice Chancellor"),
        ("hostel_warden", "Hostel Warden"),
        ("hostel_incharge", "Hostel Incharge"),
        ("librarian", "Librarian"),
        ("dean", "Dean"),
    ]

    name = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    
    def __str__(self):
        return f"{self.name} ({self.role})"
