import jwt
from datetime import datetime, timedelta
from django.conf import settings
from .models import User

SECRET_KEY = getattr(settings, 'SECRET_KEY', 'your-secret-key')

def generate_access_token(user):
    """Generate access token with 15 minutes expiry"""
    payload = {
        'user_id': user.id,
        'name': user.name,
        'role': user.role,
        'exp': datetime.utcnow() + timedelta(minutes=15),
        'iat': datetime.utcnow(),
        'type': 'access'
    }
    return jwt.encode(payload, SECRET_KEY, algorithm='HS256')

def generate_refresh_token(user):
    """Generate refresh token with 7 days expiry"""
    payload = {
        'user_id': user.id,
        'exp': datetime.utcnow() + timedelta(days=7),
        'iat': datetime.utcnow(),
        'type': 'refresh'
    }
    return jwt.encode(payload, SECRET_KEY, algorithm='HS256')

def decode_access_token(token):
    """Decode and validate access token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        if payload.get('type') != 'access':
            return None
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def decode_refresh_token(token):
    """Decode and validate refresh token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        if payload.get('type') != 'refresh':
            return None
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def get_user_from_access_token(token):
    """Get user from access token"""
    payload = decode_access_token(token)
    if not payload:
        return None
    
    try:
        user = User.objects.get(id=payload['user_id'])
        return user
    except User.DoesNotExist:
        return None

def get_user_from_refresh_token(token):
    """Get user from refresh token and validate it's stored in database"""
    payload = decode_refresh_token(token)
    if not payload:
        return None
    
    try:
        user = User.objects.get(id=payload['user_id'])
        # Check if this refresh token is the one stored in database
        if user.refresh_token != token:
            return None
        return user
    except User.DoesNotExist:
        return None