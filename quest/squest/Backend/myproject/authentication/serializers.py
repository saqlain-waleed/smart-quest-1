from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.sites.shortcuts import get_current_site
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.template.loader import render_to_string
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.template.loader import render_to_string
# from .models import User  # Adjust if needed

User = get_user_model()

class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'role', 'faculty_role']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        request = self.context.get('request')

        user = User(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            role=validated_data.get('role', 'student'),
            faculty_role=validated_data.get('faculty_role', None),
            is_active=False
        )
        user.set_password(validated_data['password'])
        user.save()

        # Email Activation Setup
        current_site = get_current_site(request)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        activation_link = f"http://localhost:8000/api/auth/activate/{uid}/{token}/"  # for local development


        subject = 'Activate Your Account'
        message = render_to_string('activate_email.html', {
            'user': user,
            'activation_link': activation_link,
        })

        try:
            send_mail(
                subject,
                message,
                'profdeveloperengineer@gmail.com',  # Must match EMAIL_HOST_USER
                [user.email],
                fail_silently=False,
                html_message=message  # Optional: for HTML template support
            )
            print('email send successful')
        except Exception as e:
            print(f"Email sending failed: {e}")

        return user






# class CustomUserSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = User
#         fields = ['id', 'username', 'email', 'password', 'role', 'faculty_role']
#         extra_kwargs = {'password': {'write_only': True}}

#     def create(self, validated_data):
#         user = User(
#             username=validated_data['username'],
#             email=validated_data.get('email', ''),
#             role=validated_data.get('role', 'student'),
#             faculty_role=validated_data.get('faculty_role', None)
#         )
#         user.set_password(validated_data['password'])
#         user.save()
#         return user
# from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
# from rest_framework import serializers
# from django.contrib.auth import get_user_model
# from django.contrib.auth.models import User  # Import User model


# from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
# from rest_framework import serializers
# from django.contrib.auth import get_user_model

# class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
#     # Define email and password fields
#     email = serializers.EmailField()
#     password = serializers.CharField(write_only=True)

#     def validate(self, attrs):
#         email = attrs.get("email")
#         password = attrs.get("password")

#         # Attempt to fetch the user by email
#         try:
#             user = get_user_model().objects.get(email=email)
#         except get_user_model().DoesNotExist:
#             raise serializers.ValidationError("User with this email does not exist.")

#         # Check if the provided password matches the stored password
#         if not user.check_password(password):
#             raise serializers.ValidationError("Invalid credentials.")

#         # Assign the valid user to self.user (required by the parent class)
#         self.user = user

#         # Call the parent class's validate method to generate the tokens
#         data = super().validate({
#             "username": user.username,
#             "password": password
#         })

#         # Add custom fields to the token response
#         data.update({
#             "id": user.id,
#             "username": user.username,
#             "email": user.email,
#             "role": user.role,  # Ensure the User model has this field
#             "faculty_role": user.faculty_role,  # Ensure this field exists in your User model
#             "date_joined": user.date_joined,
#         })

#         return data

#Login User Code

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import authenticate
from rest_framework import serializers

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = 'email'  # Override to use email as the login field

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            user = authenticate(request=self.context.get('request'), email=email, password=password)
            if not user:
                raise serializers.ValidationError('Invalid email or password')
        else:
            raise serializers.ValidationError('Email and password are required')

        self.user = user
        data = super().validate(attrs)

        # Add custom fields
        data.update({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role,
            'faculty_role': user.faculty_role,
            'refresh': data['refresh'],
            'access': data['access'],
            'date_joined': user.date_joined
        })

        return data

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        token['role'] = user.role
        token['email'] = user.email
        token['faculty_role'] = user.faculty_role
        return token


# class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
#     @classmethod
#     def get_token(cls, user):
#         token = super().get_token(user)
#         token['username'] = user.username
#         token['role'] = user.role
#         token['email'] = user.email
#         token['faculty_role'] = user.faculty_role
#         return token

#     def validate(self, attrs):
#         data = super().validate(attrs)
#         user = self.user
        
#         # Add custom fields
#         data.update({
#             'id': user.id,
#             'username': user.username,
#             'email': user.email,
#             'role': user.role,
#             'faculty_role': user.faculty_role,
#             'refresh': data['refresh'],
#             'access': data['access'],
#             'date_joined':user.date_joined
#         })
#         return data


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("User with this email does not exist.")
        return value


class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()
    new_password = serializers.CharField(write_only=True, min_length=6)

    def validate_email(self, value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("User with this email does not exist.")
        return value


from rest_framework import serializers

class PasswordSetSerializer(serializers.Serializer):
    email = serializers.EmailField()
    new_password = serializers.CharField(write_only=True)

    def validate_email(self, value):
        # Check if the email exists in the system
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("User with this email does not exist.")
        return value

    def save(self, user):
        # Set and save the new password
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user


