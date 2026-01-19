# alx_travel_app_0x01

## API Development for Listings and Bookings

This project implements fully functional REST API endpoints for:
- Listing
- Booking

Using Django REST Framework and documented with Swagger (drf_yasg).

---

## 🚀 Endpoints

### Listings
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/listings/ | List all listings |
| POST | /api/listings/ | Create a new listing |
| GET | /api/listings/<id>/ | Retrieve a listing |
| PUT | /api/listings/<id>/ | Update a listing |
| DELETE | /api/listings/<id>/ | Delete a listing |

### Bookings
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/bookings/ | List all bookings |
| POST | /api/bookings/ | Create a new booking |
| GET | /api/bookings/<id>/ | Retrieve a booking |
| PUT | /api/bookings/<id>/ | Update a booking |
| DELETE | /api/bookings/<id>/ | Delete a booking |

---

## 🧪 Testing (Postman)

Test each endpoint:

### Example: Create a Listing

POST: `/api/listings/`

Body:

```json
{
  "title": "Safari Cottage",
  "description": "Beautiful cottage near national park",
  "price": 150,
  "location": "Nairobi"
}
