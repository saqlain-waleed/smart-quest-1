from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from .models import Notification
from django.contrib.auth import get_user_model
from django.views.decorators.csrf import csrf_exempt



User = get_user_model()

def get_user_notifications(request, user_id):
    user = get_object_or_404(User, id=user_id)
    messages = list(Notification.objects.filter(user=user).values_list('message', flat=True))

    if messages:
        return JsonResponse({'status': 'success', 'messages': messages})
    else:
        return JsonResponse({'status': 'no_notifications', 'messages': []})

@csrf_exempt
def delete_notification(request, user_id):
    # Retrieve the user object based on user_id
    # print(user_id)
    user = get_object_or_404(User, id=user_id)
    
    # Delete all notifications for this user
    deleted_count, _ = Notification.objects.filter(user=user).delete()
    
    if deleted_count > 0:
        return JsonResponse({'message': f'{deleted_count} notifications deleted successfully'})
    else:
        return JsonResponse({'message': 'No notifications found to delete'}, status=404)

