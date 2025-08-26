from .utils import send_custom_email  # Import your email function

def some_event_handler(complaint):
    """Handles sending an email when a complaint is updated."""
    send_custom_email(
        subject="Complaint Update",
        message=f"Your complaint with ID {complaint.id} has been reviewed and updated.",
        recipient_list=[complaint.user.email]  # Assuming Complaint has a ForeignKey to User
    )





























# def get_initial_assignee(category):
#     """
#     Determines the initial faculty member to assign the complaint to based on the category.
#     """
#     category_mapping = {
#         "Hostel": "batchadviser",
#         "Department": "hostelwarden",
#         "Library": "librarian",
#         "Others": "dean",
#     }

#     role = category_mapping.get(category, "dean")  # Default to Campus Coordinator if category not found

#     # Fetch the faculty member assigned to the role
#     faculty_member = Faculty.objects.filter(role=role).first()

#     return faculty_member if faculty_member else None  # Return None if no faculty is found
