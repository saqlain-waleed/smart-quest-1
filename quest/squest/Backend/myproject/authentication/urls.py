from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import RegisterView, SetPasswordView, ActivateUserView, CustomTokenObtainPairView, ProfileView,PasswordResetRequestView, PasswordResetView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', CustomTokenObtainPairView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('verify-email/', PasswordResetRequestView.as_view(), name='password-reset-request'),
    path('reset-password/', PasswordResetView.as_view(), name='password-reset-confirm'),
    path('reset-password/set/', SetPasswordView.as_view(), name='set-new-password'),
    path('activate/<uid>/<token>/', ActivateUserView.as_view(), name='activate'),

]

