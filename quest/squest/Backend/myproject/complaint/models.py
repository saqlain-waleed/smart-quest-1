from django.db import models
from django.utils.timezone import now
from facultyRole.models import Faculty
from django.conf import settings
from django.core.exceptions import ValidationError
from datetime import timedelta
from django.utils import timezone
import os


class FacultyNotification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='faculty_notifications')
    complaint = models.ForeignKey('Complaint', on_delete=models.CASCADE, related_name='notifications')
    role = models.CharField(max_length=100)  # e.g., "batch_advisor"
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"FacultyNotification for {self.user.username} - {self.role}"


class Complaint(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Responded', 'Responded'),
        ('Resolved', 'Resolved'),
        ('Rejected', 'Rejected'),
    ]

    ROLE_CHOICES = [
        ('hostel_wardan', 'Hostel Wardan'),
        ('hostel_incharge', 'Hostel Incharge'),
        ('batch_advisor', 'Batch Advisor'),
        ('librarian', 'Librarian'),
        ('dean', 'Dean'),
        ('chairman', 'Chairman'),
        ('vc', 'Vice Chancellor'),
    ]

    ROLE_MAPPING = {
        "Hostel": "hostel_wardan",
        "Acadamic": "batch_advisor",
        "Library": "librarian",
        "Others": "dean",
    }

    ESCALATION_HIERARCHY = {
        "batch_advisor": "chairman",
        "chairman": "vc",
        "hostel_wardan": "hostel_incharge",
        "hostel_incharge":"vc",
        "librarian": "vc",
        "dean": "vc",
    }

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='complaints')
    name = models.CharField(max_length=255)
    title = models.CharField(max_length=255)
    description = models.TextField()
    department = models.CharField(max_length=100)
    session = models.CharField(max_length=20)
    category = models.CharField(max_length=100)
    date = models.DateField(default=now)
    attachment = models.FileField(upload_to='complaints/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    app_type = models.CharField(max_length=50, blank=True, null=True)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, blank=True, null=True)
    assigned_to = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, blank=True)
    last_escalated = models.DateTimeField(null=True, blank=True)
    last_status_change = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.title} - {self.name} ({self.status})"

    def clean(self):
        if not self.user_id:
            raise ValidationError("Complaint must be associated with a user")
        if self.attachment:
            ext = os.path.splitext(self.attachment.name)[1].lower()
            if ext not in ['.jpg', '.jpeg', '.png']:
                raise ValidationError('Only JPG, JPEG, or PNG files are allowed.')

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        self.full_clean()

        if not self.role:
            self.role = self.ROLE_MAPPING.get(self.category, "dean")

        if not self.assigned_to and self.role:
            self.assigned_to = Faculty.objects.filter(role=self.role).first()

        if self.pk:
            original = Complaint.objects.get(pk=self.pk)
            if original.status != self.status:
                self.last_status_change = timezone.now()
        else:
            self.last_status_change = timezone.now()

        super().save(*args, **kwargs)

        if is_new:
            message = f"{self.name} has submitted a new complaint '{self.title}' to {self.role.replace('_', ' ').title()}."
            notification_qs = FacultyNotification.objects.filter(
                user=self.user,
                role=self.role
            )

            if notification_qs.exists():
                notification = notification_qs.first()
                notification.complaint = self
                notification.message = message
                notification.is_read = False
                notification.created_at = timezone.now()
                notification.save()
            else:
                FacultyNotification.objects.create(
                    user=self.user,
                    complaint=self,
                    role=self.role,
                    message=message
                )

    def should_escalate(self):
        if not self.last_escalated:
            return True
        return timezone.now() >= self.last_escalated + timedelta(minutes=1)

    def escalate(self):
        if self.status in ['Resolved', 'Rejected']:
            print("Cannot escalate resolved or rejected complaints")
            return False

        if not self.role:
            self.role = self.ROLE_MAPPING.get(self.category, "dean")

        if not self.should_escalate():
            print(f"Complaint needs to wait at {self.role} level before escalation")
            return False

        next_role = self.ESCALATION_HIERARCHY.get(self.role)

        if next_role:
            new_assignee = Faculty.objects.filter(role=next_role).first()
            if new_assignee:
                old_role = self.role
                self.assigned_to = new_assignee
                self.role = next_role
                self.status = "Pending"
                self.last_escalated = timezone.now()
                self.save()

                message = f"{self.name}'s complaint '{self.title}' has been escalated from {old_role.replace('_', ' ').title()} to {next_role.replace('_', ' ').title()}."

                notification_qs = FacultyNotification.objects.filter(
                    user=self.user,
                    role=self.role
                )

                if notification_qs.exists():
                    notification = notification_qs.first()
                    notification.complaint = self
                    notification.message = message
                    notification.is_read = False
                    notification.created_at = timezone.now()
                    notification.save()
                else:
                    FacultyNotification.objects.create(
                        user=self.user,
                        complaint=self,
                        role=self.role,
                        message=message
                    )

                print(f"Complaint escalated from {old_role} to {next_role}")
                return True
            else:
                print(f"Warning: No faculty found for role {next_role}")
                return False
        else:
            print("Complaint is already at highest escalation level (VC)")
            return False


# from django.db import models
# from django.utils.timezone import now
# from facultyRole.models import Faculty
# from django.conf import settings
# from django.core.exceptions import ValidationError
# import os
# from datetime import timedelta
# from django.utils import timezone

# class Complaint(models.Model):
#     CATEGORY_CHOICES = [
#         ('Hostel', 'Hostel'),
#         ('Acadamic', 'Acadamic'),
#         ('Library', 'Library'),
#         ('Others', 'Others'),
#     ]

#     STATUS_CHOICES = [
#         ('Pending', 'Pending'),
#         ('Responded', 'Responded'),
#         ('Resolved', 'Resolved'),
#         ('Rejected', 'Rejected'),
#     ]

#     ESCALATION_HIERARCHY = {
#         "batch_advisor": "chairman",
#         "chairman": "vc",
#         "hostel_wardan": "vc",
#         "librarian": "vc",
#         "dean": "vc",
#     }

#     ROLE_MAPPING = {
#         "Hostel": "hostel_wardan",
#         "Acadamic": "batch_advisor",
#         "Library": "librarian",
#         "Others": "dean",
#     }

#     # Fields in the model
#     user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='complaints')
#     name = models.CharField(max_length=255)
#     title = models.CharField(max_length=255)
#     description = models.TextField()
#     department = models.CharField(max_length=100)
#     session = models.CharField(max_length=20)
#     category = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
#     date = models.DateField(default=now)
#     attachment = models.FileField(upload_to='complaints/', blank=True, null=True)
#     status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     app_type = models.CharField(max_length=50, blank=True, null=True)
#     role = models.CharField(max_length=50, blank=True, null=True)
#     assigned_to = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, blank=True)
#     last_escalated = models.DateTimeField(null=True, blank=True)
#     last_status_change = models.DateTimeField(null=True, blank=True)  # Track when status was last changed

#     def __str__(self):
#         return f"{self.title} - {self.name} ({self.status})"

#     def clean(self):
#         """Validate the model before saving"""
#         if not self.user_id:
#             raise ValidationError("Complaint must be associated with a user")
        
#         if self.attachment:
#             ext = os.path.splitext(self.attachment.name)[1].lower()
#             valid_extensions = ['.jpg', '.jpeg', '.png']
#             if ext not in valid_extensions:
#                 raise ValidationError('Unsupported file extension. Please upload JPG, JPEG, or PNG files.')

#     def save(self, *args, **kwargs):
#         """Auto-assign based on category if not already assigned."""
#         self.full_clean()
        
#         # Set initial role based on category if not set
#         if not self.role:
#             self.role = self.ROLE_MAPPING.get(self.category, "dean")

#         # Assign to appropriate faculty if not assigned
#         if not self.assigned_to and self.role:
#             self.assigned_to = Faculty.objects.filter(role=self.role).first()

#         # Track status changes
#         if self.pk:  # Only for existing instances
#             original = Complaint.objects.get(pk=self.pk)
#             if original.status != self.status:
#                 self.last_status_change = timezone.now()
#         else:
#             self.last_status_change = timezone.now()

#         super().save(*args, **kwargs)

#     def should_escalate(self):
#         """
#         Check if the complaint should be escalated based on time.
#         Now enforces 1-minute wait at every level.
#         """
#         if not self.last_escalated:
#             return True
            
#         # For all levels, wait at least 1 minute before escalating
#         return timezone.now() >= self.last_escalated + timedelta(minutes=1)

#     def escalate(self):
#         """
#         Escalate the complaint to the next role in hierarchy if unresolved.
#         Now enforces 1-minute wait at every level before escalation.
#         """
#         if self.status in ['Resolved', 'Rejected']:
#             print("Cannot escalate resolved or rejected complaints")
#             return False

#         if not self.role:
#             self.role = self.ROLE_MAPPING.get(self.category, "dean")
        
#         # Check if the complaint should be escalated based on time
#         if not self.should_escalate():
#             print(f"Complaint needs to wait at {self.role} level before escalation")
#             return False
            
#         next_role = self.ESCALATION_HIERARCHY.get(self.role)
        
#         if next_role:
#             new_assignee = Faculty.objects.filter(role=next_role).first()
            
#             if new_assignee:
#                 self.assigned_to = new_assignee
#                 self.role = next_role
#                 self.status = "Pending"
#                 self.last_escalated = timezone.now()
#                 self.save()
#                 print(f"Complaint escalated from {self.role} to {next_role}")
#                 return True
#             else:
#                 print(f"Warning: No faculty found for role {next_role}")
#                 return False
#         else:
#             print("Complaint is already at highest escalation level (VC)")
#             return False

    # def check_for_auto_escalation(self):
    #     """
    #     Method to be called periodically (e.g., via cron job) to auto-escalate complaints
    #     that have been pending for more than the required time.
    #     """
    #     if self.status == 'Pending' and self.should_escalate():
    #         return self.escalate()
    #     return False