from django.db import models
from django.contrib.auth.hashers import make_password, check_password

# Create your models here.

class User(models.Model):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('user', 'User'),
    )
    name = models.CharField(max_length=100, unique=True)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    password = models.CharField(max_length=128)  # Add this line
    refresh_token = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def set_password(self, raw_password):
        self.password = make_password(raw_password)
        self.save()

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    def set_refresh_token(self, token):
        """Store refresh token in database"""
        self.refresh_token = token
        self.save()

    def clear_refresh_token(self):
        """Clear refresh token (for logout)"""
        self.refresh_token = None
        self.save()

    @property
    def is_child(self):
        """Return True if user is a child (age < 10)."""
        return self.age < 10

class Team(models.Model):
    name = models.CharField(max_length=100, unique=True)
    members = models.ManyToManyField(User, related_name='teams')

    def __str__(self):
        return self.name
    
    @property
    def member_count(self):
        """Return the number of members in the team (including children)."""
        return self.members.count()

    @property
    def has_minimum_members(self):
        """Return True if team has at least 3 members (including children)."""
        return self.member_count >= 3

class Room(models.Model):
    ROOM_TYPE_PRIVATE = 'private'
    ROOM_TYPE_CONFERENCE = 'conference'
    ROOM_TYPE_SHARED = 'shared'
    ROOM_TYPE_CHOICES = [
        (ROOM_TYPE_PRIVATE, 'Private'),
        (ROOM_TYPE_CONFERENCE, 'Conference'),
        (ROOM_TYPE_SHARED, 'Shared'),
    ]

    name = models.CharField(max_length=100, unique=True)
    room_type = models.CharField(max_length=20, choices=ROOM_TYPE_CHOICES)
    capacity = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.name} ({self.room_type})"

    @property
    def is_shared_desk(self):
        """Return True if room is a shared desk."""
        return self.room_type == self.ROOM_TYPE_SHARED

    @property
    def is_conference_room(self):
        return self.room_type == self.ROOM_TYPE_CONFERENCE

    @property
    def is_private_room(self):
        return self.room_type == self.ROOM_TYPE_PRIVATE

SLOT_CHOICES = [
    (f"{h}:00-{h+1}:00", f"{h}:00-{h+1}:00") for h in range(9, 18)
]

class Booking(models.Model):
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.CASCADE, related_name='bookings')
    team = models.ForeignKey(Team, null=True, blank=True, on_delete=models.CASCADE, related_name='bookings')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='bookings')
    slot = models.CharField(max_length=20, choices=SLOT_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"Booking {self.id} - Room: {self.room.name} Slot: {self.slot}"