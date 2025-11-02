from rest_framework import authentication
from rest_framework import exceptions
from firebase_admin import auth, initialize_app, credentials
from django.conf import settings
import os


# Initialize Firebase Admin SDK
if not hasattr(settings, 'FIREBASE_INITIALIZED'):
    try:
        if settings.FIREBASE_CREDENTIALS_PATH and os.path.exists(settings.FIREBASE_CREDENTIALS_PATH):
            cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
            initialize_app(cred)
        else:
            # For development - use default credentials or environment variables
            initialize_app()
        settings.FIREBASE_INITIALIZED = True
    except Exception as e:
        print(f"Warning: Firebase initialization failed: {e}")


class FirebaseAuthentication(authentication.BaseAuthentication):
    """
    Custom authentication class that verifies Firebase ID tokens.
    """
    
    def authenticate(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION')
        if not auth_header:
            return None

        try:
            # Extract token from "Bearer <token>"
            token = auth_header.split(' ')[1]
            
            # Verify the token with Firebase
            decoded_token = auth.verify_id_token(token)
            firebase_uid = decoded_token['uid']
            email = decoded_token.get('email', '')
            
            # Get or create user in Django database
            from .models import User
            user, created = User.objects.get_or_create(
                firebase_uid=firebase_uid,
                defaults={'email': email}
            )
            
            # Update email if it changed
            if not created and user.email != email:
                user.email = email
                user.save()
            
            return (user, None)
            
        except (ValueError, IndexError, KeyError) as e:
            raise exceptions.AuthenticationFailed(f'Invalid token format: {str(e)}')
        except Exception as e:
            raise exceptions.AuthenticationFailed(f'Token verification failed: {str(e)}')



