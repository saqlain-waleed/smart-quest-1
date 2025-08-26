from django.urls import path
from .views import feedback_view

urlpatterns = [
    path("create/", feedback_view, name="feedback"),

]