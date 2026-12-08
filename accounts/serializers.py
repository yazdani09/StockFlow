from rest_framework_simplejwt.serializers import TokenObtainPairSerializer, TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from .models import UserSession
from rest_framework.exceptions import AuthenticationFailed



class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        user_session = UserSession.objects.create(user=user)

        token["session_id"] = str(user_session.session_id)
        
        return token


class CustomTokenRefreshSerializer(TokenRefreshSerializer):

    def validate(self, attrs):

        refresh_token = RefreshToken(attrs["refresh"])
        session_id = refresh_token.get("session_id")
        user_id = refresh_token.get("user_id")

        try: 
            user_session = UserSession.objects.get(
                session_id=session_id,
                user_id=user_id,
                is_active = True
            )
        except UserSession.DoesNotExist:
            raise AuthenticationFailed("Session is invalid or expired")

        return super().validate(attrs)

        

        


