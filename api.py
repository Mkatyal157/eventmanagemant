from datetime import date
from django.db.models import Q
from django.shortcuts import get_object_or_404

from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Event, RSVP, EventImage
from .serializers import EventSerializer, UserMiniSerializer

def _event_queryset_for(request):
    """Same visibility rule as your HTML pages:
       public events + your own private ones if logged in."""
    if request.user.is_authenticated:
        return Event.objects.filter(Q(is_private=False) | Q(created_by=request.user))
    return Event.objects.filter(is_private=False)

class EventListAPI(generics.ListAPIView):
    serializer_class   = EventSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = _event_queryset_for(self.request)
        q = self.request.GET.get("q")
        when = self.request.GET.get("when")
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(location__icontains=q))
        if when == "upcoming":
            qs = qs.filter(date__gte=date.today())
        elif when == "past":
            qs = qs.filter(date__lt=date.today())
        return qs.order_by("date", "time")

class EventDetailAPI(generics.RetrieveAPIView):
    queryset           = Event.objects.all()
    serializer_class   = EventSerializer
    permission_classes = [permissions.AllowAny]
    lookup_url_kwarg   = "event_id"
    lookup_field       = "id"

class RSVPListAPI(generics.ListAPIView):
    """List usernames attending an event."""
    permission_classes = [permissions.AllowAny]
    serializer_class   = UserMiniSerializer

    def get_queryset(self):
        event = get_object_or_404(Event, id=self.kwargs["event_id"])
        user_ids = event.rsvps.values_list("user_id", flat=True)
        from django.contrib.auth.models import User
        return User.objects.filter(id__in=user_ids).order_by("username")

class RSVPToggleAPI(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, event_id):
        event = get_object_or_404(Event, id=event_id)
        rsvp, created = RSVP.objects.get_or_create(user=request.user, event=event)
        if not created:
            rsvp.delete()
            attending = False
        else:
            attending = True
        return Response(
            {"event_id": event.id, "attending": attending, "attendees_count": event.rsvps.count()},
            status=status.HTTP_200_OK,
        )
