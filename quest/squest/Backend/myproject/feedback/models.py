from django.db import models

class Feedback(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    feedback_type = models.CharField(max_length=100)  # Removed choices
    message = models.TextField()
    type = models.CharField(max_length=50, default='feedback')

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.feedback_type}"
  