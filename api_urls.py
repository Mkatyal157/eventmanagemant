from django.urls import path
from .api_views import EventListAPI, EventDetailAPI, BookingAPI, ChatbotAPI

urlpatterns = [
    # Event List API
    path("events/", EventListAPI.as_view(), name="api_event_list"),

    # Event Detail API
    path("events/<int:pk>/", EventDetailAPI.as_view(), name="api_event_detail"),

    # Booking API
    path("book/<int:event_id>/", BookingAPI.as_view(), name="api_book_event"),

    # Chatbot API (✅ fixed, now URL = /api/chat/)
    path("chat/", ChatbotAPI.as_view(), name="chatbot_api"),
]
