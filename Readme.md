# Virtual Workspace Room Booking System

## Overview

This project is a RESTful API for a "Virtual Workspace Room Booking System" that mimics real-world room allocation constraints within a shared office setup.  
It is built with Django and Django REST Framework.

---

## Features

- **User Registration & Authentication** (JWT-based)
- **Book a Room** (private, conference, shared desk)
- **Cancel a Booking**
- **List All Bookings**
- **Check Room Availability**
- **Role-based Access** (admin/user)
- **Swagger/OpenAPI Documentation** at `/swagger/`
- **Admin Interface** for managing users, rooms, teams, and bookings

---

## Business Rules & Constraints

- **Rooms:** 15 total (8 private, 4 conference, 3 shared desks)
- **Private Room:** Only individual users, 1 per room per slot
- **Conference Room:** Teams with ≥3 members (children included in count), only non-children occupy seats
- **Shared Desk:** Up to 4 users per slot, children do not occupy seats
- **Children:** Age < 10, included in team size but do not occupy a seat
- **Time Slots:** 9 per day, hourly from 9:00–18:00
- **One Booking Per Slot:** A user/team can book only one slot at a time
- **No Double Booking:** Same room cannot be booked by multiple entities in the same slot
- **Cancellation:** Frees up the slot and updates availability
- **Partial Fills:** Shared desks allow 1–4 users per slot
- **Unique Booking ID:** Returned on successful booking
- **Error Message:** "No available room for the selected slot and type." when full

---

## API Endpoints

| Method | Endpoint                               | Description                        |
|--------|----------------------------------------|------------------------------------|
| POST   | `/api/v1/auth/register/`               | Register a new user                |
| POST   | `/api/v1/auth/login/`                  | Login and get JWT tokens           |
| POST   | `/api/v1/auth/logout/`                 | Logout (invalidate refresh token)  |
| GET    | `/api/v1/auth/profile/`                | Get current user profile           |
| POST   | `/api/v1/auth/bookings/`               | Book a room                        |
| POST   | `/api/v1/auth/cancel/<booking_id>/`    | Cancel a booking                   |
| GET    | `/api/v1/auth/bookings/list/`          | List all bookings                  |
| GET    | `/api/v1/auth/rooms/available/?slot=...` | List available rooms for a slot    |

See `/swagger/` for full interactive API docs.

---

## Setup Instructions

1. **Clone the repository**
   ```sh
   git clone <your-repo-url>
   cd workspace_booking
   ```

2. **Create and activate a virtual environment**
   ```sh
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```sh
   pip install -r requirements.txt
   ```

4. **Apply migrations**
   ```sh
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create initial rooms (run in Django shell)**
   ```sh
   python manage.py shell
   ```
   ```python
   from api.models import Room
   # 8 Private Rooms
   for i in range(1, 9):
       Room.objects.create(name=f"Private Room {i}", room_type="private", capacity=1)
   # 4 Conference Rooms
   for i in range(1, 5):
       Room.objects.create(name=f"Conference Room {i}", room_type="conference", capacity=10)
   # 3 Shared Desks
   for i in range(1, 4):
       Room.objects.create(name=f"Shared Desk {i}", room_type="shared", capacity=4)
   exit()
   ```

6. **Run the server**
   ```sh
   python manage.py runserver
   ```

7. **Access Swagger/OpenAPI docs**
   - Visit [http://127.0.0.1:8000/swagger/](http://127.0.0.1:8000/swagger/)

---

## Assumptions

- Only admins can create rooms/teams (via admin panel or shell).
- Children (age < 10) are included in team size but do not occupy a seat.
- Room creation is not exposed via public API.
- JWT tokens are used for authentication.
- All business rules from the assignment are enforced in the booking logic.

---

## API Usage Samples

### Register a User

```sh
curl -X POST http://127.0.0.1:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"name": "alice", "age": 25, "gender": "female", "role": "user", "password": "testpass"}'
```

### Book a Private Room

```sh
curl -X POST http://127.0.0.1:8000/api/v1/auth/bookings/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"room": 1, "slot": "10:00-11:00"}'
```

### Cancel a Booking

```sh
curl -X POST http://127.0.0.1:8000/api/v1/auth/cancel/1/ \
  -H "Authorization: Bearer <access_token>"
```

### List Available Rooms for a Slot

```sh
curl "http://127.0.0.1:8000/api/v1/auth/rooms/available/?slot=10:00-11:00"
```

---

## Testing

- Run tests with:
  ```sh
  python manage.py test
  ```

---

## Author

Dhiraj Sharma
