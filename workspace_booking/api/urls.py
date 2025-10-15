from django.urls import path
from .views import (
    RegisterView,
    login_view,
    refresh_token_view,
    logout_view,
    profile_view,
    book_room_view,
    cancel_booking_view,      # Add this
    list_bookings_view,       # Add this
    available_rooms_view,     # Add this
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', login_view, name='login'),
    path('refresh/', refresh_token_view, name='refresh'),
    path('logout/', logout_view, name='logout'),
    path('profile/', profile_view, name='profile'),
    path('bookings/', book_room_view, name='book_room'),
    path('bookings/list/', list_bookings_view, name='list_bookings'),  # GET /api/v1/auth/bookings/list/
    path('cancel/<int:booking_id>/', cancel_booking_view, name='cancel_booking'),  # POST /api/v1/auth/cancel/{booking_id}/
    path('rooms/available/', available_rooms_view, name='available_rooms'),  # GET /api/v1/auth/rooms/available/?slot=10:00-11:00
]