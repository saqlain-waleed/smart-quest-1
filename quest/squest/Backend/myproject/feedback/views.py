from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Feedback
from django.core import serializers

@csrf_exempt  # Temporarily disable CSRF for testing; use proper CSRF handling in production
def feedback_view(request):
    if request.method == "POST":
        try:
            # Parse JSON data from the request body
            data = json.loads(request.body)
            name = data.get("name")
            email = data.get("email")
            feedback_type = data.get("feedback_type")
            message = data.get("message")

            # Validate required fields
            if not name or not email or not message:
                return JsonResponse({"error": "All fields are required"}, status=400)

            # Create and save the feedback
            Feedback.objects.create(
                name=name,
                email=email,
                feedback_type=feedback_type,
                message=message
            )
            return JsonResponse(
                {
                   "message": "Feedback submitted successfully",
                   'notification': f'New feedback {feedback_type} is  sent'
                }, status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON data"}, status=400)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method"}, status=405)


@csrf_exempt
def get_all_feedback(request):
    if request.method == "GET":
        try:
            # Fetch all feedback entries from the database
            feedback_entries = Feedback.objects.all().order_by("-created_at")  # Order by latest first
            # Serialize the queryset to JSON
            feedback_data = serializers.serialize("json", feedback_entries)
            return JsonResponse({"feedback": feedback_data}, status=200, safe=False)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "Invalid request method"}, status=405)