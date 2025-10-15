from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .models import User, Team, Room, Booking
from .serializers import UserSerializer, LoginSerializer, RefreshTokenSerializer, BookingSerializer, RoomSerializer
from .jwt_utils import (
    generate_access_token, 
    generate_refresh_token,
    get_user_from_access_token,
    get_user_from_refresh_token
)

class RegisterView(APIView):
    @swagger_auto_schema(
        request_body=UserSerializer,
        responses={
            201: openapi.Response(
                description="User registered successfully",
                examples={
                    "application/json": {
                        "user": {"id": 1, "name": "john", "age": 25, "gender": "male", "role": "user"},
                        "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                        "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                        "message": "User registered successfully"
                    }
                }
            ),
            400: "Bad Request"
        }
    )
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User(
            name=serializer.validated_data['name'],
            age=serializer.validated_data['age'],
            gender=serializer.validated_data['gender'],
            role=serializer.validated_data['role'],
        )
        user.set_password(serializer.validated_data['password'])
        user.save()
        access_token = generate_access_token(user)
        refresh_token = generate_refresh_token(user)
        user.set_refresh_token(refresh_token)
        return Response({
            'user': UserSerializer(user).data,
            'access_token': access_token,
            'refresh_token': refresh_token,
            'message': 'User registered successfully'
        }, status=status.HTTP_201_CREATED)

@swagger_auto_schema(
    method='post',
    request_body=LoginSerializer,
    responses={
        200: openapi.Response(
            description="Login successful",
            examples={
                "application/json": {
                    "user": {"id": 1, "name": "john", "age": 25, "gender": "male", "role": "user"},
                    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                    "message": "Login successful"
                }
            }
        ),
        401: "Invalid credentials"
    }
)
@api_view(['POST'])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    name = serializer.validated_data['name']
    password = serializer.validated_data['password']
    try:
        user = User.objects.get(name=name)
    except User.DoesNotExist:
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    if not user.check_password(password):
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    access_token = generate_access_token(user)
    refresh_token = generate_refresh_token(user)
    user.set_refresh_token(refresh_token)
    return Response({
        'user': UserSerializer(user).data,
        'access_token': access_token,
        'refresh_token': refresh_token,
        'message': 'Login successful'
    })

@swagger_auto_schema(
    method='post',
    request_body=RefreshTokenSerializer,
    responses={
        200: openapi.Response(
            description="Token refreshed successfully",
            examples={
                "application/json": {
                    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                    "message": "Token refreshed successfully"
                }
            }
        ),
        401: "Invalid or expired refresh token"
    }
)
@api_view(['POST'])
def refresh_token_view(request):
    serializer = RefreshTokenSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    refresh_token = serializer.validated_data['refresh_token']
    user = get_user_from_refresh_token(refresh_token)
    if not user:
        return Response({'error': 'Invalid or expired refresh token'}, status=status.HTTP_401_UNAUTHORIZED)
    access_token = generate_access_token(user)
    return Response({
        'access_token': access_token,
        'message': 'Token refreshed successfully'
    })

@swagger_auto_schema(
    method='post',
    manual_parameters=[
        openapi.Parameter(
            'Authorization',
            openapi.IN_HEADER,
            description="Access token",
            type=openapi.TYPE_STRING,
            format="Bearer {token}"
        )
    ],
    responses={
        200: openapi.Response(
            description="Logged out successfully",
            examples={
                "application/json": {
                    "message": "Logged out successfully"
                }
            }
        ),
        401: "Invalid access token"
    }
)
@api_view(['POST'])
def logout_view(request):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return Response({'error': 'No access token provided'}, status=status.HTTP_401_UNAUTHORIZED)
    token = auth_header.split(' ')[1]
    user = get_user_from_access_token(token)
    if not user:
        return Response({'error': 'Invalid access token'}, status=status.HTTP_401_UNAUTHORIZED)
    user.clear_refresh_token()
    return Response({'message': 'Logged out successfully'})

@swagger_auto_schema(
    method='get',
    manual_parameters=[
        openapi.Parameter(
            'Authorization',
            openapi.IN_HEADER,
            description="Access token",
            type=openapi.TYPE_STRING,
            format="Bearer {token}"
        )
    ],
    responses={
        200: openapi.Response(
            description="User profile",
            examples={
                "application/json": {
                    "user": {"id": 1, "name": "john", "age": 25, "gender": "male", "role": "user"}
                }
            }
        ),
        401: "Invalid or expired access token"
    }
)
@api_view(['GET'])
def profile_view(request):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return Response({'error': 'No access token provided'}, status=status.HTTP_401_UNAUTHORIZED)
    token = auth_header.split(' ')[1]
    user = get_user_from_access_token(token)
    if not user:
        return Response({'error': 'Invalid or expired access token'}, status=status.HTTP_401_UNAUTHORIZED)
    return Response({'user': UserSerializer(user).data})


#booking api
@swagger_auto_schema(
    method='post',
    request_body=BookingSerializer,
    manual_parameters=[
        openapi.Parameter(
            'Authorization',
            openapi.IN_HEADER,
            description="Access token",
            type=openapi.TYPE_STRING,
            format="Bearer {token}"
        )
    ],
    responses={
        201: openapi.Response(
            description="Booking successful",
            examples={
                "application/json": {
                    "booking_id": 1,
                    "message": "Booking successful"
                }
            }
        ),
        400: "Bad Request - validation errors",
        401: "Unauthorized - invalid token",
        403: "Forbidden - not authorized to book for others"
    }
)
@api_view(['POST'])
def book_room_view(request):
    # --- Authentication ---
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return Response({'error': 'No access token provided'}, status=status.HTTP_401_UNAUTHORIZED)
    token = auth_header.split(' ')[1]
    current_user = get_user_from_access_token(token)
    if not current_user:
        return Response({'error': 'Invalid or expired access token'}, status=status.HTTP_401_UNAUTHORIZED)

    # --- Parse request data ---
    serializer = BookingSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    slot = serializer.validated_data['slot']
    room = serializer.validated_data['room']
    user = serializer.validated_data.get('user')
    team = serializer.validated_data.get('team')

    # One booking per slot
    if user and has_booking(user, slot):
        return Response({'error': 'User already has a booking for this slot'}, status=400)
    if team and Booking.objects.filter(team=team, slot=slot).exists():
        return Response({'error': 'Team already has a booking for this slot'}, status=400)

    # No double booking
    if not is_slot_available(room, slot):
        return Response({'error': 'Room already booked for this slot'}, status=400)

    # Room type rules
    if room.room_type == Room.ROOM_TYPE_PRIVATE:
        if not user or team:
            return Response({'error': 'Private rooms can only be booked by individual users'}, status=400)
    elif room.room_type == Room.ROOM_TYPE_CONFERENCE:
        if not team or not can_book_conference(team):
            return Response({'error': 'Conference rooms require a team of at least 3 members'}, status=400)
    elif room.room_type == Room.ROOM_TYPE_SHARED:
        if not user or team:
            return Response({'error': 'Shared desks can only be booked by individual users'}, status=400)
        if not can_book_shared(room, slot):
            return Response({'error': 'No available room for the selected slot and type.'}, status=400)

    # Create booking
    booking = Booking.objects.create(
        user=user,
        team=team,
        room=room,
        slot=slot
    )
    return Response({'booking_id': booking.id, 'message': 'Booking successful'}, status=201)

@swagger_auto_schema(
    method='post',
    manual_parameters=[
        openapi.Parameter(
            'Authorization',
            openapi.IN_HEADER,
            description="Access token",
            type=openapi.TYPE_STRING,
            format="Bearer {token}"
        )
    ],
    responses={
        200: openapi.Response(
            description="Booking cancelled",
            examples={"application/json": {"message": "Booking cancelled"}}
        ),
        404: "Booking not found",
        403: "Not authorized"
    }
)
@api_view(['POST'])
def cancel_booking_view(request, booking_id):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return Response({'error': 'No access token provided'}, status=status.HTTP_401_UNAUTHORIZED)
    token = auth_header.split(' ')[1]
    user = get_user_from_access_token(token)
    if not user:
        return Response({'error': 'Invalid or expired access token'}, status=status.HTTP_401_UNAUTHORIZED)
    try:
        booking = Booking.objects.get(id=booking_id)
    except Booking.DoesNotExist:
        return Response({'error': 'Booking not found'}, status=404)
    # Only the user/team who booked or admin can cancel
    if user.role != 'admin' and booking.user != user and (booking.team is None or user not in booking.team.members.all()):
        return Response({'error': 'Not authorized'}, status=403)
    booking.delete()
    return Response({'message': 'Booking cancelled'})

@swagger_auto_schema(
    method='get',
    manual_parameters=[
        openapi.Parameter(
            'Authorization',
            openapi.IN_HEADER,
            description="Access token",
            type=openapi.TYPE_STRING,
            format="Bearer {token}"
        )
    ],
    responses={
        200: openapi.Response(
            description="List of bookings",
            examples={"application/json": [
                {
                    "id": 1,
                    "user": 2,
                    "team": None,
                    "room": 5,
                    "slot": "10:00-11:00",
                    "timestamp": "2025-10-15T06:00:00Z"
                }
            ]}
        ),
        401: "Unauthorized"
    }
)
@api_view(['GET'])
def list_bookings_view(request):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return Response({'error': 'No access token provided'}, status=status.HTTP_401_UNAUTHORIZED)
    token = auth_header.split(' ')[1]
    user = get_user_from_access_token(token)
    if not user:
        return Response({'error': 'Invalid or expired access token'}, status=status.HTTP_401_UNAUTHORIZED)
    bookings = Booking.objects.all()
    serializer = BookingSerializer(bookings, many=True)
    return Response(serializer.data)

@swagger_auto_schema(
    method='get',
    manual_parameters=[
        openapi.Parameter(
            'slot',
            openapi.IN_QUERY,
            description="Time slot (e.g., 10:00-11:00)",
            type=openapi.TYPE_STRING,
            required=True
        )
    ],
    responses={
        200: openapi.Response(
            description="Available rooms for the slot",
            examples={"application/json": [
                {"id": 1, "name": "Private Room 1", "room_type": "private", "capacity": 1}
            ]}
        ),
        400: "Slot not provided"
    }
)
@api_view(['GET'])
def available_rooms_view(request):
    slot = request.GET.get('slot')
    if not slot:
        return Response({'error': 'Slot not provided'}, status=400)
    booked_room_ids = Booking.objects.filter(slot=slot).values_list('room_id', flat=True)
    available_rooms = Room.objects.exclude(id__in=booked_room_ids)
    serializer = RoomSerializer(available_rooms, many=True)
    return Response(serializer.data)

def has_booking(user, slot):
    """Return True if the user already has a booking for the given slot."""
    from .models import Booking
    return Booking.objects.filter(user=user, slot=slot).exists()

def is_slot_available(room, slot):
    """Return True if the room is not already booked for the given slot."""
    from .models import Booking
    return not Booking.objects.filter(room=room, slot=slot).exists()

def can_book_conference(team):
    """Return True if the team has at least 3 members (including children)."""
    return team.members.count() >= 3

def can_book_shared(room, slot):
    """
    Return True if the shared desk (room) has available seats for the given slot.
    Shared desks allow up to room.capacity users per slot.
    """
    current_count = Booking.objects.filter(room=room, slot=slot).count()
    return current_count < room.capacity
