from django.urls import path
from .views import (
    create_complaint, update_status, get_complaints_by_role,get_student_complaints,complaint_stats,
    escalate_complaints,delete_complaint,get_all_complaints_by_role,count_all_complaints_by_role,
    complaint_faculty_stats, admin_get_all_complaints,complaint_admin_stats,admin_get_all_complaints_by_app_type,
    admin_get_all_feedback,admin_get_all_feedback_count,get_application,get_messages,delete_notifications_by_complaint
)

urlpatterns = [
    
        #Faculty User Urls
    path('update_status/<int:complaint_id>/', update_status, name='update_status'), # Status change Url
    path('delete_application/<int:complaint_id>/', delete_complaint, name='delete_complaint'), # Delete Url
    path('get_complaints_by_role/<str:role>/<str:app_type>/', get_complaints_by_role, name='get_complaints_by_role'), # get_complaints_by_role Type and  Url
    path('get_all_complaints_by_role/<str:role>/', get_all_complaints_by_role, name='get_all_complaints_by_role'), # get_all_complaints_by_role Url
    path('count_get_all_complaints_by_role/<str:app_type>/', count_all_complaints_by_role, name='count_get_all_complaints_by_role'), # count_all_complaints_by_role Url
    path('complaint_faculty_stats/', complaint_faculty_stats, name='complaint_faculty_stats'), # get_all_complaints_by_role Url


        #Student User Urls 
    path('create/', create_complaint, name='create_complaint'), # Store Application Data Urls 
    path('student/', get_student_complaints, name='get_student_complaints'), #Get Student Record Url
    path('stats/', complaint_stats, name="complaint-stats"),

    
    
       #Escalate Url
    path('complaints/escalate/', escalate_complaints, name='escalate_complaints'),   # Escalate Application Call Url

    
    
     #Admin User Urls 
    path('admin/admin_get_all_complaints/<str:app_type>/', admin_get_all_complaints, name='admin_get_all_complaints'), # count_all_complaints_by_role Url
    path('admin/admin_get_all_complaints/', complaint_admin_stats, name='complaint_admin_stats'), # count_all_complaints_by_role Url
    path('admin/admin_get_all_complaints_by_app_type/<str:app_type>/', admin_get_all_complaints_by_app_type, name='admin_get_all_complaints_by_app_type'), # count_all_complaints_by_role Url
    path('admin/admin_get_all_feedback/<str:feedback_type>/', admin_get_all_feedback, name=' admin_get_all_feedback'), # count_all_complaints_by_role Url
    path('admin/admin_get_all_feedback_count/', admin_get_all_feedback_count, name='admin_get_all_feedback_count'), # count_all_complaints_by_role Url

    #Get Application  Urls
    path('get_application/<int:id>/', get_application, name='get_application'),
    
    
    #Get Faculty Notification
    path('messages/get/<str:faculty_role>/', get_messages, name='get_messages'),
    path('faculty-notifications/delete/<str:faculty_role>/', delete_notifications_by_complaint, name='delete_notifications_by_complaint'),

]

