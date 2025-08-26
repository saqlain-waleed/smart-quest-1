from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Complaint
from .event_handlers import some_event_handler  # Import the function

@receiver(post_save, sender=Complaint)
def complaint_saved(sender, instance, created, **kwargs):
    if not created:  # Only trigger on update
        some_event_handler(instance)  # Call the function dynamically
