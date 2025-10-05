from django.http import JsonResponse
from django.views import View
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
import json
from datetime import date
from .models import Event, Booking, RSVP


# ---------- Event List API ----------
class EventListAPI(View):
    def get(self, request):
        events = Event.objects.all().values("id", "title", "date", "time", "location", "description")
        return JsonResponse({"events": list(events)}, safe=False)


# ---------- Event Detail API ----------
class EventDetailAPI(View):
    def get(self, request, pk):
        event = get_object_or_404(Event, id=pk)
        attendees = list(event.rsvps.all().values("user__username"))
        data = {
            "id": event.id,
            "title": event.title,
            "date": event.date,
            "time": str(event.time),
            "location": event.location,
            "description": event.description,
            "attendees": attendees,
        }
        return JsonResponse(data, safe=False)


# ---------- Booking API ----------
@method_decorator(csrf_exempt, name="dispatch")
class BookingAPI(View):
    def post(self, request, event_id):
        event = get_object_or_404(Event, id=event_id)

        try:
            data = json.loads(request.body.decode("utf-8"))
        except:
            return JsonResponse({"success": False, "error": "Invalid JSON"}, status=400)

        tickets = int(data.get("tickets", 1))
        full_name = data.get("full_name", "Guest")
        phone = data.get("phone", "")

        # ❌ Validation
        if tickets <= 0:
            return JsonResponse({"success": False, "error": "Tickets must be greater than 0."}, status=400)
        if event.attendees_count() + tickets > event.max_participants:
            return JsonResponse({"success": False, "error": "Event is full. No more seats available."}, status=400)

        # ✅ Create booking
        booking = Booking.objects.create(
            event=event,
            user=request.user if request.user.is_authenticated else None,
            full_name=full_name,
            phone=phone,
            tickets=tickets,
            status=Booking.STATUS_CONFIRMED if not event.is_paid else Booking.STATUS_PENDING
        )

        # ✅ Response
        if event.is_paid:
            total_price = float(event.ticket_price) * tickets
            return JsonResponse({
                "success": True,
                "message": f"💰 Paid event booking created. Please proceed to payment. Total = ₹{total_price}",
                "booking_id": booking.id,
                "event_id": event.id,
                "tickets": tickets,
                "total_price": total_price
            }, status=201)

        return JsonResponse({
            "success": True,
            "message": f"🎉 Free event booked successfully for {event.title}!",
            "booking_id": booking.id,
            "event_id": event.id,
            "tickets": tickets,
            "total_price": 0
        }, status=201)



# ---------- Chatbot API ----------
@method_decorator(csrf_exempt, name="dispatch")
class ChatbotAPI(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            user_msg = data.get("message", "").lower()
        except:
            return JsonResponse({"reply": "❌ Invalid input"}, status=400)

        reply = "🤖 Sorry, I don’t understand that yet."

        # Show upcoming events
        if "show events" in user_msg or "upcoming" in user_msg:
            events = Event.objects.filter(date__gte=date.today()).order_by("date")[:5]
            if events.exists():
                reply = "📅 Upcoming Events:\n" + "\n".join(
                    [f"- {ev.title} on {ev.date} at {ev.location}" for ev in events]
                )
            else:
                reply = "😢 No upcoming events found."

        # Search events in a city
        elif "in " in user_msg:  # e.g., "events in chandigarh"
            location = user_msg.split("in ", 1)[1].strip()
            events = Event.objects.filter(location__icontains=location, date__gte=date.today()).order_by("date")[:5]
            if events.exists():
                reply = f"📍 Events in {location.capitalize()}:\n" + "\n".join(
                    [f"- {ev.title} on {ev.date}" for ev in events]
                )
            else:
                reply = f"😢 No events found in {location.capitalize()}."

        # Browse all events
        elif "browse" in user_msg:
            events = Event.objects.all().order_by("-date")[:5]
            reply = "🔎 Browse Events:\n" + "\n".join(
                [f"- {ev.title} on {ev.date}" for ev in events]
            ) if events.exists() else "📭 No events available to browse."

        # Help menu
        elif "help" in user_msg:
            reply = (
                "🙋 Here’s what I can do:\n"
                "• **show events** → upcoming events\n"
                "• **events in <city>** → search by city\n"
                "• **browse** → list recent events\n"
                "• **create** → learn how to create\n"
                "• **book** → info about booking tickets\n"
                "• **profile** → manage your account\n"
            )

        return JsonResponse({"reply": reply})
