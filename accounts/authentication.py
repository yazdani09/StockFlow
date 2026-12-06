from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .models import UserSession

class CustomJWTAuthentication(JWTAuthentication):

    def authenticate(self, request):
        result = super().authenticate(request)

        if result is None:
            return None

        user, validated_token = result

        session_id = validated_token.get("session_id")

        if not session_id:
            raise AuthenticationFailed("Session ID missing")

        try:
            user_session = UserSession.objects.get(
                session_id=session_id,
                user=user,
                is_active=True
            )
        except UserSession.DoesNotExist:
            raise AuthenticationFailed("Session is invalid or expired")

        return user, validated_token    