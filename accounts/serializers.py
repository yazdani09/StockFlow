from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import UserSession



class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        user_session = UserSession.objects.create(user=user)

        token["session_id"] = str(user_session.session_id)
        
        return token


