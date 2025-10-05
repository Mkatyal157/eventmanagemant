from rest_framework import serializers
from .models import Event, Booking, RSVP

class EventSerializer(serializers.ModelSerializer):
    attendees_count = serializers.IntegerField(source='rsvps.count', read_only=True)

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "description",
            "location",
            "date",
            "time",
            "image_url",
            "is_private",
            "max_attendees",
            "attendees_count",
        ]


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = [
            "id",
            "event",
            "full_name",
            "phone",
            "tickets",
            "id_proof_url",
            "status",
        ]
