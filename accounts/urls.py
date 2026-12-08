from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("signup/", views.signup_view, name="signup"),

    path("api/logout/", views.JWTLogoutAPIView.as_view(), name="api_logout"),
    path("api/sessions/", views.ActiveSessionsAPIView.as_view(), name="active_sessions"),
    path("api/sessions/revoke/", views.RevokeSessionAPIView.as_view(), name="revoke_session"),
    path("api/sessions/revoke-all/", views.RevokeAllSessionsAPIView.as_view(), name="revoke-all-sessions"),
]