from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import default_storage
import json
from authentication.models import CustomUser
from django.core.serializers.json import DjangoJSONEncoder
from django.utils.timezone import now, timedelta
from complaint.models import Complaint,FacultyNotification
from notification.models import  Notification
from feedback.models import Feedback
from django.contrib.auth.decorators import login_required
from rest_framework.response import Response
from rest_framework import status


from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.request import Request

# Create complaint
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_complaint(request: Request):
    try:
        # Ensure JWT authentication
        auth = JWTAuthentication()
        user_auth_tuple = auth.authenticate(request)
        if user_auth_tuple is None:
            return JsonResponse({'status': 'error', 'error': 'Invalid or missing token'}, status=401)

        user = request.user

        # Extracting form data from request
        name = request.POST.get('name')
        title = request.POST.get('title')  # Matched frontend field
        description = request.POST.get('description')
        department = request.POST.get('department')
        session = request.POST.get('session')
        category = request.POST.get('category')
        date = request.POST.get('date') or now().strftime("%Y-%m-%d")
        file = request.FILES.get('file')
        app_type = request.POST.get('app_type')

        # Validate required fields
        if not all([name, title, description, department, session, category]):
            return JsonResponse({'status': 'error', 'error': 'All fields are required'}, status=400)

        # Assign complaint to the appropriate faculty member
        assigned_to = get_initial_assignee(category)
        print("Assigned to:", assigned_to)

        # Create complaint object
        complaint = Complaint.objects.create(
            user=user,
            name=name,
            title=title,
            description=description,
            department=department,
            session=session,
            category=category,
            assigned_to=assigned_to,
            date=date,
            app_type=app_type
        )

        # Handle file upload if provided
        if file:
            file_path = default_storage.save(f"media/complaints/{file.name}", file)
            complaint.attachment = file_path
            complaint.save()

        return JsonResponse({
            'status': 'success',
            'message': 'Complaint submitted successfully!',
            'notification': f'New complaint in {category} category'
        })

    except Exception as e:
        return JsonResponse({'status': 'error', 'error': str(e)}, status=500)


def get_student_complaints(request):
    """Fetch complaints submitted by the logged-in student."""
    user_id = request.GET.get("user_id")  # Get user_id from query params

    if not user_id:
        return JsonResponse({'status': 'error', 'message': 'User ID is missing'}, status=400)

    complaints = Complaint.objects.filter(user_id=user_id).values(
        'id', 'title', 'date', 'status', 'session'
    )

    if not complaints:
        return JsonResponse({'status': 'success', 'message': 'No complaints found for this user', 'complaints': []})

    return JsonResponse({'status': 'success', 'complaints': list(complaints)}, safe=False)

#get_complaints_by_role and app_type
@csrf_exempt
def get_complaints_by_role(request, role, app_type):
    """Fetch complaints assigned to a specific role (Batch Advisor, Chairman, VC, etc.)."""
    try:
        complaints = Complaint.objects.filter(role=role, app_type=app_type).values(
            'id', 'title', 'date', 'session', 'status'
        )
        
        if not complaints:
            return JsonResponse({
                'status': 'success', 
                'message': f'No {app_type} complaints found for {role} role.',
                'complaints': []
            })

        return JsonResponse({'status': 'success', 'complaints': list(complaints)}, safe=False, encoder=DjangoJSONEncoder)

    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

#update_status
@csrf_exempt
def update_status(request, complaint_id):
    """Update the status of a complaint and notify the student."""
    if request.method == 'PUT':
        try:
            data = json.loads(request.body)
            status_value = data.get('status')
            faculty_role = data.get('faculty_role')  # Get faculty role from request

            if not status_value or not faculty_role:
                return JsonResponse({'status': 'error', 'error': 'Status and role are required'}, status=400)

            # Get the complaint and its associated user
            complaint = get_object_or_404(Complaint, id=complaint_id)
            complaint.status = status_value
            complaint.save(update_fields=['status'])

            student = complaint.user  # Assuming Complaint model has a `user` field referring to the student
            title=complaint.title

            # Create notification message
            message = f"{faculty_role.replace('_', ' ').title()} has changed the status of your application title {title} to {status_value}."

            # Check if a notification already exists for this user_id
            notification = Notification.objects.filter(user=student).first()

            if notification:
                # Update existing notification
                notification.message = message
                notification.is_read = False  # Mark as unread
                notification.save()
                response_msg = "Status updated and existing notification updated"
            else:
                # Create new notification
                Notification.objects.create(user=student,role=faculty_role, message=message)
                response_msg = "Status updated and new notification created"

            return JsonResponse({'status': 'success', 'message': response_msg})

        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'error': 'Invalid JSON format'}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'error', 'error': str(e)}, status=500)

    return JsonResponse({'status': 'error', 'error': 'Invalid request method'}, status=405)


#escalate_complaints 
@csrf_exempt
def escalate_complaints(request):
    """Escalate complaints that have been pending for more than 300 seconds (5 minutes)."""
    escalation_timeframe = timedelta(seconds=30)  # 5 minutes

    complaints = Complaint.objects.filter(status='Pending')

    escalated_count = 0
    for complaint in complaints:
        if now() - complaint.created_at > escalation_timeframe:
            complaint.escalate()
            escalated_count += 1

    if escalated_count > 0:
        return JsonResponse({
            'status': 'success',
            'notification': f'Escalation process completed. {escalated_count} complaints escalated.',
        })
    
    return JsonResponse({
        'status': 'not_success',
        'message': 'No complaints needed escalation'
    })

# def escalate_complaints(request):
#     """Escalate complaints that have been pending for more than 300 seconds (5 minutes)."""
#     escalation_timeframe = timedelta(seconds=30)  # 5 minutes

#     complaints = Complaint.objects.filter(status='Pending')

#     escalated_count = 0
#     for complaint in complaints:
#         if now() - complaint.created_at > escalation_timeframe:
#             complaint.escalate()
#             escalated_count += 1

#     return JsonResponse({
#         'notification': f'Escalation process completed. {escalated_count} complaints escalated.',
#         'message': 'No complaints needed escalation' if escalated_count == 0 else None
#     })

#get_initial_assignee
def get_initial_assignee(category):
    """Helper function to determine the initial assignee based on the category."""
    role_mapping = {
        'Hostel': 'hostel_warden',
        'Department': 'batch_advisor',
        'Library': 'librarian',
        'Others': 'dean',
    }
    
    role = role_mapping.get(category, 'dean')
    return CustomUser.objects.filter(groups__name=role).first()

#delete_complaint
@csrf_exempt
def delete_complaint(request, complaint_id):
    """Delete a complaint."""
    if request.method == 'DELETE':
        try:
            complaint = get_object_or_404(Complaint, id=complaint_id)
            complaint.delete()
            return JsonResponse({'status': 'success', 'message': 'Complaint deleted successfully'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'error': str(e)}, status=500)
    return JsonResponse({'status': 'error', 'error': 'Invalid request method'}, status=405)

#get_all_complaints_by_role 
def get_all_complaints_by_role(request, role):
    """Fetch complaints assigned to a specific role (Batch Advisor, Chairman, VC, etc.)."""
    try:
        complaints = Complaint.objects.filter(role=role).all()

        if not complaints.exists():
            return JsonResponse({
                'status': 'success', 
                'message': f'No complaints found for {role} role.',
                'complaints': []
            })

        complaints_data = list(complaints.values('id', 'title', 'date', 'session', 'status'))
        return JsonResponse({'status': 'success', 'complaints': complaints_data}, safe=False, encoder=DjangoJSONEncoder)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

#Fetch complaints assigned to a specific app_type and return total count
@csrf_exempt
def count_all_complaints_by_role(request, app_type):
    """Fetch complaints assigned to a specific app_type and return total count."""
    try:
        complaints_queryset = Complaint.objects.filter(app_type=app_type)
        complaint_count = complaints_queryset.count()

        return JsonResponse({
            'status': 'success',
            'total_complaints': complaint_count,
            'message': f'No {app_type} complaints found' if complaint_count == 0 else None
        }, safe=False)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    
def complaint_stats(request):
    """Fetch complaints submitted by the logged-in student along with statistics."""
    user_id = request.GET.get("user_id")

    if not user_id:
        return JsonResponse({"status": "error", "message": "User ID is required"}, status=400)
    
    try:
        total_applications = Complaint.objects.filter(user_id=user_id).count()
        resolved_applications = Complaint.objects.filter(user_id=user_id, status="Resolved").count()
        
        if total_applications == 0:
            return JsonResponse({
                "status": "success",
                "message": "No applications found for this user",
                "total_applications": 0,
                "resolved_applications": 0
            })
        
        return JsonResponse({
            "status": "success",
            "total_applications": total_applications,
            "resolved_applications": resolved_applications,
        }, safe=False)
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)

def complaint_faculty_stats(request):
    """Fetch complaints submitted by the logged-in student along with statistics."""
    faculty_role = request.GET.get("faculty_role")
    if not faculty_role:
        return JsonResponse({"status": "error", "message": "Faculty role is required"}, status=400)
    
    try:
        total_applications = Complaint.objects.filter(role=faculty_role).count()
        resolved_applications = Complaint.objects.filter(role=faculty_role, status="Resolved").count()
        total_complaint = Complaint.objects.filter(role=faculty_role,app_type='Complaint').count()
        resolved_complaint = Complaint.objects.filter(role=faculty_role,app_type='Complaint', status="Resolved").count()
        total_request = Complaint.objects.filter(role=faculty_role,app_type='Request').count()
        resolved_request = Complaint.objects.filter(role=faculty_role,app_type='Request', status="Resolved").count()
        
        if total_applications == 0:
            return JsonResponse({
                "status": "success",
                "message": "No applications found for this faculty role",
                "total_applications": 0,
                "resolved_applications": 0,
                "total_complaint": 0,
                "resolved_complaint": 0,
                "total_request": 0,
                "resolved_request": 0
            })
        
        return JsonResponse({
            "status": "success",
            "total_applications": total_applications,
            "resolved_applications": resolved_applications,
            "total_complaint": total_complaint,
            "resolved_complaint": resolved_complaint,
            "total_request": total_request,
            "resolved_request": resolved_request, 
        }, safe=False)
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)
    
#Admin All Functions
def admin_get_all_complaints(request,app_type):
    """Fetch complaints assigned to a specific role (Batch Advisor, Chairman, VC, etc.)."""
    try:
        complaints = Complaint.objects.filter(app_type=app_type).all()
        
        if not complaints.exists():
            return JsonResponse({
                'status': 'success', 
                'message': f'No {app_type} complaints found.',
                'complaints': []
            })

        complaints_data = list(complaints.values('id', 'title', 'date', 'session', 'status'))
        return JsonResponse({'status': 'success', 'complaints': complaints_data}, safe=False, encoder=DjangoJSONEncoder)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

def admin_get_all_feedback(request, feedback_type):
    """Fetch complaints assigned to a specific role (Batch Advisor, Chairman, VC, etc.)."""
    try:
        feedbacks = Feedback.objects.filter(type=feedback_type)
        
        if not feedbacks.exists():
            return JsonResponse({
                'status': 'success', 
                'message': f'No {feedback_type} feedback found.',
                'feedback': []
            })

        feedbacks_data = list(feedbacks.values('id', 'name', 'feedback_type', 'message','type'))
        return JsonResponse({'status': 'success', 'feedback': feedbacks_data}, encoder=DjangoJSONEncoder)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

def complaint_admin_stats(request):
    """Fetch complaints submitted by the logged-in student along with statistics."""   
    try:
        total_application_request = Complaint.objects.filter(app_type="Complaint").count()
        total_request_resolved_application = Complaint.objects.filter(status="Resolved").count()
        total_application_complaint = Complaint.objects.filter(app_type="Request").count()
        total_complaint_resolved_application = Complaint.objects.filter(status="Resolved").count()
        
        if total_application_request == 0 and total_application_complaint == 0:
            return JsonResponse({
                "status": "success",
                "message": "No applications found in the system",
                "total_application_request": 0,
                "total_request_resolved_application": 0,
                "total_application_complaint": 0,
                "total_complaint_resolved_application": 0
            })
        
        return JsonResponse({
            "status": "success",
            "total_application_request": total_application_request,
            "total_request_resolved_application": total_request_resolved_application,
            "total_application_complaint": total_application_complaint,
            "total_complaint_resolved_application": total_complaint_resolved_application,
        }, safe=False)
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)
    
def admin_get_all_complaints_by_app_type(request, app_type):
    """Fetch complaints assigned to a specific role (Batch Advisor, Chairman, VC, etc.)."""
    try:
        total_app = Complaint.objects.filter(app_type=app_type).count()
        resolved_app = Complaint.objects.filter(app_type=app_type, status='Resolved').count()

        if total_app == 0:
            return JsonResponse({
                'status': 'success', 
                'message': f'No {app_type} applications found',
                'total_app': 0,
                'resolved_app': 0
            })

        return JsonResponse({
            'status': 'success', 
            'total_app': total_app, 
            'resolved_app': resolved_app
        }, safe=False, encoder=DjangoJSONEncoder)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    
def admin_get_all_feedback_count(request):
    """Fetch complaints assigned to a specific role (Batch Advisor, Chairman, VC, etc.)."""
    try:
        feedbacks_count = Feedback.objects.count()

        return JsonResponse({
            'status': 'success', 
            'feedbacks': feedbacks_count,
            'message': 'No feedback found' if feedbacks_count == 0 else None
        }, encoder=DjangoJSONEncoder)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    
def get_application(request, id):
    try:
        application = Complaint.objects.get(id=id)
        data = {
            "status": "success",
            "id": application.id,
            "title": application.title,
            "role": application.role,
            "date": application.date.strftime("%Y-%m-%d"),
            "subject": application.title,
            "content": application.description,
            "student_name": application.name,
            "department": application.department,
            "session": application.session
        }
        return JsonResponse(data)
    except Complaint.DoesNotExist:
        return JsonResponse({
            "status": "error",
            "message": "Application not found"
        }, status=404)
        
        
        
        
@api_view(['GET'])
def get_messages(request, faculty_role):
    notifications = FacultyNotification.objects.filter(role=faculty_role).values('complaint_id', 'message')
    return Response({"notifications": list(notifications)}, status=status.HTTP_200_OK)


@api_view(['DELETE'])
def delete_notifications_by_complaint(request, faculty_role):
    try:
        # complaint = Complaint.objects.get(id=complaint_id)
        deleted_count, _ = FacultyNotification.objects.filter( role=faculty_role).delete()
        if deleted_count == 0:
            return Response({"message": "No notifications found for this complaint."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"message": f"{deleted_count} notification(s) deleted."}, status=status.HTTP_200_OK)
    except Complaint.DoesNotExist:
        return Response({"error": "Complaint not found."}, status=status.HTTP_404_NOT_FOUND)