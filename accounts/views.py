from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group


from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import CustomTokenObtainPairSerializer, CustomTokenRefreshSerializer
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import UserSession
from .authentication import CustomJWTAuthentication



def login_view(request):

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("product_list")
        else:
            messages.error(request, "Invalid username or password.")


    return render(request, "accounts/login.html")

def logout_view(request):

    logout(request)
    messages.success(request, "You have been logged out successfully")
    return redirect("login")


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("product_list")
    
    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()

            viewer_group = Group.objects.get(name = "Viewer")
            user.groups.add(viewer_group)

            messages.success(request, "Account created successfully! Please log in.")

            return redirect("login")
    else:
        form = UserCreationForm()
        
    return render(request, "accounts/signup.html", {"form":form})


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

class CustomTokenRefreshView(TokenRefreshView):
    serializer_class = CustomTokenRefreshSerializer


# api logout view which ends the session of the user and blacklists the refresh token

class JWTLogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [CustomJWTAuthentication]

    def post(self, request):
        session_id = request.auth.get("session_id")

        updated = UserSession.objects.filter(
            session_id=session_id,
            user=request.user,
            is_active=True
        ).update(is_active=False)
        
        return Response(
            {"detail": "Successfully logged out."},
            status=status.HTTP_200_OK
        )

# session management view to get all the active sessions of the user and allow them to logout from any session

class ActiveSessionsAPIView(APIView):

    permission_classes = [IsAuthenticated]
    authentication_classes = [CustomJWTAuthentication]

    def get(self, request):
        current_session = request.auth.get("session_id")

        sessions = UserSession.objects.filter(
            user = request.user,
            is_active = True
        ).values("session_id", "created_at")

        for session in sessions:
            session["is_current"] = (
                str(session["session_id"]) == current_session
            )
            
        return Response(sessions)
    
# api view to revoke a session by the user by sending the session id in the request body

class RevokeSessionAPIView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [CustomJWTAuthentication]

    def post(self, request):
        session_id = request.data.get("session_id")  #session_id which user sends in the request body
        if not session_id:
            return Response(
                {"detail": "Session ID is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        session = UserSession.objects.filter(
            session_id = session_id, 
            user=request.user,
            is_active=True
        )

        if not session.exists():
            return Response(
                {"detail": "Session not found or already inactive."},
                status=status.HTTP_404_NOT_FOUND
            )
        
# comparing requested session with current session for the user to check if the session being revoked is the current session or not

        current_session = request.auth.get("session_id")
        is_current = str(session_id) == current_session

# if session exists then it will update the is_active field to false and make the session inactive
        session.update(is_active=False)

        if is_current:
            return Response(
                {"detail": "You have revoked your current session. Please log in again."},
                status=status.HTTP_200_OK
            )
        return Response(
            {"detail": "Session revoked successfully."},
            status=status.HTTP_200_OK
        )

# this api will allow users to logout from every device at once

class RevokeAllSessionsAPIView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [CustomJWTAuthentication]

    def post(self, request):
        UserSession.objects.filter(
            user = request.user,
            is_active = True
        ).update(is_active = False)

        return Response(
            {"detail": "Successfully logged out from all devices."},
            status=status.HTTP_200_OK
        )
















